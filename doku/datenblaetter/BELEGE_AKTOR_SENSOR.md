---
titel: CAN-Lernprüfstand – Belege der Annahmen für Aktorplatine und Sensorknoten
typ: pruefbericht
tags: [can-lernpruefstand, aktorplatine, sensorknoten, datenblatt, beleg]
verwandt: [INDEX, liste, CAN-Lernpruefstand-Aktorplatine-Schaltplan, CAN-Lernpruefstand-Sensorknoten-Schaltplan]
status: entwurf
datum: 2026-11-15
---

# Belege der Annahmen für Aktorplatine und Sensorknoten

Grundlage, Stand 15.11.2026 (Arbeitsstand, nicht committet):

- `doku/liste.md`
- `doku/schaltplan/CAN-Lernpruefstand-Aktorplatine-Schaltplan.svg`
- `doku/schaltplan/CAN-Lernpruefstand-Sensorknoten-Schaltplan.svg`

Die beiden SVGs liegen in `doku/schaltplan/`, nicht direkt in `doku/`. Geändert wurde an Schaltplänen, Liste und KiCad-Dateien nichts.

Quellen stehen in `INDEX.md`. Die Unterlagen Nr. 2 bis 8, 31 und 32 liegen in `knoten/referenzen/` (Verzeichnis `QUELLEN.csv`), alle übrigen in diesem Ordner. Seitenangaben: gedruckte Seite des Datenblatts. Bei TI, Microchip, onsemi und Espressif ist sie gleich der PDF-Seite. Hella und Seeed drucken keine Seitenzahl, dort gilt die PDF-Seite. Die Nummern „Nr. …“ verweisen auf `knoten/referenzen/QUELLEN.csv`.

Spalte „Ergebnis“: **stimmt** = Planwert durch das Datenblatt gedeckt. **weicht ab** = Datenblatt widerspricht dem Plan oder deckt ihn nicht. **offen** = kein Beleg. **belegt** = Datenblattwert gefunden, im Plan steht kein Wert zum Vergleichen. Herkunft eigener Rechnungen: [abgeleitet] = aus Datenblatt und Plan gerechnet, [Einschätzung] = nicht belegt, [gemessen] = vom Nutzer gemessen.

## a) TC4428 (Microchip DS20001422G)

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| Invertierender Kanal | „Kanal A invertiert (Kreis)“; OUT A (Pin 7) steuert den P-Kanal oben, OUT B (Pin 5) den N-Kanal unten | TC4428: OUT A (Pin 7) mit Überstrich = invertierend, OUT B (Pin 5) nicht invertierend. „The TC4428 has one inverting and one non-inverting driver.“ | S. 1 „Package Types“ (8-Pin PDIP/SOIC); S. 2 „Functional Block Diagram“, Note 1 | stimmt |
| Pinbelegung DIP-8 | IN A 2, IN B 4, OUT A 7, OUT B 5, VDD 6, GND 3, Pin 1 und 8 frei | gleich, Pin 1 und 8 NC | S. 1 „Package Types“; S. 9 Table 3-1 | stimmt |
| Eingangsschwelle VIH | 3,3-V-Signal vom ESP32-S3 über R34/R35 (1 kΩ) | VIH min. 2,4 V, VIL max. 0,8 V (25 °C und über den Temperaturbereich), Note 2: V-Temperaturbereich VIH min. 2,0 V. Eingangsstrom ±1 µA. Gegenstück ESP32-S3: VOH min. 0,8 × VDD = 2,64 V (Nr. 8, Table 5-4, S. 65) | S. 3 „DC Characteristics“; S. 4 „DC Characteristics (over operating temperature range)“ | stimmt, Reserve 0,24 V [abgeleitet] |
| Versorgung 4,5 bis 18 V | „TC4428, 4,5 bis 18 V: arbeitet“ bei 12,6 / 10,8 / 7,95 V | Betriebsbereich 4,5 V bis 18 V; Absolute Maximum Supply Voltage +22 V | S. 1 „Features“; S. 3 „Absolute Maximum Ratings“ | stimmt |

Folge für die Logik [abgeleitet]: IN A = HIGH → OUT A = LOW → P-Kanal leitet. IN B = HIGH → OUT B = HIGH → N-Kanal leitet. Bei LOW an beiden Eingängen (R29, R30) sperren beide Transistoren. Das passt zur Zustandstabelle im Aktor-Schaltplan.

## b) IRF4905 (Infineon IRF4905PbF, Rev. 2.1, 2026-04-08, vom Nutzer abgelegt)

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| RDS(on) bei VGS = −10 V | „Gates Q21 bis Q24 voll durch“ bei 12,6 und 10,8 V, „RDS(on) höher“ bei 7,95 V | max. 0,02 Ω (VGS = −10 V, ID = −38 A). Ein zweiter Prüfpunkt mit kleinerer Gatespannung ist nicht angegeben. | S. 2 Tabelle „Static @ TJ = 25 °C“ | stimmt bei 10,8 und 12,6 V; bei 7,95 V nicht spezifiziert |
| VGS max. | VGS = −UAkku, also bis −12,6 V (OUT A zieht das Gate auf GND) [abgeleitet] | ±20 V | S. 1 „Absolute Maximum Ratings“ | stimmt, Reserve 7,4 V |
| VGS(th) | – | −2,0 bis −4,0 V (VDS = VGS, ID = −250 µA) | S. 2 | belegt |

Zu „RDS(on) höher“ bei 7,95 V: Die Tabelle nennt nur −10 V. Mit VGS(th) höchstens −4,0 V ist der Transistor bei −7,95 V noch deutlich aufgesteuert, RDS(on) liegt aber über dem Tabellenwert [Einschätzung]. Ein Wert wäre aus Fig. 1 „Typical Output Characteristics“ (S. 3, Kurven −7,0 V und −8,0 V) abzulesen.

## c) IRLZ44N (PD-94831, Infineon-Fassung und IR-Original)

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| RDS(on) bei 10 V | VGS = UAkku (OUT B ≈ VDD), 7,95 bis 12,6 V [abgeleitet] | max. 0,022 Ω (VGS = 10 V, ID = 25 A) | S. 2 „Electrical Characteristics @ TJ = 25 °C“ | stimmt |
| RDS(on) bei 5 V | – | max. 0,025 Ω (VGS = 5,0 V, ID = 25 A) | S. 2 | belegt |
| RDS(on) bei 4 V | – | max. 0,035 Ω (VGS = 4,0 V, ID = 21 A) | S. 2 | belegt |
| VGS max. | bis 12,6 V | ±16 V | S. 1 „Absolute Maximum Ratings“ | stimmt, Reserve 3,4 V |
| VGS(th) | – | 1,0 bis 2,0 V (VDS = VGS, ID = 250 µA) | S. 2 | belegt |

Die Infineon-Fassung (`Infineon_IRLZ44N_PD-94831_mit_Important_Notice.pdf`, vom Nutzer abgelegt) ist das IR-Datenblatt PD-94831 vom 11/11/03 mit einer zusätzlichen Seite 10 „Important Notice“ von Infineon. Die Seiten 1 bis 9 haben denselben Text wie das IR-Original `IR_IRLZ44N_PD-94831.pdf`, alle Werte oben gelten für beide.

Zu „RDS(on) höher“ bei 7,95 V: Für den IRLZ44N liegt 7,95 V zwischen den Prüfpunkten 5 V (0,025 Ω) und 10 V (0,022 Ω), der Unterschied ist klein [abgeleitet]. Zum IRF4905 siehe b).

## d) BC337 (onsemi BC337-FSC/D Rev. 3)

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| hFE bei 100 mA | Q25: Verhältnis Strom/Basisstrom 19 / 17 / 12 bei 146 / 125 / 92 mA Spulenstrom | hFE1 min. 100, max. 630 (VCE = 1 V, IC = 100 mA); Gruppen -16: 100–250, -25: 160–400, -40: 250–630 | S. 2 „Electrical Characteristics“, „hFE Classification“ | stimmt |
| hFE bei 300 mA | wie oben | hFE2 min. 60 (VCE = 1 V, IC = 300 mA); Gruppen -16: ab 60, -25: ab 100, -40: ab 170 | S. 2 | stimmt |
| VCE(sat) | im Plan nicht beziffert | max. 0,7 V bei IC = 500 mA, IB = 50 mA. Ein anderer Prüfpunkt oder eine Kennlinie steht in Rev. 3 nicht drin. | S. 2 | offen (bei 146 mA nicht spezifiziert) |

Hinweis zum Basisstrom [abgeleitet]: Das Verhältnis 19 ergibt sich aus 146 mA / 7,7 mA, also aus R38 (330 Ω) allein. Laut `liste.md` sitzt auf jeder Knotenplatine V0.2 in jeder Signalleitung von J5 ein weiterer Widerstand mit 330 Ω (R3 bis R8). RELAIS (D7) läuft dann über 660 Ω. Mit VBE ≈ 0,75 V [Einschätzung] und dem Strom durch R31 bleiben etwa 3,7 mA Basisstrom. Das Verhältnis steigt auf etwa 39 / 34 / 25. Das liegt noch unter hFE min. (60 bei 300 mA, 100 bei 100 mA), die Reserve ist aber kleiner als im Plan.

## e) LM393 (TI SLCS005AH)

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| Versorgung 3,3 V | Pin 8 an 3V3 | Empfohlen 2 bis 30 V (non-V devices) | S. 4 Abschnitt 5.2 „Recommended Operating Conditions“ | stimmt |
| Gleichtaktbereich bei 3,3 V | „LM393 an 3,3 V: Gleichtaktbereich in Stufe 1 belegen“; REF aus R45 und RV41, höchstens etwa 1,65 V, wenn RV41 als unterer 10-kΩ-Zweig sitzt [abgeleitet] | VICR 0 bis VCC − 1,5 V bei 25 °C, 0 bis VCC − 2,0 V über den vollen Bereich (LM393: 0 bis 70 °C). Bei 3,3 V: 0 bis 1,8 V (25 °C), 0 bis 1,3 V (voller Bereich) [abgeleitet]. Empfohlener Eingangsbereich VIVR 0 bis (V+) − 2,0 V. | S. 8 Abschnitt 5.8 „Electrical Characteristics for LM193, LM293, and LM393“, Zeile VICR; S. 4 Abschnitt 5.2; S. 18 Abschnitt 7.2.2.1 | stimmt bei Raumtemperatur; REF über 1,3 V liegt außerhalb des Bereichs über 0 bis 70 °C |
| Ausgang richtig, wenn ein Eingang über VCC − 1,5 V liegt | M (LDR-Teiler) steigt bei Helligkeit bis nahe 3,3 V [abgeleitet] | Fußnote (2): „only one input needs to be in the valid common mode range, and the other input can go up the maximum VCC level and the comparator provides a proper output state. Either or both inputs can go to maximum VCC level without damage.“ | S. 8, Fußnote (2) zu Abschnitt 5.8 (gleichlautend S. 6, 7, 9, 10) | stimmt, solange REF im Gleichtaktbereich bleibt |
| Zweiter Komparator | Pin 5 an GND, Pin 6 an REF | Beide Eingänge im Gleichtaktbereich (0 V und REF) | S. 8 | stimmt |

Ergebnis e): Der LM393 genügt an 3,3 V, wenn die Schwelle REF unter 1,8 V bleibt (25 °C) und für den ganzen Temperaturbereich unter 1,3 V. Dass M bei Helligkeit über die Grenze steigt, stört nicht, weil REF im Bereich bleibt. Liegen beide Eingänge über der Grenze, ist der Ausgang nicht festgelegt.

## f) INA226 (TI SBOS547C)

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| Adresse bei A0 = A1 = GND | U41 · 0x40 | 1000000b = 0x40 | S. 18 Table 6-2 „Address Pins and Target Addresses“ | stimmt |
| Messbereich Shunt-Spannung | R43 = 10 mΩ, 7,5 A ergeben 75 mV | −81,9175 bis 81,92 mV | S. 5 Abschnitt 5.5 „Electrical Characteristics“ | stimmt, Ende des Bereichs bei 8,19 A [abgeleitet] |
| Busspannung max. | VBUS = P+, höchstens 12,6 V | Messbereich 0 bis 36 V (ADC-Skala 40,96 V, „Do not apply more than 36 V“); Absolute Maximum VVBUS −0,3 bis 40 V | S. 5 Abschnitt 5.5 mit Fußnote (1); S. 4 Abschnitt 5.1 | stimmt |

## g) ADS1115 (TI SBAS444E)

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| Adresse bei ADDR = GND | U42 · 0x48 | 1001000b = 0x48 | S. 20 Table 7-2 „ADDR Pin Connection and Corresponding Target Address“ | stimmt |
| Eingangsbereich bei Verstärkung 1 | nicht angegeben; A1 misst U0 = 3V3, braucht also einen Bereich ≥ 3,3 V | Das Datenblatt kennt keine „Verstärkung 1“, nur Bereiche über PGA[2:0]. 001b: FSR ±4,096 V (LSB 125 µV), Vorgabe nach Reset 010b: ±2,048 V. „Verstärkung 1“ (GAIN_ONE) ist der Name in verbreiteten Arduino-Bibliotheken für 001b [Einschätzung]. | S. 15 Table 7-1; S. 26 Table 8-3 „Config Register Field Descriptions“ (Bits 11:9) | stimmt bei PGA = 001b; mit der Vorgabe 010b würden A1 und A2 abgeschnitten |
| Max. Eingangsspannung gegenüber VDD | alle Kanäle aus Teilern an 3V3, höchstens 3,3 V | Empfohlen V(AINx) GND bis VDD; Absolute Maximum GND − 0,3 V bis VDD + 0,3 V; „No more than VDD + 0.3V must be applied to the analog inputs“ | S. 4 Abschnitte 5.1 und 5.3 mit Fußnote (2) | stimmt; A1 liegt genau an der Grenze VDD |

## h) ESP32-S3 (Espressif Datasheet v2.2, Nr. 8)

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| VIH | 3,3-V-Logik, Pull-ups an 3V3 (R39, R47) | min. 0,75 × VDD = 2,475 V bei 3,3 V, max. VDD + 0,3 V | S. 65 Table 5-4 „DC Characteristics (3.3 V, 25 °C)“ | stimmt |
| VIL | Q28 bzw. U43 ziehen auf GND | max. 0,25 × VDD = 0,825 V | S. 65 Table 5-4 | stimmt |
| ADC-Messbereich bei 12 dB | ESP-ADC im Plan nicht genutzt (Analogwerte über U42) | Das Datenblatt nennt Stufen, keine dB: ATTEN3 effektiv 0 bis 2900 mV, Gesamtfehler ±50 mV nach Kalibrierung | S. 66 Table 5-6 „ADC Calibration Results“ | belegt |
| GPIOs an ADC1 | – | GPIO1 bis GPIO10 = ADC1_CH0 bis ADC1_CH9. Am XIAO: D0 bis D5 (GPIO1–6), D8 bis D10 (GPIO7–9); D6 und D7 (GPIO43, 44) haben keinen ADC (Pin-Tabelle Nr. 2) [abgeleitet] | S. 24 Table 2-8 „Analog Functions“ | belegt |
| GPIO43 beim Booten | „D6 und D7 sind GPIO43 und 44: nur als Eingang“ (Sensor); D6 ist RÜCK (Aktor) bzw. DUNKEL (Sensor) | Pin 49 U0TXD: bei und nach Reset WPU, IE. Grundfunktion F0 = U0TXD, Typ O. Der ROM-Code gibt seine Meldungen in der Vorgabe auf UART0 und USB Serial/JTAG aus. GPIO43 ist kein Strapping-Pin (das sind GPIO0, 3, 45, 46). | S. 17 Table 2-1 „Pin Overview“; S. 22 Table 2-4 „IO MUX Functions“; S. 34 Abschnitt 3.3 „ROM Messages Printing Control“; S. 32 Table 3-1 | weicht ab: GPIO43 ist kein reiner Eingang, beim Booten sendet er als TX |

Zu GPIO43 [abgeleitet]: Zieht U43 oder Q28 die Leitung beim Booten auf LOW, während GPIO43 HIGH treibt, begrenzen R50 bzw. R40 (1 kΩ) und R3 bis R8 (330 Ω) den Strom auf etwa 2,5 mA. Schaden ist danach nicht zu erwarten [Einschätzung], die Bootmeldungen auf UART0 können aber gestört sein. Laut Datenblatt lässt sich die ROM-Ausgabe auf UART0 bzw. USB über Register und eFuse abschalten, Einzelheiten im Technical Reference Manual. Dass ATTEN3 in ESP-IDF 4.4 `ADC_ATTEN_DB_11` und ab IDF 5 `ADC_ATTEN_DB_12` heißt, steht nicht im Datenblatt [Einschätzung].

## i) XIAO ESP32-S3 (Seeed)

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| GPIO der Nutzer-LED | kein Planwert (LED1 an D0 ist ein Teil der Knotenplatine) | GPIO21. LED D3 gelb, von VCC_3V3 über R15 1,5 kΩ an IO21/USER_LED: leuchtet bei LOW. Wiki: „USER_LED GPIO21 User Light“, LED leuchtet bei LOW. Plus: „IO21/USER_LED“ | Schaltplan v1.4 (Schriftfeld Rev. V1.3), PDF-S. 4, Feld E2; Plus V1.1 PDF-S. 4 (Textebene); Wiki Nr. 2, Pin-Tabelle | belegt |
| GPIO des BOOT-Tasters | kein Planwert (S1 an D1 ist ein Teil der Knotenplatine) | GPIO0. Taster K2 nach GND, R7 10 kΩ Pull-up an VCC_3V3, C28 10 pF. Wiki: „Boot GPIO0 Enter Boot Mode“. Plus: „BOOT“ an „IO0“ | Schaltplan v1.4 PDF-S. 4, Feld E1; Plus V1.1 PDF-S. 3 (Textebene); Wiki Nr. 2 | belegt |

## j) Hella 4RA 933 791-06 (Kurz-Info J02263/01.26)

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| Typ | 4RA 933 791-06, 12 V / 40 A, Schließer, Spule 86 (1) / 85 (2), Kontakt 30 (3) / 87 (5) | Die Nummer ist unvollständig. Hella führt 4RA 933 791-061 (VPE 1) und -067 (VPE 100): 12 V, 5-polig, Schließer mit Doppelausgang (87 zweimal), max. 40 A bei 80 °C, Spule 85 Ω, Halter, **ohne** Paralleldiode oder -widerstand. Klemmen 86 (1), 85 (2), 30 (3), 87 (5) | PDF-S. 5 „Programmübersicht“, Minirelais Schließer 12 V | stimmt (beide Endungen haben dieselben Daten) |
| Spulenwiderstand | 86,1 Ω gemessen | 85 bis 95 Ω ±10 % bei Prüftemperatur 23 ± 5 °C, ohne Parallelkomponente (Spalte Minirelais 12 V, 4R* 933 332 / 4RA 933 791 / 4R* 965 400) | PDF-S. 3 „Technische Details“, Spulendaten | stimmt |
| Anzugspannung | zieht bei 8 V an (gemessen) | < 8 V bei Prüftemperatur; Abfallspannung > 1,2 V; Betriebsspannungsbereich 8 bis 16 V; Prüfspannung 13,5 V | PDF-S. 3, Spulendaten | stimmt (Messung an der Grenze) |
| Anzug bei leerem Akku | „leer · 7,95 V: 92 mA, Anzug 8 V gem.“; Nutzer, 15.11.2026: K21 zieht an, gemessen mit Fluke [gemessen] | Betriebsspannungsbereich ab 8 V. An der Spule liegen 7,95 V minus VCE(sat) von Q25 [abgeleitet] | PDF-S. 3 | stimmt (gemessen); das Datenblatt sichert den Anzug erst ab 8 V zu |
| Freilaufdiode D21 | 1N4007 an K21 | Relais ohne eingebaute Diode (-061/-067; mit Diode wäre es -091). 1N4007: VRRM 1000 V, IO 1,0 A (onsemi 1N4001/D Rev. 18, S. 2 „Maximum Ratings“) | PDF-S. 5; onsemi S. 2 | stimmt |

## k) DEBO CAN MCP2518 (Soldered 333020)

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| Modul-JP1 ab Werk offen oder geschlossen | ab Werk offen, an BMS und Dashboard schließen (Anforderungen, Vier-Knoten-Entwurf) | Tabelle „Jumper / Default State / Function“: JP1 „NO (Normally open)“, geschlossen kommt der Abschlusswiderstand dazu (Nr. 4); Legende „JP1(NO) Termination Resistor“ (Nr. 5). NO = normally open | Nr. 4 (Hardware-Seite, Tabelle der Jumper); Nr. 5 (1 Seite, Legende) | stimmt |
| Lötbrücke oder Stiftleiste | SMD-Lötbrücke auf der Oberseite (Anforderungen, Beleg S1) | Stückliste V1.1.1: JP1 „SMD_JUMPER“, JP2 „SMD-JUMPER-CONNECTED_TRACE_SLODERMASK“ (Nr. 3d); Schaltplan V1.1.1 Footprint „SMD_JUMPER“ (Nr. 3e). Schaltplan V1.2.0 zeigt JP1 vor R1 120 Ω unter „Termination Resistor“ (Nr. 3b), die Stückliste V1.2.0 führt JP1 nicht (Nr. 3c) | Nr. 3d Zeile 6; Nr. 3b Seite 1 | stimmt (Lötbrücke) |
| Modul-K3 für zwei Adern | Bei Sensor und Aktor läuft der Bus durch, je Klemmstelle also zwei Adern [abgeleitet aus dem Vier-Knoten-Entwurf] | Typ TERMINAL_KF235-5.0-2P (Nr. 3c). Kefa KF235-5.0, Rev. A (21.10.13): Federklemme mit Drücker, Raster 5,0 mm, Leiterquerschnitt 1,5 mm² starr oder flexibel, UL-Bereich AWG 20–14, Abisolierlänge 8–10 mm, 10 A / 250 V (IEC). Eine Angabe zu zwei Leitern je Klemmstelle fehlt. | `Kefa_KF235-5.0_Zeichnung_RevA.pdf`, 1 Seite, Tabelle „IEC Technical Data“ und „Other Data“ | offen: das Datenblatt erlaubt zwei Adern nicht ausdrücklich |

## l) LED-Streifen LongLife LED Art. 1845

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| LEDs je Segment in Reihe | „LED-Streifen, 18 LEDs“, nur RECHTS (A +, B −) | Produktdatenblatt LongLife LED: LEDs pro Segment 3, Segmentlänge 100 mm, 30 LED/m, 12 V DC, 7,2 W/m, 600 mA/m, Chip SMD5050 (Epistar), Betriebstemperatur −20 bis +50 °C. Ob die 3 LEDs in Reihe liegen, steht nicht drin. Foto `LongLife_LED_1845_Streifen_Aufbau_6_Segmente.png`: 6 Segmente zu je 3 LEDs (5050, 3 Chips) und 3 Widerständen „181“ (180 Ω) | `LongLife_LED_1845_Produktdatenblatt.pdf`, PDF-S. 6 „Produkteigenschaften LED-Streifen“ | stimmt für 3 LEDs je Segment; Reihenschaltung nur aus Foto und 12 V [Einschätzung] |
| Sperrspannung der LEDs | „Bei LINKS liegt er in Sperrrichtung, das muss die Firmware verhindern“ | keine Angabe | `LongLife_LED_1845_Produktdatenblatt.pdf` | offen |

Aus dem Produktdatenblatt [abgeleitet]: 18 LEDs = 6 Segmente = 0,6 m, also etwa 4,3 W und 0,36 A bei 12 V (600 mA/m). Dimmbar laut Datenblatt: ja.

## m) Samsung INR18650-35E (Specification of Product, Version 1.0, 2016-04-11, vom Nutzer abgelegt)

Keine Prüffrage im Auftrag; abgeglichen sind die Werte im Aktor-Schaltplan.

| Annahme | Wert im Plan | Wert im Datenblatt | Seite | Ergebnis |
|---|---|---|---|---|
| Ladeschlussspannung | 3S voll 12,6 V | 4,2 V je Zelle | PDF-S. 3, 3.3 | stimmt (3 × 4,2 V) |
| Entladeschluss | 3S leer 7,95 V; BMS-Schwelle über 2,65 V je Zelle | 2,65 V je Zelle | PDF-S. 3, 3.10 | stimmt (3 × 2,65 V) |
| Nennspannung | Nenn 10,8 V | 3,60 V | PDF-S. 3, 3.4 | stimmt (3 × 3,6 V) |
| Kapazität | 3,5 Ah | min. 3350 mAh (0,2 C, 2,65 V), min. 3250 mAh (1 C) | PDF-S. 3, 3.1 und 3.2 | weicht leicht ab: 3,5 Ah ist kein Datenblattwert (Händlerangabe „3500mAh“ in `Akkuteile_Samsung_INR18650-35E_Produktseite.png`) |
| Dauerstrom | F21 7,5 A | max. 8000 mA dauernd, 13000 mA nicht dauernd | PDF-S. 3, 3.9 | stimmt |

Die Händlerseite (`Akkuteile_Samsung_INR18650-35E_Produktseite.png`) nennt „max. Entladestrom (konstant) 13A“. Das widerspricht dem Samsung-Datenblatt (13 A „not for continuous discharge“); es gilt das Datenblatt.

## Weitere Hinweise aus der Prüfung

Nicht in die Pläne übernommen, nur zur Entscheidung durch den Nutzer:

1. **GPIO43 (D6) beim Booten:** Er ist kein reiner Eingang, beim Start sendet der ROM-Code darauf. Die 1-kΩ-Widerstände begrenzen den Strom. Die Notiz „nur als Eingang“ im Sensor-Schaltplan sollte das Booten nennen (h).
2. **K21 bei leerem Akku:** Laut Messung des Nutzers zieht K21 an. Das Datenblatt sichert den Anzug erst ab 8 V zu, ein anderes Exemplar oder eine warme Spule kann knapper liegen [Einschätzung] (j).
3. **Basisstrom Q25:** Mit R3 bis R8 der Knotenplatine sinkt er auf etwa die Hälfte. Das Verhältnis Strom/Basisstrom steigt von 19 auf etwa 39 (d).
4. **ADS1115-Bereich:** Die Firmware muss PGA = 001b (±4,096 V) setzen, die Vorgabe ±2,048 V reicht für A1 und A2 nicht (g).
5. **LM393-Schwelle:** REF unter 1,3 V halten, wenn der Komparator über 0 bis 70 °C sicher arbeiten soll (e).

## Manuell

Die am 15.11.2026 als „manuell“ geführten Unterlagen hat der Nutzer abgelegt: IRF4905 und IRLZ44N (Infineon), Samsung INR18650-35E, LongLife LED Art. 1845, Klemme KF235. Offen bleiben ohne Datenblatt:

| Bauteil, Frage | Grund | Nötig für |
|---|---|---|
| LED-Streifen, Sperrspannung und Schaltung je Segment | im Produktdatenblatt nicht angegeben | l) |
| Modul-K3, zwei Adern je Klemmstelle | KF235-Datenblatt nennt nur 1,5 mm² je Klemmstelle | k) |
