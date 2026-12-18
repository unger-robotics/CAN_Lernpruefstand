#!/usr/bin/env python3
"""Stufe 5 CAN-Lernprüfstand: Kupferflächen vor dem Fertigungsexport neu füllen (an einer Kopie).

Lädt die geroutete Platine, füllt alle Kupferflächen mit pcbnew.ZONE_FILLER neu und speichert das Ergebnis als
Kopie (--out). Die Platinendatei im Projekt bleibt unberührt. Danach werden die gefüllten Polygone
(`filled_polygon`) der Kopie mit denen der Platinendatei verglichen, gelesen mit sexpr.py aus beiden Dateien.
Gleich heißt: der Export aus der Kopie zeigt dieselbe Fläche wie die freigegebene Platine.
Seit V0.2 (21.11.2026): Verglichen wird zuerst exakt (Punkt für Punkt), sonst nach dem Entfernen von Zwischenpunkten,
die genau auf der Geraden zwischen ihren Nachbarn liegen (im Raster 1 nm der Platinendatei, Kreuzprodukt = 0,
Punkt zwischen den Nachbarn). Solche Punkte ändern die Fläche nicht. Der Bericht nennt, wie viele es waren.
V0.2: ZONE_FILLER setzt beim Neufüllen auf einer waagrechten Kante einen Zwischenpunkt mehr als gen_routing.py.

Aufruf (KiCad-Python): $KPY knoten/scripts/fertigung_flaechen.py --out KOPIE.kicad_pcb [--in PLATINE] [--json BERICHT]
Exit 0 = Füllung unverändert, 1 = Füllung weicht ab, 3 = Eingabe fehlt.
"""
import argparse
import json
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sexpr import find, find_all, parse  # noqa: E402

PCB = os.path.join(os.path.dirname(HIER), "CAN_Lernpruefstand.kicad_pcb")


def fuellungen(pfad):
    """{(Flächenname, Lage): [Polygon als Tupel von Punkten], …} aus der Datei."""
    with open(pfad, encoding="utf-8") as fh:
        b = parse(fh.read())
    erg = {}
    for z in find_all(b, "zone"):
        if find(z, "keepout") is not None or find(z, "rule_area") is not None:
            continue
        name = find(z, "name")
        name = name[1] if name else "?"
        for fp in find_all(z, "filled_polygon"):
            lage = find(fp, "layer")[1]
            pts = tuple((xy[1], xy[2]) for xy in find_all(find(fp, "pts"), "xy"))
            erg.setdefault((name, lage), []).append(pts)
    return erg


def nm(pts):
    return [(int(round(float(x) * 1e6)), int(round(float(y) * 1e6))) for x, y in pts]


def ohne_zwischenpunkte(pts):
    """Punkte (nm) ohne die, die exakt auf der Strecke zwischen ihren Nachbarn liegen; Rückgabe (Punkte, entfernt)."""
    p, entfernt = list(pts), 0
    geaendert = True
    while geaendert and len(p) > 3:
        geaendert = False
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
            kreuz = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            skalar = (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])
            if kreuz == 0 and skalar > 0:      # gerade durch, keine Spitze
                del p[i]
                entfernt += 1
                geaendert = True
                break
    return p, entfernt


def flaeche(pts):
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = float(pts[i][0]), float(pts[i][1])
        x2, y2 = float(pts[(i + 1) % len(pts)][0]), float(pts[(i + 1) % len(pts)][1])
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", default=PCB)
    ap.add_argument("--out", required=True)
    ap.add_argument("--json")
    a = ap.parse_args()
    if not os.path.exists(a.inp):
        print("FEHLER: Platine fehlt:", a.inp)
        return 3
    board = pcbnew.LoadBoard(a.inp)
    zonen = [z for z in board.Zones() if not z.GetIsRuleArea()]
    if not zonen:
        print("FEHLER: keine Kupferfläche auf der Platine (zuerst build_routing.sh)")
        return 3
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(a.out, board)

    vorher, nachher = fuellungen(a.inp), fuellungen(a.out)
    zeilen, gleich = [], True
    for k in sorted(set(vorher) | set(nachher)):
        pv, pn = vorher.get(k, []), nachher.get(k, [])
        exakt = pv == pn
        rv = [ohne_zwischenpunkte(nm(x)) for x in pv]
        rn = [ohne_zwischenpunkte(nm(x)) for x in pn]
        geom = exakt or [x for x, _ in rv] == [x for x, _ in rn]
        gleich = gleich and geom
        zeilen.append({"gleich_exakt": exakt, "zwischenpunkte_vorher": sum(n for _, n in rv),
                       "zwischenpunkte_nachher": sum(n for _, n in rn), "flaeche": k[0], "lage": k[1], "polygone_vorher": len(pv), "polygone_nachher": len(pn),
                       "punkte_vorher": sum(len(p) for p in pv), "punkte_nachher": sum(len(p) for p in pn),
                       "mm2_vorher": round(sum(flaeche(p) for p in pv), 3),
                       "mm2_nachher": round(sum(flaeche(p) for p in pn), 3), "gleich": geom})
    erg = {"zonen": len(zonen), "gleich": gleich, "flaechen": zeilen}
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(erg, fh, indent=1, ensure_ascii=False)
    for z in zeilen:
        print("Fläche %s (%s): %d Polygone, %d Punkte, %.3f mm² vorher / %d, %d, %.3f mm² nach dem Neufüllen: %s"
              % (z["flaeche"], z["lage"], z["polygone_vorher"], z["punkte_vorher"], z["mm2_vorher"],
                 z["polygone_nachher"], z["punkte_nachher"], z["mm2_nachher"],
                 ("gleich" if z["gleich_exakt"] else "gleich nach Entfernen von Zwischenpunkten auf Geraden "
                  "(vorher %d, nachher %d)" % (z["zwischenpunkte_vorher"], z["zwischenpunkte_nachher"]))
                 if z["gleich"] else "ABWEICHUNG"))
    return 0 if gleich else 1


if __name__ == "__main__":
    sys.exit(main())
