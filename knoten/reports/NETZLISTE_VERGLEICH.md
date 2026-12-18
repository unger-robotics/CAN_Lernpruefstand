# Netzliste: Vergleich V0.2 mit V0.1

Von Hand geschrieben (Stufe 2 V0.2, 17.11.2026). Verglichen: `reports/netlist.net` V0.2 (aus `build_schaltplan.sh`; die Prüfsumme ändert sich mit dem Exportdatum bei jedem Lauf) mit der Netzliste V0.1 im Commit `0a927f8` (`knoten/reports/netlist.net`, Stand nach Stufe 5 von V0.1). Ausgewertet Bauteil für Bauteil (Wert, Footprint, Symbol, alle Felder) und Pin für Pin (Netz, Pinname, Pintyp, Netzklasse). Erwartet sind nur die Unterschiede aus dem Auftrag (`doku/Auftrag-Knotenplatine-aendern.md`, Stufe 2), dazu nach `doku/Anforderungen.md` JP4 und das Netz 5V_D1 (F12, Entscheidung Nutzer 15.11.2026, eingearbeitet 17.11.2026).

**Ergebnis: Jeder Unterschied ist erwartet.** Die 14 Bauteile von V0.1 sind bis auf J5 unverändert (Wert, Footprint, Symbol, Felder). Die Netze SCK, MOSI, MISO, nCS, INT, R1–LED1 und die drei offenen Pins von J2 sind unverändert. Netzklassen der alten Netze unverändert.

## Bauteile

| Bezeichner | V0.1 | V0.2 | erwartet |
|---|---|---|---|
| J5 | `Connector:Conn_01x06_Socket`, `PinSocket_1x06_P2.54mm_Vertical`, MPE 094-1-006 | `Connector_Generic:Conn_02x05_Odd_Even`, `IDC-Header_2x05_P2.54mm_Vertical`, Wannenstecker 2x5; Felder Beschreibung, Hersteller (offen), MPN, Bezug neu | ja, F9 |
| R3 bis R8 | – | `Device:R`, 330, wie R1, R2 | ja, F10 |
| JP2, JP3 | – | `Connector:Conn_01x02_Pin`, `PinHeader_1x02_P2.54mm_Vertical` | ja, F11 |
| JP4 | – | wie JP2, JP3 | ja, F12 (nach Anforderungen) |
| J6 | – | `Connector:Screw_Terminal_01x02`, wie J3 | ja, F12 |
| D1 | – | `Diode:1N5817`, `D_DO-41_SOD81_P10.16mm_Horizontal` | ja, F12; 1N5817 nach Anforderungen statt 1N5819 aus dem Auftrag |

Zusammen 25 Bauteile (V0.1: 14). In `libparts` entfällt `Conn_01x06_Socket`, neu sind `Conn_02x05_Odd_Even`, `Conn_01x02_Pin` und `1N5817` (10 → 12 Einträge; V0.1 im Commit `0a927f8` nachgezählt, berichtigt am 17.11.2026).

## Geänderte Netze

| Netz | V0.1 | V0.2 | erwartet |
|---|---|---|---|
| LED (D0) | J1-1, LED1-1 | J1-1, JP2-2, R3-1 | ja: D0 zusätzlich an R3 und JP2, LED1-Kathode nicht mehr direkt an D0 |
| TASTER (D1) | J1-2, R2-2, S1-1 | J1-2, JP3-2, R4-1 | ja: D1 zusätzlich an R4 und JP3, Knoten R2/S1 nicht mehr direkt an D1 |
| D4 | J1-5, J5-3 | J1-5, R5-1 | ja: D4 über R5 an J5 |
| D5 | J1-6, J5-4 | J1-6, R6-1 | ja: über R6 |
| D6 | J1-7, J5-5 | J1-7, R7-1 | ja: über R7 |
| D7 | J1-8, J5-6 | J1-8, R8-1 | ja: über R8 |
| 3V3 | … J5-1 | … J5-10 (sonst gleich) | ja: neue Belegung von J5 |
| GND | … J5-2 | … J5-9, J6-2 (sonst gleich) | ja: J5 neu belegt, J6-2 an GND |
| 5V | J1-14, J2-1, J2-7 | dazu JP4-2 | ja: nach Anforderungen über JP4, nicht direkt an der Kathode von D1 |

## Neue Netze

| Netz | Pins (Pinname) | Klasse | erwartet |
|---|---|---|---|
| 5V_EXT | J6-1 (Pin_1), D1-2 (A) | Versorgung | ja, F12 |
| 5V_D1 | D1-1 (K), JP4-1 (Pin_1) | Versorgung | ja, F12 nach Anforderungen (im Auftrag: Kathode direkt an 5V) |
| LED_K | LED1-1 (K), JP2-1 (Pin_1) | Default | ja, F11 |
| TASTER_S1 | R2-2, S1-1 (1), JP3-1 (Pin_1) | Default | ja, F11 |
| J5_D0, J5_D1, J5_D4 bis J5_D7 | je R3-2 bis R8-2 und J5-1 bis J5-6 (Pin_1 bis Pin_6) | Default | ja, F9, F10: neue Netze zwischen R3 bis R8 und J5 |
| unconnected-(J5-Pin_7-Pad7), unconnected-(J5-Pin_8-Pad8) | J5-7, J5-8 mit Kennzeichen „Nicht verbunden“ | Default | ja, F9 |

Die Netze LED_K, TASTER_S1 und J5_D0 bis J5_D7 haben in den Anforderungen keinen Namen. Die Namen stammen aus `gen_schematic.py`. `check_schaltplan.py` prüft diese Netze nur über ihre Pins (Soll-Netze mit `*`).

## Kopf der Netzliste

Geändert: Exportdatum, Titel („… Knotenplatine V0.2“), Revision `V0.2` statt „Entwurf“, Datum im Schriftfeld 2026-11-17 statt 2026-11-14 (fest im Generator), Kommentare 1 bis 3 (Quelle `doku/Anforderungen.md`, Pfad `knoten/scripts/`, vier Knoten nach A1, A5). Der absolute Pfad in `(source …)` ist gleich.

## Stand V0.1 (14.11.2026)

Vergleich `reports/netlist.net` (aktuell, nach Stufe 3) mit der Netzliste im Commit `ee8f129` (Schaltplan freigegeben).

**Ohne Exportdatum, Footprint und Netzklasse sind beide Netzlisten strukturell identisch: ja.** Netze, Knoten, Pinnamen, Werte, Felder und Symbole sind unverändert.

### Unterschied 1: Footprint (Umstellung auf Projektkopien mit 0,15 mm Bestückungsdruck, Nutzer 14.11.2026)

Je Bauteil zwei Zeilen: `(footprint …)` und das Feld `Footprint`. J1 und J2 sind unverändert.

| Bezeichner | Footprint vorher | Footprint jetzt |
|---|---|---|
| H1 | `MountingHole:MountingHole_3.2mm_M3` | `CAN_Lernpruefstand:MountingHole_3.2mm_M3` |
| H2 | `MountingHole:MountingHole_3.2mm_M3` | `CAN_Lernpruefstand:MountingHole_3.2mm_M3` |
| H3 | `MountingHole:MountingHole_3.2mm_M3` | `CAN_Lernpruefstand:MountingHole_3.2mm_M3` |
| H4 | `MountingHole:MountingHole_3.2mm_M3` | `CAN_Lernpruefstand:MountingHole_3.2mm_M3` |
| J3 | `TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal` | `TerminalBlock_CAN_Lernpruefstand:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal` |
| J4 | `Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical` | `Connector_CAN_Lernpruefstand:PinHeader_1x06_P2.54mm_Vertical` |
| J5 | `Connector_PinSocket_2.54mm:PinSocket_1x06_P2.54mm_Vertical` | `Connector_CAN_Lernpruefstand:PinSocket_1x06_P2.54mm_Vertical` |
| LED1 | `LED_THT:LED_D3.0mm` | `CAN_Lernpruefstand:LED_D3.0mm` |
| R1 | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` |
| R2 | `Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` |
| S1 | `Button_Switch_THT:SW_PUSH_6mm` | `CAN_Lernpruefstand:SW_PUSH_6mm` |
| TP1 | `TestPoint:TestPoint_Keystone_5010-5014_Multipurpose` | `CAN_Lernpruefstand:TestPoint_Keystone_5010-5014_Multipurpose` |

### Unterschied 2: Netzklasse (Regeln aus Stufe 3)

`gen_pcb.py` legt in `CAN_Lernpruefstand.kicad_pro` die Netzklasse „Versorgung“ (Leiterbahn 0,5 mm) für 5V, 3V3 und GND an. Der Netzlisten-Export von kicad-cli übernimmt die Klasse aus der Projektdatei. Der Schaltplan selbst ist dafür nicht geändert.

| Netz | Klasse vorher | Klasse jetzt |
|---|---|---|
| 3V3 | Default | Versorgung |
| 5V | Default | Versorgung |
| GND | Default | Versorgung |

Dazu ändert sich das Exportdatum im Kopf. Weitere Unterschiede gibt es nicht.

### Ursache des Netzklassen-Unterschieds (Gegenversuch 14.11.2026)

- KiCad legt Netzklassen nicht im Schaltplan ab, sondern in der Projektdatei `CAN_Lernpruefstand.kicad_pro` (`net_settings.netclass_patterns`). `kicad-cli sch export netlist` liest diese Datei mit und schreibt je Netz `(class …)`.
- Im Commit `ee8f129` enthielt die Projektdatei nur `meta` und `erc`, also hatten alle Netze die Klasse `Default`.
- `gen_pcb.py` (Stufe 3) schreibt die Platinenregeln in dieselbe Datei, darunter die Muster 5V, 3V3, GND → Netzklasse `Versorgung` (Leiterbahn 0,5 mm). Der folgende Lauf von `build_schaltplan.sh` exportierte die Netzliste mit dieser Klasse.
- Gegenversuch in einer Kopie: gleicher Schaltplan, Muster aus der Projektdatei entfernt → 5V, 3V3, GND wieder `Default`. Mit Muster → `Versorgung`.
- Elektrisch ändert sich nichts. Folge: Die Netzliste hängt von der Reihenfolge der Builds ab. Auf einem frischen Stand liefert `build_schaltplan.sh` vor dem ersten `build_platine.sh` `Default`, danach `Versorgung`. Umgesetzt am 14.11.2026 (Nutzer): `gen_lib.py` legt die Netzklassen bei der Projektanlage vollständig an. Nachweis, dass `build_schaltplan.sh` vor und nach `build_platine.sh` dieselbe Netzliste liefert: `reports/NETZLISTE_REIHENFOLGE.md`.
