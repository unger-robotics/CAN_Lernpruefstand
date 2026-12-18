---
titel: CAN-Lernprüfstand – Botschaften im Vier-Knoten-Aufbau
typ: botschaftskatalog
tags: [can-lernpruefstand, can, botschaften, vier-knoten]
verwandt: [Anforderungen, liste, lab_can.dbc, pruefstand_4k.dbc]
status: festgelegt
datum: 2026-11-21
---

# CAN-Lernprüfstand – Botschaften im Vier-Knoten-Aufbau

Botschaften zwischen BMS, Sensor, Aktor und Dashboard (Festlegung A5 in `doku/Anforderungen.md`). **Kennungen, Takte und Zeitüberwachung sind festgelegt** (Festlegung A6, Nutzer, 21.11.2026). Der Katalog steht in `firmware/can_4k/pruefstand_4k.dbc`; seine Signale und ihre Lage im Rahmen sind ein Vorschlag. Prüfung: `make -C firmware can-4k-pruefen`. Firmware dafür gibt es noch nicht.

Dieselbe Tabelle steht im Plan `doku/schaltplan/CAN_Lernpruefstand_4x_Knoten_16x9.svg`, erzeugt von `gen_vier_knoten.py` (`rows`, Begründungen in `meta['can']`). Wer eine Kennung oder einen Takt ändert, ändert beide.

Grundlage ist die Prüfung der CAN-Botschaften vom 21.11.2026 (Claude im Chat). Sie hat zwei Kennungen des ersten Entwurfs verschoben und den Katalog um Zeitüberwachung und Diagnose ergänzt, siehe „Änderungen gegenüber dem Entwurf vom 15.11.2026“.

## Bus

- Classic CAN, 11-Bit-Kennungen, 8 Byte je Botschaft, 500 kbit/s wie `knoten_a` und `knoten_b` im Labor (Festlegung A6).
- Linie BMS – Sensor – Aktor – Dashboard, Abschluss JP1 nur am BMS und am Dashboard.
- Die Knoten sind nummeriert: n = 1 BMS, 2 Sensor, 3 Aktor, 4 Dashboard.

## Botschaften

| Kennung | Sender    | Empfänger        | Inhalt                                                | Takt                            |
|---------|-----------|------------------|-------------------------------------------------------|---------------------------------|
| 0x040   | Dashboard | Aktor            | Stoppanforderung als Zustand (an/aus), Klemme 15      | 100 ms, bei Änderung sofort     |
| 0x180   | BMS       | Dashboard        | Spannung, Strom, Ladezustand, Fehler                  | 100 ms                          |
| 0x200   | Dashboard | Aktor            | Sollwerte: Richtung, PWM, Relais                      | 100 ms                          |
| 0x280   | Aktor     | Dashboard        | Istzustand: Ausgänge, Relais, RÜCK, Fehler            | 100 ms                          |
| 0x300   | BMS       | Aktor, Dashboard | Strom an J22, Spannung                                | 100 ms                          |
| 0x310   | Sensor    | Dashboard        | dunkel, Helligkeit, Abstand, Drehzahl, Raumtemperatur | 100 ms                          |
| 0x700+n | jeder     | Dashboard        | Lebenszeichen, Softwarestand, Taster S1               | 1 s, bei Änderung von S1 sofort |
| 0x7E0+n | Dashboard | Knoten n         | Diagnoseanfrage                                       | auf Anfrage                     |
| 0x7E8+n | Knoten n  | Dashboard        | Diagnoseantwort: Fehlerspeicher                       | auf Anfrage                     |

Signale und Lage im Rahmen: `firmware/can_4k/pruefstand_4k.dbc` (Vorschlag vom 21.11.2026, Botschaften `DASH_STOPP`, `BMS_STATUS`, `DASH_SOLL`, `AKT_IST`, `BMS_STROM`, `SEN_UMGEBUNG`, `BMS_LEBENSZEICHEN` bis `DASH_LEBENSZEICHEN`). Jede Botschaft hat 8 Byte. Die Diagnose nach UDS steht nicht im Katalog.

Die kleinere Kennung gewinnt die Arbitrierung. Die Reihenfolge ist deshalb Stoppanforderung vor BMS vor Sollwerten vor Istzustand vor Messwerten vor Lebenszeichen.

## Regeln

**Stoppanforderung 0x040:** Sie trägt einen Zustand, kein Ereignis. Das Dashboard sendet sie alle 100 ms, auch wenn kein Stopp anliegt, und bei einer Änderung sofort. Die Stoppanforderung ist eine Funktion der Steuerung, kein Not-Halt nach Sicherheitsnorm.

**Zeitüberwachung im Aktor:** Fehlt 0x040, 0x200 oder 0x300 länger als \qty{300}{\milli\second}, schaltet der Aktor alle Ausgänge ab: RECHTS, LINKS und RELAIS auf LOW. Die Brücke ist dann hochohmig, der Motor läuft aus (Schaltplan der Aktorplatine, 21.11.2026). Beide Botschaften kommen vom Dashboard. Die Überwachung deckt deshalb auch einen Ausfall des Dashboards ab. Den Grund meldet er in 0x280 (`AKT_IST`): `stopp_fehlt`, `soll_fehlt` oder `strommessung_fehlt`, dazu `abgeschaltet`. Dass auch ein Ausfall der Strommessung abschaltet, ist Möglichkeit A (Nutzer, 21.11.2026): eine Regel für alle Zeitüberwachungen; fällt der BMS-Knoten oder die Strommessung aus, steht der Aufbau. Jede überwachte Botschaft trägt einen Zähler (`alive` oder `zaehler`), damit der Aktor auch eine hängende Quelle erkennt, die immer denselben Inhalt sendet.

**Strom an J22:** Brücke und H4 laufen zusammen bis \qty{8}{\ampere} Dauerlast (Festlegung Nutzer, 21.11.2026). Der Aktor liest den Strom aus 0x300 und schaltet über \qty{8}{\ampere} selbst ab, ohne Umweg über das Dashboard (Fehlerbit `ueberstrom` in 0x280). Der INA226 (U41) sitzt seit 21.11.2026 auf der BMS-Platine an J5 des BMS-Knotens, I²C an J5/1 (D0, SDA) und J5/2 (D1, SCL), und misst bis etwa \qty{9}{\ampere} (`doku/liste.md`, BMS-Platine mit Strommessung). Das Dashboard hat keine Platine an J5: Es zeigt alle Botschaften und sendet 0x040, 0x200 und die Diagnose über eine WLAN-Webseite, bedienbar mit Handy, Tablet oder Mac.

**Abstand in 0x310:** Takt \qty{100}{\milli\second} statt \qty{50}{\milli\second}. Für den HC-SR04 wird üblicherweise ein Messzyklus von mindestens \qty{60}{\milli\second} angegeben. Das ist eine allgemeine Herstellerangabe, ein Datenblatt zum HC-SR04P liegt nicht im Projekt.

**Taster S1 in 0x700+n:** Bei einer Änderung sofort senden, sonst mit dem Lebenszeichen jede Sekunde. Mindestabstand zwischen zwei Sendungen \qty{10}{\milli\second} wie `GenMsgDelayTime` in `lab_can.dbc` (Vorschlag).

**Zeitüberwachung im Dashboard:** Ein Knoten gilt nach drei fehlenden Lebenszeichen (\qty{3}{\second}) als abwesend (Festlegung A6).

**Diagnose:** Nach der Konvention von UDS hat jeder Knoten ein eigenes Paar, Anfrage 0x7E0+n und Antwort 0x7E8+n. Belegt sind damit 0x7E1 bis 0x7E4 und 0x7E9 bis 0x7EC.

## Abgrenzung zum Laborkatalog

Der Katalog `firmware/src/can/lab_can.dbc` für die Knoten A und B belegt 0x080 bis 0x083, 0x100 bis 0x103, 0x110 bis 0x113, 0x120, 0x121, 0x130, 0x131, 0x140 und 0x141. Der Sende-Zug nutzt 0x7AA und 0x7AB. Keine Kennung dieses Dokuments liegt darauf. Laborfirmware und Vier-Knoten-Firmware können deshalb am selben Bus laufen, etwa wenn ein Laborknoten als Beobachter mitläuft.

## Buslast

Zyklisch sind es 64 Rahmen je Sekunde: sechs Botschaften mit \qty{100}{\milli\second} und vier Lebenszeichen mit \qty{1}{\second}. Ein Rahmen mit 8 Byte und 11-Bit-Kennung hat ohne Stopfbits 111 Bit, mit den meisten möglichen Stopfbits 135 Bit (jeweils mit Pause zwischen den Rahmen). Das sind höchstens \qty{8640}{\bit\per\second}, rund \qty{1,7}{\percent} von \qty{500}{\kilo\bit\per\second} (Abschätzung). Ereignisse und Diagnose kommen selten dazu.

## Offen

- [x] Kennungen und Takte festgelegt, in `doku/Anforderungen.md` als Festlegung A6 (Nutzer, 21.11.2026).
- [x] DBC angelegt: `firmware/can_4k/pruefstand_4k.dbc`, Prüfung `firmware/tools/can_4k.py` (neun Schritte, in `make test`), Generat `firmware/can_4k/generiert/`.
- [ ] Signale und Byte-Lage je Botschaft bestätigen (Vorschlag in der DBC).
- [x] Fehlt 0x300: Der Aktor schaltet ab und setzt `strommessung_fehlt` (Möglichkeit A, Nutzer, 21.11.2026).
- [ ] BMS mit 0x180 alle \qty{100}{\milli\second}: Ob der UART des JBD SP04S010A (seit 21.11.2026 statt Daly R05J) das schafft, hängt von der Antwortzeit ab; die Baudrate ist 9600 (Datenblatt A01, Abschnitt 4.9). Das Protokoll liegt nicht im Projekt (Einschätzung: knapp, aber möglich).
- [x] Zeitüberwachung im Dashboard: nach drei fehlenden Lebenszeichen, \qty{3}{\second} (Festlegung A6).

## Änderungen gegenüber dem Entwurf vom 15.11.2026

| Punkt                        | Entwurf 15.11.2026      | Jetzt                                                      | Grund                                            |
|------------------------------|-------------------------|------------------------------------------------------------|--------------------------------------------------|
| Stoppanforderung             | 0x080                   | 0x040                                                      | 0x080 ist `A_PING` in `lab_can.dbc`              |
| BMS                          | 0x100                   | 0x180                                                      | 0x100 ist `A_LED_BEFEHL` in `lab_can.dbc`        |
| Diagnose                     | „0x7E0/8“               | 0x7E0+n und 0x7E8+n                                        | ein Paar je Knoten nach UDS                      |
| 0x310                        | \qty{50}{\milli\second} | \qty{100}{\milli\second}                                   | Messzyklus HC-SR04                               |
| Taster S1 in 0x700+n         | \qty{1}{\second}        | \qty{1}{\second}, bei Änderung sofort                      | sonst bis zu \qty{1}{\second} Verzug             |
| Zeitüberwachung im Aktor     | nur 0x200               | 0x040, 0x200 oder 0x300                                           | ausbleibende Stoppanforderung war nicht geregelt |
| Strom an J22                 | nicht geregelt          | Aktor liest 0x300, Abschaltung über 8 A                    | Festlegung J22 vom 21.11.2026                    |
| 0x300 bleibt aus             | nicht geregelt          | Aktor schaltet ab, Fehlerbit `strommessung_fehlt` in 0x280 | Möglichkeit A (Nutzer, 21.11.2026)               |
| Sender 0x300                 | Sensor                  | BMS-Knoten; Raumtemperatur in 0x310                        | INA226 am BMS-Knoten (Nutzer, 21.11.2026)        |
| Zeitüberwachung im Dashboard | nicht geregelt          | Knoten nach 3 s ohne Lebenszeichen abwesend                | Festlegung A6                                    |
