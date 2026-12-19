# Benutzerinfo – CAN-Prüfstand mit zwei Knoten (Classic und FD)

Stand 2026-09-18 · Firmware `knoten_a_fd`/`knoten_b_fd` aus `70cf2a7` (Bau-Kennung `70cf2a7 09181854`) · Gates G-L2b und G-L3
erfüllt

Diese Anleitung ist für alle, die den Prüfstand aufbauen, bedienen und ablesen wollen – ohne in den Quelltext zu sehen. Wie die
Firmware gebaut ist, beschreibt `entwicklerdoku.md`. Alles in voller Länge, samt der Messgeschichte seit dem 2026-09-10, steht
in `../README.md`.

Kennzeichnung wie in der README: **[gemessen]** am Board, mit Protokoll unter `messungen/`; **[erwartet]** aus Quelltext und
Entwurf; **[abgeleitet]** gerechnet; **[Einschätzung]** begründete Vermutung.

## 1 Was die Anwendung tut

Zwei XIAO ESP32S3 hängen am selben CAN-Bus, jeder mit einem Modul DEBO CAN MCP2518, einer roten LED an D0 und einem Taster
an D1.

- **Kreuz:** Taster A schaltet LED B um, Taster B schaltet LED A um. Der eigene Taster schaltet die eigene LED **nicht**.
- **Lokal:** `l` im seriellen Monitor, der Knopf „LED umschalten“ im Dashboard und der Blinktest wirken nur auf den eigenen
  Knoten. Es gilt, wer zuletzt schaltet; Karte 01 zeigt die Quelle (`CAN`, `Taster`, `Dashboard` …).
- **Zustand statt Ereignis:** Der Druck schickt den gewünschten Zustand der Partner-LED und einen Zähler, nicht „umschalten“.
  Der Partner schaltet nur bei einem neuen Zähler. Wiederholungen alle 100 ms heilen so einen verlorenen Rahmen, ohne eine lokale
  Schaltung zu überschreiben (Auftrag §5.1).
- **Leuchtanteil und PWM-Frequenz** (1 oder 5 kHz) stellt jeder Knoten nur für sich ein, im eigenen Dashboard.
- **Dashboard:** Jeder Knoten liefert sein eigenes über WLAN aus.

Zwei Firmware-Familien sprechen CAN:

| Build | Format | Bitrate | Nutzlast |
|---|---|---|---|
| `knoten_a`, `knoten_b` (Stufe 2b) | nur Classic | 500 kbit/s | 8 Byte |
| `knoten_a_fd`, `knoten_b_fd` (Stufe 3) | Start in FD, zur Laufzeit Classic | FD: 1 Mbit/s nominal, 5 Mbit/s Daten, jeder Rahmen mit Bitratenumschaltung (BRS); Classic: 1 Mbit/s | FD bis 64 Byte, Classic 8 |

**Heute** tragen beide Boards die FD-Builds aus `70cf2a7`, geflasht am 2026-09-18 um 18:54 [gemessen, `T-L12.md` B2]:

| Rolle | Board | USB-Seriennummer (= MAC) | Build |
|---|---|---|---|
| A | XIAO ESP32S3 Plus, 16 MB | `E0:72:A1:D8:63:F8` | `knoten_a_fd` |
| B | XIAO ESP32S3 Standard oder Sense, 8 MB | `E8:06:90:A0:E5:14` | `knoten_b_fd` |

Beide sind ohne `src/zugang.h` gebaut, spannen also je einen offenen Access Point auf [abgeleitet: die Datei fehlt im
Arbeitsbaum, `T-L12.md` 5.8]. Das gilt für den damals geflashten Stand. Seit 19.12.2026 bleibt das WLAN ohne `src/zugang.h`
aus, einen offenen Access Point gibt es nur noch mit `AP_OFFEN_ERLAUBT` (README „Zugang“); wirksam erst nach neuem Flashen.

## 2 Aufbau

![CAN-Lernprüfstand mit zwei Knoten: Verdrahtung XIAO ↔ DEBO CAN MCP2518 und Bus](../images/CAN_Lernpruefstand_2x_XIAO_2x_MCP2518_16x9.svg)

![Ein Knoten auf dem Steckbrett: XIAO ESP32S3 Plus, Taster, rote LED und DEBO CAN MCP2518](../images/esp32s3_DEBO_CAN_MCP2518.jpg)

### 2.1 Je Knoten

| XIAO | GPIO | an | Hinweis |
|---|---|---|---|
| D0 | 1 | rote LED | 3V3 → 3,9 kΩ → LED (Anode → Kathode) → D0; LOW = leuchtet |
| D1 | 2 | Taster | 3V3 → 10 kΩ → D1 (externer Pull-up), Taster von D1 nach GND; LOW = gedrückt |
| 5V | – | Modul 5V | das Modul braucht 5 V: LDO auf 3V3 für den MCP2518FD, Transceiver ATA6561 an 5 V |
| GND | – | Modul GND | |
| D8 | 7 | SCK | SPI mit 16 MHz – Leitungen kurz halten |
| D10 | 9 | SDI | MOSI |
| D9 | 8 | SDO | MISO, 3,3-V-Pegel |
| D3 | 4 | nCS | |
| D2 | 3 | INT | nur als Pegel gelesen |

- **Der Pull-up an D1 ist extern.** Fehlt der 10-kΩ-Widerstand, meldet der Kopf beim Start `Pull-up D1 FEHLT?`.
- **D2 ist GPIO3, ein Strapping-Pin des ESP32-S3.** Startet ein Board mit gestecktem Modul nicht, INT probeweise lösen
  [Einschätzung, Entwurf 2a, Risiko R9].
- **Sense-Board als Knoten:** die Erweiterung mit dem SD-Slot abnehmen, sie teilt GPIO7–9 mit dem SPI [Einschätzung, Entwurf 2b R3].

### 2.2 Bus

- **Leitungen:** CANH–CANH, CANL–CANL und GND–GND zwischen den Modulen, verdrillt und kurz.
- **Abschluss:** JP1 auf **beiden** Modulen schließen. Spannungsfrei zwischen CANH und CANL gemessen 60,3 Ω, abzüglich der
  Messleitungen 59,8 Ω [gemessen 2026-09-18, `T-L11.md` 1.4].
- **Ruhepegel:** CANH und CANL gegen GND je 2,5–2,6 V [gemessen, `T-L11.md` 2.1].

## 3 Firmware wählen und aufspielen

| Umgebung | wofür |
|---|---|
| `solo` | ein Board ohne CAN: LED, Taster, Pegelprobe, Dashboard – das Breadboard-Testprogramm |
| `knoten_a`, `knoten_b` | Kreuz im Format Classic mit 500 kbit/s; Messungen zu Stufe 2b (T-L08 bis T-L11) gehören hierher |
| `knoten_a_fd`, `knoten_b_fd` | Kreuz im Format FD oder Classic mit 1 Mbit/s, dazu Diagnose über CAN FD, Zeitstempel, Mitschnitt und Sende-Zug (T-L12) |

**Flashen überschreibt, was auf dem Board liegt, und läuft nie automatisch.** Die Schritte aus der Wurzel des Repos:

```bash
make -C firmware ports                        # Port und Seriennummer je Board -- ohne Neustart
make -C firmware bauen   ENV=knoten_a_fd      # nur übersetzen
make -C firmware flashen ENV=knoten_a_fd PORT=/dev/cu.usbmodem101    # Port von A laut make ports
make -C firmware flashen ENV=knoten_b_fd PORT=/dev/cu.usbmodem1101   # Port von B laut make ports
make -C firmware monitor ENV=knoten_a_fd PORT=/dev/cu.usbmodem101    # serielle Ausgabe, Ende mit Strg-C
```

- **Ports wechseln mit dem Steckplatz**, die Seriennummer nicht. Vor jedem Flash `make ports` und die Seriennummer mit der
  Tabelle in Abschnitt 1 vergleichen; die Ports oben galten am 2026-09-18 [gemessen, `T-L12.md` 0.2].
- **A bekommt Rolle A, B Rolle B.** Laufen beide als dieselbe Rolle, senden sie dieselben Kennungen: `rx_fremd` steigt, TEC steigt.
- **Beide Boards aus demselben Commit** und einzeln nacheinander flashen. Solange nur eines umgeflasht ist, laufen 1 Mbit/s und
  500 kbit/s gegeneinander: Fehlerrahmen, TEC und REC steigen, Bus-Off ist möglich. Danach beide zurücksetzen (`T-L12.md` 0.4).
- **Heimnetz statt Access Point:** `make -C firmware zugang` legt `src/zugang.h` aus der Vorlage an. Die Platzhalter
  ersetzen, dann neu bauen und flashen. `make bauen` nennt vor dem Bau, welche Variante entsteht.
- **Das Öffnen des Ports kann das Board neu starten.** Beim Mitlesen mit pyserial kam das vor [gemessen 2026-09-10,
  README „Prüfschritte“]. Den Kopf holt dann der Neustart; sonst die Reset-Taste drücken.

## 4 Inbetriebnahme

1. **Monitor öffnen und den Kopf lesen.** So sah ihn A am 2026-09-18, auf B wortgleich mit `Knoten B` [gemessen, `T-L12.md` 1.1]:

   ```text
   === Knoten A -- XIAO ESP32S3 mit MCP2518FD (CAN FD 1000/5000 kbit/s), LED an D0 (PWM), Taster an D1, Dashboard ueber WLAN ===
   CAN        MCP2518FD begin 0x00000000 ok, 1000000 bit/s, Daten 5000000 bit/s, RAM 2040 Byte, SPI D8/D9/D10 CS D3, INT D2 gepollt, Modus Normal, Format FD
   CAN        Bitzeit BRP 1; nominal 40 TQ (PS1 31, PS2 8, SJW 8, Abtastpunkt 80.0 %), Daten 8 TQ (PS1 6, PS2 1, SJW 1, Abtastpunkt 87.5 %), TDCO 6, exakt ja; Zeitstempel 1 us; FIFO TX 8, TEF 8, RX 18
   ```

   `knoten_a` meldet statt dessen `(CAN 500 kbit/s)` und `500000 bit/s Classic` ohne Zeile `Bitzeit` [erwartet, README].
2. **Anlauf:** `CAN Modus Normal, Format FD (nach 1 ms, Anlauf)` – der erste Tick leert den Controller einmal über den
   Configuration-Modus, damit kein Rahmen aus dem Start liegen bleibt [gemessen, `T-L12.md` 1.1].
3. **Partner:** Sobald beide laufen, meldet jeder `Partner lebt (Alive …)` [gemessen, `T-L12.md` 1.2].
4. **`c` auf beiden:** OPMOD 0 (`normal_fd`), Zustand `normal`, TEC 0, REC 0, `rx_fremd 0` und die Zeile
   `Format     FD, Daten 5000000 bit/s; Formatwechsel 0, rx_format 0; Mischbetrieb nein (erkannt 0-mal)` [gemessen, `T-L12.md` 1.3].
5. **`p` auf beiden:** Die Zeile `Diagnose   des Partners 70cf2a7 09181854: …` nennt die Bau-Kennung des **anderen** Boards.

**Allein am Bus** bekommt ein Knoten keine Bestätigung seiner Rahmen. Er meldet `CAN Zustand normal -> eingeschraenkt (TEC 128,
REC 0)` und nach 500 ms `Partner abwesend nach 500 ms ohne ersten Heartbeat` [gemessen 2026-09-16, `T-L08.md` Vorlauf]. Das ist
ein Befund, kein Fehler: Kommt der Partner dazu, folgen `Partner lebt`, nach rund 0,5 s wieder `normal` und nach rund 2 s TEC 0
[abgeleitet, README „Start und Partner“].

Den Kopf verpasst? `s` gibt Chip, WLAN, PWM und Pegel erneut aus, `c` den CAN-Teil. Die Gegenprobe zum Pull-up läuft nur beim
Start.

## 5 Bedienen

### 5.1 Taster und LED

- **Druck auf A** schaltet LED B um, mit der Quelle `CAN`; LED A bleibt, wie sie ist. Ebenso von B nach A.
- **Fällt der Partner aus**, meldet der Knoten nach 500 ms `Partner abwesend` und zählt einen Timeout. Die LED behält ihren
  Zustand [gemessen, `T-L11.md` §3].
- **Blinktest:** Jede ausdrückliche Schaltung bricht ihn ab – erst gilt der Zustand von vorher, dann die Schaltung.

### 5.2 Serielle Befehle

Ein Zeichen genügt, ohne Eingabetaste. `h` listet, was der jeweilige Build kennt.

| Zeichen | gibt es in | zeigt oder tut |
|---|---|---|
| `s` | allen | Status: Chip, WLAN, PWM, Pegelprobe an D0, Taster, Zähler |
| `l` | allen | LED umschalten, lokal |
| `b` | allen | LED dreimal blinken |
| `h` | allen | Hilfe |
| `t` | allen | Takt: Abweichung, `verfehlt`, Arbeit je Tick, Stack, Heap; in Knoten-Builds dazu die Zeile `CAN` |
| `c` | Knoten | CAN-Status: Modus, OPMOD, Zustand; rx, tx, Überläufe; TEC, REC, Bus-Off; Flut; FD-Builds dazu `Format` und `Stempel` |
| `p` | Knoten | Pings und RTT; L1; Partner mit Lage, Alter, Alive, verpasst, Timeouts; FD-Builds dazu `Diagnose` des Partners |
| `f` | Knoten | Flut-Test: 60 s lang 500 Heartbeats je Sekunde; `f` erneut bricht ab |
| `x` | Knoten | nächster Modus ohne Neustart: Normal → Schleife extern → Schleife intern → Normal |
| `d` | FD-Builds | Format Classic ↔ FD, ohne Neustart |
| `m` | FD-Builds | Mitschnitt: die letzten 64 Rahmen mit dem Zeitstempel des Controllers |
| `z` | FD-Builds | Sende-Zug: 8 Rahmen im aktuellen Format (Classic 8, FD 64 Byte), danach Abstände, Soll und Bitzeit |
| `k` | FD-Builds | Sende-Zug mit 8 Byte; im Format FD mit einem `z` davor die Bitzeit nominal und Daten getrennt |

**Jeder Modus- und Formatwechsel setzt Partner, Latenz und Zähler zurück.** Eine Messreihe beginnt danach neu.

In der **Schleife** (`x`) liest ein Knoten seine eigenen Rahmen als die des Partners; sein Taster schaltet dann die eigene LED über
CAN. Der andere Knoten verliert dabei seinen Partner: Auch in der Schleife extern quittiert der Knoten dessen Rahmen nicht
[gemessen, `T-L12.md` 5.7].

### 5.3 Dashboard

| Zugang | Adresse |
|---|---|
| ohne `src/zugang.h` (heute) | mit dem WLAN `AMR-KNOTEN-A` bzw. `AMR-KNOTEN-B` verbinden – offen, ohne Passwort –, dann `http://192.168.4.1/` |
| mit `src/zugang.h` | Heimnetz: `http://amr-knoten-a.local/`, `http://amr-knoten-b.local/` oder die IP aus der Zeile `WLAN` (`s`); ohne Verbindung nach 15 s Access Point |

Beide Dashboards zugleich gibt es mit zwei Geräten, je eines im WLAN eines Knotens, oder im Heimnetz. Im Access Point hat das
Gerät kein Internet; die Seite nimmt dann Systemschriften.

| Karte | zeigt |
|---|---|
| 01 LED an D0 | Zustand, Leuchtanteil, Tastgrad, letzte Quelle; Knopf „LED umschalten“, Blinktest, Regler Leuchtanteil |
| 02 PWM an D0 | Sollverlauf, Knöpfe für die Frequenz 1 oder 5 kHz; Pegelprobe am Pad |
| 03 Taster an D1 | Pad, entprellter Zustand, Betätigungen, Rohflanken |
| 04 Board & WLAN | Chip, Flash, PSRAM, MAC, WLAN, Heap, Takt der Tasks |
| 05 CAN · MCP2518FD | Modus, OPMOD, rx, tx, TEC, REC, Überläufe, Arbeit je Tick, Urteil, Flut; in FD-Builds der Umschalter „Classic \| FD“ |
| 06 Partner · Kreuz | Lage, Alter, Alive, verpasst, Timeouts, LED des Partners; L1 und RTT mit Urteil; in FD-Builds „Partner · Diagnose über CAN FD“ |

- **Karten 05 und 06** erscheinen nur in Knoten-Builds.
- **Urteil der Karte 06:** L1 p95 höchstens 5 ms, in der Schleife höchstens 3 ms.
- **Die Pegelprobe an D0** läuft im Sekundentakt nur, solange das Dashboard offen ist; sonst nur auf `s`.
- **Ohne Anmeldung:** Jeder im selben WLAN kann schalten, beim offenen Access Point (`AP_OFFEN_ERLAUBT`) jeder in Reichweite.

### 5.4 HTTP

Alle Routen stehen in der README unter „HTTP-API“. Für CAN kommt in FD-Builds eine dazu:

```bash
curl -d fd=0 http://192.168.4.1/api/can_format   # Classic
curl -d fd=1 http://192.168.4.1/api/can_format   # FD
```

Antwort 200 mit dem Zustand; 400 bei falschem Parameter; 409, solange ein Wechsel oder die Flut läuft; 503, wenn der Controller
nicht bereit ist oder nicht antwortet. `knoten_a`/`_b` antworten mit 404.

## 6 Classic und FD umschalten

Umschalten geht seriell mit `d`, im Dashboard mit dem Umschalter in Karte 05 oder per HTTP (5.4). **Jeder Knoten wechselt für sich,
der Partner folgt nicht.** Beide Knoten deshalb nacheinander umstellen.

1. `d` auf A → `CAN Modus Normal, Format Classic (nach 1 ms)` [gemessen, `T-L12.md` 5.1].
2. Dazwischen **Mischbetrieb:** B im Format FD meldet sofort
   `CAN Mischbetrieb Classic/FD -- der Partner sendet nicht FD (rx_format 1); Format an beiden Knoten gleich stellen (d)`, Karte 05
   von B zeigt ein rotes Urteil. A im Format Classic sieht nur `Partner abwesend` und steigenden REC [gemessen, `T-L12.md` 5.2, 5.3].
3. `d` auf B → beide im Format Classic, beide `Partner lebt`, TEC und REC fallen auf 0; der Formatwechsel setzt die Meldung
   zurück [gemessen, `T-L12.md` 5.4].
4. Zurück nach FD ebenso nacheinander. Wer zuerst wieder FD fährt, meldet Mischbetrieb, bis der andere folgt; dann
   `CAN Mischbetrieb beendet -- 500 ms kein Rahmen im falschen Format (…)` [gemessen, `T-L12.md` 5.6].

Warum nur der Knoten im Format FD meldet: Ein Controller im Format Classic zerstört FD-Rahmen mit einem Fehlerrahmen, einer im
Format FD nimmt Classic-Rahmen an [erwartet, Entwurf 3 §8; gemessen in `T-L12.md` §5].

- **Nebenwirkung beim Zurückwechseln:** Die Rahmen, die der wartende Knoten im Sende-FIFO hält, gehen danach dicht hintereinander
  hinaus. Das verfälscht die Zähler: `verpasst 254`, RTT bis 109 ms, ein verfehlter Tick [gemessen, `T-L12.md` B11]. Nach dem
  Umstellen beider Knoten die Messreihe neu beginnen, am saubersten mit einem Reset beider Boards [Einschätzung].
- **Classic im FD-Build ist nicht `knoten_a`:** 1 Mbit/s statt 500 kbit/s und kleinere FIFOs. Vergleiche mit Stufe 2b gehören auf
  `knoten_a`/`knoten_b` (Entwurf 3 §6.3).

## 7 Ausgaben lesen

### 7.1 Ein Tastendruck

Zeilen eines Drucks auf A, nur der Aufbau (README „Zwei Knoten“):

```text
A  [… s] Taster gedrueckt    #n      Rohflanken r  -> Partner-LED an (Zaehler z)
B  [… s] LED an (CAN, Zaehler z, intern … us)
B  [… s] Stempel Zaehler z: Empfang +… us, ledcWrite +… us; Empfangstick rx …, tx …, Schritt 5 bis +… us
A  [… s] Quittung Zaehler z: L1 … us, RTT … us, intern … us
A  [… s] Stempel Zaehler z: Druck +… us, Quittung +… us (Tick +…); Quittungstick rx …, tx …, Schritt 5 bis +… us
```

| Größe | bedeutet |
|---|---|
| `Rohflanken` | alle Flanken an D1 seit der letzten entprellten; 1 heißt sauber, mehr heißt geprellt |
| `intern` | Zeit auf B vom Empfang des Befehls bis zur Quittung |
| `RTT` | auf A vom Druck bis zur Quittung |
| `L1` | vom entprellten Druck auf A bis `ledcWrite` auf B, gerechnet als (RTT − intern)/2 + intern – mit zwei Uhren gibt es kein direktes Maß |
| `Stempel` | wo Druck, Empfang, `ledcWrite` und Quittung in ihrem 1-ms-Tick lagen und wie viele Ticks dazwischen vergingen |

L1 liegt in zwei Gipfeln im Raster der 1-ms-Ticks: im Format FD bei 601–834 µs und bei 1048–1241 µs, je nachdem, ob die Quittung
noch im ersten Tick hinausging [gemessen, `T-L12.md` 3.1, 3.2].

### 7.2 Die wichtigsten Felder in `c` und `p`

| Feld | gut ist | sonst |
|---|---|---|
| Zustand, TEC, REC | `normal`, 0, 0 | TEC 128 allein am Bus; steigende Zähler bei Wackelkontakt, falscher Bitrate oder Mischbetrieb |
| `Bus-Off` | nein | nur ein Reset holt den Knoten zurück (Abschnitt 9) |
| `rx_fremd` | 0 | beide Boards als dieselbe Rolle geflasht |
| `rx_ueberlauf`, `tx_voll` | 0 | Controller- oder Treiberpuffer voll – Knoten kommt nicht nach |
| `Partner` | `lebt` | `abwesend` nach 500 ms ohne Heartbeat |
| `verpasst` | 0 | Lücken im Alive des Heartbeats; springt nach einem Stau (Abschnitt 6) |
| `L1 … p95`, `ueber 10 ms` | ≤ 5000 µs, 0 | Grenze LNFA-01 |
| `RTT p95` | ≤ 5000 µs | Grenze LNFA-03 |
| `Diagnose des Partners` | Anzahl steigt je Sekunde um 1 | nur im Format FD; bis zur ersten `noch keine` |

Beispiel aus `p` auf A nach 100 Drücken im Format FD [gemessen, `T-L12.md` 3.1]:

```text
L1 Anzahl 100, letzte 1175 us, p95 1234 us, max 1234 us, ueber 10 ms 0; Quittungen fremd 0
```

### 7.3 Flut

`f` auf einem Knoten schickt 60 s lang 500 Heartbeats je Sekunde, jeden mit dem Flag `flut`. Die Bilanz zieht der **Empfänger**:

- Empfänger: `Flut des Partners beginnt`, am Ende `Flut des Partners Ende: empfangen …, Luecken … (Verlust … %)` und `… vollstaendig`.
- Sender: `Flut Ende: gesendet …, rx_ueberlauf … -- empfangen und Luecken zaehlt der Partner`.
- Erwartet sind 30 000 gesendet und empfangen, Lücken 0 – so gemessen in beiden Formaten (Abschnitt 8).
- Fluten beide Knoten zugleich, verfehlte B einen Tick [gemessen, `T-L10.md` B3].

### 7.4 Mitschnitt und Sende-Zug (FD-Builds)

Der MCP2518FD stempelt jeden Rahmen am Abtastpunkt des SOF mit seiner eigenen Uhr (1 µs): den Empfang im Empfangsobjekt, das
Senden in der Transmit Event FIFO samt fortlaufender Nummer (SEQ).

- **`m`** listet die letzten 64 Rahmen, älteste zuerst: Nr, Stempel, Abstand, rx/tx, Kennung, `Classic`/`FD+BRS`, Länge, SEQ. Die
  Nr zeigt, welche Zeilen der USB verloren hat. 64 Einträge reichen bei rund 120 Rahmen je Sekunde nur rund 0,5 s – `m` auf dem
  Empfänger also binnen 0,4 s nach einem `z` geben [abgeleitet, `T-L12.md` B3].
- **`z` und `k`** schicken 8 Rahmen ohne Lücke, Kennung 0x7AA von A bzw. 0x7AB von B, Füllmuster 0x55. Die Firmware vergleicht den
  mittleren Abstand der Sendestempel mit der Bitzahl eines Rahmens; aus `z` und `k` im Format FD trennt sie Daten- und
  Nominalbitzeit. Ein Zug kostet einen Tick: `ohne Warten` steigt um 1 je Zug [gemessen, `T-L12.md` 6.9].

Ausgabe von `z`, dann `k` auf A, Auszug [gemessen, `T-L12.md` 6.1, 6.2]:

```text
Zug #1 FD+BRS 64 Byte, Kennung 0x7AA: eingereiht 8, TEF 8; TBC bei Auftrag 44435115 us, erster SOF nach 599 us
Kette 8 (7 Abstaende): min 139, max 140 us, Mittel 139.142 us; SEQ-Luecken 0, fremd dazwischen 0
Bitzeit    aus #1 (64 Byte) und #2 (8 Byte): Daten 199.9 ns = 5.001 Mbit/s, nominal 1006.1 ns = 0.993 Mbit/s
```

| Zug | Soll [abgeleitet, Entwurf 3 §18.7] | gemessen auf dem Bus [`T-L12.md` §6] |
|---|---|---|
| Classic, 8 Byte, 1 Mbit/s | 111 µs = 111 Bit | 111,142 µs |
| FD mit BRS, 64 Byte | 139 µs = 29 Bit nominal + 550 Bit Daten | 139,142–139,285 µs |
| FD mit BRS, 8 Byte | 48,4 µs = 29 + 97 Bit | 48,571 µs |
| Trennung | Daten 200 ns, nominal 1000 ns | Daten 199,9–200,2 ns, nominal 1005–1006 ns |

Jeder Rahmen dauert auf dem Bus 0,14–0,29 µs länger als seine Bitzahl; in der Schleife intern, ohne Bus, stimmt er genau. Vermutlich
zieht der Sender im ACK-Feld auf die verspätete Flanke des Empfängers nach, der Überschuss fällt so auf die Nominalbits
[Einschätzung, `T-L12.md` B1]. **Grenze der Messung:** Stempeluhr und Bitzeit laufen vom selben 40-MHz-Quarz; eine Abweichung des
Quarzes zeigt nur ein Oszilloskop (T-L12 6.10, verschoben).

## 8 Kennwerte bis jetzt

Beide Formate auf demselben Aufbau: je rund 100 Drücke je Richtung, je 10 min Ruhe, Takt über 10 min mit offenen Dashboards.

| Größe | Grenze (Auftrag) | Classic 500 kbit/s, `04f3e51` | FD 1/5 Mbit/s, `70cf2a7` |
|---|---|---|---|
| L1 p95 A → B / B → A | ≤ 5 ms, keine über 10 ms (LNFA-01) | 1200 / 1200 µs, max 1206 / 1702 µs [`T-L09.md` §6] | 1234 / 1241 µs, max 1234 / 1241 µs [`T-L12.md` 3.1] |
| RTT p50 / p95 | p95 ≤ 5 ms (LNFA-03) | 2200 / 2300 µs, max 3410 bzw. 3146 µs [`T-L09.md` §6, `T-L12.md` 3.2] | 1300 / 2300 µs, max 2569 bzw. 2869 µs [`T-L12.md` 3.1] |
| Verlust in 10 min | 0 von 6000 (LNFA-04) | je +6040 empfangen, verpasst 0 [`T-L10.md` §6] | je +6030 empfangen, verpasst 0 [`T-L12.md` §7] |
| Flut 60 s von A, von B | ≤ 0,1 % Verlust, kein Bus-Off (LNFA-05) | je 30 000 gesendet und empfangen, Lücken 0 [`T-L10.md` §6] | ebenso, `rx_ueberlauf 0`, TEF ohne Überlauf [`T-L12.md` §7] |
| Takt 10 min | `verfehlt 0` (LNFA-06/07) | beide 0 [`T-L09.md` §6] | A 0, B 1 [`T-L12.md` 3.1, B10] |
| Classic im FD-Build (1 Mbit/s) | wie oben | – | L1 p95 1239 µs bei 21 Drücken, RTT p95 2300 µs [`T-L12.md` 5.5] |

Alle Werte [gemessen 2026-09-18]. Dass die RTT im Format FD im Median 900 µs kürzer war, liegt nur zum Teil am Format: Mehr
Quittungen fielen in den ersten Tick, und derselbe Build zeigte in einem früheren Lauf p50 2200 µs [Einschätzung, `T-L12.md` 3.2].

## 9 Einschränkungen

- **Bus-Off:** Nach einem Bus-Off bleibt der MCP2518FD im Configuration-Modus, die Firmware holt ihn nicht zurück. Taster wirken
  dann nicht mehr; nur ein Reset hilft [gemessen, `T-L11.md` B1]. Auslöser war vermutlich ein kurzer Schluss beim Messen an
  CANH/CANL [Einschätzung].
- **Rückkehr des Partners:** Kommt ein Knoten aus der Schleife, aus dem Mischbetrieb oder nach einer Unterbrechung des Busses zurück,
  schickt der andere seine gestauten Rahmen als Stoß. Folgen: ein Befehl kann doppelt wirken, ein Neustart des Partners wird
  gezählt, obwohl keiner war, `verpasst` und die RTT springen, ein Tick wird verfehlt [gemessen, `T-L11.md` B2, `T-L12.md` B6, B9,
  B11]. Im Betrieb in einem Format ohne Unterbrechung tritt das nicht auf.
- **Takt im Format FD knapp:** Einzelne Ticks arbeiten über 1 ms, B verfehlte in 10 min einen [gemessen, `T-L12.md` B8, B10].
  Im Format FD kommen je Tick das Leeren der TEF und die 64-Byte-Diagnose dazu; die Reserve schrumpft um rund 100–200 µs
  [Einschätzung, `T-L12.md` B10].
- **USB verliert Bytes**, auch ganze Blöcke von 64 Byte [gemessen, `T-L08a.md` B1, `T-L12.md` B5]. Zeilen können fehlen oder
  verstümmelt sein; maßgeblich sind die Zähler in `c`, `p` und `t`, nicht das Zählen von Zeilen. Die Protokolle senden `t` deshalb
  an jeder festen Stelle zweimal (`T-L09.md`, nach T-L07 G2).
- **Heap:** Die Niedrigmarke fällt beim Laden der Dashboards um rund 20 kB und bleibt dann stehen – kein Leck, soweit bisher
  beobachtet [gemessen und Einschätzung, `T-L12.md` B7].
- **Dashboard ohne Schutz:** keine Anmeldung, nur HTTP; kein Passwort, wenn der Access Point mit `AP_OFFEN_ERLAUBT` offen gebaut ist.
- **Nicht gemessen:** die Bitbreite mit dem Oszilloskop (T-L12 6.10), die Zeit vom Druck bis zum Leuchten der LED (LNFA-02, T-L09 §5
  ausgelassen), die Route `/api/can_format` per `curl` (T-L12 5.8).

## 10 Fehlersuche

| Symptom | wahrscheinliche Ursache | Abhilfe |
|---|---|---|
| Kopf `CAN        FEHLER begin 0x…` mit Namen der Bits | Modul ohne 5 V, SPI-Leitung lose, Quarz | 5 V am Modul, D8/D9/D10/D3 prüfen, dann Reset |
| Board startet mit gestecktem Modul nicht | INT an D2 = Strapping-Pin | INT probeweise lösen [Einschätzung] |
| `Pull-up D1 FEHLT? …` | 10 kΩ an D1 fehlt oder Taster beim Start gedrückt | Widerstand prüfen, Reset ohne Druck |
| `Partner abwesend`, TEC 128 | Partner aus, Bus offen, JP1 offen, Partner in anderem Format oder mit anderer Bitrate | Bus und 60 Ω prüfen; `c` auf beiden: Format und Build gleich? |
| B meldet Mischbetrieb | Formate verschieden | `d` auf dem Knoten im Format Classic |
| `rx_fremd` und TEC steigen | beide Boards mit derselben Rolle | `make ports`, richtige Umgebung auf jedes Board |
| Druck ohne Wirkung, `c` zeigt `Bus-Off ja` | Bus-Off | Reset des Knotens (Reset-Taste) |
| `verpasst` springt, RTT über 100 ms | Stau nach Rückkehr des Partners | Messreihe neu beginnen, Reset beider Knoten |
| Dashboard lädt nicht | falsches WLAN, `.local` löst nicht auf, Antenne fehlt | im AP `http://192.168.4.1/`, im Heimnetz die IP aus `s`; Antenne am U.FL-Anschluss |
| Zeilen fehlen oder sind verstümmelt | USB verliert Bytes | Zähler lesen, Befehl wiederholen |
| Kopf nicht gesehen | Monitor zu spät geöffnet | `s`, `c`; oder Reset-Taste |

## 11 Weiterlesen

| Frage | Datei |
|---|---|
| alles in voller Länge, Messgeschichte | `../README.md` |
| wie die Firmware gebaut ist | `entwicklerdoku.md` |
| Kennungen, Signale, Zyklen, Buslast | `entwurf/signalkatalog.md` |
| Entscheidungen zu CAN FD, Zeitstempel, Sollwerte | `entwurf/stufe-3.md` |
| Messungen mit Classic zu zweit | `messungen/T-L08.md` bis `T-L11.md` |
| Messungen mit CAN FD | `messungen/T-L12.md` |
| Grundlagen CAN und CAN FD | `CAN_CAN-FD_Ueberblick.md`, `CAN-Lern-und-Diagnosepruefstand.md` (Plan vom 10.09.2026, Botschaften dort überholt: es gilt `lab_can.dbc`) |
