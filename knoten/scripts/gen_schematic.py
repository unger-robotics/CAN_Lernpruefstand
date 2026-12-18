#!/usr/bin/env python3
"""Erzeugt den Schaltplan der Knotenplatine CAN-Lernprüfstand (knoten/CAN_Lernpruefstand.kicad_sch).

Grundlage: doku/Anforderungen.md (V0.2, Stand 2026-11-17), Abschnitte „Verbindungen je Knoten“,
LED, Taster, F11, „Nicht belegte Anschlüsse“, „Versorgung“ (F12, F13), „Messen und Erweitern“
(V1, F3, F9, F10) und „Bauteilliste“. Es entsteht nur der Schaltplan, kein Layout.

V0.2 (17.11.2026): J5 Wannenstecker 2x5 mit R3 bis R8, JP2 und JP3 an LED1 und S1, Einspeisung
J6, D1 (1N5817), 5V_D1, JP4. Netze ohne Namen in den Anforderungen (LED1-JP2, R2/S1-JP3,
R3..R8-J5) tragen hier Hilfsnamen (LED_K, TASTER_S1, J5_D0 ...); die Sollprüfung prüft sie nur
über ihre Pins.

- Verbindungen über globale Netzlabel; so heißen die Netze in der Netzliste genau wie in der Tabelle
  (5V statt /5V). Ausnahmen: R1–LED1 und der Knoten R2/S1 sind direkt verdrahtet.
- Symbole werden 1:1 aus den Bibliotheken übernommen (Standardbibliotheken von KiCad 10.0.8 und die
  Projektbibliothek CAN_Lernpruefstand.kicad_sym aus gen_lib.py). Abgeleitete Symbole (Diode:1N5817
  extends SB120) werden wie in KiCad aufgelöst: Grafik und Pins des Basissymbols, Felder des abgeleiteten.
- Deterministisch: UUIDs per uuid5 aus festen Namen, Datum fest.

Aufruf aus dem Projektwurzelverzeichnis:  python3 knoten/scripts/gen_schematic.py
Prüfung danach:                            bash knoten/scripts/build_schaltplan.sh
"""
import copy
import math
import os
import sys
import uuid

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sexpr import Q, dumps, find, find_all, parse  # noqa: E402

OUT = os.path.dirname(HIER)                                   # knoten/
PROJEKT = "CAN_Lernpruefstand"
SCH = os.path.join(OUT, PROJEKT + ".kicad_sch")
PROJLIB = os.path.join(OUT, PROJEKT + ".kicad_sym")
STDLIB = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"
SCH_VERSION = "20251024"                                      # Schaltplanformat KiCad 10
DATUM = "2026-11-17"                                          # fest, nicht das Datum des Laufs
NS = uuid.UUID("0c6a1f3e-5b7d-4c2a-9e41-7d2b3c4e5f60")
STUB = 2.54                                                   # Länge der Anschlussleitung Pin → Label


def uid(*teile):
    return Q(str(uuid.uuid5(NS, "/".join(str(t) for t in teile))))


def n(x):
    s = ("%.4f" % round(x, 4)).rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


# ------------------------------------------------------------------ Bauteile (nach Bauteilliste)
# pins: Pinnummer -> Netz. "NC" = Nicht-verbunden-Kennzeichen. "~R1_LED1" = direkte Leitung ohne Label.
BAUTEILE = [
    dict(ref="J1", lib="CAN_Lernpruefstand:XIAO_ESP32S3_14P", at=(63.5, 76.2, 0),
         value="2x MPE 094-1-007",
         fp="CAN_Lernpruefstand:XIAO_ESP32S3_Sockel_2x07_P2.54mm_Reihe15.24mm",
         descr="Aufnahme XIAO ESP32-S3 / Plus aus 2 Buchsenleisten 1x7, 2,54 mm, Höhe 8,50 mm",
         hersteller="Binder", mpn="MPE 094-1-007, 2 Stück", bezug="Reichelt MPE 094-1-007",
         pins={"1": "LED", "2": "TASTER", "3": "INT", "4": "nCS", "5": "D4", "6": "D5", "7": "D6",
               "8": "D7", "9": "SCK", "10": "MISO", "11": "MOSI", "12": "3V3", "13": "GND", "14": "5V"}),
    dict(ref="J2", lib="CAN_Lernpruefstand:Soldered_333020_12P", at=(165.1, 76.2, 0),
         value="2x MPE 094-1-006",
         fp="CAN_Lernpruefstand:Soldered_333020_Sockel_2x06_P2.54mm_Reihe19.00mm",
         descr="Aufnahme CAN-Modul DEBO CAN MCP2518 (Soldered 333020) aus 2 Buchsenleisten 1x6, 2,54 mm, Höhe 8,50 mm",
         hersteller="Binder", mpn="MPE 094-1-006, 2 Stück", bezug="Reichelt MPE 094-1-006",
         pins={"1": "5V", "2": "GND", "3": "SCK", "4": "MISO", "5": "MOSI", "6": "nCS",
               "7": "5V", "8": "GND", "9": "NC", "10": "NC", "11": "INT", "12": "NC"}),
    dict(ref="J3", lib="Connector:Screw_Terminal_01x02", at=(256.54, 116.84, 0),
         value="MKDS 1,5/2-5,08",
         fp="TerminalBlock_CAN_Lernpruefstand:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
         descr="GND-Klemme, 2-polig, beide Pole GND",
         hersteller="Phoenix Contact", mpn="MKDS 1,5/2-5,08 (1715721)", bezug="Reichelt MKDS 1,5 2 5,08",
         pins={"1": "GND", "2": "GND"}),
    dict(ref="J4", lib="Connector:Conn_01x06_Pin", at=(241.3, 55.88, 0),
         value="MPE 087-1-006",
         fp="Connector_CAN_Lernpruefstand:PinHeader_1x06_P2.54mm_Vertical",
         descr="Messleiste, Stiftleiste 1x6: 1 GND, 2 SCK, 3 MOSI, 4 MISO, 5 nCS, 6 INT",
         hersteller="Binder", mpn="MPE 087-1-006", bezug="Reichelt MPE 087-1-006",
         pins={"1": "GND", "2": "SCK", "3": "MOSI", "4": "MISO", "5": "nCS", "6": "INT"}),
    dict(ref="J5", lib="Connector_Generic:Conn_02x05_Odd_Even", at=(256.54, 88.9, 0),
         value="Wannenstecker 2x5",
         fp="Connector_CAN_Lernpruefstand:IDC-Header_2x05_P2.54mm_Vertical",
         descr="Erweiterung, Wannenstecker 2x5, 2,54 mm: 1 D0, 2 D1, 3 D4, 4 D5, 5 D6, 6 D7 (über R3 bis R8), "
               "7 und 8 frei, 9 GND, 10 3V3 (F9)",
         hersteller="offen", mpn="Typ offen, Maße nach CNC Tech 3020-10-0100-00 (Nr. 34)",
         bezug="vorhanden beim Nutzer",
         pins={"1": "J5_D0", "2": "J5_D1", "3": "J5_D4", "4": "J5_D5", "5": "J5_D6", "6": "J5_D7",
               "7": "NC", "8": "NC", "9": "GND", "10": "3V3"}),
    dict(ref="J6", lib="Connector:Screw_Terminal_01x02", at=(127.0, 33.02, 0),
         value="MKDS 1,5/2-5,08",
         fp="TerminalBlock_CAN_Lernpruefstand:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
         descr="Einspeisung 5 V, Klemme 2-polig: 1 5V_EXT, 2 GND (F12)",
         hersteller="Phoenix Contact", mpn="MKDS 1,5/2-5,08 (1715721)", bezug="Reichelt MKDS 1,5 2 5,08",
         pins={"1": "5V_EXT", "2": "GND"}),
    dict(ref="D1", lib="Diode:1N5817", at=(83.82, 33.02, 0),
         value="1N5817",
         fp="CAN_Lernpruefstand:D_DO-41_SOD81_P10.16mm_Horizontal",
         descr="Schottky-Diode 1N5817, DO-41: Anode an J6-1 (5V_EXT), Kathode an 5V_D1 (F12)",
         hersteller="onsemi oder Vishay", mpn="1N5817", bezug="Reichelt 1N 5817",
         pins={"1": "5V_D1", "2": "5V_EXT"}),
    dict(ref="JP4", lib="Connector:Conn_01x02_Pin", at=(40.64, 33.02, 0),
         value="MPE 087-1-002",
         fp="Connector_CAN_Lernpruefstand:PinHeader_1x02_P2.54mm_Vertical",
         descr="Steckbrücke Einspeisung: Pin 1 5V_D1, Pin 2 5V; USB-Kabel nur bei gezogener JP4 (F12, F13)",
         hersteller="Binder; MPE-Garry", mpn="MPE 087-1-002 mit Kurzschlussbrücke MPE 149",
         bezug="Stiftleiste vorhanden, Kurzschlussbrücke kaufen",
         pins={"1": "5V_D1", "2": "5V"}),
    dict(ref="JP2", lib="Connector:Conn_01x02_Pin", at=(40.64, 157.48, 0),
         value="MPE 087-1-002",
         fp="Connector_CAN_Lernpruefstand:PinHeader_1x02_P2.54mm_Vertical",
         descr="Steckbrücke LED1: Pin 1 Kathode LED1, Pin 2 D0 (F11)",
         hersteller="Binder; MPE-Garry", mpn="MPE 087-1-002 mit Kurzschlussbrücke MPE 149",
         bezug="Stiftleiste vorhanden, Kurzschlussbrücke kaufen",
         pins={"1": "LED_K", "2": "LED"}),
    dict(ref="JP3", lib="Connector:Conn_01x02_Pin", at=(71.12, 157.48, 0),
         value="MPE 087-1-002",
         fp="Connector_CAN_Lernpruefstand:PinHeader_1x02_P2.54mm_Vertical",
         descr="Steckbrücke S1: Pin 1 Knoten R2/S1, Pin 2 D1 (F11)",
         hersteller="Binder; MPE-Garry", mpn="MPE 087-1-002 mit Kurzschlussbrücke MPE 149",
         bezug="Stiftleiste vorhanden, Kurzschlussbrücke kaufen",
         pins={"1": "TASTER_S1", "2": "TASTER"}),
    dict(ref="TP1", lib="Connector:TestPoint", at=(251.46, 137.16, 0),
         value="Keystone 5011",
         fp="CAN_Lernpruefstand:TestPoint_Keystone_5010-5014_Multipurpose",
         descr="GND-Messöse für das Oszilloskop, schwarz",
         hersteller="Keystone", mpn="5011", bezug="offen",
         pins={"1": "GND"}),
    dict(ref="LED1", lib="Device:LED", at=(50.8, 133.35, 90),
         value="L-7104SURDK rot",
         fp="CAN_Lernpruefstand:LED_D3.0mm",
         descr="LED rot, 3 mm",
         hersteller="Kingbright", mpn="L-7104SURDK", bezug="Reichelt KBT L-7104SURDK (Art. 391941)",
         pins={"1": "LED_K", "2": "~R1_LED1"}),
    dict(ref="R1", lib="Device:R", at=(50.8, 120.65, 0),
         value="3k9",
         fp="CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
         descr="LED-Vorwiderstand 3,9 kOhm",
         hersteller="Yageo", mpn="MF0207FTE52-3K9", bezug="Reichelt METALL 3,90K (Art. 11706)",
         pins={"1": "3V3", "2": "~R1_LED1"}),
    dict(ref="R2", lib="Device:R", at=(81.28, 120.65, 0),
         value="10k",
         fp="CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
         descr="Pull-up für S1, 10 kOhm",
         hersteller="Yageo", mpn="MF0207FTE52-10K", bezug="Reichelt METALL 10,0K (Art. 11449)",
         pins={"1": "3V3", "2": "~TASTER"}),
    dict(ref="S1", lib="Switch:SW_Push", at=(81.28, 134.62, 270),
         value="B3F-1002",
         fp="CAN_Lernpruefstand:SW_PUSH_6mm",
         descr="Taster, Schließer, 6 mm x 6 mm",
         hersteller="Omron", mpn="B3F-1002", bezug="Reichelt OMR B3F-1002 (Art. 258312)",
         pins={"1": "~TASTER", "2": "GND"}),
]
# R3 bis R8 (F10): Pin 1 am XIAO-Pin, Pin 2 an J5 (Bauteilliste, Festlegung Nutzer 17.11.2026)
for i, (sig, netz, j5) in enumerate((("D0", "LED", 1), ("D1", "TASTER", 2), ("D4", "D4", 3),
                                     ("D5", "D5", 4), ("D6", "D6", 5), ("D7", "D7", 6))):
    BAUTEILE.append(dict(ref="R%d" % (i + 3), lib="Device:R", at=(142.24 + i * 10.16, 38.1, 0),
                         value="330",
                         fp="CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
                         descr="Schutzwiderstand 330 Ohm zwischen %s und J5-%d (F10)" % (sig, j5),
                         hersteller="Yageo", mpn="MF0207FTE52-330R",
                         bezug="Sortiment des Nutzers; Reichelt METALL 330",
                         pins={"1": netz, "2": "J5_" + sig}))
for i, x in enumerate((165.1, 177.8, 190.5, 203.2)):
    BAUTEILE.append(dict(ref="H%d" % (i + 1), lib="Mechanical:MountingHole", at=(x, 160.02, 0),
                         value="M3", fp="CAN_Lernpruefstand:MountingHole_3.2mm_M3",
                         descr="Befestigungsloch M3 in der Ecke, NPTH 3,2 mm",
                         hersteller="", mpn="", bezug="kein Bestellteil", pins={}))

# Direkte Leitungen (Punkte in Schaltplankoordinaten), Junctions und Labels an Leitungen
LEITUNGEN = [
    ((50.8, 124.46), (50.8, 129.54)),            # R1-2 -> LED1-2 (A)
    ((81.28, 124.46), (81.28, 127.0)),           # R2-2 -> Knoten R2/S1
    ((81.28, 127.0), (81.28, 129.54)),           # Knoten -> S1-1
    ((81.28, 127.0), (86.36, 127.0)),            # Knoten -> Label TASTER_S1 (an JP3-1)
]
JUNCTIONS = [(81.28, 127.0)]
LABEL_AN_LEITUNG = [("TASTER_S1", (86.36, 127.0), (1, 0))]

# Textnotizen (Nutzer, 14.11.2026, nach Freigabe des Schaltplans; elektrisch ohne Wirkung)
NOTIZEN = [
    (180.34, 113.03, "CANH und CANL liegen an der Schraubklemme Modul-K3"),
    (180.34, 115.57, "des CAN-Moduls und nicht auf dieser Platine (A3)."),
    (180.34, 118.11, "J3 führt die GND-Ader des Busses."),
    # V0.2 (17.11.2026)
    (35.56, 44.45, "Einspeisung (F12): J6-1, D1, 5V_D1, JP4, 5V. An J6 5,05 bis 5,25 V (F13)."),
    (35.56, 46.99, "USB-Kabel nur bei gezogener JP4 (F13)."),
    (137.16, 22.86, "R3 bis R8 je 330 Ohm in den Signalleitungen von J5 (F10)"),
    (35.56, 167.64, "JP2 und JP3 gezogen: D0 und D1 frei für J5 (F11)"),
    (231.14, 101.6, "J5-7 und J5-8 frei (F9)"),
]
# Tabelle D-Nummer -> GPIO des XIAO (S5, Seeed-Wiki Nr. 2), zwei Spalten als eigene Texte
GPIO = [("D0", 1), ("D1", 2), ("D2", 3), ("D3", 4), ("D4", 5), ("D5", 6), ("D6", 43), ("D7", 44),
        ("D8", 7), ("D9", 8), ("D10", 9)]
TAB_X, TAB_Y, TAB_SPALTE, TAB_ZEILE = 116.84, 106.68, 12.7, 2.54
NOTIZEN.append((TAB_X, TAB_Y, "XIAO: D-Nummer zu GPIO"))
NOTIZEN.append((TAB_X, TAB_Y + TAB_ZEILE, "D-Nummer"))
NOTIZEN.append((TAB_X + TAB_SPALTE, TAB_Y + TAB_ZEILE, "GPIO"))
for _i, (_d, _g) in enumerate(GPIO):
    NOTIZEN.append((TAB_X, TAB_Y + (_i + 2) * TAB_ZEILE, _d))
    NOTIZEN.append((TAB_X + TAB_SPALTE, TAB_Y + (_i + 2) * TAB_ZEILE, str(_g)))
# Rahmen der Tabelle: (x1, y1, x2, y2); Linie unter der Kopfzeile
TAB_RAHMEN = (TAB_X - 1.27, TAB_Y + 0.635, TAB_X + TAB_SPALTE + 8.89, TAB_Y + (len(GPIO) + 1) * TAB_ZEILE + 1.27)
TAB_LINIE = TAB_Y + TAB_ZEILE + 0.635

LABEL_STIL = {(-1, 0): ("180", "right"), (1, 0): ("0", "left"), (0, -1): ("90", "left"), (0, 1): ("270", "right")}


def lade_symbole():
    libs = {}
    for lib in sorted({b["lib"].split(":")[0] for b in BAUTEILE}):
        pfad = PROJLIB if lib == PROJEKT else os.path.join(STDLIB, lib + ".kicad_sym")
        with open(pfad, encoding="utf-8") as fh:
            root = parse(fh.read())
        libs[lib] = {s[1]: s for s in find_all(root, "symbol")}
    res = {}
    for b in BAUTEILE:
        lib, name = b["lib"].split(":")
        sym = libs[lib][name]
        ext = find(sym, "extends")
        if ext is not None:
            sym = aufloesen(sym, libs[lib][ext[1]], name)
        res[b["lib"]] = sym
    return res


def aufloesen(abgeleitet, basis, name):
    """Abgeleitetes Symbol flach machen: Grafik, Pins und Schalter der Basis, Felder des abgeleiteten."""
    if find(basis, "extends") is not None:
        raise SystemExit("mehrstufig abgeleitetes Symbol wird nicht unterstützt: " + name)
    felder = [copy.deepcopy(p) for p in find_all(abgeleitet, "property")]
    neu = [basis[0], name]
    eingefuegt = False
    for ch in basis[2:]:
        if isinstance(ch, list) and ch and ch[0] == "property":
            if not eingefuegt:
                neu += felder
                eingefuegt = True
            continue
        ch = copy.deepcopy(ch)
        if isinstance(ch, list) and ch and ch[0] == "symbol":
            alt = str(ch[1])
            if not alt.startswith(str(basis[1]) + "_"):
                raise SystemExit("Einheit %s passt nicht zu %s" % (alt, basis[1]))
            ch[1] = Q(name + alt[len(str(basis[1])):])
        neu.append(ch)
    return neu


def pins(sym):
    """Pinnummer -> (x, y, Winkel) in Bibliothekskoordinaten (y nach oben)."""
    res = {}
    for unit in find_all(sym, "symbol"):
        for p in find_all(unit, "pin"):
            at = find(p, "at")
            res[str(find(p, "number")[1])] = (float(at[1]), float(at[2]), float(at[3]))
    return res


def transform(X, Y, rot, px, py):
    c, s = round(math.cos(math.radians(rot))), round(math.sin(math.radians(rot)))
    rx, ry = px * c - py * s, px * s + py * c
    return round(X + rx, 4), round(Y - ry, 4)


def nach_aussen(winkel, rot):
    a = math.radians(winkel + rot)
    return int(round(-math.cos(a))), int(round(math.sin(a)))


def font(size=1.27):
    return ["font", ["size", n(size), n(size)]]


def prop(name, wert, x, y, winkel=0, hide=False, justify=None):
    p = ["property", Q(name), Q(wert), ["at", n(x), n(y), n(winkel)]]
    if hide:
        p.append(["hide", "yes"])
    eff = ["effects", font()]
    if justify:
        eff.append(["justify", justify])
    p.append(eff)
    return p


def lib_prop(sym, name):
    for p in find_all(sym, "property"):
        if p[1] == name:
            at = find(p, "at")
            return float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0
    return 0.0, 0.0, 0.0


def global_label(netz, x, y, richtung, schluessel):
    winkel, just = LABEL_STIL[richtung]
    return ["global_label", Q(netz), ["shape", "passive"], ["at", n(x), n(y), winkel],
            ["fields_autoplaced", "yes"], ["effects", font(), ["justify", just]], ["uuid", uid("label", schluessel)],
            ["property", Q("Intersheetrefs"), Q("${INTERSHEET_REFS}"), ["at", n(x), n(y), "0"],
             ["hide", "yes"], ["effects", font()]]]


def wire(a, b, schluessel):
    return ["wire", ["pts", ["xy", n(a[0]), n(a[1])], ["xy", n(b[0]), n(b[1])]],
            ["stroke", ["width", "0"], ["type", "default"]], ["uuid", uid("wire", schluessel)]]


def main():
    syms = lade_symbole()
    root_uuid = uid("schaltplan", PROJEKT)
    teile = []
    endpunkte = {}                                   # Pin-Endpunkt -> (Ref, Pin) für die Selbstkontrolle

    for b in BAUTEILE:
        sym = syms[b["lib"]]
        X, Y, rot = b["at"]
        geo = pins(sym)
        if set(b["pins"]) != set(geo):
            raise SystemExit("%s: Pins im Entwurf %s, im Symbol %s" % (b["ref"], sorted(b["pins"]), sorted(geo)))
        klein = b["lib"].startswith(("Device:", "Switch:"))
        if klein:                                    # Felder rechts neben gedrehten Zweipolen, waagerecht
            # KiCad dreht Feldtexte mit dem Symbol; der Feldwinkel gleicht die Drehung aus (waagerecht lesbar).
            # Bei 90°/270° kippt KiCad den Text zur Lesbarkeit um 180°, damit kehrt sich die Ausrichtung um.
            just = "left" if rot % 180 == 0 else "right"
            ref_p = prop("Reference", b["ref"], X + 3.81, Y - 1.27, rot, justify=just)
            val_p = prop("Value", b["value"], X + 3.81, Y + 1.27, rot, justify=just)
        else:
            rx, ry, ra = lib_prop(sym, "Reference")
            vx, vy, va = lib_prop(sym, "Value")
            ref_p = prop("Reference", b["ref"], X + rx, Y - ry, ra)
            val_p = prop("Value", b["value"], X + vx, Y - vy, va)
        flag = lambda k: find(sym, k)[1] if find(sym, k) is not None else "yes"   # noqa: E731
        node = ["symbol", ["lib_id", Q(b["lib"])], ["at", n(X), n(Y), n(rot)], ["unit", "1"],
                ["exclude_from_sim", "no"], ["in_bom", flag("in_bom")], ["on_board", flag("on_board")],
                ["in_pos_files", flag("in_bom")], ["dnp", "no"], ["uuid", uid("symbol", b["ref"])],
                ref_p, val_p,
                prop("Footprint", b["fp"], X, Y, hide=True),
                prop("Datasheet", "", X, Y, hide=True),
                prop("Description", b["descr"], X, Y, hide=True),
                prop("Hersteller", b["hersteller"], X, Y, hide=True),
                prop("MPN", b["mpn"], X, Y, hide=True),
                prop("Bezug", b["bezug"], X, Y, hide=True)]
        for nr in sorted(geo, key=lambda s: (len(s), s)):
            node.append(["pin", Q(nr), ["uuid", uid("pin", b["ref"], nr)]])
        node.append(["instances", ["project", Q(PROJEKT),
                                   ["path", Q("/" + root_uuid), ["reference", Q(b["ref"])], ["unit", "1"]]]])
        teile.append(node)

        for nr, netz in sorted(b["pins"].items(), key=lambda kv: (len(kv[0]), kv[0])):
            px, py, pw = geo[nr]
            ex, ey = transform(X, Y, rot, px, py)
            endpunkte[(ex, ey)] = (b["ref"], nr)
            if netz == "NC":
                teile.append(["no_connect", ["at", n(ex), n(ey)], ["uuid", uid("nc", b["ref"], nr)]])
            elif netz.startswith("~"):
                pass                                 # Anschluss über LEITUNGEN
            else:
                dx, dy = nach_aussen(pw, rot)
                sx, sy = ex + dx * STUB, ey + dy * STUB
                teile.append(wire((ex, ey), (sx, sy), "%s:%s" % (b["ref"], nr)))
                teile.append(global_label(netz, sx, sy, (dx, dy), "%s:%s" % (b["ref"], nr)))

    # Direkte Leitungen: jedes Ende muss auf einem Pin, einer Junction oder einem Label liegen
    erlaubt = set(endpunkte) | set(JUNCTIONS) | {p for _, p, _ in LABEL_AN_LEITUNG}
    for i, (a, b) in enumerate(LEITUNGEN):
        for p in (a, b):
            if (round(p[0], 4), round(p[1], 4)) not in erlaubt:
                raise SystemExit("Leitungsende %s trifft keinen Pin" % (p,))
        teile.append(wire(a, b, "leitung%d" % i))
    for p in JUNCTIONS:
        teile.append(["junction", ["at", n(p[0]), n(p[1])], ["diameter", "0"], ["color", "0", "0", "0", "0"],
                      ["uuid", uid("junction", p)]])
    for netz, p, richtung in LABEL_AN_LEITUNG:
        teile.append(global_label(netz, p[0], p[1], richtung, "leitung:%s" % netz))

    for i, (x, y, text) in enumerate(NOTIZEN):
        teile.append(["text", Q(text), ["exclude_from_sim", "no"], ["at", n(x), n(y), "0"],
                      ["effects", font(), ["justify", "left", "bottom"]], ["uuid", uid("notiz", i, text)]])
    x1, y1, x2, y2 = TAB_RAHMEN
    teile.append(["rectangle", ["start", n(x1), n(y1)], ["end", n(x2), n(y2)],
                  ["stroke", ["width", "0"], ["type", "default"]], ["fill", ["type", "none"]],
                  ["uuid", uid("tabelle", "rahmen")]])
    teile.append(["polyline", ["pts", ["xy", n(x1), n(TAB_LINIE)], ["xy", n(x2), n(TAB_LINIE)]],
                  ["stroke", ["width", "0"], ["type", "default"]], ["uuid", uid("tabelle", "linie")]])

    eingebettet = []
    for lib_id in sorted({b["lib"] for b in BAUTEILE}):
        e = copy.deepcopy(syms[lib_id])
        e[1] = Q(lib_id)
        eingebettet.append(e)

    root = ["kicad_sch", ["version", SCH_VERSION], ["generator", Q("can_lernpruefstand_gen_schematic")],
            ["generator_version", Q("10.0")], ["uuid", root_uuid], ["paper", Q("A4")],
            ["title_block", ["title", Q("CAN-Lernprüfstand – Knotenplatine V0.2")], ["date", Q(DATUM)],
             ["rev", Q("V0.2")],
             ["comment", "1", Q("Quelle: doku/Anforderungen.md (V0.2, Stand 2026-11-17)")],
             ["comment", "2", Q("erzeugt durch knoten/scripts/gen_schematic.py, nicht von Hand ändern")],
             ["comment", "3", Q("Ein Knoten; baugleich für vier Knoten bestückt (Festlegungen A1, A5)")]],
            ["lib_symbols"] + eingebettet]
    root += teile
    root.append(["sheet_instances", ["path", Q("/"), ["page", Q("1")]]])
    root.append(["embedded_fonts", "no"])
    with open(SCH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(dumps(root) + "\n")
    print("geschrieben:", os.path.relpath(SCH, os.path.dirname(OUT)), "–", len(BAUTEILE), "Bauteile")


if __name__ == "__main__":
    main()
