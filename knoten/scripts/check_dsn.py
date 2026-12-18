#!/usr/bin/env python3
"""Stufe 4 CAN-Lernprüfstand: Regeln in der Specctra-DSN gegen die Sollwerte prüfen.

Nachweis, dass die Platinenregeln beim Freerouting ankommen. Sollwerte von Hand in
scripts/soll/routing_regeln.csv und scripts/soll/sperrflaechen_soll.csv (nicht aus Generator oder Platine).
Koordinaten: DSN in µm (resolution um), y nach oben; umgerechnet auf Platinenkoordinaten (Ursprung linke obere
Ecke des Umrisses, y nach unten, mm).
Ausgabe: knoten/reports/DSN_PRUEFUNG.md.  Exit 0 = bestanden, 1 = Abweichung, 3 = Eingabe fehlt.
Aufruf: python3 knoten/scripts/check_dsn.py
"""
import csv
import math
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sexpr import find, find_all, parse  # noqa: E402

OUT = os.path.dirname(HIER)
DSN = os.path.join(OUT, "reports", "freerouting", "CAN_Lernpruefstand.dsn")
REGELN = os.path.join(HIER, "soll", "routing_regeln.csv")
SPERR = os.path.join(HIER, "soll", "sperrflaechen_soll.csv")
BERICHT = os.path.join(OUT, "reports", "DSN_PRUEFUNG.md")
TOL = 0.001                                   # mm
KLASSE_DSN = {"Default": "kicad_default", "Versorgung": "Versorgung"}
LAGEN = ("F.Cu", "B.Cu")

zeilen, fehler = [], []


def pruef(was, soll, ist, ok):
    zeilen.append((was, soll, ist, "ja" if ok else "**nein**"))
    if not ok:
        fehler.append(was)


def lese_csv(p):
    with open(p, encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def zahl(s):
    return float(str(s))


def seg_abstand(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == dy == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def innen(px, py, pts):
    c = False
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def main():
    for p in (DSN, REGELN, SPERR):
        if not os.path.exists(p):
            print("FEHLER: Eingabe fehlt:", p)
            return 3
    with open(DSN, encoding="utf-8") as fh:
        text = fh.read()
    # (string_quote ") enthält ein einzelnes Anführungszeichen, das der KiCad-Parser nicht kennt
    text = re.sub(r'\(string_quote\s+"\s*\)', "", text)
    root = parse(text)
    st, lib, net = find(root, "structure"), find(root, "library"), find(root, "network")
    if find(root, "resolution")[1:] != ["um", "10"] or find(root, "unit")[1] != "um":
        print("FEHLER: unerwartete Einheit in der DSN")
        return 3
    um = 1000.0

    # ---------------------------------------------------------------- Umriss, Koordinaten
    pfad = find(find(st, "boundary"), "path")
    werte = [zahl(v) for v in pfad[3:]]
    bx, by = werte[0::2], werte[1::2]
    x0, ytop = min(bx), max(by)

    def P(X, Y):                                  # DSN-µm -> Platine mm
        return (X - x0) / um, (ytop - Y) / um

    soll = {(r["Groesse"], r["Objekt"]): r for r in lese_csv(REGELN)}
    for g, ist in (("Platine Breite", (max(bx) - min(bx)) / um), ("Platine Hoehe", (max(by) - min(by)) / um)):
        s = zahl(soll[(g, "Umriss")]["Soll"])
        pruef("Umriss: %s" % g.split()[1], "%.2f mm" % s, "%.2f mm" % ist, abs(s - ist) < TOL)

    # ---------------------------------------------------------------- Grundregel, Netzklassen
    r = find(st, "rule")
    pruef("Grundregel (structure/rule): Breite", "0.25 mm (Default)", "%.3f mm" % (zahl(find(r, "width")[1]) / um),
          abs(zahl(find(r, "width")[1]) / um - zahl(soll[("Leiterbahnbreite", "Default")]["Soll"])) < TOL)
    cl = [c for c in find_all(r, "clearance") if len(c) == 2]
    pruef("Grundregel (structure/rule): Abstand", "0.25 mm (Default)", "%.3f mm" % (zahl(cl[0][1]) / um),
          abs(zahl(cl[0][1]) / um - zahl(soll[("Abstand", "Default")]["Soll"])) < TOL)

    via_name = str(find(st, "via")[1])
    klassen = {}
    for k in find_all(net, "class"):
        name = str(k[1])
        netze = [str(x) for x in k[2:] if not isinstance(x, list)]
        kr = find(k, "rule")
        uv = find(find(k, "circuit"), "use_via")
        klassen[name] = dict(netze=netze, breite=zahl(find(kr, "width")[1]) / um,
                             abstand=zahl(find(kr, "clearance")[1]) / um, via=str(uv[1]) if uv else None)
    alle_netze = sorted(str(n[1]) for n in find_all(net, "net"))
    for kl, dname in KLASSE_DSN.items():
        k = klassen.get(dname)
        if k is None:
            pruef("Netzklasse %s vorhanden" % kl, dname, "fehlt", False)
            continue
        for g, feld in (("Leiterbahnbreite", "breite"), ("Abstand", "abstand")):
            s = zahl(soll[(g, kl)]["Soll"])
            pruef("Netzklasse %s: %s" % (kl, g), "%.2f mm" % s, "%.3f mm" % k[feld], abs(s - k[feld]) < TOL)
        pruef("Netzklasse %s: Durchkontaktierung" % kl, via_name, k["via"], k["via"] == via_name)
    sv = sorted(soll[("Netze", "Versorgung")]["Soll"].split())
    pruef("Netzklasse Versorgung: Netze", " ".join(sv), " ".join(sorted(klassen.get("Versorgung", {}).get("netze", []))),
          sorted(klassen.get("Versorgung", {}).get("netze", [])) == sv)
    zugeordnet = sorted(n for k in klassen.values() for n in k["netze"])
    pruef("jedes Netz genau einer Klasse", "%d Netze" % len(alle_netze), "%d Zuordnungen" % len(zugeordnet),
          zugeordnet == alle_netze)

    # ---------------------------------------------------------------- Durchkontaktierung
    ps = [p for p in find_all(lib, "padstack") if str(p[1]) == via_name]
    m = re.search(r"_(\d+(?:\.\d+)?):(\d+(?:\.\d+)?)_um$", via_name)
    d_soll = zahl(soll[("Durchkontaktierung Durchmesser", "alle Netze")]["Soll"])
    b_soll = zahl(soll[("Durchkontaktierung Bohrung", "alle Netze")]["Soll"])
    rr_soll = zahl(soll[("Durchkontaktierung Restring", "alle Netze")]["Soll"])
    if not ps or not m:
        pruef("Padstack der Durchkontaktierung", via_name, "fehlt", False)
    else:
        formen = {str(s[1][1]): zahl(s[1][2]) / um for s in find_all(ps[0], "shape") if s[1][0] == "circle"}
        for lg in LAGEN:
            pruef("Durchkontaktierung %s: Kupfer-Ø (Padstack)" % lg, "%.2f mm" % d_soll,
                  "%.3f mm" % formen.get(lg, -1), abs(formen.get(lg, -1) - d_soll) < TOL)
        d, b = zahl(m.group(1)) / um, zahl(m.group(2)) / um
        pruef("Durchkontaktierung: Bohrung (nur im Padstack-Namen)", "%.2f mm" % b_soll, "%.3f mm" % b,
              abs(b - b_soll) < TOL)
        pruef("Durchkontaktierung: Restring (Ø − Bohrung)/2", "≥ %.2f mm" % rr_soll, "%.3f mm" % ((d - b) / 2),
              (d - b) / 2 >= rr_soll - TOL)

    # ---------------------------------------------------------------- Sperrflächen
    # Fläche auf Strukturebene (Regelbereiche aus gen_pcb.py): (keepout "" (polygon LAGE 0 x y ...))
    poly = []
    for kind in ("keepout", "wire_keepout", "via_keepout"):
        for k in find_all(st, kind):
            pg = find(k, "polygon")
            if pg is None:
                continue
            v = [zahl(x) for x in pg[3:]]
            pts = [P(v[i], v[i + 1]) for i in range(0, len(v), 2)]
            if len(pts) > 1 and pts[0] == pts[-1]:          # geschlossener Pfad: Endpunkt = Anfangspunkt
                pts = pts[:-1]
            poly.append((kind, str(pg[1]), pts))
    # Kreise in Bauteilbildern (NPTH-Freiraum): (image NAME ... (keepout "" (circle LAGE D [x y])))
    bilder = {str(i[1]): i for i in find_all(lib, "image")}
    kreise = []
    for comp in find_all(find(root, "placement"), "component"):
        img = bilder.get(str(comp[1]))
        for pl in find_all(comp, "place"):
            X, Y, seite, rot = zahl(pl[2]), zahl(pl[3]), str(pl[4]), math.radians(zahl(pl[5]))
            for k in (find_all(img, "keepout") if img else []):
                c = find(k, "circle")
                if c is None:
                    continue
                ix, iy = (zahl(c[3]), zahl(c[4])) if len(c) > 4 else (0.0, 0.0)
                if seite == "back":
                    ix = -ix
                ax = X + ix * math.cos(rot) - iy * math.sin(rot)
                ay = Y + ix * math.sin(rot) + iy * math.cos(rot)
                kreise.append((str(k[0]), str(c[1]), zahl(c[2]) / um, P(ax, ay), str(pl[1])))

    sperr_zeilen = []
    for s in lese_csv(SPERR):
        art, sx, sy, wert = s["Art"], zahl(s["x"]), zahl(s["y"]), zahl(s["Mass"])
        for lg in LAGEN:
            if art == "Sperrkreis Radius":
                tr = [(kind, pts) for kind, l, pts in poly if l == lg and innen(sx, sy, pts)]
                best = None
                for kind, pts in tr:
                    rmin = min(seg_abstand(sx, sy, *a, *b) for a, b in zip(pts, pts[1:] + pts[:1]))
                    rmax = max(math.hypot(x - sx, y - sy) for x, y in pts)
                    if best is None or rmin > best[1]:
                        best = (kind, rmin, rmax)
                ok = best is not None and best[0] == "keepout" and best[1] >= wert - TOL
                ist = "fehlt" if best is None else "%s, Innenkreis r = %.3f, Außenkreis r = %.3f" % best
                sperr_zeilen.append((s["Name"], lg, "Kreis r ≥ %.2f, Mitte (%.2f | %.2f)" % (wert, sx, sy), ist, ok))
            elif art == "NPTH-Sperrkreis Durchmesser":
                tr = [k for k in kreise if k[1] == lg and math.hypot(k[3][0] - sx, k[3][1] - sy) < 0.01]
                ok = len(tr) == 1 and tr[0][0] == "keepout" and abs(tr[0][2] - wert) < TOL
                ist = ("Ø %.3f, Mitte (%.3f | %.3f), Bild von %s" % (tr[0][2], tr[0][3][0], tr[0][3][1], tr[0][4])
                       if tr else "fehlt")
                sperr_zeilen.append((s["Name"], lg, "Ø %.2f, Mitte (%.2f | %.2f)" % (wert, sx, sy), ist, ok))
            elif art == "Sperrstreifen Breite":
                B, H = (max(bx) - min(bx)) / um, (max(by) - min(by)) / um
                seite = s["Name"].split()[1]
                soll_r = {"oben": (0, 0, B, wert), "unten": (0, H - wert, B, H),
                          "links": (0, 0, wert, H), "rechts": (B - wert, 0, B, H)}[seite]
                ok = False
                ist = "fehlt"
                for kind, l, pts in poly:
                    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                    if l == lg and len(pts) == 4 and min(xs) <= soll_r[0] + TOL and min(ys) <= soll_r[1] + TOL \
                            and max(xs) >= soll_r[2] - TOL and max(ys) >= soll_r[3] - TOL \
                            and (max(xs) - min(xs) <= wert + TOL or max(ys) - min(ys) <= wert + TOL):
                        ok = kind == "keepout"
                        ist = "%s, x %.3f–%.3f, y %.3f–%.3f" % (kind, min(xs), max(xs), min(ys), max(ys))
                        break
                sperr_zeilen.append((s["Name"], lg, "Streifen %.2f mm, x %.2f–%.2f, y %.2f–%.2f" % (wert, soll_r[0], soll_r[2], soll_r[1], soll_r[3]),
                                     ist, ok))
            else:
                sperr_zeilen.append((s["Name"], lg, art, "unbekannte Art", False))
    for z in sperr_zeilen:
        if not z[4]:
            fehler.append("Sperrfläche %s %s" % (z[0], z[1]))
    wiring = find(root, "wiring")
    n_wire = len([w for w in (wiring[1:] if wiring else []) if isinstance(w, list)])
    pruef("DSN ohne Leiterbahnen (Ausgang Platzierung)", "0", str(n_wire), n_wire == 0)

    # ---------------------------------------------------------------- Bericht
    L = ["# DSN-Prüfung (Stufe 4, vor Freerouting)", "",
         "Erzeugt von `knoten/scripts/check_dsn.py`. Geprüft wird `knoten/reports/freerouting/CAN_Lernpruefstand.dsn` "
         "(Export mit pcbnew.ExportSpecctraDSN aus der platzierten Platine) gegen die Sollwerte in "
         "`scripts/soll/routing_regeln.csv` und `scripts/soll/sperrflaechen_soll.csv`. Koordinaten in mm, Ursprung "
         "linke obere Ecke des Umrisses, y nach unten.", "",
         "**Ergebnis: %s** – %d Abweichungen." % ("BESTANDEN" if not fehler else "NICHT BESTANDEN", len(fehler)), "",
         "## Regeln", "", "| Prüfung | Soll | Ist in der DSN | stimmt |", "|---|---|---|---|"]
    L += ["| %s | %s | %s | %s |" % z for z in zeilen]
    L += ["", "## Sperrflächen", "",
          "`keepout` sperrt in Specctra Leiterbahnen und Durchkontaktierungen. Sperrkreise sind 32-Ecke, die den Kreis "
          "umschließen: Innenkreis = kleinster Abstand der Kanten zur Mitte (muss ≥ Soll sein).", "",
          "| Name | Lage | Soll (mm) | Ist in der DSN (mm) | stimmt |", "|---|---|---|---|---|"]
    L += ["| %s | %s | %s | %s | %s |" % (z[0], z[1], z[2], z[3], "ja" if z[4] else "**nein**") for z in sperr_zeilen]
    L += ["", "## Hinweise", "",
          "- Specctra kennt keinen eigenen Kantenabstand; die DSN enthält nur den Umriss (`boundary`). Der Abstand "
          "Kupfer zur Kante kommt deshalb über die Sperrstreifen in die DSN.",
          "- Specctra kennt keine Bohrung. Die Bohrung der Durchkontaktierung steht nur im Padstack-Namen; KiCad liest "
          "sie beim SES-Import daraus zurück. Geprüft wird sie nach dem Import auf der Platine (ROUTING.md).",
          "- Unbeschichtetes Loch zu Kupfer: KiCad schreibt um jedes NPTH einen Sperrkreis mit Ø Loch + 2 × 0,30 mm.",
          "- Loch zu Loch (0,50 mm) steht nicht in der DSN; das prüft der DRC nach dem Import.", ""]
    with open(BERICHT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    print("DSN-Prüfung: %s – %d Abweichungen; Bericht: knoten/reports/DSN_PRUEFUNG.md"
          % ("BESTANDEN" if not fehler else "NICHT BESTANDEN", len(fehler)))
    for f in fehler:
        print("  Abweichung:", f)
    return 0 if not fehler else 1


if __name__ == "__main__":
    sys.exit(main())
