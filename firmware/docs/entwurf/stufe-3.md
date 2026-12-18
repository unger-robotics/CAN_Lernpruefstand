# Entwurf Stufe 3 – CAN FD, Classic und FD zur Laufzeit wählbar

Stand 2026-09-18 · HP3: gebaut (17), nicht geflasht, T-L12 nicht gemessen; Umbau auf 1/5 Mbit/s mit Zeitstempeln des
Controllers entworfen (2.5–2.7, 18) · freigegeben mit dem Plan am 2026-09-16, der Umbau am 2026-09-18. Auftrag: `docs/plan/auftrag-lab-can.md` v1.1.
Baut auf `docs/entwurf/stufe-2a.md` und `docs/entwurf/stufe-2b.md` auf; dort ändern sich nur Nachträge (13).

Kennzeichnung wie in der README: `[gemessen]`, `[erwartet]`, `[abgeleitet]`, dazu `[Einschätzung]`. Budgets und Grenzen
ohne Kennzeichnung sind Vorgaben dieses Entwurfs.

Belege wie in 2a: ACAN2517FD `Datei:Zeile` im Tag `2.1.16`, gelesen unter `.pio/libdeps/knoten_a/ACAN2517FD/src/`.

---

## 1 Ausgangslage

1. **Firmware** (`613c2e3`, Code wie `04f3e51`): Stufe 2b ist gebaut; beide Boards tragen `04f3e51`. T-L08 bis T-L11 sind
   nicht gemessen. **Stufe 3 wird gebaut, nicht geflasht** – die Messungen zu 2b brauchen den Stand auf den Boards (Auftrag §9:
   „HP2b (Bau) → HP3 (Bau)“).
2. **Gemessen vor dem Bau** [gemessen 2026-09-16 auf `613c2e3`]: `knoten_a` Flash 891 481, RAM 68 824 Byte; Unity 113/113,
   node 18/18, `can_dbc_check` 10/10; `test_zwei_knoten` wie 2b §16.3.
3. **Was fehlt für HP3:**
   - `CanFrame` trägt 8 Byte (`hal/can_frame.h`), der Adapter sendet fest `CAN_DATA` und gibt jeden Rahmen ohne Classic-Daten
     als Kennung `UINT32_MAX` weiter (`hal/can_mcp2518fd.cpp:102, :118`).
   - `Art` kennt keine Diagnose; 0x140/0x141 gelten als unbekannt (`test_can_signale`).
   - `betrieb_opmod(modus, fd)` nimmt das Format schon als Parameter; `app/can_knoten.cpp` reicht dort `KNOTEN_FD` herein.
   - `can.bitrate_daten` steht im JSON fest auf 0 (`net/zustand_json.cpp:129`).
   - Karte 05 ist reine Anzeige; die HTTP-API hat keine CAN-Route (`net/http_api.cpp:309–317`).
4. **Zeilen** (LNFA-10): `app/can_knoten.cpp` 475, `can/signale.cpp` 353, `net/http_api.cpp` 351, `test_can_signale` 464.

### 1.1 Befunde am Treiber

| Befund | Beleg | Folge |
|---|---|---|
| Ein FIFO-Objekt belegt 8 Byte Kopf plus Nutzlast: `PAYLOAD_8` 16, `PAYLOAD_64` 72 Byte | `ACAN2517FDSettings.cpp:295–298` | – |
| `begin()` prüft den Controller-RAM gegen 2048 Byte | `ACAN2517FD.cpp:261–264` | TX 16 und RX 32 mit 64 Byte wären 3456 Byte: Bit 0x1000 |
| Die Bitzeit entsteht im Konstruktor: Daten-TQ von 4 bis 48, BRP = SYSCLK / Datenrate / TQ, gewählt wird der letzte Fehler 0; Abtastpunkt 80 %; TDCO = BRP · PS1 über 1 Mbit/s | `ACAN2517FDSettings.cpp:54–128` | 6.1 |
| ISO-CRC ist Vorgabe; `begin()` schreibt es nach CiCON, TDCO nach CiTDC mit automatischer Kompensation | `ACAN2517FDSettings.h:144`, `ACAN2517FD.cpp:385–397` | – |
| `type` des Rahmens setzt FDF und BRS; `CAN_DATA` sendet Classic | `ACAN2517FD.cpp:665–677` | Format je Rahmen, nicht je Controller |
| Senden schreibt 10 + 4·⌈len/4⌉ Byte über SPI; der Empfang liest immer 74 Byte | `ACAN2517FD.cpp:680–695`, `:954–991` | 64 Byte kosten beim Senden 56 Byte mehr, der Empfang nichts |
| `isValid()`: Classic höchstens 8 Byte, FD 0–8, 12, 16, 20, 24, 32, 48, 64 | `ACAN2517FD_CANFDMessage.h:112–122` | – |
| `begin()` legt Treiberpuffer mit `new` an und startet die Handler-Task; `end()` gibt beides wieder frei | `ACAN2517FD.cpp:366–367, :505, :528–567`; `ACAN2517FD_ACANFDBuffer.h:62–63` | kein zweites `begin()` nach `setup()` (LNFA-08) |

## 2 Entscheidungen

### 2.1 Alle Rahmen als FD mit BRS (Entscheidung Jan, 2026-09-16)

Im Format FD gehen **alle** Nachrichten als CAN FD mit Bitratenumschaltung: 500 kbit/s nominal, 2 Mbit/s in der Datenphase.
Die Layouts bleiben, 0x080–0x131 behalten 8 Byte, 0x140/0x141 tragen 64.

- **Grund:** Nur so misst T-L12 etwas anderes als T-L09 – die Datenphase liegt auf dem Latenzpfad (6.2).
- **Verworfen:** nur die Diagnose als FD (Wortlaut Auftrag §6). L1 und RTT blieben wie in Classic.
- **Folge:** Mischbetrieb erkennt eindeutig nur der Knoten im Format FD (8).

### 2.2 Classic und FD zur Laufzeit wählbar (Entscheidung Jan, 2026-09-16)

In `knoten_a_fd` und `knoten_b_fd` wählt ein serieller Befehl oder ein Schalter in Karte 05 zwischen Classic und FD, ohne
Neustart. `knoten_a` und `knoten_b` bleiben reine Classic-Builds – mit ihnen wird 2b gemessen.

- **Wie:** `begin()` einmal in `setup()` mit FD-Bitzeit und 64-Byte-FIFOs. Danach wechselt nur die Betriebsart: über
  Configuration nach OPMOD 6 (Normal CAN 2.0) oder OPMOD 0 (Normal CAN FD) – derselbe Automat wie `x` (2a §5.4).
- **Warum nicht `end()` und `begin()`:** Beide legen Speicher an oder geben ihn frei (1.1). Nach `setup()` soll kein Heap-Bedarf
  mehr entstehen (LNFA-08).
- **Annahmen** [Einschätzung, Datenblatt DS20005688B nicht nachgeschlagen; T-L12 §5 prüft]:
  - OPMOD 6 sendet und empfängt Classic mit der nominalen Bitzeit; die Register der Datenphase bleiben ohne Wirkung.
  - Die Schleifen OPMOD 5 und 2 tragen beide Formate.
- **Verworfen:**
  - Format nur beim Bauen (eigene Umgebung je Format): jeder Wechsel kostet einen Flash, T-L12 §5 bräuchte vier Flashes.
  - Laufzeitwahl auch in `knoten_a/_b`: deren FIFOs änderten sich (6.3), der Stand von 2b gälte nicht mehr.

### 2.3 Jeder Knoten wechselt für sich (Entscheidung Jan, 2026-09-16)

Kein neues Protokoll. Solange nur einer gewechselt hat, meldet der Knoten im Format FD Mischbetrieb (8). Verworfen: Wechsel
beider über eine Anforderung auf dem Bus – der Partner empfängt nach dem Wechsel womöglich nichts mehr, es bräuchte ein
Handshake mit Rückfall.

### 2.4 Bau-Kennung: Commit und Bauzeit (Entscheidung Jan, 2026-09-16)

16 ASCII-Zeichen, etwa `04f3e51+09162211`:
- **Zeichen 1–7:** Kurzhash von `HEAD` (`git rev-parse --short=7`);
- **Zeichen 8:** `+`, wenn unter `Code/esp32s3` nicht committete Änderungen an versionierten Dateien liegen, sonst Leerzeichen;
- **Zeichen 9–16:** Bauzeit MMTThhmm des Rechners.

`tools/pio_vorbau.py` schreibt `src/konfig/bau_kennung.h` (gitignoriert), nur bei geänderten Bytes. `src/konfig/bau.cpp` bindet
sie über `__has_include` ein; ohne git trägt die Kennung `kein git` und die Bauzeit, ohne Datei `unbekannt` (17). Nur `bau.cpp`
übersetzt deshalb neu, wenn sich die Minute ändert.

### 2.5 1 Mbit/s nominal, 5 Mbit/s Daten – nur in `*_fd` (Entscheidung Jan, 2026-09-18)

Vor T-L12 wechseln die FD-fähigen Builds die Bitzeit:

- **Classic:** CAN 2.0 mit 1 Mbit/s und bis 8 Byte (OPMOD 6).
- **FD:** CAN FD mit Bitratenumschaltung, 1 Mbit/s nominal und 5 Mbit/s in der Datenphase (`x5`), bis 64 Byte (OPMOD 0).

`knoten_a` und `knoten_b` bleiben bei 500 kbit/s Classic. Mit ihnen ist G-L2b gemessen (`04f3e51`), ein Neubau soll
denselben Code ergeben (18.10).

- **Grund:** Beide Formate laufen an der Grenze, die Controller und Transceiver nennen: CAN 2.0 bis 1 Mbit/s, ATA6561 bis 5 Mbit/s
  (`docs/PWM_LED_CAN_Lernnotiz_v3.md:668`).
- **Verworfen:**
  - 1 Mbit/s auch in `knoten_a/_b`: Der gemessene Stand von 2b gälte für einen Neubau nicht mehr.
  - `x4` (4 Mbit/s): Jan will 5 Mbit/s. `x4` bleibt aber der erste Rückfall (R3).

### 2.6 Zeitstempel vom Controller (Entscheidung Jan, 2026-09-18)

Ein Nachrichtenpuffer führt jeden Rahmen mit dem Zeitstempel des MCP2518FD, nicht mit `micros()`:

- **Zeitbasis:** Time Base Counter (TBC) mit 1 µs.
- **Empfang:** Stempel im RX-Objekt (RXTSEN).
- **Senden:** Stempel über die Transmit Event FIFO (TEF).

- **Grund:** `micros()` nach dem SPI-Stapel (`app/can_knoten.cpp:359`) enthält Tick- und SPI-Latenz. Der Stempel des Controllers
  liegt am Abtastpunkt des SOF. An den Abständen eines Sende-Zugs lässt sich die Bitzeit nachrechnen (18.7).
- **Folge:** ACAN2517FD 2.1.16 kann das nicht (18.1). Die FD-Builds binden eine gepatchte Kopie ein, `knoten_a/_b` weiter die
  Registry-Fassung (18.4).
- **Verworfen:** Ringpuffer mit `micros()`. Ohne Eingriff in den Treiber, aber eine Datenphase von 200 ns wäre darin nicht zu sehen.

### 2.7 Ausgabe nur seriell (Entscheidung Jan, 2026-09-18)

Mitschnitt und Sende-Zug sind nur seriell zu sehen: `m`, `z`, `k` (18.6), dazu die Zeilen `Bitzeit` im Kopf und `Stempel` in `c`.
JSON, HTTP und Dashboard bleiben, wie sie sind. Karte 05 bildet ihre Beschriftung ohnehin aus `can.bitrate` und `can.bitrate_daten`
(`web/src/js/karten/can.js:21–23`).

## 3 Schnitt

| Datei | Inhalt | hostfähig |
|---|---|---|
| `platformio.ini`, `Makefile` | Umgebungen `knoten_a_fd`, `knoten_b_fd`; `STUFE` je Umgebung (4) | – |
| `src/konfig/knoten.h` | `CAN_START_FD`, Prüfungen (4) | ja |
| `src/konfig/parameter.h` | `CAN_FD_DATENFAKTOR`, `CAN_FD_TX_FIFO`, `CAN_FD_RX_FIFO` | ja |
| `src/konfig/bau.{h,cpp}`, `tools/pio_vorbau.py`, `.gitignore` | Bau-Kennung (2.4) | nein |
| `src/hal/can_frame.h` | `CanFrame{id, laenge, fd, daten[64]}` | ja |
| `src/hal/can_mcp2518fd.cpp` | Einstellungen FD-fähig (6.3), `type` aus `fd`, Empfang bis 64 Byte, `can_hal_datenbitrate()` | nein |
| `src/can/betrieb.*` | Format im Moduswechsel, `wechsel_format` (7) | ja |
| `src/can/signale.*` | `Art::diagnose`, `SigDiagnose`, Kennung ↔ zwei `uint64`, `Einordnung::format`, Format als Parameter | ja |
| `src/can/zyklus.*` | `Slot::diagnose_fd`, `Zyklus.fd` (9) | ja |
| `src/app/knoten_signale.*` | `knoten_diagnose()` aus Zustand und Postfach | ja |
| `src/app/kreuz.*` | Diagnose des Partners (`kreuz_diagnose`) | ja |
| `src/app/mischbetrieb.*` | Erkennung und Übergänge (8) | ja |
| `src/app/zustand.*` | `BefehlTyp::can_format`, Postfach `DiagPost` (5.2) | Strukturen ja |
| `src/app/can_knoten.cpp` | Format statt `KNOTEN_FD`, Diagnose senden und empfangen, Mischbetrieb | nein |
| `src/app/can_wechsel.{h,cpp}`, `src/app/can_intern.h` | Befehl und Automat von `x` und `d`; der gemeinsame Stand beider Dateien (Zyklus, Verteilungen, Log-Helfer) – `can_knoten.cpp` hatte nach dem Formatwechsel 490 Zeilen (17) | nein |
| `src/net/http_api.cpp`, `src/main.cpp` | `POST /api/can_format`; Postfach je Sekunde; Kopf | nein |
| `src/cli/seriell_can.cpp`, `src/log/log.cpp`, `src/net/zustand_json.cpp` | Ausgabe (10) | JSON ja |
| `web/src/index.html`, `web/src/js/karten/can.js`, `partner.js` | Umschalter, Format, Diagnose des Partners | – |
| `src/can/lab_can.dbc`, `tools/can_modell.py`, `tools/can_signalkatalog.py`, `tools/can_dbc_check.py` | Kommentar, FD-Buslast (6.2) | – |
| `test/test_can_fd`, `test/test_mischbetrieb` neu; `test_can_betrieb`, `test_can_signale`, `test_zyklus`, `test_zwei_knoten`, `test_knoten_signale`, `test_kreuz`, `test_zustand_json`, `web/test` | 11 | ja |

Der Plan nannte ein Modul `app/knoten_diagnose`. Die Diagnose des Knotens passt zu den übrigen Signalen in
`app/knoten_signale`, die des Partners zu `Partner` in `app/kreuz`; eigenständig bleibt nur der Mischbetrieb.

## 4 Umgebungen

| env | `build_flags` | Zweck |
|---|---|---|
| `knoten_a`, `knoten_b` | `-DSTUFE=2 -DKNOTEN_ID=1/2 -DCAN_AKTIV=1` | Classic, wie 2b |
| `knoten_a_fd`, `knoten_b_fd` | `-DSTUFE=3 -DKNOTEN_ID=1/2 -DCAN_AKTIV=1 -DCAN_FD=1` | FD-fähig, Start in FD |

- **`STUFE` je Umgebung:** `[knoten]` setzte bisher `-DSTUFE=2`. Ein zweites `-DSTUFE=3` wäre eine Neudefinition auf der
  Kommandozeile; `STUFE` steht deshalb nur noch in den Umgebungen.
- **`CAN_FD`** heißt jetzt „FD-fähig“ (Einstellungen, Befehl, Route). Das aktuelle Format steht zur Laufzeit in
  `z.can.wechsel.fd`.
- **`CAN_START_FD`** (Vorgabe `CAN_FD`): Startformat, wie `CAN_START_SCHLEIFE` ein Schalter ohne Umgebung.
- **Prüfungen** in `knoten.h`: `CAN_FD` verlangt `CAN_AKTIV` und `STUFE` 3; `STUFE` 3 verlangt `CAN_FD`; `CAN_START_FD` höchstens
  `CAN_FD`.
- **Heartbeat:** `stufe` = 3 in den FD-fähigen Builds, `fd` = aktuelles Format.

## 5 Diagnose `X_DIAGNOSE`

### 5.1 Inhalt

| Signal | Quelle | Sättigung |
|---|---|---|
| `heap_frei`, `heap_min` | `ESP.getFreeHeap()`, `ESP.getMinFreeHeap()` über das Postfach (5.2) | – |
| `tick_max_us` | `z.lauf.tick_max_us` (seit Start) | – |
| `http_max_us` | `http_laengste_us()` über das Postfach | – |
| `rtt_p50_us`, `rtt_p95_us` | `z.latenz` | 16 Bit |
| `rtt_max_us` | `z.kreuz.rtt_max_us` | 16 Bit |
| `bau_kennung_1`, `_2` | Bau-Kennung (2.4): Zeichen 1–8 und 9–16, je little endian | – |

Gesendet wird sie nur im Format FD, in 64 Byte; die Signale belegen 304 Bit, der Rest ist 0.

### 5.2 Postfach `DiagPost`

Heap und HTTP-Maximum kennt nur `task_http`. Den Quelltext von `heap_caps_get_free_size` gibt es im installierten Kern nicht
(nur Bibliotheken); ob er sperrt, ist nicht belegt. Deshalb:
- `task_http` legt je Sekunde `DiagPost{heap_frei, heap_min, http_max_us}` mit `xQueueOverwrite` in eine Queue der Länge 1 –
  dasselbe Muster wie `pegel_auftrag_senden` (`app/zustand.cpp:127–130`).
- `task_anwendung` holt sie mit `xQueueReceive(…, 0)` vor dem Packen der Diagnose und behält den letzten Stand.

### 5.3 Empfang

`Partner` bekommt `diagnose`, `diagnose_ms` und `diagnosen` (Anzahl). `kreuz_modus_neu` setzt sie zurück wie den Rest des
Partners. JSON `partner.diagnose` ist `null`, solange keine ankam.

## 6 Bus und Controller

### 6.1 Bitzeit [abgeleitet aus `ACAN2517FDSettings.cpp:54–128`]

**Seit 2026-09-18 gilt 18.2** (1 Mbit/s, `x5`). Der Abschnitt beschreibt den Bau vom 2026-09-16.

Mit SYSCLK 40 MHz, 500 kbit/s und `x4`, also 2 Mbit/s Datenrate:
- **Datenphase:** Für TQ 4, 5, 10 und 20 ist der Fehler 0; ab TQ 21 ist BRP 0 und die Schleife endet. Gewählt wird TQ 20, BRP 1.
  PS2 = 20/5 = 4, PS1 = 20 − 4 − 1 = 15; Abtastpunkt (1 + 15)/20 = 80 %; SJW 4.
- **Nominal:** 80 TQ, PS2 16, PS1 63; Abtastpunkt 80 %; 40 MHz / 1 / 80 = 500 000 bit/s.
- **TDCO:** 2 Mbit/s liegt über 1 Mbit/s, also BRP · PS1 = 15, dazu automatische Kompensation.
- **Folge:** keine Abweichung von der Wunschrate; `begin()` meldet weder 0x4 noch eine inkonsistente Bitzeit [erwartet;
  T-L12 §1 liest `begin`].

### 6.2 Rahmenlänge und Buslast

**Seit 2026-09-18** mit 1/5 Mbit/s (18.7, `can_dbc_check` Schritt 10): Ein Katalog-Rahmen mit 8 Byte belegt im Format FD
höchstens 34 · 1 µs + 113 · 0,2 µs = 56,6 µs, einer mit 64 Byte 169,6 µs; im Format Classic eines FD-Builds 135 µs. Buslast
zwei Knoten 0,72 %, Flut eines Knotens 3,55 %; Classic im FD-Build 1,6 und 8,4 %. Die Zahlen unten gelten 500 kbit/s und 2 Mbit/s.

**Classic** wie 2a §6.2: höchstens 47 + 8n + ⌊(33 + 8n)/4⌋ Bit (Davis u. a., Real-Time Systems 35, 2007); bei n = 8 sind das 135
Bit, bei 500 kbit/s 270 µs.

**FD mit BRS**, 11-Bit-Kennung, obere Schranke [Einschätzung: Feldbreiten nach ISO 11898-1:2015 aus dem Gedächtnis, nicht am
Normtext geprüft]:

| Teil | Bit | Rate |
|---|---|---|
| SOF, Kennung 11, RRS, IDE, FDF, res, BRS | 17 | nominal |
| CRC-Begrenzer, ACK 2, EOF 7, Pause 3 | 13 | nominal |
| ESI, DLC 4, Daten 8n | 5 + 8n | Daten |
| Stuff-Count 4, CRC 17 (n ≤ 16) oder 21, feste Stopfbits 6 oder 7 | 27 oder 32 | Daten |
| dynamische Stopfbits von SOF bis Ende der Daten, höchstens ⌊(22 + 8n − 1)/4⌋ | – | 4 davon nominal, Rest Daten |

| n | nominal | Daten | Dauer | Classic |
|---|---|---|---|---|
| 8 | 34 Bit · 2 µs = 68 µs | 113 Bit · 0,5 µs = 56,5 µs | **124,5 µs** | 270 µs |
| 64 | 34 Bit · 2 µs = 68 µs | 678 Bit · 0,5 µs = 339 µs | **407 µs** | – |

- **Buslast** [abgeleitet]: Anteil der Zeit, die der Bus belegt ist. Zwei Knoten normal: 122 Rahmen mit 8 Byte und 2 Diagnosen
  je Sekunde, also 122 · 124,5 µs + 2 · 407 µs ≈ 16,0 ms je s = 1,6 % (Classic 3,3 %). Mit Flut eines Knotens ≈ 7,8 % (Classic
  16,8 %). `tools/can_modell.py` rechnet dasselbe aus der DBC, `can_dbc_check` Schritt 10 verlangt dieselben Grenzen wie für
  Classic.
- **L1 und RTT** [abgeleitet, grob]: Ein 8-Byte-Rahmen belegt den Bus rund 145 µs kürzer. L1 enthält einen Rahmen, die RTT zwei:
  erwartet ist die RTT um bis zu rund 0,3 ms kürzer als in T-L09. Die Ticks rastern in 1 ms (2b §4); ob der Gewinn in p50 sichtbar
  wird, hängt von der Phase der Takte ab [Einschätzung].
- **SPI:** Nur die Diagnose schreibt mehr, 74 statt 18 Byte, einmal je Sekunde; bei 16 MHz rund 30 µs mehr [abgeleitet: 56 Byte ·
  8 Bit / 16 MHz ≈ 28 µs, ohne Übertragungspausen].

### 6.3 FIFOs

**Seit 2026-09-18** tragen die FD-fähigen Builds dazu eine TEF und Zeitstempel: TX 8, TEF 8, RX 18, zusammen 2040 Byte (18.3).

| Build | TX-FIFO | RX-FIFO | Nutzlast | RAM |
|---|---|---|---|---|
| Classic (`knoten_a/_b`) | 16 | 32 | 8 Byte | 16 · 16 + 32 · 16 = 768 Byte |
| FD-fähig (`*_fd`), beide Formate | 8 | 20 | 64 Byte | 8 · 72 + 20 · 72 = 2016 Byte ≤ 2048 |

- **RX 20 statt 32:** Gepollt wird jede Millisekunde, höchstens 32 Rahmen je Tick. Mit Flut beider kommen rund 1,1 Rahmen je ms an
  (2b §4). Der FIFO läuft erst über, wenn `task_anwendung` rund 18 ms ausfällt; bei 32 wären es rund 29 ms [abgeleitet]. Den Anlauf
  leert seit 2b §16.2 der Wechsel über Configuration.
- **TX 8 statt 16:** Ein Tick sendet höchstens zwei Rahmen samt Rang 1 und 2; dahinter liegt der Treiberpuffer mit 16.
- **Folge:** Classic in einem `*_fd`-Build ist nicht derselbe Aufbau wie `knoten_a` – es vergleicht Formate im selben Build,
  nicht mit 2b.

## 7 Formatwechsel

### 7.1 Automat (`can/betrieb`)

`ModusWechsel` bekommt `fd` (aktuell), `ziel_fd` und `format_wechsel` (gelungene Formatwechsel).

| Befehl | Bedingung | Aktion |
|---|---|---|
| `x` (`wechsel_befehl`) | wie bisher | Ziel = nächster Modus, `ziel_fd` = `fd` |
| `can_format` (`wechsel_format`) | Wechsel läuft → `abgelehnt_laeuft`; nicht bereit → `abgelehnt_nicht_bereit`; nicht FD-fähig → `abgelehnt_nicht_bereit`; Flut oder Nachlauf → `abgelehnt_laeuft`; Ziel = aktuelles Format → `fertig_ok` ohne Wechsel | `konfig_anfordern`, Ziel = aktueller Modus, `ziel_fd` = gewünscht |
| Anlauf im ersten Tick | wie 2b §16.2 | Ziel = Modus und Format |

- **`wechsel_tick(w, opmod, jetzt_ms)`** wartet in `ziel_warten` auf `betrieb_opmod(ziel, ziel_fd)`; der Parameter `fd` entfällt,
  das Format steht im Automaten. `fertig_ok` setzt `modus` und `fd`; `wechsel`
  zählt nur ohne Anlauf, und nur, wenn sich der Modus ändert; `format_wechsel` zählt, wenn sich das Format ändert.
- **`fertig_zeit`** stellt Ziel **und** `ziel_fd` zurück; der Aufrufer fordert `betrieb_opmod(modus, fd)` erneut an.
- **Schleife:** In Schleife extern und intern ist das OPMOD beider Formate gleich (5 bzw. 2). Der Wechsel geht trotzdem über
  Configuration – das leert die FIFOs und setzt die Statistik zurück wie jeder Wechsel.
- **Zeitlimit:** `MODUS_PHASE_MS` je Phase wie bisher.

### 7.2 Knoten (`app/can_knoten`)

- Das Format ist `z.can.wechsel.fd`, nicht mehr `KNOTEN_FD`: `senden()` setzt `frame.fd`, der Heartbeat `fd`, `signale_einordnen`
  bekommt das Format, `zyklus.fd` folgt `fertig_ok`.
- `fertig_ok` setzt Partner, Latenz und Zähler zurück wie bei `x`; dazu den Mischbetrieb (8). Der Log-Satz `can_modus` trägt in
  `d` das Format.

### 7.3 Bedienung

- **Seriell `d`** (Datenphase): Classic ↔ FD, `wert` 2 = umschalten. Nur in FD-fähigen Builds; sonst `unbekannt: 'd'` wie heute
  – Hilfe und Verhalten von `knoten_a` bleiben wortgleich.
  - Ablehnung: `CAN Formatwechsel abgelehnt -- ein Wechsel oder die Flut laeuft` bzw. `-- begin() ist gescheitert`.
  - Erfolg und Zeitlimit meldet die Anwendung (`can_modus`, `can_modus_fehler`).
- **HTTP `POST /api/can_format`** mit `fd=0` oder `fd=1`, nur in FD-fähigen Builds registriert, sonst 404 über `web_unbekannt`:

  | Ergebnis | Antwort |
  |---|---|
  | ok | 200 mit dem Zustand |
  | Parameter fehlt oder nicht 0/1 | 400 |
  | `laeuft_schon` | 409 „Moduswechsel oder Flut laeuft“ |
  | `nicht_bereit` | 503 „CAN nicht bereit“ |
  | `zeit` | 503 „Controller antwortet nicht“ – wie `zeit` bei `/api/pegel` |

  Die Quittung kommt erst nach dem Wechsel: `MODUS_QUITTUNG_MS` wie bei `x`.
- **Karte 05:** Umschalter „Classic | FD“ im Muster der PWM-Stufen (`web/src/js/karten/pwm.js:26`), nur bei `can.fd_faehig`;
  das aktive Format markiert, während `can.wechsel` gesperrt.

## 8 Mischbetrieb

**Physik** [erwartet]:
- Ein Controller in OPMOD 6 kennt keine FD-Rahmen: Er zerstört sie mit einem Fehlerrahmen, sein REC steigt.
- Ein Controller in OPMOD 0 nimmt Classic-Rahmen an.
- Der FD-Sender sieht Fehlerrahmen; mit `ThreeAttempts` gibt er je Rahmen nach drei Versuchen auf, sein TEC steigt.

**Erkennung** (`app/mischbetrieb`, hostfähig):
- **Beginn:** Im Format FD kommt ein Rahmen einer Partner-Kennung als Classic an (`Einordnung::format`), oder ein Heartbeat des
  Partners trägt `fd` ≠ eigenes Format.
- **Ende:** `PARTNER_TIMEOUT_MS` ohne beides.
- **Zurücksetzen:** bei jedem Formatwechsel.
- **Ausgabe:** je Übergang ein Log-Satz `can_mischbetrieb`; Zähler `rx_format` (alle Rahmen im falschen Format).

Rahmen im falschen Format werden nicht verarbeitet: Der Kreuz-Automat soll nicht halb laufen.

**Der Knoten im Format Classic** sieht nichts vom Partner, nur `Partner abwesend` und steigenden REC. Einen eigenen Hinweis
bekommt er nicht: Mit einer falschen Bitrate sähe er genauso aus [Einschätzung]. T-L12 §5 dokumentiert beide Seiten.

## 9 Zyklussender

- **`Slot::diagnose_fd`** nach `Slot::diagnose`: Periode `LAB_CAN_A_DIAGNOSE_CYCLE_TIME_MS` (1000 ms), Versatz 60 ms, ohne
  Änderungssendung, Rang 3.
- **`Zyklus.fd`** übersteht `zyklus_starten()`; ohne `fd` ist der Slot nie fällig und belegt keinen Platz im Deckel. Die
  Classic-Zahlen bleiben dadurch gleich.
- **`test/gemeinsam/knoten_sim.h`:** `Rahmen::diagnose`, `rahmen_von(Slot::diagnose_fd)`.

## 10 Ausgabe

- **JSON** (bleibt `v = 2`, Felder kommen nur dazu):
  - `knoten.kennung`;
  - `can.fd_faehig`, `can.format` (`classic`/`fd`), `can.bitrate_daten` (im Format FD die Datenrate, sonst 0),
    `can.format_wechsel`, `can.rx_format`, `can.mischbetrieb`;
  - `partner.fd`, `partner.diagnose` (`null` oder `{alter_ms, anzahl, heap_frei, heap_min, tick_max_us, http_max_us,
    rtt_p50_us, rtt_p95_us, rtt_max_us, kennung}`);
  - `JSON_PUFFER_BYTE` bleibt 6144, solange der ungünstigste Fall darunter bleibt (`test_zustand_json` misst).
- **Kopf:** In FD-fähigen Builds nennt die erste Zeile `CAN FD 500/2000 kbit/s` (seit 2026-09-18 `CAN FD 1000/5000 kbit/s`),
  die Zeile `CAN` Format, Datenrate und RAM; seit 2026-09-18 folgt die Zeile `Bitzeit` (18.2). `knoten_a` bleibt wortgleich.
- **`c`:** in FD-fähigen Builds eine Zeile `Format` – Format, Datenrate, Formatwechsel, `rx_format`, Mischbetrieb.
- **`p`:** in FD-fähigen Builds eine Zeile `Diagnose` des Partners.
- **Log:** `can_modus` nennt das Format in FD-fähigen Builds; neu `can_mischbetrieb`.
- **Karte 05:** Notiz „500 kbit/s Classic“ bzw. „500 kbit/s + 2 Mbit/s FD“, Umschalter (7.3), Urteil „Mischbetrieb Classic/FD“.
- **Karte 06:** Block „Diagnose des Partners“, verborgen ohne Diagnose.

## 11 Tests

| Test | Fälle |
|---|---|
| `test_can_fd` (neu) | Roundtrip der Diagnose A/B mit min, max und Zufall; Kennung ↔ zwei `uint64` und zurück; Länge 64 und `fd`; Einordnung: Classic-Rahmen im Format FD → `format`, FD-Rahmen im Format Classic → `format`, Diagnose im Format Classic → `format`, Diagnose mit 8 Byte → `laenge`; Schleife 0x140 ↔ 0x141 |
| `test_mischbetrieb` (neu) | Beginn beim ersten Hinweis, kein zweiter Beginn, Ende nach `PARTNER_TIMEOUT_MS` auch über den Überlauf von `millis`, neuer Beginn danach, Zurücksetzen (17) |
| `test_can_betrieb` | Formatwechsel ok in Normal und in der Schleife; Zeitlimit stellt Modus und Format zurück; abgelehnt ohne Fähigkeit, im Wechsel, in der Flut; gleiches Format sofort ok; `x` behält das Format; Anlauf behält das Format; Zähler |
| `test_can_signale` | 0x140/0x141 bekannt; Classic-Rahmen im Format Classic wie bisher |
| `test_zyklus` | `diagnose_fd` nur mit `fd`, Versatz 60 ms, Rang 3, belegt den Deckel |
| `test_zwei_knoten` | ohne FD wie 2b §16.3; Szenario FD mit Diagnose im Fenster: dieselben Grenzen |
| `test_knoten_signale` | `knoten_diagnose`: Sättigung der RTT, Kennung, Postfach |
| `test_kreuz` | `kreuz_diagnose`, Zurücksetzen mit `kreuz_modus_neu` |
| `test_zustand_json` | FD-Felder, `partner.diagnose` null und gefüllt, Kennung mit Sonderzeichen, ungünstigster Fall |
| `web/test` | Format, Umschalter, Diagnose des Partners |
| `can_dbc_check` | Schritt 10 um FD-Betriebe ergänzt, weiter zehn Schritte |

## 12 Vorlage T-L12

Stil wie T-L08 bis T-L10: Schritt, erwartet, gemessen, Urteil.

| § | prüft | Kern der Erwartung |
|---|---|---|
| 0 | Aufbau | `make ports`; beide `*_fd` aus demselben Commit, Bau-Kennung gleich |
| 1 | Start in FD | `begin 0`, OPMOD 0, Datenrate 2 Mbit/s, RAM 2016 (seit 2026-09-18: 1/5 Mbit/s, RAM 2040, Zeile `Bitzeit`); TEC/REC 0; Diagnose des Partners in `p` und Karte 06, Kennung des anderen Boards |
| 2 | Kreuz wie T-L08 §2–§4 | je 20 Drücke, Quelle `CAN` |
| 3 | L1 und RTT wie T-L09 | LNFA-01, -03; Vergleich mit T-L09 (6.2) |
| 4 | Verlust und Flut wie T-L10 | LNFA-04, -05 |
| 5 | Formatwechsel und Mischbetrieb | `d` auf A: A Classic, B meldet Mischbetrieb, A `Partner abwesend`, REC steigt; Schalter auf B: beide Classic, Mischbetrieb endet; L1/RTT kurz in Classic; zurück nach FD |
| 6 | Bitzeit am Zeitstempel (seit 2026-09-18, 18.7) | Zug FD 64 Byte 139 µs, FD 8 Byte 48,4 µs, Classic 111 µs; Trennung 200 und 1000 ns; TBC über Configuration |
| 7 | Urteil | G-L3: T-L12 bestanden; LNFA-01/03/04 im FD-Betrieb |

## 13 Abweichungen vom Auftrag

| Auftrag | Stufe 3 | Grund |
|---|---|---|
| §6 FD-Nachrichten nur 0x140/0x141, übrige StandardCAN | im Format FD alle Nachrichten als FD mit BRS; die DBC beschreibt die Layouts | 2.1; Entscheidung Jan |
| E3 CAN FD als eigene Build-Umgebung | `*_fd` sind FD-fähig; Classic und FD zur Laufzeit wählbar | 2.2; Entscheidung Jan |
| §5.2 Settings FD ohne FIFO-Angaben | TX 8, RX 20 mit 64 Byte | 6.3 |
| §6 `Bau_Kennung 16 Byte ASCII` ohne Inhalt | Commit, Kennzeichen, Bauzeit | 2.4; Entscheidung Jan |
| §5.3 Dateiliste | zusätzlich `app/mischbetrieb`, `konfig/bau`, gegebenenfalls `app/can_wechsel` | LNFA-10 |
| §7.7 „Neue Routen: keine“ | `POST /api/can_format` | 2.2 |
| LFA-09 CLI `c p f t` | zusätzlich `d` | 2.2 |
| E3, LFA-10, §5.2: FD 500 kbit/s + `x4`, Datenphase 2 Mbit/s | FD-fähig 1 Mbit/s nominal (auch Classic) und `x5` = 5 Mbit/s; `knoten_a/_b` bleiben 500 kbit/s | 2.5; Entscheidung Jan 2026-09-18 |
| E4, §5.3 Treiber ACAN2517FD 2.1.16 aus der Registry | `*_fd` binden eine gepatchte Kopie in `lib_fd/` (Zeitstempel, TEF, Zug) | 2.6, 18.4; Entscheidung Jan 2026-09-18 |
| LFA-09 CLI | zusätzlich `m`, `z`, `k` | 2.7, 18.6 |
| §6 Kennungen des Auftrags | zusätzlich 0x7AA/0x7AB für den Sende-Zug, nicht im Katalog | 18.6 |

## 14 Risiken

| # | Risiko | Erkennung | Rückfall |
|---|---|---|---|
| R1 | OPMOD 6 nach `begin()` mit FD-Bitzeit verhält sich anders als erwartet (2.2) | T-L12 §5: TEC/REC, rx | Classic nur in `knoten_a/_b`; Umschalter entfernen – Entscheidung Jan |
| R2 | Die Schleifen tragen FD nicht | `x` in `*_fd`: rx ≠ tx, `format` | Schleife in FD ablehnen |
| R3 | 2 Mbit/s mit dem Modul und fliegender Verdrahtung zu schnell (Transceiver ATA6561 laut eigener Notiz „CAN FD Ready“) – seit 2026-09-18 5 Mbit/s, neu gefasst in 18.9 | REC/TEC, `rx_format` 0 aber Lücken; Lücken im Zug | 18.9: 75 %, dann `x4`, dann `x2` – Entscheidung Jan |
| R4 | RX 20 läuft in der Flut beider über | `rx_ueberlauf` in T-L12 §4 | RX 24, TX 4 (2016 Byte) |
| R5 | Die Bau-Kennung ändert sich jede Minute und löst Neuübersetzung aus | Bauzeit | nur `bau.cpp` hängt daran |
| R6 | Beim Formatwechsel verliert der Partner Rahmen, bis er folgt | Partner `abwesend` | beabsichtigt (2.3); T-L12 §5 |
| R7 | `can_knoten.cpp` über 500 Zeilen | `wc -l` | `app/can_wechsel.cpp` (3) – eingetreten, gebaut (17) |
| R8–R13 | Umbau 2026-09-18: gepatchter Treiber, SPI-Last der TEF, Erratum 6, TBC im Configuration-Modus, Lücken im Zug, Tick des Zugs | 18.9 | 18.9 |

## 15 Nachträge in anderen Dokumenten

- `stufe-2a.md` §4.3 „Stufe 3“: Diagnose als Slot `diagnose_fd`, nur im Format FD. Nichts wird gelöscht.
- `stufe-2b.md` §13: Verweis auf diesen Entwurf.
- `README.md`: Umgebungen, Abschnitt „CAN FD (Stufe 3)“, `d`, `/api/can_format`, Prüfschritte T-L12.

## 16 Prüfung nach dem Bau

- `make bauen` für `solo`, `knoten_a`, `knoten_b`, `knoten_a_fd`, `knoten_b_fd` ohne Warnung; Flash und RAM notieren.
- `make test`: Unity, node, `can_dbc_check` 10/10; `make can` ohne Änderung.
- `wc -l` aller Dateien unter `src/` und `web/src` ≤ 500 (Generat ausgenommen).
- `knoten_a` und `solo`: Kopf und Hilfe wortgleich (Zeichenketten des ELF vor und nach, ohne Datum).
- `test_zwei_knoten` ohne FD mit denselben Verteilungen wie 2b §16.3.
- Gegenproben je Thema mit absichtlichem Fehler, danach per `cmp` zurückgenommen.

## 17 Gebaut (2026-09-16)

**Commits:** `4520f23` Entwurf · `6217545` Umgebungen · `83191ce` Rahmen bis 64 Byte, Adapter · `062311f` Diagnose und Format
in `can/signale`, FD-Buslast · `311df23` Slot `diagnose_fd` · `e0caf02` Classic und FD zur Laufzeit · `da99940` Diagnose,
Bau-Kennung, Mischbetrieb · `c0f26ac` Ausgabe · `a192d47` Vorlage T-L12.

**Bau** [gemessen, PlatformIO, Stand `c0f26ac`, ohne `src/zugang.h`], alle ohne Warnung (`-Werror`):

| Umgebung | Flash | RAM | vorher (`613c2e3`) |
|---|---|---|---|
| `solo` | 865 117 Byte | 66 472 Byte | 860 249 / 66 064 |
| `knoten_a` | 898 225 Byte | 71 128 Byte | 891 481 / 68 824 |
| `knoten_b` | 898 221 Byte | 71 128 Byte | 891 477 / 68 824 |
| `knoten_a_fd`, `knoten_b_fd` | je 899 777 Byte | je 71 128 Byte | – |

- **RAM +2304 Byte in den Knoten.** Der Empfangspuffer `rahmen` belegt 2304 Byte, 32 Rahmen zu je 72 Byte [gemessen, `nm`]; mit
  8 Byte Nutzlast waren es 16 Byte je Rahmen, also 1792 Byte weniger [abgeleitet]. Den Rest tragen die sechs Kopien von
  `Zustand` (`z`, `snapshot`, vier `kopie`), jetzt je 1304 Byte [gemessen, `nm`].
- **`solo`** wächst um Dashboard, JSON-Felder und `konfig/bau.cpp`.

**Tests** [gemessen]:
- Unity 126/126, vorher 113. Neu: `test_can_fd` 4, `test_mischbetrieb` 2, `test_zyklus` 1, `test_can_betrieb` 2, `test_zwei_knoten`
  2, `test_zustand_json` 1, `test_knoten_signale` 1.
- node 19/19; `can_dbc_check` 10/10, Schritt 10: FD zwei Knoten 1,6 %, Schleife 0,8 %, Schleife mit Flut 7,0 %, Flut eines Knotens
  7,8 %; `make can` ohne Änderung.
- **JSON:** ungünstigster Fall 5550 Byte von 6144, vorher 4929.

**Classic-Builds unverändert** [gemessen]:
- `test_zwei_knoten` ohne FD liefert Byte für Byte dieselben Verteilungen wie 2b §16.3.
- Zeichenketten des ELF von `knoten_a` und `solo` vor (`613c2e3`) und nach: Kopf und Hilfe wortgleich. Dazu kommen nur der
  JSON-Formatstring des Blocks `can` und die zwei Log-Sätze zum Mischbetrieb, die ein Classic-Build nie schreibt [abgeleitet: er
  sieht keine Rahmen im falschen Format].
- `/api/can_format` ist nur unter `#if CAN_FD` registriert; ein Classic-Build antwortet 404 über `web_unbekannt` [abgeleitet aus
  dem Quelltext, nicht am Board].

**Zeilen** [gemessen, `wc -l`]: `app/can_knoten.cpp` 454, `app/can_wechsel.cpp` 92, `can/signale.cpp` 414, `net/http_api.cpp` 398,
`cli/seriell_can.cpp` 308; keine Datei unter `src/` und `web/src` über 500 (Generat ausgenommen).

**`test_zwei_knoten` im Format FD** [gemessen am Host]; Diagnose in den Fenstern, dieselben Grenzen:

| Szenario | Läufe | Wartezeit max | Empfangstick B | Quittungstick A |
|---|---|---|---|---|
| FD ohne Flut | 90 000 | 4 ms | 1/1 87 021 · 2/1 2661 · 2/2 297 · 3/1 18 · 3/2 3 | 1/0 87 933 · 2/0 1763 · 2/1 299 · 3/0 4 · 3/1 1 |
| FD, Flut von beiden | 18 000 | 5 ms | 1/1 5700 · 1/2 2980 · 2/1 3260 · 2/2 5900 · 3/2 160 | 1/0 5740 · 1/1 2988 · 1/2 12 · 2/0 2780 · 2/1 6308 · 2/2 32 · 3/1 120 · 3/2 20 |

Die Szenarien FD schwingen 1000 Ticks ein, damit die Diagnose (Versatz 60 ms, 1 s) in die Fenster fällt. Rückstand der Flut max 1.

**Gegenproben**, jede danach per `cmp` zurückgenommen [gemessen]:
- Prüfung `frame.fd != fd` entfernt → `test_can_fd` rot (`test_format`). Die erste Fassung der Probe entfernte die ganze Bedingung
  und scheiterte schon am unbenutzten Parameter (`-Werror`); wiederholt mit der halben Bedingung.
- Byte-Reihenfolge der Kennung umgekehrt → `test_can_fd` rot (zwei Tests).
- `diagnose_fd` ohne `fd` fällig → `test_zyklus` rot (`test_diagnose_fd`).
- `fertig_zeit` ohne Rücksetzen von `ziel_fd` → `test_can_betrieb` rot (`test_format`).
- Mischbetrieb ohne Flanke (jeder Hinweis beginnt neu) → `test_mischbetrieb` rot.

**Beim Bau festgelegt:**
- **`app/can_wechsel`:** Nach dem Formatwechsel hatte `can_knoten.cpp` 490 Zeilen, Diagnose und Mischbetrieb kamen dazu. Befehl und
  Automat von `x` und `d` ziehen deshalb nach `can_wechsel.cpp`, der gemeinsame Stand steht in `can_intern.h` (Namensraum
  `can_intern`). Hostfähig bleibt der Automat in `can/betrieb`.
- **`wechsel_tick`** ohne Parameter `fd` (7.1); `wechsel_starten(w, modus, fd = false)`.
- **Rahmen im falschen Format** zählen in `rx_format`, nicht in `rx_fremd`.
- **Mischbetrieb** ohne Sonderregel für das Format Classic: Dort kommen physisch keine Hinweise an (8). Der Test prüft deshalb nur den
  Automaten.
- **Bau-Kennung** ohne git `kein git` + Bauzeit, ohne Datei `unbekannt` mit Leerzeichen auf 16 Zeichen; `bau.cpp` prüft die Länge mit
  `static_assert`. Im Bau dieser Sitzung etwa `e0caf02+09162250` [gemessen, `src/konfig/bau_kennung.h`].
- **Postfach** nur in FD-fähigen Builds gefüllt (`#if CAN_FD` in `task_http`); die Queue legt `kanaele_anlegen()` in allen Builds an.
- **Kopf** nennt in FD-fähigen Builds auch den Controller-RAM; die Hilfe `d` nennt die Datenbitrate.

**Befunde:**
- **B1 – Commit ohne bauenden Knoten.** `311df23` war zuerst ohne den Fall `Slot::diagnose_fd` in `can_knoten.cpp` angelegt; `knoten_a`
  brach mit `-Werror=switch` ab. Der Prüfbefehl hatte die Fehlerzeile als Treffer von `grep` gewertet. Der eigene Commit ist
  unmittelbar ergänzt worden, seither prüft jeder Bau den Exit-Code.
- **B2 – `Zustand` über 1 KB.** `app/zustand.h` nennt für eine Kopie des Snapshots „unter 1 KB [abgeleitet]“; gemessen sind jetzt
  1304 Byte. Die Grenze 50 µs (Auftrag 5.3) ist am Board nicht gemessen.

**Nicht geprüft** bis T-L12: Bitzeit und `begin()` = 0 im FD-Modus, RAM 2016 Byte am Controller, der Wechsel OPMOD 6 ↔ 0 ohne
zweites `begin()`, FD in den Schleifen, das Verhalten im Mischbetrieb, die SPI-Kosten der Diagnose. Das Datenblatt DS20005688B ist
nicht nachgeschlagen (2.2).

## 18 Umbau 2026-09-18: 1/5 Mbit/s, Zeitstempel, Mitschnitt und Sende-Zug

Entscheidungen in 2.5 bis 2.7. Gebaut wird in `*_fd`; `knoten_a/_b` und `solo` sollen denselben Code behalten (18.10).

### 18.1 Belege

**Datenblatt MCP2518FD DS20006027B**, am 2026-09-18 gelesen, gedruckte Seiten. Das PDF liegt nicht im Repo (`*.pdf` ist
ignoriert); Bezug über microchip.com.

| Stelle | Inhalt | Seite |
|---|---|---|
| Registerkarte | CON 0x000, TBC 0x010, TSCON 0x014, INT 0x01C (TEFIF Bit 4, TEFIE Bit 20), TEFCON 0x040, TEFSTA 0x044, TEFUA 0x048, FIFOCON1 0x05C | S. 9–10 |
| CON | OPMOD 110 „Normal CAN 2.0 mode; possible error frames on CAN FD frames“; STEF Bit 19 „Saves transmitted messages in TEF and reserves space in RAM“; TXQEN, STEF nur im Configuration-Modus | S. 27 |
| TBC | 32 Bit, „increments every TBCPRE clocks when TBCEN is set“; TBCEN = 0 hält und löscht ihn | S. 32 |
| TSCON | TBCPRE Bit 9–0 (0 = jeder Takt, 1023 = alle 1024), TBCEN Bit 16, TSEOF Bit 17 (0 = Stempel am „Anfang“, Classic am Abtastpunkt des SOF), TSRES Bit 18 (FD: 0 = Abtastpunkt des SOF) | S. 33 |
| TEFCON | FSIZE Bit 28–24, FRESET Bit 10, UINC Bit 8, TEFTSEN Bit 5, TEFOVIE Bit 3, TEFNEIE Bit 0; FSIZE und TEFTSEN nur im Configuration-Modus | S. 46 |
| TEFSTA | TEFOVIF Bit 3, TEFNEIF Bit 0 | S. 48 |
| FIFOCONm | TXREQ Bit 9: „Clearing the bit to ‘0’ while set (‘1’) will request a message abort“; UINC Bit 8; RXTSEN Bit 5, nur im Configuration-Modus | S. 55 |
| FIFOSTAm | TFERFFIF Bit 2 im Sende-FIFO: 1 = leer | S. 58 |
| RAM | 2 KB; zuerst die TEF-Objekte (nur mit STEF), dann TXQ, dann FIFO 1 bis 31 | S. 65 |
| TX-Objekt | T1 Bit 31–9 SEQ | S. 66 |
| RX-Objekt | R2 = RXMSGTS, nur mit RXTSEN; danach die Daten | S. 67 |
| TEF-Objekt | TE0 Kennung, TE1 SEQ Bit 31–9 und FDF, BRS, IDE, DLC; TE2 = TXMSGTS, nur mit TEFTSEN | S. 68 |

**Erratum DS80000789E Nr. 6** [nach dem Linux-Patch „can: mcp251xfd: workaround for erratum DS80000789E 6“, pengutronix,
2024-06; das Errata-Blatt selbst war nicht abrufbar]: FIFOCI in FIFOSTA eines RX-FIFO kann falsch gelesen werden, beobachtet
auch an der TEF. Der Treiber liest RX schon ohne FIFOCI (TFNRFNIF → FIFOUA → UINC); die TEF wird genauso gelesen.

**Treiber 2.1.16** kann keine Zeitstempel:
- TSCON und TBC schreibt er nie. CON Byte 2 = 0x01, Kommentar „Don't save transmitted messages in TEF“ (`ACAN2517FD.cpp:410–416`).
- FIFO 1 bekommt nur TFNRFNIE und RXOVIE, kein RXTSEN (`:421–423`).
- `receiveInterrupt()` liest die Daten fest ab Byte 10 des Puffers (`:976`). Mit RXTSEN lägen dort 4 Byte Stempel.
- `CANFDMessage` hat kein Zeitfeld (`ACAN2517FD_CANFDMessage.h:66–81`).
- Die Registerzugriffe sind privat (`ACAN2517FD.h:185–199`), eine abgeleitete Klasse kommt nicht heran.

### 18.2 Bitzeit [abgeleitet aus `ACAN2517FDSettings.cpp:46–129`]

Mit SYSCLK 40 MHz, 1 Mbit/s und `x5`, also 5 Mbit/s Datenrate:
- **Datenphase:** Für TQ 4 (BRP 2) und TQ 8 (BRP 1) ist der Fehler 0; ab TQ 9 ist BRP 0 und die Schleife endet. Gewählt wird TQ 8,
  BRP 1. PS2 = 8/5 = 1, PS1 = 8 − 1 − 1 = 6; Abtastpunkt (1 + 6)/8 = 87,5 %; SJW 1.
- **Nominal:** 40 TQ, PS2 8, PS1 31, SJW 8; Abtastpunkt 80 %; 40 MHz / 1 / 40 = 1 000 000 bit/s.
- **TDCO:** BRP · PS1 = 6, dazu automatische Kompensation (5 Mbit/s liegt über 1 Mbit/s).
- **Rückfall `x4`:** 10 TQ, PS1 7, PS2 2, SJW 2, 80 %, TDCO 7.
- **Rückfall 75 % bei `x5`:** Die Felder sind öffentlich (`ACAN2517FDSettings.h:113–124`). PS1 5, PS2 2, SJW 2, TDCO 5, an beiden
  Knoten gleich.

`begin()` prüft nur die Arbitrationsrate (`ACAN2517FD.cpp:218–223`). Deshalb meldet der Kopf die ganze Bitzeit samt
`exactDataBitRate()`.

### 18.3 Controller-RAM

| Objekt | Byte | Beleg |
|---|---|---|
| TX mit 64 Byte | 8 + 64 = 72 | S. 66 |
| RX mit 64 Byte und Stempel | 8 + 4 + 64 = 76 | S. 67 |
| TEF mit Stempel | 8 + 4 = 12 | S. 68 |

| Variante | TX | TEF | RX | Summe | Reserve in der Flut beider [abgeleitet] | Zug |
|---|---|---|---|---|---|---|
| bis 2026-09-18 | 8 · 72 | – | 20 · 72 | 2016 | ≈ 18 ms | – |
| **A, gewählt** | 8 · 72 = 576 | 8 · 12 = 96 | 18 · 76 = 1368 | **2040** | ≈ 16 ms | 8 Rahmen |
| B, Rückfall | 6 · 72 = 432 | 8 · 12 = 96 | 20 · 76 = 1520 | 2048 | ≈ 18 ms | 6 Rahmen |

Die Reserve ist RX-Tiefe durch 1,1 Rahmen je ms (6.3). Der längste Tick-Abstand lag bei 1516 µs (T-L09a 6.4), also weit darunter.
Rückfall auf B bei `rx_ueberlauf` in T-L12 §4.

### 18.4 Treiber: gepatchte Kopie in `lib_fd/`

- **Ort:** `lib_fd/ACAN2517FD/` mit `src/`, `LICENSE` (MIT, Pierre Molinaro 2018), `library.properties`, `README.md`, dazu `LABOR.md`
  (Quelle, Patch-Stellen, Belege). Nicht `lib/`: den Ordner durchsucht PlatformIO für jede Umgebung, auch für `knoten_a/_b`.
- **Einbindung:** `[knoten_fd] extends = knoten` mit `lib_deps = symlink://lib_fd/ACAN2517FD`; `knoten_a_fd/_b_fd` erben davon.
  `[knoten]` bleibt bei `pierremolinaro/ACAN2517FD@2.1.16`.
- **Kennzeichnung:** jede Stelle `// LABOR-PATCH:`, `version=2.1.16-labor.1`, `#define ACAN2517FD_LABOR_PATCH 1`.
  `hal/can_mcp2518fd.cpp` bricht mit `#error` ab, wenn `CAN_FD` und Patch nicht zusammenpassen.
- **Grundregel:** Ohne die neuen Einstellungen verhält sich die Kopie wie 2.1.16.
- **Ausnahme LNFA-10:** `ACAN2517FD.cpp` hat über 1300 Zeilen. Die 500-Zeilen-Regel gilt für eigenen Code, nicht für fremden.

| # | Stelle | Änderung |
|---|---|---|
| P1 | `ACAN2517FDSettings.h` | `mTimeBaseCounterEnabled`, `mTimeBaseCounterPrescaler` (0–1023), `mReceiveTimeStampEnabled`, `mControllerTEFSize` (0 = STEF aus), `mTEFTimeStampEnabled` |
| P2 | `ramUsage()` | RX + 4 Byte je Objekt mit Stempel; TEF · (8 oder 12) |
| P3 | `CANFDMessage` | `uint32_t timeStamp` hinter der Union, 0 in beiden Konstruktoren |
| P4 | `ACAN2517FD.h` | `ACAN2517FDTEFEntry`; `receiveTEF()`, `timeBaseCounter()`, `tryToSendBurst()`, `tefOverflowCount()`; Fehlerbits `kControllerTEFSizeGreaterThan32` (1 << 21), `kInvalidTimeBasePrescaler` (1 << 22) |
| P5 | `begin()` | TSCON = TBCEN \| TBCPRE (TSEOF = TSRES = 0); STEF in CON; TEFCON mit FSIZE, TEFTSEN, TEFOVIE, TEFNEIE; RXTSEN in FIFOCON1; TEFIE in INT |
| P6 | Senden | fortlaufende SEQ in T1; `appendInControllerTxFIFO(…, inRequest)` schreibt UINC mit oder ohne TXREQ |
| P7 | `tryToSendBurst(msg, n)` | nur bei leerem Sende-FIFO (TFERFFIF) und leerem Treiberpuffer: n Objekte nur mit UINC, dann einmal TXREQ. Ohne diese Vorbedingung bräche TXREQ = 0 eine laufende Sendung ab (S. 55) |
| P8 | `receiveInterrupt()` | Puffer 78 Byte; Stempel ab Byte 10, Daten ab Byte 14, wenn RXTSEN |
| P9 | `receiveTEF()` | TEFSTA; TEFOVIF zählen und löschen; mit TEFNEIF TEFUA → Objekt → UINC, kein FIFOCI (Erratum 6) |

`isr_poll_core()` bleibt unverändert: TEFIF (Bit 4) behandelt sie nicht, die Schleife endet trotzdem. Mit TEFIE zieht eine volle TEF
den INT-Pin; der Schnelltest `digitalRead` in `can_hal_empfangen()` bleibt damit gültig.

### 18.5 Firmware

| Datei | Inhalt | hostfähig |
|---|---|---|
| `platformio.ini` | `[knoten_fd]`; `native` mit `diag/mitschnitt`, `diag/sendezug`; `solo` ohne die Target-Dateien | – |
| `src/konfig/parameter.h` | `CAN_FD_BITRATE` 1 000 000 (`CAN_BITRATE` 500 000 bleibt), `CAN_FD_DATENFAKTOR` 5, TX 8, TEF 8, RX 18, Objektgrößen mit `static_assert`, TBC-Teiler 40 (1 µs), Mitschnitt 64, Zug 8 | ja |
| `src/hal/can_frame.h` | `CanFormat`, `CanRichtung`, `CanStempel`; `CanFrame` bleibt ohne Zeitfeld | ja |
| `src/hal/can_mcp2518fd.{h,cpp}` | Nominalrate je Build, Stempel-Einstellungen, Bitzeit für den Kopf, RX-Stempel ablegen, TEF holen, TBC lesen, Zug senden | nein |
| `src/diag/mitschnitt.{h,cpp}` | Ringpuffer; Ordnen über den Überlauf des TBC hinweg | ja |
| `src/diag/sendezug.{h,cpp}` | Kennungen, Rahmen, Bitzahl mit Stopfen und CRC-15, Auswertung der Abstände, Trennung der Bitzeiten | ja |
| `src/app/can_zug.{h,cpp}` | Mitschnitt und Zug am Knoten; `task_http` liest nur Kopien unter einem Spinlock | nein |
| `src/app/can_knoten.cpp`, `can_wechsel.cpp`, `anwendung.cpp`, `zustand.h` | Haken: Zug-Rahmen vor `rx` ausfiltern, Befehl `can_zug`, Zurücksetzen beim Wechsel | nein |
| `src/cli/seriell_zug.{h,cpp}`, `seriell_can.cpp`, `main.cpp` | `m`, `z`, `k`; Kopf `Bitzeit`; `c` Zeile `Stempel` | nein |
| `tools/can_modell.py`, `can_dbc_check.py`, `can_signalkatalog.py`, `src/can/lab_can.dbc` | FD mit 1/5 Mbit/s; Zug-Kennungen nicht im Katalog; Kommentar | – |

Alles Neue steht hinter `#if CAN_FD`.

- **Zug-Rahmen:** Sie zählen nicht in `rx`, `rx_fremd` oder `rx_format`; sonst stimmte rx(A) ≈ tx(B) in T-L12 nicht mehr.
- **Deckel:** Der Zug zählt nicht in `CAN_TX_JE_TICK`, er ist ein Messbefehl wie die Flut. Sein Tick dauert rund 8 × 150 µs
  [Einschätzung nach `stufe-2a.md:410`], `verfehlt` +1 je Zug ist erwartet.
- **SPI:** nur aus `task_anwendung`.

### 18.6 Befehle

| Befehl | Wirkung |
|---|---|
| `m` | Mitschnitt, älteste zuerst: Nr, Stempel in µs, Abstand zum Vorgänger, rx/tx, Kennung, `Classic`/`FD`/`FD+BRS`, Länge, SEQ |
| `z` | Zug im aktuellen Format: 8 Rahmen, Classic mit 8 Byte, FD mit BRS und 64 Byte; danach Auswertung |
| `k` | Zug kurz: 8 Rahmen mit 8 Byte, im Format FD als FD mit BRS; mit einem `z` davor auch die Trennung der Bitzeiten |

- **Kennungen:** Zug von A 0x7AA, von B 0x7AB, Füllmuster 0x55. Sie liegen außerhalb des Signalkatalogs, haben die niedrigste
  Priorität und ergeben kein dynamisches Stopfbit (18.7).
- **Mitschnitt:** 64 Einträge, geleert bei jedem Modus- und Formatwechsel.

### 18.7 Sollwerte [abgeleitet]

Die Feldbreiten stammen aus ISO 11898-1:2015 aus dem Gedächtnis, wie in 6.2. Nachgerechnet mit einem Python-Skript:
- Stopfen über SOF bis Datenende (FD) bzw. CRC-Ende (Classic);
- CRC-15 mit dem Polynom 0x4599, Prüfwert `123456789` → 0x059E;
- feste Stopfbits im FD-CRC-Feld: 6 bei CRC-17, 7 bei CRC-21.

Mit 0x7AA/0x7AB und 0x55 entsteht kein dynamisches Stopfbit; die Classic-CRC ist 0x43BA bzw. 0x48A1.

| Zug-Rahmen | Bit nominal / Daten | Abstand der TEF-Stempel |
|---|---|---|
| Classic, 8 Byte, 1 Mbit/s | 111 / – | 111 µs |
| FD mit BRS, 64 Byte, 1/5 Mbit/s | 29 / 550 | 139 µs |
| FD mit BRS, 8 Byte | 29 / 97 | 48,4 µs (48 und 49 im Wechsel) |
| Rückfall `x4` | 29 / 550 bzw. 97 | 166,5 bzw. 53,25 µs |

- **Nominal 29:** SOF, Kennung 11, RRS, IDE, FDF, res, BRS; ACK, ACK-Begrenzer, EOF 7, Pause 3.
- **Daten 550:** ESI, DLC 4, 512, Stuff-Count 4, CRC 21, feste Stopfbits 7, CRC-Begrenzer.
- **BRS und CRC-Begrenzer:** Die Rate wechselt an ihrem Abtastpunkt. Zählt man BRS nominal und den CRC-Begrenzer als Datenbit,
  ergibt die Summe genau t_nom + t_Daten, bei jedem Abtastpunkt.
- **Trennung:** t_Daten = (139,0 − 48,4) / (550 − 97) = 200 ns; t_nom = (48,4 − 97 · 0,2) / 29 = 1000 ns.
- **Toleranz:** ±1 µs je Abstand (Auflösung). Über k lückenlose Abstände ±1/k µs, bei 7 also ±0,15 µs.
  Ist der Sender fehlerpassiv, kommen 8 Bit Suspend Transmission dazu; vorher TEC prüfen.
- **Grenze der Messung:** TBC und Bitzeit laufen vom selben 40-MHz-Quarz. Der Zug prüft Teiler, Rahmenaufbau, Stopfbits und Pause,
  nicht die Abweichung des Quarzes in ppm. Dafür bliebe nur ein Oszilloskop.
- **Katalog-Rahmen** (obere Schranke wie 6.2): 8 Byte Classic 135 µs, FD 34 · 1 + 113 · 0,2 = 56,6 µs; 64 Byte FD 34 + 678 · 0,2
  = 169,6 µs.
- **RTT:** gegenüber T-L09 bis rund 2 · (270 − 56,6) µs ≈ 0,43 ms kürzer.

### 18.8 Tests

| Test | Fälle |
|---|---|
| `test_mitschnitt` (neu) | weniger als 64 Einträge; Überlauf, die ältesten fallen weg, `nr` läuft weiter; RX und TX gemischt geordnet, auch über den Überlauf des TBC; gleiche Stempel stabil |
| `test_sendezug` (neu) | CRC-15 gegen 0x059E; Bitzahlen aus 18.7; Stopfen an kleinen Rahmen; Rahmen je Rolle; Auswertung lückenlos, mit fremdem Eintrag, mit SEQ-Lücke, mit fehlender TEF; Trennung |
| `can_dbc_check` | Schritt 2: Zug-Kennungen nicht im Katalog; Schritt 10: FD 1/5 Mbit/s und Classic 1 Mbit/s im FD-Build, weiter zehn Schritte |

Gegenprobe: Stopfregel auf 6 statt 5 Bit, dann wird `test_sendezug` rot.

### 18.9 Risiken

| # | Risiko | Erkennung | Rückfall |
|---|---|---|---|
| R3 (neu) | 5 Mbit/s mit fliegender Verdrahtung und ATA6561; der Abtastpunkt 87,5 % mit SJW 1 lässt wenig Spiel für verkürzte Bits [Einschätzung] | REC im Format FD, Lücken im Zug, `Partner abwesend` | 1) 75 % (18.2); 2) `x4`; 3) `x2` – Entscheidung Jan |
| R8 | gepatchter Treiber weicht von der Quelle ab | `grep LABOR-PATCH`, `LABOR.md` | Registry-Fassung in `*_fd` ohne Stempel |
| R9 | Mehrlast auf dem SPI durch die TEF, je eigener Sendung drei bis vier Transaktionen [Einschätzung] | `t`, `c` in T-L12 §4 | in der Flut die TEF nicht leeren und nur den Überlauf zählen |
| R10 | Erratum 6 | SEQ-Lücken oder Doppelte in `c` | wird umgangen (18.1) |
| R11 | TBC hält oder beginnt neu im Configuration-Modus | T-L12 §6.5 | Mitschnitt wird beim Wechsel ohnehin geleert |
| R12 | Zug nicht lückenlos: der Partner gewinnt die Arbitrierung | fremder Eintrag zwischen zwei Zug-Stempeln | Auswertung nimmt nur lückenlose Ketten |
| R13 | Tick des Zugs rund 1,2 ms | `t` nach `z` | `CAN_ZUG_RAHMEN` 6 |

### 18.10 Prüfung nach dem Bau

- **Referenz vor dem ersten Commit** [gemessen 2026-09-18 auf `2060917`]:

  | Umgebung | Flash | RAM |
  |---|---|---|
  | `knoten_a` | 898 225 Byte | 71 128 Byte |
  | `knoten_b` | 898 221 Byte | 71 128 Byte |
  | `knoten_a_fd`, `knoten_b_fd` | je 899 777 Byte | je 71 128 Byte |

  Dazu `size -A`, Disassemblat und Zeichenketten im Scratchpad.
- **Nach jedem Code-Commit:**
  - alle fünf Umgebungen bauen, Erfolg am Exit-Code;
  - `make test`;
  - `wc -l` ≤ 500 (ohne `lib_fd/`);
  - `knoten_a/_b`: Sektionsgrößen und Disassemblat wie die Referenz, bis auf die Bau-Kennung.
- **Kopf** `*_fd`: `CAN FD 1000/5000 kbit/s`, `1000000 bit/s, Daten 5000000 bit/s, RAM 2040 Byte`, Zeile `Bitzeit` wie 18.2.
- **Vorlage T-L12:** neu §6 „Bitzeit am Zeitstempel“; das Urteil wird §7, die Befunde werden §8.

## 19 Gebaut (2026-09-18)

**Commits:** `4a903f2` Entwurf · `3fd740b` ACAN2517FD unverändert nach `lib_fd/` · `d5be685` `knoten_*_fd` gegen `lib_fd` ·
`ccb198e` Patch Zeitstempel, TEF und Zug · `e5d4338` FD-Knoten mit 1/5 Mbit/s, Stempel im Adapter · `3bac99a` Mitschnitt und
Sende-Zug als Kerne · `142dead` Befehle `m`, `z`, `k` · `ba3465f` Signalkatalog und Buslast · dazu Entwurf, README und Vorlage T-L12.

**Bau** [gemessen, PlatformIO, Stand `142dead`, ohne `src/zugang.h`], alle ohne Warnung (`-Werror`):

| Umgebung | Flash | RAM | vorher (`2060917`) |
|---|---|---|---|
| `solo` | 865 117 Byte | 66 472 Byte | gleich |
| `knoten_a` | 898 225 Byte | 71 128 Byte | gleich |
| `knoten_b` | 898 221 Byte | 71 128 Byte | gleich |
| `knoten_a_fd`, `knoten_b_fd` | je 908 081 Byte | je 75 640 Byte | 899 777 / 71 128 |

- **Classic-Builds unverändert** [gemessen]: `knoten_a/_b` haben nach jedem Code-Commit dasselbe Disassemblat und dieselben
  Sektionsgrößen wie vor dem Umbau; es weicht nur die Bau-Kennung ab (gleiche Länge).
- **RAM +4512 Byte in `*_fd`** [gemessen]: +560 mit dem Adapter (`e5d4338`), +3952 mit den Befehlen (`142dead`). Darin
  [abgeleitet]: Mitschnitt, seine Kopie für `task_http` und die geordnete Kopie mit je 64 Einträgen zu 20 Byte (3848 Byte), die
  Stempel des Empfangs (512 Byte), Zug und Bitzeit. `CANFDMessage` wächst von 72 auf 80 Byte; die 48 Plätze der Treiberpuffer
  liegen auf dem Heap (+384 Byte) und zählen hier nicht.
- **Bitzeit und RAM am Host** [gemessen, `ACAN2517FDSettings.cpp` der Laborfassung mit einem Arduino-Stub übersetzt]: BRP 1, nominal
  PS1 31, PS2 8, SJW 8; Daten PS1 6, PS2 1, SJW 1; TDCO 6; 1 000 000 und 5 000 000 bit/s exakt; `CANBitSettingConsistency()` 0;
  `ramUsage()` 2040. Mit `x4`: Daten PS1 7, PS2 2, SJW 2, TDCO 7.

**Tests** [gemessen]: Unity 138/138, vorher 126; neu `test_mitschnitt` 4, `test_sendezug` 8. node 19/19. `can_dbc_check` 10/10,
Schritt 2 „Zug 0x7AA/0x7AB frei“, Schritt 10 FD 0,72/0,36/3,19/3,55 %, Classic im FD-Build 1,6/0,8/7,6/8,4 %. `make can` ändert nur
den Katalog, `lab_can.{c,h}` bleiben.

**Gegenproben**, jede per `cmp` zurückgenommen [gemessen]:
- Stopfgrenze 6 statt 5 → `test_sendezug` rot (`test_bits_mit_stopfen`: 52 statt 53). Die Zug-Rahmen selbst bleiben grün – 0x55
  erzeugt kein Stopfbit.
- Fremder Eintrag bricht die Kette nicht → `test_sendezug` rot (`test_auswerten_fremd_dazwischen`: Kette 8 statt 5).

**Beim Bau festgelegt:**
- **`build_src_filter`:** `solo` und `knoten_a/_b` bauen `diag/mitschnitt`, `diag/sendezug`, `app/can_zug` und `cli/seriell_zug`
  nicht mit. Mit ihnen wuchs `.flash.rodata` um 40 Byte, obwohl der Code wegfiel: der Linker behielt `.eh_frame` aus
  `diag/sendezug.cpp` [gemessen, Linker-Map].
- **Zug-Rahmen** zählen in `zug_rx`, nicht in `rx`, `rx_fremd` oder `rx_format`; der Mitschnitt führt sie trotzdem.
- **TEF leeren:** je Tick höchstens 8 Einträge, Schnelltest über D2 (TEFIE). Die TEF-Einträge laufen über `can_hal_tef_holen()` in
  Schritt 1 des Ticks, seit dem 2026-09-18 **vor** dem Empfang (`can_zug_tef_holen()`): Der Empfang schiebt Rahmen aus dem
  Treiberpuffer ins Sende-FIFO nach; kam er zuerst, lief die TEF nach einem Zug in der Schleife intern über (T-L12 B2). Flash
  der `*_fd` danach 908 149 Byte, RAM unverändert [gemessen].
- **`tryToSendBurst()`** schreibt jedes Objekt in einer eigenen SPI-Transaktion, damit die Interrupts dazwischen frei sind; der Bus
  sieht erst mit TXREQ etwas. Vorbedingung zusätzlich: TXREQ gelesen und nicht gesetzt.
- **SEQ** trägt der Treiber nur ein, wenn eine TEF eingerichtet ist; ohne sie schreibt die Laborfassung T1 wie 2.1.16.

**Nicht geprüft** bis T-L12: alles am Controller – `begin()` = 0 mit TEF und Zeitstempeln, 5 Mbit/s auf dem Bus, die Stempel und
der Zug, ob der TBC im Configuration-Modus weiterläuft (R11), die SPI-Last der TEF in der Flut (R9).
