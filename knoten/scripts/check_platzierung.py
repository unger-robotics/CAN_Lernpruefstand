#!/usr/bin/env python3
"""Stufe 3 CAN-Lernprüfstand: Platzierung prüfen und Bericht schreiben.

Liest die Platine mit pcbnew (Ist) und vergleicht:
  - jedes Pad mit der Netzliste des Schaltplans (reports/netlist.net, unabhängig von gen_pcb.py gelesen)
  - Lage, Platinengröße, Abstand jedes Bauteils zur Kante, Freiraum um H1–H4
  - SPI-Verbindungen J1–J2 (Luftlinien: Länge, Kreuzungen)
  - Bestückungsdruck: Linie >= 0,15 mm, Schrift >= 1,0 mm, Strich >= 0,15 mm (alle Silk-Elemente der Platine)
  - DRC-Ergebnis von kicad-cli (reports/drc.json)
  - V0.2: Mechanik V0.2 aus doku/Anforderungen.md (J5, J6, D1, JP2 bis JP4, R3 bis R8, Bestückungsdruck), dazu der
    Leitungsweg J6–D1–JP4–J2 und der Platz an JP4 (Auftrag Nutzer 17.11.2026, Punkt 34)
Bericht: reports/PLATZIERUNG.md.  Exit 0 = bestanden, 1 = Abweichung, 3 = Eingabe fehlt.
Aufruf (KiCad-Python): $KPY knoten/scripts/check_platzierung.py
"""
import json
import math
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sexpr import find, find_all, parse  # noqa: E402

OUT = os.path.dirname(HIER)
R = os.path.join(OUT, "reports")
PCB = os.path.join(OUT, "CAN_Lernpruefstand.kicad_pcb")
NETLIST = os.path.join(R, "netlist.net")
DRC = os.path.join(R, "drc.json")
PLATZ = os.path.join(R, "platzierung.json")
BERICHT = os.path.join(R, "PLATZIERUNG.md")

# Freiraum um die Befestigungslöcher (Radius um die Lochmitte)
HUELSE_ECKE = 5.0 / math.sqrt(3)          # Sechskant SW 5 (Nr. 24, Alutronic DI 650/10J): Mitte–Ecke 2,89 mm
KOPF_RADIUS = 5.5 / 2                     # Annahme: Schraube SP M3X6 = DIN 84, Kopf-Ø dk 5,5 mm (kein Datenblatt)
FREI_SOLL = max(HUELSE_ECKE, KOPF_RADIUS)
SILK_LINIE, SILK_TEXT, SILK_STRICH = 0.15, 1.0, 0.15

# ---- V0.2, von Hand aus doku/Anforderungen.md (Mechanik V0.2, Bestückungsdruck, F9, F10, F12) und dem Auftrag vom
# 17.11.2026 (Punkt 34). Zahlen ohne Quelle in den Anforderungen sind als Kriterium (Claude) gekennzeichnet.
WEG_MAX = 120.0          # mm, S8 Rechenwert „hin und zurück 120 mm“ (Nutzer 15.11.2026); Punkt 34a: darüber anhalten
WEG_STRECKEN = [("J6", "1", "D1", "2"), ("D1", "1", "JP4", "1"), ("JP4", "2", "J2", "1"), ("J2", "2", "J6", "2")]
KANTE_NAH = 3.0          # Kriterium (Claude): Hof höchstens 3 mm von der Kante = „an einer Kante“
FRONT_KANTE = 1.5        # Kriterium (Claude): Klemmenfront höchstens 1,5 mm von der Kante (J3 hat 1,0 mm)
NEBEN = 3.0              # Kriterium (Claude): „neben“/„bei“ = Hofabstand höchstens 3 mm
JP4_NAH_J6 = 6.0         # Kriterium (Claude): JP4 „bei J6“ = Hofabstand höchstens 6 mm
GETRENNT = 3.0           # Kriterium (Claude): „getrennt“ = Hofabstand mindestens 3 mm
JP4_FREI_HOF = 2.5       # Kriterium (Claude) für zwei Messklemmen: Stift bis fremder Hof mindestens 2,5 mm
JP4_FREI_HOCH = 5.0      # Kriterium (Claude): Stift bis Hof eines hohen Bauteils mindestens 5 mm
HOHE_BAUTEILE = ("J1", "J2", "J3", "J4", "J5", "J6", "S1", "TP1")   # über etwa 5 mm (Klemmen, Leisten, Taster, Öse)
# Bestückungsdruck V0.2 (Anforderungen, Abschnitt Bestückungsdruck): Text, Bauteil, nächstes Pad dieses Bauteils
DRUCK_SOLL = [("JP2 LED", "JP2", None), ("JP3 S1", "JP3", None), ("JP4 5V EXT", "JP4", None),
              ("5V EXT", "J6", None), ("+", "J6", "1"), ("GND", "J6", "2"), ("K", "LED1", "1"), ("A", "LED1", "2"),
              ("V0.2  2026-11-17", None, None)]
# Bedienung S1 zwischen JP3 und JP2 (Befund, vom Nutzer am 17.11.2026 so belassen). Höhen über der Platine von Hand
# aus den Datenblättern, nur für den Bericht, keine Prüfgrenze.
HOEHE_S1 = "4,3 mm (Nr. 10 S. 1, B3F-1002 „Height 4.3 mm“; S. 4 Maßbild 4,3 ±0,2)"
HOEHE_STIFT = ("7,7 bis 8,0 mm: Isolierkörper L = 2,50 mm plus Stift B = 5,20 bzw. 5,50 mm (Nr. 19, Tabelle, "
               "Ausführungen A = 10,20 und 11,30 mm; welche der Nutzer hat, ist nicht bekannt)")
HOEHE_BRUECKE = ("8,5 bis 8,9 mm: L = 2,50 mm plus Brücke 6,00 mm (offen) bzw. 6,40 mm (geschlossen) (Nr. 35); "
                 "Annahme (Claude): die Brücke sitzt auf dem Isolierkörper auf. Schätzung des Nutzers: etwa 8,5 mm")
J5_NAMEN = {"1": "D0", "2": "D1", "3": "D4", "4": "D5", "5": "D6", "6": "D7", "7": "NC", "8": "NC", "9": "GND",
            "10": "3V3"}  # F9; „frei“ als NC gedruckt

mm = pcbnew.ToMM
fehler = []


def lade_json(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def soll_netze():
    with open(NETLIST, encoding="utf-8") as fh:
        root = parse(fh.read())
    pins = {}
    for n in find_all(find(root, "nets"), "net"):
        for k in find_all(n, "node"):
            pins[(str(find(k, "ref")[1]), str(find(k, "pin")[1]))] = str(find(n, "name")[1])
    return pins


def hof_rechteck(fp, ox, oy):
    xs, ys = [], []
    for g in fp.GraphicalItems():
        if g.GetLayer() != pcbnew.F_CrtYd:
            continue
        if g.GetShape() == pcbnew.SHAPE_T_CIRCLE:
            c, r = g.GetCenter(), mm(g.GetRadius())
            xs += [mm(c.x) - r, mm(c.x) + r]
            ys += [mm(c.y) - r, mm(c.y) + r]
        else:
            for p in (g.GetStart(), g.GetEnd()):
                xs.append(mm(p.x))
                ys.append(mm(p.y))
    return min(xs) - ox, min(ys) - oy, max(xs) - ox, max(ys) - oy


def kupfer_rechteck(fp, ox, oy):
    xs, ys = [], []
    for p in fp.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            continue
        c, s = p.GetPosition(), p.GetSize()
        xs += [mm(c.x) - mm(s.x) / 2, mm(c.x) + mm(s.x) / 2]
        ys += [mm(c.y) - mm(s.y) / 2, mm(c.y) + mm(s.y) / 2]
    return (min(xs) - ox, min(ys) - oy, max(xs) - ox, max(ys) - oy) if xs else None


def abstand_punkt_rechteck(px, py, r):
    dx = max(r[0] - px, 0, px - r[2])
    dy = max(r[1] - py, 0, py - r[3])
    return math.hypot(dx, dy)


def schneiden(a, b, c, d):
    def o(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return 0 if abs(v) < 1e-9 else (1 if v > 0 else -1)
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def main():
    for p in (PCB, NETLIST, DRC, PLATZ):
        if not os.path.exists(p):
            print("FEHLER: Eingabe fehlt:", p)
            return 3
    pl = lade_json(PLATZ)
    drc = lade_json(DRC)
    ox, oy, B, H = pl["ox"], pl["oy"], pl["breite"], pl["hoehe"]
    board = pcbnew.LoadBoard(PCB)
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    L = ["# Platzierung Knotenplatine CAN-Lernprüfstand V0.2 (Stufe 3)", "",
         "Erzeugt von `knoten/scripts/check_platzierung.py` mit KiCad %s. Platine aus "
         "`gen_pcb.py`, Netze aus `reports/netlist.net` (Schaltplan). Kein Routing, keine Kupferflächen. "
         "Koordinaten platinenbezogen: Ursprung linke obere Ecke, x nach rechts, y nach unten, in mm." % pcbnew.GetBuildVersion(), ""]

    # ------------------------------------------------------------ Platinengröße
    xs, ys = [], []
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            for p in (d.GetStart(), d.GetEnd()):
                xs.append(mm(p.x) - ox)
                ys.append(mm(p.y) - oy)
    bx, by = max(xs) - min(xs), max(ys) - min(ys)
    ok_groesse = bx <= 100 and by <= 100 and abs(min(xs)) < 1e-6 and abs(min(ys)) < 1e-6
    if not ok_groesse:
        fehler.append("Platinengröße/Ursprung")
    L += ["## Platinengröße", "",
          "Rechteck %.2f mm × %.2f mm (Fläche %.0f mm²), Grenze 100 mm × 100 mm (F6): %s." % (
              bx, by, bx * by, "eingehalten" if ok_groesse else "**nicht eingehalten**"), ""]

    # ------------------------------------------------------------ Pads gegen Netzliste
    soll = soll_netze()
    ist = {}
    n_pads = 0
    for ref, fp in fps.items():
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue
            n_pads += 1
            ist.setdefault((ref, p.GetNumber()), []).append(p.GetNetname())

    def sk(k):
        kopf = k[0].rstrip("0123456789")
        return (kopf, int(k[0][len(kopf):] or 0), int(k[1]) if k[1].isdigit() else 0)

    zeilen = []
    for k in sorted(set(soll) | set(ist), key=sk):
        s, i = soll.get(k), ist.get(k, [])
        ok = s is not None and i and all(n == s for n in i)
        if not ok:
            fehler.append("Pad %s-%s: Soll %s, Ist %s" % (k[0], k[1], s, i))
        zeilen.append("| %s-%s | %s | %s | %d | %s |" % (k[0], k[1], s or "–", ", ".join(sorted(set(i))) or "fehlt",
                                                         len(i), "ja" if ok else "**nein**"))
    L += ["## Pads gegen Netzliste", "",
          "%d Pins der Netzliste, %d Kupfer-Pads auf der Platine (S1 hat je Pin zwei Pads). "
          "Ergebnis: %s." % (len(soll), n_pads, "alle stimmen" if all(r.endswith("ja |") for r in zeilen) else
                             "**Abweichungen**"), "",
          "| Pin | Netz Soll (Netzliste) | Netz Ist (Pad) | Pads | stimmt |", "|---|---|---|---|---|"] + zeilen + [""]

    # ------------------------------------------------------------ Lage und Kantenabstand
    L += ["## Lage der Bauteile", "",
          "x, y = Ursprung des Footprints (J1: XIAO-Mitte, J2: linke obere Modulecke, sonst Pad 1 bzw. Lochmitte).", "",
          "| Bezeichner | x | y | Drehung | Begründung |", "|---|---|---|---|---|"]
    for ref in sorted(fps, key=lambda r: list(pl["platz"]).index(r)):
        fp = fps[ref]
        pos = fp.GetPosition()
        x, y, rot = mm(pos.x) - ox, mm(pos.y) - oy, fp.GetOrientationDegrees() % 360
        soll_p = pl["platz"][ref]
        if abs(x - soll_p["x"]) > 1e-4 or abs(y - soll_p["y"]) > 1e-4 or abs(rot - soll_p["rot"] % 360) > 1e-6:
            fehler.append("Lage %s weicht von gen_pcb.py ab" % ref)
        L.append("| %s | %.2f | %.2f | %g° | %s |" % (ref, x, y, rot, soll_p["grund"]))
    L += ["", "## Abstand zur Platinenkante", "",
          "Hof = Courtyard (F.CrtYd), Kupfer = äußerste Pad-Kante. Regel Kupfer–Kante ≥ %.2f mm." % pl["regeln"]["kante"], "",
          "| Bezeichner | Hof links | Hof oben | Hof rechts | Hof unten | kleinster Hof-Abstand | kleinster Kupfer-Abstand | Kupfer ≥ Regel |",
          "|---|---|---|---|---|---|---|---|"]
    hoefe = {}
    for ref in sorted(fps, key=lambda r: list(pl["platz"]).index(r)):
        h = hof_rechteck(fps[ref], ox, oy)
        hoefe[ref] = h
        d = (h[0], h[1], B - h[2], H - h[3])
        k = kupfer_rechteck(fps[ref], ox, oy)
        dk = min(k[0], k[1], B - k[2], H - k[3]) if k else None
        ok = dk is None or dk >= pl["regeln"]["kante"] - 1e-6
        if not ok or min(d) < -1e-6:
            fehler.append("Kantenabstand %s" % ref)
        L.append("| %s | %.2f | %.2f | %.2f | %.2f | %.2f | %s | %s |" % (
            ref, d[0], d[1], d[2], d[3], min(d), "%.2f" % dk if dk is not None else "– (kein Kupfer)",
            "ja" if ok else "**nein**"))
    L += ["", "Ein Hof-Abstand 0,00 bedeutet: Hof liegt auf der Kante (J2 Klemmenseite und J3 so gewollt, "
          "Kabel werden dort eingeführt).", ""]

    # ------------------------------------------------------------ Freiraum an den Löchern
    L += ["## Freiraum um H1–H4", "",
          "Soll: kein fremder Hof und kein Pad näher als %.2f mm an der Lochmitte. Das ist das Maximum aus "
          "Hülse DI 10MM, Sechskant SW 5 (Nr. 24), Mitte–Ecke 5,0/√3 = %.2f mm, und Schraubenkopf M3 DIN 84, "
          "dk 5,5 mm, Radius %.2f mm (Annahme, kein Datenblatt). Der eigene Hof von MountingHole_3.2mm_M3 hat "
          "Radius 3,45 mm, der DRC prüft dessen Überlappung." % (FREI_SOLL, HUELSE_ECKE, KOPF_RADIUS), "",
          "| Loch | Mitte x | Mitte y | nächster fremder Hof | Abstand | Soll ≥ | erfüllt |", "|---|---|---|---|---|---|---|"]
    for h in ("H1", "H2", "H3", "H4"):
        c = fps[h].GetPosition()
        cx, cy = mm(c.x) - ox, mm(c.y) - oy
        dmin, wer = min((abstand_punkt_rechteck(cx, cy, hoefe[r]), r) for r in hoefe if r != h)
        ok = dmin >= FREI_SOLL
        if not ok:
            fehler.append("Freiraum %s" % h)
        L.append("| %s | %.2f | %.2f | %s | %.2f | %.2f | %s |" % (h, cx, cy, wer, dmin, FREI_SOLL, "ja" if ok else "**nein**"))
    L.append("")

    # ------------------------------------------------------------ SPI
    def padpos(ref, nr):
        p = [q for q in fps[ref].Pads() if q.GetNumber() == nr][0].GetPosition()
        return mm(p.x) - ox, mm(p.y) - oy

    spi = [("SCK", "9", "3"), ("MISO", "10", "4"), ("MOSI", "11", "5"), ("nCS", "4", "6")]
    seg = {n: (padpos("J1", a), padpos("J2", b)) for n, a, b in spi}
    L += ["## SPI zwischen J1 und J2", "",
          "Luftlinie Pad zu Pad (noch keine Leiterbahn).", "",
          "| Netz | J1-Pad (XIAO) | J2-Pad (Modul) | Δx | Länge | kreuzt andere SPI-Luftlinie |", "|---|---|---|---|---|---|"]
    n_kreuz = 0
    for n, a, b in spi:
        s = seg[n]
        k = [m for m in seg if m != n and schneiden(s[0], s[1], seg[m][0], seg[m][1])]
        n_kreuz += len(k)
        L.append("| %s | J1-%s (%.2f, %.2f) | J2-%s (%.2f, %.2f) | %.2f | %.2f | %s |" % (
            n, a, s[0][0], s[0][1], b, s[1][0], s[1][1], s[1][0] - s[0][0], math.dist(s[0], s[1]), ", ".join(k) or "nein"))
    ver = {n: (padpos("J1", a), padpos("J2", b)) for n, a, b in (("5V", "14", "1"), ("GND", "13", "2"))}
    kv = sorted("%s/%s" % (v, n) for v in ver for n in seg if schneiden(ver[v][0], ver[v][1], seg[n][0], seg[n][1]))
    L += ["", "Kreuzungen unter den SPI-Luftlinien: %d. SCK, MISO und MOSI laufen senkrecht und parallel "
          "(Δx = 0), nCS kommt aus der oberen XIAO-Reihe rechts an den drei vorbei. Zum Vergleich: Stünde das Modul "
          "um 180° gedreht (Klemme rechts, K2 unten), läge Modul-K1 zum XIAO hin und SPI müsste um das Modul herum. "
          "Die Luftlinien J1-14 (5V) und J1-13 (GND) zu J2-1/J2-2 kreuzen SPI (%s). Das ist beim Routing "
          "über die Unterseite oder über Modul-K1 (J2-7/J2-8) zu lösen." % (n_kreuz // 2, ", ".join(kv) or "keine"), ""]

    # ------------------------------------------------------------ V0.2: Mechanik und Leitungsweg
    def rechteck_abstand(a, b):
        dx = max(b[0] - a[2], a[0] - b[2], 0)
        dy = max(b[1] - a[3], a[1] - b[3], 0)
        return math.hypot(dx, dy)

    def ueberlappt(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    def kanten(r):
        return {"oben": r[1], "unten": H - r[3], "links": r[0], "rechts": B - r[2]}

    def vorn(ref):
        """Richtung der Klemmenfront (Footprint +y) und ihre Lage aus F.Fab."""
        t = math.radians(fps[ref].GetOrientationDegrees())
        d = (round(math.sin(t)), round(math.cos(t)))
        pts = []
        for g in fps[ref].GraphicalItems():
            if g.GetLayer() == pcbnew.F_Fab and g.GetClass() != "PCB_TEXT":
                pts += [(mm(q.x) - ox, mm(q.y) - oy) for q in (g.GetStart(), g.GetEnd())]
        f = max(px * d[0] + py * d[1] for px, py in pts)       # Lage der Front entlang d
        name = {(1, 0): "rechts", (-1, 0): "links", (0, 1): "unten", (0, -1): "oben"}[d]
        rand = {"rechts": B, "unten": H, "links": 0.0, "oben": 0.0}[name] * (d[0] + d[1])
        return name, rand - f

    V = []

    def v2(punkt, soll, ist, ok, quelle):
        V.append("| %s | %s | %s | %s | %s |" % (punkt, soll, ist, "ja" if ok else "**nein**", quelle))
        if not ok:
            fehler.append("V0.2: " + punkt)

    # J5 an einer Kante, Längsseite parallel, Kabel frei
    k5 = kanten(hoefe["J5"])
    e5 = min(k5, key=k5.get)
    h5 = hoefe["J5"]
    laengs = (h5[2] - h5[0]) > (h5[3] - h5[1])
    parallel = laengs == (e5 in ("oben", "unten"))
    streifen = {"oben": (h5[0], 0, h5[2], h5[1]), "unten": (h5[0], h5[3], h5[2], H),
                "links": (0, h5[1], h5[0], h5[3]), "rechts": (h5[2], h5[1], B, h5[3])}[e5]
    im_weg = [r for r in hoefe if r != "J5" and ueberlappt(hoefe[r], streifen)]
    v2("J5 an einer Kante (Hof zur nächsten Kante)", "≤ %.1f mm" % KANTE_NAH, "%.2f mm (%s)" % (k5[e5], e5),
       k5[e5] <= KANTE_NAH, "Mechanik V0.2; Kriterium Claude")
    v2("J5 Längsseite parallel zu dieser Kante", "ja", "ja" if parallel else "nein", parallel, "Mechanik V0.2 (Kabel geht frei ab)")
    v2("zwischen J5 und Kante kein Bauteil", "keins", ", ".join(im_weg) or "keins", not im_weg, "Mechanik V0.2")
    # J6 an einer Kante, Leitereinführung zur Kante, nicht die Kante von J3
    r6, a6 = vorn("J6")
    r3, a3 = vorn("J3")
    v2("J6 Leitereinführung zur Kante (Front zur Kante)", "≤ %.1f mm" % FRONT_KANTE, "%.2f mm, Front %s" % (a6, r6),
       0 <= a6 <= FRONT_KANTE, "Mechanik V0.2, F12; Kriterium Claude")
    v2("J6 an anderer Kante als J3", "≠ %s" % r3, r6, r6 != r3, "Mechanik V0.2 („getrennt von J3, nicht zu verwechseln“)")
    d63 = rechteck_abstand(hoefe["J6"], hoefe["J3"])
    v2("Abstand Hof J6 zu Hof J3", "≥ %.1f mm" % GETRENNT, "%.2f mm" % d63, d63 >= GETRENNT, "Mechanik V0.2; Kriterium Claude")
    # D1, JP4 bei J6; JP2, JP3; Abstände
    for a, b, grenze, q in (("D1", "J6", NEBEN, "D1 sitzt neben J6"), ("JP4", "D1", NEBEN, "JP4 sitzt bei D1"),
                            ("JP4", "J6", JP4_NAH_J6, "JP4 sitzt bei J6"), ("JP2", "LED1", NEBEN, "JP2 sitzt bei LED1"),
                            ("JP3", "S1", NEBEN, "JP3 sitzt bei S1")):
        d = rechteck_abstand(hoefe[a], hoefe[b])
        v2("Abstand Hof %s zu Hof %s" % (a, b), "≤ %.1f mm" % grenze, "%.2f mm" % d, d <= grenze,
           "Mechanik V0.2 („%s“); Kriterium Claude" % q)
    for b in ("JP2", "JP3"):
        d = rechteck_abstand(hoefe["JP4"], hoefe[b])
        v2("Abstand Hof JP4 zu Hof %s" % b, "≥ %.1f mm" % GETRENNT, "%.2f mm" % d, d >= GETRENNT,
           "Mechanik V0.2 („JP4 getrennt von JP2 und JP3“); Kriterium Claude")
    for b in ("J1", "J2"):
        o = ueberlappt(hoefe["JP4"], hoefe[b])
        v2("JP4 außerhalb von %s (erreichbar mit gestecktem %s)" % (b, "XIAO" if b == "J1" else "Modul"), "ja",
           "nein" if o else "ja", not o, "Mechanik V0.2")
    # R3..R8 bei J5 in Pinreihenfolge (gleiche Richtung wie J5 Pin 1, 3, 5)
    px = [padpos("J5", n)[0] for n in ("1", "3", "5")]
    rich = 1 if px[1] > px[0] else -1
    rx = [mm(fps["R%d" % i].GetPosition().x) - ox for i in range(3, 9)]
    folge = all((rx[i + 1] - rx[i]) * rich > 0 for i in range(5))
    v2("R3 bis R8 in Pinreihenfolge von J5", "R3 → R8 wie J5-1 → J5-6 (%s)" % ("nach rechts" if rich > 0 else "nach links"),
       " ".join("%.1f" % x for x in rx), folge, "Mechanik V0.2, F10")
    dmax = max(rechteck_abstand(hoefe["R%d" % i], hoefe["J5"]) for i in range(3, 9))
    v2("R3 bis R8 bei J5 (größter Hofabstand zu J5)", "≤ %.1f mm" % NEBEN, "%.2f mm" % dmax, dmax <= NEBEN,
       "Mechanik V0.2; Kriterium Claude")
    # Unter XIAO und Modul keine Bauteile; USB-Kante und Modul-K3 frei
    unter = sorted("%s/%s" % (r, b) for b in ("J1", "J2") for r in hoefe if r not in ("J1", "J2") and ueberlappt(hoefe[r], hoefe[b]))
    v2("kein Bauteil unter XIAO (J1) oder Modul (J2)", "keins", ", ".join(unter) or "keins", not unter, "Mechanik")
    h1 = hoefe["J1"]
    usb = [r for r in hoefe if r != "J1" and ueberlappt(hoefe[r], (h1[2], h1[1], B, h1[3]))]
    v2("zwischen J1 (USB) und rechter Kante kein Bauteil", "keins", ", ".join(usb) or "keins", not usb, "Mechanik (USB-Kante)")
    h2 = hoefe["J2"]
    k3 = [r for r in hoefe if r != "J2" and ueberlappt(hoefe[r], (0, h2[1], h2[0], h2[3]))]
    v2("zwischen J2 (Modul-K3) und linker Kante kein Bauteil", "keins (Hof bei %.2f mm)" % h2[0], ", ".join(k3) or "keins",
       not k3, "Mechanik (Modul-K3)")
    for r in ("LED1", "S1"):
        ab = H - hoefe[r][3]
        v2("%s an der Bedienkante (Hof zur Unterkante)" % r, "≤ %.1f mm" % KANTE_NAH, "%.2f mm" % ab, ab <= KANTE_NAH, "Mechanik")

    # Leitungsweg J6–D1–JP4–J2-1 und zurück über GND (Punkt 34a)
    W = []
    summe = 0.0
    for a, pa, b, pb in WEG_STRECKEN:
        (xa, ya), (xb, yb) = padpos(a, pa), padpos(b, pb)
        dxy = abs(xb - xa) + abs(yb - ya)
        summe += dxy
        W.append("| %s-%s → %s-%s | %.2f | %.2f | %.2f |" % (a, pa, b, pb, abs(xb - xa), abs(yb - ya), dxy))
    v2("Leitungsweg J6-1 → D1 → JP4 → J2-1, zurück J2-2 → J6-2 (Summe |Δx| + |Δy|)", "≤ %.0f mm" % WEG_MAX,
       "%.1f mm" % summe, summe <= WEG_MAX, "S8 (Rechenwert 120 mm), Auftrag 17.11.2026 Punkt 34a")
    # Platz an JP4 für zwei Messklemmen (Punkt 34b)
    J = []
    for nr in ("1", "2"):
        x, y = padpos("JP4", nr)
        fremd = sorted((abstand_punkt_rechteck(x, y, hoefe[r]), r) for r in hoefe if r != "JP4")
        hoch = [t for t in fremd if t[1] in HOHE_BAUTEILE]
        ok = fremd[0][0] >= JP4_FREI_HOF and hoch[0][0] >= JP4_FREI_HOCH
        J.append("| JP4-%s | %.2f mm (%s) | %.2f mm (%s) | %s |" % (nr, fremd[0][0], fremd[0][1], hoch[0][0], hoch[0][1],
                                                                   "ja" if ok else "**nein**"))
        v2("Platz an JP4-%s für Messklemmen" % nr, "fremder Hof ≥ %.1f mm, hohes Bauteil ≥ %.1f mm" % (
            JP4_FREI_HOF, JP4_FREI_HOCH), "%.2f mm, %.2f mm" % (fremd[0][0], hoch[0][0]), ok,
           "Auftrag 17.11.2026 Punkt 34b (Wunsch); Kriterium Claude")

    # Bedienung S1 zwischen JP3 und JP2 (Befund, nur Bericht)
    kp = []
    for g in fps["S1"].GraphicalItems():
        if g.GetLayer() == pcbnew.F_Fab and g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            kp += [(mm(q.x) - ox, mm(q.y) - oy) for q in (g.GetStart(), g.GetEnd())]
    koerper_s1 = (min(q[0] for q in kp), min(q[1] for q in kp), max(q[0] for q in kp), max(q[1] for q in kp))
    BS = []
    for ref in ("JP3", "JP2"):
        for nr in ("1", "2"):
            x, y = padpos(ref, nr)
            BS.append("| %s-%s | %.2f | %.2f |" % (ref, nr, abstand_punkt_rechteck(x, y, koerper_s1),
                                                   abstand_punkt_rechteck(x, y, hoefe["S1"])))

    # Weitere Wege zu 5V (nur Bericht)
    ref5 = padpos("JP4", "2")
    weitere = []
    for b, pb, name in (("J1", "14", "5V-Pin des XIAO"), ("J2", "7", "Modul-K1-1 (VCC)"), ("J2", "1", "Modul-K2-1 (VCC)")):
        xb, yb = padpos(b, pb)
        weitere.append("%s-%s (%s) %.1f mm" % (b, pb, name, abs(xb - ref5[0]) + abs(yb - ref5[1])))

    # ------------------------------------------------------------ Bestückungsdruck
    lmin, tmin, smin, n_t = 99.0, 99.0, 99.0, 0
    for d in board.GetDrawings():
        if d.GetLayer() != pcbnew.F_SilkS:
            continue
        if d.GetClass() == "PCB_TEXT":
            n_t += 1
            tmin = min(tmin, mm(d.GetTextHeight()))
            smin = min(smin, mm(d.GetTextThickness()))
        else:
            lmin = min(lmin, mm(d.GetWidth()))
    for fp in fps.values():
        for t in [fp.Reference(), fp.Value()] + list(fp.GraphicalItems()):
            if t.GetLayer() != pcbnew.F_SilkS:
                continue
            if t.GetClass() in ("PCB_TEXT", "PCB_FIELD"):
                if t.IsVisible():
                    tmin = min(tmin, mm(t.GetTextHeight()))
                    smin = min(smin, mm(t.GetTextThickness()))
            else:
                lmin = min(lmin, mm(t.GetWidth()))
    ok_silk = lmin >= SILK_LINIE - 1e-6 and tmin >= SILK_TEXT - 1e-6 and smin >= SILK_STRICH - 1e-6
    if not ok_silk:
        fehler.append("Bestückungsdruck unter Mindestmaß")
    L += ["## Bestückungsdruck", "",
          "Alle sichtbaren Elemente auf F.Silkscreen (Platine und Footprints). Kein Platzhalter für eine "
          "Fertigernummer.", "",
          "| Größe | Soll | kleinster Wert | erfüllt |", "|---|---|---|---|",
          "| Linienbreite | ≥ %.2f | %.2f | %s |" % (SILK_LINIE, lmin, "ja" if lmin >= SILK_LINIE - 1e-6 else "**nein**"),
          "| Schrifthöhe | ≥ %.2f | %.2f | %s |" % (SILK_TEXT, tmin, "ja" if tmin >= SILK_TEXT - 1e-6 else "**nein**"),
          "| Strichstärke | ≥ %.2f | %.2f | %s |" % (SILK_STRICH, smin, "ja" if smin >= SILK_STRICH - 1e-6 else "**nein**"),
          "", "Inhalt: Feld „KNOTEN“; Pinnamen an J1 (D-Nummer und GPIO als „IOn“, Legende „J1: IOn = GPIOn“), "
          "J2 (Modulnamen, Reihen K2/K1), J4, J5; J3 „GND“; J6 „J6 5V EXT“, „GND“, „+“; „JP2 LED“, „JP3 S1“, "
          "„JP4 5V EXT“; Steckrichtung J1 (Umriss, „USB“, Pin-1-Dreieck) und J2 (Modulumriss, Klemme mit CANH/CANL, "
          "Pin-1-Dreieck an K2); LED1 „K“/„A“ und Abflachung; D1 Kathodenring und „K“; Bezeichner aller übrigen "
          "Bauteile außer H1–H4; Version und Datum.", ""]

    # ------------------------------------------------------------ Bestückungsdruck V0.2
    texte = [(d.GetText(), mm(d.GetPosition().x) - ox, mm(d.GetPosition().y) - oy) for d in board.GetDrawings()
             if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS]
    D = []
    for t, ref, pad in DRUCK_SOLL:
        # „5V EXT“ an J6 darf als „J6 5V EXT“ stehen (Bezeichner davor)
        kand = [(x, y) for s_, x, y in texte if s_ == t or (ref and s_ == "%s %s" % (ref, t))]
        if ref is None:
            ok = bool(kand)
            D.append("| „%s“ | vorhanden | %s | %s |" % (t, "ja" if ok else "fehlt", "ja" if ok else "**nein**"))
        else:
            if kand:
                x, y = min(kand, key=lambda q: abstand_punkt_rechteck(q[0], q[1], hoefe[ref]))
                d = abstand_punkt_rechteck(x, y, hoefe[ref])
                nah = min(((math.hypot(px_ - x, py_ - y), q.GetNumber()) for q in fps[ref].Pads()
                           for px_, py_ in [(mm(q.GetPosition().x) - ox, mm(q.GetPosition().y) - oy)]))[1]
                ok = d <= NEBEN and (pad is None or nah == pad)
                ist = "%.2f mm vom Hof %s%s" % (d, ref, ", nächstes Pad %s" % nah if pad else "")
            else:
                ok, ist = False, "fehlt"
            D.append("| „%s“ an %s%s | Text ≤ %.1f mm vom Hof%s | %s | %s |" % (
                t, ref, "-%s" % pad if pad else "", NEBEN, ", nächstes Pad %s" % pad if pad else "", ist,
                "ja" if ok else "**nein**"))
        if not ok:
            fehler.append("V0.2 Druck „%s“" % t)
    h5 = hoefe["J5"]
    for nr in sorted(J5_NAMEN, key=int):
        x, y = padpos("J5", nr)
        ungerade = int(nr) % 2 == 1
        treffer = [q for q in texte if q[0] == J5_NAMEN[nr] and abs(q[1] - x) < 0.05 and
                   ((q[2] < h5[1]) if ungerade else (q[2] > h5[3]))]
        ok = len(treffer) == 1
        D.append("| J5-%s „%s“ | über der Spalte, %s des Körpers | %s | %s |" % (
            nr, J5_NAMEN[nr], "oberhalb" if ungerade else "unterhalb", "ja" if ok else "fehlt", "ja" if ok else "**nein**"))
        if not ok:
            fehler.append("V0.2 Druck J5-%s" % nr)
    for ref in ("R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "D1", "S1", "LED1", "J1", "J2", "J3", "J4", "J5", "TP1"):
        r = fps[ref].Reference()
        ok = r.IsVisible() and r.GetLayer() == pcbnew.F_SilkS
        D.append("| Bezeichner %s | sichtbar auf F.Silkscreen | %s | %s |" % (ref, "ja" if ok else "nein", "ja" if ok else "**nein**"))
        if not ok:
            fehler.append("V0.2 Bezeichner %s" % ref)
    L += ["## V0.2: Mechanik (Anforderungen, Mechanik V0.2)", "",
          "Soll von Hand aus `doku/Anforderungen.md`. Wo die Anforderungen keine Zahl nennen („an einer Kante“, „neben“, "
          "„getrennt“), steht ein Kriterium von Claude; es ist kein Beleg und dient nur dazu, die Lage nachprüfbar zu machen. "
          "Abstände zwischen Höfen als kürzester Abstand der Rechtecke.", "",
          "| Prüfpunkt | Soll | Ist | erfüllt | Quelle |", "|---|---|---|---|---|"] + V + [""]
    L += ["## V0.2: Leitungsweg J6 bis CAN-Modul (Punkt 34a)", "",
          "Abschätzung aus der Platzierung, noch ohne Leiterbahn: je Strecke |Δx| + |Δy| von Padmitte zu Padmitte. Weg: "
          "J6-1 → D1-2 (Anode), D1-1 (Kathode) → JP4-1, JP4-2 → J2-1 (Modul-K2-1, VCC), zurück über GND J2-2 → J6-2. "
          "Grenze: Rechenwert 120 mm hin und zurück aus S8; darüber wäre nach Punkt 34a anzuhalten.", "",
          "| Strecke | Δx | Δy | Summe |", "|---|---|---|---|"] + W + [
          "| **zusammen** | | | **%.1f** |" % summe, "",
          "Zum Vergleich von JP4-2 aus (|Δx| + |Δy|): " + ", ".join(weitere) + ". Modul-K1-1 und Modul-K2-1 sind auf "
          "dem Modul verbunden (S3); welchen der beiden Anschlüsse die Leiterbahn zuerst erreicht, entscheidet Stufe 4.", ""]
    L += ["## V0.2: Platz an JP4 für zwei Messklemmen (Punkt 34b)", "",
          "Wunsch des Nutzers, keine Festlegung. Abstand von der Stiftmitte zum nächsten fremden Hof und zum nächsten Hof "
          "eines hohen Bauteils (%s). Kriterium (Claude): ≥ %.1f mm bzw. ≥ %.1f mm." % (
              ", ".join(HOHE_BAUTEILE), JP4_FREI_HOF, JP4_FREI_HOCH), "",
          "| Stift | nächster fremder Hof | nächstes hohes Bauteil | erfüllt |", "|---|---|---|---|"] + J + [""]
    L += ["## V0.2: Bedienung S1 zwischen JP3 und JP2 (Befund)", "",
          "Befund (Nutzer, 17.11.2026, Punkt 39): S1 sitzt zwischen JP3 (links) und JP2 (rechts). Mit gesteckten "
          "Brücken stehen beide Stiftleisten deutlich höher als der Taster. Abstand von der Stiftmitte zum Körper von S1 "
          "(Umriss auf F.Fab, %.2f × %.2f mm) und zum Hof von S1:" % (koerper_s1[2] - koerper_s1[0], koerper_s1[3] - koerper_s1[1]), "",
          "| Stift | zum Körper S1 (mm) | zum Hof S1 (mm) |", "|---|---|---|"] + BS + ["",
          "Höhen über der Platine aus den Datenblättern:", "",
          "| Bauteil | Höhe |", "|---|---|",
          "| S1, Omron B3F-1002 | %s |" % HOEHE_S1,
          "| Stiftleiste MPE 087-1-002 ohne Brücke | %s |" % HOEHE_STIFT,
          "| Stiftleiste mit Kurzschlussbrücke MPE 149 | %s |" % HOEHE_BRUECKE, "",
          "Entscheidung (Nutzer, 17.11.2026): Die Lage bleibt. Keine Prüfgrenze, der Abschnitt hält nur den Befund fest "
          "(Anforderungen, Mechanik).", ""]
    L += ["## V0.2: Bestückungsdruck", "",
          "Texte aus dem Abschnitt „Bestückungsdruck“ der Anforderungen und Pinnamen von J5 (F9; die freien Pins 7 und 8 "
          "als „NC“). Die Nase von J5 zeigt der Footprint als Aussparung in der Körperlinie, Pin 1 sein Dreieck "
          "(LIBPRUEFUNG.md). Den Kathodenring und „K“ von D1 trägt der Footprint.", "",
          "| Prüfpunkt | Soll | Ist | erfüllt |", "|---|---|---|---|"] + D + [""]

    # ------------------------------------------------------------ DRC
    vio = drc.get("violations", [])
    typen = {}
    for v in vio:
        typen[v["type"]] = typen.get(v["type"], 0) + 1
    hof = typen.get("courtyards_overlap", 0)
    kante = sum(typen.get(t, 0) for t in ("copper_edge_clearance", "silk_edge_clearance", "edge_clearance"))
    unver = len(drc.get("unconnected_items", []))
    par = len(drc.get("schematic_parity", []))
    ign = drc.get("ignored_checks", [])
    if vio or par or ign:
        fehler.append("DRC: %d Verstöße %s, Parität %d, ausgeblendet %s" % (len(vio), typen, par, ign))
    L += ["## DRC (kicad-cli %s, --schematic-parity --severity-all)" % drc.get("kicad_version", "?"), "",
          "| Prüfung | Anzahl |", "|---|---|",
          "| Hof-Überlappungen (courtyards_overlap) | %d |" % hof,
          "| Kantenabstand (copper_edge_clearance, silk_edge_clearance) | %d |" % kante,
          "| alle Verstöße zusammen | %d |" % len(vio),
          "| Abweichungen Schaltplan–Platine | %d |" % par,
          "| ausgeblendete Prüfungen | %d |" % len(ign),
          "| unverbundene Verbindungen (in Stufe 3 erwartet, kein Routing) | %d |" % unver, ""]
    if typen:
        L += ["Verstöße nach Typ: " + ", ".join("%s %d" % kv for kv in sorted(typen.items())), ""]

    # ------------------------------------------------------------ Festlegungen, Annahmen, Offen, Unterlagen
    L += ["## Festlegungen", ""] + ["- " + s for s in pl["festlegungen"]] + [""]
    L += ["## Annahmen", ""] + ["%d. %s" % (i + 1, s) for i, s in enumerate(pl["annahmen"])] + [""]
    L += ["## Offen", ""] + ["- " + s for s in pl["offen"]] + [""]
    L += ["## Unterlagen", "",
          "Alle Pfade relativ zum Projektwurzelverzeichnis.", "",
          "| Datei | Inhalt |", "|---|---|",
          "| `knoten/reports/PLATZIERUNG.md` | dieser Bericht |",
          "| `knoten/reports/CAN_Lernpruefstand_Platzierung_1zu1.pdf` | Ausdruck 1:1 (A4 quer, Umriss, "
          "Bestückungsdruck, Höfe, Pads, 50-mm-Linie); mit „Tatsächliche Größe“ drucken |",
          "| `knoten/reports/drc.txt`, `drc.json` | DRC von kicad-cli |",
          "| `knoten/reports/BAUTEILPRUEFUNG.md` | J3 und TP1 gegen Datenblatt |",
          "| `knoten/reports/LIBPRUEFUNG.md` | J1/J2 und Kopien der Standard-Footprints |",
          "| `knoten/reports/NETZLISTE_VERGLEICH.md` | Netzliste V0.2 gegen V0.1 |",
          "| `knoten/reports/platzierung.json` | Lage, Begründung, Regeln (aus gen_pcb.py) |",
          "| `knoten/CAN_Lernpruefstand.kicad_pcb` | Platine (erzeugt, nicht von Hand ändern) |",
          "| `doku/Anforderungen.md` | Regeltabelle JLCPCB (Abschnitt „Fertigung“), Bauteilliste, Mechanik V0.2 |", ""]

    ergebnis = "BESTANDEN" if not fehler else "NICHT BESTANDEN"
    L[4:4] = ["**Ergebnis: %s** – %d Abweichungen." % (ergebnis, len(fehler)), ""] + \
        (["## Abweichungen", ""] + ["- " + f for f in fehler] + [""] if fehler else [])
    with open(BERICHT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("Platzierungsprüfung: %s – %d Abweichungen; Bericht: %s" % (ergebnis, len(fehler), os.path.relpath(BERICHT, os.path.dirname(OUT))))
    for f in fehler:
        print("  -", f)
    return 0 if not fehler else 1


if __name__ == "__main__":
    sys.exit(main())
