#!/usr/bin/env python3
"""1:1-Ausdruck der Platzierung als PDF (A4, Maßstab 1) mit schwarzer Schrift.

kicad-cli exportiert ein SVG in Millimetern (Rahmen und Schriftfeld, Umriss, Bestückungsdruck, Höfe, Pads mit
Bohrungen, User.Drawings mit der 50-mm-Referenzlinie). Bestückungsdruck (Standardfarbe #F2EDA1, hellgelb),
User.Drawings (#C2C2C2) und Umriss Edge.Cuts (#D0D2CD) werden für die Lesbarkeit auf Schwarz gesetzt;
Höfe (magenta) und Pads (rot) bleiben farbig. rsvg-convert wandelt das SVG maßstabsgetreu in ein PDF (wie die Auflegeprobe aus Stufe 1).

Aufruf aus dem Projektwurzelverzeichnis:  python3 knoten/scripts/export_1zu1.py [--routing]
Ausgabe: knoten/reports/CAN_Lernpruefstand_Platzierung_1zu1.pdf.  Exit 0 = ok, 3 = Werkzeug/Eingabe fehlt.

--routing (Stufe 4): knoten/reports/CAN_Lernpruefstand_Routing_1zu1.pdf mit drei Seiten A4 quer, Maßstab 1:
  1. Oberseite: F.Cu (rot) mit Bestückungsdruck, Umriss, 50-mm-Linie
  2. Unterseite: B.Cu (blau) mit Bestückungsdruck, Umriss, 50-mm-Linie; Ansicht von oben durch die Platine
     (nicht gespiegelt), deckungsgleich zu Seite 1
  3. beide Lagen übereinander (halbtransparent) mit Bestückungsdruck, Umriss, 50-mm-Linie
"""
import re
import os
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HIER)
PCB = os.path.join(OUT, "CAN_Lernpruefstand.kicad_pcb")
PDF = os.path.join(OUT, "reports", "CAN_Lernpruefstand_Platzierung_1zu1.pdf")
PDF_ROUTING = os.path.join(OUT, "reports", "CAN_Lernpruefstand_Routing_1zu1.pdf")
KC = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
LAGEN = "Edge.Cuts,F.Silkscreen,F.Courtyard,F.Cu,User.Drawings"
SCHWARZ = {"#F2EDA1": "Bestückungsdruck", "#C2C2C2": "User.Drawings (50-mm-Linie)", "#D0D2CD": "Edge.Cuts (Umriss)"}
KUPFER = {"F.Cu": "#C83434", "B.Cu": "#4D7FC4"}
SCHWARZ_DRUCK = "#F2EDA1"
SEITEN = [  # (Lagen, Überschrift, halbtransparent)
    ("Edge.Cuts,F.Silkscreen,F.Cu,User.Drawings", "Seite 1/3: Oberseite F.Cu (rot) mit Bestückungsdruck – Ansicht von oben", False),
    ("Edge.Cuts,F.Silkscreen,B.Cu,User.Drawings", "Seite 2/3: Unterseite B.Cu (blau) mit GND-Fläche und Bestückungsdruck – "
     "Ansicht von oben durch die Platine, nicht gespiegelt", False),
    ("Edge.Cuts,F.Silkscreen,F.Cu,B.Cu,User.Drawings", "Seite 3/3: beide Lagen übereinander (rot F.Cu, blau B.Cu, "
     "halbtransparent) mit Bestückungsdruck – Ansicht von oben", True),
]


def druck_nach_oben(text):
    """Gruppen des Bestückungsdrucks (oberste Ebene) ans Ende verschieben: kicad-cli zeichnet B.Cu danach,
    die GND-Fläche würde den Druck sonst verdecken. Danach die Bohrungen (siehe unten)."""
    spans, tiefe, start, ist_druck = [], 0, None, False
    for m in re.finditer(r"<g\b[^>]*>|</g>", text):
        if m.group(0) == "</g>":
            tiefe -= 1
            if tiefe == 0 and ist_druck:
                spans.append((start, m.end()))
        else:
            if tiefe == 0:
                start, ist_druck = m.start(), SCHWARZ_DRUCK in m.group(0).upper()
            tiefe += 1
    if not spans:
        return None
    teile = [text[a:b] for a, b in spans]
    for a, b in reversed(spans):
        text = text[:a] + text[b:]
    text = text.replace("</svg>", "\n".join(teile) + "\n</svg>", 1)
    # kicad-cli schreibt Pads mit abgerundetem Rechteck (Pfad mit eigenem Stil) in die Gruppe des Bestückungsdrucks;
    # mit ihr wandern sie über die Bohrungen und verdecken sie. Deshalb die Bohrungsgruppen (oberste Ebene, weiß
    # gefüllt, nur Kreise) zuletzt zeichnen. Der Druck hält mindestens 0,15 mm Abstand zu den Pads (ROUTING.md).
    spans = []
    for m in re.finditer(r'<g style="fill:#FFFFFF; fill-opacity:1\.0000; stroke:none;">((?:\s*<circle [^>]*/>\s*)+)</g>', text):
        spans.append((m.start(), m.end()))
    teile = [text[a:b] for a, b in spans]
    for a, b in reversed(spans):
        text = text[:a] + text[b:]
    return text.replace("</svg>", "\n".join(teile) + "\n</svg>", 1)


def svg_seite(lagen, pfad, ueberschrift=None, transparent=False):
    """kicad-cli-SVG der Lagen, Bestückungsdruck/Umriss/Linie schwarz; None bei Fehler (Meldung ausgegeben)."""
    subprocess.run([KC, "pcb", "export", "svg", "--mode-single", "--page-size-mode", "0", "--drill-shape-opt", "2",
                    "--layers", lagen, "-o", pfad, PCB], check=True, capture_output=True)
    with open(pfad, encoding="utf-8") as fh:
        text = fh.read()
    if 'width="297.' not in text or 'height="210.' not in text:
        print("FEHLER: SVG nicht im Format A4 quer in mm")
        return None
    text = druck_nach_oben(text)
    if text is None:
        print("FEHLER: keine Gruppe des Bestückungsdrucks (%s) gefunden" % SCHWARZ_DRUCK)
        return None
    for farbe, lage in SCHWARZ.items():
        n = text.count(farbe) + text.count(farbe.lower())
        if n == 0:
            print("FEHLER: Farbe %s (%s) nicht gefunden, Theme geändert?" % (farbe, lage))
            return None
        text = text.replace(farbe, "#000000").replace(farbe.lower(), "#000000")
    for lage, farbe in KUPFER.items():
        if lage in lagen.split(",") and farbe not in text:
            print("FEHLER: Farbe %s (%s) nicht gefunden, Theme geändert?" % (farbe, lage))
            return None
    if transparent:
        # Gruppen der Kupferlagen halbtransparent, damit beide Lagen sichtbar bleiben
        # (Stil kann über mehrere Zeilen gehen: Flächen/Pads mit fill, Leiterbahnen mit stroke in der Lagenfarbe)
        def halb(m):
            if any(f in m.group(1).upper() for f in KUPFER.values()):
                return '<g style="opacity:0.55; %s"' % m.group(1)
            return m.group(0)
        text = re.sub(r'<g style="([^"]*)"', halb, text)
    if ueberschrift:
        text = text.replace("</svg>", '<text x="15" y="18" style="font-family:Helvetica,Arial,sans-serif;'
                            'font-size:4px;fill:#000000">%s</text>\n</svg>' % ueberschrift, 1)
    with open(pfad, "w", encoding="utf-8") as fh:
        fh.write(text)
    return pfad


def routing():
    rsvg = shutil.which("rsvg-convert")
    if not (os.path.exists(PCB) and os.access(KC, os.X_OK) and rsvg):
        print("FEHLER: Platine, kicad-cli oder rsvg-convert (brew install librsvg) fehlt")
        return 3
    tmp = tempfile.mkdtemp(prefix="export_1zu1_")
    try:
        svgs = []
        for i, (lagen, titel, tr) in enumerate(SEITEN):
            p = svg_seite(lagen, os.path.join(tmp, "seite%d.svg" % (i + 1)), titel, tr)
            if p is None:
                return 3
            svgs.append(p)
        subprocess.run([rsvg, "-f", "pdf", "-o", PDF_ROUTING] + svgs, check=True)
    except subprocess.CalledProcessError as e:
        print("FEHLER:", e)
        return 3
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("geschrieben:", os.path.relpath(PDF_ROUTING, os.path.dirname(OUT)), "(3 Seiten A4 quer, Maßstab 1)")
    return 0


def main():
    if "--routing" in sys.argv[1:]:
        return routing()
    rsvg = shutil.which("rsvg-convert")
    if not (os.path.exists(PCB) and os.access(KC, os.X_OK) and rsvg):
        print("FEHLER: Platine, kicad-cli oder rsvg-convert (brew install librsvg) fehlt")
        return 3
    tmp = tempfile.mkdtemp(prefix="export_1zu1_")
    try:
        svg = os.path.join(tmp, "platine.svg")
        subprocess.run([KC, "pcb", "export", "svg", "--mode-single", "--page-size-mode", "0", "--drill-shape-opt", "2",
                        "--layers", LAGEN, "-o", svg, PCB], check=True, capture_output=True)
        with open(svg, encoding="utf-8") as fh:
            text = fh.read()
        if 'width="297.' not in text or 'height="210.' not in text:
            print("FEHLER: SVG nicht im Format A4 quer in mm")
            return 3
        for farbe, lage in SCHWARZ.items():
            n = text.count(farbe) + text.count(farbe.lower())
            if n == 0:
                print("FEHLER: Farbe %s (%s) nicht gefunden, Theme geändert?" % (farbe, lage))
                return 3
            text = text.replace(farbe, "#000000").replace(farbe.lower(), "#000000")
        with open(svg, "w", encoding="utf-8") as fh:
            fh.write(text)
        subprocess.run([rsvg, "-f", "pdf", "-o", PDF, svg], check=True)
    except subprocess.CalledProcessError as e:
        print("FEHLER:", e)
        return 3
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("geschrieben:", os.path.relpath(PDF, os.path.dirname(OUT)), "(Bestückungsdruck, Umriss und Referenzlinie schwarz)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
