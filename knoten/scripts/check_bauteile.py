#!/usr/bin/env python3
"""Footprints J3 und TP1 gegen die Herstellerdatenblätter prüfen.

Sollwerte von Hand abgeschrieben, nicht aus den Footprints abgeleitet:
  J3  Phoenix Contact MKDS 1,5/ 2-5,08, 1715721 (Nr. 28, Katalogexport 09.11.2026)
      S. 7 Bohrplan: Bohrung Ø 1,3 mm, Raster 5,08 mm, äußerer Stift 2,54 mm vom Gehäuserand,
      Stiftreihe 4,6 mm vom Gehäuserand; S. 3/6: Länge (Tiefe) 9,8 mm, Breite 10,16 mm;
      S. 6 Seitenansicht: Leitereinführung an der senkrechten Front, Stift 4,6 mm hinter der Front.
  J6  gleicher Footprint wie J3 (F12, V0.2); geprüft wird nur die Leitereinführung: zur Kante (Mechanik V0.2),
      an einer anderen Kante als J3 („getrennt von J3, nicht zu verwechseln“).
  TP1 Keystone 5011 (Nr. 29, Katalog K75 S. 62; gleichlautend Nr. 14, M65 S. 56)
      Mtg. Hole .063 (1.6) Diameter; Basis .125 [3.2] DIA.
Ist: Footprints in den Projektbibliotheken (dieselben Dateien, die gen_pcb.py platziert), dazu die Lage aus
reports/platzierung.json für die Richtung der Leitereinführung von J3.
Aufruf: python3 knoten/scripts/check_bauteile.py   Bericht: reports/BAUTEILPRUEFUNG.md
Exit 0 = bestanden, 1 = Abweichung, 3 = Eingabe fehlt.
"""
import json
import math
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sexpr import find, find_all, parse  # noqa: E402

OUT = os.path.dirname(HIER)
FP_J3 = os.path.join(OUT, "TerminalBlock_CAN_Lernpruefstand.pretty",
                     "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal.kicad_mod")
FP_TP1 = os.path.join(OUT, "CAN_Lernpruefstand.pretty", "TestPoint_Keystone_5010-5014_Multipurpose.kicad_mod")
PLATZ = os.path.join(OUT, "reports", "platzierung.json")
BERICHT = os.path.join(OUT, "reports", "BAUTEILPRUEFUNG.md")
TOL = 0.005      # mm; Zoll-Angaben (.063 = 1,6002 mm) liegen innerhalb

# ---- Soll (Datenblatt) ----
J3_BOHRUNG, J3_RASTER, J3_RAND_SEITE, J3_FRONT, J3_TIEFE, J3_BREITE = 1.3, 5.08, 2.54, 4.6, 9.8, 10.16
TP1_BOHRUNG, TP1_BASIS = 0.063 * 25.4, 3.2     # Basis: Katalog druckt „.125 [3.2]“; .125" = 3,175 mm, Footprint nutzt 3,2

zeilen, fehler = [], []


def pruef(name, soll, ist, quelle, tol=TOL):
    ok = ist is not None and abs(soll - ist) <= tol
    zeilen.append("| %s | %.3f | %s | %s | %s |" % (name, soll, "%.3f" % ist if ist is not None else "fehlt", quelle,
                                                     "ja" if ok else "**nein**"))
    if not ok:
        fehler.append(name)


def lies(p):
    with open(p, encoding="utf-8") as fh:
        return parse(fh.read())


def pads(root):
    res = []
    for p in find_all(root, "pad"):
        at, dr, sz = find(p, "at"), find(p, "drill"), find(p, "size")
        res.append((str(p[1]), float(at[1]), float(at[2]), float(dr[1]) if dr else None, float(sz[1])))
    return res


def fab_rahmen(root):
    xs, ys = [], []
    for el in root[1:]:
        if isinstance(el, list) and el[0] in ("fp_line", "fp_rect") and find(el, "layer")[1] == "F.Fab":
            for k in ("start", "end"):
                xs.append(float(find(el, k)[1]))
                ys.append(float(find(el, k)[2]))
    return min(xs), min(ys), max(xs), max(ys)


def fab_kreis(root):
    for el in root[1:]:
        if isinstance(el, list) and el[0] == "fp_circle" and find(el, "layer")[1] == "F.Fab":
            c, e = find(el, "center"), find(el, "end")
            return 2 * math.hypot(float(e[1]) - float(c[1]), float(e[2]) - float(c[2]))
    return None


def main():
    for p in (FP_J3, FP_TP1, PLATZ):
        if not os.path.exists(p):
            print("FEHLER: fehlt", p)
            return 3
    # ---------------- J3
    j3 = lies(FP_J3)
    pj = sorted(pads(j3))
    zeilen.extend(["## J3 und J6 – Phoenix Contact MKDS 1,5/ 2-5,08 (1715721) gegen Footprint", "",
                   "Footprint `%s`." % os.path.relpath(FP_J3, os.path.dirname(OUT)), "",
                   "| Prüfgröße | Soll | Ist | Quelle Soll | stimmt |", "|---|---|---|---|---|"])
    pruef("Anzahl Pads", 2, len(pj), "2 Pole")
    for nr, x, y, d, s in pj:
        pruef("Pad %s Bohrung Ø" % nr, J3_BOHRUNG, d, "Nr. 28 S. 7, S. 3 „Bohrlochdurchmesser“")
    pruef("Raster Pad 1 → Pad 2", J3_RASTER, math.hypot(pj[1][1] - pj[0][1], pj[1][2] - pj[0][2]), "Nr. 28 S. 7")
    x1, y1, x2, y2 = fab_rahmen(j3)
    pruef("Gehäusebreite (F.Fab, Richtung Raster)", J3_BREITE, x2 - x1, "Nr. 28 S. 3 Breite [w]")
    pruef("Pad 1 zum Gehäuserand (Richtung Raster)", J3_RAND_SEITE, pj[0][1] - x1, "Nr. 28 S. 7 2,54")
    pruef("Pad 2 zum Gehäuserand (Richtung Raster)", J3_RAND_SEITE, x2 - pj[1][1], "Nr. 28 S. 7 2,54")
    pruef("Gehäusetiefe (F.Fab)", J3_TIEFE, y2 - y1, "Nr. 28 S. 3/6 Länge 9,8")
    pruef("Stiftreihe zur Front (+y-Seite des Footprints)", J3_FRONT, y2 - pj[0][2], "Nr. 28 S. 6/7 4,6")
    pruef("Stiftreihe zur Rückseite (−y)", J3_TIEFE - J3_FRONT, pj[0][2] - y1, "Nr. 28 S. 6: 9,8 − 4,6")
    pl = json.load(open(PLATZ, encoding="utf-8"))["platz"]["J3"]
    rot = pl["rot"] % 360
    richtung = {0: "+y (Unterkante)", 90: "+x (rechte Kante)", 180: "−y (Oberkante)", 270: "−x (linke Kante)"}[rot]
    front_x = pl["x"] - J3_FRONT if rot == 270 else None
    ok = rot == 270
    zeilen.append("| Leitereinführung auf der Platine | −x (linke Kante, wie Modul-K3) | %s; Front bei x = %s mm | "
                  "Festlegung F2; Front = +y-Seite des Footprints | %s |" % (
                      richtung, "%.2f" % front_x if front_x is not None else "–", "ja" if ok else "**nein**"))
    if not ok:
        fehler.append("J3 Einführrichtung")
    # J6 (V0.2): gleicher Footprint, Front zur nächsten Kante, nicht die Kante von J3
    alle = json.load(open(PLATZ, encoding="utf-8"))
    p6, B, H = alle["platz"]["J6"], alle["breite"], alle["hoehe"]
    rot6 = p6["rot"] % 360
    front6 = {0: H - (p6["y"] + J3_FRONT), 90: B - (p6["x"] + J3_FRONT), 180: p6["y"] - J3_FRONT,
              270: p6["x"] - J3_FRONT}[rot6]
    kante6 = {0: "+y (Unterkante)", 90: "+x (rechte Kante)", 180: "−y (Oberkante)", 270: "−x (linke Kante)"}[rot6]
    ok6 = rot6 != rot and 0 <= front6 <= 1.5
    zeilen.append("| J6: Leitereinführung zur Kante, nicht an der Kante von J3 | Front ≤ 1,5 mm vor der Kante, ≠ %s | %s; "
                  "Front %.2f mm vor der Kante | Mechanik V0.2; 1,5 mm Kriterium Claude (J3: 1,0 mm) | %s |" % (
                      richtung, kante6, front6, "ja" if ok6 else "**nein**"))
    if not ok6:
        fehler.append("J6 Einführrichtung")
    zeilen.append("")
    # ---------------- TP1
    tp = lies(FP_TP1)
    pt = pads(tp)
    zeilen.extend(["## TP1 – Keystone 5011 gegen Footprint", "",
                   "Footprint `%s`." % os.path.relpath(FP_TP1, os.path.dirname(OUT)), "",
                   "| Prüfgröße | Soll | Ist | Quelle Soll | stimmt |", "|---|---|---|---|---|"])
    pruef("Anzahl Pads", 1, len(pt), "1 Anschluss")
    pruef("Bohrung Ø (Mtg. Hole .063\")", TP1_BOHRUNG, pt[0][3], "Nr. 29 (K75 S. 62), Nr. 14 (M65 S. 56)")
    pruef("Basis Ø (F.Fab-Kreis, nur Zeichnung)", TP1_BASIS, fab_kreis(tp),
          "Nr. 29 „.125 [3.2] DIA.“ (metrischer Katalogwert; .125\" = 3,175 mm)")
    zeilen.append("| Restring (Pad Ø %.2f − Bohrung) / 2 | ≥ 0,250 | %.3f | Regel Restring | %s |" % (
        pt[0][4], (pt[0][4] - pt[0][3]) / 2, "ja" if (pt[0][4] - pt[0][3]) / 2 >= 0.25 else "**nein**"))
    zeilen.append("")
    kopf = ["# Bauteilprüfung J3, J6 und TP1 gegen Herstellerdatenblätter", "",
            "Erzeugt von `knoten/scripts/check_bauteile.py`. Sollwerte von Hand aus den Datenblättern "
            "(Nummern aus `knoten/referenzen/QUELLEN.csv`), Toleranz %.3f mm." % TOL, "",
            "**Ergebnis: %s** – %d Abweichungen." % ("BESTANDEN" if not fehler else "NICHT BESTANDEN", len(fehler)), ""]
    with open(BERICHT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(kopf + zeilen) + "\n")
    print("Bauteilprüfung J3/J6/TP1: %s – %d Abweichungen" % ("BESTANDEN" if not fehler else "NICHT BESTANDEN", len(fehler)))
    for f in fehler:
        print("  -", f)
    return 0 if not fehler else 1


if __name__ == "__main__":
    sys.exit(main())
