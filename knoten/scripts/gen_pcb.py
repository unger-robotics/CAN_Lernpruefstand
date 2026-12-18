#!/usr/bin/env python3
"""Stufe 3 CAN-Lernprüfstand: Platine aus der Netzliste ableiten und platzieren (kein Routing, keine Kupferflächen).

Eingabe:  knoten/reports/netlist.net (Netzliste des freigegebenen Schaltplans, aus build_schaltplan.sh)
V0.2 (Stufe 3, 17.11.2026): 25 Bauteile; J5 Wannenstecker 2x5 mit R3 bis R8 an der Oberkante, J6, D1 und JP4
an der rechten Kante unter dem Modul, JP2 bei LED1, JP3 bei S1 (doku/Anforderungen.md, Mechanik V0.2).
Ausgabe:  knoten/CAN_Lernpruefstand.kicad_pcb, Regeln in CAN_Lernpruefstand.kicad_pro,
          reports/platzierung.json (Lage und Begründung je Bauteil für den Bericht)

Koordinaten: platinenbezogen in mm, Ursprung linke obere Platinenecke, x nach rechts, y nach unten.
In der Datei liegt die Platine um (OX, OY) verschoben auf dem A4-Blatt.
Läuft nur mit KiCad-Python ($KPY), deterministisch (fester KIID-Seed).
Aufruf aus dem Projektwurzelverzeichnis:  $KPY knoten/scripts/gen_pcb.py
"""
import json
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sexpr import find, find_all, parse  # noqa: E402

OUT = os.path.dirname(HIER)
PROJEKT = "CAN_Lernpruefstand"
PCB = os.path.join(OUT, PROJEKT + ".kicad_pcb")
PRO = os.path.join(OUT, PROJEKT + ".kicad_pro")
NETLIST = os.path.join(OUT, "reports", "netlist.net")
PLATZ_JSON = os.path.join(OUT, "reports", "platzierung.json")
LIBS = {n: os.path.join(OUT, n + ".pretty")
        for n in ("CAN_Lernpruefstand", "Connector_CAN_Lernpruefstand", "TerminalBlock_CAN_Lernpruefstand")}
KIID_SEED = 0x43414E33                    # "CAN3"
OX, OY = 100.0, 60.0                      # Lage der Platinenecke auf dem Blatt
VERSION, DATUM = "V0.2", "2026-11-17"     # festes Datum, nicht das Datum des Laufs

# ---------------------------------------------------------------- Regeln (Tabelle im Anforderungsdokument)
# Grenzwerte JLCPCB laut Nr. 27; unsere Werte bleiben, wo sie strenger sind.
REGELN = dict(
    leiterbahn=0.25,          # Nutzer 14.11.2026 (Stufe 4): Netzklasse Default 0,25 mm; JLCPCB 0,10 mm
    abstand=0.25,             # Nutzer 14.11.2026 (Stufe 4): 0,25 mm in beiden Netzklassen; JLCPCB 0,10 mm
    versorgung=0.50,          # Nutzer 14.11.2026 (Stufe 4): Netzklasse Versorgung 0,5 mm (seit V0.2 mit 5V_EXT, 5V_D1)
    restring=0.25,            # Nutzer 14.11.2026 (Stufe 4): Durchkontaktierung 0,9/0,4 mm (JLCPCB min. 0,18 mm)
    bohrung_min=0.30,         # Annahme: >= 0,30 mm (JLCPCB 0,15 mm, bevorzugt 0,2 mm)
    loch_zu_loch=0.50,        # Annahme: >= 0,50 mm (JLCPCB Pad 0,45 mm, Via 0,2 mm)
    loch_zu_kupfer=0.30,      # Nutzer 14.11.2026: unbeschichtetes Loch zu Kupfer >= 0,3 mm (JLCPCB NPTH 0,2 mm)
    kante=0.50,               # Nutzer 14.11.2026 (Stufe 4): Kupfer zur Kante 0,5 mm (JLCPCB 0,2 mm)
    silk_text=1.0,            # Nutzer 14.11.2026 = JLCPCB: Schrifthöhe >= 1,0 mm
    silk_linie=0.15,          # Nutzer 14.11.2026 = JLCPCB: Linie/Strich >= 0,15 mm
    silk_pad=0.15,            # JLCPCB „Pad To Silkscreen“ 0,15 mm
    dicke=1.6,                # Annahme: FR4 1,6 mm
)
POWER_NETS = ("5V", "3V3", "GND", "5V_EXT", "5V_D1")   # Reihenfolge wie VERSORGUNGSNETZE in gen_lib.py
DRC_EINSCHALTEN = ["missing_courtyard", "track_not_centered_on_via", "tuning_profile_track_geometries",
                   "footprint_filters_mismatch", "footprint_type_mismatch"]

# ---------------------------------------------------------------- Mechanik
# J2: Modulumriss 38 x 22 mm, Ursprung = linke obere Modulecke (S1). J1: Ursprung = Mitte XIAO, USB bei +x.
MX = 0.5                                  # Modulecke x; Modul-K3 bündig mit der Modulkante, Hof (−0,5) = Platinenkante
# V0.2: Über dem XIAO liegt das Band mit J5 (Oberkante) und R3 bis R8. Der XIAO-Hof (CY − 9,4) beginnt unter dem
# Hof der Widerstände. Alles darunter (Modul, unteres Band) ist wie in V0.1 relativ zu CY bzw. U gesetzt.
J5_X, J5_Y = 30.0, 6.5                    # J5 Pad 1; Drehung 270: ungerade Reihe zur Kante, Pin 1 rechts
R_X0, R_DX = 33.5, 3.2                    # R3 bei x = 33,5, R4 bis R8 je 3,2 mm weiter links (Hof 3,0 mm breit)
R_Y2 = 15.95                              # Pad 2 (an J5) oben, Pad 1 (am XIAO) 10,16 mm darunter; 1 mm
                                          # Luft unter den J5-Namen, damit sie nicht als Namen der Widerstände gelten
CX, CY = MX + 28.61, R_Y2 + 10.16 + 1.05 + 0.09 + 9.4   # XIAO-Mitte; Hof R3..R8 unten 27,16, XIAO-Hof oben 27,25
SPALT = 2.5                               # XIAO-Umriss (CY + 8,9) bis Modulumriss (Nutzer, 14.11.2026; vorher 1,1 mm)
MY = CY + 8.9 + SPALT                     # Modulecke y
U = MY + 22.0                             # Modulunterkante; alles darunter ist relativ zu U gesetzt
SPI_LAENGE = (MY + 1.5) - (CY + 7.62)     # J1 Pad 9–11 zu J2 Pad 3–5, senkrecht
BREITE = CX + 14.0                        # rechte Kante: USB-Silktext von J1 (x = 13,1, Höhe 1,0) liegt innen
HOEHE = U + 22.5                          # V0.2: Hof H4 (Radius 3,45 mm) frei vom Hof von D1 (bis U + 15,0)
LOCH_RAND = 4.0                           # Befestigungslöcher 4 mm von beiden Kanten

# ---------------------------------------------------------------- Sperrflächen (Stufe 4, vor dem DSN-Export)
# Kein Kupfer (Leiterbahn, Durchkontaktierung, Fläche) auf F.Cu und B.Cu. Kreise als 32-Eck, das den Kreis umschließt.
FREI_H = 2.89             # H1–H4: Freiraum aus reports/PLATZIERUNG.md (Hülsenecke 5,0/√3 = 2,887 mm, aufgerundet)
FREI_MODUL_H2 = 3.50      # Modul-H2: Unterlegscheibe Ø 7 mm auf der Trägerplatine (Anforderungen, „Platz für die Hülse“)
SPERR_ECKEN = 32
# Kupfer zur Kante: Der DSN-Export enthält nur den Umriss. Damit Freerouting den Kantenabstand einhält,
# liegt entlang jeder Kante ein Sperrstreifen in der Breite REGELN["kante"].

# Unteres Band (V0.2), Lagen relativ zu U
J6_X, J6_Y1 = BREITE - 1.0 - 4.6, U + 8.7   # J6 Pin 1 (+); Front 1,0 mm innen wie J3, Stift 4,6 mm hinter der Front
D1_XK, D1_Y = 30.55, U + 13.4             # D1 Kathode (Pad 1); Anode 10,16 mm rechts, nahe J6-1
JP4_X, JP4_Y1 = 24.5, U + 11.1            # JP4 Pin 1 (5V_D1) unten, Pin 2 (5V) 2,54 mm darüber
R12_Y1 = U + 1.6                          # R2, R1 liegend, um 90° gedreht, Pad 1 (3V3) oben, Pad 2 unten zu S1 bzw. LED1
S1_X, S1_Y = 12.7, HOEHE - 0.5 - 6.0      # S1 Pad 1 links oben; Hof unten 0,5 mm vor der Unterkante wie V0.1
LED_X, LED_Y = 29.0, HOEHE - 0.5 - 2.21   # LED1 Kathode; Hof unten 0,5 mm vor der Unterkante wie V0.1
JP2_X = 25.1                              # JP2 Pin 1 (Kathode LED1), Pin 2 (D0) 2,54 mm links
JP3_X = 9.3                               # JP3 Pin 1 (Knoten R2/S1) auf Höhe von S1 Pad 1; Hof frei vom Hof von H3

PLATZ = {
    # Ref: (x, y, Drehung, Begründung)
    "J2": (MX, MY, 0,
           "CAN-Modul links, Klemmenseite Modul-K3 an der linken Kante (Modulkante 0,5 mm innen, Hof bündig), "
           "Kabel von links. Ungedreht (Footprint 1:1 nach S1), Modul-K2 mit SPI oben zum XIAO hin. Lage zu J1 wie V0.1."),
    "J1": (CX, CY, 0,
           "XIAO rechts, USB zur rechten Kante; Platinenkante 3,5 mm hinter der XIAO-Kante, USB-Buchse 1,95 mm "
           "davor (Festlegung Nutzer 14.11.2026, J1 unverändert). Ungedreht: Reihe D7–5V unten zum Modul; D8/D9/D10 "
           "liegen senkrecht über SCK/SDO/SDI von Modul-K2 (gleiches x), SPI %s mm lang, ohne Kreuzung; "
           "Abstand XIAO-Umriss zu Modulumriss %s mm. V0.2: um %s mm nach unten für J5 und R3 bis R8." % (
               ("%.2f" % SPI_LAENGE).replace(".", ","), ("%.1f" % SPALT).replace(".", ","),
               ("%.1f" % (CY - 17.5)).replace(".", ","))),
    "J5": (J5_X, J5_Y, 270,
           "Wannenstecker 2x5 an der Oberkante zwischen H1 und H2 (F9), Längsseite parallel zur Kante, zwischen "
           "Stecker und Kante kein Bauteil: das Flachbandkabel geht nach oben frei ab. Ungerade Reihe mit Nase und "
           "Pin-1-Dreieck zur Kante, Pin 1 rechts wie beim XIAO (D0 rechts), Pinnamen über und unter dem Körper."),
    "J4": (2.54, CY - 6.07, 0,
           "Messleiste an der linken Kante links vom XIAO, von oben für Logikanalysator-Klemmen frei (Lage zum XIAO wie V0.1). "
           "Pin 6 (INT) unten nahe Modul/SPI-Zone, Beschriftung rechts daneben."),
    "J3": (5.60, U + 3.74, 270,
           "GND-Klemme unter dem Modul an der linken Kante, direkt neben der Modulseite mit Modul-K3; "
           "Leitereinführung nach links wie bei Modul-K3 (Festlegung F2; Front = Seite 4,6 mm vor der Stiftreihe "
           "laut Nr. 28). Klemmenfront 1,0 mm innen, damit der Bestückungsdruck nicht über die Kante ragt. Wie V0.1."),
    "TP1": (13.5, U + 3.0, 0,
            "GND-Messöse neben J3 und unter der Modul-Unterkante, nahe Modul-K3/Busleitung, frei für die Masseklemme. Wie V0.1."),
    "R2": (17.1, R12_Y1, 270,
           "Pull-up für S1 unter dem Modul, liegend, um 90° gedreht (in V0.1 ungedreht), Pad 2 unten zu S1."),
    "R1": (20.3, R12_Y1, 270,
           "LED-Vorwiderstand rechts neben R2, liegend, um 90° gedreht; rechts davon bleibt Platz für JP4 und den Druck an J6."),
    "J6": (J6_X, J6_Y1, 90,
           "Einspeisung 5 V an der rechten Kante unter dem Modul, Leitereinführung von rechts (Front zur Kante, 1,0 mm "
           "innen wie J3). Getrennt von J3: andere Kante (J3 links), 20 mm Abstand der Höfe. Pin 1 (+) unten, Pin 2 (GND) "
           "oben; Druck „J6 5V EXT“ über „GND“ (Pin 2) und „+“ (Pin 1) links neben dem Körper."),
    "D1": (D1_XK, D1_Y, 0,
           "Schottky-Diode unter J6, Anode (Pad 2) rechts nahe J6-1, Kathode (Pad 1, Ring und „K“) links zu JP4."),
    "JP4": (JP4_X, JP4_Y1, 180,
            "Steckbrücke Einspeisung neben D1 und J6, außerhalb von XIAO und Modul, von oben erreichbar; Pin 2 (5V) oben "
            "zum Modul (Modul-K1-1 = J2-7), Pin 1 (5V_D1) unten zur Kathode von D1. Rechts der Stifte nur Druck bis zum "
            "Klemmenkörper von J6, links der niedrige R1: Platz für zwei Messklemmen. Getrennt von JP2/JP3."),
    "S1": (S1_X, S1_Y, 0,
           "Taster an der Unterkante (Bedienkante), weder USB- (rechts) noch Klemmenkante (links), nicht unter Kabeln."),
    "JP3": (JP3_X, S1_Y, 0,
            "Steckbrücke für S1 links neben S1, Pin 1 auf Höhe von S1-1 (Knoten R2/S1), Pin 2 (D1) darunter."),
    "LED1": (LED_X, LED_Y, 0,
             "LED an der Unterkante (Bedienkante) rechts von S1, gut sichtbar, nicht unter Kabeln."),
    "JP2": (JP2_X, LED_Y, 270,
            "Steckbrücke für LED1 links neben LED1, Pin 1 an der Kathode, Pin 2 (D0) links davon."),
    "H1": (LOCH_RAND, LOCH_RAND, 0, "Ecke links oben."),
    "H2": (BREITE - LOCH_RAND, LOCH_RAND, 0, "Ecke rechts oben."),
    "H3": (LOCH_RAND, HOEHE - LOCH_RAND, 0, "Ecke links unten, unter J3."),
    "H4": (BREITE - LOCH_RAND, HOEHE - LOCH_RAND, 0, "Ecke rechts unten, unter D1."),
}
for _k, _sig in enumerate(("D0", "D1", "D4", "D5", "D6", "D7")):
    PLATZ["R%d" % (_k + 3)] = (R_X0 - _k * R_DX, R_Y2 + 10.16, 90,
                               "Schutzwiderstand %s–J5-%d (F10), liegend, um 90° gedreht, in der Reihe unter J5, in Pinreihenfolge von rechts "
                               "(R3) nach links (R8) wie J5 und XIAO; Pad 1 unten zum XIAO, Pad 2 oben zu J5." % (_sig, _k + 1))

# Texte für den Bericht (reports/PLATZIERUNG.md)
FESTLEGUNGEN = [
    "Fertiger JLCPCB, nur unbestückte Leiterplatte; Regeln nach der Tabelle im Anforderungsdokument (Abschnitt "
    "„Fertigung“), Grenzwerte aus Nr. 27; unsere Werte gelten, wo sie strenger sind (Nutzer, 14.11.2026).",
    "Unbeschichtetes Loch zu Kupfer mindestens 0,3 mm; Bestückungsdruck Linie und Strich mindestens 0,15 mm, "
    "Schrifthöhe mindestens 1,0 mm; kein Platzhalter für die JLCPCB-Auftragsnummer (Nutzer, 14.11.2026).",
    "Footprints außer J1/J2 sind Kopien aus KiCad 10.0.8, nur die Silk-Linien auf 0,15 mm verbreitert, in drei "
    "Projektbibliotheken (Ordner CAN_Lernpruefstand.pretty, Connector_CAN_Lernpruefstand.pretty, "
    "TerminalBlock_CAN_Lernpruefstand.pretty), Nachweis in LIBPRUEFUNG.md (Nutzer, 14.11.2026).",
    "USB: Die rechte Platinenkante liegt 3,5 mm hinter der XIAO-Kante, die USB-Buchse endet 1,95 mm vor der "
    "Platinenkante; der Footprint J1 bleibt unverändert (Nutzer, 14.11.2026).",
    "J3 ist Phoenix Contact MKDS 1,5/ 2-5,08, 1715721; Bohrplan gegen Nr. 28 geprüft (BAUTEILPRUEFUNG.md). J6 gleiche Bauart (F12).",
    "TP1 ist Keystone 5011, Bezug über DigiKey oder Farnell (Nutzer, 14.11.2026); Lochdurchmesser gegen Nr. 29 geprüft.",
    "Abstand XIAO-Umriss zu Modulumriss 2,5 mm; D8/D9/D10 senkrecht über SCK/SDO/SDI (Nutzer, 14.11.2026).",
    "Netzklasse „Versorgung“ (0,5 mm) für 5V, 3V3, GND, 5V_EXT und 5V_D1 legt gen_lib.py schon bei der Projektanlage an; "
    "die Netzliste ist damit unabhängig von der Build-Reihenfolge (NETZLISTE_REIHENFOLGE.md).",
    "V0.2 (Anforderungen, Mechanik V0.2, Nutzer 15.11.2026): J5 an einer Kante, Flachbandkabel frei; J6 an einer Kante, "
    "Leitereinführung zur Kante, getrennt von J3; D1 neben J6; J6 und D1 nah am 5V-Pin des XIAO und an VCC des Moduls; "
    "JP4 bei D1 und J6, erreichbar mit gestecktem XIAO und Modul, getrennt von JP2 und JP3 (17.11.2026); JP2 bei LED1, "
    "JP3 bei S1; R3 bis R8 bei J5 in Pinreihenfolge; Bestückungsdruck V0.2 und festes Datum.",
    "Pinzuordnung JP2, JP3 (Pin 2 am XIAO) und R3 bis R8 (Pin 1 am XIAO-Pin) wie in der Bauteilliste (Nutzer, 17.11.2026).",
]
ANNAHMEN = [
    "Regelwerte ohne Bestätigung: Bohrung mindestens 0,3 mm, Loch zu Loch 0,5 mm. Leiterbahn und Abstand "
    "0,25 mm, Versorgung 0,5 mm, Restring 0,25 mm und Kupfer zur Kante 0,5 mm hat der Nutzer in Stufe 4 "
    "festgelegt (14.11.2026), FR4 1,6 mm in Stufe 5.",
    "Schraube M3 x 6 an H1–H4 ist DIN 84 mit Kopfdurchmesser 5,5 mm (Stückliste der früheren Rev. B: „SP M3X6, DIN 84“, kein Datenblatt). "
    "Maßgeblich für den Freiraum ist ohnehin die Hülsenecke 2,89 mm (Nr. 24).",
    "USB-C-Stecker frei steckbar trotz 1,95 mm Platine vor der Buchse: Der XIAO sitzt wie das Modul etwa 11 mm über "
    "der Platine (Buchsenleiste 8,5 mm + Isolierkörper der XIAO-Stiftleiste, angenommen 2,5 mm); der Steckerkörper "
    "liegt damit deutlich über der Platinenoberfläche, vor der Buchse sitzt kein Bauteil.",
    "Pinnamen J1 als „Dn IOm“ mit Legende „J1: IOn = GPIOn“; Schrift 1,0 mm hoch, 0,8 mm breit, damit beide "
    "Reihen zwischen die Stiftleisten passen.",
    "Pinnamen von J1 und J2 liegen im Umriss von XIAO bzw. Modul; bei gestecktem XIAO/Modul sind sie verdeckt.",
    "Zusätzlicher Bestückungsdruck: „GND“ an J3, Reihenkennung „K2“/„K1“ an J2, „K“/„A“ an LED1. Bezeichner von "
    "H1–H4 ausgeblendet (kein Bestückungsteil). Version „V0.2“, Datum 2026-11-17 (Datum des Schaltplans V0.2).",
    "„TP1 in der Nähe von Modul-K3“ ist wie in V0.1 als „neben J3, unter der Modul-Unterkante“ umgesetzt.",
    "R1 und R2 sind frei platziert (keine Vorgabe), liegend, um 90° gedreht, nebeneinander unter dem Modul.",
    "Via-Maße der Netzklassen 0,9/0,4 mm (Restring 0,25 mm), in Stufe 4 vom Nutzer festgelegt (14.11.2026); die "
    "Netzklassen legt gen_lib.py vollständig an.",
    "Höfe von J2 und J3 liegen auf bzw. 0,5 mm an der linken Kante: gewollt, dort werden die Leitungen eingeführt.",
    "Das 1:1-PDF enthält zusätzlich zu Umriss, Bestückungsdruck und Höfen die Pads mit Bohrungen (F.Cu), damit "
    "XIAO, Modul und Wannenstecker zur Passprobe aufgelegt werden können.",
    "V0.2: Pinnamen von J5 über (ungerade Reihe) und unter (gerade Reihe) dem Körper, 1,0 mm hoch, 0,7 mm breit; "
    "J5-7 und J5-8 als „NC“. Pin 1 zeigt das Dreieck des Footprints, die Nase die Aussparung in der Körperlinie "
    "(Footprint aus KiCad 10.0.8, Kodierschlitz auf der Seite der ungeraden Pins, geprüft in LIBPRUEFUNG.md).",
    "V0.2: Bezeichner von JP2, JP3, JP4 und J6 als Text „JP2 LED“, „JP3 S1“, „JP4 5V EXT“ und „J6 5V EXT“; das "
    "Referenzfeld des Footprints ist dafür ausgeblendet. Bezeichner von R1 bis R8 und D1 im Körperumriss.",
    "V0.2: Platz für Messklemmen an JP4 (Nutzer, 17.11.2026, Wunsch). Kriterium von Claude, kein Beleg: von jedem Stift "
    "mindestens 2,5 mm bis zum nächsten fremden Hof, mindestens 5 mm bis zu einem hohen Bauteil (J6, J3, Modul, XIAO, S1).",
]
OFFEN = [
    "Passprobe: fertige Platine 1:1 ausdrucken, Linie nachmessen, XIAO, Modul und Wannenstecker auflegen (Abnahme). "
    "Aus den Dateien nicht ersetzbar.",
    "TP1-Bezug: DigiKey 36-5011-ND laut Abruf-Agent vom 14.11.2026 lieferbar, Angaben nicht wörtlich gegengelesen; "
    "Farnell war nicht erreichbar. Vor der Bestellung im Warenkorb prüfen.",
    "Unterlegscheibe M3 1,0 mm (Hülse unter dem Modul) ohne belegte Bezugsquelle; Isolierkörperhöhe der "
    "Modul-Stiftleiste ungemessen.",
    "Leiterbahnlänge J6 bis Modul-VCC und Spannungsfall (S8): in Stufe 4 mit dem gerouteten Weg nachgerechnet "
    "(reports/ROUTING.md). Die Sperrflächen-Sollwerte in scripts/soll/sperrflaechen_soll.csv sind seit Stufe 4 "
    "(20.11.2026) für V0.2 abgeschrieben.",
]

# Position der Bezeichner (platinenbezogen); None = ausgeblendet; Winkel 90 = im Körper eines um 90° gedrehten Widerstands
REF_POS = {"J1": (38.6, CY - 10.9), "J2": (10.5, MY + 3.0), "J3": (13.5, U + 8.1), "J4": (2.54, CY - 8.5),
           "J5": (J5_X - 17.0, J5_Y + 1.27), "J6": None, "TP1": (13.5, U + 6.1),
           "R1": (20.3, R12_Y1 + 5.08, 90), "R2": (17.1, R12_Y1 + 5.08, 90), "S1": (S1_X + 3.25, S1_Y + 2.25),
           "LED1": (LED_X + 1.27, LED_Y - 3.25), "D1": (D1_XK + 5.08, D1_Y),
           "JP2": None, "JP3": None, "JP4": None, "H1": None, "H2": None, "H3": None, "H4": None}
for _k in range(6):
    REF_POS["R%d" % (_k + 3)] = (R_X0 - _k * R_DX, R_Y2 + 5.08, 90)

J1_D = ["D0 IO1", "D1 IO2", "D2 IO3", "D3 IO4", "D4 IO5", "D5 IO6", "D6 IO43"]          # Pads 1–7
J1_V = ["D7 IO44", "D8 IO7", "D9 IO8", "D10 IO9", "3V3", "GND", "5V"]                  # Pads 8–14
J2_K2 = ["VCC", "GND", "SCK", "SDO", "SDI", "NCS"]
J2_K1 = ["VCC", "GND", "INT1", "INT0", "INT", "CLKO"]
J4_N = ["GND", "SCK", "MOSI", "MISO", "nCS", "INT"]
J5_UNGERADE = ["D0", "D4", "D6", "NC", "GND"]          # Pins 1, 3, 5, 7, 9 (F9), Reihe zur Kante
J5_GERADE = ["D1", "D5", "D7", "NC", "3V3"]            # Pins 2, 4, 6, 8, 10


def mm(v):
    return int(round(v * 1e6))


def V(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))


def netzliste():
    with open(NETLIST, encoding="utf-8") as fh:
        root = parse(fh.read())
    comps = {}
    for c in find_all(find(root, "components"), "comp"):
        felder = {}
        fl = find(c, "fields")
        for fd in (find_all(fl, "field") if fl is not None else []):
            werte = [x for x in fd[1:] if not isinstance(x, list)]
            felder[str(find(fd, "name")[1])] = str(werte[0]) if werte else ""
        props = {str(find(p, "name")[1]): str(find(p, "value")[1]) for p in find_all(c, "property")
                 if find(p, "value") is not None}
        pfad = str(find(find(c, "sheetpath"), "tstamps")[1]) + str(find(c, "tstamps")[1])
        comps[str(find(c, "ref")[1])] = dict(value=str(find(c, "value")[1]), fp=str(find(c, "footprint")[1]),
                                             felder=felder, props=props, pfad=pfad)
    netze = [(str(find(n, "name")[1]), [(str(find(k, "ref")[1]), str(find(k, "pin")[1])) for k in find_all(n, "node")])
             for n in find_all(find(root, "nets"), "net")]
    return comps, netze


def einstellungen(board):
    board.SetCopperLayerCount(2)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(mm(REGELN["dicke"]))
    ds.m_MinClearance = mm(REGELN["abstand"])
    ds.m_TrackMinWidth = mm(REGELN["leiterbahn"])
    ds.m_MinThroughDrill = mm(REGELN["bohrung_min"])
    ds.m_ViasMinAnnularWidth = mm(REGELN["restring"])
    ds.m_HoleClearance = mm(REGELN["loch_zu_kupfer"])
    ds.m_HoleToHoleMin = mm(REGELN["loch_zu_loch"])
    ds.m_CopperEdgeClearance = mm(REGELN["kante"])
    ds.m_SilkClearance = mm(REGELN["silk_pad"])
    ds.m_MinSilkTextHeight = mm(REGELN["silk_text"])
    ds.m_MinSilkTextThickness = mm(REGELN["silk_linie"])
    tb = board.GetTitleBlock()
    tb.SetTitle("CAN-Lernprüfstand – Knotenplatine V0.2")
    tb.SetDate(DATUM)
    tb.SetRevision(VERSION)
    tb.SetComment(0, "Stufe 3: Platzierung, kein Routing; erzeugt durch knoten/scripts/gen_pcb.py")


def feld(fp, name, wert):
    if fp.HasField(name):
        fp.GetField(name).SetText(wert)
        return
    try:
        f = pcbnew.PCB_FIELD(fp, fp.GetNextFieldOrdinal(), name)
    except Exception:  # noqa: BLE001  (Signatur je nach KiCad-Version)
        f = pcbnew.PCB_FIELD(fp, len(fp.GetFields()), name)
    f.SetText(wert)
    f.SetVisible(False)
    f.SetLayer(pcbnew.F_Fab)
    fp.Add(f)


def bauteile(board, comps, netze):
    netinfo = {}
    for name, _ in netze:
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        netinfo[name] = ni
    pad_netz = {(r, p): name for name, knoten in netze for r, p in knoten}
    fps = {}
    for ref in sorted(comps):
        c = comps[ref]
        lib, name = c["fp"].split(":", 1)
        if lib not in LIBS:
            raise SystemExit("%s: Footprint nicht aus einer Projektbibliothek: %s" % (ref, c["fp"]))
        fp = pcbnew.FootprintLoad(LIBS[lib], name)
        if fp is None:
            raise SystemExit("Footprint fehlt: " + c["fp"])
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH(c["pfad"]))
        fp.SetSheetname(c["props"].get("Sheetname", ""))
        fp.SetSheetfile(c["props"].get("Sheetfile", ""))
        for fname in sorted(c["felder"]):
            if fname not in ("Footprint", "Reference", "Value", "Datasheet"):
                feld(fp, fname, c["felder"][fname])
        x, y, rot, _ = PLATZ[ref]
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        board.Add(fp)
        for pad in fp.Pads():
            key = (ref, pad.GetNumber())
            if key in pad_netz:
                pad.SetNet(netinfo[pad_netz[key]])
        r = fp.Reference()
        if REF_POS[ref] is None:
            r.SetVisible(False)
        else:
            r.SetTextAngleDegrees(REF_POS[ref][2] if len(REF_POS[ref]) > 2 else 0)
            r.SetPosition(V(*REF_POS[ref][:2]))
            r.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))
            r.SetTextThickness(mm(0.15))
        fps[ref] = fp
    if set(PLATZ) != set(comps):
        raise SystemExit("Platzierung und Netzliste passen nicht: %s" % sorted(set(PLATZ) ^ set(comps)))
    return fps


def linie(board, x1, y1, x2, y2, layer, w):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(V(x1, y1))
    s.SetEnd(V(x2, y2))
    s.SetLayer(layer)
    s.SetWidth(mm(w))
    board.Add(s)


def text(board, s, x, y, layer=pcbnew.F_SilkS, just="C", winkel=0, hoehe=1.0, breite=1.0, strich=0.15):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(breite), mm(hoehe)))
    t.SetTextThickness(mm(strich))
    t.SetHorizJustify({"L": pcbnew.GR_TEXT_H_ALIGN_LEFT, "C": pcbnew.GR_TEXT_H_ALIGN_CENTER,
                       "R": pcbnew.GR_TEXT_H_ALIGN_RIGHT}[just])
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetTextAngleDegrees(winkel)
    t.SetPosition(V(x, y))
    board.Add(t)


def umriss(board):
    pts = [(0, 0), (BREITE, 0), (BREITE, HOEHE), (0, HOEHE), (0, 0)]
    for a, b in zip(pts, pts[1:]):
        linie(board, a[0], a[1], b[0], b[1], pcbnew.Edge_Cuts, 0.1)


def bestueckungsdruck(board):
    S, W = pcbnew.F_SilkS, REGELN["silk_linie"]
    # J1: Pinnamen mit D-Nummer und GPIO im XIAO-Umriss (außen ist kein Platz: J5 oben, Modul unten);
    # Schrift 1,0 mm hoch (quer zur Leserichtung), 0,8 mm breit, damit beide Reihen in 15,24 mm passen
    for i, s in enumerate(J1_D):                          # Pads 1–7, y = CY − 7,62, von rechts nach links
        text(board, s, CX + 7.62 - i * 2.54, CY - 7.62 + 1.43, just="R", winkel=90, breite=0.8)
    for i, s in enumerate(J1_V):                          # Pads 8–14, y = CY + 7,62, von links nach rechts
        text(board, s, CX - 7.62 + i * 2.54, CY + 7.62 - 1.43, just="L", winkel=90, breite=0.8)
    # J2: Modul-Pinnamen im Modulumriss, Reihenkennung links neben Pin 1
    for i in range(6):
        x = MX + 18.45 + i * 2.54
        text(board, J2_K2[i], x, MY + 1.5 + 1.43, just="R", winkel=90)
        text(board, J2_K1[i], x, MY + 20.5 - 1.43, just="L", winkel=90)
    text(board, "K2", MX + 15.2, MY + 1.5, just="R")
    text(board, "K1", MX + 17.2, MY + 20.5, just="R")
    # J4: Namen rechts neben den Pins
    x4, y4 = PLATZ["J4"][0], PLATZ["J4"][1]
    for i, s in enumerate(J4_N):
        text(board, s, x4 + 1.86, y4 + i * 2.54, just="L")
    # J5 (V0.2): Namen der ungeraden Reihe über dem Körper (zwischen Kante und Pin-1-Dreieck), der geraden Reihe
    # darunter; Pin 1 rechts, Spalten im Abstand 2,54 mm nach links. Schrift 1,0 mm hoch, 0,7 mm breit.
    for i in range(5):
        x = J5_X - i * 2.54
        text(board, J5_UNGERADE[i], x, J5_Y - 5.55, breite=0.7)
        text(board, J5_GERADE[i], x, J5_Y + 6.9, breite=0.7)
    # J3: Belegung
    text(board, "GND", 13.5, U + 9.9)
    # J6 (V0.2): Belegung links neben dem Klemmenkörper (Körper ab x = J6_X − 5,32)
    xr = J6_X - 5.32 - 0.29
    text(board, "J6 5V EXT", xr, J6_Y1 - 7.1, just="R")
    text(board, "GND", xr, J6_Y1 - 5.08, just="R")
    text(board, "+", xr - 0.4, J6_Y1, just="R")
    # Steckbrücken und J6 (V0.2): Bezeichner mit Zweck, Referenzfeld ausgeblendet
    text(board, "JP4 5V EXT", JP4_X - 2.55, JP4_Y1 - 5.3, just="L")
    text(board, "JP3 S1", JP3_X, S1_Y - 2.7)
    text(board, "JP2 LED", JP2_X - 1.27, LED_Y - 3.25)
    # LED1: Polung (Pad 1 = Kathode, eckig)
    text(board, "K", LED_X - 1.65, LED_Y)
    text(board, "A", LED_X + 2.54 + 1.65, LED_Y)
    # Feld für den Knotennamen
    x1, y1, x2, y2 = 9.0, CY - 8.0, 17.5, CY + 2.0
    for a, b in (((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))):
        linie(board, a[0], a[1], b[0], b[1], S, W)
    text(board, "KNOTEN", (x1 + x2) / 2, y1 + 1.2)
    # Version, Datum, Legende
    text(board, "CAN-Lernprüfstand", 8.0, 17.0, breite=0.8)
    text(board, "%s  %s" % (VERSION, DATUM), 8.0, 19.0, breite=0.8)
    text(board, "J1: IOn = GPIOn", 8.0, 21.0, breite=0.8)


def referenzlinie(board):
    """50-mm-Referenzlinie auf User.Drawings unter der Platine (für den 1:1-Ausdruck)."""
    L, y = pcbnew.Dwgs_User, HOEHE + 6.0
    linie(board, 0, y, 50, y, L, 0.2)
    for x in (0, 50):
        linie(board, x, y - 1.5, x, y + 1.5, L, 0.2)
    for x in range(10, 50, 10):
        linie(board, x, y - 0.75, x, y + 0.75, L, 0.15)
    text(board, "50 mm Referenz – beim Ausdruck nachmessen", 25.0, y + 2.6, layer=L)


def sperrflaeche(board, name, punkte):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetZoneName(name)
    z.SetDoNotAllowTracks(True)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowPads(False)            # NPTH der Löcher liegt in der Fläche; Pads prüft die Platzierung
    z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    ls.AddLayer(pcbnew.B_Cu)
    z.SetLayerSet(ls)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in punkte:
        ol.Append(mm(OX + x), mm(OY + y))
    board.Add(z)


def sperrflaechen(board):
    import math
    k = 1.0 / math.cos(math.pi / SPERR_ECKEN)          # 32-Eck umschließt den Kreis
    kreise = [(ref, PLATZ[ref][0], PLATZ[ref][1], FREI_H) for ref in ("H1", "H2", "H3", "H4")]
    kreise.append(("Modul-H2", MX + 3.0, MY + 3.0, FREI_MODUL_H2))   # Modul-H2 bei (3,0 | 3,0) im Footprint J2 (S1)
    for name, cx, cy, r in kreise:
        sperrflaeche(board, "Sperr_" + name, [(cx + r * k * math.cos(2 * math.pi * i / SPERR_ECKEN),
                                                cy + r * k * math.sin(2 * math.pi * i / SPERR_ECKEN))
                                               for i in range(SPERR_ECKEN)])
    w = REGELN["kante"]
    for name, (x1, y1, x2, y2) in (("oben", (0, 0, BREITE, w)), ("unten", (0, HOEHE - w, BREITE, HOEHE)),
                                   ("links", (0, 0, w, HOEHE)), ("rechts", (BREITE - w, 0, BREITE, HOEHE))):
        sperrflaeche(board, "Sperr_Kante_" + name, [(x1, y1), (x2, y1), (x2, y2), (x1, y2)])


def projektregeln():
    with open(PRO, encoding="utf-8") as fh:
        pro = json.load(fh)
    bd = pro.setdefault("board", {}).setdefault("design_settings", {})
    bd.setdefault("rules", {}).update({
        "min_clearance": REGELN["abstand"], "min_track_width": REGELN["leiterbahn"],
        "min_through_hole_diameter": REGELN["bohrung_min"], "min_via_annular_width": REGELN["restring"],
        "min_hole_clearance": REGELN["loch_zu_kupfer"], "min_hole_to_hole": REGELN["loch_zu_loch"],
        "min_copper_edge_clearance": REGELN["kante"], "min_silk_clearance": REGELN["silk_pad"],
        "min_text_height": REGELN["silk_text"], "min_text_thickness": REGELN["silk_linie"]})
    bd.setdefault("defaults", {}).update({
        "silk_line_width": REGELN["silk_linie"], "silk_text_thickness": REGELN["silk_linie"],
        "silk_text_size_h": REGELN["silk_text"], "silk_text_size_v": REGELN["silk_text"]})
    bd["track_widths"] = [REGELN["leiterbahn"], REGELN["versorgung"]]
    # DRC-Prüfungen, die KiCad ab Werk auf "ignore" stellt, laufen mit (nichts ausblenden)
    sev = bd.setdefault("rule_severities", {})
    for k in DRC_EINSCHALTEN:
        sev[k] = "warning"
    # Netzklassen legt gen_lib.py an (Netzliste unabhängig von der Build-Reihenfolge); hier nur gegen REGELN prüfen
    ns = pro.get("net_settings", {})
    klassen = {k.get("name"): k for k in ns.get("classes", [])}
    muster = sorted((m.get("netclass"), m.get("pattern")) for m in ns.get("netclass_patterns", []))
    soll = {"Default": REGELN["leiterbahn"], "Versorgung": REGELN["versorgung"]}
    for name, breite in soll.items():
        k = klassen.get(name)
        if k is None or abs(k.get("track_width", -1) - breite) > 1e-9 or abs(k.get("clearance", -1) - REGELN["abstand"]) > 1e-9:
            raise SystemExit("Netzklasse %s fehlt oder passt nicht zu REGELN, zuerst gen_lib.py: %s" % (name, k))
    if muster != sorted(("Versorgung", n) for n in POWER_NETS):
        raise SystemExit("Netzklassen-Muster passen nicht zu POWER_NETS: %s" % muster)
    with open(PRO, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(pro, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def main():
    pcbnew.KIID.SeedGenerator(KIID_SEED)
    if not os.path.exists(NETLIST):
        print("FEHLER: Netzliste fehlt, zuerst build_schaltplan.sh")
        sys.exit(3)
    with open(PRO, encoding="utf-8") as fh:
        pro_vorher = json.load(fh)
    comps, netze = netzliste()
    if os.path.exists(PCB):
        os.remove(PCB)
    board = pcbnew.NewBoard(PCB)
    einstellungen(board)
    bauteile(board, comps, netze)
    umriss(board)
    bestueckungsdruck(board)
    referenzlinie(board)
    sperrflaechen(board)                  # zuletzt: die KIIDs aller Elemente davor bleiben wie in Stufe 3
    pcbnew.SaveBoard(PCB, board)
    # SaveBoard kann die Projektdatei neu schreiben: ERC-Einstellungen und Netzklassen aus gen_lib.py erhalten
    with open(PRO, encoding="utf-8") as fh:
        pro = json.load(fh)
    pro["erc"] = pro_vorher.get("erc", pro.get("erc", {}))
    pro["net_settings"] = pro_vorher.get("net_settings", pro.get("net_settings", {}))
    with open(PRO, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(pro, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    projektregeln()
    with open(PLATZ_JSON, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"breite": BREITE, "hoehe": HOEHE, "ox": OX, "oy": OY, "regeln": REGELN,
                   "platz": {r: {"x": v[0], "y": v[1], "rot": v[2], "grund": v[3]} for r, v in PLATZ.items()},
                   "festlegungen": FESTLEGUNGEN, "annahmen": ANNAHMEN, "offen": OFFEN},
                  fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print("geschrieben: %s – %d Footprints, %d Netze, Platine %.2f x %.2f mm"
          % (os.path.relpath(PCB, os.path.dirname(OUT)), len(comps), len(netze), BREITE, HOEHE))


if __name__ == "__main__":
    main()
