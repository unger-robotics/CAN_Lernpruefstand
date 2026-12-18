---
titel: CAN-Lernprüfstand – Anforderungen an die Trägerplatine
typ: anforderungen
tags: [can, kicad, platine, esp32s3, mcp2518]
verwandt: []
status: freigegeben
datum: 2026-11-21
---

# CAN-Lernprüfstand – Anforderungen an die Trägerplatine

> [!warning] Stand V0.2 (15.11.2026), Fertigungsfreigabe am 21.11.2026
>
> **Fertigungsfreigabe vom Nutzer am 21.11.2026** für `knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip`, SHA-256 `4109d840…a910` (Abschnitt „Fertigung“, `knoten/reports/ABNAHME.md`). Bestellt wird von Hand nach `doku/bestellung/knoten_v0.2/Anleitung-Bestellung.md`.
>
> Dieses Dokument beschreibt die Knotenplatine V0.2. Grundlage: Funktionsschaltbild `doku/schaltplan/CAN-Lernpruefstand-Knotenplatine-V02-Schaltplan.svg`, Akku-BMS-Schaltbild und `doku/liste.md` (alle 15.11.2026). Eingearbeitet sind die Entscheidungen des Nutzers zu Stufe 1 vom 15.11.2026 (D1 1N5817, U14 auf \qty{5,2}{\volt}) sowie die Steckbrücke JP4 zwischen D1 und dem Netz 5V (Nutzer, 15.11.2026, eingearbeitet am 17.11.2026). Sie ersetzt die erste Betriebsregel für USB vom selben Tag. Außerhalb der Platine sitzt seit der Entscheidung des Nutzers vom 17.11.2026 in der Zuleitung zu jedem J6 der Stecker X15 (Abschnitt „Versorgung“; seit 21.11.2026 DEUTSCH DTM 2-polig, vorher AMP Superseal 1.5); die Platine ändert sich dadurch nicht.
>
> Der Auftrag `doku/Auftrag-Knotenplatine-aendern.md` bleibt unverändert. Wo er abweicht (D1 1N5819, höchstens \qty{5}{\volt} an J6, keine JP4), gelten die Festlegungen in diesem Dokument.

> [!info] Kennzeichnung der Angaben
>
> - **Vorgabe:** aus dem Schaltbild `CAN_Lernpruefstand_2x_XIAO_2x_MCP2518_16x9.svg` (Stand 11.09.2026) oder dem Hardware-Bericht zum XIAO ESP32S3 Plus (13.09.2026). Verbindlich.
> - **Beleg:** aus Herstellerunterlagen, siehe Quellen.
> - **Festlegung:** vom Nutzer am 14.11.2026 bestätigt (A1 bis A4, V1 und die Antworten F1 bis F8 zur Bauteilliste). Verbindlich.
> - **Festlegung V0.2:** vom Nutzer am 15.11.2026 festgelegt (A5, F9 bis F13), F12 und F13 um JP4 geändert (Nutzer, 15.11.2026, eingearbeitet am 17.11.2026). Verbindlich. Für J5 gilt F9, nicht F3.
> - **Annahme:** von Claude gesetzt, noch nicht bestätigt. Sammelliste am Ende.
> - **Vorschlag:** Ergänzung über das Schaltbild hinaus, darf entfallen.

> [!note] Bezeichner
>
> Bauteile des CAN-Moduls heißen in allen Dokumenten zum Lernprüfstand „Modul-“ und Bezeichner, zum Beispiel Modul-K1, Modul-JP1 oder Modul-R1. Bezeichner ohne diesen Vorsatz gehören zur Trägerplatine (Festlegung F1).

## Zweck

Die Trägerplatine ersetzt die Einzelverdrahtung eines CAN-Knotens im Lernprüfstand durch feste Leiterbahnen. Ein Knoten besteht aus einem XIAO ESP32-S3, einem CAN-Modul DEBO CAN MCP2518, einer roten LED und einem Taster.

Der Prüfstand dient dem Lernen am Schreibtisch: Firmware aufspielen, Botschaften senden und empfangen, am Bus messen. Für den Einbau ins Fahrzeug ist er nicht gedacht.

## Aufbau

**Festlegung A1:** Entworfen wird eine Platine für einen Knoten. Sie wird baugleich mindestens zweimal bestückt, einmal als Knoten A und einmal als Knoten B.

Gründe:

- Es ist nur ein Knoten zu entwerfen und zu prüfen.
- Die Mindestmenge des Fertigers liefert Ersatz und weitere Knoten für einen größeren Bus.
- Die Busleitung zwischen den Knoten bleibt sichtbar und zugänglich.

**Festlegung A5 (Nutzer, 15.11.2026):** Der Prüfstand bekommt vier Knoten: BMS, Sensor, Aktor und Dashboard. Jeder sitzt auf einer unveränderten, baugleichen Knotenplatine V0.2. Die Knoten unterscheiden sich nur in dem, was an J5 angeschlossen ist, und darin, ob JP2 und JP3 gesteckt sind. Der Busabschluss (Modul-JP1) bleibt nur am BMS- und am Dashboard-Knoten geschlossen.

```text
            +-------------------+   SPI, INT   +--------------------+
 USB-C ---> |  XIAO ESP32-S3    | <----------> |  DEBO CAN MCP2518  | --- Schraubklemme
 (Flashen)  |                   |   5V, GND    |                    |     CANH, CANL
            +-------------------+ <----+-----> +--------------------+
              |    |     |  D4..D7     |  5V
              D0   D1    |            JP4 (Steckbrücke)
              |    |     |             |  5V_D1
              |    |     R5..R8      D1 (1N5817) <-- J6 (5V_EXT, GND) <-- Wandler U14 am 12-V-Akku
             JP2  JP3    |
              |    |     J5 Wannenstecker 2 x 5 (D0, D1 über R3, R4; D4..D7; GND; 3V3)
        LED1 + R1  S1 + R2
```

## Vorgegebene Bauteile

| Bauteil | Angabe | Herkunft |
|--------------------|----------------------------------------------|-----------|
| XIAO ESP32-S3 oder XIAO ESP32-S3 Plus (Seeed) | \qty{21}{\milli\metre} $\times$ \qty{17,8}{\milli\metre}; genutzt werden nur die 14 Randanschlüsse 5V, GND, 3V3 und D0 bis D10 in 2 $\times$ 7 Kontakten, Raster \qty{2,54}{\milli\metre}, Reihenabstand \qty{15,24}{\milli\metre} (Beleg S5) | Vorgabe, Beleg |
| DEBO CAN MCP2518 (Soldered 333020) | \qty{38}{\milli\metre} $\times$ \qty{22}{\milli\metre}; Controller MCP2518FD mit Transceiver ATA6561; zwei 1 $\times$ 6-Stiftleisten Modul-K1 und Modul-K2 mit Reihenabstand \qty{19,00}{\milli\metre}; CANH und CANL an der zweipoligen Schraubklemme Modul-K3 (Belege S1, S2) | Vorgabe, Beleg |
| LED1, rot | Anode an R1, Kathode über JP2 an D0 (seit V0.2) | Vorgabe, Bezeichner Festlegung F1, JP2 Festlegung F11 |
| R1 | \qty{3,9}{\kilo\ohm} | Vorgabe |
| R2 | \qty{10}{\kilo\ohm} | Vorgabe |
| S1 | Taster, Schließer | Vorgabe |

**Festlegung A2:** XIAO und CAN-Modul werden in Buchsenleisten gesteckt und nicht eingelötet. So bleiben beide tauschbar, und die Platine passt für die Standard- und die Plus-Variante des XIAO. Beide vorhandenen XIAOs haben direkt eingelötete Stiftleisten. Die Aufnahme für den XIAO hat deshalb 2 $\times$ 7 Kontakte mit \qty{15,24}{\milli\metre} Reihenabstand (Beleg S5).

Die gewählten Teile stehen im Abschnitt „Bauteilliste“.

## Verbindungen je Knoten

Diese Tabelle ist verbindlich und darf nicht geändert werden. Die Firmware in `automatisiertes-fahren/Code/esp32s3` baut auf dieser Belegung auf. Die Spalte „Modul-Kontakt“ ist am 14.11.2026 ergänzt worden (Festlegung F4).

| Netz | XIAO-Pin | GPIO | Modul-Pin | Modul-Kontakt | Richtung |
|-------|----------|------|-----------|---------------|----------------------|
| 5V | 5V | – | VCC | K2-1 und K1-1 | Versorgung des Moduls |
| GND | GND | – | GND | K2-2 und K1-2 | Bezugspotenzial |
| SCK | D8 | 7 | SCK | K2-3 | XIAO an Modul |
| MOSI | D10 | 9 | SDI | K2-5 | XIAO an Modul |
| MISO | D9 | 8 | SDO | K2-4 | Modul an XIAO |
| nCS | D3 | 4 | NCS | K2-6 | XIAO an Modul |
| INT | D2 | 3 | INT | K1-5 | Modul an XIAO |

Die Zuordnung von D-Nummer und GPIO stimmt in Schaltbild und Hardware-Bericht überein. Das Schaltbild nennt den Versorgungspin des Moduls 5V, Soldered beschriftet ihn mit VCC. Modul-K2-1 und Modul-K1-1 sind auf dem Modul verbunden, ebenso Modul-K2-2 und Modul-K1-2 (Beleg S3). Die Trägerplatine schließt trotzdem beide Kontakte an.

**LED (Vorgabe):** 3V3 an R1, R1 an die Anode von LED1, Kathode an D0 (GPIO1). Die LED ist aktiv LOW und leuchtet, solange D0 auf LOW liegt. Sie hängt an 3V3, nicht an 5V.

**Taster (Vorgabe):** 3V3 an R2, R2 an D1 (GPIO2). S1 schaltet D1 gegen GND. Offen liegt HIGH an, gedrückt LOW. Der interne Pull-up bleibt aus.

**Festlegung F11 (Nutzer, 15.11.2026): Steckbrücken JP2 und JP3.**

- JP2 liegt zwischen der Kathode von LED1 und D0. JP3 liegt zwischen dem Knoten R2/S1 und D1.
- Ausführung: Stiftleiste 1 $\times$ 2, Raster \qty{2,54}{\milli\metre}, mit Kurzschlussbrücke.
- Gesteckt arbeiten LED und Taster wie oben beschrieben. Gezogen sind D0 und D1 frei für J5; mit JP3 hängt dann auch R2 nicht mehr an D1.
- Die Bezeichner beginnen bei JP2, weil Modul-JP1 auf dem CAN-Modul sitzt.

**Nicht belegte Anschlüsse:**

- Am CAN-Modul bleiben Modul-K1-3 (INT1), Modul-K1-4 (INT0) und Modul-K1-6 (CLKO) unbeschaltet.
- D4, D5, D6 und D7 des XIAO sind nur über R5 bis R8 an J5 geführt (F10). D0 und D1 gehen zusätzlich über R3 und R4 an J5.
- J5-7 und J5-8 bleiben unbeschaltet und sind im Schaltplan als nicht verbunden markiert (F9).
- Die BAT-Pads des XIAO bleiben frei (F13).

**Hinweis zu D2:** GPIO3 ist ein Strapping-Pin, er wählt beim Reset die JTAG-Signalquelle (Beleg). Mit den eFuses im Werkszustand wird GPIO3 dabei ignoriert, INT am Pin ist also unkritisch (Beleg S6). An das Netz INT kommen trotzdem keine weiteren Bauteile und keine zusätzlichen Pull-Widerstände.

## Versorgung

**Festlegung F13 (Nutzer, 15.11.2026, ergänzt mit den Entscheidungen zu Stufe 1 am 15.11.2026, Betriebsregel durch JP4 ersetzt (Nutzer, 15.11.2026, eingearbeitet am 17.11.2026)):**

- Im Betrieb bekommt jeder Knoten seine Versorgung über J6. Sie kommt aus einem Wandler außerhalb der Platine am 12-V-Akku des Prüfstands (U14 im Akku-BMS-Plan).
- USB dient zum Flashen und reicht weiter allein zur Versorgung.
- Eingespeist wird nur über D1 und JP4 (F12). D1 verhindert, dass USB-Spannung aus dem Knoten in den Kabelbaum und in andere Knoten fließt. JP4 trennt J6 und D1 vom Netz 5V.
- Die Netze 5V der Knoten werden nicht direkt verbunden. Der Kabelbaum verbindet nur die Klemmen J6, je Knoten über einen Stecker X15 (Entscheidung Nutzer, 17.11.2026).
- An J6 liegen \qtyrange{5,05}{5,25}{\volt}, Sollwert am Wandler \qty{5,2}{\volt}. Die \qty{12}{\volt} des Akkus kommen nie an J6 und nie an die BAT-Pads des XIAO. Die BAT-Pads bleiben frei.
  - Begründung (Nutzer): Mit dem 1N5817 braucht die WLAN-Spitze mindestens \qty{4,96}{\volt} an J6 (S8). Mit dem Rechenwert für JP4 sind es \qty{5,01}{\volt} (S8, 17.11.2026). Nach oben gilt die Grenze, die auch USB einhält; der ATA6561 arbeitet bis \qty{5,5}{\volt}.
- Auf der Platine sitzt weiter kein Spannungsregler.
- Am CAN-Modul müssen mindestens \qty{4,5}{\volt} anliegen, weil der Transceiver ATA6561 VCC = \qtyrange{4,5}{5,5}{\volt} braucht (Beleg S3). Das gilt auch bei Versorgung über J6: Spannung an J6 minus Durchlassspannung von D1 minus Spannungsfall an JP4 und auf der Leiterbahn. Rechnung in S8, geprüft wird bei der Abnahme.
- Betriebsregel (Nutzer, 15.11.2026, eingearbeitet am 17.11.2026; ersetzt die erste Regel vom selben Tag): Ein USB-Kabel steckt nur bei gezogener JP4. JP4 wird vor dem Anstecken des Kabels gezogen und erst nach dem Abziehen wieder gesteckt. Mit gezogener JP4 läuft der Knoten nur über USB. Grund: S9. Zum Flashen wird JP4 gezogen, nicht X15 (Nutzer, 17.11.2026; Grund damals die 10 Steckzyklen des Superseal, für den DTM sind die Steckzyklen nicht belegt).
- Bei Verpolung an J6 sperrt D1, der Knoten bleibt aus, mit gesteckter wie mit gezogener JP4. Weil GND der Knoten über J3 verbunden ist, schließt eine verpolte Zuleitung zu J6 aber den Wandler über die GND-Leitungen kurz (Wege unter „Verpolung“).
- Unverändert: kein Einbau ins Fahrzeug, keine Versorgung aus dem Bordnetz, keine galvanische Trennung.

**Verpolung, geprüft an den Schaltbildern vom 15.11.2026 (Claude):** Die Aussage in F13 stimmt. Verpolt liegt J6-1 an Minus von U14 (P-) und J6-2 mit dem GND des Knotens an Plus. D1 sperrt mit höchstens \qty{5,25}{\volt} (VRRM \qty{20}{\volt}, Nr. 33 S. 2), das Netz 5V bleibt ohne Spannung. Steckt entgegen F13 zugleich JP4 mit USB-Kabel, sind es bis \qty{10,5}{\volt} (S8). Kurzgeschlossen wird U14 über jede weitere Verbindung vom GND dieses Knotens nach P-:

- J3 und die GND-Ader des Busses zu den anderen Knoten, deren J6-2 am Minus des Kabelbaums liegt,
- J5-9 und das Flachbandkabel zur Aktor- oder Sensorplatine, deren Masse P- ist (Akku-BMS-Schaltbild),
- die GND-Ader eines gesteckten USB-Kabels, wenn am selben Rechner ein zweiter Knoten steckt.

Diese drei Wege gelten für einen einzeln verpolten Knoten. Der Ort des verpolsicheren Steckers ist nicht mehr offen: X15 sitzt in der Zuleitung zu jedem der vier J6 (Entscheidung Nutzer, 17.11.2026, unten). Alle vier Knoten sind zugleich verpolt, wenn die beiden Leiter schon an U14 vertauscht sind. Dann entfällt der Weg über J3, denn GND aller Knoten liegt auf demselben Potential. Der Weg über J5-9 bleibt. Einschätzung (Claude) zum Weg über USB: Zwei Knoten am selben Rechner sind dann ebenfalls gleich verpolt und schließen über ihn nichts kurz. Kurzgeschlossen wird U14 über USB nur, wenn der Rechner auf anderem Weg mit P- verbunden ist, etwa über die Masse eines Messgeräts.

Ohne jede dieser Verbindungen bleibt der verpolte Knoten nur aus. Den Kurzschlussstrom begrenzt allein U14; er fließt über die GND-Fläche zwischen J6 und J3 bzw. J5 und über die Ader an J3.

- U14 ist seit 21.11.2026 ein Pololu D30V30MAS (Art. 4875, `bms/CAN_Akku_BMS_Bauteile_und_Links.md`). Pololu nennt Überstrom- und Kurzschlussschutz, Übertemperaturabschaltung und Verpolschutz am Eingang bis \qty{40}{\volt}, aber keinen Wert für die Strombegrenzung (Produktseite 4875, abgerufen 21.11.2026, nicht abgelegt). Der Kurzschlussstrom bleibt damit unbelegt. Bis 21.11.2026 stand hier der LM2596 (TI: \qtyrange{3,6}{6,9}{\ampere}, typisch \qty{4,5}{\ampere}).
- Einschätzung (Claude): Ein Kontakt des Wannensteckers ist für \qty{1}{\ampere} angegeben (Nr. 34, „Current Rating: 1A AC,DC“). Läuft der Kurzschluss über J5-9 und das Flachbandkabel, liegt der Strom also deutlich darüber. J3 ist für \qty{17,5}{\ampere} angegeben (Nr. 28).
- Eine Sicherung im 5,2-V-Abgang von U14 hat der Nutzer geprüft und verworfen (15.11.2026, `doku/liste.md`). Der Schutz bleiben die verpolsicheren Stecker X15 und die Messungen an jedem X15 vor dem ersten Anstecken (Abnahme).

**Stecker X15 für 5 V (Entscheidung Nutzer, 17.11.2026; Typ geändert vom Nutzer am 21.11.2026):**

- Ort: Der verpolsichere Stecker für 5 V sitzt in der Zuleitung zu jedem der vier J6, Kabel an Kabel, und heißt X15. Die Platine ändert sich nicht, J6 bleibt die Klemme.
- Typ: DEUTSCH DTM, 2-polig, als Set Kalitec KALI-1402 (je Set Stift- und Buchsengehäuse, zwei Haltekeile, zwei Stift- und zwei Buchsenkontakte), Leiter \qty{0,75}{\milli\metre\squared} (Entscheidung Nutzer, 21.11.2026, `bms/CAN_Akku_BMS_Bauteile_und_Links.md`). Bis 21.11.2026 AMP Superseal 1.5. Ein XT60 scheidet aus, weil die Akkus des Nutzers XT60 tragen; am Prüfstand sitzt ein XT60 nur an der Ladebuchse X13.
- Buchsenkontakte am Kabelbaum, Stiftkontakte am Anschlussstück des Knotens. Kammer 1 ist Plus und führt zu J6-1, Kammer 2 ist Minus und führt zu J6-2 (beides Vorschlag Claude, 17.11.2026).
- Für 5 V wird kein XT60 verwendet. Der DTM 2-polig ist am Prüfstand nur für 5 V da. Beide Hälften jedes X15 werden mit „5 V“ beschriftet (Abnahme).
- Die Knoten werden weiter nur bei Bedarf vom Kabelbaum genommen. Zum Flashen wird JP4 gezogen, nicht X15 (F13).
- Belege, nicht abgelegt (Recherche Claude, 21.11.2026; Fundstellen unter „Quellen“): TE nennt für DTM Kontakte der Größe 20 mit \qty{7,5}{\ampere} Dauerstrom und Leiter \qtyrange{0,35}{2,5}{\milli\metre\squared} (AWG 22 bis 14). Kalitec nennt für KALI-1402 \qtyrange{0,35}{1,5}{\milli\metre\squared}, IP6K9K und IP68. Steckzyklen und Kontaktwiderstand sind nicht belegt; sie stehen vermutlich in der TE-Produktspezifikation 108-151010 (nicht gelesen). Die Rechnung in S8 enthält keinen Wert für X15.
- X15 liegt vor J6. Die Grenzen \qtyrange{5,05}{5,25}{\volt} aus F13 gelten weiter an J6, die Rechnung in S8 ändert sich nicht.

**Festlegung F12 (Nutzer, 15.11.2026; JP4: Nutzer, 15.11.2026, eingearbeitet am 17.11.2026): Einspeisung J6, D1 und JP4.**

- Stromlauf: J6-1 (Netz 5V_EXT), D1, Netz 5V_D1, JP4, Netz 5V (5V-Pin des XIAO, VCC des CAN-Moduls).
- J6: Klemme 2-polig, gleiche Bauart wie J3. Pin 1 = 5V_EXT, Pin 2 = GND.
- D1: Schottky-Diode 1N5817, DO-41 (bis zur Entscheidung vom 15.11.2026 1N5819; Gehäuse und Footprint gleich). Anode an J6-1 (Netz 5V_EXT), Kathode am Netz 5V_D1 (in diesem Dokument bis 17.11.2026 direkt am Netz 5V).
- JP4: Steckbrücke, Stiftleiste 1 $\times$ 2 mit Kurzschlussbrücke, gleiches Symbol und gleicher Footprint wie JP2 und JP3 (Nr. 19, Nr. 35). Pin 1 am Netz 5V_D1 (Seite D1), Pin 2 am Netz 5V. Gesteckt läuft der Knoten aus J6, gezogen sind J6 und D1 vom Netz 5V getrennt.
- 5V_EXT und 5V_D1 gehören in die Netzklasse Versorgung.

Außerdem gilt:

- Der 5V-Pin des XIAO liegt direkt am VBUS der USB-Buchse, ohne Diode (Beleg S9). Er versorgt nur das eigene CAN-Modul (Vorgabe).
- 3V3 kommt vom Regler auf dem XIAO und speist LED1, den Pull-up R2 und J5-10. Abschätzung von Claude: LED1 und R2 zusammen bleiben unter \qty{1}{\milli\ampere}. Was an J5-10 hängt, ist offen.
- Strom am Netz 5V je Knoten: im Mittel etwa \qty{0,13}{\ampere}, in der WLAN-Spitze bis etwa \qty{0,45}{\ampere} (S10, als Rechenwerte bestätigt vom Nutzer, 15.11.2026). D1 (\qty{1,0}{\ampere}), JP4 (\qty{3,0}{\ampere}, S11) und Leiterbahnen mit \qty{0,5}{\milli\metre} reichen (S10).

> [!warning] Befund S9: USB und J6 gleichzeitig
>
> Weil der 5V-Pin direkt am VBUS der USB-Buchse liegt, schützt D1 nur in eine Richtung: USB-Spannung gelangt nicht in den Kabelbaum. Umgekehrt gelangt die Spannung aus J6 bei gesteckter JP4 über D1 auf die VBUS-Ader eines gesteckten USB-Kabels, bei eingeschaltetem Rechner fließen bis etwa \qty{0,5}{\ampere} in dessen USB-Anschluss (Einschätzung). Die Fälle stehen in S9. Entscheidung (Nutzer, 15.11.2026, eingearbeitet am 17.11.2026): Die Steckbrücke JP4 trennt J6 und D1 vom Netz 5V, ein USB-Kabel steckt nur bei gezogener JP4 (F12, F13). Sie ersetzt die erste Betriebsregel vom selben Tag, die nichts trennte.

## CAN-Bus

- **Beleg:** CANH und CANL liegen an der Schraubklemme Modul-K3. In der Anschlussliste der Stiftleisten kommen sie nicht vor. Die Klemme ist zweipolig, GND führt sie nicht (Beleg S2).
- **Festlegung A3:** Der Bus bleibt ein verdrilltes Adernpaar von Schraubklemme zu Schraubklemme und läuft nicht über die Trägerplatine. Auf der Platine sitzt dafür nur eine GND-Klemme.
- **Vorgabe:** GND wird als dritte Ader mitgeführt. Die Platine stellt dafür je Knoten die GND-Klemme J3 neben dem CAN-Modul bereit.
- **Festlegung F2:** J3 ist zweipolig, beide Pole liegen an GND.
- **Vorgabe:** Den Abschluss bildet Modul-JP1 auf beiden Modulen mit je \qty{120}{\ohm} (Modul-R1). Auf der Trägerplatine sitzt kein zusätzlicher Abschlusswiderstand. Modul-JP1 ist ab Werk offen (Beleg) und muss geschlossen werden.
- **Ergänzung:** Bei mehr als zwei Knoten bleibt Modul-JP1 nur an den beiden Enden der Busleitung geschlossen.

### CAN-Botschaften im Vier-Knoten-Aufbau

**Festlegung A6 (Nutzer, 21.11.2026):** Kennungen, Takte und Zeitüberwachung im Vier-Knoten-Aufbau (A5). Begründungen und Buslast: `doku/can_botschaften_vier_knoten.md`. Katalog: `firmware/can_4k/pruefstand_4k.dbc`.

- Classic CAN, \qty{500}{\kilo\bit\per\second}, 11-Bit-Kennungen, 8 Byte je Botschaft.
- Knotennummer n: 1 BMS, 2 Sensor, 3 Aktor, 4 Dashboard.

| Kennung | Sender    | Inhalt                                                | Takt                                          |
|---------|-----------|-------------------------------------------------------|-----------------------------------------------|
| 0x040   | Dashboard | Stoppanforderung als Zustand, Klemme 15               | \qty{100}{\milli\second}, bei Änderung sofort |
| 0x180   | BMS       | Spannung, Strom, Ladezustand, Fehler                  | \qty{100}{\milli\second}                      |
| 0x200   | Dashboard | Sollwerte Aktor: Richtung, PWM, Relais                | \qty{100}{\milli\second}                      |
| 0x280   | Aktor     | Istzustand: Ausgänge, Relais, RÜCK, Fehler            | \qty{100}{\milli\second}                      |
| 0x300   | BMS       | Strom an J22, Spannung                                | \qty{100}{\milli\second}                      |
| 0x310   | Sensor    | dunkel, Helligkeit, Abstand, Drehzahl, Raumtemperatur | \qty{100}{\milli\second}                      |
| 0x700+n | jeder     | Lebenszeichen, Softwarestand, Taster S1               | \qty{1}{\second}, S1 bei Änderung sofort      |
| 0x7E0+n | Dashboard | Diagnoseanfrage an Knoten n (UDS)                     | auf Anfrage                                   |
| 0x7E8+n | Knoten n  | Diagnoseantwort (UDS)                                 | auf Anfrage                                   |

- **Zeitüberwachung im Aktor:** Fehlt 0x040, 0x200 oder 0x300 länger als \qty{300}{\milli\second}, schaltet der Aktor alle Ausgänge ab (RECHTS, LINKS und RELAIS auf LOW) und meldet den Grund in 0x280. Fehlt 0x300, setzt er dort das Fehlerbit „Strommessung fehlt“ (Möglichkeit A, Nutzer, 21.11.2026).
- **Strom an J22:** Der Aktor liest 0x300 und schaltet über \qty{8}{\ampere} ab.
- **Packgrenze (Klarstellung Nutzer, 21.11.2026):** Die \qty{8}{\ampere} an J22 betreffen nur den Aktorzweig. Die Zellen INR18650-35E sind für \qty{8}{\ampere} dauernd angegeben, in 3S1P gilt das für den ganzen Pack: J22 und Eingangsstrom von U14 zusammen. Bei voller Last von U14 (\qty{5,2}{\volt} mal \qty{2}{\ampere}, angenommen \qty{90}{\percent} Wirkungsgrad, \qty{9,0}{\volt} am Eingang) sind das \qty{1,28}{\ampere}, für J22 bleiben dann höchstens etwa \qty{6,7}{\ampere} (`bms/CAN_Akku_BMS_Bauteile_und_Links.md`, Auslegungsgrenze). U41 misst nur J22.
- **Änderung (Nutzer, 21.11.2026):** 0x300 kommt vom BMS-Knoten, weil die Strommessung (INA226 U41, R43, J41, J42) dorthin gewandert ist. Die Raumtemperatur bleibt am Sensor und geht deshalb in 0x310 (Folge, Vorschlag Claude).
- **Zeitüberwachung im Dashboard:** Ein Knoten gilt nach drei fehlenden Lebenszeichen (\qty{3}{\second}) als abwesend.
- **Abgrenzung:** Keine Kennung liegt auf dem Laborkatalog `firmware/src/can/lab_can.dbc` (0x080 bis 0x083, 0x100 bis 0x103, 0x110 bis 0x113, 0x120, 0x121, 0x130, 0x131, 0x140, 0x141) oder auf dem Sende-Zug (0x7AA, 0x7AB).
- **Vorschlag, nicht festgelegt:** Signale und ihre Lage im Rahmen (DBC, Stand 21.11.2026).

## Mechanik

- **Festlegung F6:** Die Platine wird so klein wie sinnvoll, höchstens \qty{100}{\milli\metre} $\times$ \qty{100}{\milli\metre}.
- **Festlegung F6:** vier Befestigungslöcher H1 bis H4 für M3 in den Ecken, dazu vier Füße oder Abstandsbolzen.
- Die USB-C-Buchse des XIAO zeigt zur Platinenkante, das Kabel lässt sich frei stecken. Die Buchse ragt etwa \qty{1,5}{\milli\metre} über die Kante des XIAO hinaus (Beleg S5). Die Taster BOOT und RESET auf dem XIAO bleiben erreichbar.
- **Festlegung (Nutzer, 14.11.2026):** Die Platinenkante liegt \qty{3,5}{\milli\metre} hinter der XIAO-Kante, die USB-Buchse endet damit \qty{1,95}{\milli\metre} vor der Platinenkante. Grund: Der Aufdruck „USB“ im Footprint J1 liegt außerhalb des XIAO-Umrisses und muss auf der Platine bleiben. Der Footprint J1 wird nicht geändert.
- Modul-K3 und Modul-JP1 bleiben von der Kante her erreichbar. Modul-K3 sitzt an einer Schmalseite des Moduls, die Kabel werden von der Seite eingeführt. Modul-JP1 ist eine SMD-Lötbrücke auf der Oberseite und wird vor dem Einstecken gelötet (Beleg S1).
- **Festlegung F2:** J3 sitzt neben Modul-K3. Die Kabel beider Klemmen werden zur selben Platinenkante eingeführt.
- Der Footprint von J2 übernimmt Reihenabstand und Lochlage aus Beleg S1 exakt und ungespiegelt. Der Reihenabstand von \qty{19,00}{\milli\metre} ist kein Vielfaches von \qty{2,54}{\milli\metre}, eine Lochrasterlösung scheidet aus.
- **Festlegung F5:** Der Footprint von J2 enthält zwei Löcher mit \qty{3,2}{\milli\metre} passend zu Modul-H1 und Modul-H2. Eine optionale Abstandshülse sitzt nur an Modul-H2. An Modul-H1 kollidieren Hülse und Scheibe mit den Leistenkörpern (Bauteilliste, Platzrechnung).
- LED1 und S1 sitzen an einer Bedienkante und nicht unter Kabeln.
- Unter XIAO und CAN-Modul sitzen keine Bauteile.
- **V0.2 (Nutzer, 15.11.2026):** J5 sitzt an einer Kante, das Flachbandkabel geht frei ab. J6 sitzt an einer Kante, die Leiter werden zur Kante eingeführt. J6 sitzt getrennt von J3 und ist nicht mit J3 zu verwechseln. D1 sitzt neben J6. J6 und D1 sitzen nah am 5V-Pin des XIAO und an VCC des CAN-Moduls (Nutzer, 15.11.2026, für Stufe 3). JP4 sitzt bei D1 und J6 und bleibt erreichbar, wenn XIAO und CAN-Modul stecken. JP4 sitzt getrennt von JP2 und JP3 und ist nicht mit ihnen zu verwechseln (Nutzer, 15.11.2026, eingearbeitet am 17.11.2026). Stufe 4 nennt die Leiterbahnlänge von J6 bis Modul-VCC und rechnet den Spannungsfall damit nach (S8; Ergebnis vom 20.11.2026: \qty{43,5}{\milli\metre}, \qty{0,0427}{\ohm}). JP2 sitzt bei LED1, JP3 bei S1, R3 bis R8 bei J5 in Pinreihenfolge. USB-Kante, Modul-K3, Modul-JP1, BOOT und RESET bleiben erreichbar.
- **Platzierung V0.2 (Stufe 3, 17.11.2026, vom Nutzer freigegeben):** Platine \qty{43,11}{\milli\metre} $\times$ \qty{92,55}{\milli\metre}. J5 an der Oberkante zwischen H1 und H2, darunter R3 bis R8 liegend, um 90° gedreht, in einer Reihe, dann XIAO und CAN-Modul. J6 an der rechten Kante unter dem Modul (J3 bleibt links), D1 darunter, JP4 links daneben. JP3 links neben S1, JP2 links neben LED1, beide an der Unterkante. R1 und R2 liegend, um 90° gedreht, unter dem Modul. Die Footprints der Widerstände sind `R_Axial_…_Horizontal`, die Widerstände liegen auf der Platine. Prüfung und Kriterien für „an einer Kante“, „neben“ und „getrennt“: `knoten/reports/PLATZIERUNG.md`.
- **Entscheidungen zu Stufe 3 (Nutzer, 17.11.2026), alle Vorschläge bestätigt:**
  1. J6 sitzt an der rechten Kante unter dem Modul, die Platine ist dafür \qty{92,55}{\milli\metre} hoch.
  2. R1 und R2 sind um 90° gedreht (liegend wie R3 bis R8).
  3. Bestückungsdruck „JP2 LED“, „JP3 S1“, „JP4 5V EXT“ und „J6 5V EXT“ statt der Referenzfelder der Footprints; J5-7 und J5-8 tragen „NC“.
  4. Die Zahlen für „an einer Kante“, „neben“ und „getrennt“ bleiben als Kriterium (Claude) im Platzierungsbericht. Sie sind kein Beleg und machen die Lage nur nachprüfbar.
  5. Der Footprint `PinSocket_1x06` des alten J5 bleibt aus der Bibliothek entfernt.
- **Befund zur Bedienung, vom Nutzer so belassen (17.11.2026):** S1 sitzt zwischen JP3 (links) und JP2 (rechts). Von der Stiftmitte bis zum Körper von S1 sind es \qty{3,65}{\milli\metre} (JP3-1 und JP3-2) und \qty{3,61}{\milli\metre} (JP2-2). S1 (Omron B3F-1002) ist \qty{4,3}{\milli\metre} hoch (Nr. 10 S. 1, Bestelltabelle „Height 4.3 mm“; S. 4, Maßbild \qty{4,3}{\milli\metre} ±\qty{0,2}{\milli\metre}). Die Stiftleiste MPE 087 ragt mit Isolierkörper L = \qty{2,50}{\milli\metre} und Stift B = \qtyrange{5,20}{5,50}{\milli\metre} etwa \qtyrange{7,7}{8,0}{\milli\metre} über die Platine (Nr. 19, Tabelle, Ausführungen A = \qty{10,20}{\milli\metre} und \qty{11,30}{\milli\metre}; welche Länge der Nutzer hat, ist nicht bekannt). Mit gesteckter Kurzschlussbrücke MPE 149 (Höhe \qty{6,00}{\milli\metre} offen, \qty{6,40}{\milli\metre} geschlossen, Nr. 35) sind es etwa \qtyrange{8,5}{8,9}{\milli\metre}, wenn die Brücke auf dem Isolierkörper aufsitzt (Annahme Claude). Die Schätzung des Nutzers von etwa \qty{8,5}{\milli\metre} passt dazu. Die Stiftleisten mit Brücke stehen also rund \qty{4}{\milli\metre} höher als S1 und knapp \qty{4}{\milli\metre} neben seinem Körper. Entscheidung (Nutzer, 17.11.2026): Die Lage bleibt. Bericht: `knoten/reports/PLATZIERUNG.md`, Abschnitt „Bedienung S1“.

**Bestückungsdruck:**

- Feld zum Eintragen des Knotennamens
- Pinnamen an allen Leisten, beim XIAO mit D-Nummer und GPIO
- Steckrichtung von XIAO und CAN-Modul eindeutig markiert
- Polung von LED1, Bezeichner R1, R2, S1, LED1
- Version und Datum (V0.2, festes Datum)
- **V0.2:** J5 mit Pin 1, Nase und Pinnamen (J5-7 und J5-8 als „NC“); J6 mit „5V EXT“, „+“ an Pin 1 und „GND“ an Pin 2; D1 mit Kathodenring; „JP2 LED“, „JP3 S1“, „JP4 5V EXT“ und „J6 5V EXT“ statt der Referenzfelder (Nutzer, 17.11.2026); Bezeichner R3 bis R8

## Fertigung

**Festlegung A4:**

- zwei Lagen
- nur bedrahtete Bauteile, von Hand gelötet
- Der Fertiger ist noch offen und wird vor dem Layout festgelegt. Seine Regeln gelten dann für das Layout.

**Festlegung (Nutzer, 14.11.2026):**

- Fertiger ist JLCPCB, bestellt wird nur die unbestückte Leiterplatte.
- Unbeschichtetes Loch zu Kupfer: mindestens \qty{0,3}{\milli\metre}.
- Bestückungsdruck: Linien und Schriftstrich mindestens \qty{0,15}{\milli\metre}, Schrifthöhe mindestens \qty{1,0}{\milli\metre}. Kein Platzhalter für die JLCPCB-Auftragsnummer („JLCJLCJLCJLC“).
- Unsere Regeln gelten, wo sie strenger sind als die Grenzwerte von JLCPCB.

**Regeln gegen JLCPCB:** Grenzwerte aus der Capabilities-Seite von JLCPCB, abgerufen am 14.11.2026 (Nr. 27, 2 Lagen, 1 oz). Die Regeln stehen in `knoten/CAN_Lernpruefstand.kicad_pro` und werden von `gen_pcb.py` geschrieben.

| Größe | JLCPCB (Nr. 27) | unser Wert | Herkunft | strenger |
|---|---|---|---|---|
| Leiterbahnbreite | 0,10 mm | Netzklasse Default 0,25 mm, Netzklasse Versorgung (5V, 5V_EXT, 5V_D1, 3V3, GND) 0,5 mm | Festlegung (Stufe 4) | ja |
| Abstand Kupfer–Kupfer | 0,10 mm | 0,25 mm (beide Netzklassen) | Festlegung (Stufe 4) | ja |
| Restring PTH | min. 0,18 mm, empfohlen 0,25 mm | 0,25 mm | Festlegung (Stufe 4, Durchkontaktierung) | ja (= Empfehlung) |
| Durchkontaktierung | siehe Zeilen Bohrung und Restring | Ø 0,9 mm, Bohrung 0,4 mm, so wenige wie möglich | Festlegung (Stufe 4) | ja |
| Bohrung | 0,15 mm bis 6,3 mm, Via bevorzugt 0,2 mm; NPTH min. 0,50 mm | min. 0,30 mm; Bauteilbohrungen 0,8 mm bis 1,6 mm, NPTH 3,2 mm | Festlegung (Nutzer, 21.11.2026, Stufe 5) | ja |
| Loch zu Loch | Pad 0,45 mm, Via 0,2 mm | 0,50 mm | Festlegung (Nutzer, 21.11.2026, Stufe 5) | ja |
| unbeschichtetes Loch zu Kupfer | NPTH to Track 0,2 mm | 0,30 mm (gilt in KiCad für alle Löcher zu fremdem Kupfer; PTH to Track bei JLCPCB 0,28 mm, empfohlen 0,35 mm) | Festlegung | ja |
| Kupfer zur Fräskante | 0,2 mm | 0,50 mm | Festlegung (Stufe 4) | ja |
| Bestückungsdruck Linie/Strich | ≥ 0,15 mm | 0,15 mm | Festlegung | gleich |
| Bestückungsdruck Schrifthöhe | 1,0 mm | 1,0 mm | Festlegung | gleich |
| Bestückungsdruck zu Pad | 0,15 mm | 0,15 mm | übernommen | gleich |

**Festlegung (Nutzer, 14.11.2026, Stufe 5):** Basismaterial FR4, Dicke \qty{1,6}{\milli\metre}, Kupfer außen 1 oz. JLCPCB bietet diese Werte für zwei Lagen an (Nr. 27).

**Festlegung (Nutzer, 21.11.2026, mit der Freigabe von Stufe 5):**

- Bohrung mindestens \qty{0,3}{\milli\metre} und Loch zu Loch mindestens \qty{0,5}{\milli\metre} wie in der Tabelle (bis 21.11.2026 Annahme)
- Stückzahl 5 (bis 21.11.2026 Annahme „Mindestmenge des Fertigers“). JLCPCB fertigt Prototypen ab 5 Stück, gebraucht werden 4 (A5). Fundstelle: https://jlcpcb.com/resources/pcb-prototyping (Recherche Claude im Chat, nicht abgelegt)

**Festlegung (Nutzer, 14.11.2026):**

- Routing mit Freerouting, per Skript aufgerufen. Handrouting in KiCad ist die Rückfallebene.
- Durchgehende Massefläche (GND) auf der Unterseite.
- Regeln für das Routing (Stufe 4): Netzklasse Default Breite und Abstand \qty{0,25}{\milli\metre}; Netzklasse Versorgung (5V, 5V_EXT, 5V_D1, 3V3, GND) Breite \qty{0,5}{\milli\metre}, Abstand \qty{0,25}{\milli\metre}; Durchkontaktierung \qty{0,9}{\milli\metre} mit Bohrung \qty{0,4}{\milli\metre}, Restring \qty{0,25}{\milli\metre}, so wenige wie möglich; unbeschichtetes Loch zu Kupfer \qty{0,3}{\milli\metre}; Kupfer zur Kante \qty{0,5}{\milli\metre}. Keine Regel wird gelockert.
- Sperrflächen für Kupfer auf beiden Lagen um H1 bis H4 und um die Hülse an Modul-H2.
- Freerouting routet alle Netze als Leiterbahnen, auch GND. Danach GND-Fläche auf der Unterseite, GND-Pads über Wärmefallen angebunden, keine Kupferinseln ohne Anschluss.
- **V0.2 (Nutzer, 21.11.2026, mit der Freigabe von Stufe 4):** Freerouting 2.5.0 mit `--router.scoring.via_costs=30` statt der Vorgabe 50. Bezugsstand ist die SES-Datei aus `knoten/reports/freerouting/lauf_5/` (abgelegt als `knoten/reports/freerouting/CAN_Lernpruefstand.ses`). Begründung: via_costs sind Suchkosten des Routers für eine Durchkontaktierung, keine Platinenregel; Maße und Regeln der Durchkontaktierungen bleiben unverändert. Mit 50 blieb in Lauf 3 MOSI J1-11 → J4-3 unverlegt, weil Freerouting 2.5.0 nach 10 Durchgängen ohne Verbesserung um 0,5 Punkte fest abbricht. Vollständig geroutet haben in den Versuchen nur via_costs 20 (9 Durchkontaktierungen, Lauf 4, ersetzt) und 28 bis 31 (je 3). 30 liegt in der Mitte dieses Bereichs und hält „so wenige Durchkontaktierungen wie möglich“ am besten ein (`knoten/reports/ROUTING.md`, Annahme 6; Versuchsreihe im Kommentar von `knoten/scripts/run_freerouting.sh`).
- **Fertigungsdaten V0.2 (Stufe 5, erzeugt am 21.11.2026, vom Nutzer am 21.11.2026 freigegeben):** `knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip`, SHA-256 `4109d8400688d6d797f4812a5bcfb0bbbf4873059c285854f10fb4e3cdd4a910`, aus der Platine des Freigabe-Commits von Stufe 4 (`3da8b96`). DRC unmittelbar vor dem Export 0/0/0/0, Bohrdaten 80 PTH und 6 NPTH gleich dem Soll, Neuaufbau 0 Abweichungen (`knoten/reports/FERTIGUNG.md`, `knoten/reports/NEUAUFBAU.md`). Gegenprüfung des Nutzers mit einem fremden Leser (gerbonara und shapely) ohne Abweichung (`knoten/reports/ABNAHME.md`, Z5 und Z8). Der Schaltplan V0.2 bei den Fertigungsunterlagen (`knoten/fertigung/CAN_Lernpruefstand_Schaltplan.pdf`) entsteht seit 21.11.2026 aus dem Schaltplan mit `knoten/scripts/export_schaltplan_pdf.sh` (Entscheidung Nutzer). **Fertigungsfreigabe (Nutzer, 21.11.2026)** für genau diese ZIP, Prüfsumme vor dem Eintrag verglichen. Grundlage: Passprobe der fertigen Platine 1:1, Urteil zum Bestückungsdruck, Passprobe J5 und Sichtprüfung der Gerber-Daten, alle vom Nutzer am 21.11.2026 (`knoten/reports/ABNAHME.md`, A4, A5, A6, V1, Z6); Annahmen zu Sperrflächen, Schraube DIN 84 und Strom des Moduls am selben Tag festgelegt („Noch nicht bestätigt“ unten). Bestellt wird von Hand nach `doku/bestellung/knoten_v0.2/Anleitung-Bestellung.md`.
- **Routing V0.2 (Stufe 4, erzeugt am 20.11.2026, vom Nutzer am 21.11.2026 freigegeben):** DRC 0 Verstöße, 0 unverbunden, 0 Abweichungen Schaltplan–Platine; 146 Leiterbahnstücke, 3 Durchkontaktierungen, GND-Fläche unten (`knoten/reports/ROUTING.md`). Gegenprüfung des Nutzers an den Vektordaten von `knoten/reports/CAN_Lernpruefstand_Routing_1zu1.pdf` gegen die Platzierung `5e82e44` ohne Abweichung.

## Umgebung

Schreibtisch und Werkstattlabor bei Raumtemperatur. Es gibt keine Anforderungen an Vibration, Feuchte oder Temperaturwechsel.

## Messen und Erweitern

**Festlegung V1:** eine Messleiste J4 je Knoten mit GND, SCK, MOSI, MISO, nCS und INT für den Logikanalysator, dazu eine Messöse TP1 an GND für das Oszilloskop. J4 ist eine Stiftleiste (Festlegung F3).

Die Pinreihenfolge von J4 entspricht der Reihenfolge in V1 (Festlegung F3).

**Festlegung F9 (Nutzer, 15.11.2026): J5 wird Wannenstecker 2 $\times$ 5.**

- Wannenstecker 2 $\times$ 5, Raster \qty{2,54}{\milli\metre}, gerade, für Flachbandkabel mit Pfostenbuchse.
- Zählweise wie am Flachbandkabel: ungerade Pins in einer Reihe, gerade in der anderen.
- Pin 7 und 8 bleiben unbeschaltet und sind im Schaltplan als nicht verbunden markiert.
- Die Gegenstücke X21 (Aktorplatine) und X41 (Sensorplatine) sind 1:1 belegt.

| J5-Pin | Signal | über | XIAO-Pin | GPIO |
|---|---|---|---|---|
| 1 | D0 | R3 | D0 | 1 |
| 2 | D1 | R4 | D1 | 2 |
| 3 | D4 | R5 | D4 | 5 |
| 4 | D5 | R6 | D5 | 6 |
| 5 | D6 | R7 | D6 | 43 |
| 6 | D7 | R8 | D7 | 44 |
| 7 | frei | – | – | – |
| 8 | frei | – | – | – |
| 9 | GND | direkt | GND | – |
| 10 | 3V3 | direkt | 3V3 | – |

**Hinweis zu D6 und D7:** GPIO43 und GPIO44 sind die Anschlüsse von UART0, U0TXD und U0RXD (Beleg Nr. 8). Die Aktorplatine schaltet über D7 das Relais, Aktor- und Sensorplatine liefern an D6 ein Signal.

- Reset: Beide Pins sind Eingänge mit internem Pull-up (Nr. 8 S. 17 Tab. 2-1, „At Reset“ WPU, IE), typisch \qty{45}{\kilo\ohm} (Nr. 8 S. 65 Tab. 5-4). In der Tabelle der Störimpulse beim Einschalten kommen sie nicht vor (Nr. 8 S. 18 Tab. 2-2).
- Booten: Im Standard-Bootmodus ist an GPIO43 die Funktion U0TXD (Ausgang) eingestellt, an GPIO44 U0RXD (Eingang) (Nr. 8 S. 22 Tab. 2-4, fett gedruckt). Der ROM-Code schreibt seine Meldungen ab Werk auf UART0 und den USB-Serial/JTAG-Controller (Nr. 8 S. 34, Abschnitt 3.3). D6 treibt also beim Booten selbst. Ob danach auch der Bootloader der Firmware auf UART0 schreibt, hängt von deren Einstellungen ab (nicht geprüft).
- Folge für D6: Treibt die Aktor- oder Sensorplatine D6 beim Booten auf den anderen Pegel, begrenzt R7 den Strom auf höchstens $\qty{3,3}{\volt} / \qty{330}{\ohm} = \qty{10}{\milli\ampere}$, ohne die Widerstände der Gegenseite. Das liegt unter dem Standard-Treiberstrom von \qty{20}{\milli\ampere} (Nr. 8 S. 17, Fußnote 5). Der Entwurf des Sensorknotens vermerkt es („D6 sendet beim Booten“).
- Folge für D7: D7 treibt bei Reset und Booten nicht. An der Aktorplatine liegt nur der Pull-up über R8. Damit das Relais aus bleibt, braucht die Aktorplatine einen Pull-down an der Basis von Q25, im Entwurf R31 mit \qty{4,7}{\kilo\ohm}. Die Basis liegt dann bei etwa $\qty{3,3}{\volt} \cdot 4{,}7 / (45 + 0{,}33 + 0{,}1 + 4{,}7) = \qty{0,31}{\volt}$, Q25 bleibt gesperrt (Einschätzung; die Werte der Aktorplatine sind Annahmen).

**Festlegung F10 (Nutzer, 15.11.2026): R3 bis R8.** Je \qty{330}{\ohm} in Reihe in jeder Signalleitung von J5, Bauform wie R1 und R2. R3 zwischen D0 und J5-1, R4 zwischen D1 und J5-2, R5 zwischen D4 und J5-3, R6 zwischen D5 und J5-4, R7 zwischen D6 und J5-5, R8 zwischen D7 und J5-6. GND und 3V3 gehen ohne Widerstand an J5. Die Zuordnung ist bindend: Die Aktorplatine rechnet mit R8 in der Leitung D7.

## Bauteilliste

Für eine Knotenplatine. Freigegeben vom Nutzer am 14.11.2026 mit Auflagen, die unten eingearbeitet sind. Der XIAO, das CAN-Modul und die Leiterplatte stehen nicht in der Liste.

**V0.2 (15.11.2026, JP4 eingearbeitet am 17.11.2026):** Dazu gehören R3 bis R8, JP2, JP3, JP4, J6, D1 und J5 als Wannenstecker 2 $\times$ 5. Zusammen 25 Bauteile je Platine. Die Zeilen sind in beiden Tabellen eingetragen. Abgleich in Stufe 2 (17.11.2026): Bauteilliste, `knoten/scripts/soll/bauteile_soll.csv` und Netzliste des Schaltplans V0.2 stimmen für alle 25 Bauteile überein (`knoten/reports/SCHALTPLANPRUEFUNG.md`). Stufe 2 ist vom Nutzer am 17.11.2026 freigegeben.

- **Netznamen (Nutzer, 17.11.2026):** Die Netze an D0 und D1 heißen weiter LED und TASTER. Netze ohne Namen in diesem Dokument tragen im Schaltplan die Hilfsnamen aus `knoten/scripts/gen_schematic.py`: LED_K (Kathode LED1 bis JP2-1), TASTER_S1 (Knoten R2/S1 bis JP3-1) und J5_D0, J5_D1, J5_D4 bis J5_D7 (R3 bis R8 Pin 2 bis J5-1 bis J5-6). `knoten/scripts/check_schaltplan.py` prüft diese Netze nur über ihre Pins.

- **Bibliothek V0.2:** drei weitere Kopien aus KiCad 10.0.8 wie unten beschrieben: `IDC-Header_2x05_P2.54mm_Vertical` und `PinHeader_1x02_P2.54mm_Vertical` in `Connector_CAN_Lernpruefstand` (Filter `Connector*:*_2x??_*` von `Connector_Generic:Conn_02x05_Odd_Even` bzw. `Connector*:*_1x??_*` von `Connector:Conn_01x02_Pin`), `D_DO-41_SOD81_P10.16mm_Horizontal` in `CAN_Lernpruefstand` (Filter `D*DO?41*` von `Diode:1N5817`, prüft nur den Namen). J6 nutzt die Kopie von J3, R3 bis R8 die von R1 und R2. JP4 nutzt Symbol und Footprint von JP2 und JP3, die Bibliothek ändert sich dadurch nicht (17.11.2026). Geprüft am 15.11.2026: Symbole, Filter und Footprints sind in KiCad 10.0.8 vorhanden. `Diode:1N5817` trägt ab Werk den Footprint `Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal`, der Schaltplan setzt die Projektkopie. `Diode:1N5817` ist in KiCad 10.0.8 vorhanden, abgeleitet von `SB120` mit Pin 1 = K und Pin 2 = A, wie `Diode:1N5819` (geprüft am 15.11.2026 nach dem Wechsel auf 1N5817).
- **Selbstprüfung V0.2:** `check_lib.py` prüft die drei Kopien wie die übrigen und dazu gegen die Datenblätter (Nr. 33 bis 35, Nr. 19): Raster und Reihen von J5, Kodierschlitz auf der Seite der ungeraden Pins, Bohrung gegen Stift und Draht, Körper im Hof, Kathodenring und „K“ an Pad 1 von D1. Ergebnis am 15.11.2026: 400 Prüfungen bestanden, 0 Abweichungen (`knoten/reports/LIBPRUEFUNG.md`). J1 und J2 sind unverändert.
- **Beschreibung J1 und J2 (Nutzer, 15.11.2026):** Der Beschreibungstext der Footprints nennt jetzt `doku/Anforderungen.md` statt `CAN-Lernpruefstand-Anforderungen.md`. Gegenüber dem Stand davor hat sich in beiden `.kicad_mod` nur die Zeile `descr` geändert. Pads und Löcher sind gegenüber `ee8f129` unverändert (`check_lib.py`, 400 bestanden).
- **PinSocket_1x06:** Der Footprint des alten J5 ist mit der Platine V0.2 in Stufe 3 aus der Bibliothek entfernt (17.11.2026; `knoten/scripts/gen_lib.py`, `knoten/scripts/check_lib.py`). Seitdem 391 Prüfungen in `knoten/reports/LIBPRUEFUNG.md`, alle bestanden; die übrigen Footprints sind unverändert.
- **Druckvorlage J5:** `knoten/reports/Auflegeprobe_J5_1zu1.pdf` (erzeugt von `knoten/scripts/gen_auflegeprobe_j5.py`) für die Passprobe mit dem vorhandenen Wannenstecker.

- **Bibliotheken:** `CAN_Lernpruefstand:` ist die projekteigene Bibliothek in `knoten/`. Alle anderen Symbole stammen aus den Standardbibliotheken von KiCad. Die Footprints liegen seit 14.11.2026 alle in Projektbibliotheken (siehe „Kopien der Standard-Footprints“). Für `knoten/` gilt KiCad 10 (Nutzer, 14.11.2026). Installiert ist KiCad 10.0.8 (`/Applications/KiCad/KiCad.app`, Homebrew-Cask `kicad`, signiert und notarisiert von KiCad Services Corporation).
  - Am 14.11.2026 waren alle Symbole und Footprints beider Tabellen in den Bibliotheken von KiCad 10.0.8 vorhanden.
  - Gegenüber KiCad 8.0.8 stimmen Lage, Größe und Bohrung aller Pads überein, ebenso Pinnummern und Pinnamen der LED (1 = K, 2 = A) und des Tasters.
  - Unterschiede gibt es nur in der Form: Runde Pads heißen in KiCad 10 „circle“ statt „oval“, Pad 1 der Klemme MKDS ist „roundrect“ statt „rect“. Die unsichtbaren Pinnamen von `Device:R` sind leer statt „~“.
- **Bibliothek J1/J2:** am 14.11.2026 freigegeben. Die Auflegeprobe mit XIAO und CAN-Modul auf dem 1:1-Ausdruck von J1 und J2 hat am 14.11.2026 gepasst (Nutzer).
  - Die Pads 2 bis n sind wie im KiCad-10-Standard „circle“ (vorher „oval“, geometrisch gleich).
  - Selbstprüfung unter KiCad 10.0.8: 317 Prüfungen bestanden, 0 Abweichungen (`kicad/reports/LIBPRUEFUNG.md`, Stand nach der Umstellung auf Projektkopien).
  - Seit 14.11.2026 Bestückungsdruck mit \qty{0,15}{\milli\metre} Linien statt \qty{0,12}{\milli\metre}, Text „Klemme“ in J2 \qty{1,0}{\milli\metre} statt \qty{0,8}{\milli\metre}. Pads und Löcher von J1 und J2 sind gegenüber dem Stand der Auflegeprobe (Commit `ee8f129`) unverändert, das weist `check_lib.py` nach. Die Auflegeprobe bleibt damit gültig. Die Texte in J2 (CANH, Klemme, CANL) überlappen sich nicht (kleinster Abstand \qty{0,80}{\milli\metre}) und liegen mindestens \qty{3,05}{\milli\metre} von Pads und Löchern entfernt.
- **Kopien der Standard-Footprints (Nutzer, 14.11.2026):** Die acht Standard-Footprints der Bauteilliste sind Kopien aus der Standardbibliothek von KiCad 10.0.8 (`/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints`). Geändert ist nur die Linienbreite im Bestückungsdruck (\qty{0,12}{\milli\metre} auf \qty{0,15}{\milli\metre}), damit die Mindestlinie von JLCPCB eingehalten wird.
  - `check_lib.py` weist für jede Kopie nach, dass Pads, Bohrungen und Höfe mit dem Standard-Footprint aus KiCad 10.0.8 übereinstimmen und sonst nur die Silk-Linienbreite abweicht.
  - **Drei Bibliotheken, drei Ordner:** `CAN_Lernpruefstand` → `knoten/CAN_Lernpruefstand.pretty/` (J1, J2 und die Kopien für TP1, LED1, R1/R2, S1, H1–H4), `Connector_CAN_Lernpruefstand` → `knoten/Connector_CAN_Lernpruefstand.pretty/` (J4, J5), `TerminalBlock_CAN_Lernpruefstand` → `knoten/TerminalBlock_CAN_Lernpruefstand.pretty/` (J3). In KiCad ist jeder Eintrag der `fp-lib-table` genau ein `.pretty`-Ordner, der Bibliotheksname ist sein Spitzname.
  - **Grund:** Die Standardsymbole tragen Footprint-Filter, die gegen „Bibliothek:Footprint“ geprüft werden: `Connector:Conn_01x06_Pin` und `Conn_01x06_Socket` verlangen `Connector*:*_1x??_*`, `Connector:Screw_Terminal_01x02` verlangt `TerminalBlock*:*`. Gegenversuch am 14.11.2026: Mit allen Kopien in `CAN_Lernpruefstand` meldet der ERC drei Warnungen `footprint_filter` (J3, J4, J5). Diese Prüfung ist eingeschaltet, nichts wird ausgeblendet. Die übrigen Filter (`LED*`, `R_*`, `Pin* Test*`, `MountingHole*`, Taster ohne Filter) prüfen nur den Footprintnamen.
  - Bauteilliste (Tabelle „KiCad-Symbol und -Footprint“), Netzliste des Schaltplans und `kicad/scripts/soll/bauteile_soll.csv` stimmen für alle 14 Bauteile überein (Abgleich 14.11.2026).
  - Die Netzliste des Schaltplans hat sich dadurch nur im Footprint-Feld dieser zwölf Bauteile geändert.
  - Druckvorlage: `knoten/reports/Auflegeprobe_J1_J2_1zu1.pdf`.
- **Quellen:** Die Nummern verweisen auf `knoten/referenzen/QUELLEN.csv`. Nummern und Prüfsummen stammen aus der früheren Quellenliste von Rev. B; am 14.11.2026 sind die 24 hier verwendeten Dateien nach `kicad/referenzen/` übernommen (SHA-256 geprüft). Lücken in der Nummerierung sind Quellen, die nur Rev. B betrafen.
- **Bezug:** Lieferstatus bei Reichelt am 14.11.2026, abgerufen von der Such- bzw. Produktseite. Wo „aus Rev.-B-BOM“ steht, stammt die Artikelnummer aus der Stückliste der früheren Rev. B (Stand 14.09.2026, seit 14.11.2026 nicht mehr im Projekt); der Lieferstatus ist dafür nicht neu geprüft.

**Bauteile, Quelle und Bezug:**

| Bezeichner | Bauteil | Wert oder Typ | Quelle | Bezug |
|---|---|---|---|---|
| J1 | Aufnahme XIAO ESP32-S3 / Plus aus 2 Buchsenleisten 1 $\times$ 7, \qty{2,54}{\milli\metre}, Höhe \qty{8,50}{\milli\metre} | Binder MPE 094-1-007, 2 Stück | S5 (Nr. 25, Seeed-PCB); Bohrung Nr. 18 | Reichelt MPE 094-1-007, ab Lager |
| J2 | Aufnahme CAN-Modul aus 2 Buchsenleisten 1 $\times$ 6, \qty{2,54}{\milli\metre}, Höhe \qty{8,50}{\milli\metre} | Binder MPE 094-1-006, 2 Stück | S1 (Nr. 3f); Bohrung Nr. 18 | Reichelt MPE 094-1-006, ab Lager |
| J3 | GND-Klemme, 2-polig, beide Pole GND | Phoenix Contact MKDS 1,5/2-5,08 (1715721) | Festlegung F2; Nr. 28 (Phoenix-Datenblatt 1715721) | Reichelt MKDS 1,5 2 5,08, ab Lager; die Phoenix-Nummer 1715721 steht auf der Seite nur im Bilddateinamen |
| J4 | Messleiste, Stiftleiste 1 $\times$ 6: 1 GND, 2 SCK, 3 MOSI, 4 MISO, 5 nCS, 6 INT | Binder MPE 087-1-006 | Festlegung V1, F3; Nr. 19 | Reichelt MPE 087-1-006, ab Lager |
| J5 | Erweiterung, Wannenstecker 2 $\times$ 5, Raster \qty{2,54}{\milli\metre}, gerade: 1 D0, 2 D1, 3 D4, 4 D5, 5 D6, 6 D7, 7 und 8 frei, 9 GND, 10 3V3 | Typ des vorhandenen Steckers unbekannt; Beleg für die Maße: CNC Tech 3020-10-0100-00 | Festlegung F9; Nr. 34, Gegenstück Nr. 36 | vorhanden beim Nutzer (`doku/liste.md`); Passprobe offen |
| R3–R8 | Schutzwiderstände in den Signalleitungen von J5 | \qty{330}{\ohm}, Yageo MF0207FTE52-330R (Reihe MF, E24, \qty{0,6}{\watt}) | Festlegung F10; Nr. 21 | Sortiment des Nutzers (20 Stück, für vier Knoten 24 nötig, `doku/liste.md`); Reichelt METALL 330, Lieferstatus nicht geprüft |
| JP2, JP3 | Steckbrücke: Stiftleiste 1 $\times$ 2, Raster \qty{2,54}{\milli\metre}, mit Kurzschlussbrücke | Stiftleiste Binder MPE 087-1-002; Kurzschlussbrücke MPE 149 | Festlegung F11; Nr. 19, Nr. 35 | Stiftleiste vorhanden beim Nutzer (`doku/liste.md`), Kurzschlussbrücke kaufen; Lieferstatus nicht geprüft |
| JP4 | Steckbrücke Einspeisung zwischen 5V_D1 und 5V, Bauart wie JP2 und JP3 | Stiftleiste Binder MPE 087-1-002; Kurzschlussbrücke MPE 149 | Festlegung F12; Nr. 19, Nr. 35 | wie JP2, JP3 |
| J6 | Einspeisung 5 V, Klemme 2-polig: 1 5V_EXT, 2 GND | Phoenix Contact MKDS 1,5/2-5,08 (1715721), wie J3 | Festlegung F12; Nr. 28 | Reichelt MKDS 1,5 2 5,08 (am 14.11.2026 ab Lager, für J6 nicht neu geprüft) |
| D1 | Schottky-Diode, DO-41, Anode an J6-1, Kathode an 5V_D1 | 1N5817 (onsemi oder Vishay) | Festlegung F12; Nr. 33 | Reichelt 1N 5817, Lieferstatus nicht geprüft |
| TP1 | GND-Messöse für das Oszilloskop | Keystone 5011, schwarz | Festlegung V1; Nr. 29 (Katalog K75 S. 62), Nr. 14 | DigiKey oder Farnell (Nutzer, 14.11.2026); DigiKey 36-5011-ND laut Abruf vom 14.11.2026 lieferbar (über Abruf-Agent, nicht wörtlich gegengelesen), Farnell nicht erreichbar |
| LED1 | LED rot, \qty{3}{\milli\metre} | Kingbright L-7104SURDK | Vorgabe, F1; Nr. 22 | KBT L-7104SURDK (Art. 391941), aus Rev.-B-BOM |
| R1 | LED-Vorwiderstand | \qty{3,9}{\kilo\ohm}, Yageo MF0207FTE52-3K9 | Vorgabe; Nr. 21 | METALL 3,90K (Art. 11706), aus Rev.-B-BOM |
| R2 | Pull-up für S1 | \qty{10}{\kilo\ohm}, Yageo MF0207FTE52-10K | Vorgabe; Nr. 21 | METALL 10,0K (Art. 11449), aus Rev.-B-BOM |
| S1 | Taster, Schließer, \qty{6}{\milli\metre} $\times$ \qty{6}{\milli\metre} | Omron B3F-1002 | Vorgabe; Nr. 10 | OMR B3F-1002 (Art. 258312), aus Rev.-B-BOM |
| H1–H4 | Befestigungslöcher M3 in den Ecken | NPTH \qty{3,2}{\milli\metre} | Festlegung F6 | kein Bestellteil |
| – | Füße an H1–H4 | 4 Distanzhülsen Metall, Sechskant, M3 $\times$ \qty{10}{\milli\metre}, Innengewinde; 4 Schrauben M3 $\times$ \qty{6}{\milli\metre} von oben | Festlegung F6; Nr. 24 | Reichelt DI 10MM, ab Lager; Schrauben SP M3X6 (Art. 299048) aus Rev.-B-BOM |
| – | optional: Abstandshülse unter dem CAN-Modul, nur an Modul-H2, Gesamthöhe \qty{11,0}{\milli\metre} | 1 Distanzhülse Metall, Sechskant, M3 $\times$ \qty{10}{\milli\metre}, Innengewinde; 1 Unterlegscheibe M3, \qty{1,0}{\milli\metre} dick, zwischen Hülse und Trägerplatine; 2 Schrauben M3 $\times$ \qty{6}{\milli\metre} | Festlegung F5; Nr. 24; Länge und Lage siehe unten | Hülse: Reichelt DI 10MM, ab Lager. Unterlegscheibe \qty{1,0}{\milli\metre}: bei Reichelt nicht gefunden, Bezug offen |

**KiCad-Symbol und -Footprint:** Footprints außer J1 und J2 sind Kopien aus KiCad 10.0.8 mit \qty{0,15}{\milli\metre} Linien im Bestückungsdruck (siehe oben).

| Bezeichner | KiCad-Symbol | KiCad-Footprint |
|---|---|---|
| J1 | `CAN_Lernpruefstand:XIAO_ESP32S3_14P` (Pin 1–7 = D0–D6, Pin 8–14 = D7, D8, D9, D10, 3V3, GND, 5V) | `CAN_Lernpruefstand:XIAO_ESP32S3_Sockel_2x07_P2.54mm_Reihe15.24mm` (Bohrung \qty{1,0}{\milli\metre}, Pad 1 = D0 am USB-Ende, USB-Seite im Bestückungsdruck) |
| J2 | `CAN_Lernpruefstand:Soldered_333020_12P` (Pin 1–6 = Modul-K2-1 bis Modul-K2-6: VCC, GND, SCK, SDO, SDI, NCS; Pin 7–12 = Modul-K1-1 bis Modul-K1-6: VCC, GND, INT1, INT0, INT, CLKO) | `CAN_Lernpruefstand:Soldered_333020_Sockel_2x06_P2.54mm_Reihe19.00mm` (Lochlage nach S1, Bohrung \qty{1,0}{\milli\metre}, zwei Löcher \qty{3,2}{\milli\metre} an Modul-H1/H2, Modulumriss \qty{38}{\milli\metre} $\times$ \qty{22}{\milli\metre} und Lage von Modul-K3 im Bestückungsdruck) |
| J3 | `Connector:Screw_Terminal_01x02` | `TerminalBlock_CAN_Lernpruefstand:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal` (Bohrplan gegen Nr. 28 geprüft: Ø 1,3 mm, Raster 5,08 mm, Stift 2,54 mm vom Rand, Stiftreihe 4,6 mm hinter der Front; `knoten/reports/BAUTEILPRUEFUNG.md`) |
| J4 | `Connector:Conn_01x06_Pin` | `Connector_CAN_Lernpruefstand:PinHeader_1x06_P2.54mm_Vertical` |
| J5 | `Connector_Generic:Conn_02x05_Odd_Even` | `Connector_CAN_Lernpruefstand:IDC-Header_2x05_P2.54mm_Vertical` (Bohrung \qty{1,0}{\milli\metre}, Pad 1 eckig, Kodierschlitz auf der Seite der ungeraden Pins; geprüft gegen Nr. 34) |
| JP2, JP3 | `Connector:Conn_01x02_Pin` (JP2: Pin 1 = Kathode LED1, Pin 2 = D0; JP3: Pin 1 = Knoten R2/S1, Pin 2 = D1; Festlegung (Nutzer, 17.11.2026), Pin 2 am XIAO wie bei JP4) | `Connector_CAN_Lernpruefstand:PinHeader_1x02_P2.54mm_Vertical` |
| JP4 | `Connector:Conn_01x02_Pin` (Pin 1 = 5V_D1, Pin 2 = 5V) | `Connector_CAN_Lernpruefstand:PinHeader_1x02_P2.54mm_Vertical` (wie JP2, JP3) |
| J6 | `Connector:Screw_Terminal_01x02` | `TerminalBlock_CAN_Lernpruefstand:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal` (wie J3) |
| D1 | `Diode:1N5817` (Pin 1 = K, Pin 2 = A) | `CAN_Lernpruefstand:D_DO-41_SOD81_P10.16mm_Horizontal` (Bohrung \qty{1,1}{\milli\metre}, Pad 1 = Kathode mit Ring und „K“; geprüft gegen Nr. 33) |
| R3–R8 | `Device:R` (Pin 1 am XIAO-Pin, Pin 2 an J5; Festlegung (Nutzer, 17.11.2026), Reihenfolge wie in F10) | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` (wie R1, R2) |
| TP1 | `Connector:TestPoint` | `CAN_Lernpruefstand:TestPoint_Keystone_5010-5014_Multipurpose` (Bohrung \qty{1,6}{\milli\metre} = Mtg. Hole .063 laut Nr. 29, geprüft in `knoten/reports/BAUTEILPRUEFUNG.md`) |
| LED1 | `Device:LED` | `CAN_Lernpruefstand:LED_D3.0mm` |
| R1, R2 | `Device:R` | `CAN_Lernpruefstand:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal` |
| S1 | `Switch:SW_Push` | `CAN_Lernpruefstand:SW_PUSH_6mm` |
| H1–H4 | `Mechanical:MountingHole` | `CAN_Lernpruefstand:MountingHole_3.2mm_M3` |

**Länge der Abstandshülse unter dem CAN-Modul:** Wenn das Modul ganz eingesteckt ist, liegt der Isolierkörper der Modul-Stiftleiste auf der Buchsenleiste auf. Der Abstand von der Oberseite der Trägerplatine bis zur Unterseite des Moduls beträgt dann

$$h = h_\mathrm{Buchse} + h_\mathrm{Stift} = \qty{8,50}{\milli\metre} + \qty{2,50}{\milli\metre} = \qty{11,00}{\milli\metre}.$$

- $h_\mathrm{Buchse}$ ist die Höhe der Buchsenleiste Binder MPE 094 (Nr. 18, „Female Header 8,50 mm Height“).
- $h_\mathrm{Stift}$ ist die Isolierkörperhöhe L einer Standard-Stiftleiste Binder MPE 087 (Nr. 19, Tabelle, Spalte L = \qty{2,50}{\milli\metre} für die Ausführungen mit Gesamtlänge A bis \qty{12,60}{\milli\metre}).
- **Annahme:** Die Stiftleiste auf dem Modul hat denselben Isolierkörper. Soldered nennt nur „HEADER_MALE_6X1“ ohne Hersteller (Nr. 3c, 3d). Die Höhe wird deshalb am realen Modul gemessen (Liste „Am realen Bauteil zu prüfen“).
- **Festlegung (14.11.2026):** Eine Sechskant-Hülse M3 $\times$ \qty{11}{\milli\metre} mit Innengewinde an beiden Enden führt Reichelt nicht. Die \qty{11,0}{\milli\metre} entstehen deshalb aus einer Hülse DI 10MM (\qty{10}{\milli\metre}, Nr. 24) und einer Unterlegscheibe mit \qty{1,0}{\milli\metre} Dicke.
- **Bezug der Unterlegscheibe offen:** Bei Reichelt gab es am 14.11.2026 keine M3-Scheibe mit ausgewiesener Dicke von \qty{1,0}{\milli\metre}. Die einzige gefundene M3-Unterlegscheibe (CIMCO 192600, Außendurchmesser \qty{7}{\milli\metre}) nennt auf der Seite keine Dicke. Vor der Bestellung eine Scheibe mit belegter Dicke wählen. Andernfalls ergeben mehrere dünnere Scheiben zusammen \qty{1,0}{\milli\metre}, deren Dicke dann ebenfalls belegt sein muss.
- **Schraubenlänge:** Von oben gehen die Schrauben durch das Modul (Leiterplatte, Dicke nicht belegt), von unten durch Trägerplatine und Scheibe (\qty{1,6}{\milli\metre} laut Festlegung + \qty{1,0}{\milli\metre}). M3 $\times$ \qty{6}{\milli\metre} wie bei den Füßen greift damit mehr als \qty{3}{\milli\metre} in die Hülse. Laut Datenblatt Nr. 24 (Alutronic DI 650/10J) hat die Hülse ein durchgehendes Innengewinde M3 über \qty{10,00}{\milli\metre}, Abstandsmaß ±\qty{0,1}{\milli\metre}. Die beiden Schrauben stoßen in der Hülse also nicht aneinander.

**Platz für die Hülse an Modul-H1 und Modul-H2:** Gerechnet in den Koordinaten aus S1, die 1:1 für den Footprint J2 gelten. Hülse und Scheibe sind als Kreis um die Lochmitte angesetzt.

- Hülse DI 10MM: Schlüsselweite \qty{5,0}{\milli\metre} laut Nr. 24 (nicht \qty{5,5}{\milli\metre}). Der Abstand von der Mitte zu einer Fläche beträgt \qty{2,50}{\milli\metre}, zu einer Ecke $5{,}0/\sqrt{3} = \qty{2,89}{\milli\metre}$. Wie die Hülse verdreht sitzt, lässt sich nicht festlegen, deshalb zählt die Ecke.
- Unterlegscheibe: Außendurchmesser \qty{7}{\milli\metre} (CIMCO 192600, Reichelt-Seite), Radius \qty{3,50}{\milli\metre}. Sie liegt auf der Trägerplatine, auf der Höhe der Buchsenleiste.
- Körper der Buchsenleiste in der Reihe Modul-K2, laut Nr. 18 (Ausführung 1): Länge $2{,}54 \cdot n + 0{,}5$ (±0,30), Breite \qty{2,50}{\milli\metre}. Der Körper ragt damit \qty{1,52}{\milli\metre} über die Mitte des letzten Kontakts hinaus, mit Toleranz bis \qty{1,67}{\milli\metre}. Er reicht von x = \qty{16,93}{\milli\metre} bis x = \qty{32,67}{\milli\metre} und von y = \qty{0,25}{\milli\metre} bis y = \qty{2,75}{\milli\metre}.
- Isolierkörper der Modul-Stiftleiste: kein Datenblatt (Nr. 3c, 3d). Angenommen ist der Körper einer Standard-Stiftleiste nach Nr. 19, Länge $2{,}54 \cdot n$ und Breite \qty{2,50}{\milli\metre}. Er reicht damit von x = \qty{17,18}{\milli\metre} bis x = \qty{32,42}{\milli\metre}.

| Loch (Mitte) | Gegenstück | kürzester Abstand | Hülse, Ecke \qty{2,89}{\milli\metre} | Scheibe \qty{3,50}{\milli\metre} |
|---|---|---|---|---|
| Modul-H1 (35,0 \| 3,0) | Buchsenleiste, Nennmaß | \qty{2,34}{\milli\metre} | Kollision (−0,54) | Kollision (−1,16) |
| Modul-H1 (35,0 \| 3,0) | Buchsenleiste, Länge +0,30 | \qty{2,19}{\milli\metre} | Kollision (−0,69) | Kollision (−1,31) |
| Modul-H1 (35,0 \| 3,0) | Isolierkörper Modul-Stiftleiste | \qty{2,59}{\milli\metre} | Kollision (−0,29) | – (andere Höhe) |
| Modul-H2 (3,0 \| 3,0) | Buchsenleiste, Länge +0,30 | \qty{13,78}{\milli\metre} | frei (+10,90) | frei (+10,28) |
| Modul-H2 (3,0 \| 3,0) | Isolierkörper Modul-Stiftleiste | \qty{14,18}{\milli\metre} | frei (+11,30) | – (andere Höhe) |

Werte in Klammern: Abstand minus Radius, negativ heißt Überschneidung. Der Überschlag mit „rund \qty{2,6}{\milli\metre}“ rechnete mit der Länge $2{,}54 \cdot n$. Nach Nr. 18 ist die Buchsenleiste \qty{0,5}{\milli\metre} länger, und das Loch liegt \qty{0,25}{\milli\metre} neben dem Körper. Auch eine Hülse, die mit der Fläche zur Leiste zeigt (\qty{2,50}{\milli\metre}), kollidiert noch mit der Buchsenleiste.

**Ergebnis:** An Modul-H1 ist kein Platz für Hülse und Scheibe. Die Hülse sitzt nur an Modul-H2. Das Loch an Modul-H1 bleibt im Footprint von J2. Modul-H2 hat zu allen Leistenkörpern über \qty{10}{\milli\metre} Abstand. Zu den Lötstellen von Modul-K3 auf der Modulunterseite (Pad Ø \qty{1,8}{\milli\metre} bei (4,5 \| 8,5), Nr. 3f) bleiben von der Hülsenecke aus \qty{1,9}{\milli\metre}.

**Offen zur Bauteilliste:**

- [x] J3 und TP1 stehen fest (14.11.2026). J3: Datenblatt Phoenix 1715721 als Nr. 28 abgelegt, Bohrplan gegen den Footprint geprüft. Die Phoenix-Seite liefert bei automatischem Abruf HTTP 403, das PDF ist ein Phoenix-Katalogexport vom 09.11.2026 über Reichelt. TP1: Bezug DigiKey oder Farnell, Datenblatt als Nr. 29 abgelegt, Lochdurchmesser 1,6 mm geprüft.
- Unterlegscheibe M3 mit \qty{1,0}{\milli\metre} Dicke: Bezugsquelle mit belegter Dicke finden.
**Festlegung F8:** Das KiCad-Projekt entsteht in `kicad/` (bis 14.11.2026 `03_Ausgabe_RevC/`, Vorgaben in `vorgaben/`, bis dahin `02_Referenzen/`; umbenannt vom Nutzer, 14.11.2026). Die Schreiberlaubnis steht in `CLAUDE.md`. Die Quellen liegen seit 14.11.2026 in `kicad/referenzen/`; das Projekt ist eigenständig, Rev. A und Rev. B sind entfernt (Nutzer, 14.11.2026). Seit 15.11.2026 `knoten/` (Vorgaben in `doku/vorgaben/`, Quellen in `knoten/referenzen/`).

## Abnahme

**Vor der Bestellung:**

- [x] ERC ohne Fehler und ohne ausgeblendete Meldungen (`knoten/reports/ABNAHME.md`, A1)
- [x] DRC ohne Fehler, Regeln nicht gelockert (A2)
- [x] Netzliste Zeile für Zeile gegen die Tabelle unter „Verbindungen je Knoten“ geprüft (A3)
- [x] Fertige Platine im Maßstab 1:1 ausgedruckt, XIAO und CAN-Modul aufgelegt: Raster, Reihenabstand und Ausrichtung passen. Bestanden (Nutzer, 21.11.2026, A4). Die bestandene Auflegeprobe der Footprints J1 und J2 vom 14.11.2026 ersetzt diesen Punkt nicht.
- [x] Steckrichtung von XIAO und CAN-Modul im Bestückungsdruck eindeutig (Nutzer, 21.11.2026, A5)
- [x] **V0.2:** Passprobe J5 mit dem vorhandenen Wannenstecker auf `knoten/reports/Auflegeprobe_J5_1zu1.pdf` bestanden (Nutzer, 21.11.2026, V1)
- [x] **V0.2:** Pin 1 und Nase von J5, „5V EXT“, „+“ und „GND“ an J6, Kathodenring von D1, „JP4 5V EXT“ im Bestückungsdruck eindeutig; JP4 nicht mit JP2 und JP3 zu verwechseln (Nutzer, 21.11.2026, A6)

**Nach dem Löten, vor dem Einstecken von XIAO und CAN-Modul:**

- [ ] Durchgang jeder Verbindung nach Tabelle gemessen
- [ ] kein Durchgang zwischen 5V und GND, 3V3 und GND, 5V und 3V3
- [ ] Polung von LED1 geprüft
- [ ] **V0.2:** Diodentest D1 mit gesteckter JP4: Durchlass von J6-1 zum Netz 5V (z. B. an J2-1), gesperrt in Gegenrichtung
- [ ] **V0.2:** JP4: Durchgang zwischen der Kathode von D1 und dem Netz 5V nur bei gesteckter JP4, gezogen kein Durchgang
- [ ] **V0.2:** kein Durchgang zwischen 5V_EXT (J6-1) und GND
- [ ] **V0.2:** J5 Pin für Pin: je Signal \qty{330}{\ohm} zwischen XIAO-Pin (an J1) und J5-Pin (D0–J5-1, D1–J5-2, D4–J5-3, D5–J5-4, D6–J5-5, D7–J5-6); J5-7 und J5-8 ohne Verbindung; J5-9 an GND; J5-10 an 3V3
- [ ] **V0.2:** JP2 und JP3 gezogen: kein Durchgang zwischen LED1-Kathode und D0 sowie zwischen dem Knoten R2/S1 und D1; gesteckt: Durchgang

**Nach dem Löten, im Betrieb mit eingestecktem XIAO und CAN-Modul, USB angeschlossen, JP4 gezogen:**

- [ ] Spannung an Modul-K2-1 gegen GND mindestens \qty{4,5}{\volt}

**V0.2, vor dem ersten Anstecken eines Knotens an den Kabelbaum, an jedem der vier X15 (Entscheidung Nutzer, 17.11.2026):**

- [ ] Spannung an der Hälfte am Kabelbaum (Buchsenkontakte), U14 eingeschaltet: Plus in Kammer 1, Kammer 1 gegen Kammer 2 \qtyrange{5,05}{5,25}{\volt}, keine \qty{12}{\volt}
- [ ] Durchgang am Anschlussstück des Knotens (Stiftkontakte): von Kammer 1 nach J6-1 und von Kammer 2 nach J6-2
- [ ] Beide Hälften jedes X15 mit „5 V“ beschriftet
- [ ] Für 5 V kein XT60 im Aufbau (XT60 nur an der Ladebuchse X13), der DTM 2-polig nur in den Zuleitungen zu J6 (nicht auf der 12-V-Seite)

**V0.2, im Betrieb über J6 ohne USB-Kabel, JP4 gesteckt, XIAO und CAN-Modul eingesteckt:**

- [ ] Spannung an J6 gegen GND: \qtyrange{5,05}{5,25}{\volt}
- [ ] Spannung an Modul-K2-1 gegen GND mindestens \qty{4,5}{\volt}, auch während der Knoten per WLAN sendet und auf dem Bus dominant treibt (S8). Die WLAN-Spitze ist kurz: Den kleinsten Wert mit dem Oszilloskop messen (Masse an TP1), das Multimeter zeigt nur den Mittelwert. Beide Werte eintragen.
- [ ] Spannungsfall über der gesteckten JP4, von Stift zu Stift gemessen: im Mittel höchstens etwa \qty{13}{\milli\volt} (\qty{0,1}{\ohm} bei \qty{0,13}{\ampere}, S8). Bei anderem Strom gilt der Wert anteilig. Mehr deutet auf einen schlechten Kontakt; dann ist die Reserve aus S8 kleiner.

## Nicht-Ziele

- kein Aufbau auf Chip-Ebene: MCP2518FD und Transceiver bleiben auf dem gekauften Modul
- kein Einbau ins Fahrzeug, keine Versorgung aus dem Bordnetz
- kein Spannungsregler auf der Platine, keine 12 V auf der Platine (F13)
- keine galvanische Trennung
- keine Änderung der Pinbelegung

## Annahmen und Vorschläge zur Bestätigung

Bestätigt am 14.11.2026, oben als Festlegung eingetragen:

- [x] A1: eine Platine je Knoten, baugleich mehrfach gebaut
- [x] A2: XIAO und CAN-Modul in Buchsenleisten gesteckt; XIAO mit direkt eingelöteten Stiftleisten, 2 $\times$ 7 Kontakte, \qty{15,24}{\milli\metre} Reihenabstand
- [x] A3: Bus als verdrilltes Adernpaar zwischen den Schraubklemmen, auf der Platine nur eine GND-Klemme
- [x] A4: zwei Lagen, nur bedrahtete Bauteile, Handlöten; Fertiger wird vor dem Layout festgelegt
- [x] V1: Messleiste mit GND, SCK, MOSI, MISO, nCS, INT und eine GND-Messöse
- [x] F1: Bezeichner R1, R2, S1 wie im Schaltbild, LED1, H1 bis H4; Bauteile des Moduls mit Vorsatz „Modul-“
- [x] F2: J3 zweipolig, beide Pole GND, Raster \qty{5,08}{\milli\metre}, neben Modul-K3, Kabel zur selben Kante
- [x] F3: J4 Stiftleiste, Pinreihenfolge wie V1 (J5 nach F9)
- [x] F4: J2-7 an 5V, J2-8 an GND; Spalte „Modul-Kontakt“ in „Verbindungen je Knoten“
- [x] F5: zwei Löcher \qty{3,2}{\milli\metre} an Modul-H1/H2 im Footprint von J2, Abstandshülsen optional
- [x] F6: vier M3-Löcher in den Ecken, höchstens \qty{100}{\milli\metre} $\times$ \qty{100}{\milli\metre}, vier Füße
- [x] F7: Buchsenleisten als Einzelteile 1 $\times$ 7 und 1 $\times$ 6; bei Reichelt lieferbar
- [x] F8: KiCad-Projekt in `kicad/`; Abstandshülsen unter dem Modul aus DI 10MM mit Unterlegscheibe \qty{1,0}{\milli\metre}
- [x] Routing mit Freerouting per Skript, Handrouting in KiCad als Rückfallebene; durchgehende Massefläche auf der Unterseite (Abschnitt „Fertigung“)
- [x] Regeln für das Routing (Stufe 4): Breite/Abstand je Netzklasse, Durchkontaktierung 0,9/0,4 mm, Restring 0,25 mm, Kupfer zur Kante 0,5 mm (Abschnitt „Fertigung“)
- [x] FR4, \qty{1,6}{\milli\metre}, Kupfer außen 1 oz (Nutzer, 14.11.2026, mit der Freigabe des Routings; Abschnitt „Fertigung“)

Festgelegt vom Nutzer am 15.11.2026 (V0.2), oben eingetragen:

- [x] A5: vier Knoten BMS, Sensor, Aktor, Dashboard auf baugleichen Knotenplatinen V0.2
- [x] A6: CAN-Botschaften im Vier-Knoten-Aufbau: Kennungen, Takte, Zeitüberwachung im Aktor (0x040, 0x200, 0x300; Möglichkeit A) und im Dashboard (Nutzer, 21.11.2026); Signale und Lage im Rahmen noch Vorschlag
- [x] F9: J5 Wannenstecker 2 $\times$ 5 mit 1 D0, 2 D1, 3 D4, 4 D5, 5 D6, 6 D7, 7 und 8 frei, 9 GND, 10 3V3
- [x] F10: R3 bis R8 mit je \qty{330}{\ohm} in den Signalleitungen von J5, Zuordnung bindend
- [x] F11: JP2 zwischen LED1-Kathode und D0, JP3 zwischen dem Knoten R2/S1 und D1
- [x] F12: J6 (wie J3, 1 5V_EXT, 2 GND), D1 1N5817 (bis zur Entscheidung zu Stufe 1 1N5819) von 5V_EXT an 5V_D1 und Steckbrücke JP4 (wie JP2, JP3) von 5V_D1 an 5V (Nutzer, 15.11.2026, eingearbeitet am 17.11.2026); 5V_EXT und 5V_D1 in der Netzklasse Versorgung
- [x] F13: Versorgung im Betrieb über J6 aus U14 mit \qtyrange{5,05}{5,25}{\volt} an J6 (Sollwert \qty{5,2}{\volt}), USB-Kabel nur bei gezogener JP4 (Betriebsregel: Nutzer, 15.11.2026, eingearbeitet am 17.11.2026; ersetzt die erste Regel „nur an einem eingeschalteten Rechner“ vom selben Tag), keine 12 V an J6 oder BAT, kein Regler auf der Platine

Noch nicht bestätigt:

- [x] Festgelegt (Nutzer, 21.11.2026, vor der Fertigungsfreigabe): Sperrflächen: Freiraum an H1–H4 \qty{2,89}{\milli\metre} (Hülsenecke, Platzierungsbericht), an Modul-H2 \qty{3,50}{\milli\metre} (Unterlegscheibe Ø \qty{7}{\milli\metre}); dazu Sperrstreifen \qty{0,5}{\milli\metre} an jeder Kante, damit Freerouting den Kantenabstand einhält
- [x] Festgelegt (Nutzer, 21.11.2026): Schraube M3 $\times$ \qty{6}{\milli\metre} an H1–H4 ist DIN 84 mit Kopfdurchmesser \qty{5,5}{\milli\metre} (Rev.-B-BOM „SP M3X6, DIN 84“, kein Datenblatt); Freiraum um die Löcher siehe `knoten/reports/PLATZIERUNG.md`
- [x] Festgelegt (Nutzer, 21.11.2026): Strom des CAN-Moduls weit unter \qty{0,5}{\ampere}
- [ ] Isolierkörperhöhe der Modul-Stiftleiste \qty{2,50}{\milli\metre} (Länge der Abstandshülsen); betrifft nur die Scheibe an Modul-H2, nicht die Platine, offen bis zur Messung

Zu V0.2, vom Nutzer am 15.11.2026 als Rechenwerte bestätigt:

- [x] Strom am Netz 5V je Knoten im Mittel \qty{0,13}{\ampere} und in der WLAN-Spitze \qty{0,45}{\ampere} (S10); Lasten an J5-10 nicht eingerechnet
- [x] Durchlassspannung von D1 zwischen den Datenblattpunkten logarithmisch interpoliert (S8)
- [x] Leitungsweg J6 bis CAN-Modul hin und zurück \qty{120}{\milli\metre} mit \qty{0,5}{\milli\metre} Breite, Kupfer \qty{35}{\micro\metre} (1 oz) (S8); gilt bis Stufe 3, Stufe 4 rechnet mit der gerouteten Länge nach (20.11.2026: \qty{43,5}{\milli\metre}, \qty{0,0427}{\ohm}, S8)

Zu V0.2, vom Nutzer am 17.11.2026 als Rechenwert bestätigt (Vorschlag Claude):

- [x] Übergangswiderstand von JP4 mit beiden Kontaktstellen zusammen \qty{0,1}{\ohm} (S8). Nr. 19 und Nr. 35 nennen keinen Wert, deshalb wird der Spannungsfall über JP4 bei der Abnahme gemessen.

Zu V0.2, vom Nutzer am 17.11.2026 entschieden, oben eingetragen:

- [x] Pinzuordnung JP2, JP3 (Pin 2 am XIAO) und R3 bis R8 (Pin 1 am XIAO-Pin) in der Tabelle „KiCad-Symbol und -Footprint“ (vorher Vorschlag Claude)
- [x] Netznamen LED und TASTER bleiben, Hilfsnamen LED_K, TASTER_S1, J5_D0 bis J5_D7, Prüfung über Pins (Bauteilliste)
- [x] Stecker X15 für 5 V: DEUTSCH DTM, 2-polig (Kalitec KALI-1402; Nutzer, 21.11.2026, vorher AMP Superseal 1.5), in der Zuleitung zu jedem J6, kein XT60 für 5 V (Versorgung); Buchsen am Kabelbaum, Stifte am Knoten, Kammer 1 Plus, Kammer 2 Minus als Vorschlag Claude

Zu V0.2, Stufe 3, vom Nutzer am 17.11.2026 entschieden, oben eingetragen (Mechanik, Bestückungsdruck):

- [x] J6 an der rechten Kante unter dem Modul, Platine \qty{92,55}{\milli\metre} hoch
- [x] R1 und R2 um 90° gedreht
- [x] Druck „JP2 LED“, „JP3 S1“, „JP4 5V EXT“ und „J6 5V EXT“ statt der Referenzfelder, J5-7 und J5-8 als „NC“
- [x] Die Zahlen für „an einer Kante“, „neben“ und „getrennt“ bleiben als Kriterium (Claude) im Platzierungsbericht
- [x] `PinSocket_1x06` bleibt entfernt
- [x] S1 zwischen JP3 und JP2 bleibt so (Befund zur Bedienung, Mechanik)

Zu V0.2, Stufe 4, vom Nutzer am 21.11.2026 entschieden, oben eingetragen (Fertigung):

- [x] Freerouting 2.5.0 mit `--router.scoring.via_costs=30`, Bezugsstand SES aus `lauf_5`
- [x] Routing V0.2 freigegeben (DRC 0/0/0, 3 Durchkontaktierungen, Weg J6 bis Modul \qty{43,5}{\milli\metre}, \qty{0,0427}{\ohm})

Zu V0.2, Stufe 5, vom Nutzer am 21.11.2026 entschieden, oben eingetragen (Fertigung):

- [x] Loch zu Loch mindestens \qty{0,5}{\milli\metre} und Bohrung mindestens \qty{0,3}{\milli\metre} (vorher Annahme; Leiterbahn, Abstand, Restring, Durchkontaktierung und Kantenabstand seit Stufe 4 festgelegt, Material, Dicke und Kupfer seit 14.11.2026)
- [x] Stückzahl 5: JLCPCB fertigt Prototypen ab 5 Stück, gebraucht werden 4 (vorher Annahme „Mindestmenge des Fertigers“)
- [x] Schaltplan V0.2 bei den Fertigungsunterlagen, erzeugt aus dem Schaltplan (`knoten/scripts/export_schaltplan_pdf.sh`)
- [x] Fertigungsdaten V0.2 (Stufe 5) freigegeben, ZIP-SHA-256 `4109d840…a910`
- [x] Fertigungsfreigabe V0.2 (Nutzer, 21.11.2026): Passprobe der Platine, Passprobe J5, Sichtprüfung der Gerber-Daten und Urteil zum Bestückungsdruck bestanden

Zu V0.2 (Claude, 15.11.2026), nicht bestätigt:

- [x] Der Wannenstecker des Nutzers hat die Maße eines gängigen Typs (Nr. 34): bestätigt durch die Passprobe J5 (Nutzer, 21.11.2026)
- [ ] VBUS am eingeschalteten Rechner \qtyrange{4,75}{5,25}{\volt} (Grenzen der USB-2.0-Spezifikation, nicht abgelegt; S9)


## Am realen Bauteil zu prüfen

Diese Punkte lassen sich aus den Unterlagen nicht belegen. Die Prüfpunkte H-03 und H-04 stammen aus dem Hardware-Protokoll der früheren Rev. B; ihr Inhalt steht vollständig hier.

- [ ] **H-03:** Aufdruck der ICs auf dem CAN-Modul. Modul-U1 (SE5218) muss mit „218A…“ beginnen, das ist die 3,3-V-Variante. Modul-U2 trägt „2518FD“, Modul-U3 ist ATA6561 und nicht ATA6560. Für S4 ist der Aufdruck von Modul-U1 seit der Messung vom 14.11.2026 nur noch ein ergänzender Nachweis. Der Punkt bleibt offen (Nutzer, 14.11.2026).
- [ ] **H-04:** Stiftleisten Modul-K1 und Modul-K2 eingelötet und nach unten gerichtet. Beschriftung Modul-K2: VCC, GND, SCK, SDO, SDI, NCS. Modul-K1: VCC, GND, INT1, INT0, INT, CLKO. Pin 1 = VCC auf der Klemmenseite. Modul-K3: CANH und CANL laut Aufdruck.
- [x] **Messung Reglerspannung – gemessen am 14.11.2026 (Nutzer):** Modul allein an \qty{5}{\volt}, nicht in der Trägerplatine, INT (Modul-K1-5) gegen GND: **\qty{3,2}{\volt}**. Soll war etwa \qty{3,3}{\volt}. INT ist nach dem Power-on-Reset ein Push-Pull-Ausgang mit Ruhepegel HIGH und führt damit VDD des MCP2518FD (S4). Mit dieser Messung gilt S4 als belegt (Nutzer).
- [ ] **Messung Versorgung im Betrieb:** Spannung an Modul-K2-1 gegen GND mindestens \qty{4,5}{\volt} (Abnahme).
- [ ] **V0.2, Übergangswiderstand JP4:** Spannungsfall über der gesteckten JP4 im Betrieb über J6, im Mittel höchstens etwa \qty{13}{\milli\volt} (Abnahme). Kein Datenblatt nennt den Wert.
- [x] **Auflegeprobe J1/J2 – bestanden am 14.11.2026 (Nutzer):** Mit XIAO und CAN-Modul auf dem 1:1-Ausdruck von J1 und J2 hat alles gepasst. Das gilt nur für die Footprints J1 und J2. Der 1:1-Ausdruck der fertigen Platine vor der Bestellung bleibt offen (Abnahme). Vorgehen: `knoten/reports/Auflegeprobe_J1_J2_1zu1.pdf` mit „Tatsächliche Größe“ drucken. Beide 50-mm-Linien nachmessen, dann XIAO und CAN-Modul mit den Stiften nach unten auflegen. Alle Stifte müssen auf die Bohrungen treffen. USB-Seite, Klemmenseite und Pin 1 müssen mit dem Aufdruck übereinstimmen.
- [x] **V0.2, Passprobe J5 – bestanden am 21.11.2026 (Nutzer):** alle zehn Stifte auf den Pads, Nase zur Oberkante wie im Druck. Vorgehen: `knoten/reports/Auflegeprobe_J5_1zu1.pdf` mit „Tatsächliche Größe“ drucken, beide 50-mm-Linien nachmessen. Den vorhandenen Wannenstecker mit den Stiften nach unten auflegen: Alle zehn Stifte treffen die Bohrungen, der Körper deckt sich mit dem Umriss, die Nase liegt auf der Seite von Pin 1, 3, 5, 7, 9, das Dreieck am Stecker zeigt auf Pin 1. Maße des Steckers notieren (Typ unbekannt, Beleg Nr. 34 ist ein gängiger Typ). Dann die Pfostenbuchse mit Flachbandkabel aufstecken: Das Kabel geht auf der Seite der Nase ab, also über die Oberkante der Platine (Nutzer, 17.11.2026). Geht es zur anderen Seite ab, liegt es über R3 bis R8 und dem XIAO.
- [ ] **V0.2, Zählweise am Flachbandkabel:** Pfostenbuchse aufstecken, Durchgang messen: markierte Ader 1 an Pin 1, Ader 2 an Pin 2 bis Ader 10 an Pin 10. Die Zuordnung Ader zu Kontakt steht in keiner abgelegten Unterlage (Nr. 36 zeigt nur das Dreieck an Pin 1). Ebenso an X21 und X41 prüfen, dass das Kabel 1:1 durchverbindet.
- [ ] **V0.2, Spannung über J6:** siehe Abnahme. Ausgangsspannung von U14 unter Last notieren (Sollwert \qty{5,2}{\volt}).
- [ ] **Höhe der Modul-Stiftleiste:** Isolierkörperhöhe von Modul-K1/K2 messen. Bei \qty{2,50}{\milli\metre} gilt die Gesamthöhe von \qty{11,0}{\milli\metre} (DI 10MM + Scheibe \qty{1,0}{\milli\metre}). Bei einem anderen Wert ändert sich die Dicke der Scheibe entsprechend.

## In Stufe 1 zu belegen

Diese Punkte klärt die KI mit Quelle, bevor sie etwas in KiCad anlegt. Geklärt am 14.11.2026 aus Herstellerunterlagen, S4 zusätzlich durch die Messung am realen Modul vom 14.11.2026. Die Dateien liegen unter `knoten/referenzen/`, die Nummern verweisen auf `QUELLEN.csv`.

- [x] **S1** CAN-Modul: Lage und Reihenfolge der Anschlüsse, Raster, Lage von Schraubklemme, Modul-JP1 und Befestigungslöchern. Quelle: KiCad-Dateien im Hardware-Repository von Soldered.
- [x] **S2** CAN-Modul: Polzahl und Belegung der Schraubklemme.
- [x] **S3** CAN-Modul: Der im Schaltbild mit 5V bezeichnete Anschluss ist der Pin VCC.
- [x] **S4** CAN-Modul: Pegel an SDO und INT bei Versorgung mit \qty{5}{\volt}. Belegt durch die Messung vom 14.11.2026: INT gegen GND \qty{3,2}{\volt} (Nutzer). Der Aufdruck auf Modul-U1 (H-03) bleibt als ergänzender Punkt offen.
- [x] **S5** XIAO: Raster, Reihenabstand und Reihenfolge der 14 Randanschlüsse; Gleichheit bei Standard- und Plus-Variante.
- [x] **S6** XIAO: Verhalten von GPIO3 beim Reset, wenn INT des Moduls anliegt. Quelle: Datenblatt des ESP32-S3.

Zu V0.2 belegt am 15.11.2026 (Stufe 1), Abschnitte S7 bis S12 unten:

- [x] **S7** Wannenstecker 2 $\times$ 5: Bohrplan, Körper, Pin 1, Nase, Zählweise. Zählweise am Flachbandkabel offen (Passprobe).
- [x] **S8** D1 (1N5817, bis zur Entscheidung zu Stufe 1 1N5819): Gehäuse, Sperrspannung, Durchlassspannung, Spannung am CAN-Modul bei \qtyrange{5,05}{5,25}{\volt} an J6, seit 17.11.2026 mit dem Übergangswiderstand von JP4 (Rechenwert, bestätigt vom Nutzer, 17.11.2026).
- [x] **S9** XIAO: Einspeisung am 5V-Pin, Lage des 5V-Pins zu VBUS, Fälle mit USB und J6, seit 17.11.2026 mit gezogener JP4.
- [x] D6 und D7 bei Reset und Booten (Nr. 8), Hinweis bei F9.
- [x] **S10** Strom am Netz 5V je Knoten; Eignung von D1 und Leiterbahn.
- [x] **S11** Stiftleiste 1 $\times$ 2 und Kurzschlussbrücke für JP2, JP3 und JP4; Strombelastbarkeit für JP4.
- [x] **S12** Widerstand \qty{330}{\ohm} in der Bauform von R1 und R2.

### S1 – Anschlüsse und Mechanik des CAN-Moduls

**Beleg:** Layout `Soldered_CAN_MCP2518FDT_V1.1.1.kicad_pcb` (Nr. 3f), mit `pcbnew` ausgelesen. Gegengeprüft am Schaltplan V1.2.0 (Nr. 3b), an der Pinout-Grafik von Reichelt (Nr. 5) und an der Soldered-Dokumentation (Nr. 4).

Anders als bisher angenommen hat das Modul keine Reihe mit zehn Anschlüssen. Es hat **zwei 1 $\times$ 6-Stiftleisten Modul-K1 und Modul-K2** mit zusammen 12 Kontakten. VCC und GND liegen an beiden Leisten. Die Stifte sitzen auf der Unterseite (Lage B.Cu), das Modul wird mit der Bauteilseite nach oben gesteckt.

Koordinaten in Draufsicht auf die Bauteilseite des Moduls: Ursprung in der linken oberen Ecke, x nach rechts, y nach unten, Schraubklemme Modul-K3 links, Modul-K2 oben.

> [!important] Footprint J2
>
> Die Koordinaten gelten 1:1 für den Footprint J2 auf der Trägerplatine, in Draufsicht auf deren Bestückungsseite. Nicht spiegeln. Weil die Stifte auf der Unterseite des Moduls sitzen und das Modul mit der Bauteilseite nach oben steckt, deckt sich die Draufsicht auf das Modul mit der Draufsicht auf die Trägerplatine.

| Pin | x in mm | Modul-K2 (y = \qty{1,5}{\milli\metre}) | Modul-K1 (y = \qty{20,5}{\milli\metre}) |
|-----|---------|------------------|------------------|
| 1 | 18,45 | VCC (5V) | VCC (5V) |
| 2 | 20,99 | GND | GND |
| 3 | 23,53 | SCK | INT1 |
| 4 | 26,07 | SDO | INT0 |
| 5 | 28,61 | SDI | INT |
| 6 | 31,15 | NCS | CLKO |

- Raster \qty{2,54}{\milli\metre}, Bohrung im Modul \qty{1,0}{\milli\metre}. Pin 1 liegt jeweils auf der Seite der Schraubklemme.
- Reihenabstand Modul-K1 zu Modul-K2: \qty{19,00}{\milli\metre}, kein Vielfaches von \qty{2,54}{\milli\metre}.
- Umriss: \qty{38,0}{\milli\metre} $\times$ \qty{22,0}{\milli\metre}, Eckradius \qty{1,0}{\milli\metre}.
- Befestigungslöcher Modul-H2 und Modul-H1: Durchmesser \qty{3,2}{\milli\metre}, bei (3,0 | 3,0) und (35,0 | 3,0). Beide liegen auf der Seite von Modul-K2, \qty{32,0}{\milli\metre} voneinander entfernt. Auf der Seite von Modul-K1 gibt es keine.
- Modul-JP1: SMD-Lötbrücke auf der Oberseite bei (15,3 | 18,0), \qty{2,5}{\milli\metre} neben der Reihe von Modul-K1.
- Unterseite: Außer den Stiftleisten und dem Kupfertext „Version1.1.1.“ sitzt dort nichts.

**Einschränkung:** CAD-Daten gibt es nur für V1.1.1. V1.2.0 ist elektrisch gleich (gleiche Bauteile, Werte und Netze), mechanisch aber nur als Schaltplan-PDF belegt. Am vorhandenen Modul hat die Auflegeprobe des Footprints J2 am 14.11.2026 gepasst („Am realen Bauteil zu prüfen“). Für die fertige Platine bleibt der 1:1-Ausdruck unter „Abnahme“ offen. Ob die Stiftleisten ab Werk eingelötet sind, zeigt das Modul selbst (H-04).

### S2 – Schraubklemme Modul-K3

**Beleg:** wie S1, dazu die Netzliste, die aus `Soldered_CAN_MCP2518FDT_V1.1.1.kicad_sch` (Nr. 3e) exportiert wurde.

- zweipolig, Typ KF235-5.0, Raster \qty{5,0}{\milli\metre}
- Pin 1 = CANL bei y = \qty{13,5}{\milli\metre} (Seite Modul-K1), Pin 2 = CANH bei y = \qty{8,5}{\milli\metre} (Seite Modul-K2)
- Der Klemmenkörper schließt bündig mit der linken Schmalseite ab, die Kabel werden von links eingeführt.
- Kein GND an der Klemme. Die GND-Klemme J3 auf der Trägerplatine ist deshalb nötig.
- Modul-JP1 verbindet CANH über Modul-R1 = \qty{120}{\ohm} mit CANL.
- Verdrahtet wird nach dem Aufdruck am Modul.

### S3 – 5V ist der Pin VCC

**Beleg:** Netzliste V1.1.1 (Nr. 3e) und Pinout-Grafik von Reichelt (Nr. 5, Legende „VCC: 5V“). Das Netz heißt im Modulschaltplan `5V`. Es liegt an Modul-K1-1, Modul-K2-1, am Eingang VIN des Reglers Modul-U1 (SE5218), an dessen EN und an VCC des Transceivers Modul-U3 (ATA6561). GND verbindet Modul-K1-2 und Modul-K2-2.

Die Händlerangabe \qtyrange{2,7}{5}{\volt} reicht für CAN nicht aus. Der ATA6561 braucht VCC = \qtyrange{4,5}{5,5}{\volt} (Nr. 7).

### S4 – Pegel an SDO und INT

**Beleg aus Unterlagen:** Netzliste V1.1.1 (Nr. 3e), MCP2518FD-Datenblatt DS20006027B (Nr. 6, Register 3-2), SE5218-Datenblatt (Nr. 17).

- SDO (Modul-U2 Pin 12) und INT (Modul-U2 Pin 4) führen direkt vom MCP2518FD an die Stiftleisten. Pegelwandler und Pull-ups gibt es auf dem Modul nicht.
- VDD des MCP2518FD ist das Netz `3V3` aus dem Regler Modul-U1. Auch VIO des ATA6561 hängt an `3V3`.
- Der HIGH-Pegel ist damit höchstens VDD des Moduls. Bei der 3,3-V-Variante SE5218ALG-LF (±2 %) sind das höchstens \qty{3,366}{\volt}. Die Grenze der ESP32-S3-Eingänge liegt bei \qty{3,6}{\volt}.
- INT ist nach dem Power-on-Reset ein Push-Pull-Ausgang (IOCON.INTOD = 0). Die Firmware darf INTOD nicht auf Open-Drain setzen, weil auf dem Modul kein Pull-up sitzt.

**Messung (14.11.2026, Nutzer):** Modul allein an \qty{5}{\volt}, INT (Modul-K1-5) gegen GND: \qty{3,2}{\volt}. Soll war etwa \qty{3,3}{\volt}. Der HIGH-Pegel liegt damit unter der Grenze von \qty{3,6}{\volt} der ESP32-S3-Eingänge.

**Belegt (Festlegung Nutzer, 14.11.2026):** S4 gilt mit dieser Messung als belegt. Die Modul-BOM nennt keine Variante des Reglers. Der Aufdruck „218A…“ auf Modul-U1 (H-03) bleibt als ergänzender Nachweis offen.

### S5 – Randanschlüsse des XIAO

**Beleg:** Standardvariante aus dem Seeed-Footprint `XIAO-ESP32-S3-DIP.kicad_mod` (Nr. 25), Plus-Variante aus Seeeds KiCad-Platinendatei XIAO ESP32S3 Plus V1.0 (`doku/vorgaben/Seeed_Studio_XIAO_ESP32S3_Plus_V1.0_SCH&PCB_KICAD.zip`), D-Nummern und GPIO aus den Pin-Tabellen des Seeed-Wikis (Nr. 2).

| | Standard | Plus |
|---|---|---|
| Raster | \qty{2,54}{\milli\metre} | \qty{2,54}{\milli\metre} |
| Reihenabstand | \qty{15,24}{\milli\metre} | \qty{15,24}{\milli\metre} |
| Bohrung im XIAO | \qty{0,889}{\milli\metre} | \qty{0,85}{\milli\metre} |
| Umriss | \qty{21}{\milli\metre} $\times$ \qty{17,8}{\milli\metre} | \qty{21,1}{\milli\metre} $\times$ \qty{17,8}{\milli\metre} |

- Reihenfolge, bei beiden gleich: Pin 1 = D0 am USB-Ende, Pins 1 bis 7 = D0 bis D6. Pins 8 bis 14 laufen gegenüber vom anderen Ende zurück: D7, D8, D9, D10, 3V3, GND, 5V. 5V liegt also gegenüber von D0 am USB-Ende.
- Die Zuordnung D0 bis D10 zu den GPIOs ist bei beiden Varianten gleich.
- Die Zusatzanschlüsse D11 bis D19 des Plus sind Halblöcher am Rand. Sie liegen zwischen den Hauptanschlüssen, um \qty{1,27}{\milli\metre} versetzt und außerhalb der Stiftreihen, und stören eine 2 $\times$ 7-Aufnahme nicht.
- Laut Bestückungsdruck des Footprints ragt die USB-C-Buchse etwa \qty{1,5}{\milli\metre} über die Platinenkante des XIAO hinaus.

### S6 – GPIO3 beim Reset

**Beleg:** ESP32-S3 Datasheet v2.2 (Nr. 8), Kapitel 3, Tabellen 3-1, 3-5 und 2-2.

- Ab Werk stehen EFUSE_DIS_PAD_JTAG, EFUSE_DIS_USB_JTAG und EFUSE_STRAP_JTAG_SEL auf 0. GPIO3 wird dann ignoriert, JTAG läuft über den USB-Serial/JTAG-Controller.
- Auch bei gesetztem EFUSE_STRAP_JTAG_SEL wählt der Ruhepegel HIGH von INT (Push-Pull, S4) den USB-Serial/JTAG-Controller, also das Standardverhalten.
- GPIO3 hat keinen internen Pull-Widerstand (Tabelle 3-1: floating).
- Nebenbefund: GPIO1 (LED1), GPIO3 (INT) und GPIO4 (nCS) zeigen beim Einschalten einen Low-Glitch von typisch \qty{60}{\micro\second} (Tabelle 2-2). LED1 blitzt höchstens unsichtbar kurz auf. Der MCP2518FD wird erst nach dem Start von der Firmware initialisiert.

### S7 – Wannenstecker 2 $\times$ 5 (J5)

**Beleg:** CNC Tech 3020-XX-0100-00, Box Header 2,54 mm, gerade, bedrahtet (Nr. 34, 1 Seite). Der Nutzer hat die Stecker schon, ihr Typ ist nicht bekannt. Nr. 34 steht für einen gängigen Typ. Das Würth-Datenblatt (61201021621) war nicht abrufbar (HTTP 403, nicht umgangen).

- Bohrbild: Löcher mit \qty{1,02}{\milli\metre} Durchmesser, Raster \qty{2,54}{\milli\metre} in beiden Richtungen. Stift \qty{0,64}{\milli\metre} quadratisch, Diagonale \qty{0,905}{\milli\metre}. Der Footprint bohrt \qty{1,0}{\milli\metre}.
- Körper: Breite \qty{9,00}{\milli\metre}, Länge für 10 Kontakte A = \qty{20,32}{\milli\metre} $\pm$ \qty{0,30}{\milli\metre}, Höhe \qty{9,0}{\milli\metre}. Der Hof des Footprints umfasst den Körper auch mit Toleranz.
- Pin 1 ist am Körper mit einem Dreieck markiert. Die ungeraden Pins 1, 3, 5, 7, 9 liegen in einer Reihe, die geraden 2, 4, 6, 8, 10 in der anderen.
- Die Nase (Kodierschlitz) sitzt mittig in der Längswand auf der Seite der ungeraden Pins. Der Footprint `IDC-Header_2x05_P2.54mm_Vertical` zeichnet ihn dort (Mitte bei Pin 5, `check_lib.py`).
- Pfostenbuchse CNC Tech 3030-XX-0101-00 (Nr. 36): Gegenstück zu 3020, Pin 1 mit Dreieck markiert.
- **Offen:** Welche Ader des Flachbandkabels an welchen Kontakt geht (Ader 1 an Pin 1, Ader 2 an Pin 2 bis Ader 10 an Pin 10), steht in keiner abgelegten Unterlage. Geprüft wird das am vorhandenen Kabel („Am realen Bauteil zu prüfen“).

### S8 – D1: 1N5817, Spannung am CAN-Modul

**Beleg:** onsemi 1N5817/D Rev. 11 (Nr. 33): S. 2 Grenz- und Kennwerte, S. 5 Bild 7, S. 7 Gehäuse Case 59-10. Zum Abgleich Vishay 88525 (gleiche Höchstwerte bei \qty{1,0}{\ampere}, nicht abgelegt).

**Entscheidung (Nutzer, 15.11.2026):** D1 wird 1N5817 statt 1N5819, Gehäuse und Footprint bleiben. U14 wird auf \qty{5,2}{\volt} gestellt, an J6 liegen \qtyrange{5,05}{5,25}{\volt} (F13). Der 1N5819 steht in der Tabelle nur zum Vergleich.

| Größe | 1N5817 | 1N5819 | Quelle |
|---|---|---|---|
| Sperrspannung VRRM | \qty{20}{\volt} | \qty{40}{\volt} | Nr. 33 S. 2 |
| Dauerstrom IO | \qty{1,0}{\ampere} | \qty{1,0}{\ampere} | Nr. 33 S. 2 |
| vF max bei \qty{0,1}{\ampere} | \qty{0,32}{\volt} | \qty{0,34}{\volt} | Nr. 33 S. 2 |
| vF max bei \qty{1,0}{\ampere} | \qty{0,45}{\volt} | \qty{0,60}{\volt} | Nr. 33 S. 2 |
| vF max bei \qty{3,0}{\ampere} | \qty{0,75}{\volt} | \qty{0,90}{\volt} | Nr. 33 S. 2 |
| Sperrstrom max bei VRRM, \qty{25}{\celsius} | \qty{1,0}{\milli\ampere} | \qty{1,0}{\milli\ampere} | Nr. 33 S. 2 |

- Gehäuse DO-41: Körper \qtyrange{4,10}{5,20}{\milli\metre} lang, Durchmesser \qtyrange{2,00}{2,70}{\milli\metre}, Draht \qtyrange{0,71}{0,86}{\milli\metre}. Kathode am Ring (Nr. 33 S. 7). Der Footprint bohrt \qty{1,1}{\milli\metre} im Abstand \qty{10,16}{\milli\metre}. 1N5817 und 1N5819 haben dasselbe Gehäuse, der Wechsel ändert die Platine nicht.
- Sperrspannung bei einem Fehler: In Sperrrichtung liegen an D1 höchstens \qty{5,25}{\volt}, zum Beispiel bei verpoltem Stecker an J6 oder, entgegen F13, bei gesteckter JP4, gestecktem USB-Kabel und ausgeschaltetem U14.
- Sperrspannung bei zwei Fehlern zugleich: verpolter Stecker an J6 und, entgegen F13, gesteckte JP4 mit USB-Kabel. Gegen GND des Knotens liegt die Anode (J6-1) dann bei bis zu \qty{-5,25}{\volt}, die Kathode über 5V_D1, JP4 und das Netz 5V am VBUS des Rechners bei bis zu \qty{5,25}{\volt} (Annahme S9). An D1 liegen also bis \qty{10,5}{\volt} in Sperrrichtung. Geprüft am Stromlauf in F12 und an der Netzliste von Stufe 2. Das gilt, solange U14 nicht über einen der Wege unter „Verpolung“ kurzgeschlossen ist; sonst ist die Spannung kleiner. Durch D1 fließt dann höchstens der Sperrstrom, \qty{1,0}{\milli\ampere} bei VRRM und \qty{25}{\celsius} (Nr. 33 S. 2).
- Der 1N5817 hält \qty{20}{\volt}, also fast das Doppelte des Falls mit zwei Fehlern.
- Für \qty{0,13}{\ampere} und \qty{0,45}{\ampere} nennt das Datenblatt keinen Höchstwert. **Rechenwert (Nutzer, 15.11.2026):** vF wächst zwischen den Tabellenpunkten mit dem Logarithmus des Stroms, dazu kommt ein Bahnwiderstand. Dann liegt die Kennlinie unter der Geraden zwischen zwei Punkten auf logarithmischer Stromachse, und die Interpolation ist eine obere Grenze: $v_\mathrm{F}(I) \le v_\mathrm{F}(0{,}1) + (v_\mathrm{F}(1{,}0) - v_\mathrm{F}(0{,}1)) \cdot \log_{10}(I / \qty{0,1}{\ampere})$.
- Bild 7 (typische Kennlinie, ohne Angabe des Typs) zeigt bei \qty{25}{\celsius} und \qty{0,45}{\ampere} etwa \qty{0,37}{\volt}, bei \qty{0,02}{\ampere} etwa \qty{0,23}{\volt}; bei \qty{100}{\celsius} und \qty{0,02}{\ampere} etwa \qty{0,11}{\volt} (abgelesen).
- Leitungsweg auf der Platine, **Rechenwert (Nutzer, 15.11.2026), gilt bis Stufe 3:** hin und zurück \qty{120}{\milli\metre}, \qty{0,5}{\milli\metre} breit, \qty{35}{\micro\metre} Kupfer. Mit $\rho_\mathrm{Cu} = \qty{0,0172}{\ohm\milli\metre\squared\per\metre}$ sind das \qty{0,118}{\ohm}. Übergangswiderstände von J6 und J2 und der Kabelbaum vor J6 sind nicht eingerechnet. Die Grenzen \qtyrange{5,05}{5,25}{\volt} aus F13 gelten an der Klemme. Abschätzung aus der Platzierung (Stufe 3, 17.11.2026): J6-1 über D1 und JP4 bis J2-1 und über GND von J2-2 zurück nach J6-2, Summe der Abstände in x und y von Pad zu Pad \qty{91,0}{\milli\metre} (`knoten/reports/PLATZIERUNG.md`); der Rechenwert \qty{120}{\milli\metre} bleibt bis Stufe 4. Der Stecker X15 (Entscheidung Nutzer, 17.11.2026) liegt vor J6, die Grenzen gelten weiter an J6 und die Rechnung ändert sich nicht. Seine zwei Kontakte kosten bei \qty{0,45}{\ampere} neu unter \qty{3}{\milli\volt} (je höchstens \qty{3}{\milli\ohm}), an der Grenze nach den Prüfungen des Herstellers \qty{4,5}{\milli\volt} (\qty{5}{\milli\volt} je Ampere und Kontakt; TE 108-20090 Rev. C3, nicht abgelegt). Sie gehen zulasten der Reserve zwischen U14 und J6. Stufe 4 nennt die Leiterbahnlänge von J6 bis Modul-VCC und rechnet den Spannungsfall damit nach (folgender Punkt).
- **Geroutet (Stufe 4, erzeugt am 20.11.2026, vom Nutzer am 21.11.2026 freigegeben; `knoten/reports/ROUTING.md`, Abschnitt „Weg J6 bis CAN-Modul“):** Alle Strecken liegen als Leiterbahn mit \qty{0,50}{\milli\metre} Breite vor, ohne Durchkontaktierung. J6-1 bis D1-2 \qty{6,03}{\milli\metre} (5V_EXT, B.Cu), D1-1 bis JP4-1 \qty{7,00}{\milli\metre} (5V_D1, B.Cu), JP4-2 bis J2-7 \qty{12,31}{\milli\metre} (5V, F.Cu), zurück J2-8 bis J6-2 \qty{18,14}{\milli\metre} (GND, B.Cu). Zusammen \qty{43,5}{\milli\metre} statt \qty{120}{\milli\metre}, Widerstand \qty{0,0427}{\ohm} statt \qty{0,118}{\ohm}. Gespeist wird das Modul über J2-7 (Modul-K1-1), der Rückweg beginnt an J2-8 (Modul-K1-2). J2-1 (Modul-K2-1, \qty{31,3}{\milli\metre} ab JP4-2) und J2-2 liegen über das Modul parallel (S3) und senken den Widerstand nur. Der Rückweg zählt nur die GND-Leiterbahn; die GND-Fläche auf der Unterseite liegt parallel dazu, der Wert ist also eine obere Grenze (Ansatz Claude). Pads gelten als Knoten ohne Länge.
- Übergangswiderstand JP4, **Rechenwert (Vorschlag Claude, 17.11.2026, bestätigt vom Nutzer, 17.11.2026): \qty{0,1}{\ohm}** für beide Kontaktstellen Stift–Brücke zusammen. Nr. 35 (Kurzschlussbrücke) und Nr. 19 (Stiftleiste) nennen keinen Übergangswiderstand, nur den Nennstrom. Anhalt: Für den Wannenstecker mit gleichem Stift \qty{0,64}{\milli\metre} nennt Nr. 34 einen Kontaktwiderstand von höchstens \qty{20}{\milli\ohm} je Kontakt (Contact Resistance), das wären \qty{0,04}{\ohm} für zwei Kontaktstellen. Der Rechenwert lässt Reserve für Verschmutzung und Steckzyklen. Weil kein Datenblatt ihn nennt, wird der Spannungsfall über JP4 bei der Abnahme gemessen. Weg und JP4 zusammen: \qty{0,218}{\ohm}.

Spannung am CAN-Modul $U_\mathrm{K2} = U_\mathrm{J6} - v_\mathrm{F} - I \cdot \qty{0,218}{\ohm}$, Strom aus S10. Die Spalte vF ist aufgerundet, $U_\mathrm{K2}$ ist mit dem ungerundeten vF gerechnet und auf \qty{0,01}{\volt} gerundet.

| Fall | Strom | vF | $U_\mathrm{J6} = \qty{5,05}{\volt}$ | $U_\mathrm{J6} = \qty{5,15}{\volt}$ | $U_\mathrm{J6} = \qty{5,25}{\volt}$ |
|---|---|---|---|---|---|
| Mittel | \qty{0,13}{\ampere} | höchstens \qty{0,34}{\volt} | \qty{4,69}{\volt} | \qty{4,79}{\volt} | \qty{4,89}{\volt} |
| WLAN-Spitze | \qty{0,45}{\ampere} | höchstens \qty{0,41}{\volt} | \qty{4,55}{\volt} | \qty{4,65}{\volt} | \qty{4,75}{\volt} |
| sehr kleiner Strom | gegen \qty{0}{\ampere} | mindestens \qty{0}{\volt} | höchstens \qty{5,05}{\volt} | höchstens \qty{5,15}{\volt} | höchstens \qty{5,25}{\volt} |

Mindestspannung an J6 für \qty{4,5}{\volt} am Modul, aufgerundet: \qty{4,87}{\volt} im Mittel und \qty{5,01}{\volt} in der Spitze. Die untere Grenze von \qty{5,05}{\volt} liegt \qty{0,04}{\volt} über dem Wert für die Spitze (ohne JP4 waren es \qty{4,86}{\volt}, \qty{4,96}{\volt} und \qty{0,09}{\volt}). Zum Vergleich der 1N5819: \qty{4,90}{\volt} und \qty{5,11}{\volt}; mit ihm reichten \qty{5,05}{\volt} an J6 in der Spitze nicht.

- Mit der strengsten Grenze (vF = \qty{0,45}{\volt}, der Höchstwert bei \qty{1,0}{\ampere}, für jeden Strom) bleiben bei \qty{5,05}{\volt} an J6 in der Spitze \qty{4,50}{\volt} (genau \qty{4,502}{\volt}). Dafür sind mindestens \qty{5,05}{\volt} an J6 nötig (genau \qty{5,048}{\volt}). Die Grenze wird damit gerade noch eingehalten, ohne Reserve.
- Mit dem typischen Wert aus Bild 7 (\qty{0,37}{\volt} bei \qty{0,45}{\ampere}) ergeben sich bei \qty{5,05}{\volt} an J6 in der Spitze etwa \qty{4,58}{\volt}.
- Obere Grenze: Bei sehr kleinem Strom geht vF gegen null, das Datenblatt nennt keinen Mindestwert. Deshalb gilt $U_\mathrm{K2} \le U_\mathrm{J6} \le \qty{5,25}{\volt}$. Das liegt unter der Obergrenze von \qty{5,5}{\volt} des ATA6561 (Nr. 7). Typisch fallen bei \qty{0,02}{\ampere} noch \qtyrange{0,11}{0,23}{\volt} an D1 ab (Bild 7, abgelesen).
- Die Unterspannungserkennung des ATA6561 spricht zwischen \qty{2,75}{\volt} und \qty{4,5}{\volt} an (Vuvd(VCC), Nr. 7 S. 10). Unter \qty{4,5}{\volt} ist also nicht sicher, dass der Transceiver sendet.
- **Nachrechnung mit dem gerouteten Weg (Stufe 4, 20.11.2026, vom Nutzer am 21.11.2026 freigegeben):** $U_\mathrm{K2} = U_\mathrm{J6} - v_\mathrm{F} - I \cdot (\qty{0,1}{\ohm} + \qty{0,0427}{\ohm})$. Bei \qty{5,05}{\volt}, \qty{5,15}{\volt} und \qty{5,25}{\volt} an J6: im Mittel \qty{4,70}{\volt}, \qty{4,80}{\volt} und \qty{4,90}{\volt}, in der WLAN-Spitze \qty{4,58}{\volt}, \qty{4,68}{\volt} und \qty{4,78}{\volt}. Mindestspannung an J6 für \qty{4,5}{\volt} am Modul, aufgerundet: \qty{4,86}{\volt} im Mittel und \qty{4,97}{\volt} in der Spitze. Die untere Grenze von \qty{5,05}{\volt} liegt damit \qty{0,08}{\volt} über dem Wert für die Spitze (mit dem Rechenwert \qty{0,04}{\volt}). Mit der strengsten Grenze für vF (\qty{0,45}{\volt}) bleiben bei \qty{5,05}{\volt} in der Spitze \qty{4,54}{\volt} statt \qty{4,502}{\volt}. Die Tabelle oben bleibt als Rechnung mit dem Rechenwert stehen.
- **Ergebnis:** Mit dem 1N5817, gesteckter JP4 und \qtyrange{5,05}{5,25}{\volt} an J6 liegen am CAN-Modul im Mittel mindestens \qty{4,69}{\volt}, in der WLAN-Spitze mindestens \qty{4,55}{\volt} und höchstens \qty{5,25}{\volt}. Die \qty{4,5}{\volt} werden in allen Fällen eingehalten, mit der strengsten Grenze für vF nur knapp (\qty{4,502}{\volt}). Hält JP4 die \qty{0,1}{\ohm} nicht ein, wird die Reserve kleiner. Der geroutete Weg ist mit \qty{43,5}{\milli\metre} kürzer als der Rechenwert von \qty{120}{\milli\metre} (Stufe 4, freigegeben am 21.11.2026, Nachrechnung oben). Die Messung im Betrieb über J6 steht unter „Abnahme“.
- Verlustleistung D1 (1N5817): im Mittel höchstens etwa \qty{0,05}{\watt}, in der Spitze höchstens etwa \qty{0,19}{\watt}. An JP4 in der Spitze etwa \qty{0,02}{\watt}.

### S9 – XIAO: 5V-Pin, VBUS und Einspeisung

**Beleg:** Seeed-Wiki (Nr. 2), Schaltpläne XIAO ESP32-S3 Standard/Sense v1.4 (Nr. 31) und Plus V1.1 (Nr. 32), jeweils Blatt 4/4.

- Seeed-Wiki, „Power Pins“ (Nr. 2): „5V – This is 5v out from the USB port. You can also use this as a voltage input but you must have some sort of diode (schottky, signal, power) between your external power source and this pin with anode to battery, cathode to 5V pin.“ D1 erfüllt das: Anode an J6, Kathode am 5V-Pin.
- Seeed-Wiki (Nr. 2): „When you use battery power, there will be no voltage on the 5V pin.“ Die abgelegte Fassung Nr. 2 enthält beide Sätze, ein neuer Abruf war nicht nötig.
- Schaltpläne (Nr. 31, 32): Die VBUS-Kontakte der USB-C-Buchse (A4/B9, B4/A9) und der 5V-Pin des XIAO (Pin 14, im Schaltplan „VBUS“) liegen auf demselben Netz VBUS. **Zwischen VBUS und dem 5V-Pin sitzt keine Diode.** Die Diode D2 (LMBR4010BST5G) liegt zwischen VBUS und VIN, dem Eingang des Reglers U3. Das Lade-IC U4 hängt an VBUS. Standard und Plus sind darin gleich.

Folgen, wenn USB und J6 zugleich angeschlossen sind. Die ersten drei Fälle beschreiben, was bei gesteckter JP4 passiert; sie bleiben als Begründung für JP4 stehen. Der vierte Fall ist der Betrieb mit USB nach F13. **Belegt:** 5V-Pin gleich VBUS ohne Diode (Nr. 31, 32), Höchstwerte und typische Kennlinie von vF (Nr. 33), \qtyrange{5,05}{5,25}{\volt} an J6 (F13). **Annahme:** VBUS am eingeschalteten Rechner \qtyrange{4,75}{5,25}{\volt} (Grenzen der USB-2.0-Spezifikation, nicht abgelegt). **Einschätzung** von Claude, aus den Schaltplänen abgeleitet und nicht gemessen: alles Weitere in der Tabelle.

| Fall | Was passiert | Bewertung |
|---|---|---|
| JP4 gesteckt, PC an | Das Netz 5V hinter D1 und JP4 liegt auf VBUS des Rechners, also bei \qtyrange{4,75}{5,25}{\volt} (Annahme). D1 leitet, sobald $U_\mathrm{J6} - v_\mathrm{F}$ über VBUS liegt. Typisch beginnt das bei \qtyrange{0,11}{0,23}{\volt} Unterschied (Bild 7, \qty{0,02}{\ampere}). Bei \qty{5,2}{\volt} an J6 leitet D1 also schon, wenn VBUS unter etwa \qty{5,0}{\volt} liegt. Ungünstigster Fall: \qty{5,25}{\volt} an J6 und \qty{4,75}{\volt} VBUS, \qty{0,5}{\volt} Unterschied. Dann versorgt J6 den Knoten allein. Nimmt der USB-Anschluss Strom auf, fließt der Rest in den Rechner. Einschätzung mit Bild 7 und \qtyrange{0,2}{0,5}{\ohm} für VBUS- und GND-Ader des USB-Kabels, JP4 und die Leiterbahn: D1 führt \qtyrange{0,3}{0,65}{\ampere}, davon fließen nach Abzug des Knotenstroms (\qty{0,13}{\ampere}) bis etwa \qty{0,5}{\ampere} in den USB-Anschluss. Ob der Anschluss Strom aufnimmt oder eine Rückstromsperre hat, ist nicht belegt. Ohne Aufnahme steigt VBUS bis etwa $U_\mathrm{J6} - v_\mathrm{F}$, höchstens \qty{5,25}{\volt}. | Rückspeisung möglich, je Knoten bis etwa \qty{0,5}{\ampere} (Einschätzung); deshalb JP4 gezogen (F13) |
| JP4 gesteckt, PC aus oder im Ruhezustand, Kabel gesteckt | VBUS des Rechners führt keine oder eine abgeschaltete Spannung. D1 leitet, am USB-Anschluss des Rechners liegt das Netz 5V, bei \qtyrange{5,05}{5,25}{\volt} an J6 etwa \qtyrange{4,55}{5,25}{\volt} (S8). Wie viel Strom in den Rechner fließt, hängt davon ab, ob dessen Anschluss eine Rückstromsperre hat; das ist nicht belegt. Begrenzt wird der Strom nur durch D1 (Dauerstrom \qty{1,0}{\ampere}) und U14. | Rückspeisung in den Rechner; deshalb JP4 gezogen (F13) |
| JP4 gesteckt, nur J6, kein Kabel | Netz 5V \qtyrange{4,55}{5,25}{\volt} (S8). Die VBUS-Kontakte der offenen USB-C-Buchse führen diese Spannung. Der XIAO läuft über D2 und U3. Das Lade-IC U4 sieht Spannung an VBUS; laut Nr. 2 leuchtet die rote Lade-LED ohne Akku nach dem Anstecken und erlischt nach 30 s (Annahme: bei J6 ebenso). | Betrieb über J6, wie vorgesehen |
| JP4 gezogen, USB gesteckt | Zwischen J6 und dem Netz 5V ist der Stromkreis offen. 5V_D1 hängt nur an der Kathode von D1 und an Pin 1 von JP4. Aus J6 fließt kein Strom in den Knoten und nicht in den USB-Anschluss; USB-Spannung gelangt weder über JP4 noch über D1 in den Kabelbaum. Der Knoten läuft nur über USB, am Netz 5V liegt VBUS des Rechners. An J6, D1 und Pin 1 von JP4 liegt weiter die Spannung des Kabelbaums, höchstens \qty{5,25}{\volt}. GND bleibt über J3, J5-9 und J6-2 mit den anderen Knoten verbunden. | Betrieb mit USB nach F13, keine Rückspeisung |

**Entscheidung (Nutzer, 15.11.2026, eingearbeitet am 17.11.2026):** Die Platine bekommt die Steckbrücke JP4 zwischen der Kathode von D1 (Netz 5V_D1) und dem Netz 5V (F12). Ein USB-Kabel steckt nur bei gezogener JP4; JP4 wird vor dem Anstecken des Kabels gezogen und erst nach dem Abziehen wieder gesteckt (F13). Grund: Bei eingeschaltetem Rechner können bis etwa \qty{0,5}{\ampere} in den USB-Anschluss fließen. Die erste Betriebsregel vom selben Tag trennte nichts, und J6 hat keinen Stecker, der sich zum Flashen ziehen ließe.

### S10 – Strom am Netz 5V je Knoten

**Belege:** Seeed-Wiki (Nr. 2), ESP32-S3 Datasheet (Nr. 8), MCP2518FD (Nr. 6), ATA6561 (Nr. 7).

| Verbraucher | Mittel | WLAN-Spitze | Quelle |
|---|---|---|---|
| XIAO mit WLAN, aktiv | \qty{100}{\milli\ampere} (typisch) | – | Nr. 2, „Wi-Fi Enabled Power Consumption (Typ.) Active Mode: 100 mA“ |
| ESP32-S3 sendet 802.11b mit \qty{21}{dBm} | – | \qty{340}{\milli\ampere} (Spitze, an \qty{3,3}{\volt}) | Nr. 8 S. 66 Tab. 5-7 |
| übriger XIAO | im Mittelwert enthalten | \qty{19}{\milli\ampere} | Nr. 2, Type-C 5V@19mA |
| MCP2518FD über den Regler des Moduls | \qty{20}{\milli\ampere} (max) | \qty{20}{\milli\ampere} (max) | Nr. 6 S. 78 (IDD) |
| ATA6561 | \qty{5}{\milli\ampere} (rezessiv, max) | \qty{70}{\milli\ampere} (dominant, max) | Nr. 7 S. 10 (IVCC_rec, IVCC_dom) |
| LED1, R2 | < \qty{1}{\milli\ampere} | < \qty{1}{\milli\ampere} | Abschätzung (Versorgung) |
| zusammen | etwa \qty{0,13}{\ampere} | etwa \qty{0,45}{\ampere} | als Rechenwerte bestätigt (Nutzer, 15.11.2026) |

- **Annahme:** Der Regler U3 des XIAO ist ein Abwärtswandler (SGM6029, Nr. 31). Der Strom an \qty{5}{\volt} ist bei einem Wirkungsgrad über \qty{66}{\percent} kleiner als der an \qty{3,3}{\volt}. Die \qty{340}{\milli\ampere} sind deshalb als obere Grenze angesetzt. Der Regler des CAN-Moduls ist ein Linearregler (SE5218, Nr. 17), der Strom ist gleich.
- Nicht eingerechnet: Lasten an J5-10 (3V3 für Aktor- oder Sensorplatine) und an J5-1 bis J5-6. Laden eines Akkus entfällt, die BAT-Pads bleiben frei.
- **D1:** Dauerstrom \qty{1,0}{\ampere} (Nr. 33 S. 2, bei TA \qty{55}{\celsius}). Die Spitze von \qty{0,45}{\ampere} ist kurz und liegt darunter. Reicht.
- **JP4:** Nennstrom \qty{3,0}{\ampere} für Kurzschlussbrücke (Nr. 35) und Stiftleiste (Nr. 19), das 6,7-Fache der Spitze von \qty{0,45}{\ampere}. Reicht (S11).
- **Leiterbahn \qty{0,5}{\milli\metre}:** Spannungsfall siehe S8 (\qty{0,98}{\milli\ohm} je Millimeter). Erwärmung bei \qty{0,45}{\ampere}: Einschätzung unkritisch; eine Norm zur Strombelastbarkeit von Leiterbahnen (IPC-2221) liegt nicht vor, Beleg offen.

### S11 – Stiftleiste 1 $\times$ 2 und Kurzschlussbrücke (JP2, JP3, JP4)

**Beleg:** Binder/MPE Serie 087 (Nr. 19) und MPE-Garry Serie 149 (Nr. 35). Würth (60900213421) war nicht abrufbar (HTTP 403, nicht umgangen).

- Stiftleiste Serie 087, einreihig für 1 bis 50 Kontakte (Variation 1 = 001 bis 050), also auch 087-1-002. Stift \qty{0,64}{\milli\metre} quadratisch, Raster \qty{2,54}{\milli\metre} (Nr. 19).
- Kurzschlussbrücke Serie 149: Raster \qty{2,54}{\milli\metre}, 2 Kontakte, Gegenstift \qty{0,64}{\milli\metre} quadratisch, \qty{3,0}{\ampere}; offen, geschlossen oder offen kurz (Nr. 35).
- Footprint `PinHeader_1x02_P2.54mm_Vertical`: Raster \qty{2,54}{\milli\metre}, Bohrung \qty{1,0}{\milli\metre} > Stiftdiagonale \qty{0,905}{\milli\metre} (`check_lib.py`).
- **JP4 (17.11.2026):** gleiche Teile. Strombelastbarkeit: Kurzschlussbrücke „Rated current 3,0 A“ (Nr. 35), Stiftleiste „Rated current 3,0 A“ (Nr. 19). JP4 führt im Mittel \qty{0,13}{\ampere} und in der WLAN-Spitze \qty{0,45}{\ampere} (S10), also höchstens \qty{15}{\percent} des Nennstroms. Auch die Einschätzung für den Fall „JP4 gesteckt, PC an“ in S9 (D1 bis \qty{0,65}{\ampere}) liegt darunter. Bei verpoltem Stecker sperrt D1, JP4 liegt dann nicht im Kurzschlusskreis. Einen Übergangswiderstand nennen Nr. 19 und Nr. 35 nicht, Rechenwert in S8.

### S12 – Widerstand \qty{330}{\ohm} (R3 bis R8)

**Beleg:** Yageo MF (Nr. 21), wie R1 und R2.

- Reihe MF0207: Werte \qty{1}{\ohm} bis \qty{10}{\mega\ohm} in E24 und E96, \qty{330}{\ohm} gehört zu E24. Körper \qty{6,3}{\milli\metre}, Durchmesser \qty{2,4}{\milli\metre}, Draht \qty{0,55}{\milli\metre}, \qty{0,6}{\watt} bei \qty{70}{\celsius}. Footprint wie R1 und R2.
- Der Nutzer will R3 bis R8 aus seinem Sortiment nehmen (\qty{0,25}{\watt}, `doku/liste.md`). Die Bauform dieser Widerstände ist nicht belegt; vor dem Bestücken Körperlänge und Drahtdurchmesser messen. Bei \qty{330}{\ohm} und \qty{3,3}{\volt} fallen höchstens etwa \qty{33}{\milli\watt} an.

## Quellen

- Schaltbild `CAN_Lernpruefstand_2x_XIAO_2x_MCP2518_16x9.svg`, Stand 11.09.2026
- Hardware-Bericht XIAO ESP32S3 Plus, ausgelesen am 13.09.2026
- [Seeed Studio: Getting Started with XIAO ESP32-S3](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/)
- [Soldered: MCP2518, Hardware details](https://docs.soldered.com/mcp2518/hardware/)
- [Soldered: MCP2518, Overview](https://docs.soldered.com/mcp2518/overview/)
- [Soldered: Hardware-Repository zum CAN Transceiver MCP2518 board](https://github.com/SolderedElectronics/CAN-Transceiver-MCP2518-board-hardware-design)
- [Soldered: ESPHome-Komponente zum MCP2518FD-Breakout](https://github.com/SolderedElectronics/Soldered-MCP2518FD-ESPHome-Component)
- [Reichelt: DEBO CAN MCP2518](https://www.reichelt.com/de/en/shop/product/developer_boards_-_can_module_mcp2518-376524)

Lokal abgelegte Fassungen mit Abrufdatum und SHA-256 stehen in `knoten/referenzen/QUELLEN.csv`. Verwendet wurden:

- Nr. 2 `Seeed_Wiki_xiao_esp32s3_getting_started.html`
- Nr. 3b `Soldered_CAN_MCP2518_V1.2.0_Schematic.pdf`, Nr. 3c/3d Modul-BOMs V1.2.0 und V1.1.1, Nr. 3e `Soldered_CAN_MCP2518FDT_V1.1.1.kicad_sch`, Nr. 3f `Soldered_CAN_MCP2518FDT_V1.1.1.kicad_pcb` (Repository-Commit `63d637a9`)
- Nr. 4 `Soldered_Docs_mcp2518_hardware.html`, Nr. 5 `Reichelt_DEBO_CAN_MCP2518_01.pdf`
- Nr. 6 `Microchip_MCP2518FD_DS20006027B.pdf`, Nr. 7 `Microchip_ATA6560_ATA6561_DS20005991A.pdf`
- Nr. 8 `Espressif_ESP32-S3_Datasheet_en.pdf` (v2.2)
- Nr. 10 `Omron_B3F_en.pdf`, Nr. 14 `Keystone_Catalog_M65p56_THM_TestPoints_5010_5011.pdf`
- Nr. 17 `SEAWARD_SE5218.pdf`
- Nr. 18 `BinderMPE_094-1-0xx_Buchsenleisten.pdf`, Nr. 19 `BinderMPE_087-1-0xx_Stiftleisten.pdf`
- Nr. 21 `Yageo_MF_2MFXX_TDS.pdf`, Nr. 22 `Kingbright_L-7104SURDK.pdf`, Nr. 24 `FREI_DI_10MM.pdf`
- Nr. 25 `Seeed_XIAO_Series_KiCad_Footprints.zip` (Seeed-Footprintbibliothek, Abruf 14.11.2026)
- Nr. 28 `PhoenixContact_MKDS_1.5-2-5.08_1715721_DB-DE.pdf` (Phoenix-Katalogexport 1715721 vom 09.11.2026, bezogen über Reichelt)
- Nr. 29 `Keystone_Catalog_K75p62_THM_TestPoints_5010_5011.pdf` (Keystone-Katalog K75 S. 62, von DigiKey verlinkt)
- Nr. 31 `Seeed_XIAO_ESP32S3_v1.4_SCH_260226.pdf`, Nr. 32 `Seeed_XIAO_ESP32S3_Plus_V1.1_SCH_260115.pdf` (Schaltpläne XIAO, Abruf 15.11.2026 bei Seeed, V0.2)
- Nr. 33 `onsemi_1N5817-1N5819_1N5817-D_Rev11.pdf` (D1, V0.2)
- Nr. 34 `CNCTech_3020-XX-0100-00_Wannenstecker_2.54mm_gerade.pdf`, Nr. 36 `CNCTech_3030-XX-0101-00_Pfostenbuchse_2.54mm.pdf` (J5, V0.2)
- Nr. 35 `MPE_149_Kurzschlussbruecke_2.54mm.pdf` (JP2, JP3, JP4, V0.2)
- Nr. 27 `JLCPCB_pcb-capabilities_2026-11-14.html` (JLCPCB-Fertigungsgrenzen, Abruf 14.11.2026)
- Nr. 30 `JLCPCB_KiCad9_Gerber_Drill_2026-11-14.html` (JLCPCB-Anleitung Gerber und Bohrdaten aus KiCad 9, Stand 10.11.2026; für KiCad 10 gibt es keine; Abruf 14.11.2026)
- Nr. 26 `Seeed_XIAO_ESP32S3_v1.1_Dimensioning.dxf` (Maßzeichnung der Standardvariante, nur abgelegt, nicht ausgewertet)
- `doku/vorgaben/Seeed_Studio_XIAO_ESP32S3_Plus_V1.0_SCH&PCB_KICAD.zip` (7z-Archiv, KiCad-Platinendatei des XIAO Plus)

Nicht abgelegt, Recherche Claude am 21.11.2026 (Stecker X15 DEUTSCH DTM und Wandler U14, außerhalb der Platine). Die Fundstellen sind nicht heruntergeladen:

- TE Connectivity, Produktseite DEUTSCH DTM: Kontakte Größe 20, \qty{7,5}{\ampere}, Leiter AWG 22 bis 14. Fundstelle: <https://www.te.com/en/products/connectors/automotive-connectors/intersection/deutsch-dtm-connectors.html>
- Kalitec KALI-1402, Händlerseite: Setinhalt, Leiterquerschnitt, Schutzart. Fundstelle: <https://www.kabelschuhe-shop.de/Kalitec-KALI-1402>
- Pololu D30V30MAS, Produktseite 4875: Ein- und Ausgangsbereich, Schutzfunktionen. Fundstelle: <https://www.pololu.com/product/4875>

Bis 21.11.2026 für den Superseal (Recherche Claude im Chat am 17.11.2026, nicht gegengelesen): TE-Produktspezifikation 108-20090 Rev. C3, <https://www.farnell.com/datasheets/1918084.pdf>, und TE-Katalog AMP Superseal 1.5, <https://www.customconnectorkits.com/cdn/shop/files/AMP_SUPERSEAL_1.5_Catalog.pdf>.

Bezugsdaten von Reichelt, abgerufen am 14.11.2026 (nicht lokal abgelegt):

- [MPE 094-1-007](https://www.reichelt.de/de/de/shop/produkt/buchsenleisten_2_54_mm_1x07_gerade-119916), [MPE 094-1-006](https://www.reichelt.de/de/de/shop/produkt/buchsenleisten_2_54_mm_1x06_gerade-119915), [MPE 087-1-006](https://www.reichelt.de/de/de/shop/produkt/stiftleisten_2_54_mm_1x06_gerade-119883)
- [MKDS 1,5 2 5,08](https://www.reichelt.de/de/de/shop/produkt/leiterplattenklemme_2_polig_rm_5_08_mm_0_14_-_1_5_mm_-440491)
- [DI 10MM](https://www.reichelt.de/de/de/shop/produkt/distanzhuelsen_metall_6-kant_m3_10mm-7119), [DI 12MM](https://www.reichelt.de/de/de/shop/produkt/distanzhuelsen_metall_6-kant_m3_12mm-44769), [ECON D3X11A5MT](https://www.reichelt.de/de/de/shop/produkt/abstandsbolzen_messing_m3_11_mm_innen_aussen-405417)
