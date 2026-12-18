#!/usr/bin/env python3
"""Auflegeprobe J1/J2 im Maßstab 1:1 als PDF (A4 hoch).

Liest die Geometrie direkt aus den .kicad_mod-Dateien der Bibliothek CAN_Lernpruefstand
(eigener S-Expression-Parser, unabhängig von der KiCad-Version), zeichnet ein SVG in Millimetern
und wandelt es mit rsvg-convert in ein PDF. Draufsicht auf die Bestückungsseite der Trägerplatine,
nicht gespiegelt: XIAO und CAN-Modul werden mit den Stiften nach unten aufgelegt.

Aufruf aus dem Projektwurzelverzeichnis:  python3 knoten/scripts/gen_auflegeprobe.py
Ausgabe: knoten/reports/Auflegeprobe_J1_J2_1zu1.pdf (+ .svg)
"""
import math
import os
import shutil
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HIER)
PRETTY = os.path.join(OUT, "CAN_Lernpruefstand.pretty")
FP_J1 = "XIAO_ESP32S3_Sockel_2x07_P2.54mm_Reihe15.24mm"
FP_J2 = "Soldered_333020_Sockel_2x06_P2.54mm_Reihe19.00mm"
A4_B, A4_H = 210.0, 297.0

# Pin-Beschriftungen nach Bauteilliste (Symbole) und S5 (GPIO laut Seeed-Wiki)
J1_NAMEN = {1: "D0 · GPIO1", 2: "D1 · GPIO2", 3: "D2 · GPIO3", 4: "D3 · GPIO4", 5: "D4 · GPIO5",
            6: "D5 · GPIO6", 7: "D6 · GPIO43", 8: "D7 · GPIO44", 9: "D8 · GPIO7", 10: "D9 · GPIO8",
            11: "D10 · GPIO9", 12: "3V3", 13: "GND", 14: "5V"}
J2_NAMEN = {1: "K2-1 VCC", 2: "K2-2 GND", 3: "K2-3 SCK", 4: "K2-4 SDO", 5: "K2-5 SDI", 6: "K2-6 NCS",
            7: "K1-1 VCC", 8: "K1-2 GND", 9: "K1-3 INT1", 10: "K1-4 INT0", 11: "K1-5 INT", 12: "K1-6 CLKO"}


# ------------------------------------------------------------------ S-Expression
def tokens(text):
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in "()":
            yield c
            i += 1
        elif c.isspace():
            i += 1
        elif c == '"':
            j, buf = i + 1, []
            while text[j] != '"':
                if text[j] == "\\":
                    j += 1
                buf.append(text[j])
                j += 1
            yield ("s", "".join(buf))
            i = j + 1
        else:
            j = i
            while j < n and not text[j].isspace() and text[j] not in "()":
                j += 1
            yield ("a", text[i:j])
            i = j


def parse(text):
    stack = [[]]
    for t in tokens(text):
        if t == "(":
            stack.append([])
        elif t == ")":
            e = stack.pop()
            stack[-1].append(e)
        else:
            stack[-1].append(t[1])
    return stack[0][0]


def kind(e, name):
    return [c for c in e[1:] if isinstance(c, list) and c and c[0] == name]


def wert(e, name):
    k = kind(e, name)
    return k[0][1:] if k else None


def lade(name):
    with open(os.path.join(PRETTY, name + ".kicad_mod"), encoding="utf-8") as fh:
        fp = parse(fh.read())
    pads, grafik = [], []
    for p in kind(fp, "pad"):
        at = [float(v) for v in wert(p, "at")[:2]]
        size = [float(v) for v in wert(p, "size")]
        drill = float(wert(p, "drill")[0])
        pads.append({"nr": p[1], "typ": p[2], "form": p[3], "x": at[0], "y": at[1], "size": size, "drill": drill})
    for g in fp[1:]:
        if not isinstance(g, list) or g[0] not in ("fp_line", "fp_arc", "fp_circle", "fp_poly", "fp_text"):
            continue
        layer = wert(g, "layer")[0]
        if layer not in ("F.SilkS", "F.Fab"):
            continue
        if g[0] == "fp_text" and "${" in g[2]:
            continue
        grafik.append((g[0], layer, g))
    grafik.sort(key=lambda t: t[1] == "F.SilkS")   # Fertigungslage zuerst, Bestückungsdruck obenauf
    return pads, grafik


# ------------------------------------------------------------------ SVG
class Svg:
    def __init__(self):
        self.t = []

    def add(self, s):
        self.t.append(s)

    def text(self, x, y, s, size=1.6, anchor="start", rot=0, weight="normal", farbe="#000"):
        tr = ' transform="rotate(%.3f %.3f %.3f)"' % (rot, x, y) if rot else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.add('<text x="%.3f" y="%.3f" font-family="Helvetica, Arial, sans-serif" font-size="%.3f" '
                 'text-anchor="%s" font-weight="%s" fill="%s"%s>%s</text>' % (x, y, size, anchor, weight, farbe, tr, s))

    def line(self, x1, y1, x2, y2, w=0.15, farbe="#000", dash=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.add('<line x1="%.4f" y1="%.4f" x2="%.4f" y2="%.4f" stroke="%s" stroke-width="%.3f"%s/>'
                 % (x1, y1, x2, y2, farbe, w, d))

    def svg(self):
        return ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">\n'
                '<rect x="0" y="0" width="%g" height="%g" fill="#fff"/>\n%s\n</svg>\n'
                % (A4_B, A4_H, A4_B, A4_H, A4_B, A4_H, "\n".join(self.t)))


def zeichne_fp(svg, pads, grafik, ox, oy, namen, beschrift):
    """Footprint mit Ursprung bei (ox, oy) auf dem Blatt, 1:1."""
    farben = {"F.SilkS": "#000", "F.Fab": "#888"}
    for typ, layer, g in grafik:
        f = farben[layer]
        w = 0.15 if layer == "F.SilkS" else 0.1
        dash = None if layer == "F.SilkS" else "0.6 0.4"
        if typ == "fp_line":
            s, e = [float(v) for v in wert(g, "start")], [float(v) for v in wert(g, "end")]
            svg.line(ox + s[0], oy + s[1], ox + e[0], oy + e[1], w, f, dash)
        elif typ == "fp_arc":
            s, m, e = ([float(v) for v in wert(g, k)] for k in ("start", "mid", "end"))
            # Kreis durch drei Punkte
            ax, ay, bx, by, cx, cy = s[0], s[1], m[0], m[1], e[0], e[1]
            d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
            ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
            uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
            r = math.hypot(ax - ux, ay - uy)
            kreuz = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            sweep = 1 if kreuz > 0 else 0
            svg.add('<path d="M %.4f %.4f A %.4f %.4f 0 0 %d %.4f %.4f" fill="none" stroke="%s" stroke-width="%.3f"/>'
                    % (ox + ax, oy + ay, r, r, sweep, ox + cx, oy + cy, f, w))
        elif typ == "fp_circle":
            c, e = [float(v) for v in wert(g, "center")], [float(v) for v in wert(g, "end")]
            r = math.hypot(e[0] - c[0], e[1] - c[1])
            da = ' stroke-dasharray="%s"' % dash if dash else ""
            svg.add('<circle cx="%.4f" cy="%.4f" r="%.4f" fill="none" stroke="%s" stroke-width="%.3f"%s/>'
                    % (ox + c[0], oy + c[1], r, f, w, da))
        elif typ == "fp_text":
            at = [float(v) for v in wert(g, "at")]
            rot = at[2] if len(at) > 2 else 0
            size = float(wert(kind(kind(g, "effects")[0], "font")[0], "size")[0])
            svg.text(ox + at[0], oy + at[1] + size * 0.35, g[2], size, "middle", -rot, farbe=f)
        elif typ == "fp_poly":
            pts = kind(kind(g, "pts")[0], "xy")
            p = " ".join("%.4f,%.4f" % (ox + float(q[1]), oy + float(q[2])) for q in pts)
            svg.add('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%.3f"/>' % (p, f, f, w))
    for p in pads:
        x, y = ox + p["x"], oy + p["y"]
        if p["typ"] == "np_thru_hole":
            r = p["drill"] / 2
            svg.add('<circle cx="%.4f" cy="%.4f" r="%.4f" fill="none" stroke="#000" stroke-width="0.15"/>' % (x, y, r))
            svg.line(x - r - 0.8, y, x + r + 0.8, y, 0.08)
            svg.line(x, y - r - 0.8, x, y + r + 0.8, 0.08)
            continue
        gx, gy = p["size"]
        if p["form"] == "rect":
            svg.add('<rect x="%.4f" y="%.4f" width="%.4f" height="%.4f" fill="none" stroke="#c00" stroke-width="0.12"/>'
                    % (x - gx / 2, y - gy / 2, gx, gy))
        else:
            svg.add('<circle cx="%.4f" cy="%.4f" r="%.4f" fill="none" stroke="#c00" stroke-width="0.12"/>' % (x, y, gx / 2))
        svg.add('<circle cx="%.4f" cy="%.4f" r="%.4f" fill="#c00"/>' % (x, y, p["drill"] / 2))
        svg.line(x - 0.25, y, x + 0.25, y, 0.06, "#fff")
        svg.line(x, y - 0.25, x, y + 0.25, 0.06, "#fff")
        beschrift(svg, p, x, y, namen[int(p["nr"])])


def main():
    svg = Svg()
    svg.text(15, 15, "Auflegeprobe J1 / J2 – CAN-Lernprüfstand, Bibliothek CAN_Lernpruefstand", 4.0, weight="bold")
    svg.text(15, 21, "Maßstab 1:1. Drucken mit „Tatsächliche Größe“ / 100 %, nicht „An Seite anpassen“. "
                     "Vor der Probe beide 50-mm-Linien nachmessen.", 2.6)
    svg.text(15, 25.5, "Draufsicht auf die Bestückungsseite der Trägerplatine, nicht gespiegelt. XIAO und CAN-Modul "
                       "mit den Stiften nach unten auflegen.", 2.6)
    svg.text(15, 30, "Rot: Pad 1,7 mm mit Bohrung 1,0 mm (Pad 1 eckig). Schwarz: Bestückungsdruck. "
                     "Grau gestrichelt: Fertigungslage. Kreuz: Loch 3,2 mm.", 2.6)

    # ---------------- J1: Ursprung Mitte XIAO; Pads y = ±7,62
    pads, grafik = lade(FP_J1)
    ox, oy = 105.0, 75.0

    def beschr_j1(svg_, p, x, y, name):
        nr = int(p["nr"])
        if p["y"] < 0:   # Reihe Pins 1-7 oben: Text nach oben, gedreht
            svg_.text(x + 0.55, y - 3.2, "%d %s" % (nr, name), 1.5, "start", -90)
        else:            # Reihe Pins 8-14 unten
            svg_.text(x + 0.55, y + 3.2, "%d %s" % (nr, name), 1.5, "end", -90)

    svg.text(15, 42, "J1 – " + FP_J1, 3.0, weight="bold")
    svg.text(15, 46.5, "Aufnahme XIAO ESP32-S3 / Plus, 2 × 7, Raster 2,54 mm, Reihenabstand 15,24 mm. "
                       "Pad 1 = D0 am USB-Ende (rechts).", 2.4)
    zeichne_fp(svg, pads, grafik, ox, oy, J1_NAMEN, beschr_j1)

    # ---------------- J2: Ursprung linke obere Modulecke
    pads, grafik = lade(FP_J2)
    ox, oy = 86.0, 160.0

    def beschr_j2(svg_, p, x, y, name):
        nr = int(p["nr"])
        if p["y"] < 10:  # Modul-K2 oben
            svg_.text(x + 0.55, y - 2.6, "%d %s" % (nr, name), 1.5, "start", -90)
        else:            # Modul-K1 unten
            svg_.text(x + 0.55, y + 2.6, "%d %s" % (nr, name), 1.5, "end", -90)

    svg.text(15, 122, "J2 – " + FP_J2, 3.0, weight="bold")
    svg.text(15, 126.5, "Aufnahme CAN-Modul Soldered 333020, 2 × 6, Raster 2,54 mm, Reihenabstand 19,00 mm. "
                        "Klemme Modul-K3 links. Löcher 3,2 mm an Modul-H2 (links) und Modul-H1 (rechts).", 2.4)
    svg.text(15, 130.5, "Beschriftung „K2-1 VCC“ = Modul-K2-1. Hülse nur an Modul-H2.", 2.4)
    zeichne_fp(svg, pads, grafik, ox, oy, J2_NAMEN, beschr_j2)

    # ---------------- Referenzlinien 50 mm, waagrecht und senkrecht
    x0, y0 = 30.0, 250.0
    svg.line(x0, y0, x0 + 50, y0, 0.3)
    for i in range(0, 51, 10):
        svg.line(x0 + i, y0 - (2.0 if i % 50 == 0 else 1.2), x0 + i, y0 + (2.0 if i % 50 == 0 else 1.2), 0.2)
    svg.text(x0 + 25, y0 + 6, "Referenz waagrecht: 50,0 mm", 2.6, "middle")
    xs, ys = 150.0, 220.0
    svg.line(xs, ys, xs, ys + 50, 0.3)
    for i in range(0, 51, 10):
        svg.line(xs - (2.0 if i % 50 == 0 else 1.2), ys + i, xs + (2.0 if i % 50 == 0 else 1.2), ys + i, 0.2)
    svg.text(xs + 4, ys + 26, "Referenz senkrecht: 50,0 mm", 2.6, "start")
    # Alter Pfad kicad/ und alter Dateiname bewusst: der Text steht in der freigegebenen Auflegeprobe (CLAUDE.md, Umbau 15.11.2026)
    svg.text(15, 285, "Erzeugt mit kicad/scripts/gen_auflegeprobe.py aus den .kicad_mod-Dateien "
                      "(Stand 14.11.2026). Prüfgrundlage: CAN-Lernpruefstand-Anforderungen.md, S1 und S5.", 2.2)

    os.makedirs(os.path.join(OUT, "reports"), exist_ok=True)
    pfad_svg = os.path.join(OUT, "reports", "Auflegeprobe_J1_J2_1zu1.svg")
    pfad_pdf = os.path.join(OUT, "reports", "Auflegeprobe_J1_J2_1zu1.pdf")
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
