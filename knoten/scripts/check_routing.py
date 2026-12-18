#!/usr/bin/env python3
"""Stufe 4 CAN-Lernprüfstand: geroutete Platine prüfen und Bericht schreiben.

Ist = Platine (pcbnew). Soll = Netzliste des Schaltplans (reports/netlist.net), Sollwerte von Hand
(scripts/soll/routing_regeln.csv, scripts/soll/sperrflaechen_soll.csv) und der freigegebene Stand der
Platzierung V0.2 (Commit 5e82e44, „knoten: V0.2 Stufe 3 freigegeben (Platzierung)“; bis V0.1 a25f503).
V0.2: Weg J6-1 -> D1 -> JP4 -> Modul-VCC und GND zurück nach J6-2 über die Leiterbahnen, Widerstand gegen den
Rechenwert aus S8 (Anforderungen), Spannung am CAN-Modul nachgerechnet.
Geprüft: DRC-Ergebnis (reports/drc_routing.json), Pads gegen Netzliste, Netzklasse je Netz, Breite jeder Leiterbahn,
Durchkontaktierungen, Sperrflächen frei von Kupfer, Kupfer zur Kante, Bestückungsdruck nicht auf Pads,
GND-Fläche (Unterseite, Wärmefallen, keine Inseln), Platzierung und Bestückungsdruck unverändert.
Bericht: reports/ROUTING.md mit Länge, Lage und Durchkontaktierungen je Netz, kleinstem Abstand und kleinster Breite.
Aufruf (KiCad-Python): $KPY knoten/scripts/check_routing.py       Exit 0 = bestanden, 1 = Abweichung, 3 = Eingabe fehlt
"""
import csv
import hashlib
import json
import math
import os
import shutil
import subprocess
import tempfile
import sys
from collections import defaultdict

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sexpr import dumps, find, find_all, parse  # noqa: E402

OUT = os.path.dirname(HIER)
WURZEL = os.path.dirname(OUT)
R = os.path.join(OUT, "reports")
PCB = os.path.join(OUT, "CAN_Lernpruefstand.kicad_pcb")
PRO = os.path.join(OUT, "CAN_Lernpruefstand.kicad_pro")
NETLIST = os.path.join(R, "netlist.net")
DRC = os.path.join(R, "drc_routing.json")
FR = os.path.join(R, "freerouting")
SES = os.path.join(FR, "CAN_Lernpruefstand.ses")
BEZUG = os.path.join(FR, "BEZUG.txt")
DSN_BEZUG = os.path.join(R, "DSN_BEZUG.md")
REGELN = os.path.join(HIER, "soll", "routing_regeln.csv")
SPERR = os.path.join(HIER, "soll", "sperrflaechen_soll.csv")
BERICHT = os.path.join(R, "ROUTING.md")
FREIGABE = ("5e82e44", "knoten/CAN_Lernpruefstand.kicad_pcb")   # Platzierung V0.2 freigegeben (Stufe 3, 17.11.2026)

# ---- V0.2, S8 (Anforderungen, von Hand): Weg J6 bis CAN-Modul und zurück
RHO_CU = 0.0172          # Ohm mm²/m (S8)
CU_DICKE = 0.035         # mm, 1 oz (S8; Anforderungen, Fertigung)
R_WEG_MAX = 0.118        # Ohm, Rechenwert S8 (120 mm, 0,5 mm, 35 µm); darüber anhalten (Auftrag 20.11.2026, 46a)
R_JP4 = 0.1              # Ohm, Rechenwert S8 (Nutzer, 17.11.2026)
VF_01, VF_10 = 0.32, 0.45   # V, 1N5817 vF max bei 0,1 A und 1,0 A (Nr. 33 S. 2)
STROM = (("Mittel", 0.13), ("WLAN-Spitze", 0.45))   # A (S10)
U_J6 = (5.05, 5.15, 5.25)    # V, F13
U_MODUL_MIN = 4.5        # V, ATA6561 (S3)
R_VIA_SCHAETZ = 0.0011   # Ohm je Durchkontaktierung: Einschätzung Claude (Hülse Ø 0,4 mm, 1,6 mm lang, Wand 20 µm
                         # angenommen; kein Fertigerwert abgelegt)
WEG_HIN = [("5V_EXT", ("J6", "1"), [("D1", "2")]), ("5V_D1", ("D1", "1"), [("JP4", "1")]),
           ("5V", ("JP4", "2"), [("J2", "7"), ("J2", "1")])]      # Modul-K1-1 = J2-7, Modul-K2-1 = J2-1 (VCC)
WEG_RUECK = ("GND", [("J2", "8"), ("J2", "2")], ("J6", "2"))      # Modul-K1-2 = J2-8, Modul-K2-2 = J2-2 (GND)
GEKUERZT = ("LED_D3.0mm",)             # Footprints mit gekürztem Druck (gen_lib.py, Nutzer 14.11.2026)
SILK_PAD = 0.15                         # Anforderungen, Fertigung: Bestückungsdruck zu Pad 0,15 mm (JLCPCB Nr. 27)
TOL = 0.001                             # mm: Messauflösung der Abstandsbestimmung (1 µm)
SUCH = 2.0                              # mm: Abstände darüber gelten als „weit“ und werden nicht genauer bestimmt
LAGEN = (pcbnew.F_Cu, pcbnew.B_Cu)

mm = pcbnew.ToMM
fehler = []


def nm(v):
    return int(round(v * 1e6))


def lese_csv(p):
    with open(p, encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def abstand(sa, sb, grenze=SUCH):
    """Kleinster Abstand zweier SHAPE in mm (1 µm genau), None wenn >= grenze."""
    if sa.Collide(sb, 0):
        return 0.0
    hi = nm(grenze)
    if not sa.Collide(sb, hi):
        return None
    lo = 0
    while hi - lo > 1000:
        mid = (lo + hi) // 2
        if sa.Collide(sb, mid):
            hi = mid
        else:
            lo = mid
    return lo / 1e6


def abstand_seg(sa, seg, grenze=SUCH):
    if sa.Collide(seg, 0):
        return 0.0
    hi = nm(grenze)
    if not sa.Collide(seg, hi):
        return None
    lo = 0
    while hi - lo > 1000:
        mid = (lo + hi) // 2
        if sa.Collide(seg, mid):
            hi = mid
        else:
            lo = mid
    return lo / 1e6


def bbox_nah(a, b, grenze=SUCH):
    g = nm(grenze)
    return not (a.GetRight() + g < b.GetLeft() or b.GetRight() + g < a.GetLeft()
                or a.GetBottom() + g < b.GetTop() or b.GetBottom() + g < a.GetTop())


def soll_netze():
    with open(NETLIST, encoding="utf-8") as fh:
        root = parse(fh.read())
    pins = {}
    for n in find_all(find(root, "nets"), "net"):
        for k in find_all(n, "node"):
            pins[(str(find(k, "ref")[1]), str(find(k, "pin")[1]))] = str(find(n, "name")[1])
    return pins


def ohne_uuid(el):
    if not isinstance(el, list):
        return el
    return [ohne_uuid(c) for c in el if not (isinstance(c, list) and c and c[0] == "uuid")]


def gekuerzter_druck(fp):
    """Linien/Bögen auf F.SilkS (ohne UUID) eines Footprints, dessen Druck gen_lib.py kürzen darf."""
    return [dumps(ohne_uuid(e)) for e in fp[1:] if isinstance(e, list) and e and e[0] in ("fp_line", "fp_arc")
            and find(e, "layer") is not None and str(find(e, "layer")[1]) == "F.SilkS"]


def stand_aus_text(text):
    """Footprints und Grafik/Text der Platine (ohne Kupfer, ohne Flächen) als vergleichbarer Text.
    Bei GEKUERZT-Footprints fehlen Linien/Bögen auf F.SilkS im Vergleichstext; sie kommen getrennt zurück."""
    root = parse(text)
    fps, grafik, druck = {}, [], {}
    for ch in root[1:]:
        if not isinstance(ch, list) or not ch:
            continue
        if ch[0] == "footprint":
            ref = next((str(p[2]) for p in find_all(ch, "property") if str(p[1]) == "Reference"), "?")
            if str(ch[1]).split(":")[-1] in GEKUERZT:
                druck[ref] = gekuerzter_druck(ch)
                ch = [e for e in ch if not (isinstance(e, list) and e and e[0] in ("fp_line", "fp_arc")
                                            and find(e, "layer") is not None and str(find(e, "layer")[1]) == "F.SilkS")]
            fps[ref] = dumps(ch)
        elif str(ch[0]).startswith("gr_"):
            grafik.append(dumps(ch))
    return fps, sorted(grafik), druck


def weg(board, netz, start, ziele):
    """Kürzester Weg (kleinster Widerstand) über die Leiterbahnen eines Netzes von Pad start zu einem der Pads ziele.
    Knoten: Pads (ohne Länge), Durchkontaktierungen, Bahnenden und Punkte, an denen etwas auf einer Bahn endet.
    Rückgabe je Ziel: (Widerstand Bahnen in Ohm, Länge mm, kleinste Breite mm, Zahl der Durchkontaktierungen,
    Länge je Lage) oder None, wenn kein Weg über Leiterbahnen besteht."""
    import heapq
    bahnen = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetNetname() == netz]
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == netz]
    pads = {}
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            if pd.GetNetname() == netz and pd.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                pads[(fp.GetReference(), pd.GetNumber())] = pd
    kanten = defaultdict(list)

    def verbinde(a, b, r, l, b_mm, lage):
        kanten[a].append((b, r, l, b_mm, lage))
        kanten[b].append((a, r, l, b_mm, lage))
    # Punkte auf jeder Bahn sammeln: eigene Enden, Enden anderer Bahnen derselben Lage, Durchkontaktierungen
    enden = [(t.GetLayer(), (t.GetStart().x, t.GetStart().y)) for t in bahnen] + \
            [(t.GetLayer(), (t.GetEnd().x, t.GetEnd().y)) for t in bahnen]
    for t in bahnen:
        lg = t.GetLayer()
        a, b = t.GetStart(), t.GetEnd()
        seg = pcbnew.SEG(a, b)
        punkte = {(a.x, a.y), (b.x, b.y)}
        for l2, q in enden:
            if l2 == lg and seg.Distance(pcbnew.VECTOR2I(*q)) <= 1000:
                punkte.add(q)
        for v in vias:
            q = (v.GetPosition().x, v.GetPosition().y)
            if seg.Distance(pcbnew.VECTOR2I(*q)) <= 1000:
                punkte.add(q)
        d = math.hypot(b.x - a.x, b.y - a.y) or 1
        reihe = sorted(punkte, key=lambda q: ((q[0] - a.x) * (b.x - a.x) + (q[1] - a.y) * (b.y - a.y)) / d)
        w = mm(t.GetWidth())
        for p1, p2 in zip(reihe, reihe[1:]):
            l = math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 1e6
            verbinde(("P", lg, p1), ("P", lg, p2), RHO_CU * l / 1000.0 / (w * CU_DICKE), l, w, pcbnew.LayerName(lg))
    knoten_alle = {k for k in kanten}
    for v in vias:
        q = (v.GetPosition().x, v.GetPosition().y)
        for lg in LAGEN:
            if ("P", lg, q) in knoten_alle:
                verbinde(("V", q), ("P", lg, q), R_VIA_SCHAETZ / 2, 0.0, None, "Durchkontaktierung")
    for key, pd in pads.items():
        for k in knoten_alle:
            if k[0] == "P" and pd.IsOnLayer(k[1]) and pd.GetEffectiveShape(k[1]).Collide(pcbnew.VECTOR2I(*k[2]), 0):
                verbinde(("PAD",) + key, k, 0.0, 0.0, None, "Pad")
    erg = {}
    for ziel in ziele:
        start_k, ziel_k = ("PAD",) + start, ("PAD",) + ziel
        best = {start_k: 0.0}
        vor = {}
        heap = [(0.0, 0, start_k)]
        zaehler = 1
        while heap:
            r, _, k = heapq.heappop(heap)
            if k == ziel_k:
                break
            if r > best.get(k, float("inf")):
                continue
            for k2, rk, l, w, lage in kanten.get(k, []):
                if r + rk < best.get(k2, float("inf")):
                    best[k2] = r + rk
                    vor[k2] = (k, rk, l, w, lage)
                    heapq.heappush(heap, (r + rk, zaehler, k2))
                    zaehler += 1
        if ziel_k not in best:
            erg[ziel] = None
            continue
        r_bahn, laenge, breiten, nvia, je_lage = 0.0, 0.0, [], 0, defaultdict(float)
        k = ziel_k
        while k != start_k:
            k0, rk, l, w, lage = vor[k]
            if w is not None:
                r_bahn += rk
                laenge += l
                breiten.append(w)
                je_lage[lage] += l
            elif lage == "Durchkontaktierung" and k[0] == "V":
                nvia += 1
            k = k0
        erg[ziel] = (r_bahn, laenge, min(breiten) if breiten else None, nvia, dict(je_lage))
    return erg


def vf(i):
    """vF des 1N5817 als obere Grenze, logarithmisch zwischen 0,1 A und 1,0 A interpoliert (S8)."""
    return VF_01 + (VF_10 - VF_01) * math.log10(i / 0.1)


def main():
    for p in (PCB, PRO, NETLIST, DRC, SES, REGELN, SPERR):
        if not os.path.exists(p):
            print("FEHLER: Eingabe fehlt:", p)
            return 3
    with open(DRC, encoding="utf-8") as fh:
        drc = json.load(fh)
    with open(PRO, encoding="utf-8") as fh:
        pro = json.load(fh)
    regeln = {(r["Groesse"], r["Objekt"]): r for r in lese_csv(REGELN)}
    sperr = lese_csv(SPERR)
    board = pcbnew.LoadBoard(PCB)
    # Umriss aus den Endpunkten der Edge.Cuts-Linien (GetBoardEdgesBoundingBox enthält die halbe Linienbreite)
    ex, ey = [], []
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            for p in (d.GetStart(), d.GetEnd()):
                ex.append(p.x)
                ey.append(p.y)
    ux1, uy1, ux2, uy2 = min(ex), min(ey), max(ex), max(ey)
    ox, oy = mm(ux1), mm(uy1)

    def P(v):
        return mm(v.x) - ox, mm(v.y) - oy

    L = ["# Routing Knotenplatine CAN-Lernprüfstand (Stufe 4)", "",
         "Erzeugt von `knoten/scripts/check_routing.py` mit KiCad %s. Platine aus `gen_pcb.py` (Platzierung) und "
         "`gen_routing.py` (SES-Import, GND-Fläche). Koordinaten platinenbezogen: Ursprung linke obere Ecke, "
         "x nach rechts, y nach unten, in mm." % pcbnew.GetBuildVersion(), "", "@@ERGEBNIS@@", ""]

    # ------------------------------------------------------------ Freerouting
    with open(SES, "rb") as fh:
        ses_sha = hashlib.sha256(fh.read()).hexdigest()
    lauf = open(BEZUG, encoding="utf-8").read().strip() if os.path.exists(BEZUG) else "?"
    dsn_ref = os.path.join(FR, lauf, "CAN_Lernpruefstand.dsn")
    if not os.path.exists(dsn_ref) or not os.path.exists(DSN_BEZUG):
        print("FEHLER: Eingabe-DSN des Bezugslaufs oder reports/DSN_BEZUG.md fehlt")
        return 3
    with open(dsn_ref, "rb") as fh:
        dsn_sha = hashlib.sha256(fh.read()).hexdigest()
    with open(DSN_BEZUG, encoding="utf-8") as fh:
        dsn_erg = next((z for z in fh.read().splitlines() if z.startswith("**Ergebnis:")), "")
    if "gleich bis auf Bauteilumrisse" not in dsn_erg:
        fehler.append("DSN der Platzierung weicht von der Eingabe des Bezugslaufs ab (DSN_BEZUG.md)")
    L += ["## Freerouting", "",
          "| | |", "|---|---|",
          "| Bezugsstand | `knoten/reports/freerouting/CAN_Lernpruefstand.ses` (SHA-256 `%s`) |" % ses_sha,
          "| aus Lauf | `knoten/reports/freerouting/%s/` (Aufruf, Version, Protokoll in `LAUF.md`, `freerouting.log`) |" % lauf,
          "| Werkzeug | Freerouting 2.5.0, `~/Werkzeuge/freerouting/freerouting-2.5.0.jar`, SHA-256 "
          "`f6f51bb02245e8e717f9359bd260cc9c5c0b1bc0acc8b7cb2cd5b8ffeb5de3c7`, Java 25 (Temurin) |",
          "| Eingabe-DSN des Bezugslaufs | `knoten/reports/freerouting/%s/CAN_Lernpruefstand.dsn` (SHA-256 `%s`) |" % (
              lauf, dsn_sha),
          "| DSN der aktuellen Platzierung | %s (`reports/DSN_BEZUG.md`) |" % dsn_erg.replace("**", "").replace(
              "Ergebnis: ", ""), "",
          "**Gültigkeit der Leiterbahnen:** Belegt wird sie an der fertigen Platine, durch den DRC (alle Prüfungen, "
          "alle Schweregrade, mit Schaltplanabgleich) und den Vergleich jedes Pads mit der Netzliste in diesem Bericht, "
          "nicht durch einen erneuten Routing-Lauf. Die SES-Datei aus %s (V0.2) bleibt Bezugsstand; die SES von V0.1 "
          "(lauf_2) gilt nicht mehr. `build_routing.sh` prüft bei jedem Build, dass die DSN der aktuellen Platzierung "
          "gleich der Eingabe des Bezugslaufs ist (ausgenommen nur die `outline`-Einträge der Bauteilbilder), und "
          "bricht bei jeder anderen Abweichung ab." % lauf, ""]

    # ------------------------------------------------------------ DRC
    sev = pro["board"]["design_settings"].get("rule_severities", {})
    ign = sorted(k for k, v in sev.items() if v == "ignore")
    excl = pro["board"]["design_settings"].get("drc_exclusions", [])
    v_excl = [v for v in drc.get("violations", []) if v.get("excluded")]
    drc_zeilen = [("Verstöße", len(drc.get("violations", []))), ("unverbundene Verbindungen", len(drc.get("unconnected_items", []))),
                  ("Abweichungen Schaltplan–Platine", len(drc.get("schematic_parity", []))),
                  ("ausgeblendete Prüfungen (ignored_checks)", len(drc.get("ignored_checks", []))),
                  ("Prüfungen auf „ignore“ in der Projektdatei", len(ign)),
                  ("Ausnahmen (drc_exclusions, excluded)", len(excl) + len(v_excl))]
    for name, n in drc_zeilen:
        if n:
            fehler.append("DRC: %s = %d" % (name, n))
    L += ["## DRC (kicad-cli %s, --schematic-parity --severity-all)" % drc.get("kicad_version", "?"), "",
          "| Prüfung | Anzahl | Soll |", "|---|---|---|"]
    L += ["| %s | %d | 0 |" % z for z in drc_zeilen]
    L += [""]

    # ------------------------------------------------------------ Pads gegen Netzliste
    soll = soll_netze()
    ist = defaultdict(list)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                ist[(fp.GetReference(), p.GetNumber())].append(p.GetNetname())

    def sk(k):
        kopf = k[0].rstrip("0123456789")
        return (kopf, int(k[0][len(kopf):] or 0), int(k[1]) if k[1].isdigit() else 0)
    pad_zeilen, n_pad_fehler = [], 0
    for k in sorted(set(soll) | set(ist), key=sk):
        s, i = soll.get(k, "–"), sorted(set(ist.get(k, [])))
        ok = len(i) == 1 and i[0] == s
        n_pad_fehler += not ok
        pad_zeilen.append("| %s-%s | %s | %s | %d | %s |" % (k[0], k[1], s, ", ".join(i) or "–", len(ist.get(k, [])),
                                                            "ja" if ok else "**nein**"))
    if n_pad_fehler:
        fehler.append("Pads gegen Netzliste: %d Abweichungen" % n_pad_fehler)
    L += ["## Pads gegen Netzliste", "",
          "%d Pins der Netzliste, %d Kupfer-Pads auf der Platine (S1 hat je Pin zwei Pads). Ergebnis: %s." % (
              len(soll), sum(len(v) for v in ist.values()), "alle stimmen" if not n_pad_fehler else
              "**%d Abweichungen**" % n_pad_fehler), "",
          "| Pin | Netz Soll (Netzliste) | Netz Ist (Pad) | Pads | stimmt |", "|---|---|---|---|---|"] + pad_zeilen + [""]

    # ------------------------------------------------------------ Netzklassen, Breiten, Durchkontaktierungen
    versorgung = set(regeln[("Netze", "Versorgung")]["Soll"].split())
    breite_soll = {"Default": float(regeln[("Leiterbahnbreite", "Default")]["Soll"]),
                   "Versorgung": float(regeln[("Leiterbahnbreite", "Versorgung")]["Soll"])}
    via_d = float(regeln[("Durchkontaktierung Durchmesser", "alle Netze")]["Soll"])
    via_b = float(regeln[("Durchkontaktierung Bohrung", "alle Netze")]["Soll"])
    via_r = float(regeln[("Durchkontaktierung Restring", "alle Netze")]["Soll"])
    bahnen = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    if any(t.GetClass() not in ("PCB_TRACK", "PCB_VIA") for t in board.GetTracks()):
        fehler.append("unerwartete Leiterbahn-Art (Bogen o. ä.)")
    netze = sorted({n for n in soll.values()} | {t.GetNetname() for t in board.GetTracks()})
    je_netz = {}
    breite_fehler = []
    for n in netze:
        kl_soll = "Versorgung" if n in versorgung else "Default"
        tb = [t for t in bahnen if t.GetNetname() == n]
        kl_ist = sorted({t.GetNetClassName() for t in tb}) or [
            board.FindNet(n).GetNetClassName() if board.FindNet(n) else "–"]
        laenge = defaultdict(float)
        for t in tb:
            laenge[t.GetLayerName()] += mm(t.GetLength())
            if abs(mm(t.GetWidth()) - breite_soll[kl_soll]) > 1e-6:
                breite_fehler.append("%s %s %.4f mm" % (n, t.GetLayerName(), mm(t.GetWidth())))
        breiten = sorted({round(mm(t.GetWidth()), 4) for t in tb})
        nv = sum(1 for v in vias if v.GetNetname() == n)
        je_netz[n] = (kl_soll, kl_ist, laenge, breiten, nv, len(tb))
        if kl_ist != [kl_soll]:
            fehler.append("Netzklasse %s: Soll %s, Ist %s" % (n, kl_soll, kl_ist))
    if breite_fehler:
        fehler.append("Leiterbahnbreite weicht von der Netzklasse ab: %d Stück" % len(breite_fehler))
    via_fehler = [v for v in vias if abs(mm(v.GetWidth(pcbnew.F_Cu)) - via_d) > 1e-6 or abs(mm(v.GetWidth(pcbnew.B_Cu)) - via_d) > 1e-6
                  or abs(mm(v.GetDrillValue()) - via_b) > 1e-6 or (mm(v.GetWidth(pcbnew.F_Cu)) - mm(v.GetDrillValue())) / 2 < via_r - 1e-6]
    if via_fehler:
        fehler.append("Durchkontaktierungen nicht %.2f/%.2f mm: %d" % (via_d, via_b, len(via_fehler)))
    gesamt = sum(sum(v[2].values()) for v in je_netz.values())
    L += ["## Je Netz", "",
          "Länge = Summe der Leiterbahnlängen (ohne Pads und Fläche). Breite Soll: Default %.2f mm, Versorgung %.2f mm "
          "(%s)." % (breite_soll["Default"], breite_soll["Versorgung"], ", ".join(sorted(versorgung))), "",
          "| Netz | Netzklasse Soll | Netzklasse Ist | Länge F.Cu | Länge B.Cu | Länge gesamt | Lagen | Breiten Ist | "
          "Durchkontaktierungen | Breite = Klasse |", "|---|---|---|---|---|---|---|---|---|---|"]
    for n in netze:
        kl_soll, kl_ist, laenge, breiten, nv, nt = je_netz[n]
        lagen = "+".join(l for l in ("F.Cu", "B.Cu") if laenge.get(l)) or "–"
        ok = all(abs(b - breite_soll[kl_soll]) < 1e-6 for b in breiten)
        L.append("| %s | %s | %s | %.2f | %.2f | %.2f | %s | %s | %d | %s |" % (
            n, kl_soll, ", ".join(kl_ist), laenge.get("F.Cu", 0), laenge.get("B.Cu", 0), sum(laenge.values()), lagen,
            ", ".join("%.2f" % b for b in breiten) or "–", nv, "ja" if ok else "**nein**"))
    L += ["| **Summe** | | | %.2f | %.2f | %.2f | | | %d | |" % (
        sum(v[2].get("F.Cu", 0) for v in je_netz.values()), sum(v[2].get("B.Cu", 0) for v in je_netz.values()),
        gesamt, len(vias)), ""]
    L += ["%d Leiterbahnstücke, %d Durchkontaktierungen. Durchkontaktierungen: Soll Ø %.2f mm, Bohrung %.2f mm, Restring "
          "≥ %.2f mm – %s." % (len(bahnen), len(vias), via_d, via_b, via_r,
                               "alle eingehalten" if not via_fehler else "**%d abweichend**" % len(via_fehler)), ""]
    for v in vias:
        x, y = P(v.GetPosition())
        L.append("- Durchkontaktierung %s bei (%.2f | %.2f): Ø %.2f mm, Bohrung %.2f mm, Restring %.3f mm" % (
            v.GetNetname(), x, y, mm(v.GetWidth(pcbnew.F_Cu)), mm(v.GetDrillValue()),
            (mm(v.GetWidth(pcbnew.F_Cu)) - mm(v.GetDrillValue())) / 2))
    if breite_fehler:
        L += ["", "Abweichende Breiten: " + "; ".join(breite_fehler)]
    L += [""]

    # ------------------------------------------------------------ V0.2: Weg J6 bis CAN-Modul (S8)
    W, strecken = [], []
    for netz, start, ziele in WEG_HIN:
        e = weg(board, netz, start, ziele)
        gueltig = {z: v for z, v in e.items() if v is not None}
        for z in ziele:
            v = e[z]
            W.append("| %s | %s-%s → %s-%s | %s | %s | %s | %s | %s |" % (
                netz, start[0], start[1], z[0], z[1],
                *(("%.2f" % v[1], "%.2f" % (v[2] or 0), ", ".join("%s %.2f" % kv for kv in sorted(v[4].items())),
                   "%d" % v[3], "%.4f" % (v[0] + v[3] * R_VIA_SCHAETZ)) if v else ("–",) * 5)))
        if not gueltig:
            fehler.append("V0.2 Weg %s %s-%s: keine Leiterbahn zum Ziel" % (netz, *start))
            continue
        z_best = min(gueltig, key=lambda z: gueltig[z][0] + gueltig[z][3] * R_VIA_SCHAETZ)
        strecken.append((netz, start, z_best, gueltig[z_best]))
    netz_r, ziele_r, start_r = WEG_RUECK
    rueck = {}
    for z in ziele_r:
        v = weg(board, netz_r, z, [start_r])[start_r]
        rueck[z] = v
        W.append("| %s | %s-%s → %s-%s | %s | %s | %s | %s | %s |" % (
            netz_r, z[0], z[1], start_r[0], start_r[1],
            *(("%.2f" % v[1], "%.2f" % (v[2] or 0), ", ".join("%s %.2f" % kv for kv in sorted(v[4].items())),
               "%d" % v[3], "%.4f" % (v[0] + v[3] * R_VIA_SCHAETZ)) if v else ("–",) * 5)))
    rg = {z: v for z, v in rueck.items() if v is not None}
    if rg:
        z_r = min(rg, key=lambda z: rg[z][0] + rg[z][3] * R_VIA_SCHAETZ)
        strecken.append((netz_r, z_r, start_r, rg[z_r]))
    else:
        fehler.append("V0.2 Rückweg GND: keine Leiterbahn von J2-2/J2-8 nach J6-2")
    r_ges = sum(v[0] + v[3] * R_VIA_SCHAETZ for _, _, _, v in strecken)
    l_ges = sum(v[1] for _, _, _, v in strecken)
    b_min = min(v[2] for _, _, _, v in strecken if v[2] is not None) if strecken else float("nan")
    n_via = sum(v[3] for _, _, _, v in strecken)
    ok_r = len(strecken) == 4 and r_ges <= R_WEG_MAX
    if not ok_r:
        fehler.append("V0.2 Weg J6 bis Modul: Widerstand %.4f Ω über dem Rechenwert %.3f Ω aus S8 (anhalten, Punkt 46a)"
                      % (r_ges, R_WEG_MAX))
    speise = next((z for n, _, z, _ in strecken if n == "5V"), None)
    L += ["## V0.2: Weg J6 bis CAN-Modul (S8)", "",
          "Stromweg nach F12: J6-1 (5V_EXT) → D1 → 5V_D1 → JP4 → Netz 5V → VCC des CAN-Moduls, zurück über GND vom "
          "Modul nach J6-2. Je Strecke der Weg mit dem kleinsten Widerstand über die Leiterbahnen des Netzes, Pads ohne "
          "Länge (auch Lötaugen anderer Bauteile desselben Netzes, sie sind Kupfer). Widerstand der Bahnen mit ρ = %.4f Ω mm²/m und %.0f µm Kupfer "
          "(S8), Durchkontaktierungen mit je %.1f mΩ (Einschätzung). Der Rückweg zählt nur GND-Leiterbahnen; die "
          "GND-Fläche unten liegt parallel und senkt den Widerstand nur (obere Grenze)." % (
              RHO_CU, CU_DICKE * 1000, R_VIA_SCHAETZ * 1000), "",
          "| Netz | Strecke | Länge (mm) | kleinste Breite (mm) | Länge je Lage (mm) | Durchkontaktierungen | R (Ω) |",
          "|---|---|---|---|---|---|---|"] + W + ["",
          "Gespeist wird das Modul über %s-%s (%s): der Weg mit dem kleineren Widerstand ab JP4-2. Der Rückweg "
          "beginnt an %s-%s. Modul-K1 und Modul-K2 sind auf dem Modul verbunden (S3); der jeweils andere Anschluss "
          "liegt parallel und senkt den Widerstand nur." % (
              speise[0] if speise else "?", speise[1] if speise else "?",
              "Modul-K1-1" if speise == ("J2", "7") else "Modul-K2-1",
              strecken[-1][1][0] if rg else "?", strecken[-1][1][1] if rg else "?"), "",
          "| Größe | Ist | Rechenwert S8 | eingehalten |", "|---|---|---|---|",
          "| Länge hin und zurück (Bahnen) | %.1f mm | 120 mm | %s |" % (l_ges, "ja" if l_ges <= 120 else "nein"),
          "| kleinste Breite auf dem Weg | %.2f mm | 0,5 mm | %s |" % (b_min, "ja" if b_min >= 0.5 - 1e-6 else "**nein**"),
          "| Durchkontaktierungen auf dem Weg | %d | – | – |" % n_via,
          "| Widerstand des Wegs | %.4f Ω | ≤ %.3f Ω | %s |" % (r_ges, R_WEG_MAX, "ja" if ok_r else "**nein**"), ""]
    # Spannung am Modul (S8 mit dem gerouteten Weg)
    S8 = ["| Fall | Strom | vF höchstens | " + " | ".join("U_J6 = %.2f V" % u for u in U_J6) + " |",
          "|---|---|---|" + "---|" * len(U_J6)]
    u_min = {}
    for name, i in STROM:
        S8.append("| %s | %.2f A | %.3f V | %s |" % (name, i, vf(i), " | ".join(
            "%.2f V" % (u - vf(i) - i * (R_JP4 + r_ges)) for u in U_J6)))
        u_min[name] = U_MODUL_MIN + vf(i) + i * (R_JP4 + r_ges)
    L += ["Spannung am CAN-Modul nach S8 mit dem gerouteten Weg: U_K2 = U_J6 − vF − I · (%.1f Ω + %.4f Ω) "
          "(JP4 Rechenwert + Weg). vF als obere Grenze, logarithmisch zwischen 0,1 A und 1,0 A (Nr. 33 S. 2)." % (
              R_JP4, r_ges), ""] + S8 + ["",
          "Mindestspannung an J6 für %.1f V am Modul: %s. Mit dem Rechenwert 0,118 Ω waren es 4,87 V und 5,01 V (S8)." % (
              U_MODUL_MIN, ", ".join("%.3f V (%s)" % (u, n) for n, u in u_min.items())), ""]

    # ------------------------------------------------------------ Kupferelemente je Lage
    zonen = [z for z in board.Zones() if not z.GetIsRuleArea()]
    regelbereiche = [z for z in board.Zones() if z.GetIsRuleArea()]
    kupfer = []                            # (Lage, Netz, Beschreibung, SHAPE, BBox, Art)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue
            for lg in LAGEN:
                if p.IsOnLayer(lg):
                    kupfer.append((lg, p.GetNetname(), "Pad %s-%s" % (fp.GetReference(), p.GetNumber()),
                                   p.GetEffectiveShape(lg), p.GetBoundingBox(), "Pad"))
    for t in board.GetTracks():
        for lg in LAGEN:
            if t.IsOnLayer(lg):
                art = "Durchkontaktierung" if t.GetClass() == "PCB_VIA" else "Leiterbahn"
                kupfer.append((lg, t.GetNetname(), "%s %s" % (art, t.GetNetname()), t.GetEffectiveShape(lg),
                               t.GetBoundingBox(), art))
    for z in zonen:
        for lg in LAGEN:
            if z.IsOnLayer(lg) and z.GetFilledPolysList(lg).OutlineCount():
                kupfer.append((lg, z.GetNetname(), "Fläche %s" % z.GetZoneName(), z.GetEffectiveShape(lg),
                               z.GetBoundingBox(), "Fläche"))

    # kleinster Abstand zwischen Kupfer verschiedener Netze auf derselben Lage
    min_ab = (None, "", "")
    for i in range(len(kupfer)):
        a = kupfer[i]
        for b in kupfer[i + 1:]:
            if a[0] != b[0] or a[1] == b[1] or not bbox_nah(a[4], b[4]):
                continue
            d = abstand(a[3], b[3])
            if d is not None and (min_ab[0] is None or d < min_ab[0]):
                min_ab = (d, "%s ↔ %s" % (a[2], b[2]), pcbnew.LayerName(a[0]))
    ab_soll = float(regeln[("Abstand", "Default")]["Soll"])
    if min_ab[0] is None or min_ab[0] < ab_soll - TOL:
        fehler.append("kleinster Abstand %s < %.2f mm" % (min_ab[0], ab_soll))

    # Kupfer zur Kante
    kante_soll = float(regeln[("Kupfer zur Kante", "Umriss")]["Soll"])
    ecken = [(ux1, uy1), (ux2, uy1), (ux2, uy2), (ux1, uy2)]
    kanten = [pcbnew.SEG(pcbnew.VECTOR2I(*a), pcbnew.VECTOR2I(*b)) for a, b in zip(ecken, ecken[1:] + ecken[:1])]
    min_kante = (None, "")
    for k in kupfer:
        for s in kanten:
            d = abstand_seg(k[3], s)
            if d is not None and (min_kante[0] is None or d < min_kante[0]):
                min_kante = (d, "%s (%s)" % (k[2], pcbnew.LayerName(k[0])))
    if min_kante[0] is not None and min_kante[0] < kante_soll - TOL:
        fehler.append("Kupfer zur Kante %.3f < %.2f mm" % (min_kante[0], kante_soll))

    # kleinste Breite
    min_breite = min((mm(t.GetWidth()), t.GetNetname(), t.GetLayerName()) for t in bahnen)
    L += ["## Kleinster Abstand und kleinste Breite", "",
          "Gemessen an den Kupferformen der Platine (Pads, Leiterbahnen, Durchkontaktierungen, gefüllte Fläche), "
          "1 µm genau. Abstand nur zwischen verschiedenen Netzen auf derselben Lage.", "",
          "| Größe | Ist | zwischen / an | Lage | Soll |", "|---|---|---|---|---|",
          "| kleinster Abstand Kupfer–Kupfer | %.3f mm | %s | %s | ≥ %.2f mm |" % (
              min_ab[0] if min_ab[0] is not None else float("nan"), min_ab[1], min_ab[2], ab_soll),
          "| kleinste Leiterbahnbreite | %.3f mm | %s | %s | ≥ %.2f mm (Klasse) |" % (
              min_breite[0], min_breite[1], min_breite[2], breite_soll["Default"]),
          "| kleinster Abstand Kupfer–Kante | %.3f mm | %s | – | ≥ %.2f mm |" % (
              min_kante[0] if min_kante[0] is not None else float("nan"), min_kante[1], kante_soll)]
    for z in zonen:
        L.append("| kleinste Stegbreite Fläche %s (Füllparameter) | %.3f mm | Wärmefallen-Steg %.3f mm | %s | ≥ %.2f mm |" % (
            z.GetZoneName(), mm(z.GetMinThickness()), mm(z.GetThermalReliefSpokeWidth()), pcbnew.LayerName(z.GetLayer()),
            breite_soll["Default"]))
        if mm(z.GetMinThickness()) < breite_soll["Default"] - 1e-6:
            fehler.append("Stegbreite Fläche < kleinste Leiterbahnbreite")
    L += [""]

    # ------------------------------------------------------------ Sperrflächen
    L += ["## Sperrflächen", "",
          "Regelbereiche auf F.Cu und B.Cu (keine Leiterbahn, keine Durchkontaktierung, keine Fläche). Gemessen: "
          "kleinster Abstand von Kupfer (Leiterbahn, Durchkontaktierung, Fläche, fremdes Pad) zur Kreismitte.", "",
          "| Name | Mitte | Soll r ≥ | nächstes Kupfer | Abstand zur Mitte | frei |", "|---|---|---|---|---|---|"]
    for s in sperr:
        if s["Art"] != "Sperrkreis Radius":
            continue
        cx, cy, r = float(s["x"]), float(s["y"]), float(s["Mass"])
        c = pcbnew.VECTOR2I(nm(cx + ox), nm(cy + oy))
        best = (None, "")
        for k in kupfer:
            d = k[3].Distance(c) / 1e6 if hasattr(k[3], "Distance") else None
            if d is not None and (best[0] is None or d < best[0]):
                best = (d, "%s (%s)" % (k[2], pcbnew.LayerName(k[0])))
        ok = best[0] is not None and best[0] >= r - TOL
        if not ok:
            fehler.append("Sperrfläche %s: Kupfer %.3f mm von der Mitte" % (s["Name"], best[0] or -1))
        L.append("| %s | (%.2f \\| %.2f) | %.2f | %s | %.3f | %s |" % (s["Name"], cx, cy, r, best[1], best[0] or -1,
                                                                    "ja" if ok else "**nein**"))
    n_ra = len(regelbereiche)
    ok_ra = all(z.GetDoNotAllowTracks() and z.GetDoNotAllowVias() and z.GetDoNotAllowZoneFills()
                and z.IsOnLayer(pcbnew.F_Cu) and z.IsOnLayer(pcbnew.B_Cu) for z in regelbereiche) and n_ra == 9
    if not ok_ra:
        fehler.append("Regelbereiche: %d statt 9 oder Sperren unvollständig" % n_ra)
    L += ["", "%d Regelbereiche auf der Platine (5 Kreise, 4 Kantenstreifen à %.2f mm), alle sperren Leiterbahnen, "
          "Durchkontaktierungen und Flächen auf beiden Lagen: %s." % (n_ra, kante_soll, "ja" if ok_ra else "**nein**"), ""]

    # ------------------------------------------------------------ GND-Fläche
    L += ["## GND-Fläche", ""]
    gz = [z for z in zonen if z.GetNetname() == "GND"]
    if len(gz) != 1 or gz[0].GetLayer() != pcbnew.B_Cu or len(zonen) != 1:
        fehler.append("GND-Fläche: Soll genau eine auf B.Cu, Ist %d Flächen" % len(zonen))
    for z in gz:
        fp_set = z.GetFilledPolysList(pcbnew.B_Cu)
        gnd_items = [k for k in kupfer if k[0] == pcbnew.B_Cu and k[1] == "GND" and k[5] != "Fläche"]
        insel_zeilen = []
        for i in range(fp_set.OutlineCount()):
            teil = pcbnew.SHAPE_POLY_SET()
            teil.AddOutline(fp_set.Outline(i))
            for h in range(fp_set.HoleCount(i)):
                teil.AddHole(fp_set.Hole(i, h))
            anschl = [k[2] for k in gnd_items if teil.Collide(k[3], nm(0.001))]
            flaeche = teil.Area() / 1e12
            insel_zeilen.append("| %d | %.1f mm² | %d | %s |" % (i + 1, flaeche, len(anschl), ", ".join(sorted(set(
                a for a in anschl if a.startswith("Pad")))) or "–"))
            if not anschl:
                fehler.append("GND-Fläche Teil %d ohne Anschluss (Insel)" % (i + 1))
        gnd_pads = [k for k in gnd_items if k[5] == "Pad"]
        L += ["Fläche „%s“ auf %s, Netz GND, Abstand %.2f mm, kleinste Stegbreite %.2f mm, Anschluss der Pads: %s "
              "(Spalt %.2f mm, Steg %.2f mm), Inseln entfernen: %s. %d GND-Pads auf B.Cu." % (
                  z.GetZoneName(), pcbnew.LayerName(z.GetLayer()), mm(z.GetLocalClearance() or 0), mm(z.GetMinThickness()),
                  "Wärmefalle" if z.GetPadConnection() == pcbnew.ZONE_CONNECTION_THERMAL else "**andere**",
                  mm(z.GetThermalReliefGap()), mm(z.GetThermalReliefSpokeWidth()),
                  "immer" if z.GetIslandRemovalMode() == pcbnew.ISLAND_REMOVAL_MODE_ALWAYS else "**nein**",
                  len(gnd_pads)), "",
              "| Teilfläche | Fläche | berührte GND-Elemente | davon Pads |", "|---|---|---|---|"] + insel_zeilen + [""]
        if z.GetPadConnection() != pcbnew.ZONE_CONNECTION_THERMAL:
            fehler.append("GND-Pads nicht über Wärmefallen angebunden")

    # ------------------------------------------------------------ Bestückungsdruck nicht auf Pads
    silk = []
    for d in board.GetDrawings():
        if d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            silk.append((d, "Platine"))
    for fp in board.GetFootprints():
        for g in fp.GraphicalItems():
            if g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                silk.append((g, fp.GetReference()))
        for f in fp.GetFields():
            if f.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and f.IsVisible():
                silk.append((f, fp.GetReference()))
    pads = [k for k in kupfer if k[5] == "Pad"]
    min_silk = (None, "")
    n_auf = 0
    nah = {}
    for g, wer in silk:
        lg = pcbnew.F_Cu if g.GetLayer() == pcbnew.F_SilkS else pcbnew.B_Cu
        sg = g.GetEffectiveShape(g.GetLayer())
        for k in pads:
            if k[0] != lg or not bbox_nah(g.GetBoundingBox(), k[4], 1.0):
                continue
            d = abstand(sg, k[3], 1.0)
            if d is None:
                continue
            if d == 0:
                n_auf += 1
            txt = g.GetText() if hasattr(g, "GetText") else g.GetFriendlyName()
            if d < SILK_PAD - TOL:
                key = (wer, txt, k[2])
                nah[key] = min(d, nah.get(key, d))
            if min_silk[0] is None or d < min_silk[0]:
                min_silk = (d, "„%s“ (%s) ↔ %s" % (txt, wer, k[2]))
    if n_auf:
        fehler.append("Bestückungsdruck auf Pads: %d" % n_auf)
    L += ["## Bestückungsdruck", "",
          "%d Elemente auf dem Bestückungsdruck gegen %d Pads geprüft. Bestückungsdruck auf einem Pad: %d. Kleinster "
          "Abstand Bestückungsdruck–Pad: %s mm (%s); Soll ≥ %.2f mm (Anforderungen, Fertigung: „Bestückungsdruck zu "
          "Pad“, von JLCPCB übernommen). Der DRC von KiCad meldet Abstände darunter nicht." % (
              len(silk), len(pads), n_auf, "%.3f" % min_silk[0] if min_silk[0] is not None else "> 1",
              min_silk[1] or "–", SILK_PAD), ""]
    if nah:
        fehler.append("Bestückungsdruck näher als %.2f mm an Pads: %d Stellen (Bestand aus Stufe 3, Footprint-Kopien; "
                      "der DRC von KiCad prüft das nicht)" % (SILK_PAD, len(nah)))
        L += ["Stellen unter %.2f mm (Abstand Bestückungsdruck–Kupfer des Pads; Bestand der freigegebenen Platzierung, "
              "durch das Routing nicht verändert):" % SILK_PAD, "",
              "| Footprint | Element | Pad | Abstand |", "|---|---|---|---|"]
        L += ["| %s | %s | %s | %.3f mm |" % (k[0], k[1], k[2], v) for k, v in sorted(nah.items(), key=lambda x: x[1])]
        L += [""]

    # ------------------------------------------------------------ Platzierung unverändert
    try:
        alt = subprocess.run(["git", "show", "%s:%s" % FREIGABE], cwd=WURZEL, check=True, capture_output=True,
                             text=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        print("FEHLER: freigegebener Stand nicht lesbar:", e)
        return 3
    with open(PCB, encoding="utf-8") as fh:
        neu = fh.read()
    # pcbnew schreibt beim Speichern die Standard-Strichstärke ausgeblendeter Felder aus („(thickness 0.15)“).
    # Damit nur echte Änderungen zählen, durchläuft der freigegebene Stand dasselbe Laden/Speichern.
    tmp = tempfile.mkdtemp(prefix="freigabe_")
    try:
        with open(os.path.join(tmp, "a.kicad_pcb"), "w", encoding="utf-8") as fh:
            fh.write(alt)
        pcbnew.SaveBoard(os.path.join(tmp, "b.kicad_pcb"), pcbnew.LoadBoard(os.path.join(tmp, "a.kicad_pcb")))
        with open(os.path.join(tmp, "b.kicad_pcb"), encoding="utf-8") as fh:
            alt_norm = fh.read()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    fr, _, _ = stand_aus_text(alt)
    fn, gn, dn = stand_aus_text(neu)
    roh_diff = sorted(r for r in set(fr) | set(fn) if fr.get(r) != fn.get(r))
    fa, ga, da = stand_aus_text(alt_norm)
    fp_diff = sorted(r for r in set(fa) | set(fn) if fa.get(r) != fn.get(r))
    gr_diff = len(set(ga) ^ set(gn))
    if fp_diff or gr_diff or len(ga) != len(gn):
        fehler.append("Platzierung/Bestückungsdruck gegenüber %s verändert: Footprints %s, Grafik %d" % (
            FREIGABE[0], fp_diff, gr_diff))
    # gekürzter Druck: auf der Platine genau wie in der Bibliothekskopie (Nachweis Teilstück: LIBPRUEFUNG.md)
    druck_zeilen = []
    for ref in sorted(dn):
        lib = os.path.join(OUT, "CAN_Lernpruefstand.pretty", GEKUERZT[0] + ".kicad_mod")
        with open(lib, encoding="utf-8") as fh:
            dl = gekuerzter_druck(parse(fh.read()))
        gleich_lib = dn[ref] == dl
        geaendert = sum(1 for a, b in zip(da.get(ref, []), dn[ref]) if a != b)
        ok = gleich_lib and len(da.get(ref, [])) == len(dn[ref])
        if not ok:
            fehler.append("%s: Bestückungsdruck weicht von der Bibliothekskopie ab" % ref)
        druck_zeilen.append("| %s: Linien/Bögen auf F.SilkS | %d | %d (%d gekürzt, = Bibliothekskopie: %s) | %s |" % (
            ref, len(da.get(ref, [])), len(dn[ref]), geaendert, "ja" if gleich_lib else "nein",
            "ja (gekürzt, Entscheidung Nutzer)" if ok else "**nein**"))
    L += ["## Platzierung gegenüber dem freigegebenen Stand", "",
          "Vergleich mit `git show %s:%s` (Platzierung freigegeben, Stufe 3): jeder Footprint vollständig (Lage, Drehung, "
          "Pads, Netze, Bestückungsdruck, UUIDs) und jedes Grafik-/Textelement der Platine (`gr_*`: Umriss, "
          "Bestückungsdruck, 50-mm-Linie)." % FREIGABE, "",
          "| Vergleich | freigegeben | jetzt | gleich |", "|---|---|---|---|",
          "| Footprints | %d | %d | %s |" % (len(fa), len(fn), "ja" if not fp_diff else "**nein: %s**" % ", ".join(fp_diff)),
          "| Grafik- und Textelemente | %d | %d | %s |" % (len(ga), len(gn), "ja" if not gr_diff and len(ga) == len(gn)
                                                          else "**nein (%d)**" % gr_diff)] + druck_zeilen + ["",
          "Ausgenommen vom Footprint-Vergleich sind nur die Linien und Bögen im Bestückungsdruck von %s: Sie sind an den "
          "Enden gekürzt, damit sie mindestens %.2f mm von den Pads bleiben (Nutzer, 14.11.2026). Sie müssen der "
          "Bibliothekskopie entsprechen; dass diese nur Teilstücke der KiCad-Originale enthält und Pads, Bohrungen und "
          "Hof gleich sind, belegt `reports/LIBPRUEFUNG.md`." % (", ".join(sorted(dn)) or "–", SILK_PAD), "",
          "Verglichen wird mit dem freigegebenen Stand, nachdem pcbnew 10.0.8 ihn geladen und gespeichert hat. Ohne diesen "
          "Schritt unterscheiden sich %d Footprints nur darin, dass pcbnew die Standard-Strichstärke ausgeblendeter "
          "Felder als „(thickness 0.15)“ ausschreibt; ein bloßes Laden/Speichern des freigegebenen Stands erzeugt "
          "genau diese Zeilen." % len(roh_diff), "",
          "Neu gegenüber Stufe 3: %d Regelbereiche (Sperrflächen), %d Leiterbahnstücke, %d Durchkontaktierungen, "
          "%d Kupferfläche; Kommentar im Schriftfeld." % (n_ra, len(bahnen), len(vias), len(zonen)), ""]

    # ------------------------------------------------------------ Annahmen, Offen, Unterlagen
    L += ["## Festlegungen", "",
          "- Routing mit Freerouting per Skript, Handrouting in KiCad als Rückfallebene; durchgehende GND-Fläche auf "
          "der Unterseite (Nutzer, 14.11.2026).",
          "- Netzklassen Default 0,25/0,25 mm, Versorgung (5V, 3V3, GND; seit V0.2 auch 5V_EXT und 5V_D1, F12) "
          "0,5/0,25 mm; Durchkontaktierung 0,9 mm, "
          "Bohrung 0,4 mm, Restring 0,25 mm; unbeschichtetes Loch zu Kupfer 0,3 mm; Kupfer zur Kante 0,5 mm; "
          "keine Regel gelockert (Nutzer, 14.11.2026).",
          "- Freerouting routet alle Netze als Leiterbahnen, auch GND; danach GND-Fläche unten mit Wärmefallen, "
          "ohne Inseln (Nutzer, 14.11.2026).",
          "- Specctra-Austausch über pcbnew (ExportSpecctraDSN/ImportSpecctraSES), weil kicad-cli 10.0.8 ihn nicht "
          "kann (Nutzer, 14.11.2026).", "",
          "## Annahmen", ""]
    L += ["%d. %s" % (i + 1, a) for i, a in enumerate(ANNAHMEN)]
    L += ["", "## Offen", ""] + ["- " + o for o in OFFEN]
    L += ["", "## Unterlagen", "", "Alle Pfade relativ zum Projektwurzelverzeichnis.", "",
          "| Datei | Inhalt |", "|---|---|",
          "| `knoten/reports/ROUTING.md` | dieser Bericht |",
          "| `knoten/reports/CAN_Lernpruefstand_Routing_1zu1.pdf` | Ausdruck 1:1, 3 Seiten: Oberseite, Unterseite, "
          "beide Lagen übereinander, jeweils mit Bestückungsdruck; mit „Tatsächliche Größe“ drucken |",
          "| `knoten/reports/drc_routing.txt`, `drc_routing.json` | DRC der gerouteten Platine |",
          "| `knoten/reports/DSN_PRUEFUNG.md` | Regeln in der DSN gegen die Sollwerte |",
          "| `knoten/reports/DSN_BEZUG.md` | DSN der aktuellen Platzierung gegen die Eingabe des Bezugslaufs |",
          "| `knoten/reports/freerouting/CAN_Lernpruefstand.dsn` | DSN des letzten Freerouting-Laufs (= Eingabe von "
          "%s); geprüft in `DSN_PRUEFUNG.md` |" % lauf,
          "| `knoten/reports/freerouting/CAN_Lernpruefstand.ses` | SES-Bezugsstand |",
          "| `knoten/reports/freerouting/lauf_<n>/` | je Lauf: DSN, SES, Protokoll, Aufruf (`LAUF.md`), Import und DRC "
          "an der Kopie |",
          "| `knoten/reports/PLATZIERUNG.md` | Platzierung (Stufe 3) |", ""]
    erg = "**Ergebnis: %s** – %d Abweichungen." % ("BESTANDEN" if not fehler else "NICHT BESTANDEN", len(fehler))
    if fehler:
        erg += "\n\n" + "\n".join("- " + f for f in fehler)
    L[L.index("@@ERGEBNIS@@")] = erg
    with open(BERICHT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    print("Routingprüfung: %s – %d Abweichungen; Bericht: knoten/reports/ROUTING.md"
          % ("BESTANDEN" if not fehler else "NICHT BESTANDEN", len(fehler)))
    for f in fehler:
        print("  Abweichung:", f)
    return 0 if not fehler else 1


ANNAHMEN = [
    "Freiraum an Modul-H2 3,50 mm (Radius der Unterlegscheibe Ø 7 mm, die auf der Trägerplatine liegt; Anforderungen, "
    "„Platz für die Hülse“). Der Platzierungsbericht nennt nur den Freiraum an H1–H4 (2,89 mm); 3,50 mm ist der "
    "größere der beiden Werte aus dem Anforderungsdokument (Hülsenecke 2,89 mm, Scheibe 3,50 mm).",
    "Freiraum an H1–H4 2,89 mm (Hülsenecke 5,0/√3 = 2,887 mm, aufgerundet) wie im Platzierungsbericht; die Schraube "
    "DIN 84 (Kopf Ø 5,5 mm, Annahme aus Stufe 3) liegt darunter.",
    "Kupfer zur Kante: Specctra kennt keinen Kantenabstand. Damit Freerouting ihn einhält, liegt entlang jeder Kante "
    "ein Sperrstreifen in der Breite 0,5 mm (Regelbereich, beide Lagen). Freerouting hält zusätzlich seinen Abstand "
    "0,25 mm zum Streifen ein; die GND-Fläche hält den Kantenabstand über die Regel der Platine ein.",
    "Wärmefallen der GND-Fläche: Spalt 0,5 mm, Steg 0,5 mm (KiCad-Standard für den Spalt, Steg = Versorgungsbreite); "
    "Abstand der Fläche 0,25 mm, kleinste Stegbreite 0,25 mm (= Regeln aus Teil B).",
    "Freerouting-Einstellungen ohne Einfluss auf Platinenregeln: automatic_neckdown aus (sonst 75 % der Klassenbreite, "
    "Lauf 1), je Stufe ein Thread, höchstens 100 Durchgänge, Optimierer bis 0,5 % Verbesserung, Nutzungsdaten aus "
    "(-da), eigenes Einstellungsverzeichnis statt ~/Library/Application Support/freerouting.",
    "V0.2 (Lauf 5): --router.scoring.via_costs=30 statt der Vorgabe 50. Das sind Suchkosten des Routers für eine "
    "Durchkontaktierung, keine Platinenregel; Maße und Regeln der Durchkontaktierungen sind unverändert (DSN_PRUEFUNG.md, "
    "dieser Bericht). Mit 50 blieb in Lauf 3 MOSI J1-11 → J4-3 unverlegt, weil Freerouting 2.5.0 nach 10 Durchgängen "
    "ohne Verbesserung um 0,5 Punkte fest abbricht. Vollständig geroutet haben in den Versuchen nur via_costs 20 "
    "(9 Durchkontaktierungen, Lauf 4, ersetzt) und 28 bis 31 (je 3); 30 liegt in der Mitte dieses Bereichs und hält "
    "„so wenige Durchkontaktierungen wie möglich“ (Anforderungen, Fertigung) am besten ein. Alle Werte im Kommentar "
    "von run_freerouting.sh.",
    "Ab Werk führt Freerouting GND und VCC als Lagennetze mit verbilligten Durchkontaktierungen. Die Option dafür heißt "
    "in 2.5.0 router.scoring.plane_via_costs; die in Lauf 2 (V0.1) benutzte Schreibweise router.plane_via_costs hat "
    "Freerouting ignoriert. Lauf 4 setzt sie nicht.",
    "Ausdruck Unterseite: Ansicht von oben durch die Platine (nicht gespiegelt), damit sie deckungsgleich zur Oberseite "
    "liegt; Bestückungsdruck der Oberseite zur Orientierung auf allen drei Seiten.",
    "Platzierung, Bestückungsdruck und Regelwerte aus Stufe 3 unverändert; deren Annahmen gelten weiter "
    "(reports/PLATZIERUNG.md).",
    "V0.2, Weg J6 bis CAN-Modul: Widerstand nur der Leiterbahnen, R = ρ·L/(b·d) mit ρ = 0,0172 Ω mm²/m und d = 35 µm "
    "wie in S8; Pads gelten als Knoten ohne Länge. Durchkontaktierungen auf dem Weg sind mit je etwa 1,1 mΩ "
    "eingerechnet (Einschätzung, Wand 20 µm angenommen). Der Rückweg zählt nur die GND-Leiterbahnen: Die GND-Fläche "
    "liegt parallel dazu und senkt den Widerstand nur, der Wert ist also eine obere Grenze. Übergänge in J6, J2 und D1 "
    "sind wie in S8 nicht eingerechnet, JP4 mit dem Rechenwert 0,1 Ω.",
]
OFFEN = [
    "Passprobe: fertige Platine 1:1 ausdrucken, Linie nachmessen, XIAO und Modul auflegen (Abnahme). Aus den Dateien "
    "nicht ersetzbar.",
    "Ein neuer Freerouting-Lauf kann anders ausfallen; Bezugsstand ist die abgelegte SES-Datei.",
    "Punkte unter „Am realen Bauteil zu prüfen“ im Anforderungsdokument; Unterlegscheibe M3 1,0 mm ohne Bezugsquelle.",
    "Keine Fertigungsdaten (Gerber, Bohrdaten) erzeugt; keine Fertigungsfreigabe.",
]


if __name__ == "__main__":
    sys.exit(main())
