# Platzierung Knotenplatine CAN-Lernprüfstand V0.2 (Stufe 3)

Erzeugt von `knoten/scripts/check_platzierung.py` mit KiCad 10.0.8. Platine aus `gen_pcb.py`, Netze aus `reports/netlist.net` (Schaltplan). Kein Routing, keine Kupferflächen. Koordinaten platinenbezogen: Ursprung linke obere Ecke, x nach rechts, y nach unten, in mm.

**Ergebnis: BESTANDEN** – 0 Abweichungen.

## Platinengröße

Rechteck 43.11 mm × 92.55 mm (Fläche 3990 mm²), Grenze 100 mm × 100 mm (F6): eingehalten.

## Pads gegen Netzliste

75 Pins der Netzliste, 77 Kupfer-Pads auf der Platine (S1 hat je Pin zwei Pads). Ergebnis: alle stimmen.

| Pin | Netz Soll (Netzliste) | Netz Ist (Pad) | Pads | stimmt |
|---|---|---|---|---|
| D1-1 | 5V_D1 | 5V_D1 | 1 | ja |
| D1-2 | 5V_EXT | 5V_EXT | 1 | ja |
| J1-1 | LED | LED | 1 | ja |
| J1-2 | TASTER | TASTER | 1 | ja |
| J1-3 | INT | INT | 1 | ja |
| J1-4 | nCS | nCS | 1 | ja |
| J1-5 | D4 | D4 | 1 | ja |
| J1-6 | D5 | D5 | 1 | ja |
| J1-7 | D6 | D6 | 1 | ja |
| J1-8 | D7 | D7 | 1 | ja |
| J1-9 | SCK | SCK | 1 | ja |
| J1-10 | MISO | MISO | 1 | ja |
| J1-11 | MOSI | MOSI | 1 | ja |
| J1-12 | 3V3 | 3V3 | 1 | ja |
| J1-13 | GND | GND | 1 | ja |
| J1-14 | 5V | 5V | 1 | ja |
| J2-1 | 5V | 5V | 1 | ja |
| J2-2 | GND | GND | 1 | ja |
| J2-3 | SCK | SCK | 1 | ja |
| J2-4 | MISO | MISO | 1 | ja |
| J2-5 | MOSI | MOSI | 1 | ja |
| J2-6 | nCS | nCS | 1 | ja |
| J2-7 | 5V | 5V | 1 | ja |
| J2-8 | GND | GND | 1 | ja |
| J2-9 | unconnected-(J2-INT1-Pad9) | unconnected-(J2-INT1-Pad9) | 1 | ja |
| J2-10 | unconnected-(J2-INT0-Pad10) | unconnected-(J2-INT0-Pad10) | 1 | ja |
| J2-11 | INT | INT | 1 | ja |
| J2-12 | unconnected-(J2-CLKO-Pad12) | unconnected-(J2-CLKO-Pad12) | 1 | ja |
| J3-1 | GND | GND | 1 | ja |
| J3-2 | GND | GND | 1 | ja |
| J4-1 | GND | GND | 1 | ja |
| J4-2 | SCK | SCK | 1 | ja |
| J4-3 | MOSI | MOSI | 1 | ja |
| J4-4 | MISO | MISO | 1 | ja |
| J4-5 | nCS | nCS | 1 | ja |
| J4-6 | INT | INT | 1 | ja |
| J5-1 | J5_D0 | J5_D0 | 1 | ja |
| J5-2 | J5_D1 | J5_D1 | 1 | ja |
| J5-3 | J5_D4 | J5_D4 | 1 | ja |
| J5-4 | J5_D5 | J5_D5 | 1 | ja |
| J5-5 | J5_D6 | J5_D6 | 1 | ja |
| J5-6 | J5_D7 | J5_D7 | 1 | ja |
| J5-7 | unconnected-(J5-Pin_7-Pad7) | unconnected-(J5-Pin_7-Pad7) | 1 | ja |
| J5-8 | unconnected-(J5-Pin_8-Pad8) | unconnected-(J5-Pin_8-Pad8) | 1 | ja |
| J5-9 | GND | GND | 1 | ja |
| J5-10 | 3V3 | 3V3 | 1 | ja |
| J6-1 | 5V_EXT | 5V_EXT | 1 | ja |
| J6-2 | GND | GND | 1 | ja |
| JP2-1 | LED_K | LED_K | 1 | ja |
| JP2-2 | LED | LED | 1 | ja |
| JP3-1 | TASTER_S1 | TASTER_S1 | 1 | ja |
| JP3-2 | TASTER | TASTER | 1 | ja |
| JP4-1 | 5V_D1 | 5V_D1 | 1 | ja |
| JP4-2 | 5V | 5V | 1 | ja |
| LED1-1 | LED_K | LED_K | 1 | ja |
| LED1-2 | Net-(LED1-A) | Net-(LED1-A) | 1 | ja |
| R1-1 | 3V3 | 3V3 | 1 | ja |
| R1-2 | Net-(LED1-A) | Net-(LED1-A) | 1 | ja |
| R2-1 | 3V3 | 3V3 | 1 | ja |
| R2-2 | TASTER_S1 | TASTER_S1 | 1 | ja |
| R3-1 | LED | LED | 1 | ja |
| R3-2 | J5_D0 | J5_D0 | 1 | ja |
| R4-1 | TASTER | TASTER | 1 | ja |
| R4-2 | J5_D1 | J5_D1 | 1 | ja |
| R5-1 | D4 | D4 | 1 | ja |
| R5-2 | J5_D4 | J5_D4 | 1 | ja |
| R6-1 | D5 | D5 | 1 | ja |
| R6-2 | J5_D5 | J5_D5 | 1 | ja |
| R7-1 | D6 | D6 | 1 | ja |
| R7-2 | J5_D6 | J5_D6 | 1 | ja |
| R8-1 | D7 | D7 | 1 | ja |
| R8-2 | J5_D7 | J5_D7 | 1 | ja |
| S1-1 | TASTER_S1 | TASTER_S1 | 2 | ja |
| S1-2 | GND | GND | 2 | ja |
| TP1-1 | GND | GND | 1 | ja |

## Lage der Bauteile

x, y = Ursprung des Footprints (J1: XIAO-Mitte, J2: linke obere Modulecke, sonst Pad 1 bzw. Lochmitte).

| Bezeichner | x | y | Drehung | Begründung |
|---|---|---|---|---|
| J2 | 0.50 | 48.05 | 0° | CAN-Modul links, Klemmenseite Modul-K3 an der linken Kante (Modulkante 0,5 mm innen, Hof bündig), Kabel von links. Ungedreht (Footprint 1:1 nach S1), Modul-K2 mit SPI oben zum XIAO hin. Lage zu J1 wie V0.1. |
| J1 | 29.11 | 36.65 | 0° | XIAO rechts, USB zur rechten Kante; Platinenkante 3,5 mm hinter der XIAO-Kante, USB-Buchse 1,95 mm davor (Festlegung Nutzer 14.11.2026, J1 unverändert). Ungedreht: Reihe D7–5V unten zum Modul; D8/D9/D10 liegen senkrecht über SCK/SDO/SDI von Modul-K2 (gleiches x), SPI 5,28 mm lang, ohne Kreuzung; Abstand XIAO-Umriss zu Modulumriss 2,5 mm. V0.2: um 19,1 mm nach unten für J5 und R3 bis R8. |
| J5 | 30.00 | 6.50 | 270° | Wannenstecker 2x5 an der Oberkante zwischen H1 und H2 (F9), Längsseite parallel zur Kante, zwischen Stecker und Kante kein Bauteil: das Flachbandkabel geht nach oben frei ab. Ungerade Reihe mit Nase und Pin-1-Dreieck zur Kante, Pin 1 rechts wie beim XIAO (D0 rechts), Pinnamen über und unter dem Körper. |
| J4 | 2.54 | 30.58 | 0° | Messleiste an der linken Kante links vom XIAO, von oben für Logikanalysator-Klemmen frei (Lage zum XIAO wie V0.1). Pin 6 (INT) unten nahe Modul/SPI-Zone, Beschriftung rechts daneben. |
| J3 | 5.60 | 73.79 | 270° | GND-Klemme unter dem Modul an der linken Kante, direkt neben der Modulseite mit Modul-K3; Leitereinführung nach links wie bei Modul-K3 (Festlegung F2; Front = Seite 4,6 mm vor der Stiftreihe laut Nr. 28). Klemmenfront 1,0 mm innen, damit der Bestückungsdruck nicht über die Kante ragt. Wie V0.1. |
| TP1 | 13.50 | 73.05 | 0° | GND-Messöse neben J3 und unter der Modul-Unterkante, nahe Modul-K3/Busleitung, frei für die Masseklemme. Wie V0.1. |
| R2 | 17.10 | 71.65 | 270° | Pull-up für S1 unter dem Modul, liegend, um 90° gedreht (in V0.1 ungedreht), Pad 2 unten zu S1. |
| R1 | 20.30 | 71.65 | 270° | LED-Vorwiderstand rechts neben R2, liegend, um 90° gedreht; rechts davon bleibt Platz für JP4 und den Druck an J6. |
| J6 | 37.51 | 78.75 | 90° | Einspeisung 5 V an der rechten Kante unter dem Modul, Leitereinführung von rechts (Front zur Kante, 1,0 mm innen wie J3). Getrennt von J3: andere Kante (J3 links), 20 mm Abstand der Höfe. Pin 1 (+) unten, Pin 2 (GND) oben; Druck „J6 5V EXT“ über „GND“ (Pin 2) und „+“ (Pin 1) links neben dem Körper. |
| D1 | 30.55 | 83.45 | 0° | Schottky-Diode unter J6, Anode (Pad 2) rechts nahe J6-1, Kathode (Pad 1, Ring und „K“) links zu JP4. |
| JP4 | 24.50 | 81.15 | 180° | Steckbrücke Einspeisung neben D1 und J6, außerhalb von XIAO und Modul, von oben erreichbar; Pin 2 (5V) oben zum Modul (Modul-K1-1 = J2-7), Pin 1 (5V_D1) unten zur Kathode von D1. Rechts der Stifte nur Druck bis zum Klemmenkörper von J6, links der niedrige R1: Platz für zwei Messklemmen. Getrennt von JP2/JP3. |
| S1 | 12.70 | 86.05 | 0° | Taster an der Unterkante (Bedienkante), weder USB- (rechts) noch Klemmenkante (links), nicht unter Kabeln. |
| JP3 | 9.30 | 86.05 | 0° | Steckbrücke für S1 links neben S1, Pin 1 auf Höhe von S1-1 (Knoten R2/S1), Pin 2 (D1) darunter. |
| LED1 | 29.00 | 89.84 | 0° | LED an der Unterkante (Bedienkante) rechts von S1, gut sichtbar, nicht unter Kabeln. |
| JP2 | 25.10 | 89.84 | 270° | Steckbrücke für LED1 links neben LED1, Pin 1 an der Kathode, Pin 2 (D0) links davon. |
| H1 | 4.00 | 4.00 | 0° | Ecke links oben. |
| H2 | 39.11 | 4.00 | 0° | Ecke rechts oben. |
| H3 | 4.00 | 88.55 | 0° | Ecke links unten, unter J3. |
| H4 | 39.11 | 88.55 | 0° | Ecke rechts unten, unter D1. |
| R3 | 33.50 | 26.11 | 90° | Schutzwiderstand D0–J5-1 (F10), liegend, um 90° gedreht, in der Reihe unter J5, in Pinreihenfolge von rechts (R3) nach links (R8) wie J5 und XIAO; Pad 1 unten zum XIAO, Pad 2 oben zu J5. |
| R4 | 30.30 | 26.11 | 90° | Schutzwiderstand D1–J5-2 (F10), liegend, um 90° gedreht, in der Reihe unter J5, in Pinreihenfolge von rechts (R3) nach links (R8) wie J5 und XIAO; Pad 1 unten zum XIAO, Pad 2 oben zu J5. |
| R5 | 27.10 | 26.11 | 90° | Schutzwiderstand D4–J5-3 (F10), liegend, um 90° gedreht, in der Reihe unter J5, in Pinreihenfolge von rechts (R3) nach links (R8) wie J5 und XIAO; Pad 1 unten zum XIAO, Pad 2 oben zu J5. |
| R6 | 23.90 | 26.11 | 90° | Schutzwiderstand D5–J5-4 (F10), liegend, um 90° gedreht, in der Reihe unter J5, in Pinreihenfolge von rechts (R3) nach links (R8) wie J5 und XIAO; Pad 1 unten zum XIAO, Pad 2 oben zu J5. |
| R7 | 20.70 | 26.11 | 90° | Schutzwiderstand D6–J5-5 (F10), liegend, um 90° gedreht, in der Reihe unter J5, in Pinreihenfolge von rechts (R3) nach links (R8) wie J5 und XIAO; Pad 1 unten zum XIAO, Pad 2 oben zu J5. |
| R8 | 17.50 | 26.11 | 90° | Schutzwiderstand D7–J5-6 (F10), liegend, um 90° gedreht, in der Reihe unter J5, in Pinreihenfolge von rechts (R3) nach links (R8) wie J5 und XIAO; Pad 1 unten zum XIAO, Pad 2 oben zu J5. |

## Abstand zur Platinenkante

Hof = Courtyard (F.CrtYd), Kupfer = äußerste Pad-Kante. Regel Kupfer–Kante ≥ 0.50 mm.

| Bezeichner | Hof links | Hof oben | Hof rechts | Hof unten | kleinster Hof-Abstand | kleinster Kupfer-Abstand | Kupfer ≥ Regel |
|---|---|---|---|---|---|---|---|
| J2 | 0.00 | 47.55 | 4.11 | 22.00 | 0.00 | 10.61 | ja |
| J1 | 18.11 | 27.25 | 1.45 | 46.50 | 1.45 | 5.53 | ja |
| J5 | 14.24 | 2.82 | 7.51 | 79.83 | 2.82 | 5.65 | ja |
| J4 | 0.77 | 28.81 | 38.80 | 47.50 | 0.77 | 1.69 | ja |
| J3 | 0.50 | 70.75 | 31.80 | 10.63 | 0.50 | 4.30 | ja |
| TP1 | 11.50 | 71.05 | 27.61 | 17.50 | 11.50 | 12.10 | ja |
| R2 | 15.60 | 70.60 | 24.51 | 9.69 | 9.69 | 9.94 | ja |
| R1 | 18.80 | 70.60 | 21.31 | 9.69 | 9.69 | 9.94 | ja |
| J6 | 31.80 | 70.62 | 0.50 | 10.76 | 0.50 | 4.30 | ja |
| D1 | 29.20 | 81.85 | 1.05 | 7.50 | 1.05 | 1.30 | ja |
| JP4 | 22.73 | 76.83 | 16.84 | 9.63 | 9.63 | 10.55 | ja |
| S1 | 11.20 | 84.55 | 22.41 | 0.50 | 0.50 | 1.00 | ja |
| JP3 | 7.53 | 84.28 | 32.04 | 2.18 | 2.18 | 3.11 | ja |
| LED1 | 27.85 | 87.63 | 10.42 | 0.50 | 0.50 | 1.81 | ja |
| JP2 | 20.78 | 88.07 | 16.24 | 0.94 | 0.94 | 1.86 | ja |
| H1 | 0.55 | 0.55 | 35.66 | 85.10 | 0.55 | – (kein Kupfer) | ja |
| H2 | 35.66 | 0.55 | 0.55 | 85.10 | 0.55 | – (kein Kupfer) | ja |
| H3 | 0.55 | 85.10 | 35.66 | 0.55 | 0.55 | – (kein Kupfer) | ja |
| H4 | 35.66 | 85.10 | 0.55 | 0.55 | 0.55 | – (kein Kupfer) | ja |
| R3 | 32.00 | 14.90 | 8.11 | 65.39 | 8.11 | 8.81 | ja |
| R4 | 28.80 | 14.90 | 11.31 | 65.39 | 11.31 | 12.01 | ja |
| R5 | 25.60 | 14.90 | 14.51 | 65.39 | 14.51 | 15.15 | ja |
| R6 | 22.40 | 14.90 | 17.71 | 65.39 | 14.90 | 15.15 | ja |
| R7 | 19.20 | 14.90 | 20.91 | 65.39 | 14.90 | 15.15 | ja |
| R8 | 16.00 | 14.90 | 24.11 | 65.39 | 14.90 | 15.15 | ja |

Ein Hof-Abstand 0,00 bedeutet: Hof liegt auf der Kante (J2 Klemmenseite und J3 so gewollt, Kabel werden dort eingeführt).

## Freiraum um H1–H4

Soll: kein fremder Hof und kein Pad näher als 2.89 mm an der Lochmitte. Das ist das Maximum aus Hülse DI 10MM, Sechskant SW 5 (Nr. 24), Mitte–Ecke 5,0/√3 = 2.89 mm, und Schraubenkopf M3 DIN 84, dk 5,5 mm, Radius 2.75 mm (Annahme, kein Datenblatt). Der eigene Hof von MountingHole_3.2mm_M3 hat Radius 3,45 mm, der DRC prüft dessen Überlappung.

| Loch | Mitte x | Mitte y | nächster fremder Hof | Abstand | Soll ≥ | erfüllt |
|---|---|---|---|---|---|---|
| H1 | 4.00 | 4.00 | J5 | 10.24 | 2.89 | ja |
| H2 | 39.11 | 4.00 | J5 | 3.51 | 2.89 | ja |
| H3 | 4.00 | 88.55 | JP3 | 3.53 | 2.89 | ja |
| H4 | 39.11 | 88.55 | D1 | 3.50 | 2.89 | ja |

## SPI zwischen J1 und J2

Luftlinie Pad zu Pad (noch keine Leiterbahn).

| Netz | J1-Pad (XIAO) | J2-Pad (Modul) | Δx | Länge | kreuzt andere SPI-Luftlinie |
|---|---|---|---|---|---|
| SCK | J1-9 (24.03, 44.27) | J2-3 (24.03, 49.55) | 0.00 | 5.28 | nein |
| MISO | J1-10 (26.57, 44.27) | J2-4 (26.57, 49.55) | 0.00 | 5.28 | nein |
| MOSI | J1-11 (29.11, 44.27) | J2-5 (29.11, 49.55) | 0.00 | 5.28 | nein |
| nCS | J1-4 (29.11, 29.03) | J2-6 (31.65, 49.55) | 2.54 | 20.68 | nein |

Kreuzungen unter den SPI-Luftlinien: 0. SCK, MISO und MOSI laufen senkrecht und parallel (Δx = 0), nCS kommt aus der oberen XIAO-Reihe rechts an den drei vorbei. Zum Vergleich: Stünde das Modul um 180° gedreht (Klemme rechts, K2 unten), läge Modul-K1 zum XIAO hin und SPI müsste um das Modul herum. Die Luftlinien J1-14 (5V) und J1-13 (GND) zu J2-1/J2-2 kreuzen SPI (5V/MISO, 5V/MOSI, 5V/SCK, 5V/nCS, GND/MISO, GND/MOSI, GND/SCK, GND/nCS). Das ist beim Routing über die Unterseite oder über Modul-K1 (J2-7/J2-8) zu lösen.

## Bestückungsdruck

Alle sichtbaren Elemente auf F.Silkscreen (Platine und Footprints). Kein Platzhalter für eine Fertigernummer.

| Größe | Soll | kleinster Wert | erfüllt |
|---|---|---|---|
| Linienbreite | ≥ 0.15 | 0.15 | ja |
| Schrifthöhe | ≥ 1.00 | 1.00 | ja |
| Strichstärke | ≥ 0.15 | 0.15 | ja |

Inhalt: Feld „KNOTEN“; Pinnamen an J1 (D-Nummer und GPIO als „IOn“, Legende „J1: IOn = GPIOn“), J2 (Modulnamen, Reihen K2/K1), J4, J5; J3 „GND“; J6 „J6 5V EXT“, „GND“, „+“; „JP2 LED“, „JP3 S1“, „JP4 5V EXT“; Steckrichtung J1 (Umriss, „USB“, Pin-1-Dreieck) und J2 (Modulumriss, Klemme mit CANH/CANL, Pin-1-Dreieck an K2); LED1 „K“/„A“ und Abflachung; D1 Kathodenring und „K“; Bezeichner aller übrigen Bauteile außer H1–H4; Version und Datum.

## V0.2: Mechanik (Anforderungen, Mechanik V0.2)

Soll von Hand aus `doku/Anforderungen.md`. Wo die Anforderungen keine Zahl nennen („an einer Kante“, „neben“, „getrennt“), steht ein Kriterium von Claude; es ist kein Beleg und dient nur dazu, die Lage nachprüfbar zu machen. Abstände zwischen Höfen als kürzester Abstand der Rechtecke.

| Prüfpunkt | Soll | Ist | erfüllt | Quelle |
|---|---|---|---|---|
| J5 an einer Kante (Hof zur nächsten Kante) | ≤ 3.0 mm | 2.82 mm (oben) | ja | Mechanik V0.2; Kriterium Claude |
| J5 Längsseite parallel zu dieser Kante | ja | ja | ja | Mechanik V0.2 (Kabel geht frei ab) |
| zwischen J5 und Kante kein Bauteil | keins | keins | ja | Mechanik V0.2 |
| J6 Leitereinführung zur Kante (Front zur Kante) | ≤ 1.5 mm | 1.00 mm, Front rechts | ja | Mechanik V0.2, F12; Kriterium Claude |
| J6 an anderer Kante als J3 | ≠ links | rechts | ja | Mechanik V0.2 („getrennt von J3, nicht zu verwechseln“) |
| Abstand Hof J6 zu Hof J3 | ≥ 3.0 mm | 20.49 mm | ja | Mechanik V0.2; Kriterium Claude |
| Abstand Hof D1 zu Hof J6 | ≤ 3.0 mm | 0.06 mm | ja | Mechanik V0.2 („D1 sitzt neben J6“); Kriterium Claude |
| Abstand Hof JP4 zu Hof D1 | ≤ 3.0 mm | 2.93 mm | ja | Mechanik V0.2 („JP4 sitzt bei D1“); Kriterium Claude |
| Abstand Hof JP4 zu Hof J6 | ≤ 6.0 mm | 5.53 mm | ja | Mechanik V0.2 („JP4 sitzt bei J6“); Kriterium Claude |
| Abstand Hof JP2 zu Hof LED1 | ≤ 3.0 mm | 0.98 mm | ja | Mechanik V0.2 („JP2 sitzt bei LED1“); Kriterium Claude |
| Abstand Hof JP3 zu Hof S1 | ≤ 3.0 mm | 0.13 mm | ja | Mechanik V0.2 („JP3 sitzt bei S1“); Kriterium Claude |
| Abstand Hof JP4 zu Hof JP2 | ≥ 3.0 mm | 5.15 mm | ja | Mechanik V0.2 („JP4 getrennt von JP2 und JP3“); Kriterium Claude |
| Abstand Hof JP4 zu Hof JP3 | ≥ 3.0 mm | 11.74 mm | ja | Mechanik V0.2 („JP4 getrennt von JP2 und JP3“); Kriterium Claude |
| JP4 außerhalb von J1 (erreichbar mit gestecktem XIAO) | ja | ja | ja | Mechanik V0.2 |
| JP4 außerhalb von J2 (erreichbar mit gestecktem Modul) | ja | ja | ja | Mechanik V0.2 |
| R3 bis R8 in Pinreihenfolge von J5 | R3 → R8 wie J5-1 → J5-6 (nach links) | 33.5 30.3 27.1 23.9 20.7 17.5 | ja | Mechanik V0.2, F10 |
| R3 bis R8 bei J5 (größter Hofabstand zu J5) | ≤ 3.0 mm | 2.18 mm | ja | Mechanik V0.2; Kriterium Claude |
| kein Bauteil unter XIAO (J1) oder Modul (J2) | keins | keins | ja | Mechanik |
| zwischen J1 (USB) und rechter Kante kein Bauteil | keins | keins | ja | Mechanik (USB-Kante) |
| zwischen J2 (Modul-K3) und linker Kante kein Bauteil | keins (Hof bei 0.00 mm) | keins | ja | Mechanik (Modul-K3) |
| LED1 an der Bedienkante (Hof zur Unterkante) | ≤ 3.0 mm | 0.50 mm | ja | Mechanik |
| S1 an der Bedienkante (Hof zur Unterkante) | ≤ 3.0 mm | 0.50 mm | ja | Mechanik |
| Leitungsweg J6-1 → D1 → JP4 → J2-1, zurück J2-2 → J6-2 (Summe |Δx| + |Δy|) | ≤ 120 mm | 91.0 mm | ja | S8 (Rechenwert 120 mm), Auftrag 17.11.2026 Punkt 34a |
| Platz an JP4-1 für Messklemmen | fremder Hof ≥ 2.5 mm, hohes Bauteil ≥ 5.0 mm | 2.70 mm, 5.10 mm | ja | Auftrag 17.11.2026 Punkt 34b (Wunsch); Kriterium Claude |
| Platz an JP4-2 für Messklemmen | fremder Hof ≥ 2.5 mm, hohes Bauteil ≥ 5.0 mm | 2.70 mm, 7.05 mm | ja | Auftrag 17.11.2026 Punkt 34b (Wunsch); Kriterium Claude |

## V0.2: Leitungsweg J6 bis CAN-Modul (Punkt 34a)

Abschätzung aus der Platzierung, noch ohne Leiterbahn: je Strecke |Δx| + |Δy| von Padmitte zu Padmitte. Weg: J6-1 → D1-2 (Anode), D1-1 (Kathode) → JP4-1, JP4-2 → J2-1 (Modul-K2-1, VCC), zurück über GND J2-2 → J6-2. Grenze: Rechenwert 120 mm hin und zurück aus S8; darüber wäre nach Punkt 34a anzuhalten.

| Strecke | Δx | Δy | Summe |
|---|---|---|---|
| J6-1 → D1-2 | 3.20 | 4.70 | 7.90 |
| D1-1 → JP4-1 | 6.05 | 2.30 | 8.35 |
| JP4-2 → J2-1 | 5.55 | 29.06 | 34.61 |
| J2-2 → J6-2 | 16.02 | 24.12 | 40.14 |
| **zusammen** | | | **91.0** |

Zum Vergleich von JP4-2 aus (|Δx| + |Δy|): J1-14 (5V-Pin des XIAO) 46.6 mm, J2-7 (Modul-K1-1 (VCC)) 15.6 mm, J2-1 (Modul-K2-1 (VCC)) 34.6 mm. Modul-K1-1 und Modul-K2-1 sind auf dem Modul verbunden (S3); welchen der beiden Anschlüsse die Leiterbahn zuerst erreicht, entscheidet Stufe 4.

## V0.2: Platz an JP4 für zwei Messklemmen (Punkt 34b)

Wunsch des Nutzers, keine Festlegung. Abstand von der Stiftmitte zum nächsten fremden Hof und zum nächsten Hof eines hohen Bauteils (J1, J2, J3, J4, J5, J6, S1, TP1). Kriterium (Claude): ≥ 2.5 mm bzw. ≥ 5.0 mm.

| Stift | nächster fremder Hof | nächstes hohes Bauteil | erfüllt |
|---|---|---|---|
| JP4-1 | 2.70 mm (R1) | 5.10 mm (S1) | ja |
| JP4-2 | 2.70 mm (R1) | 7.05 mm (S1) | ja |

## V0.2: Bedienung S1 zwischen JP3 und JP2 (Befund)

Befund (Nutzer, 17.11.2026, Punkt 39): S1 sitzt zwischen JP3 (links) und JP2 (rechts). Mit gesteckten Brücken stehen beide Stiftleisten deutlich höher als der Taster. Abstand von der Stiftmitte zum Körper von S1 (Umriss auf F.Fab, 6.00 × 6.00 mm) und zum Hof von S1:

| Stift | zum Körper S1 (mm) | zum Hof S1 (mm) |
|---|---|---|
| JP3-1 | 3.65 | 1.90 |
| JP3-2 | 3.65 | 1.90 |
| JP2-1 | 6.15 | 4.40 |
| JP2-2 | 3.61 | 1.86 |

Höhen über der Platine aus den Datenblättern:

| Bauteil | Höhe |
|---|---|
| S1, Omron B3F-1002 | 4,3 mm (Nr. 10 S. 1, B3F-1002 „Height 4.3 mm“; S. 4 Maßbild 4,3 ±0,2) |
| Stiftleiste MPE 087-1-002 ohne Brücke | 7,7 bis 8,0 mm: Isolierkörper L = 2,50 mm plus Stift B = 5,20 bzw. 5,50 mm (Nr. 19, Tabelle, Ausführungen A = 10,20 und 11,30 mm; welche der Nutzer hat, ist nicht bekannt) |
| Stiftleiste mit Kurzschlussbrücke MPE 149 | 8,5 bis 8,9 mm: L = 2,50 mm plus Brücke 6,00 mm (offen) bzw. 6,40 mm (geschlossen) (Nr. 35); Annahme (Claude): die Brücke sitzt auf dem Isolierkörper auf. Schätzung des Nutzers: etwa 8,5 mm |

Entscheidung (Nutzer, 17.11.2026): Die Lage bleibt. Keine Prüfgrenze, der Abschnitt hält nur den Befund fest (Anforderungen, Mechanik).

## V0.2: Bestückungsdruck

Texte aus dem Abschnitt „Bestückungsdruck“ der Anforderungen und Pinnamen von J5 (F9; die freien Pins 7 und 8 als „NC“). Die Nase von J5 zeigt der Footprint als Aussparung in der Körperlinie, Pin 1 sein Dreieck (LIBPRUEFUNG.md). Den Kathodenring und „K“ von D1 trägt der Footprint.

| Prüfpunkt | Soll | Ist | erfüllt |
|---|---|---|---|
| „JP2 LED“ an JP2 | Text ≤ 3.0 mm vom Hof | 1.48 mm vom Hof JP2 | ja |
| „JP3 S1“ an JP3 | Text ≤ 3.0 mm vom Hof | 0.93 mm vom Hof JP3 | ja |
| „JP4 5V EXT“ an JP4 | Text ≤ 3.0 mm vom Hof | 1.25 mm vom Hof JP4 | ja |
| „5V EXT“ an J6 | Text ≤ 3.0 mm vom Hof | 0.00 mm vom Hof J6 | ja |
| „+“ an J6-1 | Text ≤ 3.0 mm vom Hof, nächstes Pad 1 | 0.30 mm vom Hof J6, nächstes Pad 1 | ja |
| „GND“ an J6-2 | Text ≤ 3.0 mm vom Hof, nächstes Pad 2 | 0.00 mm vom Hof J6, nächstes Pad 2 | ja |
| „K“ an LED1-1 | Text ≤ 3.0 mm vom Hof, nächstes Pad 1 | 0.50 mm vom Hof LED1, nächstes Pad 1 | ja |
| „A“ an LED1-2 | Text ≤ 3.0 mm vom Hof, nächstes Pad 2 | 0.50 mm vom Hof LED1, nächstes Pad 2 | ja |
| „V0.2  2026-11-17“ | vorhanden | ja | ja |
| J5-1 „D0“ | über der Spalte, oberhalb des Körpers | ja | ja |
| J5-2 „D1“ | über der Spalte, unterhalb des Körpers | ja | ja |
| J5-3 „D4“ | über der Spalte, oberhalb des Körpers | ja | ja |
| J5-4 „D5“ | über der Spalte, unterhalb des Körpers | ja | ja |
| J5-5 „D6“ | über der Spalte, oberhalb des Körpers | ja | ja |
| J5-6 „D7“ | über der Spalte, unterhalb des Körpers | ja | ja |
| J5-7 „NC“ | über der Spalte, oberhalb des Körpers | ja | ja |
| J5-8 „NC“ | über der Spalte, unterhalb des Körpers | ja | ja |
| J5-9 „GND“ | über der Spalte, oberhalb des Körpers | ja | ja |
| J5-10 „3V3“ | über der Spalte, unterhalb des Körpers | ja | ja |
| Bezeichner R1 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner R2 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner R3 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner R4 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner R5 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner R6 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner R7 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner R8 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner D1 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner S1 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner LED1 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner J1 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner J2 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner J3 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner J4 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner J5 | sichtbar auf F.Silkscreen | ja | ja |
| Bezeichner TP1 | sichtbar auf F.Silkscreen | ja | ja |

## DRC (kicad-cli 10.0.8, --schematic-parity --severity-all)

| Prüfung | Anzahl |
|---|---|
| Hof-Überlappungen (courtyards_overlap) | 0 |
| Kantenabstand (copper_edge_clearance, silk_edge_clearance) | 0 |
| alle Verstöße zusammen | 0 |
| Abweichungen Schaltplan–Platine | 0 |
| ausgeblendete Prüfungen | 0 |
| unverbundene Verbindungen (in Stufe 3 erwartet, kein Routing) | 47 |

## Festlegungen

- Fertiger JLCPCB, nur unbestückte Leiterplatte; Regeln nach der Tabelle im Anforderungsdokument (Abschnitt „Fertigung“), Grenzwerte aus Nr. 27; unsere Werte gelten, wo sie strenger sind (Nutzer, 14.11.2026).
- Unbeschichtetes Loch zu Kupfer mindestens 0,3 mm; Bestückungsdruck Linie und Strich mindestens 0,15 mm, Schrifthöhe mindestens 1,0 mm; kein Platzhalter für die JLCPCB-Auftragsnummer (Nutzer, 14.11.2026).
- Footprints außer J1/J2 sind Kopien aus KiCad 10.0.8, nur die Silk-Linien auf 0,15 mm verbreitert, in drei Projektbibliotheken (Ordner CAN_Lernpruefstand.pretty, Connector_CAN_Lernpruefstand.pretty, TerminalBlock_CAN_Lernpruefstand.pretty), Nachweis in LIBPRUEFUNG.md (Nutzer, 14.11.2026).
- USB: Die rechte Platinenkante liegt 3,5 mm hinter der XIAO-Kante, die USB-Buchse endet 1,95 mm vor der Platinenkante; der Footprint J1 bleibt unverändert (Nutzer, 14.11.2026).
- J3 ist Phoenix Contact MKDS 1,5/ 2-5,08, 1715721; Bohrplan gegen Nr. 28 geprüft (BAUTEILPRUEFUNG.md). J6 gleiche Bauart (F12).
- TP1 ist Keystone 5011, Bezug über DigiKey oder Farnell (Nutzer, 14.11.2026); Lochdurchmesser gegen Nr. 29 geprüft.
- Abstand XIAO-Umriss zu Modulumriss 2,5 mm; D8/D9/D10 senkrecht über SCK/SDO/SDI (Nutzer, 14.11.2026).
- Netzklasse „Versorgung“ (0,5 mm) für 5V, 3V3, GND, 5V_EXT und 5V_D1 legt gen_lib.py schon bei der Projektanlage an; die Netzliste ist damit unabhängig von der Build-Reihenfolge (NETZLISTE_REIHENFOLGE.md).
- V0.2 (Anforderungen, Mechanik V0.2, Nutzer 15.11.2026): J5 an einer Kante, Flachbandkabel frei; J6 an einer Kante, Leitereinführung zur Kante, getrennt von J3; D1 neben J6; J6 und D1 nah am 5V-Pin des XIAO und an VCC des Moduls; JP4 bei D1 und J6, erreichbar mit gestecktem XIAO und Modul, getrennt von JP2 und JP3 (17.11.2026); JP2 bei LED1, JP3 bei S1; R3 bis R8 bei J5 in Pinreihenfolge; Bestückungsdruck V0.2 und festes Datum.
- Pinzuordnung JP2, JP3 (Pin 2 am XIAO) und R3 bis R8 (Pin 1 am XIAO-Pin) wie in der Bauteilliste (Nutzer, 17.11.2026).

## Annahmen

1. Regelwerte ohne Bestätigung: Bohrung mindestens 0,3 mm, Loch zu Loch 0,5 mm. Leiterbahn und Abstand 0,25 mm, Versorgung 0,5 mm, Restring 0,25 mm und Kupfer zur Kante 0,5 mm hat der Nutzer in Stufe 4 festgelegt (14.11.2026), FR4 1,6 mm in Stufe 5.
2. Schraube M3 x 6 an H1–H4 ist DIN 84 mit Kopfdurchmesser 5,5 mm (Stückliste der früheren Rev. B: „SP M3X6, DIN 84“, kein Datenblatt). Maßgeblich für den Freiraum ist ohnehin die Hülsenecke 2,89 mm (Nr. 24).
3. USB-C-Stecker frei steckbar trotz 1,95 mm Platine vor der Buchse: Der XIAO sitzt wie das Modul etwa 11 mm über der Platine (Buchsenleiste 8,5 mm + Isolierkörper der XIAO-Stiftleiste, angenommen 2,5 mm); der Steckerkörper liegt damit deutlich über der Platinenoberfläche, vor der Buchse sitzt kein Bauteil.
4. Pinnamen J1 als „Dn IOm“ mit Legende „J1: IOn = GPIOn“; Schrift 1,0 mm hoch, 0,8 mm breit, damit beide Reihen zwischen die Stiftleisten passen.
5. Pinnamen von J1 und J2 liegen im Umriss von XIAO bzw. Modul; bei gestecktem XIAO/Modul sind sie verdeckt.
6. Zusätzlicher Bestückungsdruck: „GND“ an J3, Reihenkennung „K2“/„K1“ an J2, „K“/„A“ an LED1. Bezeichner von H1–H4 ausgeblendet (kein Bestückungsteil). Version „V0.2“, Datum 2026-11-17 (Datum des Schaltplans V0.2).
7. „TP1 in der Nähe von Modul-K3“ ist wie in V0.1 als „neben J3, unter der Modul-Unterkante“ umgesetzt.
8. R1 und R2 sind frei platziert (keine Vorgabe), liegend, um 90° gedreht, nebeneinander unter dem Modul.
9. Via-Maße der Netzklassen 0,9/0,4 mm (Restring 0,25 mm), in Stufe 4 vom Nutzer festgelegt (14.11.2026); die Netzklassen legt gen_lib.py vollständig an.
10. Höfe von J2 und J3 liegen auf bzw. 0,5 mm an der linken Kante: gewollt, dort werden die Leitungen eingeführt.
11. Das 1:1-PDF enthält zusätzlich zu Umriss, Bestückungsdruck und Höfen die Pads mit Bohrungen (F.Cu), damit XIAO, Modul und Wannenstecker zur Passprobe aufgelegt werden können.
12. V0.2: Pinnamen von J5 über (ungerade Reihe) und unter (gerade Reihe) dem Körper, 1,0 mm hoch, 0,7 mm breit; J5-7 und J5-8 als „NC“. Pin 1 zeigt das Dreieck des Footprints, die Nase die Aussparung in der Körperlinie (Footprint aus KiCad 10.0.8, Kodierschlitz auf der Seite der ungeraden Pins, geprüft in LIBPRUEFUNG.md).
13. V0.2: Bezeichner von JP2, JP3, JP4 und J6 als Text „JP2 LED“, „JP3 S1“, „JP4 5V EXT“ und „J6 5V EXT“; das Referenzfeld des Footprints ist dafür ausgeblendet. Bezeichner von R1 bis R8 und D1 im Körperumriss.
14. V0.2: Platz für Messklemmen an JP4 (Nutzer, 17.11.2026, Wunsch). Kriterium von Claude, kein Beleg: von jedem Stift mindestens 2,5 mm bis zum nächsten fremden Hof, mindestens 5 mm bis zu einem hohen Bauteil (J6, J3, Modul, XIAO, S1).

## Offen

- Passprobe: fertige Platine 1:1 ausdrucken, Linie nachmessen, XIAO, Modul und Wannenstecker auflegen (Abnahme). Aus den Dateien nicht ersetzbar.
- TP1-Bezug: DigiKey 36-5011-ND laut Abruf-Agent vom 14.11.2026 lieferbar, Angaben nicht wörtlich gegengelesen; Farnell war nicht erreichbar. Vor der Bestellung im Warenkorb prüfen.
- Unterlegscheibe M3 1,0 mm (Hülse unter dem Modul) ohne belegte Bezugsquelle; Isolierkörperhöhe der Modul-Stiftleiste ungemessen.
- Leiterbahnlänge J6 bis Modul-VCC und Spannungsfall (S8): in Stufe 4 mit dem gerouteten Weg nachgerechnet (reports/ROUTING.md). Die Sperrflächen-Sollwerte in scripts/soll/sperrflaechen_soll.csv sind seit Stufe 4 (20.11.2026) für V0.2 abgeschrieben.

## Unterlagen

Alle Pfade relativ zum Projektwurzelverzeichnis.

| Datei | Inhalt |
|---|---|
| `knoten/reports/PLATZIERUNG.md` | dieser Bericht |
| `knoten/reports/CAN_Lernpruefstand_Platzierung_1zu1.pdf` | Ausdruck 1:1 (A4 quer, Umriss, Bestückungsdruck, Höfe, Pads, 50-mm-Linie); mit „Tatsächliche Größe“ drucken |
| `knoten/reports/drc.txt`, `drc.json` | DRC von kicad-cli |
| `knoten/reports/BAUTEILPRUEFUNG.md` | J3 und TP1 gegen Datenblatt |
| `knoten/reports/LIBPRUEFUNG.md` | J1/J2 und Kopien der Standard-Footprints |
| `knoten/reports/NETZLISTE_VERGLEICH.md` | Netzliste V0.2 gegen V0.1 |
| `knoten/reports/platzierung.json` | Lage, Begründung, Regeln (aus gen_pcb.py) |
| `knoten/CAN_Lernpruefstand.kicad_pcb` | Platine (erzeugt, nicht von Hand ändern) |
| `doku/Anforderungen.md` | Regeltabelle JLCPCB (Abschnitt „Fertigung“), Bauteilliste, Mechanik V0.2 |

