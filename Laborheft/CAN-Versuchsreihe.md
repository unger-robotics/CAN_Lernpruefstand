# Messen am CAN-Lernprüfstand

**KI:** OpenAI GPT-6 · **Version:** 2026-12-21

**Leitfrage**

Wie gelangt ein Befehl vom XIAO über den CAN-Controller zum zweiten Knoten? Welche Signale zeigen, ob ein Fehler vor oder hinter dem Controller entsteht?

[unger-robotics/CAN_Lernpruefstand · 99915b2](https://github.com/unger-robotics/CAN_Lernpruefstand/tree/99915b2e5e8250b8a20ea34ee9397cf2bd62e019) · 21.12.2026 · [Laborheft mit Formularfeldern](docs/CAN-Laborheft.pdf) · [Leeres Protokoll](protokolle/Messprotokoll.csv)

Die Grundlage bilden der Zwei-Knoten-Versuch mit XIAO ESP32-S3 und DEBO CAN MCP2518FD sowie der Schaltplan V0.2. Laut Projektstand vom 18.12.2026 waren die Platinen geliefert und noch unbestückt. Den tatsächlichen Aufbau vor dem Messen prüfen.

> Nur am USB-versorgten Tischaufbau messen. Akku, Ladegerät, Fahrzeug, Motor und externe Versorgung bleiben getrennt. Leitungen und Jumper nur spannungsfrei umstecken.

## Lernweg

| Versuche | Thema | Prüffrage | Seite im PDF |
| --- | --- | --- | --- |
| V01–02 | Versorgung und Abschluss | Sind Bus, Masse und Spannungen in Ordnung? | 4–5 |
| V03–04 | SPI am Controller | Erreicht der Schreibbefehl den MCP2518FD? | 6–7 |
| V05–06 | CAN 2.0B im Standardformat | Stimmen die Pegel, die Bitzeit und das ACK? | 8–9 |
| V06b | Kennungslänge und Buszugriff | Wie lassen sich 11 und 29 Bit unterscheiden? | 17 |
| V07–08 | CAN FD mit Bitratenwechsel | Dauert ein Datenbit nur ein Fünftel der Bitzeit im Kopf? | 10–11, 18 |
| V09 | Taster und Partner-LED | Was trägt die Entprellung zur Reaktionszeit bei? | 12 |
| V10–12 | I²C am Einzelmodul | Wie wird aus zwei Sensorbytes ein CAN-Wert? | 13–16 |

**Prüfling auswählen**

Für V01–V09 zwei gleichartig aufgebaute Knoten A und B mit passender Firmware verwenden. Das Steckbrett genügt. Für die Platine V0.2 gilt zuerst die Abnahme auf Seite 2.

**Messung planen**

Fluke 175, Siglent SDS1104X-E, zwei bis vier kompensierte 10×-Tastköpfe, kurze Massefedern und zwei serielle Monitore bereitlegen. Weitere Bauteile erst für V10–V12 anschließen.

**Befunde trennen**

Alle Kurven sind Erwartungsbilder. Die historischen Werte stammen aus T-L11 und T-L12. Neue Messwerte bleiben leer. Je Zustand drei Läufe sichern, für V09 zehn Schaltvorgänge. Für das Rechenbeispiel in V12 ist eine eigene Zeile vorgesehen. Die [Feldzuordnung](protokolle/Feldzuordnung.csv) und die [CSV-Anleitung](protokolle/README.md) erläutern die Einträge.

Die im Text genannten Seitenzahlen beziehen sich auf das PDF. Die relativen Bildpfade funktionieren im entpackten Paket. Die SVGs haben getrennte Ebenen, editierbare Texte, eine viewBox von 1920 × 1080 und preserveAspectRatio="xMidYMid meet".

## Messpunkte, Jumper und Freigabe

![Draufsicht der V0.2 und Zuordnung der Messpunkte](images/messlabor/00-Messpunkte.svg)

**Unbestückte Modulplätze**

Alle Quellen trennen. XIAO und CAN-Modul abziehen. Netze gegen P2 prüfen. Keine Kurzschlüsse zwischen 5 V, 3V3 und GND oder von J6/1 nach GND. Polung von LED1 prüfen.

**Schutzdiode und JP4**

Nur für den Diodentest JP4 stecken. D1 muss von J6/1 nach J2/1 leiten und umgekehrt sperren. JP4 entfernen und die Trennung von D1-Kathode und 5 V prüfen.

**J5 und die 330-Ω-Widerstände**

Jeweils von D0, D1, D4, D5, D6, D7 nach J5/1 bis /6 in dieser Folge etwa 330 Ω messen. /7 und /8 bleiben frei. /9 führt GND, /10 führt 3,3 V.

**LED und Taster**

JP2 trennt D0 von LED1, JP3 trennt D1 von S1. Offen und gesteckt prüfen. Für A/B beide stecken und J5 frei lassen. J3 verbindet die Masse der Knoten.

**Versorgung über USB**

JP4 bleibt offen. J6 bleibt frei. Niemals 12 V an J6 anlegen. XIAO und CAN-Modul erst nach Prüfung der Orientierung und bei gezogenem USB einstecken.

**SPI-Leitungen freihalten**

Bei einem XIAO Sense die Erweiterung mit SD-Slot vorher abnehmen. Sie teilt sich die Leitungen D8 bis D10 mit dem CAN-Modul.

| V0.2 | Funktion | XIAO / Netz | Ziel oder Gegenpunkt |
| --- | --- | --- | --- |
| J4/1 | GND · Masse | GND | TP1, J3 und K2/2 |
| J4/2 | SCK · Takt | D8 | K2/3 am MCP2518FD |
| J4/3 | MOSI · zum Controller | D10 | K2/5 · SDI |
| J4/4 | MISO · vom Controller | D9 | K2/4 · SDO |
| J4/5 | nCS · Auswahl bei LOW | D3 | K2/6 · NCS |
| J4/6 | INT · Ereignis bei LOW | D2 | K1/5 · INT |
| K3 | CAN_H und CAN_L | Buspaar | K3 am zweiten Modul |
| JP3/2 und JP2/2 | Taster und LED | D1 und D0 | Beide aktiv LOW |

Am Steckbrett gelten die Signalnamen der Tabelle. S1 zieht D1 gegen GND, mit 10 kΩ nach 3,3 V. Die rote LED liegt mit 3,9 kΩ zwischen 3,3 V und D0. Die Klemmenbezeichnung am Modul vor jedem Anschluss ablesen.

## Oszilloskop und Firmware

**Masse vor dem Signal**

Die Kanalmassen des Tischoszilloskops liegen gemeinsam am Schutzleiter. Erst die gemeinsame Masse der Knoten prüfen. Alle Masseklemmen an denselben GND-Punkt, z. B. TP1. Keine Klemme an CAN_H, CAN_L, VCC, Shunt oder Akku. Niemals den Schutzleiter trennen.

**Tastköpfe abgleichen**

Beide Tastköpfe am Kalibrieranschluss kompensieren. 10× am Tastkopf und im Kanalmenü einstellen. DC-Kopplung, 1 MΩ, zunächst 1 V/div, volle Bandbreite. Beide Spitzen auf dasselbe Signal legen. CH1 − CH2 soll bis auf kleine Flankenreste nahe null liegen.

**Aufzeichnung und Zoom**

Mit 10–20 % Vorlauf aufnehmen. Ein Rahmenstart (SOF) folgt auf eine Sendepause. Eine beliebige Flanke reicht zur Identifikation nicht aus. Die Aufnahme stoppen, in der Übersicht den Rahmen suchen und dann hineinzoomen. Ein längeres Zeitfenster erfordert genügend Speichertiefe.

**Abtastrate ablesen**

Richtwerte für diesen Versuch sind mindestens 250 MSa/s bei SPI, möglichst 500 MSa/s, und 100 MSa/s bei CAN FD. So ergeben sich bei 16 MHz etwa 16 bzw. 31 Punkte je Takt und bei 5 Mbit/s etwa 20 je Bit. Bei Bedarf weniger Kanäle oder eine kürzere Aufnahme wählen.

### Serielle Monitore bei 115 200 bit/s

Aus dem Projektverzeichnis ausführen. Die beiden Beispielports durch die ermittelten Ports ersetzen und jeden Monitor in einem eigenen Terminal öffnen. Der Port kann einen Reset auslösen. Keine Firmwareänderung nötig, wenn beide FD-Varianten bereits installiert sind.

```bash
make -C firmware ports
make -C firmware monitor ENV=knoten_a_fd PORT=/dev/cu.usbmodem101
make -C firmware monitor ENV=knoten_b_fd PORT=/dev/cu.usbmodem1101
```

| Firmware auf A und B | Format und Bitrate | Messungen |
| --- | --- | --- |
| knoten_a / knoten_b | Classic fest bei 500 kbit/s | Kein d, z, k oder m |
| knoten_a_fd / knoten_b_fd | Start in FD mit 1 / 5 Mbit/s | V03–V09 vollständig |
| FD-Varianten nach d auf beiden | Classic mit 1 Mbit/s | V05–V06 mit Sendezug |

**Status vor jedem Lauf**

h zeigt die Hilfe. c zeigt Format, Modus und Fehlerzähler, p die Partnerdaten. Auf beiden Seiten Normalbetrieb, begin 0x00000000, „Partner lebt“, nach dem Einschwingen TEC = REC = 0 und rx_fremd = 0 prüfen. TEC zählt Sende-, REC Empfangsfehler.

**Nur passende Paare**

In den FD-Varianten wechselt d das Format je Knoten. Kurzzeitig können Fehler auftreten. Zuerst c kontrollieren. Falls nötig beide kurz nacheinander umstellen. Die Umschaltung setzt Zähler zurück. Bei anhaltenden Fehlern stoppen und beide passend neu starten. Lasttest f und Schleifenmodus x auslassen.

**Messfolge**

z sendet acht Rahmen mit maximaler Länge, k acht mit je acht Byte. m zeigt die letzten 64 Einträge. Die Oszilloskopaufnahme zusammen mit Sender, Format und Konsolenausgabe sichern.

### Kurzlexikon

| Begriff | Bedeutung im Versuch |
| --- | --- |
| SPI | Serial Peripheral Interface. Der XIAO wählt den CAN-Controller über nCS aus und liefert den Takt SCK. |
| MOSI / MISO | Daten vom XIAO zum CAN-Controller bzw. in Gegenrichtung. |
| CAN | Controller Area Network. Die Teilnehmer teilen ein Adernpaar. Die Kennung bestimmt unter anderem die Priorität. |
| FD / BRS | Flexible Data Rate und Bit Rate Switching. Bei aktivierter Umschaltung nutzt der Rahmen eine zweite Bitrate für den Datenteil. |
| SOF / ACK / CRC | Rahmenstart, Bestätigung des korrekten Empfangs und Prüfsumme zur Fehlererkennung. |
| I²C | Inter-Integrated Circuit. Die Teilnehmer teilen die Taktleitung SCL und die Datenleitung SDA. Pull-ups ziehen beide Leitungen im Ruhezustand hoch. |
| PWM | Pulsweitenmodulation. Das Verhältnis von Einschaltzeit zu Periodendauer bestimmt den Leuchtanteil der LED. |
| DBC | Datei zur Beschreibung der CAN-Kennungen, Datenfelder, Einheiten und Umrechnungsfaktoren. |
| LOW / HIGH | Niedriger bzw. hoher Logikpegel. Am XIAO typischerweise nahe 0 V und 3,3 V. |
| div / MSa/s | Ein Rasterteil am Oszilloskop bzw. eine Million Abtastwerte je Sekunde. |

## V01 · Abschluss und Masse prüfen

**Sind beide Busenden abgeschlossen und die Bezugspotenziale verbunden?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| Fluke 175 an K3 · CAN_H gegen CAN_L. Durchgang zwischen J3 von A und J3 von B. | Keine Spannung. USB, J6 und externe Baugruppen abziehen. | Multimeter auf Ω. Prüfspitzen kurzschließen und Leitungswert notieren. |

![Zwei Endknoten mit je einem Abschluss](images/messlabor/V01-Signalbild.svg)

### Durchführung

1. Bei einer frisch gelöteten V0.2 zuerst die Prüfung auf Seite 2 durchführen. Am fertigen Aufbau Spannungsfreiheit mit dem Voltmeter prüfen. Erst dann auf Widerstand umstellen.
2. Beide Module einzeln, getrennt vom Bus, zwischen H und L prüfen. Je ein 120-Ω-Abschluss gehört an jedes Ende. Die Lötbrücke JP1 sitzt auf dem CAN-Modul.
3. H mit H, L mit L und GND mit GND verbinden. Erneut H gegen L messen. Vom Anzeigewert den zuvor bestimmten Leitungswiderstand abziehen.

**Erwartung**

Zwei parallel geschaltete Widerstände von je 120 Ω ergeben 60 Ω. T-L11 dokumentiert 60,3 Ω Anzeige und 59,8 Ω nach Leitungskorrektur. Das sind frühere Werte vom Steckbrett.

**Auswertung**

Die Einzelwerte liegen nahe 120 Ω. Am verbundenen Bus sind es etwa 60 Ω. Erst bei durchgängiger Masse und korrektem Abschluss einschalten.

**Bei Abweichung**

Rund 120 Ω am Gesamtbus spricht für nur einen Abschluss, etwa 40 Ω für drei. Bei nahezu 0 Ω Verdrahtung und Kurzschluss prüfen. Bei offenem Kreis beide Enden einzeln prüfen.

| Leitungen / Ω | A und B einzeln / Ω | Bus korrigiert / Ω | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P1 · P2 · P8 · H3 · H4

## V02 · Versorgung im Betrieb

**Bleiben am CAN-Modul auch während des Sendens mindestens 4,5 V erhalten?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| CH1 an J2/1 (K2/1, VCC), CH2 an J5/10 (3V3). Masse an TP1. | Zuerst Auto. Danach CH1 fallend bei 4,5 V, Normal oder Single. | DC · 1 V/div · 1 ms/div. Im Zoom 20 µs/div. Minimum messen. |

![Versorgung nach dem Einschalten · Beispiel unter Last](images/messlabor/V02-Signalbild.svg)

### Durchführung

1. USB-Betrieb an beiden Knoten. JP4 offen, J6 frei. Für den Zwei-Knoten-Versuch JP2 und JP3 stecken, J5 ohne Zusatzplatine lassen. Vor dem Einschalten die Messspitzen sicher befestigen.
2. An beiden Knoten den Start und die 3,3-V-Schiene prüfen. Beim zweiten Durchgang die Versorgung während des Busverkehrs beobachten. Falls WLAN eingerichtet ist, das Dashboard öffnen.
3. Minima auf A und B getrennt erfassen. Den Einschaltvorgang aus der Bewertung des stationären Betriebs ausklammern. Zusätzlich drei Aufnahmen unter Busverkehr sichern.

**Erwartung**

CH1 liegt in der Nähe von 5 V, CH2 bei etwa 3,3 V. Kleine Einbrüche sind möglich. Ein Multimeter kann kurze Einbrüche verdecken. Die Kurve zeigt ein Beispiel ohne gemessene Einbruchhöhe.

**Auswertung**

An J2/1 im laufenden Versuch mindestens 4,5 V. Die 3,3-V-Schiene ist stabil. Kein Neustart. Ein ausbleibender Unterspannungstrigger allein beweist die Reserve nicht.

**Bei Abweichung**

Bei Unterschreitung die Last abtrennen. USB-Kabel, Buchse, Kontakte und GND prüfen. JP4 bei USB immer offen lassen. Die 4,5 V sind die Projektgrenze am Modul.

| VCC min A / V | VCC min B / V | 3V3 / V | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P1 · P2 · P3 · H1

## V03 · Den SPI-Takt erkennen

**Wie unterscheidet sich die Initialisierung vom normalen Datenaustausch?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| CH1 J4/5 nCS · CH2 J4/2 SCK. CH3 J4/3 MOSI · CH4 J4/4 MISO. | CH1 fallend bei 1,6 V. Single vor dem Reset, für den Betrieb Normal. | DC · 1 V/div. Start 5 µs/div, Betrieb 500 ns/div, Zoom 50 ns/div. |

![Modus 0 · gleicher Bitumfang bei zwei Zeitmaßstäben](images/messlabor/V03-Signalbild.svg)

### Durchführung

1. An A im FD-Build nCS und SCK anschließen. Den Trigger scharfstellen, A zurücksetzen und den ersten Zugriff mit 16 Takten suchen. B kann beim Start kurz den Partner vermissen.
2. Den Status nach dem Start mit c auf A und B prüfen. Im laufenden Betrieb erneut SCK bei niedrigem nCS aufnehmen. Der Takt ruht in Modus 0 auf 0.
3. Im Inneren eines Taktpakets Cursor auf zwei steigende Flanken mit acht vollständigen Perioden Abstand setzen. Periodendauer T = Δt / 8, Frequenz f = 1 / T.

**Erwartung**

An J4 sind etwa 0 V und 3,3 V zu erwarten. Der FD-Treiber fordert beim Start 800 kHz an. Das ergibt 1,25 µs pro Takt und 20 µs für 16 Takte. Danach folgen 16 MHz mit 62,5 ns pro Takt. Acht Perioden dauern 500 ns.

**Auswertung**

Bei aktivem nCS sind Taktpakete erkennbar. An der steigenden SCK-Flanke liegen stabile Daten an. Den ersten RESET mit 0x0000 nur werten, wenn er tatsächlich erfasst ist.

**Bei Abweichung**

Fehlt der langsame Abschnitt, vor dem Reset neu scharfstellen. Bei zu kleiner Abtastrate Kanäle reduzieren und die Zeitbasis verkürzen. Keine Pausen zwischen Zugriffen mitmessen.

| T beim Start / µs | 8 Takte / ns | SCK Betrieb / MHz | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P2 · P4 · P6 · H8

## V04 · Das Sendeobjekt auf MOSI

**Woran ist ein Schreibzugriff für den Testzug von Knoten A zu erkennen?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| CH1 J4/5 nCS · CH2 J4/2 SCK · CH3 J4/3 MOSI · CH4 J4/4 MISO. | CH1 fallend 1,6 V. Für lange Zugriffe alternativ LOW-Puls über 30 µs. | DC · 1 V/div · 10 µs/div. Zoom 100 ns/div. SPI-Modus 0, MSB zuerst. |

![Schreiben des 64-Byte-Sendeobjekts · Ausschnitt und Struktur](images/messlabor/V04-Signalbild.svg)

### Durchführung

1. In beiden FD-Builds Normalbetrieb und Format FD prüfen. An A zuerst z eingeben. Den Schreibzugriff durch die Folge der Kennungsbytes und das lange Muster 0x55 erkennen.
2. Ab der fallenden nCS-Flanke lesen. Das höchstwertige Bit (MSB) kommt zuerst. Je acht steigende Taktflanken ergeben ein Byte. Zwei Bytes bilden Schreibbefehl und Speicheradresse. Dann folgen Kennung und Steuerwort.
3. Nach beendeter Zugauswertung k eingeben. Den kürzeren Zugriff mit gleicher ID vergleichen. Den angezeigten Mittelwert der CAN-Rahmenabstände für V08 aufheben.

**Erwartung**

Schreibcode 0010, dann 12 Adressbits. Zählung ab Byte 0. Ab Byte 2 folgen für A die Bytes AA 07 00 00, für B AB 07 00 00. Ab Byte 10 steht 0x55. Die Adresse variiert. Steuerwort und Sequenznummer können wechseln.

**Auswertung**

Bei 16 MHz benötigen 74 Byte genau 592 Takte bzw. 37 µs reine Taktzeit. Bei 18 Byte sind es 144 Takte bzw. 9 µs. Pausen können das nCS-Fenster verlängern.

**Bei Abweichung**

MISO ist bei Schreibzugriffen kein verlässliches Nutzdatensignal. Für Rückdaten einen Lesebefehl 0011 suchen. Optional CH4 auf J4/6 INT legen. LOW meldet ein Ereignis, die Firmware fragt den Pegel ab.

| Anfang der ID-Bytes | nCS lang / µs | nCS kurz / µs | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P2 · P6 · P7 · P19 · H8

## V05 · Buspegel und Lebenszeichen

**Zeigen beide Adern denselben Rahmen mit entgegengesetztem Spannungshub?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| CH1 K3 CAN_H · CH2 K3 CAN_L. Beide Massen an TP1. MATH = CH1 − CH2. | CH1 steigend bei etwa 3,0 V. Optional CAN-ID 0x120, Standardformat. | DC · je 1 V/div · 50 µs/div. Zoom 2 µs/div. Für den Heartbeat 20 ms/div. |

![Dominante 0 und rezessive 1 auf dem High-Speed-Bus](images/messlabor/V05-Signalbild.svg)

### Durchführung

1. Auf beiden mit c das Format prüfen. Zeigen beide FD, d auf A und sofort danach auf B eingeben. Mit c Classic und OPMOD 6 bestätigen. Die reinen Classic-Varianten laufen fest mit 500 kbit/s und ohne d.
2. Nach stabilem Partnerstatus die Pegel abseits der Flanken ablesen. Beide Kanäle gleich skalieren. Die Differenzkurve bilden und deren Ruhelage kontrollieren.
3. Den Classic-Dekoder nach Möglichkeit auf CAN_H, 11 Bit und die tatsächliche Bitrate stellen. In zwei aufeinanderfolgenden Rahmen derselben ID das Lebenszeichen vergleichen.

**Erwartung**

Typisch liegen beide Adern rezessiv nahe 2,5 V. Dominant steigt H auf etwa 3,5 V, L fällt auf etwa 1,5 V. H − L ergibt etwa 0 bzw. 2 V. A sendet 0x120, B 0x121, regulär je 100 ms mit acht Byte.

**Auswertung**

Der Differenzhub ist bei dominanter 0 positiv. Beide Heartbeats kommen wiederholt an, der Alive-Zähler in Byte 0 läuft weiter. TEC und REC bleiben nach dem Einschwingen bei 0.

**Bei Abweichung**

Vertauschte Kanäle ergeben ein negatives Differenzsignal. Bei Dekodierfehlern zuerst 500 kbit/s gegen 1 Mbit/s, die Eingangspolarität und die Schwelle prüfen. Den Lasttest f ausgeschaltet lassen.

| H dominant / V | L dominant / V | Δt Heartbeat / ms | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P4 · P5 · P8 · P10 · H5 · H6

## V06 · Bitzeit und ACK im Classic-Rahmen

**Wie lassen sich Nutzbits, Empfangsbestätigung und Rahmenabstand unterscheiden?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| CH1 K3 CAN_H · CH2 K3 CAN_L · TP1 GND. MATH = CH1 − CH2. | Classic-ID 0x7AA oder CH1 steigend bei 3 V. Normalbetrieb, beide Knoten Classic. | 1 V/div · 100 µs/div für den Zug. 20 µs/div pro Rahmen, 1 µs/div im Detail. |

![0x55 im Datenfeld und die Bestätigung am Rahmenende](images/messlabor/V06-Signalbild.svg)

### Durchführung

1. Für die definierte Messung beide FD-Builds im Format Classic mit 1 Mbit/s verwenden. An A z auslösen. Acht identische Rahmen von 0x7AA in Folge suchen. Bei B als Sender gilt 0x7AB.
2. Im Datenfeld acht gleich lange Bitzellen zwischen zwei gleichgerichteten Flanken messen. Am Rahmenende das ACK zwischen den beiden rezessiven Begrenzungsbits suchen.
3. Den ersten und achten Rahmenstart derselben Kette markieren. Sieben Abstände auswerten. Im separaten 500-kbit/s-Build nur die Bitzeit am laufenden Verkehr bestimmen, da z dort fehlt.

**Erwartung**

0x55 ergibt abwechselnd 0 und 1. Bei 1 Mbit/s dauert ein Bit 1 µs und die volle Signalperiode 2 µs. Im separaten Classic-Build dauert ein Bit 2 µs. Der Empfänger bestätigt den Rahmen mit einer dominanten 0 im ACK-Feld.

**Auswertung**

Für den definierten Classic-Zug ergibt sich rechnerisch 111 µs von Start zu Start einschließlich der Pause. Sieben Abstände ergeben 777 µs. Bei T-L12 wurden für A 778 µs erfasst.

**Bei Abweichung**

Ein ACK bestätigt den Empfang auf Busebene. Es belegt keine LED-Reaktion. Liegen weitere IDs zwischen zwei Zugrahmen, die Messung wiederholen. Keine Bitrate aus beliebigen langen Pegeln ableiten.

| 8 Bit / µs | ACK 0 oder 1 | 7 Abstände / µs | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P4 · P7 · P9 · P14 · H6

## V07 · Den Bitratenwechsel messen

**Wo liegen 1 µs und 200 ns innerhalb desselben Rahmens?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| CH1 CAN_H · CH2 CAN_L · TP1 GND. MATH = CH1 − CH2. Zuerst nur zwei Kanäle. | CH1 steigend bei 3 V. Normal mit History. Acht lange 0x55-Folgen suchen. | 1 V/div · 200 µs/div für den Zug. 20 µs/div pro Rahmen, Zoom 200 ns/div. |

![Ein gemeinsamer Zeitmaßstab für Kennung und Nutzdaten](images/messlabor/V07-Signalbild.svg)

### Durchführung

1. Falls beide auf Classic stehen, d auf beiden kurz nacheinander eingeben. c muss auf A und B Format FD, OPMOD 0 und Daten 5000000 bit/s zeigen. Bei TEC oder REC größer 0 erst stabilisieren.
2. Den laufenden Trigger nutzen, an A z auslösen und die zusammenhängende Achterfolge im Speicher suchen. Die Kennung 0x7AA mit m abgleichen und das 0x55-Muster am Oszilloskop suchen.
3. In der alternierenden zweiten Hälfte der Kennung vier Bitzeiten markieren. Im mittleren Bereich der Nutzdaten zehn Bitzeiten markieren. Danach am Rahmenende die Breite des dominanten ACK messen. Umschaltbits auslassen.

**Erwartung**

Die Kennung läuft mit 1 Mbit/s. Vier Bitzeiten dauern 4 µs. Die Datenphase läuft mit 5 Mbit/s. Zehn Bitzeiten dauern 2 µs. 512 reine Nutzbits belegen 102,4 µs. Das ACK dauert wieder etwa 1 µs.

**Auswertung**

Δt Kopf / 4 liegt nahe 1 µs, Δt Daten / 10 nahe 200 ns. Beim 0x55-Muster ist der Abstand gleicher Flanken 400 ns. Die Bitrate ist das Fünffache der nominalen Rate.

**Bei Abweichung**

Bei 400 ns prüfen, ob eine ganze Periode gezählt wurde. BRS schaltet die Rate um, am CRC-Trennbit wechselt sie zurück. Im dritten Feld das Verhältnis eintragen. Das ACK erhält ein eigenes Feld auf Seite 18.

| 4 Kopfbit / µs | 10 Datenbit / µs | Verhältnis der Raten | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P4 · P5 · P9 § 6.10 · P14 · H7

## V08 · Kurzen und langen Zug vergleichen

**Stimmen die Abstände auf dem Bus mit den Zeitstempeln des Controllers überein?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| CH1 CAN_H · CH2 CAN_L. Beide Massen an TP1. Messort für beide Längen beibehalten. | CH1 steigend bei 3 V wie in V07. FD auf A und B. Auf A z, Auswertung abwarten, dann k. | 1 V/div · lang 200 µs/div, kurz 50 µs/div. Cursor vom 1. zum 8. Rahmenstart. |

![Acht Rahmenstarts ergeben sieben Abstände · gleiche Zeitachse](images/messlabor/V08-Signalbild.svg)

### Durchführung

1. Zuerst den langen Zug z mit 64 Byte erfassen. Direkt nach dem Auslösen auf B m eingeben, möglichst binnen 0,4 s. Die Ausgabe von A sichern. Danach mit k und acht Byte wiederholen.
2. Nur eine ungestörte Kette auswerten. Erwartet sind acht eingereihte Rahmen, acht Sendestempel, sieben Abstände und keine fremden Rahmen oder Sequenzlücken. Je Länge drei Läufe aufnehmen.
3. Pro Sender und Lauf z und k paaren. Beide Summen von Start 1 bis 8 auf Seite 18 eintragen. Jeweils durch 7 teilen. L und K in µs eintragen, tD und tN in ns. Dann A und B tauschen.

**Erwartung**

Lang sind es 29 nominale und 550 schnelle Bitzeiten, kurz 29 und 97. Damit folgen 139,0 µs bzw. 48,4 µs pro Abstand. Über sieben Abstände ergeben sich 973,0 µs und 338,8 µs.

**Auswertung**

In µs gilt tD = (L − K) / 453 und tN = (K − 97 × tD) / 29. Erst danach mit 1 000 multiplizieren. Soll im dritten Feld in ns (tD / tN) = 200 / 1 000. Mit V07 vergleichen.

**Bei Abweichung**

Die Zeitstempel haben 1 µs Auflösung. In T-L12 lagen die Zeitstempelwerte etwas höher. Eine Nachsynchronisation am ACK ist eine Hypothese. Bei Abweichung die Fallunterscheidung auf Seite 18 verwenden.

| L lang / µs | K kurz / µs | tD und tN / ns | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P4 · P7 · P9 § 6 und B1 · P14

## V09 · Vom Tastendruck zur Partner-LED

**Welche Zeit vergeht vom realen Kontakt bis zur ersten elektrischen LED-Ansteuerung?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| CH1 A an JP3/2 (D1). CH2 B an JP2/2 (D0). CH3 optional CAN_H an K3. Gemeinsame Masse. | CH1 fallend bei 1,6 V, Single. Vorher B-LED aus, 50 % Helligkeit und 1 kHz. | 1 V/div · 5 ms/div · 20 % Vorlauf. Zoom an D0 mit 200 µs/div. |

![Rohkontakt, Entprellung und erste aktive PWM-Phase](images/messlabor/V09-Signalbild.svg)

### Durchführung

1. Nur im Zwei-Knoten-Aufbau mit gesteckten JP2/JP3 und freiem J5 arbeiten. Beide Knoten im selben Format. Gemeinsame Masse vorab prüfen. Alle Masseklemmen an denselben GND-Punkt.
2. S1 auf A drücken und kurz halten. Die erste und die letzte Prellflanke bei A sowie die erste LOW-Phase der LED auf B markieren. Meldungen beider Monitore sichern. Danach B-LED wieder ausschalten.
3. Zehn Einschaltvorgänge messen. Zeit von der letzten stabilen Kontaktflanke bis zur ersten LOW-Flanke der LED getrennt vom Softwarewert L1 notieren. Über p die Partnerdaten prüfen.

**Erwartung**

D1 fällt auf LOW. Nach 20 ms stabilem Eingang verarbeitet A den Druck. A sendet den LED-Befehl 0x100. B schaltet aktiv LOW und bestätigt mit 0x113. Bei 1 kHz und 50 % dauert eine LOW-Phase etwa 0,5 ms.

**Auswertung**

Ein Druck schaltet die Partner-LED genau einmal um. Die Messung enthält Entprellzeit und PWM-Phase. L1 schätzt die Zeit vom entprellten Druck bis zum LED-Softwareaufruf auf B.

**Bei Abweichung**

Die 10-ms-Grenze aus dem Projekt gilt für L1. Sie lässt sich nicht auf die Rohmessung anwenden. Bei Doppelreaktion Prellen, Zähler und Firmware-Rollen prüfen. Bei Dauersignal Helligkeit und JP2 prüfen.

| Prelldauer / ms | stabil bis LOW / ms | L1 laut p / µs | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P2 · P4 § 7 · P5 · P10

## Vorbereitung der I²C-Einzelversuche

V10 und V11 sind wahlweise mit dem INA226 oder dem ADS1115 möglich. V12 benötigt den INA226 oder lässt sich rechnerisch lösen. Die Zusatzplatinen aus E01 sind Entwürfe. Im A/B-Programm gibt es keinen passenden I²C-Lesebefehl.

| Variante | SDA · Daten | SCL · Takt | 7-Bit-Adresse |
| --- | --- | --- | --- |
| BMS · INA226 | D0 / GPIO1 · J5/1 | D1 / GPIO2 · J5/2 | 0x40 · A1/A0 an GND |
| Sensor · ADS1115 | D4 / GPIO5 · J5/3 | D5 / GPIO6 · J5/4 | 0x48 · ADDR an GND |

**Eigener Prüfaufbau**

Nur einen freien XIAO ESP32-S3 und ein für 3,3 V geeignetes Einzelmodul verwenden. A und B unverändert lassen. Alternativ einen getrennten V0.2-Knoten ohne CAN-Modul nutzen. USB vor dem Stecken entfernen. JP2, JP3 und JP4 offen, J6 frei.

**Versorgung und Pull-ups**

J5/9 ist GND, J5/10 ist 3,3 V. SDA und SCL benötigen je einen wirksamen Pull-up nach 3,3 V. Bestückung prüfen, beispielsweise je 4,7 kΩ, falls noch keine vorhanden sind. Keine Pull-ups nach 5 V. Messleitungen kurz halten. Unbenutzte Analogeingänge gemäß Modulplan behandeln.

**Leitungen nicht vertauschen**

Am BMS sind J5/3 und /4 für UART reserviert. Auf V0.2 liegen R3/R4 bzw. R5/R6 mit je 330 Ω im Signalweg. Ein direkter Steckbrettanschluss ohne diese Widerstände ist ein anderer Messaufbau. Masse zuerst an TP1 bzw. XIAO-GND anschließen.

### Separates PlatformIO-Projekt

Der Zusatzcode ist ein separater Versuch. Die Ablauflogik wurde auf dem Rechner mit simulierten Schnittstellen getestet. Eine Übersetzung für den ESP32-S3 und ein Hardwaretest stehen aus.

Im entpackten Ordner I2C-Probe mit PlatformIO ausführen. Für den ADS1115 in beiden Aufrufen sensor_ads1115 einsetzen. XYZ durch den tatsächlichen Port ersetzen. Der Upload überschreibt die Firmware des gewählten Ziels. Nur auf einem dafür vorgesehenen freien XIAO ausführen.

```bash
pio device list
pio run -e bms_ina226
pio run -e bms_ina226 -t upload --upload-port /dev/cu.usbmodemXYZ
pio device monitor -p /dev/cu.usbmodemXYZ -b 115200
```

| Taste | Wirkung im separaten I²C-Programm |
| --- | --- |
| h | Baustein, GPIO-Nummern und Adresse anzeigen |
| 1 oder 4 | Solltakt auf 100 bzw. 400 kHz setzen, noch kein Zugriff |
| i | Einmal Registerzeiger setzen und zwei Byte lesen |
| v | Nur beim INA226 die Busspannung aus Register 0x02 lesen |

Die Taste i erzeugt genau eine kombinierte Transaktion. Der XIAO sendet die Schreibadresse und den Registerzeiger. Nach einem erneuten START sendet er die Leseadresse und liest zwei Bytes. Er bestätigt das erste mit ACK und beendet den Empfang nach dem zweiten mit NACK und STOP.

## V10 · Adresse, Antwort und Lesedaten

**Bestätigt der richtige Baustein seine Adresse und liefert er zwei lesbare Bytes?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| CH1 SCL, CH2 SDA. INA226 an J5/2 und /1. Alternativ ADS1115 an J5/4 und /3. GND an TP1. | I²C-START oder CH2 fallend bei 1,6 V. Single scharfstellen, dann i im Zusatzprogramm. | 1 V/div · 100 µs/div bei 100 kHz. 10 µs/div für das Adressbyte. Beide Kanäle DC. |

![INA226 bei 0x40 · das erste Adressbyte und der neunte Takt](images/messlabor/V10-Signalbild.svg)

### Durchführung

1. Erst den Einzelaufbau auf Seite 13 vorbereiten. Eine Variante auswählen. Mit h Rolle und Pins prüfen. Mit 1 den 100-kHz-Takt wählen. Die Messung vor jedem i neu scharfstellen.
2. In Ruhe liegen beide Leitungen bei etwa 3,3 V. Zum Start fällt SDA bei hohem SCL. Acht Bits in der Mitte der hohen Taktphasen lesen. Beim neunten Takt quittiert der Empfänger mit LOW. Danach Registerzeiger und erneuten Start identifizieren.
3. Beim INA226 liest i das feste Herstellerregister 0xFE, beim ADS1115 das Konfigurationsregister 0x01. Die letzten zwei Bytes und die Bestätigung durch den XIAO prüfen.

**Erwartung**

INA226 mit A1/A0 an GND antwortet auf 0x40. Schreibbyte 0x80, Zeiger 0xFE, Lesebyte 0x81, Rückgabe 0x54 0x49. ADS1115 mit ADDR an GND nutzt 0x48. Auf 0x90 0x01 und 0x91 folgt nach Reset typischerweise 0x85 0x83.

**Auswertung**

Fünf Bytegruppen zu je neun Takten ergeben 45 Takte. Das erste gelesene Byte erhält ein ACK, das zweite ein NACK vom XIAO. Danach steigt SDA bei hohem SCL zum Stopp.

**Bei Abweichung**

Bei NACK schon nach der Adresse die Rolle, die Adressbrücken, die tatsächlichen Pins und Pull-ups prüfen. Das letzte NACK ist gewollt. Ein abweichendes ADS-Register kann eine frühere Konfiguration anzeigen.

| Adresse / hex | Bytes / hex | ACK und NACK | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P2 · P11 · P16 · P17 · H9–H12

## V11 · Anstiegszeit bei 100 und 400 kHz

**Erreichen SDA und SCL den hohen Pegel rechtzeitig?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| CH1 SCL und CH2 SDA direkt auf der Modulseite. Bei V0.2 zusätzlich vor R3/R4 oder R5/R6 vergleichen. | Steigende Flanke bei ca. 1,6 V. Mit 1 und i beginnen. Danach 4 und i am Einzelaufbau. | 1 V/div · 2 µs/div bzw. 500 ns/div. Für den Anstieg 100–200 ns/div. Keine Mittelung. |

![Anstieg von 30 % auf 70 % · beispielhafte RC-Kurve](images/messlabor/V11-Signalbild.svg)

### Durchführung

1. Die tatsächliche Logikspannung messen. Die beiden Schwellwerte bei 0,30 × VDD und 0,70 × VDD setzen. Bei 3,30 V sind das 0,99 V und 2,31 V. Nur eine gleichmäßige steigende Flanke verwenden.
2. Mit den Zeitcursorn den Abstand zwischen beiden Schnittpunkten messen. Für jede Leitung mindestens drei Flanken aus unterschiedlichen Zugriffen prüfen. Den größten Wert eintragen.
3. Erst nach erfolgreichem V10 auf 400 kHz umschalten. Erneut Takt, ACK und Anstiegszeiten erfassen. Abschließend mit 1 auf 100 kHz zurückgehen.

**Erwartung**

SCL zeigt bei 100 kHz etwa 10 µs Periodendauer, bei 400 kHz 2,5 µs. Die steigende Flanke kann durch Pull-up und Kapazität gerundet sein. Die 330 Ω in der Signalleitung können den örtlichen LOW-Pegel beeinflussen.

**Auswertung**

Nach NXP UM10204 beträgt die maximale Anstiegszeit von 30 % bis 70 % im Standard-Mode 1 000 ns und im Fast-Mode 300 ns. Beide Leitungen und die korrekte Antwort getrennt bewerten.

**Bei Abweichung**

Ein automatischer 10–90-%-Messwert ist nicht direkt vergleichbar. Bei zu langsamen Flanken Leitung und Messschleife kürzen, Pull-ups und Buskapazität prüfen. Keine Widerstände blind parallel schalten.

| SDA max / ns | SCL max / ns | Takt / kHz | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P2 · P16 · P17 · H9

## V12 · Vom Register zur CAN-Botschaft

**Wie unterscheiden sich die Bytes des INA226 vom geplanten CAN-Datenfeld?**

| Messpunkte | Auslösung | Einstellung |
| --- | --- | --- |
| Nur INA226-Einzelaufbau. CH1 J5/2 SCL, CH2 J5/1 SDA. TP1 als GND. | Mit 1 auf 100 kHz, Single bei START, dann v für Register 0x02. Alternativ reine Rechenaufgabe. | 1 V/div · 100 µs/div. Im Zoom 10 µs/div. CAN-Datenfeld hier offline berechnen. |

![Registerlesung und geplantes Datenfeld · Beispiel für 12,00 V](images/messlabor/V12-Signalbild.svg)

### Durchführung

1. Nur auf dem getrennten, mit 3,3 V versorgten Messmodul arbeiten. Für die Nullprobe den freien VBUS-Messeingang des INA226 nach Modulplan an GND legen. Den USB-VBUS nie mit GND verbinden. Bei unklarer Belegung die Rechnung nutzen.
2. Die zwei Antwortbytes von v in Sendereihenfolge lesen. Höheres Byte × 256 plus niedrigeres Byte ergibt den Rohwert. Pro Schritt gelten 1,25 mV. VS ist die separate Chipversorgung.
3. Für die Transferaufgabe 0x25 und 0x80 annehmen. Den Wert mit dem Entwurf der Vier-Knoten-DBC für BMS_STROM vergleichen. Kein Akku, keine 12-V-Quelle und keine Motorlast erforderlich.

**Erwartung**

0x2580 entspricht 9 600 Schritten. 9 600 × 1,25 mV ergibt 12 000 mV. Das Signal spannung in 0x300 beginnt bei Bit 16 mit 1 mV pro Schritt. 12 000 = 0x2EE0. Im CAN-Entwurf steht E0 in Byte 2 und 2E in Byte 3.

**Auswertung**

Das Beispiel ergibt wieder 12,000 V. Die Nullprobe sollte nahe 0 V liegen. Die Zählung beginnt bei Byte 0. Bei realen Messwerten, die zwischen zwei mV-Stufen liegen, muss die Anwendung eine Rundungsregel festlegen.

**Bei Abweichung**

Die ID 0x120 gehört im A/B-Labor zum Heartbeat. 0x300 ist für den späteren BMS-Knoten vorgesehen. Die bestehende Firmware sendet diesen Messwert nicht. Messung und Datenentwurf getrennt protokollieren.

| I²C-Bytes / hex | VBUS / V | Byte 2 und 3 / hex | Befund und Bildnummer |
| --- | --- | --- | --- |
|  |  |  |  |

Quellen · P10–P13 · P16 · H10

## V06b · Zusatzaufgabe zu CAN 2.0B

**Klassisches CAN am Prüfling**

In V06 auf 0x7AA bei 1 Mbit/s triggern. Am ersten Übergang nach der Busruhe beginnt der Rahmen (SOF). Die nächsten elf Bits sind 111 1010 1010. Bis einschließlich der beiden markierten Positionen tritt hier kein Stopfbit auf.

**Leseprobe**

Auf der Differenzspur H − L liegt eine dominante 0 oben. Bei 12,5 und 13,5 µs ab SOF stehen im gesendeten Datenrahmen RTR und IDE beide auf 0. Die Kennung hat elf Bit.

![Vergleich der Bits nach der Basiskennung 0x7AA](images/messlabor/V06b-Signalbild.svg)

| Datenrahmen | Basis-ID | Entscheidendes Bit | IDE | Fortsetzung |
| --- | --- | --- | --- | --- |
| Standard | 111 1010 1010 | RTR = 0 | 0 | Steuerfeld |
| Erweitert | 111 1010 1010 | SRR = 1 | 1 | 18 weitere Kennungsbits |

**Gegenprobe mit 29 Bit**

CAN 2.0B unterstützt auch erweiterte Rahmen. Für dieselben ersten elf Bit und eine Erweiterung mit dem Wert 1 ergibt sich 0x7AA × 2¹⁸ + 1 = 0x1EA80001. Die A/B-Firmware sendet diese Kennung nicht.

**Wer gewinnt bei gleichzeitigem Start?**

RTR unterscheidet im Basisformat Datenrahmen und Datenanforderung. SRR ist das rezessive Ersatzbit im erweiterten Format. Beim ersten Unterschied setzt sich RTR = 0 gegen SRR = 1 durch. Der erweiterte Sender gibt den Bus frei. IDE zeigt die Kennungslänge an.

Für eine reale zweite Aufnahme ist bei unveränderter A/B-Firmware ein CAN-Testsender nötig. Nur am getrennten Tischbus und ohne dritten Abschluss anschließen. Mit 1 Mbit/s einmal 0x1EA80001 als erweiterten Classic-Datenrahmen mit acht Byte 0x55 senden. Beide Zeilen zeigen einzeln gesendete Rahmen.

| Projektteil | Nachricht | Bedeutung |
| --- | --- | --- |
| A/B · jetzt | 0x120 / 0x121 | Lebenszeichen von A bzw. B |
| A/B · Diagnose | 0x7AA / 0x7AB | Sendezug von A bzw. B |
| Vier Knoten · geplant | 0x300 · BMS_STROM | Strom und Spannung |
| Vier Knoten · geplant | 0x310 · SEN_UMGEBUNG | Umgebungsdaten des Sensors |

Der Vier-Knoten-Entwurf sieht BMS, Sensor, Aktor und Dashboard vor. Dort sind Classic, 500 kbit/s, 11-Bit-Kennungen und acht Byte vorgesehen. Nur die beiden physikalischen Enden erhalten einen Abschluss. Die FD-Messungen bleiben dem getrennten A/B-Labor vorbehalten.

| Bit bei 12,5 µs | Bit bei 13,5 µs | Kennungslänge / Bit |
| --- | --- | --- |
|  |  |  |

## T-L12 · Abgleich der Zeitmessungen

[T-L12, Abschnitt 6.10](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/docs/messungen/T-L12.md#L115) · Vergleichswerte des Controllers vom 18.09.2026. Die Mittelwerte stehen in der damaligen Anzeigepräzision.

| Format und Sender | Soll je Abstand | Soll für 7 | T-L12 für 7 | T-L12 Mittel |
| --- | --- | --- | --- | --- |
| Classic 8 B · A | 111,0 µs | 777,0 µs | 778 µs | 111,142 µs |
| FD 64 B · A | 139,0 µs | 973,0 µs | 974 µs | 139,142 µs |
| FD 64 B · B | 139,0 µs | 973,0 µs | 975 µs | 139,285 µs |
| FD 8 B · A und B | 48,4 µs | 338,8 µs | 340 µs | 48,571 µs |

**Gültige Kette wählen**

Für die spezielle Folge aus P7 gilt SOF 1 bis SOF 8 = sieben Abstände. Der achte Rahmen selbst zählt nicht mehr mit. Alle Starts an der gleichen Flankenrichtung und Schwelle markieren. Eingeschobene Rahmen oder Übertragungsfehler machen den Vergleich unbrauchbar.

**Messquellen auseinanderhalten**

TEF ist der Speicher für Sendeereignisse im CAN-Controller. Dessen Zeitstempel haben 1 µs Auflösung. Die Differenz zweier ideal quantisierter Stempel weicht um weniger als einen Schritt ab. Auf sieben Abstände verteilt sind das rund 0,143 µs. Die damalige Prüfschwelle von ±0,15 µs betrifft den Mittelwert der Stempel.

**Rechenprobe**

Aus L = 139,0 µs und K = 48,4 µs folgt tD = (139,0 − 48,4) / 453 = 0,200 µs. Damit folgt tN = (48,4 − 97 × 0,200) / 29 = 1,000 µs. Die Faktoren gelten nur für das vorgegebene Bitmuster samt Prüfsumme, Stopfbits und Pause.

Am Ende des FD-Rahmens die Breite des dominanten ACK messen. Erwartet wird wieder die nominale Bitzeit von 1 µs. Zeitstempel und Bitzeit des Senders nutzen denselben 40-MHz-Quarz. Das Oszilloskop bietet die unabhängige Zeitbasis für die Gegenprobe.

| Beobachtung | Nächste Prüfung |
| --- | --- |
| 0,4 µs statt 0,2 µs im Datenfeld | Abstand gleicher Flanken halbieren. Zehn Bit neu zählen. |
| Kopf und Daten verschoben | Zeitbasis, Abtastrate und bekannte Bitfolge gegenprüfen. |
| Bitzeiten passen, Zug ist länger | Startmarken, zusätzliche Pausen, ACK und Störverkehr prüfen. |
| Nur die Controllerstempel weichen ab | Zeitauflösung, Sequenz und Mitschnitt der Gegenseite prüfen. |
| Keine vollständige Achterfolge | Aufnahmelänge erhöhen. Sofort m auf dem Partner auslösen. |

T-L12, Abschnitt 6.10, lässt die externe Gegenmessung offen. Die Abweichung beim kurzen Zug beträgt rund +0,171 µs pro Abstand. Eine Nachsynchronisation am ACK ist eine mögliche Ursache. Der Befund allein beweist sie nicht. Für die Bewertung Zeitbasisgenauigkeit, Abtastraster und Streuung mit angeben.

| ACK im FD-Rahmen / µs | FD lang · 7 Abstände / µs | FD kurz · 7 Abstände / µs |
| --- | --- | --- |
|  |  |  |

## Messprotokoll

Die CSV-Datei enthält vorbereitete Zeilen für die Versuche. „Referenz“ ist der erwartete Wert. Die Felder „Messwert“ und „Befund“ bleiben für neue Messungen leer. Beim Import UTF-8 und Semikolon als Spaltentrenner verwenden. Varianten, die am Aufbau fehlen, können leer bleiben.

In V07 enthält Messwert 3 das Verhältnis der Bitraten ohne Einheit. Die ACK-Dauer kommt in die gesonderte Spalte von S. 18.

In V08 bilden z und k je Sender und Lauf ein Paar. Die Zeit von Start 1 bis 8 getrennt für beide Längen und Messquellen eintragen. Messwert 1 und 2 sind die Oszilloskopmittel L und K. Messwert 3 enthält tD / tN in ns. In den Differenzspalten gilt jeweils (Controller − Oszilloskop) / 7. Nur zeitlich passende und vollständige Züge vergleichen. Die [Feldzuordnung](protokolle/Feldzuordnung.csv) verbindet alle 85 PDF-Felder mit den CSV-Spalten.

Für V09 die Entprellung und die Reaktion der LED getrennt betrachten. Den Softwarewert L1 aus der Quittung bzw. der Partnerdiagnose sichern. Aus zehn Läufen Minimum, Maximum und Median bestimmen.

## Nachweise

### Projektdateien am Stand 99915b2

- **P1** · [Knoten V0.2 und Abnahme](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/doku/Anforderungen.md#L452-L478)
- **P2** · [J1 bis J6, TP1, Jumper und Widerstände](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/knoten/scripts/soll/verbindungen_soll.csv)
- **P3** · [Modul, Versorgung, Entwurfsstand D01 und E01](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/README.md)
- **P4** · [Rollen A/B, Start, Befehle und Formatwechsel](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/docs/benutzerinfo.md)
- **P5** · [Bitraten, Entprellung, Puffer und Sollwerte](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/src/konfig/parameter.h)
- **P6** · [SPI-Takt, Bytefolge und Schreibzugriffe](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/lib_fd/ACAN2517FD/src/ACAN2517FD.cpp)
- **P7** · [Zugmuster, Rahmenlängen und Trennung der Bitzeiten](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/src/diag/sendezug.cpp)
- **P8** · [T-L11 · Abschluss und Pegel vom 18.09.2026](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/docs/messungen/T-L11.md)
- **P9** · [T-L12 · § 6 und Befund B1 vom 18.09.2026](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/docs/messungen/T-L12.md#L104-L146)
- **P10** · [Nachrichten im Labor mit zwei Knoten](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/src/can/lab_can.dbc)
- **P11** · [J5/X11 und J5/X41 im Vier-Knoten-Entwurf](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/doku/schaltplan/Leitungsverzeichnis.csv#L36-L64)
- **P12** · [Festgelegte Kennungen und Stand der Umsetzung](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/doku/can_botschaften_vier_knoten.md)
- **P13** · [Entwurf des Datenlayouts für 0x300 und 0x310](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/can_4k/pruefstand_4k.dbc#L74-L86)
- **P14** · [Sendezug, Kennungen und Bitzeitmodell, Abschnitt 18.7](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/docs/entwurf/stufe-3.md#L623-L655)
- **P15** · [Siglent SDS1104X-E im Projekt](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/doku/datenblaetter/Notiz_Siglent_SDS1104X-E_Oszilloskop.md)
- **P16** · [BMS-Entwurf U41 und Pull-ups](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/doku/schaltplan/gen_akku_bms_schaltplan.py#L411-L466)
- **P17** · [Sensorentwurf U42 und Pull-ups](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/doku/schaltplan/gen_sensor_schaltplan.py#L218-L250)
- **P18** · [Anordnung der Bauteile, Draufsicht](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/knoten/reports/platzierung.json)
- **P19** · [Controllerzugriff und Abfrage von INT](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/src/hal/can_mcp2518fd.cpp)
- **P20** · [Verfügbare PlatformIO-Umgebungen und Versionen](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/platformio.ini)

### Herstellerunterlagen, Spezifikationen und Software

- **H1** · [Siglent · SDS1000X-E, Sicherheit, Trigger und Dekoder](https://siglentna.com/wp-content/uploads/2020/04/SDS1000X-E_UserManual_UM0101E-E03C.pdf)
- **H2** · [Tektronix · Differenzmessung mit zwei passiven Tastköpfen](https://www.tek.com/en/support/faqs/how-can-i-make-differential-measurement-passive-probes)
- **H3** · [Fluke · Messgeräte 175, 177 und 179](https://assets.fluke.com/manuals/175_____umeng0100.pdf)
- **H4** · [TI · SLLA270, Busabschluss, Abschnitt 4.5](https://www.ti.com/lit/an/slla270/slla270.pdf)
- **H5** · [TI · SLLA337A, typische CAN-Pegel, Abb. 1-2](https://www.ti.com/lit/an/slla337/slla337.pdf)
- **H6** · [CiA · Klassisches CAN, Arbitrierung und ACK](https://www.can-cia.org/can-knowledge/can-cc)
- **H7** · [CiA · CAN FD, BRS, Datenfeld und Prüfsumme](https://can-cia.org/can-knowledge/can-fd-the-basic-idea)
- **H8** · [Microchip · MCP2518FD, DS20006027B, Kap. 4](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/External-CAN-FD-Controller-with-SPI-Interface-DS20006027B.pdf)
- **H9** · [NXP · UM10204, Rev. 7.0, Kap. 3 und 6](https://www.nxp.com/docs/en/user-guide/UM10204.pdf)
- **H10** · [TI · INA226, Register 0xFE und 0x02](https://www.ti.com/lit/ds/symlink/ina226.pdf)
- **H11** · [TI · ADS1115, Adressauswahl und Register 0x01](https://www.ti.com/lit/ds/symlink/ads1115.pdf)
- **H12** · [Espressif · Arduino-ESP32 2.0.17, Wire.cpp](https://github.com/espressif/arduino-esp32/blob/2.0.17/libraries/Wire/src/Wire.cpp)
- **H13** · [Bosch · CAN 2.0, Teil B, Standard- und Erweiterungsformat](https://www.circuitstate.com/wp-content/uploads/2023/01/CAN-Bus-Specifications-2.0-Bosch.pdf)
