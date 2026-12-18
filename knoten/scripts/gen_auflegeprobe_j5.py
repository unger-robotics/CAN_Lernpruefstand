#!/usr/bin/env python3
"""Auflegeprobe J5 (Wannenstecker 2x5, V0.2) im Maßstab 1:1 als PDF (A4 hoch).

Liest die Geometrie aus der Footprint-Kopie IDC-Header_2x05_P2.54mm_Vertical in
Connector_CAN_Lernpruefstand.pretty (Parser und Zeichenfunktionen aus gen_auflegeprobe.py),
zeichnet ein SVG in Millimetern und wandelt es mit rsvg-convert in ein PDF.
Draufsicht auf die Bestückungsseite, nicht gespiegelt: Den vorhandenen Wannenstecker mit den
Stiften nach unten auflegen.

Pinbelegung von Hand aus Anforderungen.md (Festlegung V0.2, J5), nicht aus dem Schaltplan.

Aufruf aus dem Projektwurzelverzeichnis:  python3 knoten/scripts/gen_auflegeprobe_j5.py
Ausgabe: knoten/reports/Auflegeprobe_J5_1zu1.pdf (+ .svg). Kein Build-Skript ruft es auf.
"""
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_auflegeprobe import Svg, kind, parse, wert, zeichne_fp  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HIER)
PRETTY = os.path.join(OUT, "Connector_CAN_Lernpruefstand.pretty")
FP_J5 = "IDC-Header_2x05_P2.54mm_Vertical"

# Anforderungen.md, J5 (Festlegung Nutzer 15.11.2026): ungerade Pins in einer Reihe, gerade in der anderen
J5_NAMEN = {1: "D0 (R3)", 2: "D1 (R4)", 3: "D4 (R5)", 4: "D5 (R6)", 5: "D6 (R7)", 6: "D7 (R8)",
            7: "frei", 8: "frei", 9: "GND", 10: "3V3"}


def lade():
    with open(os.path.join(PRETTY, FP_J5 + ".kicad_mod"), encoding="utf-8") as fh:
        fp = parse(fh.read())
    pads, grafik = [], []
    for p in kind(fp, "pad"):
        at = [float(v) for v in wert(p, "at")[:2]]
        form = "rect" if p[3] in ("rect", "roundrect") else p[3]   # Pad 1 (roundrect) eckig zeichnen
        pads.append({"nr": p[1], "typ": p[2], "form": form, "x": at[0], "y": at[1],
                     "size": [float(v) for v in wert(p, "size")], "drill": float(wert(p, "drill")[0])})
    for g in fp[1:]:
        if not isinstance(g, list) or g[0] not in ("fp_line", "fp_arc", "fp_circle", "fp_poly", "fp_text"):
            continue
        if wert(g, "layer")[0] not in ("F.SilkS", "F.Fab"):
            continue
        if g[0] == "fp_text" and "${" in g[2]:
            continue
        grafik.append((g[0], wert(g, "layer")[0], g))
    grafik.sort(key=lambda t: t[1] == "F.SilkS")
    return pads, grafik


def main():
    svg = Svg()
    svg.text(15, 15, "Auflegeprobe J5 – Wannenstecker 2 × 5, Knotenplatine V0.2", 4.0, weight="bold")
    svg.text(15, 21, "Maßstab 1:1. Drucken mit „Tatsächliche Größe“ / 100 %, nicht „An Seite anpassen“. "
                     "Vor der Probe beide 50-mm-Linien nachmessen.", 2.6)
    svg.text(15, 25.5, "Draufsicht auf die Bestückungsseite, nicht gespiegelt. Den vorhandenen Wannenstecker mit den "
                       "Stiften nach unten auflegen.", 2.6)
    svg.text(15, 30, "Rot: Pad 1,7 mm mit Bohrung 1,0 mm (Pad 1 eckig). Schwarz: Bestückungsdruck mit Dreieck an Pin 1. "
                     "Grau gestrichelt: Körper laut Footprint.", 2.6)

    pads, grafik = lade()
    ox, oy = 98.73, 60.0          # Ursprung = Pad 1; Körpermitte bei x = 1,27

    def beschr(svg_, p, x, y, name):
        nr = int(p["nr"])
        if nr % 2:                # ungerade Reihe links
            svg_.text(x - 11.0, y + 0.55, "%d %s" % (nr, name), 1.6, "end")
        else:
            svg_.text(x + 6.0, y + 0.55, "%d %s" % (nr, name), 1.6, "start")

    svg.text(15, 42, "J5 – " + FP_J5, 3.0, weight="bold")
    svg.text(15, 46.5, "Footprint aus KiCad 10.0.8 (Kopie, Druck 0,15 mm). Beleg: CNC Tech 3020-XX-0100-00 (Nr. 34), "
                       "Bohrbild 1,02 mm, Körper 9,0 × 20,32 mm.", 2.4)
    zeichne_fp(svg, pads, grafik, ox, oy, J5_NAMEN, beschr)
    svg.text(ox - 3.7, oy + 5.08 + 0.55, "Nase ▸", 1.4, "end", farbe="#444")

    y = 100.0
    schritte = [
        "Prüfen am vorhandenen Wannenstecker:",
        "1. Alle zehn Stifte treffen die Bohrungen, ohne zu klemmen.",
        "2. Der Körper deckt sich mit dem gestrichelten Umriss (Breite etwa 9 mm, Länge etwa 20,3 mm).",
        "3. Die Nase (Schlitz in der Wand) liegt auf der linken Seite, auf der Seite von Pin 1, 3, 5, 7, 9.",
        "4. Das Dreieck auf dem Stecker zeigt auf Pin 1 (eckiges Pad, oben links).",
        "5. Pfostenbuchse mit Flachbandkabel aufstecken: Die markierte Ader (Ader 1) liegt an Pin 1.",
        "6. Durchgang messen: Ader 1 an Pin 1, Ader 2 an Pin 2, Ader 10 an Pin 10.",
        "Weicht etwas ab: nicht anpassen, sondern melden. Maße des Steckers bitte notieren.",
    ]
    for i, s in enumerate(schritte):
        svg.text(15, y + i * 5.0, s, 2.6, weight="bold" if i == 0 else "normal")

    svg.text(15, 148, "Belegung (Anforderungen.md, Festlegung 15.11.2026): je Signal 330 Ω in Reihe (R3 bis R8). "
                      "Pin 7 und 8 sind nicht verbunden.", 2.4)
    svg.text(15, 152, "Gegenstücke X21 (Aktorplatine) und X41 (Sensorplatine) sind 1:1 belegt.", 2.4)

    # Referenzlinien 50 mm
    x0, y0 = 30.0, 250.0
    svg.line(x0, y0, x0 + 50, y0, 0.3)
    for i in range(0, 51, 10):
        svg.line(x0 + i, y0 - (2.0 if i % 50 == 0 else 1.2), x0 + i, y0 + (2.0 if i % 50 == 0 else 1.2), 0.2)
    svg.text(x0 + 25, y0 + 6, "Referenz waagrecht: 50,0 mm", 2.6, "middle")
    xs, ys = 150.0, 190.0
    svg.line(xs, ys, xs, ys + 50, 0.3)
    for i in range(0, 51, 10):
        svg.line(xs - (2.0 if i % 50 == 0 else 1.2), ys + i, xs + (2.0 if i % 50 == 0 else 1.2), ys + i, 0.2)
    svg.text(xs + 4, ys + 26, "Referenz senkrecht: 50,0 mm", 2.6, "start")
    svg.text(15, 285, "Erzeugt mit knoten/scripts/gen_auflegeprobe_j5.py aus der .kicad_mod (Stand 15.11.2026). "
                      "Prüfgrundlage: doku/Anforderungen.md, Bauteilliste V0.2.", 2.2)

    os.makedirs(os.path.join(OUT, "reports"), exist_ok=True)
    pfad_svg = os.path.join(OUT, "reports", "Auflegeprobe_J5_1zu1.svg")
    pfad_pdf = os.path.join(OUT, "reports", "Auflegeprobe_J5_1zu1.pdf")
    with open(pfad_svg, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(svg.svg())
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        print("FEHLER: rsvg-convert fehlt (brew install librsvg)")
        sys.exit(3)
    subprocess.run([rsvg, "-f", "pdf", "-o", pfad_pdf, pfad_svg], check=True)
    print("geschrieben:", os.path.relpath(pfad_pdf, os.path.dirname(OUT)))


if __name__ == "__main__":
    main()
