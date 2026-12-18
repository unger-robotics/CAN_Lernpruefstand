---
titel: CAN-Lernprüfstand – Links zur Bauteilliste
typ: bauteilliste
tags: [can-lernpruefstand, knotenplatine, aktorplatine, sensorknoten, bauteile]
verwandt: [liste]
status: entwurf
datum: 2026-11-21
---

# CAN-Lernprüfstand – Links zur Bauteilliste

Bezugsquellen zu `doku/liste.md`, Abschnitt „Noch zu kaufen“. Die beiden Tabellen sind von dort übernommen. Weichen sie voneinander ab, gilt `liste.md`.

Links und Preise vom 15.11.2026, Bestand nicht geprüft. Die Zeile für X15 kam am 17.11.2026 dazu (damals Superseal), seit 21.11.2026 DEUTSCH DTM. Am 21.11.2026 wurden BMS, Wandler U14 und Ladegerät nach `bms/CAN_Akku_BMS_Bauteile_und_Links.md` getauscht. Die Zeile Klemme J6 nennt seit dem 20.11.2026 die Phoenix-Klemme, die auch J3 ist; Bestand für J6 nicht neu geprüft. Die Zeile Jumper nennt seit dem 21.11.2026 den Typ MPE 149. Nach den Schaltplänen vom 21.11.2026 kamen F21 mit 10 A, F22 und die Kühlkörper für Q21 bis Q24 dazu, ohne Preis; PC817 und S11 tragen die neuen Hinweise. Wo kein Produktlink steht, den Suchbegriff im Shop eingeben. Reichelt blockt automatische Abrufe, die Reichelt-Artikel sind deshalb nur teilweise direkt verlinkt.

## Reichelt, eine Bestellung

| Teil                        | Menge  | Suchbegriff, Link                                                                                                                         | Hinweis                                              |
|-----------------------------|--------|-------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------|
| CAN-Modul                   | 2      | DEBO CAN MCP2518                                                                                                                          | lieferbar ab 23.11.2026                              |
| ADS1115-Modul               | 1      | DEBO ADC 16BIT                                                                                                                            | Adresse am Modul prüfen                              |
| IRF4905                     | 2      | IRF 4905                                                                                                                                  | sonst Digi-Key, Link unten                           |
| IRLZ44N                     | 2      | IRLZ 44N                                                                                                                                  | sonst Digi-Key, Link unten                           |
| BC337                       | 4      | [BC 337-25](https://www.reichelt.de/bipolartransistor-npn-45v-0-8a-0-625w-to-92-bc-337-25-p4986.html)                                     | hFE 160 bis 400                                      |
| 1N4007                      | 1      | 1N 4007                                                                                                                                   |                                                      |
| 1N5819                      | 1      | 1N 5819                                                                                                                                   | DO-41, 40 V, 1 A; D22                                |
| 1N5817                      | 4      | 1N 5817                                                                                                                                   | DO-41, 20 V, 1 A; D1 je Knoten                       |
| LM393                       | 1      | LM 393 DIP                                                                                                                                | LM 293 DIP passt auch                                |
| IC-Fassung DIP-8            | 3      | IC-Fassung 8-polig                                                                                                                        | U21, U22, U43                                        |
| NTC \qty{10}{\kilo\ohm}     | 1      | [TDK NTC 10 kOhm mit Leitung](https://www.reichelt.de/de/de/shop/produkt/ntc_widerstand_62_mw_10_kohm-240074)                             | Lufttemperaturfühler, B 3988, Typ prüfen             |
| Trimmer \qty{10}{\kilo\ohm} | 1      | Trimmer 10k liegend                                                                                                                       | RV41                                                 |
| Jumper 2,54 mm              | 12     | Kurzschlussbrücke 2,54                                                                                                                    | JP2 bis JP4; Typ MPE 149, Bestellnummer nicht belegt |
| \qty{330}{\ohm}             | 4      | METALL 330                                                                                                                                | oder 390 Ohm nur am Dashboard-Knoten                 |
| Klemmen J41, J42            | je 1   | Leiterplattenklemme RM 5,08                                                                                                               | mind. 10 A                                           |
| Klemmen J43, J45, J46       | je 1   | Leiterplattenklemme 2-, 3- und 4-polig                                                                                                    | J44 gibt es nicht                                    |
| Klemme J6                   | 4      | MKDS 1,5 2 5,08                                                                                                                           | Phoenix 1715721, wie J3; 5 V an den Knoten           |
| Schalter S11                | 1      | Kippschalter 1-polig                                                                                                                      | P_SW vor U14, Vorschlag                              |
| PC817                       | 2      | PC 817                                                                                                                                    | U12, U13, nur wenn Trennung nötig                    |
| Flachsicherung F21          | 1      | Flachsicherung 10 A                                                                                                                       | Bauform wie der vorhandene Halter                    |
| Kühlkörper TO-220           | 4      | Kühlkörper TO-220                                                                                                                         | Q21 bis Q24, Typ offen                               |
| Zwillings-Aderendhülsen     | 1 Pack | Zwillingsaderendhülse 0,5                                                                                                                 | CANH, CANL Modul-K3                                  |

## Andere Händler

| Teil                   | Menge | Link                                                                                                                                                     | Hinweis                                                                           |
|------------------------|-------|----------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------|
| TC4428CPA              | 2     | [RS 207-0196](https://de.rs-online.com/web/p/gate-treiber/2070196)                                                                                       | falls Reichelt ihn nicht führt                                                    |
| JBD SP04S010A (U11)    | 1     | [JBD-Produktseite](https://jbdbms.com/products/sp04s010a)                                                                                                | 3S Li-ion, 20 A, UART; Zubehör und Lieferumfang bestätigen lassen                  |
| Pololu D30V30MAS (U14) | 1     | [Botland 4875](https://botland.de/abwartswandler/26482-d30v30mas-abwartswandler-42v-15v-3a-pololu-4875-5904422387778.html)                               | einstellbar, auf 5,2 V stellen                                                    |
| Ladegerät FY1261000    | 1     | [ENERpower 3S 1 A](https://enerprof.de/products/1a-ladegerat-3s-fur-li-ion-akkus-10-8v-11-1v-wall)                                                      | 12,6 V, 1 A, DC 5,5 × 2,1 mm                                                      |
| Ladeadapter DC5521–XT60 | 1    | [eBay 317012292496](https://www.ebay.de/itm/317012292496)                                                                                                | Angebot mit zwei Stück, Polung messen                                             |
| INA226-Modul           | 1     | [CJMCU-226 bei OpenELAB](https://openelab.io/de/products/ina226-voltage-and-current-module-cjmcu-226-monitor)                                            | Shunt auf dem Modul nachmessen                                                    |
| Shunt R43              | 1     | [Isabellenhütte PBV 0,01 bei Conrad](https://www.conrad.de/de/messwiderstand-001-10-w-l-x-b-x-h-22-x-4-x-17-mm-isabellenhuette-pbv-001-1-st-447323.html) | 4-Leiter, etwa 27 Euro                                                            |
| DEUTSCH DTM, 2-polig   | 4     | [Kalitec KALI-1402](https://www.kabelschuhe-shop.de/Kalitec-KALI-1402)                                                                                   | X15: je Set Stift- und Buchsengehäuse, Haltekeile, je zwei Kontakte               |
| HC-SR04P               | 1     | Suche HC-SR04P                                                                                                                                           | mit P, der HC-SR04 braucht 5 V                                                    |
| LDR GL5528             | 1     | Suche GL5528                                                                                                                                             | BerryBase oder Reichelt                                                           |
| IRF4905, Ersatz        | 2     | [Digi-Key IRF4905PBF](https://www.digikey.de/en/products/detail/infineon-technologies/IRF4905PBF/812139)                                                 | nur wenn Reichelt nicht hat                                                       |
| IRLZ44N, Ersatz        | 2     | [Digi-Key IRLZ44NPBF](https://www.digikey.de/en/products/detail/infineon-technologies/IRLZ44NPBF/811808)                                                 | nur wenn Reichelt nicht hat                                                       |
| F22, Bourns MF-R010    | 1     | [Digi-Key MF-R010](https://www.digikey.com/en/products/detail/bourns-inc/MF-R010/259959)                                                                 | PTC 0,1 A in X21/9, Vorschlag                                                     |

Später: Drehzahlgeber, wenn die Untersetzung des Motors feststeht.

Der PBV ist teuer. Weil R43 ohnehin kalibriert wird, reicht auch ein günstiger bedrahteter Widerstand mit \qty{10}{\milli\ohm} und mindestens \qty{1}{\watt} (Annahme).

## Aus der früheren Abfrage

Diese Angaben standen in der ersten Fassung dieser Datei und sind nicht neu geprüft:

- TC4428CPA bei RS: 1,92 Euro je Stück mit Mehrwertsteuer.
- Der HC-SR04 ohne P kostet bei BerryBase 1,49 Euro und braucht \qty{5}{\volt}. Für den Sensorknoten passt nur der HC-SR04P.
- Das CAN-Modul gibt es auch beim Hersteller Soldered für 17,95 Euro, laut Shopseite mit 105 Stück im EU-Lager. Das ist der Ausweg, falls der Termin bei Reichelt zu spät liegt.

## Quellen

- [Soldered CAN Transceiver MCP2518FD](https://soldered.com/products/can-transceiver-mcp2518-board)
- [Reichelt, Gruppe Schottkydioden](https://reichelt.de/Schottkydioden/2/index.html?ACTION=2&GROUPID=8529)
- [DigiKey, TDK B57500M0103A005](https://www.digikey.tw/en/products/detail/epcos-tdk-electronics/B57500M0103A005/739868)
- [JBD SP04S010A, Li-ion-Datenblatt A01](https://cdn-files.myshopline.com/file/store/1720492677212/JBD-SP04S010A-Li-ion-A01-English-ver-5.pdf)
- [Pololu D30V30MAS, Produktseite 4875](https://www.pololu.com/product/4875)
- [TE, DEUTSCH DTM](https://www.te.com/en/products/connectors/automotive-connectors/intersection/deutsch-dtm-connectors.html)
- Bis 21.11.2026: [DALY Smart BMS 3S 12V 30A, Anleitung](https://manuals.plus/asin/B095H543RR)

## Leitungsverzeichnis und Planstand vom 21.11.2026

Die sechs SVGs zeigen das Funktionsschaltbild oben und den zugehörigen Auszug aus `Leitungsverzeichnis.csv` darunter. Die CSV ist UTF-8 mit Semikolon als Trennzeichen. Im Drucksatz folgen die Leitungsverzeichnisse auf ihr Schaltbild. Das letzte Blatt enthält den KiCad-Export der Knotenplatine aus der Vorlage. Der Bestückungsplan hat weiterhin seinen eigenen Maßstab 1:1.

### Kennzeichnung im Projekt

- Die Spalten **Start** und **Ziel** bezeichnen die beiden Anschlussstellen. **Beschriftung** steht an beiden Aderenden. Gleichnamige Abzweige lassen sich anhand der Stecker- und Pinangaben unterscheiden. Beide Hälften jedes X15 tragen den Knotenzusatz und die Kennzeichnung „5 V“. An X15 ist Kammer 1 Plus und Kammer 2 der Rückleiter. Der Sollwert von U14 beträgt laut Entwurf 5,2 V.
- 3V3, 5V_EXT, P_FUSED und P_LOAD sind verschiedene Netze. P_FUSED liegt hinter F21, P_LOAD hinter dem Strommesswiderstand. Das Kürzel 0V_P bezeichnet den Rückleiter auf der geschützten Seite. B_MINUS liegt auf der Zellseite. Die Farben im gezeichneten Schaltbild dienen der Lesbarkeit, die Spalte Aderfarbe gilt für den Kabelbau.
- Weiß/Blau für CAN_H/CAN_L und Schwarz für den CAN-Bezug übernehmen die Zuordnung des Beckhoff ZB5200. Am eigenen Modul entscheiden die Aufdrucke CANH und CANL. Das Datenpaar wird verdrillt. In der Vierknotenversion führt J3 den Busbezug. Beide J3-Klemmen liegen auf GND, die Ein-/Ausgangszuordnung ist Projektwahl. [Beckhoff, Kabelvarianten und Farben](https://infosys.beckhoff.com/content/1031/cx805x_hw/2037601547.html)
- DIN EN 60204-1 behandelt die elektrische Ausrüstung von Maschinen. Für diesen Kleinspannungs-Lernaufbau dient die Identifizierbarkeit an jedem Anschluss als Orientierung. Grün-Gelb bleibt für den Schutzleiter reserviert. Rot für Akkuplus, Rot/Weiß für die externe 5-V-Versorgung, Schwarz für projektiertes 0 V und Violett für 3,3 V sind Festlegungen dieses Aufbaus. Eine Konformitätsbewertung ist nicht Bestandteil der Zeichnung. [DIN EN 60204-1:2026-06](https://www.dinmedia.de/de/norm/din-en-60204-1/400530593) · [DKE zur Kennzeichnung von Leiterenden](https://www.dke.de/de/arbeitsfelder/industry/normenhinweise/kennzeichnung-von-leiterenden)
- Beim grauen Flachband ist der rote Rand für Pin 1 vorgesehen. Die Etiketten an beiden Steckern tragen die jeweilige Anschlussbezeichnung. Die Pinzuordnung 1:1 kennzeichnet hier auch Steuer-, Rückmelde- und Versorgungsadern. Bei einzelnen Adern gelten die Farben der jeweiligen Tabellenzeile.
- Bei den JBD-Leitungen (Zellmesskabel, Fühler, UART) gilt die gelieferte Ausführung, in der Tabelle als Herstellerader gekennzeichnet. Die Pinnummern von J1, J4 und RT2 stammen aus dem Datenblatt A01, Abschnitt 7.1. BMS_TX/BMS_RX dokumentieren die Richtung. Die Trennschaltung und die Pegel sind offen. Auf der XIAO-Seite führt J5/4 (D5/RX) das Empfangssignal und J5/3 (D4/TX) das Sendesignal.
- NC bezeichnet eine unbelegte Position. Die Angaben zu Start und Ziel eines NC-Kontakts beschreiben ausschließlich die Position im durchgehenden 1:1-Flachband. Die Kupferverbindungen auf den Platinen sind im Schaltbild dargestellt.

### Entwurfsfestlegung für J43 und JBD-UART

**Raumtemperaturfühler RT41:** J43 ist die zweipolige Klemme auf der Sensorplatine. Pad 1 (Grau, NTC_RAUM) liegt am Messknoten R44 / ADS1115 A0. Pad 2 (Schwarz, NTC_0V) führt Sensormasse 0V_P. Die spätere Footprint-Zuordnung und der Bestückungsdruck übernehmen diese Nummerierung. Am externen NTC sind die beiden Anschlüsse gleichwertig. Rechnerischer Prüfwert bei 3,3 V und zwei Widerständen von je 10 kΩ: 1,65 V an J43/1 gegen J43/2. Beim Erwärmen sinkt dieser Wert. Der BMS-Fühler RT11 ist ein separater Stromkreis.

**JBD SP04S010A (seit 21.11.2026 statt Daly R05J):** Das Datenblatt Li-ion A01 nennt in Abschnitt 7.1 den UART an J4 (HY2.0-4P: 1 GND, 2 RXD, 3 TxD, 4 VDD) und schreibt, dass GND auf B− liegt und der UART nicht getrennt ist. Der Hinweis nennt die Buchse „J5-UART“, in der Tabelle ist J5 RS485: an der gelieferten Platine prüfen. Pegel und Spannung an VDD fehlen. Der XIAO-seitige Funktionsweg steht fest. Weil der Bezug B− ist, braucht der auf P− versorgte Knoten galvanische Trennung, damit der Datenanschluss den BMS-Schaltpfad nicht überbrückt. U12/U13 sind eine Entwurfsoption, deren Beschaltung noch auszulegen ist. Schnittstelle 9600 Bd, 8N1 (Abschnitt 4.9). [JBD-Datenblatt Li-ion A01](https://cdn-files.myshopline.com/file/store/1720492677212/JBD-SP04S010A-Li-ion-A01-English-ver-5.pdf)

### Lastführung und Masseschutz der Aktorplatine, Hülse an Modul-H2

**Festlegung (Nutzer, 21.11.2026):** Brücke und H4 laufen über J22 + und J22 −, zusammen bis \qty{8}{\ampere} Dauerlast. F21 hat \qty{10}{\ampere}, vorher \qty{7,5}{\ampere}. X21 führt nur Steuerleitungen und Daten. Einen Bremszustand hat die Brücke nicht: Sind beide Signale gleich, sperren alle vier MOSFET und der Motor läuft aus.

Offen zur Dauerlast:

- Summe an J22 einhalten: Mit der H4 (\qty{4,6}{\ampere}) bleiben der Brücke \qty{3,4}{\ampere}. Die Überwachung über die Strommessung des BMS-Knotens (0x300) ist in der Firmware festzulegen.
- Die Zellen INR18650-35E sind für \qty{8}{\ampere} dauernd angegeben, in 3S1P gilt das für den ganzen Pack: J22 und Eingang U14 zusammen (Klarstellung Nutzer, 21.11.2026). F21 mit \qty{10}{\ampere} schützt die Leitungen, nicht die Zellen. U14 zieht bei voller Last (\qty{10,4}{\watt}, \qty{90}{\percent}, \qty{9,0}{\volt}) \qty{1,28}{\ampere}, für J22 bleiben dann höchstens etwa \qty{6,7}{\ampere}. Mit der H4 (\qty{4,6}{\ampere}) bleiben der Brücke dann etwa \qty{2,1}{\ampere}.
- Leitungen hinter F21 für \qty{10}{\ampere} auslegen: P+ über J41 und J42 bis J22 und der Rückleiter mindestens \qty{1,0}{\milli\metre\squared}, besser \qty{1,5}{\milli\metre\squared}. Die Zuleitung zu U14 bekommt sonst eine eigene Sicherung.
- F21 mit \qty{10}{\ampere} im Bestand nachziehen. In `liste.md` steht der Wert seit 21.11.2026.
- Der INA226 endet bei etwa \qty{9}{\ampere}. Zwischen \qty{9}{\ampere} und dem Auslösen von F21 misst er nicht mehr richtig.
- Kühlung von Q21 bis Q24: Der IRF4905 setzt mit \qty{0,02}{\ohm} etwa \qty{1,28}{\watt} um, der IRLZ44N mit \qty{0,022}{\ohm} etwa \qty{1,41}{\watt} (Höchstwerte bei \qty{25}{\celsius}). Ohne Kühlkörper sind das bei \qty{62}{\kelvin\per\watt} rund \qtyrange{80}{90}{\kelvin} Übertemperatur, im warmen Zustand mehr. Kühlkörper vorsehen, die Kühlfahnen liegen auf Drain.
- Leiterbahnen im Layout der Aktorplatine: bei \qty{35}{\micro\metre} Kupfer rund \qty{3,5}{\milli\metre} Breite für \qty{20}{\kelvin} Erwärmung (IPC-2221, Abschätzung), besser Flächen.
- Rückleiter J22 −: Richtwert höchstens \qty{12}{\milli\ohm}, das sind \qty{0,1}{\volt} bei \qty{8}{\ampere}. Mit \qty{1,5}{\milli\metre\squared} reicht das bis etwa \qty{0,8}{\metre}.

**Masseschutz F22:** Der Laststrom von Motor, Lampen und H4 fließt über J22 − zurück. Die Ader X21/9 des Flachbandkabels ist nur der Bezug der Steuersignale. Auf der Aktorplatine liegt sie über die rückstellende Sicherung F22 an der Masse der Platine. Löst sich J22 −, begrenzt F22 den Strom über das Flachbandkabel. Vorschlag für F22: Bourns MF-R010 mit \qty{0,1}{\ampere} Haltestrom, \qty{0,2}{\ampere} Auslösestrom, \qty{60}{\volt} und \qtyrange{2,5}{7,5}{\ohm} Widerstand (Datenblatt MF-R, Recherche von Claude im Chat, 21.11.2026, im Projekt nicht abgelegt). [Bourns MF-R010 bei DigiKey](https://www.digikey.com/en/products/detail/bourns-inc/MF-R010/259959)

Offen zu F22:

- Typ festlegen und Datenblatt ablegen. In `liste.md` steht F22 seit 21.11.2026 als Vorschlag.
- Spannung zwischen J22 − und X21/9 bei Volllast messen. Richtwert unter \qty{0,1}{\volt}, ab etwa \qty{0,25}{\volt} kann F22 im Betrieb auslösen.
- Fehlerfall prüfen: J22 − abziehen, Last einschalten. F22 löst aus, das Flachbandkabel bleibt kalt.
- Pegel an X21 bei ausgelöster F22 bewerten. Die Masse der Aktorplatine liegt dann bis etwa \qty{12}{\volt} über der des Knotens. Die Ströme in die Signalleitungen begrenzen R34, R35, R38, R40 und die \qty{330}{\ohm} der Knotenplatine (Abschätzung: einige Milliampere je Leitung).

**Hülse an Modul-H2:** Die Abstandshülse ist optional (Anforderungen F5): Hülse DI 10MM mit Unterlegscheibe M3, \qty{1,0}{\milli\metre} dick, Außendurchmesser \qty{7}{\milli\metre}, zwischen Hülse und Trägerplatine. Die Platine hält um Modul-H2 eine Sperrfläche mit \qty{3,50}{\milli\metre} Radius auf beiden Lagen frei. Modul-H1 bleibt frei. Die Bestellliste der Knotenplatine gilt unverändert.

Abstände von der Lochmitte, gemessen an `knoten/CAN_Lernpruefstand.kicad_pcb` (Claude, 21.11.2026):

| Loch                     | Lage  | Kupfer         | Abstand ab               |
|--------------------------|-------|----------------|--------------------------|
| Modul-H2 (3,5 \| 51,05)  | unten | GND-Fläche     | \qty{3,50}{\milli\metre} |
| Modul-H2 (3,5 \| 51,05)  | unten | Bahn INT       | \qty{5,61}{\milli\metre} |
| Modul-H2 (3,5 \| 51,05)  | oben  | Pad J4/6 (INT) | \qty{6,98}{\milli\metre} |
| Modul-H1 (35,5 \| 51,05) | unten | GND-Fläche     | \qty{1,90}{\milli\metre} |
| Modul-H1 (35,5 \| 51,05) | unten | Bahn 3V3       | \qty{2,40}{\milli\metre} |
| Modul-H1 (35,5 \| 51,05) | oben  | Bahn LED/D0    | \qty{2,46}{\milli\metre} |
| Modul-H1 (35,5 \| 51,05) | oben  | Pad J2/6 (nCS) | \qty{3,28}{\milli\metre} |

**Korrektur (21.11.2026):** Eine frühere Fassung dieses Abschnitts verlangte an Modul-H2 eine isolierte Hülse mit Scheibe höchstens \qty{5}{\milli\metre} und Kunststoffschraube. Grund waren Abstände aus den Gerber-Daten (Prüfung von Claude im Chat), die zu Modul-H1 gehören, nicht zu Modul-H2. An H1 bis H4 sind \qty{2,89}{\milli\metre} auf beiden Lagen frei, unten beginnt dort die GND-Fläche.

**Kennzeichnung:** Im Plan der Knotenplatine sind die Rahmen mit dem Feld „NEU“ und die zugehörige Legende entfernt. Die Liste der Änderungen gegenüber V0.1 bleibt stehen.

### Schaltpläne neu erzeugen

Im entpackten Ordner ausführen. Für die SVGs genügt Python 3. Für den PDF-Drucksatz werden außerdem Inkscape im Suchpfad und das Python-Paket PyMuPDF benötigt.

```bash
python3 gen_schaltplansatz.py --nur-svg
python3 gen_schaltplansatz.py
```

Jeder Einzelgenerator akzeptiert weiterhin den Ausgabe-SVG-Pfad als Argument. Die Spalte Plan steuert, in welchen Schaltplänen eine Zeile erscheint. Für den Zweiknotenplan verwendet das Skript die mitgelieferte Zeichnung aus dem Ordner vorlagen.
