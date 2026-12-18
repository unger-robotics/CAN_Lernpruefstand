#!/usr/bin/env python3
"""Stufe 5 CAN-Lernprüfstand: Unterlagen für die Bestellung und das Bestücken.

Eingaben:
  - scripts/soll/bestellpositionen.csv  (von Hand aus dem Anforderungsdokument, Abschnitt „Bauteilliste“, und den
                                          Datenblättern abgeschrieben: Bestellnummern, Verfügbarkeit, Bauhöhen)
  - reports/netlist.net                  (Bauteile und Werte des Schaltplans, zum Abgleich)
  - CAN_Lernpruefstand.kicad_pcb         (Umriss, Lagen, Dicke, Pads; gelesen mit check_fertigung.platine_lesen)
  - fertigung/CAN_Lernpruefstand_JLCPCB.zip (Bestückungsplan aus den Fertigungsdaten gezeichnet)
Ausgaben in knoten/fertigung/:
  - BESTELLBLATT_JLCPCB.md                       Leiterplatte: Festlegungen, aus den Daten folgende Angaben, offene Optionen
  - BESTELLLISTE.md, bestellliste_1_knoten.csv, bestellliste_4_knoten.csv   Bauteile (V0.1: 1 und 2 Knoten;
                                                 seit V0.2 vier Knoten, Festlegung A5)
  - BESTUECKUNG.md                               Lötreihenfolge von flach nach hoch (Text)
  - CAN_Lernpruefstand_Bestueckungsplan_1zu1.pdf Bestückungsplan 1:1 mit Bezeichnern, Werten, Polung LED1, Lötreihenfolge
Abgleich (Exit 1 bei Abweichung): jedes Bauteil der Netzliste in der Bestellliste; Wert der Netzliste = Wert in der
Liste; Kontaktzahl der Leisten = Zahl der Pads des Footprints.
Aufruf: python3 knoten/scripts/gen_bestellunterlagen.py      Exit 0 = ok, 1 = Abweichung, 3 = Eingabe/Werkzeug fehlt.
"""
import csv
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sexpr import find, find_all, parse  # noqa: E402
import gerber_lesen as gl  # noqa: E402
from check_fertigung import platine_lesen  # noqa: E402

OUT = os.path.dirname(HIER)
WURZEL = os.path.dirname(OUT)
F = os.path.join(OUT, "fertigung")
ZIP = os.path.join(F, "CAN_Lernpruefstand_JLCPCB.zip")
NETZ = os.path.join(OUT, "reports", "netlist.net")
POS = os.path.join(HIER, "soll", "bestellpositionen.csv")
PLAN = os.path.join(F, "CAN_Lernpruefstand_Bestueckungsplan_1zu1.pdf")

KNOTEN = (1, 4)   # Mengen für einen Knoten und für den Prüfstand (V0.2, Festlegung A5: vier Knoten)

# Festlegungen (Nutzer, 14.11.2026), abgeschrieben aus dem Anforderungsdokument, Abschnitt „Fertigung“
FESTLEGUNG = [
    ("Fertiger", "JLCPCB, nur unbestückte Leiterplatte", "Festlegung (Nutzer, 14.11.2026)"),
    ("Basismaterial", "FR-4", "Festlegung (Nutzer, 14.11.2026, Stufe 5)"),
    ("Lagenzahl", "2", "Festlegung A4"),
    ("Leiterplattendicke", "1,6 mm", "Festlegung (Nutzer, 14.11.2026, Stufe 5)"),
    ("Kupfer außen", "1 oz", "Festlegung (Nutzer, 14.11.2026, Stufe 5)"),
    ("Stückzahl", "5", "Festlegung (Nutzer, 21.11.2026): JLCPCB fertigt Prototypen ab 5 Stück, gebraucht werden 4 "
     "(Festlegung A5)"),
]


def zahl(s):
    return float(s.replace(",", ".")) if s else None


def komma(v, n=2):
    return ("%%.%df" % n % v).replace(".", ",")


def bezeichner_liste(b):
    m = re.fullmatch(r"([A-Z]+)(\d+)–[A-Z]+(\d+)", b)
    if m:
        return ["%s%d" % (m.group(1), i) for i in range(int(m.group(2)), int(m.group(3)) + 1)]
    return [b]


def netzliste():
    with open(NETZ, encoding="utf-8") as fh:
        n = parse(fh.read())
    return {find(c, "ref")[1]: find(c, "value")[1] for c in find_all(find(n, "components"), "comp")}


def positionen():
    with open(POS, encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def abgleich(pos, netz, s):
    abw = []
    abgedeckt = set()
    for p in pos:
        for r in bezeichner_liste(p["bezeichner"]):
            if r in netz:
                abgedeckt.add(r)
                if p["netzlisten_wert"] and netz[r] != p["netzlisten_wert"]:
                    abw.append("%s: Wert in der Netzliste „%s“, in der Bestellliste „%s“" % (r, netz[r], p["netzlisten_wert"]))
        m = re.search(r"1×(\d+)", p["bauteil"])
        if m and p["bezeichner"] in netz:
            pads = [x for x in s["pads"] if x["ref"] == p["bezeichner"] and x["art"] == "thru_hole"]
            soll = int(p["menge_je_knoten"]) * int(m.group(1))
            if len(pads) != soll:
                abw.append("%s: %d Kontakte im Footprint, Bestellung %s × 1×%s = %d"
                           % (p["bezeichner"], len(pads), p["menge_je_knoten"], m.group(1), soll))
    fehlt = sorted(set(netz) - abgedeckt)
    if fehlt:
        abw.append("Bauteile der Netzliste ohne Bestellposition: %s" % ", ".join(fehlt))
    return abw


# ---------------------------------------------------------------- Bestellliste
def artikel(pos):
    """Zusammenfassen nach Lieferant und Bestellnummer: Pflicht- und optionale Mengen getrennt."""
    erg = []
    for p in pos:
        k = (p["lieferant"], p["bestellnummer"], p["typ"])
        a = next((x for x in erg if x["k"] == k), None)
        if a is None:
            a = {"k": k, "pos": [], "pflicht": 0, "optional": 0, "bez": [], "bauteil": p["bauteil"], "p": p}
            erg.append(a)
        else:
            a["bauteil"] = re.sub(r" \([^)]*\)$", "", a["bauteil"])   # Zweck gilt nur für eine Position
        a.setdefault("bem", [])
        if p["bemerkung"]:
            a["bem"].append((p["bezeichner"], p["bemerkung"]))
        a["pos"].append(p["pos"])
        a[{"Pflicht": "pflicht", "optional": "optional"}[p["art"]]] += int(p["menge_je_knoten"])
        a["bez"].append(p["bezeichner"] + (" (optional)" if p["art"] == "optional" else ""))
    return erg


def bemerkung(a):
    if len(a["pos"]) == 1:
        return " / ".join(b for _, b in a["bem"])
    return " / ".join("%s: %s" % kv for kv in a["bem"])


def verfuegbar_text(p):
    v = p["verfuegbarkeit"]
    if v == "ab Lager":
        return "ab Lager (geprüft %s)" % p["stand"]
    if v == "nicht sicher geprüft":
        return "**nicht sicher geprüft**"
    if v == "Bezug offen":
        return "**Bezug offen**"
    if v == "vorhanden beim Nutzer":
        return "vorhanden beim Nutzer"
    return "**nicht geprüft**"


def bestellliste(pos):
    arts = artikel(pos)
    kopf = ["Pos", "Bezeichner", "Bauteil", "Hersteller/Typ", "Menge Pflicht", "Menge optional", "Lieferant",
            "Bestellnummer", "Artikel-ID", "Verfügbarkeit", "Stand", "Beleg", "Bemerkung"]
    for knoten in KNOTEN:
        pfad = os.path.join(F, "bestellliste_%d_knoten.csv" % knoten)
        with open(pfad, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, delimiter=";", lineterminator="\n")
            w.writerow(kopf)
            for i, a in enumerate(arts, 1):
                p = a["p"]
                w.writerow([i, ", ".join(a["bez"]), a["bauteil"], p["typ"], a["pflicht"] * knoten,
                            a["optional"] * knoten, p["lieferant"], p["bestellnummer"], p["artikel_id"],
                            p["verfuegbarkeit"], p["stand"], p["quelle"], bemerkung(a)])
    L = []
    w = L.append
    w("# Bestellliste Bauteile – Knotenplatine CAN-Lernprüfstand")
    w("")
    w("Erzeugt von `knoten/scripts/gen_bestellunterlagen.py` aus `knoten/scripts/soll/bestellpositionen.csv` (von Hand "
      "aus dem Anforderungsdokument, Abschnitt „Bauteilliste“, abgeschrieben). Abgleich mit der Netzliste und den "
      "Footprints: siehe unten. Nicht in der Liste: XIAO ESP32-S3, CAN-Modul DEBO CAN MCP2518, die Leiterplatte "
      "(JLCPCB, `BESTELLBLATT_JLCPCB.md`) und die Teile außerhalb der Platine (Flachbandkabel, Stecker X15, U14; "
      "`doku/liste.md`).")
    w("")
    w("Verfügbarkeit: „ab Lager“ heißt, die Reichelt-Seite zeigte es am angegebenen Tag (Anforderungsdokument, "
      "„Bezug“). **Nicht geprüft** sind die Artikelnummern aus der Stückliste der früheren Rev. B (Stand 14.09.2026). "
      "**Nicht sicher geprüft**: TP1, die Lieferbarkeit bei DigiKey kam über einen Abruf-Agenten und ist nicht wörtlich "
      "gegengelesen. Seit V0.2 **nicht geprüft**: R3–R8, D1 und die Kurzschlussbrücken (Anforderungen, „Bezug“). "
      "„Vorhanden beim Nutzer“: J5 und die Stiftleisten für JP2–JP4 (`doku/liste.md`). Vor der Bestellung im Shop "
      "nachsehen.")
    w("")
    w("Artikel-ID bei Reichelt: die Zahl am Ende der Produkt-URL. Bei LED1, R1, R2, S1 und den Schrauben stammt sie aus "
      "der Rev.-B-Stückliste, bei J1–J4, J6 und den Hülsen aus der Produkt-URL vom 14.11.2026; bei R3–R8, D1 und "
      "JP2–JP4 ist sie nicht belegt.")
    w("")
    for knoten in KNOTEN:
        w("## %s" % ("Ein Knoten" if knoten == 1 else "Vier Knoten (BMS, Sensor, Aktor, Dashboard; Festlegung A5)"))
        w("")
        w("CSV: `knoten/fertigung/bestellliste_%d_knoten.csv` (Semikolon, UTF-8)." % knoten)
        w("")
        w("| Pos | Bezeichner | Bauteil | Hersteller/Typ | Pflicht | optional | Lieferant | Bestellnummer | Artikel-ID | Verfügbarkeit |")
        w("|---|---|---|---|---|---|---|---|---|---|")
        for i, a in enumerate(arts, 1):
            p = a["p"]
            w("| %d | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                i, ", ".join(a["bez"]), a["bauteil"], p["typ"], a["pflicht"] * knoten or "–",
                a["optional"] * knoten or "–", p["lieferant"], p["bestellnummer"], p["artikel_id"] or "–",
                verfuegbar_text(p)))
        w("")
    w("## Hinweise")
    w("")
    w("- Die Buchsenleiste MPE 094-1-006 kommt zweimal je Knoten vor, beide in J2 (CAN-Modul). Seit V0.2 ist J5 ein "
      "Wannenstecker 2 × 5 (vorhanden beim Nutzer, Typ unbekannt, Passprobe offen).")
    w("- J3 und J6 sind dieselbe Klemme Phoenix MKDS 1,5/2-5,08 (F12): zwei je Knoten.")
    w("- R3–R8 (330 Ω): Das Sortiment des Nutzers hat 20 Stück, vier Knoten brauchen 24 (`doku/liste.md`).")
    w("- Die Stiftleisten für JP2–JP4 sind vorhanden, die Kurzschlussbrücken werden gekauft (`doku/liste.md`).")
    w("- **Die Abstandshülse sitzt nur an Modul-H2**, mit Unterlegscheibe 1,0 mm (Gesamthöhe 11,0 mm). An Modul-H1 "
      "ist kein Platz (Anforderungen, „Platz für die Hülse“). Hülse, Scheibe und zwei Schrauben sind optional.")
    w("- Unterlegscheibe M3 × 1,0 mm: Bezug offen. Ihre Dicke hängt an der Höhe der Modul-Stiftleiste, die am realen "
      "Modul gemessen wird (Annahme 2,50 mm).")
    w("- Schraube SP M3X6: DIN 84 mit Kopf Ø 5,5 mm ist Annahme (Rev.-B-Stückliste ohne Datenblatt).")
    w("- Keine Mengenreserve eingerechnet.")
    w("")
    w("## Einzelpositionen")
    w("")
    w("| Pos | Bezeichner | Wert (Netzliste) | Menge je Knoten | Art | Beleg | Bemerkung |")
    w("|---|---|---|---|---|---|---|")
    for p in pos:
        w("| %s | %s | %s | %s | %s | %s | %s |" % (p["pos"], p["bezeichner"], p["netzlisten_wert"] or "–",
                                                   p["menge_je_knoten"], p["art"], p["quelle"], p["bemerkung"] or ""))
    w("")
    return L


# ---------------------------------------------------------------- Lötreihenfolge
def loetreihenfolge(pos):
    teile = [p for p in pos if p["hoehe_mm"]]
    hoehen = sorted(set(zahl(p["hoehe_mm"]) for p in teile))
    schritte = []
    for h in hoehen:
        grp = [p for p in teile if zahl(p["hoehe_mm"]) == h]
        schritte.append((h, grp))
    return schritte


def bestueckung_md(schritte):
    L = []
    w = L.append
    w("# Bestückung – Knotenplatine CAN-Lernprüfstand")
    w("")
    w("Erzeugt von `knoten/scripts/gen_bestellunterlagen.py`. Bestückungsplan 1:1: "
      "`knoten/fertigung/CAN_Lernpruefstand_Bestueckungsplan_1zu1.pdf` (mit „Tatsächliche Größe“ drucken).")
    w("")
    w("## Lötreihenfolge von flach nach hoch")
    w("")
    w("Höhe = Höhe des Bauteils über der Platinenoberseite laut Datenblatt. Reihenfolge nach dieser Höhe; so liegt die "
      "Platine beim Löten von unten jeweils auf den zuletzt gesteckten, höheren Bauteilen auf.")
    w("")
    w("| Schritt | Bezeichner | Bauteil | Höhe | Beleg |")
    w("|---|---|---|---|---|")
    for i, (h, grp) in enumerate(schritte, 1):
        w("| %d | %s | %s | %s mm | %s |" % (i, ", ".join(p["bezeichner"] for p in grp),
                                          "; ".join("%s (%s)" % (p["planwert"], p["bauteil"]) for p in grp),
                                          komma(h, 2 if h < 10 else 1), "; ".join(sorted(set(p["hoehe_beleg"] for p in grp)))))
    w("")
    w("## Hinweise")
    w("")
    for x in HINWEISE:
        w("- %s" % x)
    w("")
    return L


HINWEISE = [
    "**LED1 Polung:** Kathode (K) an die Abflachung des Gehäuses (Nr. 22, „Cathode“) und in das eckige Pad 1, das im "
    "Bestückungsdruck mit „K“ markiert ist; dieses Pad liegt an D0. Anode (A) in das runde Pad 2 an R1.",
    "R1 = 3,9 kΩ (LED-Vorwiderstand), R2 = 10 kΩ (Pull-up für S1). Widerstände sind nicht gepolt.",
    "**D1 Polung:** Kathode (Ring am Gehäuse, Nr. 33) in das eckige Pad 1, im Bestückungsdruck mit Ring und „K“ "
    "markiert, links zu JP4. Anode in Pad 2 rechts, nahe J6-1.",
    "**J5:** Pin 1 am Dreieck, Nase (Kodierschlitz) auf der Seite der ungeraden Pins zur Oberkante, wie im "
    "Bestückungsdruck.",
    "R3–R8 = 330 Ω. J4 und JP2–JP4 sind Stiftleisten, J1 und J2 Buchsenleisten. Vorschlag: Buchsenleisten von J1 und J2 "
    "mit eingestecktem XIAO bzw. CAN-Modul ausrichten und zuerst nur je einen Kontakt heften; dann ohne Modul fertig "
    "löten.",
    "J3 und J6 mit der Leitereinführung zur Platinenkante (Bestückungsdruck). J6: „+“ an Pin 1 (5V_EXT), GND an Pin 2.",
    "JP2–JP4: Kurzschlussbrücken stecken. USB-Kabel nur bei gezogener JP4 (F13).",
    "Füße H1–H4 (DI 10MM, Schraube M3 × 6 von oben) nach dem Löten montieren.",
    "Optional: Abstandshülse nur an Modul-H2, Unterlegscheibe 1,0 mm zwischen Hülse und Trägerplatine.",
    "Vor dem Einstecken von XIAO und CAN-Modul: Abnahme „Nach dem Löten“ (Durchgang, keine Kurzschlüsse 5V/3V3/GND, "
    "Polung LED1 und D1), siehe `knoten/reports/ABNAHME.md`. Modul-JP1 (Abschluss 120 Ω) nur an den beiden Enden der "
    "Busleitung vor dem Einstecken schließen (Anforderungen, Ergänzung zu A3).",
]


# ---------------------------------------------------------------- Bestückungsplan
# Lage der blauen Wertangabe relativ zur Mitte der Pads (mm, Platinenkoordinaten); von Hand gesetzt
WERT_VERSATZ = {"LED1": (6.0, 5.0), "S1": (0.0, 6.0)}
# Werte neben der Platine mit Hinweislinie: Seite (r/l), Versatz der Beschriftung in y, Linienende
# V0.2 (21.11.2026): J4, J5, J6 und D1 mit Hinweislinie, weil die Platine dichter bestückt ist
HINWEISLINIE = {"J1": ("r", 0.0, "rand"), "J2": ("r", 0.0, "rand"), "J3": ("l", 0.0, "rand"), "TP1": ("l", -2.6, "mitte"),
                "J4": ("l", 0.0, "rand"), "J5": ("l", 0.0, "rand"), "J6": ("r", 0.0, "rand"), "D1": ("r", 0.0, "rand")}
# V0.2: eng stehende Widerstände mit einer gemeinsamen Angabe links neben der Platine:
# (Bezeichner, Lage der Beschriftung in y relativ zur Mitte der Pads, Linienende in y: "mitte" oder "unten")
SAMMEL = [(("R3", "R4", "R5", "R6", "R7", "R8"), 5.1, "unten"), (("R2", "R1"), 6.3, "unten")]
# V0.2: ohne blaue Angabe; der Bestückungsdruck nennt sie („JP2 LED“, „JP3 S1“, „JP4 5V EXT“), der Typ steht in der
# Lötreihenfolge
OHNE_WERT = {"JP2", "JP3", "JP4"}


def plan_svg(s, pos, schritte, gerber, bohr):
    x0, y0, x1, y1 = s["umriss"]
    ox, oy = 32.0 - x0, 36.0 - y0          # Platinenkoordinaten -> Seite (A4 quer, mm)
    T = ['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">',
         '<rect x="0" y="0" width="297" height="210" fill="#FFFFFF"/>']
    fnt = 'font-family="Helvetica,Arial,sans-serif"'

    def text(x, y, t, gr=2.6, fa="#000", anker="start", fett=False):
        T.append('<text x="%.3f" y="%.3f" %s font-size="%.2f" fill="%s" text-anchor="%s"%s>%s</text>'
                 % (x, y, fnt, gr, fa, anker, ' font-weight="bold"' if fett else "", escape(t)))

    text(12, 12, "Bestückungsplan Knotenplatine CAN-Lernprüfstand – Rev. %s, %s" % (s["titel"]["rev"], s["titel"]["date"]),
         4.2, fett=True)
    text(12, 18, "Maßstab 1:1 – mit „Tatsächliche Größe“ drucken und die 50-mm-Linie nachmessen. Ansicht auf die "
                 "Bestückungsseite (oben).", 2.6)
    text(12, 22.5, "Gezeichnet aus den Fertigungsdaten (F.Silkscreen schwarz, Lötstoppöffnungen grau, Bohrungen weiß); "
                   "blau: Wert bzw. Typ (JP2–JP4: Stiftleiste 1×2, ohne Angabe), rot: Polung LED1 und D1.", 2.6, "#444")

    # Platine aus den zurückgelesenen Fertigungsdaten
    T.append('<g transform="translate(%.4f %.4f)">' % (ox, oy))
    T.append('<rect x="%.4f" y="%.4f" width="%.4f" height="%.4f" fill="#F4F7F2"/>' % (x0, y0, x1 - x0, y1 - y0))
    mask = gerber["F.Mask"]
    for o in mask.objekte:
        if o["typ"] == "flash":
            for fo in gl.blenden_formen(mask.blenden[o["blende"]], mask.makros):
                if fo[0] == "kreis":
                    T.append('<circle cx="%.4f" cy="%.4f" r="%.4f" fill="#BDBDBD" stroke="#7A7A7A" stroke-width="0.08"/>'
                             % (o["x"] + fo[3], -(o["y"] + fo[4]), fo[2] / 2))
                else:
                    T.append('<polygon points="%s" fill="#BDBDBD" stroke="#7A7A7A" stroke-width="0.08"/>'
                             % " ".join("%.4f,%.4f" % (o["x"] + x, -(o["y"] + y)) for x, y in fo[2]))
    for ex in bohr:
        for wz, x, y in ex.bohrungen:
            T.append('<circle cx="%.4f" cy="%.4f" r="%.4f" fill="#FFFFFF"/>' % (x, -y, ex.werkzeuge[wz] / 2))
    silk = gerber["F.SilkS"]
    for o in silk.objekte:
        if o["typ"] == "draw":
            sg = o["seg"]
            d = silk.blenden_durchmesser(o["blende"]) or 0.15
            pts = [(sg[1], sg[2]), (sg[3], sg[4])] if sg[0] == "L" else gl.bogen_punkte(sg)
            T.append('<polyline points="%s" fill="none" stroke="#000" stroke-width="%.3f" stroke-linecap="round" '
                     'stroke-linejoin="round"/>' % (" ".join("%.4f,%.4f" % (x, -y) for x, y in pts), d))
        elif o["typ"] == "region":
            for k in o["konturen"]:
                T.append('<polygon points="%s" fill="#000"/>' % " ".join("%.4f,%.4f" % (x, -y) for x, y in gl.kontur_punkte(k)))
        else:
            for fo in gl.blenden_formen(silk.blenden[o["blende"]], silk.makros):
                if fo[0] == "kreis":
                    T.append('<circle cx="%.4f" cy="%.4f" r="%.4f" fill="#000"/>' % (o["x"] + fo[3], -(o["y"] + fo[4]), fo[2] / 2))
    edge = gerber["Edge.Cuts"]
    for o in edge.objekte:
        if o["typ"] == "draw":
            sg = o["seg"]
            T.append('<line x1="%.4f" y1="%.4f" x2="%.4f" y2="%.4f" stroke="#000" stroke-width="0.25"/>'
                     % (sg[1], -sg[2], sg[3], -sg[4]))
    # Werte (blau)
    planwert = {}
    for p in pos:
        for r in bezeichner_liste(p["bezeichner"]):
            if p["planwert"]:
                planwert[r] = p["planwert"]
    in_sammel = set(r for refs, _, _ in SAMMEL for r in refs)
    for refs, ver, ende in SAMMEL:
        pads = [x for x in s["pads"] if x["ref"] in refs]
        if not pads:
            continue
        my = (min(x["y"] for x in pads) + max(x["y"] for x in pads)) / 2
        ly, lx = my + ver, x0 - 2.5
        werte = [planwert.get(r, "") for r in refs]
        if len(set(werte)) == 1:
            beschr = "%s–%s: %s" % (refs[0], refs[-1], werte[0])
        else:
            beschr = ", ".join("%s: %s" % rw for rw in sorted(zip(refs, werte)))
        ex_ = min(x["x"] for x in pads) - (1.2 if ende == "mitte" else 0.9)
        ey_ = my if ende == "mitte" else max(x["y"] for x in pads)
        T.append('<line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" stroke="#1F4FBF" stroke-width="0.2"/>'
                 % (lx + 0.3, ly - 0.5, ex_, ey_))
        T.append('<circle cx="%.3f" cy="%.3f" r="0.35" fill="#1F4FBF"/>' % (ex_, ey_))
        T.append('<text x="%.3f" y="%.3f" %s font-size="1.8" fill="#1F4FBF" text-anchor="end" font-weight="bold">'
                 '%s</text>' % (lx, ly, fnt, escape(beschr)))
    for ref, wert in sorted(planwert.items()):
        pads = [x for x in s["pads"] if x["ref"] == ref]
        if not pads or ref in in_sammel or ref in OHNE_WERT:
            continue
        mx = (min(x["x"] for x in pads) + max(x["x"] for x in pads)) / 2
        my = (min(x["y"] for x in pads) + max(x["y"] for x in pads)) / 2
        if ref in HINWEISLINIE:
            seite, ver, ende = HINWEISLINIE[ref]
            ly = my + ver
            lx = x1 + 2.5 if seite == "r" else x0 - 2.5
            if ende == "rand":
                ex_ = (max(x["x"] for x in pads) + 1.2) if seite == "r" else (min(x["x"] for x in pads) - 1.2)
                ey_ = my
            else:
                d = ((mx - lx) ** 2 + (my - ly) ** 2) ** 0.5
                ex_, ey_ = mx - (mx - lx) * 2.0 / d, my - (my - ly) * 2.0 / d
            T.append('<line x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" stroke="#1F4FBF" stroke-width="0.2"/>'
                     % (lx + (-0.3 if seite == "r" else 0.3), ly - 0.5, ex_, ey_))
            T.append('<circle cx="%.3f" cy="%.3f" r="0.35" fill="#1F4FBF"/>' % (ex_, ey_))
            T.append('<text x="%.3f" y="%.3f" %s font-size="1.8" fill="#1F4FBF" text-anchor="%s" font-weight="bold">'
                     '%s: %s</text>' % (lx, ly, fnt, "start" if seite == "r" else "end", ref, escape(wert)))
            continue
        dx, dy = WERT_VERSATZ.get(ref, (0.0, 3.0))
        T.append('<text x="%.3f" y="%.3f" %s font-size="1.5" fill="#1F4FBF" text-anchor="middle" font-weight="bold" '
                 'stroke="#FFFFFF" stroke-width="0.45" paint-order="stroke">%s</text>' % (mx + dx, my + dy, fnt, escape(wert)))
    # Polung LED1 (rot)
    led = {x["nr"]: x for x in s["pads"] if x["ref"] == "LED1"}
    if "1" in led and "2" in led:
        k, a = led["1"], led["2"]
        T.append('<circle cx="%.4f" cy="%.4f" r="1.25" fill="none" stroke="#D01010" stroke-width="0.3"/>' % (k["x"], k["y"]))
        T.append('<line x1="%.4f" y1="%.4f" x2="%.4f" y2="%.4f" stroke="#D01010" stroke-width="0.3"/>'
                 % (k["x"] - 0.9, k["y"] + 0.9, k["x"] - 4.0, y1 + 6.0))
        T.append('<text x="%.3f" y="%.3f" %s font-size="1.8" fill="#D01010" text-anchor="end" font-weight="bold">'
                 'LED1: Kathode K = flache Seite, eckiges Pad</text>' % (k["x"] - 4.3, y1 + 7.0, fnt))
    # Polung D1 (rot, V0.2): Kathode = Pad 1 (eckig, Ring im Bestückungsdruck)
    d1 = {x["nr"]: x for x in s["pads"] if x["ref"] == "D1"}
    if "1" in d1:
        T.append('<circle cx="%.4f" cy="%.4f" r="1.35" fill="none" stroke="#D01010" stroke-width="0.3"/>'
                 % (d1["1"]["x"], d1["1"]["y"]))
    T.append("</g>")

    # 50-mm-Linie
    ly = y1 + oy + 14.0
    T.append('<line x1="32" y1="%.3f" x2="82" y2="%.3f" stroke="#000" stroke-width="0.3"/>' % (ly, ly))
    for xx in (32, 82):
        T.append('<line x1="%d" y1="%.3f" x2="%d" y2="%.3f" stroke="#000" stroke-width="0.3"/>' % (xx, ly - 2, xx, ly + 2))
    text(57, ly + 5, "50 mm – nachmessen", 2.6, anker="middle")
    text(32, ly + 11, "Platine %s mm × %s mm" % (komma(x1 - x0), komma(y1 - y0)), 2.4, "#444")

    # Lötreihenfolge
    tx, ty = 104.0, 34.0
    text(tx, ty, "Lötreihenfolge von flach nach hoch", 3.4, fett=True)
    ty += 6
    spalten = [(tx, "Schritt"), (tx + 14, "Bez."), (tx + 28, "Wert/Typ – Bauteil"), (tx + 148, "Höhe"),
               (tx + 165, "Beleg")]
    for x, t in spalten:
        text(x, ty, t, 2.5, fett=True)
    T.append('<line x1="%.1f" y1="%.2f" x2="%.1f" y2="%.2f" stroke="#000" stroke-width="0.2"/>' % (tx, ty + 1.3, tx + 182, ty + 1.3))
    for i, (h, grp) in enumerate(schritte, 1):
        for j, p in enumerate(grp):
            ty += 4.6
            if j == 0:
                text(tx + 4, ty, str(i), 2.5, anker="middle", fett=True)
                text(tx + 148, ty, "%s mm" % komma(h, 2 if h < 10 else 1), 2.5)
            kurz = re.sub(r", RM [\d,]+ mm|, Höhe [\d,]+ mm|, Bauform 0207", "", p["bauteil"])
            text(tx + 14, ty, p["bezeichner"], 2.5, fett=True)
            text(tx + 28, ty, ("%s – %s" % (p["planwert"], kurz))[:72], 2.3)
            text(tx + 165, ty, p["quelle"], 2.4, "#444")
        T.append('<line x1="%.1f" y1="%.2f" x2="%.1f" y2="%.2f" stroke="#BBB" stroke-width="0.15"/>' % (tx, ty + 1.4, tx + 182, ty + 1.4))
    ty += 9
    text(tx, ty, "Hinweise", 3.0, fett=True)
    for h in HINWEISE:
        rein = re.sub(r"\*\*|`", "", h)
        zeilen, z = [], ""
        for wort in rein.split():
            if len(z) + len(wort) + 1 > 104:
                zeilen.append(z)
                z = wort
            else:
                z = (z + " " + wort).strip()
        zeilen.append(z)
        for k, zz in enumerate(zeilen):
            ty += 4.0
            text(tx + (0 if k == 0 else 3), ty, ("• " if k == 0 else "") + zz, 2.3, "#D01010" if rein.startswith("LED1") else "#000")
    T.append("</svg>")
    return "\n".join(T)


# ---------------------------------------------------------------- Bestellblatt
def bestellblatt(s, gerber, bohr, zip_sha):
    x0, y0, x1, y1 = s["umriss"]
    e = gerber["Edge.Cuts"]
    pts = [(o["seg"][1], -o["seg"][2]) for o in e.objekte if o["typ"] == "draw"] + \
          [(o["seg"][3], -o["seg"][4]) for o in e.objekte if o["typ"] == "draw"]
    bx, by = max(p[0] for p in pts) - min(p[0] for p in pts), max(p[1] for p in pts) - min(p[1] for p in pts)
    via_d = sorted(set(v["d"] for v in s["vias"]))
    via_b = sorted(set(v["bohr"] for v in s["vias"]))
    bahn = sorted(set(t["w"] for t in s["bahnen"]))
    bohr_min = min(min(ex.werkzeuge.values()) for ex in bohr)
    L = []
    w = L.append
    w("# Bestellblatt Leiterplatte JLCPCB – Knotenplatine CAN-Lernprüfstand")
    w("")
    w("Erzeugt von `knoten/scripts/gen_bestellunterlagen.py`. Bestellt wird nur die unbestückte Leiterplatte. "
      "**Fertigungsfreigabe vom Nutzer am 21.11.2026 erteilt** für genau die Datei unten (Passprobe 1:1, Passprobe J5, "
      "Sichtprüfung der Gerber-Daten, Urteil zum Bestückungsdruck; `knoten/reports/ABNAHME.md`). Bestellt wird von Hand "
      "nach `doku/Anleitung-Bestellung.md`. **Von Claude Code ist nichts hochgeladen oder bestellt.**")
    w("")
    w("## Datei")
    w("")
    w("| | |")
    w("|---|---|")
    w("| Hochladen | `knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip` |")
    w("| SHA-256 | `%s` |" % zip_sha)
    w("| Inhalt | 7 Gerber-Lagen (F.Cu, B.Cu, F.Mask, B.Mask, F.Silkscreen, B.Silkscreen, Edge.Cuts), Bohrdaten PTH und NPTH |")
    w("| Prüfung | `knoten/reports/FERTIGUNG.md` |")
    w("")
    w("## Festgelegt")
    w("")
    w("| Angabe | Wert | Herkunft | Gegenprobe in den Daten |")
    w("|---|---|---|---|")
    probe = {
        "Lagenzahl": "%d Kupferlagen in der Platinendatei (%s), Gerber F.Cu und B.Cu" % (len(s["kupferlagen"]), ", ".join(s["kupferlagen"])),
        "Leiterplattendicke": "Platinendatei: %s mm" % komma(s["dicke"]),
        "Basismaterial": "steht nicht in den Gerber-Daten",
        "Kupfer außen": "steht nicht in den Gerber-Daten",
        "Fertiger": "–",
        "Stückzahl": "steht nicht in den Gerber-Daten",
    }
    for k, v, h in FESTLEGUNG:
        w("| %s | %s | %s | %s |" % (k, v, h, probe.get(k, "")))
    w("| Abmessungen | %s mm × %s mm | Umriss Edge.Cuts der Platine | aus `Edge_Cuts.gm1` zurückgelesen: %s mm × %s mm |"
      % (komma(x1 - x0), komma(y1 - y0), komma(bx, 3), komma(by, 3)))
    w("")
    w("JLCPCB bietet für FR-4 die Dicke 1,6 mm und für 2 Lagen außen 1 oz an (Nr. 27, Capabilities-Seite vom "
      "14.11.2026). Dickentoleranz laut Nr. 27 ±10 % ab 1,0 mm, bei 1,6 mm also 1,44 mm bis 1,76 mm.")
    w("")
    w("## Aus den Fertigungsdaten folgend (zur Kontrolle im Bestellformular)")
    w("")
    w("Keine neuen Festlegungen, sondern Eigenschaften der Daten. Die Feldnamen im Bestellformular sind hier nicht "
      "belegt; beim Bestellen den passenden Eintrag suchen.")
    w("")
    w("| Eigenschaft | Wert in den Daten |")
    w("|---|---|")
    w("| verschiedene Entwürfe in der Datei | 1 (eine Platine, kein Nutzen) |")
    w("| Durchkontaktierungen | %d Stück, Ø %s mm, Bohrung %s mm; von Lötstopplack abgedeckt (keine Maskenöffnung) |"
      % (len(s["vias"]), "/".join(komma(v) for v in via_d), "/".join(komma(v) for v in via_b)))
    w("| kleinste Bohrung | %s mm |" % komma(bohr_min))
    w("| Leiterbahnbreiten | %s mm, Abstand mindestens 0,25 mm |" % ", ".join(komma(b) for b in bahn))
    w("| Halblöcher, Goldkontakte, Kantenmetallisierung | keine |")
    w("| Bestückungsdruck | nur oben; unten leer |")
    w("| Platzhalter für die Auftragsnummer („JLCJLCJLCJLC“) | keiner (Festlegung) |")
    w("")
    w("## Bei der Bestellung zu wählen (nicht festgelegt)")
    w("")
    w("Nur aufgelistet. Die Auswahl trifft der Nutzer bei der Bestellung.")
    w("")
    w("| Option | Hinweis |")
    w("|---|---|")
    w("| Farbe (Lötstopplack, damit auch Bestückungsdruck) | Nr. 27 nennt Green, Purple, Red, Yellow, Blue, White, Black. |")
    w("| Oberfläche | Nr. 27: HASL (mit Blei / bleifrei), ENIG, OSP. |")
    w("| Markierung (Auftragsnummer) | Nichts ändern. Laut der JLCPCB-Hilfe „How to mark on PCB“ (Stand 22.05.2026, "
      "https://jlcpcb.com/help/article/How-to-mark-on-PCB; Recherche Claude im Chat, nicht abgelegt) gibt es die "
      "Auftragsnummer seit Mai 2026 nicht mehr. Auf der Platine ist kein Platzhalter vorgesehen (Festlegung). |")
    w("| Prüfung der Produktionsdatei | Option im Formular, Kosten und Ablauf dort. |")
    w("| Versandart | im Formular |")
    w("")
    w("## Vor dem Absenden")
    w("")
    w("- Gerber-Ansicht im JLCPCB-Formular mit `knoten/reports/Fertigung_Gerber_rueckgelesen.pdf` vergleichen "
      "(Umriss, Bohrungen, Bestückungsdruck oben).")
    w("- Erkannte Lagenzahl 2 und Maße %s mm × %s mm im Formular prüfen." % (komma(x1 - x0), komma(y1 - y0)))
    w("- Passprobe 1:1 der fertigen Platine und Abnahme „Vor der Bestellung“ abgeschlossen (`knoten/reports/ABNAHME.md`).")
    w("")
    return L


def main():
    for p in (POS, NETZ, ZIP):
        if not os.path.exists(p):
            print("FEHLER: Eingabe fehlt:", p)
            return 3
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        print("FEHLER: rsvg-convert fehlt (brew install librsvg)")
        return 3
    pos = positionen()
    netz = netzliste()
    s = platine_lesen()
    abw = abgleich(pos, netz, s)

    with zipfile.ZipFile(ZIP) as z:
        daten = {n: z.read(n).decode("ascii", "replace") for n in z.namelist()}
    gerber, bohr = {}, []
    for n, t in daten.items():
        if n.endswith(".drl"):
            bohr.append(gl.Excellon(t))
        else:
            g = gl.Gerber(t)
            ff = ",".join(g.attribute.get("FileFunction", []))
            name = {"Soldermask,Top": "F.Mask", "Legend,Top": "F.SilkS", "Profile,NP": "Edge.Cuts"}.get(ff)
            if name:
                gerber[name] = g
    zip_sha = hashlib.sha256(open(ZIP, "rb").read()).hexdigest()

    schritte = loetreihenfolge(pos)
    with open(os.path.join(F, "BESTELLLISTE.md"), "w", encoding="utf-8") as fh:
        L = bestellliste(pos)
        L += ["## Abgleich", "", "Jedes Bauteil der Netzliste hat eine Bestellposition, Werte gleich, Kontaktzahl der "
              "Leisten = Pads des Footprints: %s" % ("ja" if not abw else "**nein**"), ""] + ["- Abweichung: %s" % x for x in abw]
        fh.write("\n".join(L) + "\n")
    with open(os.path.join(F, "BESTUECKUNG.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(bestueckung_md(schritte)) + "\n")
    with open(os.path.join(F, "BESTELLBLATT_JLCPCB.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(bestellblatt(s, gerber, bohr, zip_sha)) + "\n")
    tmp = tempfile.mkdtemp(prefix="bestueckungsplan_")
    try:
        svg = os.path.join(tmp, "plan.svg")
        with open(svg, "w", encoding="utf-8") as fh:
            fh.write(plan_svg(s, pos, schritte, gerber, bohr))
        subprocess.run([rsvg, "-f", "pdf", "-o", PLAN, svg], check=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("geschrieben: BESTELLBLATT_JLCPCB.md, BESTELLLISTE.md, bestellliste_1_knoten.csv, bestellliste_4_knoten.csv, "
          "BESTUECKUNG.md, %s" % os.path.basename(PLAN))
    for x in abw:
        print("  Abweichung:", x)
    return 1 if abw else 0


if __name__ == "__main__":
    sys.exit(main())
