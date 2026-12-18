# Schaltplanprüfung Knotenplatine CAN-Lernprüfstand

Erzeugt von `knoten/scripts/check_schaltplan.py`. Ist = Netzliste von kicad-cli 10.0.8 (`reports/netlist.net`). Soll = von Hand aus `doku/Anforderungen.md` abgeschrieben (`scripts/soll/verbindungen_soll.csv`, `scripts/soll/bauteile_soll.csv`), nicht aus dem Generator abgeleitet.

**Ergebnis: BESTANDEN** – 0 Abweichungen.

## ERC

kicad-cli `sch erc --severity-all`: 0 Meldungen, ausgeblendete Prüfungen: keine. Ergebnis: ja.

## Netze

Pinangabe als Bezeichner-Pinnummer (Pinname im Symbol).

| Netz | Soll | Ist | stimmt |
|---|---|---|---|
| 5V | J1-14 (5V), J2-1 (VCC), J2-7 (VCC), JP4-2 (Pin_2) | J1-14 (5V), J2-1 (VCC), J2-7 (VCC), JP4-2 (Pin_2) | ja |
| GND | J1-13 (GND), J2-2 (GND), J2-8 (GND), J3-1 (Pin_1), J3-2 (Pin_2), J4-1 (Pin_1), J5-9 (Pin_9), J6-2 (Pin_2), S1-2 (2), TP1-1 (1) | J1-13 (GND), J2-2 (GND), J2-8 (GND), J3-1 (Pin_1), J3-2 (Pin_2), J4-1 (Pin_1), J5-9 (Pin_9), J6-2 (Pin_2), S1-2 (2), TP1-1 (1) | ja |
| 3V3 | J1-12 (3V3), J5-10 (Pin_10), R1-1, R2-1 | J1-12 (3V3), J5-10 (Pin_10), R1-1, R2-1 | ja |
| SCK | J1-9 (D8), J2-3 (SCK), J4-2 (Pin_2) | J1-9 (D8), J2-3 (SCK), J4-2 (Pin_2) | ja |
| MOSI | J1-11 (D10), J2-5 (SDI), J4-3 (Pin_3) | J1-11 (D10), J2-5 (SDI), J4-3 (Pin_3) | ja |
| MISO | J1-10 (D9), J2-4 (SDO), J4-4 (Pin_4) | J1-10 (D9), J2-4 (SDO), J4-4 (Pin_4) | ja |
| nCS | J1-4 (D3), J2-6 (NCS), J4-5 (Pin_5) | J1-4 (D3), J2-6 (NCS), J4-5 (Pin_5) | ja |
| INT | J1-3 (D2), J2-11 (INT), J4-6 (Pin_6) | J1-3 (D2), J2-11 (INT), J4-6 (Pin_6) | ja |
| LED | J1-1 (D0), JP2-2 (Pin_2), R3-1 | J1-1 (D0), JP2-2 (Pin_2), R3-1 | ja |
| TASTER | J1-2 (D1), JP3-2 (Pin_2), R4-1 | J1-2 (D1), JP3-2 (Pin_2), R4-1 | ja |
| D4 | J1-5 (D4), R5-1 | J1-5 (D4), R5-1 | ja |
| D5 | J1-6 (D5), R6-1 | J1-6 (D5), R6-1 | ja |
| D6 | J1-7 (D6), R7-1 | J1-7 (D6), R7-1 | ja |
| D7 | J1-8 (D7), R8-1 | J1-8 (D7), R8-1 | ja |
| ohne Namen (R1-LED1) | LED1-2 (A), R1-2 | LED1-2 (A), R1-2 – Netz `Net-(LED1-A)` | ja |
| ohne Namen (LED1-JP2) | JP2-1 (Pin_1), LED1-1 (K) | JP2-1 (Pin_1), LED1-1 (K) – Netz `LED_K` | ja |
| ohne Namen (R2-S1-JP3) | JP3-1 (Pin_1), R2-2, S1-1 (1) | JP3-1 (Pin_1), R2-2, S1-1 (1) – Netz `TASTER_S1` | ja |
| ohne Namen (R3-J5) | J5-1 (Pin_1), R3-2 | J5-1 (Pin_1), R3-2 – Netz `J5_D0` | ja |
| ohne Namen (R4-J5) | J5-2 (Pin_2), R4-2 | J5-2 (Pin_2), R4-2 – Netz `J5_D1` | ja |
| ohne Namen (R5-J5) | J5-3 (Pin_3), R5-2 | J5-3 (Pin_3), R5-2 – Netz `J5_D4` | ja |
| ohne Namen (R6-J5) | J5-4 (Pin_4), R6-2 | J5-4 (Pin_4), R6-2 – Netz `J5_D5` | ja |
| ohne Namen (R7-J5) | J5-5 (Pin_5), R7-2 | J5-5 (Pin_5), R7-2 – Netz `J5_D6` | ja |
| ohne Namen (R8-J5) | J5-6 (Pin_6), R8-2 | J5-6 (Pin_6), R8-2 – Netz `J5_D7` | ja |
| 5V_EXT | D1-2 (A), J6-1 (Pin_1) | D1-2 (A), J6-1 (Pin_1) | ja |
| 5V_D1 | D1-1 (K), JP4-1 (Pin_1) | D1-1 (K), JP4-1 (Pin_1) | ja |
| nicht verbunden | J2-9 (INT1), Kennzeichen „Nicht verbunden“ | J2-9 (INT1), unconnected-(J2-INT1-Pad9) | ja |
| nicht verbunden | J2-10 (INT0), Kennzeichen „Nicht verbunden“ | J2-10 (INT0), unconnected-(J2-INT0-Pad10) | ja |
| nicht verbunden | J2-12 (CLKO), Kennzeichen „Nicht verbunden“ | J2-12 (CLKO), unconnected-(J2-CLKO-Pad12) | ja |
| nicht verbunden | J5-7 (Pin_7), Kennzeichen „Nicht verbunden“ | J5-7 (Pin_7), unconnected-(J5-Pin_7-Pad7) | ja |
| nicht verbunden | J5-8 (Pin_8), Kennzeichen „Nicht verbunden“ | J5-8 (Pin_8), unconnected-(J5-Pin_8-Pad8) | ja |

## Pins einzeln

| Pin | Netz Soll | Pinname Soll | Pinname Ist | Netz Ist | Quelle | stimmt |
|---|---|---|---|---|---|---|
| D1-1 | 5V_D1 | K | K | 5V_D1 | F12: Kathode von D1 am Netz 5V_D1, Diode:1N5817 Pin 1 = K | ja |
| D1-2 | 5V_EXT | A | A | 5V_EXT | F12: Anode von D1 an J6-1 (5V_EXT), Diode:1N5817 Pin 2 = A | ja |
| J1-1 | LED | D0 | D0 | LED | LED: Kathode an D0 (GPIO1), J1 Pin 1 = D0 | ja |
| J1-2 | TASTER | D1 | D1 | TASTER | Taster: R2 an D1 (GPIO2), J1 Pin 2 = D1 | ja |
| J1-3 | INT | D2 | D2 | INT | Verbindungen je Knoten: INT an D2 (GPIO3), J1 Pin 3 = D2 | ja |
| J1-4 | nCS | D3 | D3 | nCS | Verbindungen je Knoten: nCS an D3 (GPIO4), J1 Pin 4 = D3 | ja |
| J1-5 | D4 | D4 | D4 | D4 | V2: J5 mit D4 (SDA), J1 Pin 5 = D4 | ja |
| J1-6 | D5 | D5 | D5 | D5 | V2: J5 mit D5 (SCL), J1 Pin 6 = D5 | ja |
| J1-7 | D6 | D6 | D6 | D6 | V2: J5 mit D6 (TX), J1 Pin 7 = D6 | ja |
| J1-8 | D7 | D7 | D7 | D7 | V2: J5 mit D7 (RX), J1 Pin 8 = D7 | ja |
| J1-9 | SCK | D8 | D8 | SCK | Verbindungen je Knoten: SCK an D8 (GPIO7), J1 Pin 9 = D8 | ja |
| J1-10 | MISO | D9 | D9 | MISO | Verbindungen je Knoten: MISO an D9 (GPIO8), J1 Pin 10 = D9 | ja |
| J1-11 | MOSI | D10 | D10 | MOSI | Verbindungen je Knoten: MOSI an D10 (GPIO9), J1 Pin 11 = D10 | ja |
| J1-12 | 3V3 | 3V3 | 3V3 | 3V3 | J1 Pin 12 = 3V3 | ja |
| J1-13 | GND | GND | GND | GND | Verbindungen je Knoten: GND an XIAO-Pin GND, J1 Pin 13 = GND | ja |
| J1-14 | 5V | 5V | 5V | 5V | Verbindungen je Knoten: 5V an XIAO-Pin 5V, J1 Pin 14 = 5V (Bauteilliste Symbol J1) | ja |
| J2-1 | 5V | VCC | VCC | 5V | Verbindungen je Knoten: Modul-Kontakt K2-1, J2 Pin 1 = Modul-K2-1 | ja |
| J2-2 | GND | GND | GND | GND | Verbindungen je Knoten: Modul-Kontakt K2-2 | ja |
| J2-3 | SCK | SCK | SCK | SCK | Verbindungen je Knoten: Modul-Kontakt K2-3 | ja |
| J2-4 | MISO | SDO | SDO | MISO | Verbindungen je Knoten: Modul-Pin SDO, Kontakt K2-4 | ja |
| J2-5 | MOSI | SDI | SDI | MOSI | Verbindungen je Knoten: Modul-Pin SDI, Kontakt K2-5 | ja |
| J2-6 | nCS | NCS | NCS | nCS | Verbindungen je Knoten: Modul-Pin NCS, Kontakt K2-6 | ja |
| J2-7 | 5V | VCC | VCC | 5V | Verbindungen je Knoten: Modul-Kontakt K1-1, J2 Pin 7 = Modul-K1-1 (F4) | ja |
| J2-8 | GND | GND | GND | GND | Verbindungen je Knoten: Modul-Kontakt K1-2 (F4) | ja |
| J2-9 | nicht verbunden | INT1 | INT1 | unconnected-(J2-INT1-Pad9) | Nicht belegt: Modul-K1-3 (INT1) unbeschaltet | ja |
| J2-10 | nicht verbunden | INT0 | INT0 | unconnected-(J2-INT0-Pad10) | Nicht belegt: Modul-K1-4 (INT0) unbeschaltet | ja |
| J2-11 | INT | INT | INT | INT | Verbindungen je Knoten: Modul-Pin INT, Kontakt K1-5, J2 Pin 11 = Modul-K1-5 | ja |
| J2-12 | nicht verbunden | CLKO | CLKO | unconnected-(J2-CLKO-Pad12) | Nicht belegt: Modul-K1-6 (CLKO) unbeschaltet | ja |
| J3-1 | GND | Pin_1 | Pin_1 | GND | F2: J3 zweipolig, beide Pole GND | ja |
| J3-2 | GND | Pin_2 | Pin_2 | GND | F2: J3 zweipolig, beide Pole GND | ja |
| J4-1 | GND | Pin_1 | Pin_1 | GND | V1/F3: J4 Pin 1 GND | ja |
| J4-2 | SCK | Pin_2 | Pin_2 | SCK | V1/F3: J4 Pin 2 SCK | ja |
| J4-3 | MOSI | Pin_3 | Pin_3 | MOSI | V1/F3: J4 Pin 3 MOSI | ja |
| J4-4 | MISO | Pin_4 | Pin_4 | MISO | V1/F3: J4 Pin 4 MISO | ja |
| J4-5 | nCS | Pin_5 | Pin_5 | nCS | V1/F3: J4 Pin 5 nCS | ja |
| J4-6 | INT | Pin_6 | Pin_6 | INT | V1/F3: J4 Pin 6 INT | ja |
| J5-1 | ohne Namen (R3-J5) | Pin_1 | Pin_1 | J5_D0 | F9: J5 Pin 1 Signal D0 über R3 | ja |
| J5-2 | ohne Namen (R4-J5) | Pin_2 | Pin_2 | J5_D1 | F9: J5 Pin 2 Signal D1 über R4 | ja |
| J5-3 | ohne Namen (R5-J5) | Pin_3 | Pin_3 | J5_D4 | F9: J5 Pin 3 Signal D4 über R5 | ja |
| J5-4 | ohne Namen (R6-J5) | Pin_4 | Pin_4 | J5_D5 | F9: J5 Pin 4 Signal D5 über R6 | ja |
| J5-5 | ohne Namen (R7-J5) | Pin_5 | Pin_5 | J5_D6 | F9: J5 Pin 5 Signal D6 über R7 | ja |
| J5-6 | ohne Namen (R8-J5) | Pin_6 | Pin_6 | J5_D7 | F9: J5 Pin 6 Signal D7 über R8 | ja |
| J5-7 | nicht verbunden | Pin_7 | Pin_7 | unconnected-(J5-Pin_7-Pad7) | F9: J5 Pin 7 frei, als nicht verbunden markiert | ja |
| J5-8 | nicht verbunden | Pin_8 | Pin_8 | unconnected-(J5-Pin_8-Pad8) | F9: J5 Pin 8 frei, als nicht verbunden markiert | ja |
| J5-9 | GND | Pin_9 | Pin_9 | GND | F9: J5 Pin 9 GND, direkt | ja |
| J5-10 | 3V3 | Pin_10 | Pin_10 | 3V3 | F9: J5 Pin 10 3V3, direkt | ja |
| J6-1 | 5V_EXT | Pin_1 | Pin_1 | 5V_EXT | F12: J6 Pin 1 = 5V_EXT | ja |
| J6-2 | GND | Pin_2 | Pin_2 | GND | F12: J6 Pin 2 = GND | ja |
| JP2-1 | ohne Namen (LED1-JP2) | Pin_1 | Pin_1 | LED_K | F11: JP2 Pin 1 an der Kathode von LED1 (Bauteilliste) | ja |
| JP2-2 | LED | Pin_2 | Pin_2 | LED | F11: JP2 zwischen LED1-Kathode und D0 (Pin 2 an D0, Bauteilliste) | ja |
| JP3-1 | ohne Namen (R2-S1-JP3) | Pin_1 | Pin_1 | TASTER_S1 | F11: JP3 Pin 1 am Knoten R2/S1 (Bauteilliste) | ja |
| JP3-2 | TASTER | Pin_2 | Pin_2 | TASTER | F11: JP3 zwischen dem Knoten R2/S1 und D1 (Pin 2 an D1, Bauteilliste) | ja |
| JP4-1 | 5V_D1 | Pin_1 | Pin_1 | 5V_D1 | F12: JP4 Pin 1 am Netz 5V_D1 (Seite D1) | ja |
| JP4-2 | 5V | Pin_2 | Pin_2 | 5V | F12: JP4 Pin 2 am Netz 5V | ja |
| LED1-1 | ohne Namen (LED1-JP2) | K | K | LED_K | F11: Kathode von LED1 an JP2, Device:LED Pin 1 = K (Netz ohne Namen in den Anforderungen) | ja |
| LED1-2 | ohne Namen (R1-LED1) | A | A | Net-(LED1-A) | LED: Anode an R1, Device:LED Pin 2 = A | ja |
| R1-1 | 3V3 | – | – | 3V3 | LED: 3V3 an R1 | ja |
| R1-2 | ohne Namen (R1-LED1) | – | – | Net-(LED1-A) | LED: R1 an die Anode von LED1 (Netz ohne Namen in den Anforderungen) | ja |
| R2-1 | 3V3 | – | – | 3V3 | Taster: 3V3 an R2 | ja |
| R2-2 | ohne Namen (R2-S1-JP3) | – | – | TASTER_S1 | Taster: R2 an den Knoten R2/S1 (Netz ohne Namen in den Anforderungen) | ja |
| R3-1 | LED | – | – | LED | F10: R3 zwischen D0 und J5-1 (Pin 1 an D0, Bauteilliste) | ja |
| R3-2 | ohne Namen (R3-J5) | – | – | J5_D0 | F10: R3 Pin 2 an J5-1 (Netz ohne Namen in den Anforderungen) | ja |
| R4-1 | TASTER | – | – | TASTER | F10: R4 zwischen D1 und J5-2 (Pin 1 an D1, Bauteilliste) | ja |
| R4-2 | ohne Namen (R4-J5) | – | – | J5_D1 | F10: R4 Pin 2 an J5-2 (Netz ohne Namen in den Anforderungen) | ja |
| R5-1 | D4 | – | – | D4 | F10: R5 zwischen D4 und J5 (Pin 1 an D4, Bauteilliste) | ja |
| R5-2 | ohne Namen (R5-J5) | – | – | J5_D4 | F10: R5 Pin 2 an J5-3 (Netz ohne Namen in den Anforderungen) | ja |
| R6-1 | D5 | – | – | D5 | F10: R6 zwischen D5 und J5 (Pin 1 an D5, Bauteilliste) | ja |
| R6-2 | ohne Namen (R6-J5) | – | – | J5_D5 | F10: R6 Pin 2 an J5-4 (Netz ohne Namen in den Anforderungen) | ja |
| R7-1 | D6 | – | – | D6 | F10: R7 zwischen D6 und J5 (Pin 1 an D6, Bauteilliste) | ja |
| R7-2 | ohne Namen (R7-J5) | – | – | J5_D6 | F10: R7 Pin 2 an J5-5 (Netz ohne Namen in den Anforderungen) | ja |
| R8-1 | D7 | – | – | D7 | F10: R8 zwischen D7 und J5 (Pin 1 an D7, Bauteilliste) | ja |
| R8-2 | ohne Namen (R8-J5) | – | – | J5_D7 | F10: R8 Pin 2 an J5-6 (Netz ohne Namen in den Anforderungen) | ja |
| S1-1 | ohne Namen (R2-S1-JP3) | 1 | 1 | TASTER_S1 | Taster: S1 am Knoten R2/S1 | ja |
| S1-2 | GND | 2 | 2 | GND | Taster: S1 schaltet D1 gegen GND | ja |
| TP1-1 | GND | 1 | 1 | GND | V1: Messöse TP1 an GND | ja |

Alle 75 Pins der 25 Bauteile stehen in der Solltabelle: ja.

## Bauteile

| Bezeichner | Symbol Ist | Footprint Ist | Wert Ist | stimmt mit Bauteilliste |
|---|---|---|---|---|
| J1 | `CAN_Lernpruefstand:XIAO_ESP32S3_14P` | `CAN_Lernpruefstand:XIAO_ESP32S3_Sockel_2x07_P2.54mm_Reihe15.24mm` | 2x MPE 094-1-007 | ja |
| J2 | `CAN_Lernpruefstand:Soldered_333020_12P` | `CAN_Lernpruefstand:Soldered_333020_Sockel_2x06_P2.54mm_Reihe19.00mm` | 2x MPE 094-1-006 | ja |
| J3 | `Connector:Screw_Terminal_01x02` | `TerminalBlock_CAN_Lernpruefstand:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal` | MKDS 1,5/2-5,08 | ja |
| J4 | `Connector:Conn_01x06_Pin` | `Connector_CAN_Lernpruefstand:PinHeader_1x06_P2.54mm_Vertical` | MPE 087-1-006 | ja |
| J5 | `Connector_Generic:Conn_02x05_Odd_Even` | `Connector_CAN_Lernpruefstand:IDC-Header_2x05_P2.54mm_Vertical` | Wannenstecker 2x5 | ja |
| J6 | `Connector:Screw_Terminal_01x02` | `TerminalBlock_CAN_Lernpruefstand:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal` | MKDS 1,5/2-5,08 | ja |
| D1 | `Diode:1N5817` | `CAN_Lernpruefstand:D_DO-41_SOD81_P10.16mm_Horizontal` | 1N5817 | ja |
| JP2 | `Connector:Conn_01x02_Pin` | `Connector_CAN_Lernpruefstand:PinHeader_1x02_P2.54mm_Vertical` | MPE 087-1-002 | ja |
| JP3 | `Connector:Conn_01x02_Pin` | `Connector_CAN_Lernpruefstand:PinHeader_1x02_P2.54mm_Vertical` | MPE 087-1-002 | ja |
| JP4 | `Connector:Conn_01x02_Pin` | `Connector_CAN_Lernpruefstand:PinHeader_1x02_P2.54mm_Vertical` | MPE 087-1-002 | ja |
| TP1 | `Connector:TestPoint` | `CAN_Lernpruefstand:TestPoint_Keystone_5010-5014_Multipurpose` | Keystone 5011 | ja |
| LED1 | `Device:LED` | `CAN_Lernpruefstand:LED_D3.0mm` | L-7104SURDK rot | ja |
| R1 | `Device:R` | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | 3k9 | ja |
| R2 | `Device:R` | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | 10k | ja |
| R3 | `Device:R` | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | 330 | ja |
| R4 | `Device:R` | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | 330 | ja |
| R5 | `Device:R` | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | 330 | ja |
| R6 | `Device:R` | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | 330 | ja |
| R7 | `Device:R` | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | 330 | ja |
| R8 | `Device:R` | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` | 330 | ja |
| S1 | `Switch:SW_Push` | `CAN_Lernpruefstand:SW_PUSH_6mm` | B3F-1002 | ja |
| H1 | `Mechanical:MountingHole` | `CAN_Lernpruefstand:MountingHole_3.2mm_M3` | M3 | ja |
| H2 | `Mechanical:MountingHole` | `CAN_Lernpruefstand:MountingHole_3.2mm_M3` | M3 | ja |
| H3 | `Mechanical:MountingHole` | `CAN_Lernpruefstand:MountingHole_3.2mm_M3` | M3 | ja |
| H4 | `Mechanical:MountingHole` | `CAN_Lernpruefstand:MountingHole_3.2mm_M3` | M3 | ja |
