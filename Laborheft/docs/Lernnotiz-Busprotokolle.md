---
titel: "CAN 2.0B, CAN FD, SPI und I²C"
untertitel: "Vom Messpunkt zum Datenrahmen am CAN-Lernprüfstand"
tags: [CAN, SPI, I2C, XIAO, Oszilloskop]
---

# Welchen Teil des Datenwegs zeigt das Oszilloskop?

**KI:** OpenAI GPT-6 · **Version:** 2026-12-21

Der Taster an Knoten A schaltet die LED an Knoten B. Bleibt die LED dunkel, lässt sich die Ursache entlang des Signalwegs eingrenzen. Der XIAO ESP32-S3 übergibt den Sendeauftrag über **SPI** an den MCP2518FD. Dieser CAN-Controller erzeugt den Rahmen. Der **Transceiver** setzt dessen Bits in die Spannungen von CAN_H und CAN_L um. Knoten B empfängt den Rahmen und wertet die Nutzdaten aus (Unger 2026, P4 und P10).

> [!note] Drei Aufbauten auseinanderhalten
>
> - **V01–V09** prüfen den Bus zwischen A und B, einschließlich des Wegs vom Taster zur LED.
> - **V10–V12** nutzen einen getrennten XIAO mit einem einzelnen I²C-Modul. Die A/B-Software bietet keinen I²C-Lesebefehl.
> - **Vier Knoten** sind der Ausbau mit Batteriemanagement (BMS), Sensor, Aktor und Anzeige. Die Spannungsübertragung unter `0x300` ist in V12 eine Rechenaufgabe. Die A/B-Firmware sendet diese Nachricht noch nicht (Unger 2026, P11–P13).

Die Seitenverweise gelten für das **CAN-Laborheft**. Die Kürzel P1 bis P20 führen dort auf Seite 20 zu den Projektdateien am Stand `99915b2`.

![Der geplante Weg einer Spannungsmessung und die Schnittstellen des Prüfstands.](images/grundlagen/01-Busvergleich.svg){width=100%}

# V01–V04 · Vom Busabschluss zum SPI-Schreibzugriff

## Vorbereitung am Tisch

An beiden Enden schließt je ein Widerstand mit \qty{120}{\ohm} die Busleitung ab. Parallel ergeben sich \qty{60}{\ohm}. Für V01 alle Versorgungen trennen, die Messleitungen kurzschließen und ihren Widerstand vom angezeigten Wert abziehen. T-L11 dokumentiert \qty{60,3}{\ohm} Anzeige und \qty{59,8}{\ohm} nach Korrektur. Das sind frühere Steckbrettwerte (Texas Instruments 2008, Abschn. 4.5, Unger 2026, P8).

Vor V02 die Platine V0.2 nach Seite 2 prüfen. Erst danach über USB versorgen. Beim Messen bleiben Akku, Ladegerät, Motor und Fahrzeug getrennt. Für A/B sind JP2 und JP3 gesteckt, J5 bleibt frei (Unger 2026, P1–P4).

## SPI am Stecker J4

Beim **Serial Peripheral Interface** erzeugt der XIAO den Takt. MOSI führt Daten zum Controller, MISO in die Gegenrichtung. Beide Richtungen können gleichzeitig aktiv sein. Die Auswahlleitung nCS ist während eines Zugriffs LOW (Microchip Technology 2020, Kap. 4, Unger 2026, P2 und P6).

| Messpunkt | XIAO | Signal und Aufgabe |
|:--|:--|:--|
| J4/1 | GND | Gemeinsames Bezugspotenzial wie TP1 |
| J4/2 | D8 | SCK, Takt des XIAO |
| J4/3 | D10 | MOSI zum Eingang SDI |
| J4/4 | D9 | MISO vom Ausgang SDO |
| J4/5 | D3 | nCS, Trigger auf fallende Flanke |
| J4/6 | D2 | INT, zusätzliches Ereignissignal |

**V03.** Der FD-Treiber fordert beim Reset \qty{800}{\kilo\hertz}, danach \qty{16}{\mega\hertz} an. Acht vollständige Perioden dauern im Betrieb \qty{500}{\nano\second}. Dazu von der ersten bis zur neunten steigenden Flanke messen (Unger 2026, P6).

**V04.** Im Modus 0 liest der Controller MOSI an der steigenden Taktflanke. Der Schreibbefehl `0010` und die Beispieladresse `0x400` ergeben `24 00`. Die Pufferadresse kann wechseln. Aussagekräftiger sind bei A die Bytes `AA 07 00 00` ab Byte 2 und das Muster `55` ab Byte 10 (Microchip Technology 2020, Abb. 4-6, Unger 2026, P7 und P19).

![SPI im Modus 0. Die roten Punkte markieren die Abtastung des ersten Befehlsbytes.](images/grundlagen/04-SPI.svg){width=100%}

# V05–V06b · Klassisches CAN am Buspaar

**CAN** steht für *Controller Area Network*. Ein Datenrahmen enthält eine Kennung (ID) und bis zu acht Nutzbytes. CAN 2.0B kennt das Standardformat mit elf und das erweiterte Format mit 29 Kennungsbits. Der Längencode DLC gibt beim klassischen Datenrahmen mit acht Byte den Wert 8 an (Bosch 1991, Teil B, Abschn. 3.1).

**V05, Laborheft S. 8.** An K3 misst CH1 CAN_H und CH2 CAN_L. Beide Masseanschlüsse kommen an TP1. Für die Differenzspur CH1 minus CH2 beide Tastköpfe gleich einstellen (Laborheft, S. 3, H2). Die Tabelle zeigt typische Pegel eines High-Speed-Transceivers mit \qty{5}{\volt} Versorgung (Texas Instruments 2025, Abb. 1-2).

| Buszustand | CAN_H | CAN_L | Differenz |
|:--|--:|--:|--:|
| Rezessiv, Bit 1 | \qty{2,5}{\volt} | \qty{2,5}{\volt} | \qty{0}{\volt} |
| Dominant, Bit 0 | \qty{3,5}{\volt} | \qty{1,5}{\volt} | \qty{2}{\volt} |

Die Nachrichten `0x120` und `0x121` sind die **Lebenszeichen** von A und B. Jede erscheint regulär alle \qty{100}{\milli\second} mit acht Byte. Byte 0 zählt hoch, Byte 1 bis 3 tragen die Laufzeit in Sekunden. Falls beide gleichzeitig starten, entscheidet das letzte Kennungsbit. Die dominante 0 von A setzt sich gegen die 1 von B durch. B hört weiter zu. Das ist die bitweise **Arbitrierung** (Unger 2026, P5 und P10, Bosch 1991, Teil B, Abschn. 3.1).

**V06, S. 9.** Beide FD-Programme mit `c` prüfen. Wenn nötig mit `d` an beiden Knoten auf Classic mit \qty{1}{\mega\bit\per\second} wechseln. `z` löst acht Rahmen aus. A verwendet `0x7AA` und B `0x7AB`. Im Nutzdatenmuster `0x55` dauern acht Bit \qty{8}{\micro\second}. Ein dominantes ACK (Bestätigungsbit) bestätigt den Empfang durch mindestens einen Knoten. Die Reaktion der LED erfordert eine zusätzliche Prüfung in V09 (Unger 2026, P4, P7 und P14).

**V06b, S. 17.** Beim Test mit `0x7AA` liegen nach der Basiskennung RTR und IDE auf 0. Bei gleicher Basiskennung tritt im erweiterten Rahmen das rezessive SRR an die Stelle des Datenrahmenbits RTR. Das Standardformat gewinnt. `0x1EA80001` ist die Vergleichsrechnung für 29 Bit (Bosch 1991, Teil B, Abschn. 3.1).

![Gleichzeitiger Start von A und B als Modell. Die Signalpegel beziehen sich auf K3.](images/grundlagen/02-CAN-2-0B.svg){width=100%}

# V07–V08 · CAN FD in zwei Zeitmaßstäben

**CAN FD** (*Flexible Data Rate*) erlaubt bis zu 64 Byte Nutzdaten. FDF kennzeichnet das Format. Der Längencode 15 steht für 64 Byte. Bei gesetztem BRS (*Bit Rate Switch*) wechselt die Bitrate am Abtastpunkt des BRS-Bits. Am CRC-Trennbit kehrt sie zur Nennrate zurück. CRC ist die Prüfsumme des Rahmens. Ohne BRS bleibt die Bitrate konstant (CAN in Automation o. J., Abschnitt zum Steuerfeld, Microchip Technology o. J., Tab. 35-2).

## V07 · Vier Kopfbit und zehn Datenbit

Die Programme `knoten_a_fd` und `knoten_b_fd` starten mit \qty{1}{\mega\bit\per\second} nominal und \qty{5}{\mega\bit\per\second} in der Datenphase. Nach V06 mit `d` von Classic zu FD wechseln und mit `c` beide Knoten prüfen. Die eigenständigen Programme `knoten_a` und `knoten_b` arbeiten fest mit \qty{500}{\kilo\bit\per\second}. Dort fehlen `d`, `z`, `k` und `m` (Unger 2026, P4).

Vier Kopfbit belegen \qty{4}{\micro\second}, zehn Datenbit \qty{2}{\micro\second}. Das Verhältnis der Datenbitrate zur Nennbitrate ist $(4/4)/(2/10)=5$. In das dritte Feld auf Seite 10 kommt **5 ohne Einheit**. Das ACK dauert etwa \qty{1}{\micro\second} und gehört auf Seite 18 (Unger 2026, P7 und P9).

## V08 · Was liegt zwischen zwei Rahmenstarts?

Bei \qty{5}{\mega\bit\per\second} belegen 512 Nutzbits genau \qty{102,4}{\micro\second}. Der Abstand zwischen zwei Rahmenstarts enthält zusätzlich Steuerbits, Prüfbits, eingefügte Füllbits und die Pause. Die Sollwerte gelten für das vorgegebene Muster `0x55` bei ungestörter Folge (Unger 2026, P7 und P14).

| Test | Rechnung je Abstand | Ein Abstand | Start 1 bis 8 |
|:--|:--|--:|--:|
| Classic `z` | $111\,t_N$ | \qty{111,0}{\micro\second} | \qty{777,0}{\micro\second} |
| FD `z`, 64 Byte | $29\,t_N+550\,t_D$ | \qty{139,0}{\micro\second} | \qty{973,0}{\micro\second} |
| FD `k`, 8 Byte | $29\,t_N+97\,t_D$ | \qty{48,4}{\micro\second} | \qty{338,8}{\micro\second} |

$t_N$ bezeichnet die nominale Bitzeit, $t_D$ die Datenbitzeit. Acht Rahmenstarts ergeben **sieben Abstände**. Die Dauer des achten Rahmens gehört nicht mehr zum Messfenster.

![Nutzdaten, Bitratenwechsel und vollständige Startabstände der Testfolgen z und k.](images/grundlagen/03-CAN-FD.svg){width=100%}

# V08–V09 · Messwerte auswerten

## Zwei Bitzeiten aus einem Messpaar

Für jeden Sender gehören ein langer und ein kurzer Zug in dieselbe CSV-Zeile. Die Cursor auf den ersten und achten Rahmenstart setzen. Beide Summen auf Seite 18 erfassen. Das zugehörige Controllerprotokoll getrennt sichern. In der CSV steht die Abweichung je Abstand als (Controllerzeit minus Oszilloskopzeit) geteilt durch sieben.

Das Rechenbeispiel verwendet die Sollwerte aus P7. Die Mittelwerte für die Felder 1 und 2 auf Seite 11 sind $L=\qty{973,0}{\micro\second}/7=\qty{139,0}{\micro\second}$ und $K=\qty{338,8}{\micro\second}/7=\qty{48,4}{\micro\second}$. Subtraktion entfernt die 29 nominalen Bitzeiten. Es bleiben $550-97=453$ schnelle Bitzeiten.

$$
t_D=\frac{L-K}{453}=\qty{0,200}{\micro\second}=\qty{200}{\nano\second}
$$

$$
t_N=\frac{K-97\,t_D}{29}=\qty{1,000}{\micro\second}=\qty{1000}{\nano\second}
$$

Im dritten Feld steht das Paar **200 / 1000** in Nanosekunden. Erst am Ende runden. Im historischen Versuch T-L12 ergab der kurze Zug mit Controllerstempeln \qty{340}{\micro\second}. Die Abweichung pro Abstand beträgt rund \qty{0,171}{\micro\second}. Eine unabhängige Messung am Oszilloskop steht aus (Unger 2026, P9, Abschn. 6.10 und B1).

## V09 · Welcher Teil der Reaktionszeit gehört zum Bus?

An A misst CH1 den Taster an JP3/2 (D1). An B erfasst CH2 die LED-Ansteuerung an JP2/2 (D0). Beide Signale sind aktiv LOW. A sendet den LED-Befehl `0x100`. B quittiert ihn mit `0x113` (Unger 2026, P10). Der Eingang muss \qty{20}{\milli\second} stabil bleiben, bevor die Software den Tastendruck übernimmt. Die erste aktive LED-Phase hängt zusätzlich von der Pulsweitenmodulation ab (Unger 2026, P2, P4 und P5).

Zehn Schaltvorgänge protokollieren. Prelldauer, Zeit vom stabilen Kontakt bis zur ersten LOW-Phase und internen Softwarewert L1 getrennt führen. Die drei Größen beginnen und enden an verschiedenen Ereignissen. Die Grenze von \qty{10}{\milli\second} gilt nur für L1. Zu jeder Reihe Minimum, Median und Maximum bestimmen (Unger 2026, P4 und P5).

\clearpage

# V10–V11 · I²C am Einzelmodul

**I²C** (*Inter-Integrated Circuit*) verwendet die Datenleitung SDA und die Taktleitung SCL. Die Teilnehmer können die Leitung aktiv nach LOW ziehen oder freigeben. Dieses Verfahren heißt **Open Drain**. Pull-up-Widerstände heben die freigegebenen Leitungen auf \qty{3,3}{\volt}. Beim Start fällt SDA, während SCL HIGH ist. Beim Stopp steigt SDA bei hohem SCL (NXP Semiconductors 2021, Abschn. 3.1, Unger 2026, P16 und P17).

> [!warning] Aufbau vor dem Umstecken trennen
>
> Das Programm `I2C-Probe` läuft auf einem freien XIAO mit einem einzelnen Modul für \qty{3,3}{\volt}. Bei einem separaten V0.2-Knoten ohne CAN-Modul bleiben JP2, JP3 und JP4 offen und J6 frei. J5/9 ist GND, J5/10 führt \qty{3,3}{\volt}. Im A/B-Versuch nutzen LED und Taster D0 und D1 (Unger 2026, P1, P2 und P11).

| Variante | SDA | SCL | Adresse |
|:--|:--|:--|:--|
| `bms_ina226` | D0 · J5/1 | D1 · J5/2 | `0x40` |
| `sensor_ads1115` | D4 · J5/3 | D5 · J5/4 | `0x48` |

Für den INA226 liegen A0 und A1 an GND. Beim ADS1115 liegt ADDR an GND. Der BMS-Entwurf reserviert D4 und D5 für die serielle UART-Schnittstelle. Das Sensorprogramm nutzt diese Anschlüsse für I²C (Unger 2026, P11 und P16–P17, Texas Instruments 2024, S. 20 und 2026, Tab. 6-2).

**V10.** `h` zeigt die Variante. `1` wählt \qty{100}{\kilo\hertz}. Mit `i` das Prüfregister lesen. Der INA226 liefert aus `0xFE` die Herstellerkennung `54 49`. Beim ADS1115 ist `85 83` der Rücksetzwert des veränderlichen Konfigurationsregisters `0x01` (Texas Instruments 2026, Tab. 7-1 und 2024, Abschn. 8.1.3).

**V11.** Mit `4` auf \qty{400}{\kilo\hertz} wechseln. Den Anstieg von 30 bis 70 Prozent des Versorgungshubs an SDA und SCL getrennt messen. Bei \qty{3,3}{\volt} sind das \qty{0,99}{\volt} bis \qty{2,31}{\volt}. Die Obergrenzen betragen \qty{1000}{\nano\second} im Standard-Mode und \qty{300}{\nano\second} im Fast-Mode (NXP Semiconductors 2021, Tab. 10).

![Die obere Schaltung zeigt den INA226. Der untere Lesezugriff gehört zum Befehl v aus V12.](images/grundlagen/05-I2C.svg){width=100%}

# V12 · Vom Register zur CAN-Nachricht

**Was bedeuten die zwei Bytes `25 80`?** Die Schreibweise ist hexadezimal. Das erste `80` einer Transaktion kann die Adresse mit Schreibrichtung sein. Erst seine Position verrät, ob ein Byte zum Messwert gehört. Der Befehl `v` liest beim INA226 das Spannungsregister `0x02` (Texas Instruments 2026, Abb. 6-5 und Abschn. 7.1.3).

| Abschnitt | Bytes | Wer bestätigt? |
|:--|:--|:--|
| Start und Schreiben | `80`, `02` | INA226 nach jedem Byte |
| Erneuter Start und Lesen | `81` | INA226 |
| Höherwertiges Datenbyte | `25` | XIAO zieht SDA beim 9. Takt auf LOW |
| Niederwertiges Datenbyte | `80` | XIAO lässt SDA HIGH, dann Stopp |

Das **NACK** am Ende ist beabsichtigt. Ein NACK schon nach der Adresse wäre ein Anlass, Pinwahl, Versorgung und Adresse zu prüfen (NXP Semiconductors 2021, Abschn. 3.1.6).

1. Das erste Messbyte trägt das höhere Gewicht. `0x25` entspricht 37, `0x80` entspricht 128. Daher ist der Rohwert $37\cdot256+128=9600$.
2. Pro Schritt gelten \qty{1,25}{\milli\volt}. Das ergibt \qty{12000}{\milli\volt} oder \qty{12,00}{\volt}.
3. Die geplante Botschaft `BMS_STROM` mit ID `0x300` nutzt \qty{1}{\milli\volt} je Schritt. Der neue Zahlenwert ist 12 000 oder `0x2EE0`. Das niederwertige Byte steht zuerst. Ab Byte 0 gezählt ergeben sich **Byte 2 = E0 und Byte 3 = 2E** (Unger 2026, P12 und P13).

> [!tip] Erst skalieren, dann die Bytefolge festlegen
>
> Die Bytefolge `80 25` würde im CAN-Entwurf nur \qty{9,600}{\volt} bedeuten. Die Nachricht `0x300` ist für das Vier-Knoten-Netz mit \qty{500}{\kilo\bit\per\second} vorgesehen. `0x120` bleibt im A/B-Labor das Lebenszeichen von A.

Für die **Nullprobe** nur den eindeutig identifizierten VBUS-Messeingang des Einzelmoduls nach Modulplan an GND legen. USB-VBUS ist die Versorgung und darf nie an GND. Bei unklarer Pinbelegung die Rechenaufgabe wählen. Keine externe Spannungsquelle anschließen (Laborheft, S. 16).

\clearpage

# Quellen

Bosch (1991). *CAN Specification, Version 2.0.* Teil B, Abschnitt 3.1. [Archivkopie bei CircuitState](https://www.circuitstate.com/wp-content/uploads/2023/01/CAN-Bus-Specifications-2.0-Bosch.pdf). Abgerufen am 21.12.2026.

CAN in Automation (o. J.). *CAN FD.* Funktionsbeschreibung des Steuerfelds und des Bitratenwechsels. [CAN in Automation](https://can-cia.org/can-knowledge/can-fd-the-basic-idea). Abgerufen am 21.12.2026.

Microchip Technology (o. J.). *CAN FD Operation.* Tab. 35-2, Längencode im Datenfeld. [Online-Dokumentation](https://onlinedocs.microchip.com/oxy/GUID-82284818-3D3A-49C0-90C0-4A12CF577BCC-en-US-3/GUID-81B7FE78-6A57-4B96-8AB4-9D06141B7F97.html). Abgerufen am 21.12.2026.

Microchip Technology (2020). *MCP2518FD. External CAN FD Controller with SPI Interface.* DS20006027B, Kap. 4. [Datenblatt](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/External-CAN-FD-Controller-with-SPI-Interface-DS20006027B.pdf). Abgerufen am 21.12.2026.

NXP Semiconductors (2021). *I²C-bus specification and user manual.* UM10204, Rev. 7.0 vom 01.10.2021, Abschn. 3.1 und Tab. 10. [Benutzerhandbuch](https://www.nxp.com/docs/en/user-guide/UM10204.pdf). Abgerufen am 21.12.2026.

Texas Instruments (2008). *Controller Area Network Physical Layer Requirements.* SLLA270, Januar 2008. [Anwendungsbericht](https://www.ti.com/lit/an/slla270/slla270.pdf). Abgerufen am 21.12.2026.

Texas Instruments (2024). *ADS111x. 16-Bit ADCs with Internal Reference, Oscillator, and Programmable Comparator.* SBAS444E, Dezember 2024. [Datenblatt](https://www.ti.com/lit/ds/symlink/ads1115.pdf). Abgerufen am 21.12.2026.

Texas Instruments (2025). *Overview of 3.3V Controller Area Network (CAN) Transceivers.* SLLA337A, Mai 2025. [Anwendungsbericht](https://www.ti.com/lit/an/slla337/slla337.pdf). Abgerufen am 21.12.2026.

Texas Instruments (2026). *INA226. 36V, 16-Bit, Ultra-Precise I²C Output Current, Voltage, and Power Monitor With Alert.* SBOS547C, August 2026. [Datenblatt](https://www.ti.com/lit/ds/symlink/ina226.pdf). Abgerufen am 21.12.2026.

Unger, J. (2026). *CAN-Lernprüfstand.* [Projektstand 99915b2](https://github.com/unger-robotics/CAN_Lernpruefstand/tree/99915b2e5e8250b8a20ea34ee9397cf2bd62e019), abgerufen am 21.12.2026. Schaltungsunterlagen, Firmware, T-L11 und T-L12 sowie die CAN-Signalbeschreibungen. Die Verweise P1 bis P20 auf Seite 20 des Laborhefts öffnen die jeweiligen Dateien.

