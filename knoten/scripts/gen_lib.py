#!/usr/bin/env python3
"""Erzeugt Projekt und Bibliothek CAN_Lernpruefstand (Symbole und Footprints J1, J2).

Grundlage: Anforderungen.md, Abschnitte "Bauteilliste", S1 und S5.
Ausgabe im Dateiformat von KiCad 8 (Footprint 20240108, Symbol 20231120); KiCad 10 liest es und gilt für das Projekt.
Deterministisch: UUIDs per uuid5 aus festen Namen, keine Zeitstempel.

Aufruf aus dem Projektwurzelverzeichnis:  python3 knoten/scripts/gen_lib.py
Prüfung danach (KiCad-Python):             $KPY knoten/scripts/check_lib.py
"""
import json
import math
import os
import uuid

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HIER)                      # knoten/
LIB = "CAN_Lernpruefstand"
PRETTY = os.path.join(OUT, LIB + ".pretty")
NS = uuid.UUID("6f1c2d0e-1c3a-4b8e-9d2a-0c0a11b2c3d4")

RASTER = 2.54
# Pads wie KiCad-Standard PinSocket_1x0N_P2.54mm_Vertical (KiCad 10.0.8, Format 20260206):
# Pad 1 rect 1.7 x 1.7, übrige circle 1.7 x 1.7 (KiCad 8: oval), Bohrung 1.0, Lagen *.Cu *.Mask
PAD_GROESSE = 1.7
PAD_BOHRUNG = 1.0

FP_J1 = "XIAO_ESP32S3_Sockel_2x07_P2.54mm_Reihe15.24mm"
FP_J2 = "Soldered_333020_Sockel_2x06_P2.54mm_Reihe19.00mm"
SYM_J1 = "XIAO_ESP32S3_14P"
SYM_J2 = "Soldered_333020_12P"


def uid(*teile):
    return str(uuid.uuid5(NS, "/".join(str(t) for t in teile)))


def f(x):
    """Zahl ohne überflüssige Nullen, auf 1/10000 mm gerundet."""
    s = "%.4f" % round(x, 4)
    s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


# ---------------------------------------------------------------- Footprints
class Fp:
    def __init__(self, name, descr, tags):
        self.name, self.teile, self.n = name, [], 0
        self.kopf = [
            "(footprint %s" % q(name),
            "\t(version 20240108)",
            '\t(generator "can_lernpruefstand_gen_lib")',
            '\t(generator_version "1.0")',
            '\t(layer "F.Cu")',
            "\t(descr %s)" % q(descr),
            "\t(tags %s)" % q(tags),
        ]

    def _u(self):
        self.n += 1
        return uid(self.name, self.n)

    def prop(self, key, wert, x, y, layer, hide=False, size=1.0):
        h = "\n\t\t(unlocked yes)" if key not in ("Reference", "Value") else ""
        hd = "\n\t\t(hide yes)" if hide else ""
        self.teile.append(
            "\t(property %s %s\n\t\t(at %s %s 0)%s\n\t\t(layer %s)%s\n\t\t(uuid %s)\n"
            "\t\t(effects\n\t\t\t(font\n\t\t\t\t(size %s %s)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)"
            % (q(key), q(wert), f(x), f(y), h, q(layer), hd, q(self._u()), f(size), f(size)))

    def attr(self):
        self.teile.append("\t(attr through_hole)")

    def _stroke(self, w):
        return "\t\t(stroke\n\t\t\t(width %s)\n\t\t\t(type solid)\n\t\t)" % f(w)

    def line(self, x1, y1, x2, y2, layer, w):
        self.teile.append("\t(fp_line\n\t\t(start %s %s)\n\t\t(end %s %s)\n%s\n\t\t(layer %s)\n\t\t(uuid %s)\n\t)"
                          % (f(x1), f(y1), f(x2), f(y2), self._stroke(w), q(layer), q(self._u())))

    def arc(self, s, m, e, layer, w):
        self.teile.append("\t(fp_arc\n\t\t(start %s %s)\n\t\t(mid %s %s)\n\t\t(end %s %s)\n%s\n\t\t(layer %s)\n\t\t(uuid %s)\n\t)"
                          % (f(s[0]), f(s[1]), f(m[0]), f(m[1]), f(e[0]), f(e[1]), self._stroke(w), q(layer), q(self._u())))

    def circle(self, cx, cy, r, layer, w):
        self.teile.append("\t(fp_circle\n\t\t(center %s %s)\n\t\t(end %s %s)\n%s\n\t\t(fill none)\n\t\t(layer %s)\n\t\t(uuid %s)\n\t)"
                          % (f(cx), f(cy), f(cx + r), f(cy), self._stroke(w), q(layer), q(self._u())))

    def poly(self, pts, layer, w):
        xy = " ".join("(xy %s %s)" % (f(x), f(y)) for x, y in pts)
        self.teile.append("\t(fp_poly\n\t\t(pts %s)\n%s\n\t\t(fill solid)\n\t\t(layer %s)\n\t\t(uuid %s)\n\t)"
                          % (xy, self._stroke(w), q(layer), q(self._u())))

    def rect(self, x1, y1, x2, y2, layer, w):
        for a, b in (((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))):
            self.line(a[0], a[1], b[0], b[1], layer, w)

    def rundrect(self, x1, y1, x2, y2, r, layer, w):
        """Rechteck mit Eckradius r (wie Modulumriss)."""
        self.line(x1 + r, y1, x2 - r, y1, layer, w)
        self.line(x2, y1 + r, x2, y2 - r, layer, w)
        self.line(x2 - r, y2, x1 + r, y2, layer, w)
        self.line(x1, y2 - r, x1, y1 + r, layer, w)
        k = r * (1 - 1 / math.sqrt(2))
        self.arc((x2 - r, y1), (x2 - k, y1 + k), (x2, y1 + r), layer, w)
        self.arc((x2, y2 - r), (x2 - k, y2 - k), (x2 - r, y2), layer, w)
        self.arc((x1 + r, y2), (x1 + k, y2 - k), (x1, y2 - r), layer, w)
        self.arc((x1, y1 + r), (x1 + k, y1 + k), (x1 + r, y1), layer, w)

    def text(self, t, x, y, layer, size=1.0, rot=0):
        self.teile.append("\t(fp_text user %s\n\t\t(at %s %s %s)\n\t\t(layer %s)\n\t\t(uuid %s)\n"
                          "\t\t(effects\n\t\t\t(font\n\t\t\t\t(size %s %s)\n\t\t\t\t(thickness %s)\n\t\t\t)\n\t\t)\n\t)"
                          % (q(t), f(x), f(y), f(rot), q(layer), q(self._u()), f(size), f(size), f(size * 0.15)))

    def pad(self, nr, x, y):
        form = "rect" if nr == 1 else "circle"
        self.teile.append("\t(pad %s thru_hole %s\n\t\t(at %s %s)\n\t\t(size %s %s)\n\t\t(drill %s)\n"
                          '\t\t(layers "*.Cu" "*.Mask")\n\t\t(remove_unused_layers no)\n\t\t(uuid %s)\n\t)'
                          % (q(str(nr)), form, f(x), f(y), f(PAD_GROESSE), f(PAD_GROESSE), f(PAD_BOHRUNG), q(self._u())))

    def loch(self, x, y, d):
        self.teile.append('\t(pad "" np_thru_hole circle\n\t\t(at %s %s)\n\t\t(size %s %s)\n\t\t(drill %s)\n'
                          '\t\t(layers "*.Cu" "*.Mask")\n\t\t(uuid %s)\n\t)'
                          % (f(x), f(y), f(d), f(d), f(d), q(self._u())))

    def schreiben(self):
        os.makedirs(PRETTY, exist_ok=True)
        pfad = os.path.join(PRETTY, self.name + ".kicad_mod")
        with open(pfad, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(self.kopf + self.teile) + "\n)\n")
        return pfad


SILK, FAB, CRT = "F.SilkS", "F.Fab", "F.CrtYd"
# Bestückungsdruck: Linien >= 0,15 mm, Schrift >= 1,0 mm (Nutzer 14.11.2026, JLCPCB Nr. 27)
W_SILK, W_FAB, W_CRT = 0.15, 0.10, 0.05


def footprint_j1():
    """J1: Aufnahme XIAO, 2 x 7, Reihenabstand 15,24 mm (S5).

    Ursprung = Mitte des XIAO, Lage wie Seeed-Footprint XIAO-ESP32-S3-DIP (Nr. 25):
    USB-Ende bei +x, Pins 1-7 (D0-D6) bei y = -7,62 von +x nach -x,
    Pins 8-14 (D7, D8, D9, D10, 3V3, GND, 5V) bei y = +7,62 von -x nach +x.
    """
    fp = Fp(FP_J1,
            "Aufnahme XIAO ESP32-S3 / Plus aus 2 Buchsenleisten 1x07 (Binder MPE 094-1-007), Raster 2,54 mm, "
            "Reihenabstand 15,24 mm, Pad 1 = D0 am USB-Ende; Quelle doku/Anforderungen.md S5",
            "XIAO ESP32S3 socket 2x07 2.54mm 15.24mm")
    fp.prop("Reference", "REF**", 0, -11.0, SILK)
    fp.prop("Value", FP_J1, 0, 11.0, FAB)
    fp.prop("Footprint", "", 0, 0, FAB, hide=True, size=1.27)
    fp.prop("Datasheet", "", 0, 0, FAB, hide=True, size=1.27)
    fp.prop("Description", "", 0, 0, FAB, hide=True, size=1.27)
    fp.attr()
    halb = 3 * RASTER                    # 7,62
    reihe = 15.24 / 2                    # 7,62
    # Umriss XIAO 21,0 x 17,8 mm, USB-Buchse ragt bis x = 12,05 (Seeed-Silk Nr. 25)
    xl, xr, yo, yu = -10.5, 10.5, -8.9, 8.9
    for layer, w in ((SILK, W_SILK), (FAB, W_FAB)):
        fp.rect(xl, yo, xr, yu, layer, w)
        fp.rect(xr, -4.5, 12.05, 4.5, layer, w)
    fp.text("USB", 13.1, 0, SILK, 1.0, 90)
    # Pin-1-Markierung: Dreieck außerhalb des Umrisses, zeigt auf Pad 1
    fp.poly([(halb, -9.25), (halb - 0.5, -9.95), (halb + 0.5, -9.95)], SILK, W_SILK)
    fp.text("${REFERENCE}", 0, 0, FAB, 1.0)
    # Hof: Umriss mit USB + 0,5 mm
    fp.rect(xl - 0.5, yo - 0.5, 12.05 + 0.5, yu + 0.5, CRT, W_CRT)
    for i in range(7):                                   # Pins 1-7
        fp.pad(1 + i, halb - i * RASTER, -reihe)
    for i in range(7):                                   # Pins 8-14
        fp.pad(8 + i, -halb + i * RASTER, reihe)
    return fp.schreiben()


def footprint_j2():
    """J2: Aufnahme CAN-Modul Soldered 333020, 2 x 6, Reihenabstand 19,00 mm (S1).

    Ursprung = linke obere Ecke des Moduls, Koordinaten 1:1 aus S1, nicht gespiegelt.
    Pads 1-6 = Modul-K2-1..6 bei y = 1,5; Pads 7-12 = Modul-K1-1..6 bei y = 20,5; x ab 18,45 im Raster 2,54.
    Löcher 3,2 mm an Modul-H2 (3,0|3,0) und Modul-H1 (35,0|3,0). Hülse nur an Modul-H2.
    """
    fp = Fp(FP_J2,
            "Aufnahme CAN-Modul Soldered 333020 (DEBO CAN MCP2518) aus 2 Buchsenleisten 1x06 (Binder MPE 094-1-006), "
            "Raster 2,54 mm, Reihenabstand 19,00 mm, Loecher 3,2 mm an Modul-H1/H2; Quelle doku/Anforderungen.md S1",
            "Soldered 333020 MCP2518 CAN module socket 2x06 2.54mm 19.00mm")
    x0, yk2, yk1 = 18.45, 1.5, 20.5
    fp.prop("Reference", "REF**", 19.0, -1.6, SILK)
    fp.prop("Value", FP_J2, 19.0, 23.6, FAB)
    fp.prop("Footprint", "", 0, 0, FAB, hide=True, size=1.27)
    fp.prop("Datasheet", "", 0, 0, FAB, hide=True, size=1.27)
    fp.prop("Description", "", 0, 0, FAB, hide=True, size=1.27)
    fp.attr()
    # Modulumriss 38,0 x 22,0 mm, Eckradius 1,0 mm (S1)
    for layer, w in ((SILK, W_SILK), (FAB, W_FAB)):
        fp.rundrect(0, 0, 38.0, 22.0, 1.0, layer, w)
    # Klemmenseite: Lage von Modul-K3 (Körper x -0,16..12,58, y 5,84..16,16; Pole CANH y 8,5, CANL y 13,5)
    fp.rect(0, 5.84, 12.58, 16.16, SILK, W_SILK)
    fp.text("CANH", 6.3, 8.5, SILK, 1.0)
    fp.text("CANL", 6.3, 13.5, SILK, 1.0)
    fp.text("Klemme", 6.3, 11.0, SILK, 1.0)
    # Pin-1-Markierung: Dreieck links neben Pad 1, außerhalb des Buchsenleistenkörpers (x >= 16,78)
    fp.poly([(16.3, yk2), (15.6, yk2 - 0.5), (15.6, yk2 + 0.5)], SILK, W_SILK)
    # Fertigungslage: Hülse/Scheibe nur an Modul-H2
    fp.circle(3.0, 3.0, 3.5, FAB, W_FAB)
    fp.text("Huelse", 3.0, 7.2, FAB, 0.8)
    fp.text("ohne Huelse", 35.0, 6.0, FAB, 0.8)
    fp.text("${REFERENCE}", 19.0, 11.0, FAB, 1.0)
    # Hof: Modulumriss + 0,5 mm (keine Bauteile unter dem Modul)
    fp.rect(-0.5, -0.5, 38.5, 22.5, CRT, W_CRT)
    for i in range(6):
        fp.pad(1 + i, x0 + i * RASTER, yk2)              # Modul-K2-1..6
    for i in range(6):
        fp.pad(7 + i, x0 + i * RASTER, yk1)              # Modul-K1-1..6
    fp.loch(3.0, 3.0, 3.2)                               # Modul-H2
    fp.loch(35.0, 3.0, 3.2)                              # Modul-H1
    return fp.schreiben()


# ---------------------------------------------------------------- Symbole
def eff(size=1.27, hide=False, justify=None):
    j = "\n\t\t\t\t(justify %s)" % justify if justify else ""
    h = "\n\t\t\t\t(hide yes)" if hide else ""
    return "\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size %s %s)\n\t\t\t\t)%s%s\n\t\t\t)" % (f(size), f(size), j, h)


def sprop(key, wert, x, y, hide=False):
    return "\t\t(property %s %s\n\t\t\t(at %s %s 0)\n%s\n\t\t)" % (q(key), q(wert), f(x), f(y), eff(hide=hide))


def spin(nr, name, x, y, winkel):
    return ("\t\t\t(pin passive line\n\t\t\t\t(at %s %s %s)\n\t\t\t\t(length 2.54)\n"
            "\t\t\t\t(name %s\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n"
            "\t\t\t\t(number %s\n\t\t\t\t\t(effects\n\t\t\t\t\t\t(font\n\t\t\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t\t\t)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)"
            % (f(x), f(y), f(winkel), q(name), q(str(nr))))


def symbol(name, fp, beschr, keywords, links, rechts, hoehe, texte=(), breite=15.24):
    """links/rechts: Listen (Nummer, Name) von oben nach unten; Pins passiv (Steckverbinder)."""
    b = breite / 2
    oben = hoehe / 2
    teile = [
        "\t(symbol %s" % q(name),
        "\t\t(pin_names\n\t\t\t(offset 1.016)\n\t\t)",
        "\t\t(exclude_from_sim no)", "\t\t(in_bom yes)", "\t\t(on_board yes)",
        sprop("Reference", "J", 0, oben + 1.27),
        sprop("Value", name, 0, -oben - 1.27),
        sprop("Footprint", LIB + ":" + fp, 0, -oben - 3.81, hide=True),
        sprop("Datasheet", "", 0, 0, hide=True),
        sprop("Description", beschr, 0, 0, hide=True),
        sprop("ki_keywords", keywords, 0, 0, hide=True),
    ]
    grafik = ["\t\t(symbol %s" % q(name + "_0_1"),
              "\t\t\t(rectangle\n\t\t\t\t(start %s %s)\n\t\t\t\t(end %s %s)\n\t\t\t\t(stroke\n\t\t\t\t\t(width 0.254)\n"
              "\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type background)\n\t\t\t\t)\n\t\t\t)"
              % (f(-b), f(oben), f(b), f(-oben))]
    for t, x, y in texte:
        grafik.append("\t\t\t(text %s\n\t\t\t\t(at %s %s 0)\n\t\t\t\t(effects\n\t\t\t\t\t(font\n\t\t\t\t\t\t(size 1.016 1.016)\n"
                      "\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)" % (q(t), f(x), f(y)))
    grafik.append("\t\t)")
    pins = ["\t\t(symbol %s" % q(name + "_1_1")]
    y0 = oben - 2.54
    for i, (nr, pn) in enumerate(links):
        pins.append(spin(nr, pn, -b - 2.54, y0 - i * 2.54, 0))
    for i, (nr, pn) in enumerate(rechts):
        pins.append(spin(nr, pn, b + 2.54, y0 - i * 2.54, 180))
    pins.append("\t\t)")
    return "\n".join(teile + grafik + pins + ["\t)"])


def symbole():
    j1 = symbol(
        SYM_J1, FP_J1,
        "Aufnahme XIAO ESP32-S3 / Plus, 14 Randanschluesse (2 x Buchsenleiste 1x07). Pin 1-7 = D0-D6, "
        "Pin 8-14 = D7, D8, D9, D10, 3V3, GND, 5V. D-Nummer = GPIO laut Seeed-Wiki (S5).",
        "XIAO ESP32S3 socket connector",
        links=[(1, "D0"), (2, "D1"), (3, "D2"), (4, "D3"), (5, "D4"), (6, "D5"), (7, "D6")],
        rechts=[(14, "5V"), (13, "GND"), (12, "3V3"), (11, "D10"), (10, "D9"), (9, "D8"), (8, "D7")],
        hoehe=20.32)
    j2 = symbol(
        SYM_J2, FP_J2,
        "Aufnahme CAN-Modul Soldered 333020 (DEBO CAN MCP2518), 2 x Buchsenleiste 1x06. "
        "Pin 1-6 = Modul-K2-1..6 (VCC, GND, SCK, SDO, SDI, NCS), Pin 7-12 = Modul-K1-1..6 "
        "(VCC, GND, INT1, INT0, INT, CLKO). VCC = 5V. S1.",
        "CAN MCP2518FD Soldered module socket connector",
        links=[(1, "VCC"), (2, "GND"), (3, "SCK"), (4, "SDO"), (5, "SDI"), (6, "NCS")],
        rechts=[(7, "VCC"), (8, "GND"), (9, "INT1"), (10, "INT0"), (11, "INT"), (12, "CLKO")],
        hoehe=20.32, breite=20.32,
        texte=[("Modul-K2", -5.08, -8.89), ("Modul-K1", 5.08, -8.89)])
    pfad = os.path.join(OUT, LIB + ".kicad_sym")
    with open(pfad, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("(kicad_symbol_lib\n\t(version 20231120)\n\t(generator \"can_lernpruefstand_gen_lib\")\n"
                 "\t(generator_version \"1.0\")\n" + j1 + "\n" + j2 + "\n)\n")
    return pfad


# ---------------------------------------------------------------- Projekt
# Standard-Symbolbibliotheken aus der Bauteilliste. Es gibt keine globalen Bibliothekstabellen, ohne diese
# Einträge meldet der ERC lib_symbol_issues.
STD_SYM = ["Connector", "Connector_Generic", "Device", "Diode", "Mechanical", "Switch"]

# Kopien der Standard-Footprints aus KiCad 10.0.8 (Nutzer 14.11.2026, Option "Projektkopien"):
# einzige Änderung = Linienbreite im Bestückungsdruck auf mindestens 0,15 mm. Pads, Bohrungen und Höfe
# bleiben gleich (Nachweis check_lib.py). Die Zielbibliothek trägt das Präfix, das der Footprint-Filter
# des Symbols verlangt ("Connector*:*_1x??_*", "TerminalBlock*:*"), sonst meldet der ERC footprint_filter.
STD_FP_DIR = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
LIB_CONN = "Connector_CAN_Lernpruefstand"
LIB_TB = "TerminalBlock_CAN_Lernpruefstand"
KOPIEN = [
    ("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", LIB_TB),
    ("Connector_PinHeader_2.54mm", "PinHeader_1x06_P2.54mm_Vertical", LIB_CONN),
    # PinSocket_1x06 des alten J5 entfällt mit der Platine V0.2 (Stufe 3, 17.11.2026; Anforderungen, Bibliothek V0.2)
    ("TestPoint", "TestPoint_Keystone_5010-5014_Multipurpose", LIB),
    ("LED_THT", "LED_D3.0mm", LIB),
    ("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", LIB),
    ("Button_Switch_THT", "SW_PUSH_6mm", LIB),
    ("MountingHole", "MountingHole_3.2mm_M3", LIB),
    # V0.2 (Nutzer, 15.11.2026): J5 Wannenstecker 2x5, JP2/JP3 Stiftleiste 1x2, D1 1N5817 (statt 1N5819) in DO-41.
    # Filter: Connector_Generic:Conn_02x05_Odd_Even "Connector*:*_2x??_*", Connector:Conn_01x02_Pin
    # "Connector*:*_1x??_*", Diode:1N5817 "D*DO?41*" (nur Name). J6 nutzt die Kopie von J3, R3-R8 die von R1/R2.
    ("Connector_IDC", "IDC-Header_2x05_P2.54mm_Vertical", LIB_CONN),
    ("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", LIB_CONN),
    ("Diode_THT", "D_DO-41_SOD81_P10.16mm_Horizontal", LIB),
]
SILK_MIN_LINIE, SILK_MIN_TEXT, SILK_MIN_STRICH = 0.15, 1.0, 0.15
# Bestückungsdruck zu Pad >= 0,15 mm (Anforderungen, Fertigung). Durch die breiteren Linien kommen bei LED_D3.0mm
# die Enden der Linien und Bögen den Pads zu nahe. Sie werden auf ihrer Linie bzw. ihrem Kreis gekürzt (Nutzer,
# 14.11.2026, Stufe 4). Pads, Bohrungen und Hof bleiben gleich (Nachweis check_lib.py).
SILK_PAD = 0.15
SILK_PAD_RESERVE = 0.005               # Reserve für Rundung und Bogennäherung
KUERZEN = ("LED_D3.0mm",)
# ERC-Prüfungen, die KiCad ab Werk auf "ignore" stellt. Sie laufen hier mit, damit nichts ausgeblendet ist.
# Netzklassen schon bei der Projektanlage (Nutzer, 14.11.2026): kicad-cli schreibt die Klasse aus der Projektdatei
# in die Netzliste. Stehen sie erst nach gen_pcb.py darin, hinge die Netzliste von der Reihenfolge der Builds ab.
# Werte = Regeln in gen_pcb.py (dort geprüft): Abstand 0,25 mm, Signal 0,25 mm, Versorgung 0,5 mm.
NETZKLASSEN = [("Default", 0.25, 2147483647), ("Versorgung", 0.50, 0)]
NETZKLASSE_ABSTAND = 0.25
# Vollständiger Feldsatz einer KiCad-10-Netzklasse. Fehlt ein Feld, ergänzt KiCad es aus "Default" und schreibt die
# Klasse als "Versorgung,Default" in die Netzliste. Via 0,9/0,4 mm (Nutzer 14.11.2026, Stufe 4): Restring 0,25 mm,
# Bohrung >= 0,3 mm. Übrige Werte = KiCad-Standard.
KLASSE_FELDER = {"bus_width": 12, "clearance": NETZKLASSE_ABSTAND, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
                 "diff_pair_width": 0.2, "line_style": 0, "microvia_diameter": 0.3, "microvia_drill": 0.1,
                 "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)",
                 "tuning_profile": "", "via_diameter": 0.9, "via_drill": 0.4, "wire_width": 6}
VERSORGUNGSNETZE = ["5V", "3V3", "GND", "5V_EXT", "5V_D1"]  # 5V_EXT: V0.2, Nutzer 15.11.2026; 5V_D1 (JP4): 17.11.2026
ERC_EINSCHALTEN = ["footprint_filter", "four_way_junction", "simulation_model_issue", "single_global_label"]


def projekt():
    pro = os.path.join(OUT, LIB + ".kicad_pro")
    daten = {"meta": {"filename": LIB + ".kicad_pro", "version": 1}}
    if os.path.exists(pro):              # KiCad ergänzt beim Öffnen Voreinstellungen; die bleiben erhalten
        with open(pro, encoding="utf-8") as fh:
            daten = json.load(fh)
    sev = daten.setdefault("erc", {}).setdefault("rule_severities", {})
    for k in ERC_EINSCHALTEN:
        sev[k] = "warning"
    ns = daten.setdefault("net_settings", {})
    klassen = []
    for name, breite, prio in NETZKLASSEN:
        k = dict(KLASSE_FELDER)
        k.update({"name": name, "track_width": breite, "priority": prio})
        klassen.append(dict(sorted(k.items())))
    ns["classes"] = klassen
    ns["netclass_patterns"] = [{"netclass": "Versorgung", "pattern": n} for n in VERSORGUNGSNETZE]
    with open(pro, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(daten, fh, indent=2)
        fh.write("\n")
    zeile = '  (lib (name "%s")(type "KiCad")(uri "%s")(options "")(descr "%s"))\n'
    with open(os.path.join(OUT, "sym-lib-table"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("(sym_lib_table\n  (version 7)\n")
        fh.write(zeile % (LIB, "${KIPRJMOD}/%s.kicad_sym" % LIB, "Projektbibliothek CAN-Lernpruefstand"))
        for name in STD_SYM:
            fh.write(zeile % (name, "${KICAD10_SYMBOL_DIR}/%s.kicad_sym" % name, "KiCad-Standardbibliothek"))
        fh.write(")\n")
    with open(os.path.join(OUT, "fp-lib-table"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("(fp_lib_table\n  (version 7)\n")
        fh.write(zeile % (LIB, "${KIPRJMOD}/%s.pretty" % LIB, "Projektbibliothek CAN-Lernpruefstand"))
        for name in (LIB_CONN, LIB_TB):
            fh.write(zeile % (name, "${KIPRJMOD}/%s.pretty" % name,
                              "Projektkopien aus KiCad 10.0.8, Silk 0,15 mm"))
        fh.write(")\n")
    return pro


def _pad_abstand(x, y, pads):
    """Abstand eines Punkts zum nächsten Pad (Kupferrand); Pads nur Rechteck/Kreis ohne Drehung."""
    best = None
    for form, px, py, sx, sy in pads:
        if form == "circle":
            d = math.hypot(x - px, y - py) - sx / 2
        else:
            dx, dy = max(abs(x - px) - sx / 2, 0.0), max(abs(y - py) - sy / 2, 0.0)
            d = math.hypot(dx, dy) if dx or dy else -min(sx / 2 - abs(x - px), sy / 2 - abs(y - py))
        best = d if best is None else min(best, d)
    return best


def _kreis(p1, p2, p3):
    (ax, ay), (bx, by), (cx, cy) = p1, p2, p3
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    return ux, uy, math.hypot(ax - ux, ay - uy)


def silk_kuerzen(root, find):
    """Linien und Bögen auf F.SilkS an den Enden kürzen, bis überall Abstand Linienrand–Pad >= SILK_PAD."""
    pads = []
    for el in root[1:]:
        if isinstance(el, list) and el and el[0] == "pad":
            at, size = find(el, "at"), find(el, "size")
            if len(at) > 3 and float(at[3]) % 360:
                raise SystemExit("gedrehtes Pad nicht vorgesehen")
            if str(el[3]) not in ("rect", "circle"):
                raise SystemExit("Padform %s nicht vorgesehen" % el[3])
            pads.append((str(el[3]), float(at[1]), float(at[2]), float(size[1]), float(size[2])))
    n = 0
    for el in root[1:]:
        if not isinstance(el, list) or el[0] not in ("fp_line", "fp_arc") or find(el, "layer")[1] != "F.SilkS":
            continue
        w = float(find(find(el, "stroke"), "width")[1])
        soll = SILK_PAD + SILK_PAD_RESERVE + w / 2
        a = (float(find(el, "start")[1]), float(find(el, "start")[2]))
        e = (float(find(el, "end")[1]), float(find(el, "end")[2]))
        if el[0] == "fp_line":
            def punkt(t):
                return a[0] + t * (e[0] - a[0]), a[1] + t * (e[1] - a[1])
        else:
            m = (float(find(el, "mid")[1]), float(find(el, "mid")[2]))
            ux, uy, r = _kreis(a, m, e)
            wa, wm, we = (math.atan2(p[1] - uy, p[0] - ux) for p in (a, m, e))
            sweep = (we - wa) % (2 * math.pi)
            if (wm - wa) % (2 * math.pi) > sweep:      # Mitte liegt auf dem anderen Bogen: Richtung umkehren
                sweep -= 2 * math.pi

            def punkt(t):
                return ux + r * math.cos(wa + t * sweep), uy + r * math.sin(wa + t * sweep)
        ok = [_pad_abstand(*punkt(i / 2000.0), pads) >= soll for i in range(2001)]
        if all(ok):
            continue
        if not any(ok):
            raise SystemExit("Silk-Element liegt ganz zu nah an einem Pad")
        t0 = ok.index(True) / 2000.0
        t1 = (2000 - ok[::-1].index(True)) / 2000.0
        if not all(ok[int(round(t0 * 2000)):int(round(t1 * 2000)) + 1]):
            raise SystemExit("Silk-Element mitten zu nah an einem Pad, Kürzen an den Enden reicht nicht")
        find(el, "start")[1:3] = [f(punkt(t0)[0]), f(punkt(t0)[1])]
        find(el, "end")[1:3] = [f(punkt(t1)[0]), f(punkt(t1)[1])]
        if el[0] == "fp_arc":
            find(el, "mid")[1:3] = [f(punkt((t0 + t1) / 2)[0]), f(punkt((t0 + t1) / 2)[1])]
        n += 1
    return n


def kopien():
    """Standard-Footprints kopieren, nur F.SilkS-Linien auf >= 0,15 mm (Text bleibt, ist schon 1,0/0,15)."""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from sexpr import dumps, find, parse
    pfade = []
    for quelle, name, ziel in KOPIEN:
        with open(os.path.join(STD_FP_DIR, quelle + ".pretty", name + ".kicad_mod"), encoding="utf-8") as fh:
            root = parse(fh.read())
        for el in root[1:]:
            if not isinstance(el, list) or find(el, "layer") is None or find(el, "layer")[1] != "F.SilkS":
                continue
            if el[0] in ("fp_line", "fp_arc", "fp_circle", "fp_rect", "fp_poly"):
                w = find(find(el, "stroke"), "width")
                if float(w[1]) < SILK_MIN_LINIE:
                    w[1] = f(SILK_MIN_LINIE)
            elif el[0] in ("fp_text", "property"):
                fo = find(find(el, "effects"), "font")
                if float(find(fo, "size")[1]) < SILK_MIN_TEXT or float(find(fo, "thickness")[1]) < SILK_MIN_STRICH:
                    raise SystemExit("%s: Silk-Text unter 1,0/0,15 mm, nicht vorgesehen" % name)
        if name in KUERZEN:
            silk_kuerzen(root, find)
        d = os.path.join(OUT, ziel + ".pretty")
        os.makedirs(d, exist_ok=True)
        pfad = os.path.join(d, name + ".kicad_mod")
        with open(pfad, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(dumps(root) + "\n")
        pfade.append(pfad)
    return pfade


if __name__ == "__main__":
    for p in [projekt(), symbole(), footprint_j1(), footprint_j2()] + kopien():
        print("geschrieben:", os.path.relpath(p, os.path.dirname(OUT)))
