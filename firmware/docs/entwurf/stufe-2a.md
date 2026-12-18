# Entwurf Stufe 2a – CAN solo, Schleife

Stand 2026-09-12 · vor HP2a · freigegeben mit dem Plan am 2026-09-12. Auftrag: `docs/plan/auftrag-lab-can.md`
v1.1. Baut auf `docs/entwurf/architektur.md` (Stufe 1) auf; dort ändern sich nur die Verweise in §6.8
und §14. Stufe 2b und 3 stehen nur als Vorschau da.

Kennzeichnung wie in der README: `[gemessen]`, `[erwartet]`, `[abgeleitet]`, dazu `[Einschätzung]`.

Belege:
- **ACAN2517FD:** `Datei:Zeile` im GitHub-Tag `2.1.16`, mit CPP = `src/ACAN2517FD.cpp`,
  H = `src/ACAN2517FD.h`, SH = `src/ACAN2517FDSettings.h`.
- **Arduino-Kern:** relativ zu `~/.platformio/packages/framework-arduinoespressif32/` (2.0.17).

Budgets und Grenzen ohne Kennzeichnung sind Vorgaben dieses Entwurfs.

---

## 1 Ausgangslage

1. **Stufe 1** ist gebaut (`9da3867` … `484b32a`), aber nicht geflasht und nicht gemessen; G-L1 ist
   offen. `solo` bleibt deshalb im Verhalten unverändert (LFA-11, T-L07).
2. **Hardware** (Auftrag, Kopf und §5.2): ein XIAO ESP32-S3, ein DEBO CAN MCP2518 (Soldered 333020), LED
   an D0, Taster an D1.
   - Pins (`variants/XIAO_ESP32S3/pins_arduino.h:34–44`): D2 = GPIO3 (INT), D3 = GPIO4 (nCS),
     D8 = GPIO7 (SCK), D9 = GPIO8 (MISO), D10 = GPIO9 (MOSI).
   - Die Variante setzt SS auf 44 (:19). CS geht deshalb ausdrücklich an `SPI.begin(D8, D9, D10, D3)`
     (`libraries/SPI/src/SPI.h:63`).
3. **Werkzeuge** [gemessen 2026-09-12]: `.venv/` mit Python 3.14.7 und cantools 43.0.2.
   - Die K2-Werkzeuge des amr-projekt (`scripts/can_generate.sh`, `can_signalkatalog.py`,
     `can_model.py`, `tests/test_can_dbc_check.py`) liegen nur auf dem Pi 5 und sind nicht nach GitHub
     gepusht (`amr-projekt/transfer/auswertung-k2.md`, Abschnitt 1).
   - `ssh amr` lief zweimal in einen Timeout.
   - Auf GitHub (`unger-robotics/amr-projekt`) gibt es nur den Zweig `main` und die Tags v1.0.0 bis
     v1.1.1. Den K2-Commit `7dd12bf` kennt GitHub nicht, und die Codesuche findet weder `can_dbc_check`
     noch `amr_vehicle`.
   - Generator, Modell, Katalog und Check sind deshalb **nach der Beschreibung** in `auswertung-k2.md`
     §3.2 und §8 nachgebaut, nicht kopiert.

### 1.1 Befunde am Treiber ACAN2517FD 2.1.16

| Befund | Beleg | Folge |
|---|---|---|
| `receive()` entnimmt ohne Sperre aus dem Treiberpuffer | CPP:792 | Wettlauf gegen die Handler-Task auf dem Dual-Core |
| `receive()` nimmt selbst eine SPI-Transaktion, wenn der Empfangs-Interrupt wegen vollem Puffer abgeschaltet war | CPP:797–815 | unter die SPI-Sperre lässt es sich nicht legen – der Mutex ist nicht rekursiv |
| Die Handler-Task hängt Frames in `isr_poll_core()` unter Transaktion und `taskDISABLE_INTERRUPTS` an | CPP:890–1010 | – |
| `begin()` legt `"ACAN2517Handler"` (Stack 1024, Prio 16, ungepinnt) immer an, auch ohne INT-Pin | CPP:504–506 | ohne `isr()`/`poll()` blockiert sie dauerhaft |
| Ohne INT-Pin (255) ruft `receive()` nach dem Entnehmen `isr_poll_core()` im Aufrufer | CPP:793–796 | alles läuft in der aufrufenden Task; war der Puffer leer, liefert der erste Aufruf `false`, obwohl der Poll Frames geholt hat |
| `tryToSend()` und `available()` laufen unter Transaktion und `taskDISABLE_INTERRUPTS` | CPP:583–611, 772–787 | – |
| `setOperationMode()` schreibt nur REQOP, `currentOperationMode()` liest OPMOD | CPP:1198–1201, 1231–1235 | den Wechsel selbst abwarten (5.4) |
| `errorCounters()` liefert CiTREC roh | H:94 | REC Bits 7:0, TEC 15:8, Warn- und Passivbits 16–20, TXBO 21 [nach Datenblatt DS20005688B, Register 3-19] |
| Standard-`type` einer `CANFDMessage` ist FD mit Bitratenumschaltung | `ACAN2517FD_CANFDMessage.h:33` | Classic immer mit `type = CAN_DATA`, `idx = 0` |
| Vorgaben der Settings: Controller-TX-FIFO 1 × `PAYLOAD_64`, RX 27 × `PAYLOAD_64`, `UnlimitedNumber` | SH | für 2a überschrieben (2.2) |
| Offene Issues: #43 (S3 mit Kern 2.x startet ohne `poll()` nach `begin()` nicht), #66 (ISR nicht im IRAM), #26 (Interruptsperre über die ganze Poll-Schleife) | GitHub | #43 und #66 entfallen mit 2.1; #26 wird gemessen (4) |

## 2 Entscheidungen

### 2.1 Treiber: INT-Pegel pollen (Entscheidung Jan, 2026-09-12)

- **Anlage:** `ACAN2517FD can(PIN_CAN_CS, SPI, 255)` mit `begin(settings, nullptr)`. `pinMode(D2,
  INPUT_PULLUP)` setzt der Adapter selbst; die Bibliothek tut es nur bei INT ≠ 255.
- **Wann gepollt wird:** Schritt 1 des Ticks ruft `receive()` nur bei Arbeit:
  - D2 liegt auf LOW;
  - der Treiber-TX-Puffer ist nicht leer;
  - oder der letzte Tick hat `CAN_RX_JE_TICK` Frames geholt.

  Der Controller gibt RXIE, TXIE und TXATIE frei, INT ist Push-Pull (SH `mINTIsOpenDrain = false`):
  LOW heißt „Frame da, TX-FIFO wieder frei oder Sendeversuche erschöpft“ [abgeleitet].
- **Zweiter Aufruf:** Liefert der erste `receive()` `false`, folgt ein zweiter (Befund oben).
- **Eine Task:** Alle Treiberaufrufe liegen in `task_anwendung`, einen Wettlauf gibt es nicht. Die
  Handler-Task bleibt blockiert; ihr Stack-Hochwasser zeigt `c` (`xTaskGetHandle`,
  `INCLUDE_xTaskGetHandle 1`).
- **Kosten:** Empfang höchstens einen Tick später; SPI-Zeit im Tick; `taskDISABLE_INTERRUPTS` sperrt
  Core 1 je Zugriff (4).
- **Verworfen:**
  - Fork nach `lib/` mit Patch: fremder Quelltext im Repo, Patchpflege.
  - Bibliothek unverändert mit ISR: der Wettlauf bliebe.

### 2.2 Einstellungen des Controllers

| Einstellung | Wert | Grund |
|---|---|---|
| Oszillator, Bitrate | `OSC_40MHz`, 500 000 bit/s, `DataBitRateFactor::x1` | 500 000 bit/s exakt, Abtastpunkt 80 % [abgeleitet aus `ACAN2517FDSettings.cpp` nach Recherche; `begin()` meldet sonst Bit 0x4] |
| `mRequestedMode` | aus `CAN_START_SCHLEIFE`: 0 → `Normal20B` (6), 1 → `ExternalLoopBack` (5), 2 → `InternalLoopBack` (2) | LFA-12 |
| Controller-FIFOs | TX 16, RX 32, beide `PAYLOAD_8` | ein Burst von zwei bis vier Frames bleibt im Controller |
| Treiberpuffer | TX 16, RX 32 | Vorgaben der Bibliothek |
| Sendewiederholungen | `ThreeAttempts` | über „Normal“ ohne Partner hinge der TX-FIFO sonst unbegrenzt; Frameverlust heilt die zyklische Wiederholung („Zustand statt Ereignis“, Auftrag §5.1) |
| Controller-RAM | 48 Objekte × 16 Byte = 768 Byte ≤ 2048 | [abgeleitet: 8 Byte Kopf + 8 Byte Nutzlast je Objekt; `begin()` meldet sonst Bit 0x1000] |

### 2.3 Umgebungen

| env | `build_flags` | Zweck |
|---|---|---|
| `[basis]` | – | gemeinsamer Teil: Board, Framework, C++17, Warnungen, Dashboard, Vorbau, `test_ignore = *`, Monitor |
| `solo` | `-DSTUFE=1` | Testprogramm ohne CAN; `build_src_filter` schließt nur die Dateien mit ACAN aus (`hal/can_mcp2518fd.cpp`, `app/can_knoten.cpp`, `cli/seriell_can.cpp`) |
| `[knoten]` | `lib_deps = pierremolinaro/ACAN2517FD@2.1.16` | exakt gepinnt: die Befunde in 1.1 gelten nur für diese Version |
| `knoten_a` | `-DSTUFE=2 -DKNOTEN_ID=1 -DCAN_AKTIV=1 -DCAN_START_SCHLEIFE=1` | Stufe 2a; das Flag entfällt mit HP2b (Kommentar in `platformio.ini`) |
| `native` | wie Stufe 1, Filter um die hostfähigen CAN-Kerne erweitert | Host-Tests |

`knoten_b` folgt mit HP2b; Rolle B prüfen bis dahin die Host-Tests. `CAN_START_SCHLEIFE = 1` („extern“)
passt zu T-L08b, T-L09a und T-L10a; „intern“ für T-L08a liegt ein `x` entfernt.

**Nachtrag 2026-09-16 (Stufe 2b):** `knoten_b` ist angelegt (`949e8ac`), und `-DCAN_START_SCHLEIFE=1` steht in keiner
Umgebung mehr – beide Knoten starten in Normal (`stufe-2b.md` §2.1). Die Vorlagen zu 2a auf `38e5e41` gelten weiter; auf
neuem Stand beginnt 2a mit `x`.

### 2.4 Schnitt

| Datei | Inhalt | hostfähig |
|---|---|---|
| `src/can/lab_can.dbc` | Signalkatalog (6) | – |
| `src/can/generiert/lab_can.{h,c}` | cantools, nicht editieren | ja |
| `src/hal/can_frame.h` | `CanFrame{id, laenge, daten[8]}` – reine Struktur, deshalb hostfähig trotz `hal/` | ja |
| `src/can/signale.*` | Kennungen je Rolle, ID-Abbildung der Schleife, Packen/Entpacken über das Generat, Sättigung | ja |
| `src/can/zyklus.*` | Sendeplan: zyklisch mit Versatz, bei Änderung im nächsten ruhigen Tick; Rangfolge und Deckel je Tick (4.3); Takt der Flut | ja |
| `src/can/betrieb.*` | CiTREC dekodieren, CAN-Zustand, Moduswechsel als Automat | ja |
| `src/app/kreuz.*` | Befehl/Quittung/L1, Partner, Ping/Pong (Auftrag §7.3) | ja |
| `src/app/knoten_signale.*` | Status, Taster, Fehler und Heartbeat des Knotens aus dem Zustand, gesättigt auf die Signalbreiten | ja |
| `src/diag/latenz.*` | Verteilung mit Quantil (2.5) | ja |
| `src/hal/can_mcp2518fd.*` | Adapter nach 2.1 und 2.2; zeigt keine ACAN-Typen | nein |
| `src/app/can_knoten.*` | CAN-Schritte des Ticks; hält die Verteilungen (`static`) | nein |
| `src/cli/seriell_can.*` | `c p f x`, CAN-Zeilen in Kopf, Hilfe und `t` | nein |
| `src/hal/weckruf.*` | Weckruf per Hardware-Timer für `task_anwendung` (4.2), auch in `solo` | nein |

`app/anwendung.cpp` und `cli/seriell.cpp` bekommen nur Haken unter `#if CAN_AKTIV`. So bleiben sie
unter 500 Zeilen, und `solo` übersetzt wie bisher.

### 2.5 Latenzstatistik

- **Verteilung statt Ringpuffer:** L1 und RTT kommen je in eine Verteilung aus 128 Fächern zu 100 µs
  (`uint16_t`, sättigend), mit Überlauffach und exaktem Maximum. Auftrag §7.3 nennt einen Ringpuffer 64.
- **Grund:** p95 gilt so über die ganze Messreihe (100 Drücke, 1000 Pings in T-L09a). Eintragen ist
  O(1), das Quantil O(128) ohne Sortieren.
- **Ablage:** Die Verteilungen liegen außerhalb des Snapshots, im Zustand stehen nur die Kennwerte.
- **Ping und L1 getrennt:** Auftrag §12.3, Vorschlag übernommen.

### 2.6 Taster, LED und L1 in Knoten-Builds

- **Taster** (LFA-03): Der lokale Taster schaltet die lokale LED **nicht**, er stößt `X_LED_BEFEHL` an.
  `l`, Dashboard und Blinktest wirken lokal (LFA-04).
- **Neue Quelle:** `Quelle::can = 5`, Name `"can"`, Wert laut Auftrag §6.
  `led_schalten(led, an, quelle, jetzt)` setzt einen Soll und bricht einen Blinktest vorher ab – wie jede
  ausdrückliche Schaltung (architektur.md §6.2).
- **L1s direkt, nur in der Schleife:** Sender und Empfänger sind derselbe Knoten, `zeitstempel_us` im
  Befehl stammt also von derselben Uhr. `zeit_us() − zeitstempel_us` nach `ledcWrite` ist dort die
  Kette ohne die Annahme „Hin- und Rückweg gleich“.
  - Ausgabe als `l1_direkt_us` und in der Zeile `led_can`.
  - Ergänzung gegenüber dem Auftrag, als Gegenprobe zu LNFA-11.

### 2.7 JSON, CLI, Flut

- **JSON:** `can`, `partner` und `latenz` stehen immer im JSON (solo: `can.aktiv = false`, sonst Nullen);
  das Schema bleibt `v = 2` (8).
- **CLI:** `c p f x` gibt es nur in CAN-Builds; `t` bekommt dort eine CAN-Zeile. Kopf und Hilfe von
  solo bleiben wortgleich (7).
- **Flut `f`:** `X_HEARTBEAT` mit 500 je Sekunde über 60 s; den Verlust zählen die Alive-Lücken, ein
  neuer Frame ist nicht nötig (5.6).

### 2.8 Signalkatalog und Werkzeuge

- **Namen** nach der Konvention von `amr_vehicle.dbc` (Auftrag §0 Regel 9; Nachrichtenmodell in
  `auswertung-k2.md` §2): Knoten und Nachrichten in UPPER_SNAKE (`KNOTEN_A`, `A_PING`), Signale in
  lower_snake (`zeitstempel_us`).
- **Attribute:**
  - `GenMsgCycleTime`, `GenMsgSendType` (`cyclic`, `event`, `cyclicAndEvent`)
  - `GenMsgStartDelayTime` (Versatz)
  - `GenMsgDelayTime` (Mindestabstand zweier Änderungssendungen)
  - `VFrameFormat` (`StandardCAN_FD` nur für 0x140/0x141 – cantools erkennt FD nur an einem Wert mit
    Endung `CAN_FD`)
- **Werkzeuge** in `tools/`, nur in `.venv/`:

  | Datei | Aufgabe | Muster in K2 |
  |---|---|---|
  | `can_modell.py` | laden, Attribute samt Vorgaben, Arten, Buslast | `can_model.py` |
  | `dbc_generieren.sh` | Generat und Katalog; vergleicht ohne die Datumszeile von cantools, schreibt nur bei echter Änderung, `--pruefen` endet mit Exit 1 | `can_generate.sh --check` |
  | `can_signalkatalog.py` | schreibt `docs/entwurf/signalkatalog.md` | `can_signalkatalog.py` |
  | `can_dbc_check.py` | zehn Schritte (10.3), Tabelle und Exit-Code, ohne pytest | T-09 |

- **Python-Kontext:** `.venv/` aus `requirements-can.txt` (transitiv mit `==` gepinnt), angelegt mit
  `make can-venv`, der fünfte Python-Kontext des Repos.
- **Makefile:** `make can` erzeugt, `make can-pruefen` prüft. `make test` schließt `can-pruefen` ein,
  weil T-L04 den Check grün verlangt; fehlt `.venv`, bricht es mit „Abhilfe: make can-venv“ ab.

## 3 Tasks

Wie Stufe 1 (architektur.md §3), mit zwei Änderungen:

| Task | Änderung in Knoten-Builds |
|---|---|
| `task_anwendung` (Core 1, Prio 4, Stack 4096) | einziger Nutzer von SPI und Treiber; die Frame-Puffer sind `static`, nicht auf dem Stack |
| `ACAN2517Handler` (Bibliothek, Prio 16, Stack 1024, ungepinnt) | angelegt, blockiert dauerhaft (2.1) |

## 4 Tick in Knoten-Builds

| # | Schritt | SPI | typisch | ungünstig |
|---|---|---|---|---|
| 0 | `laufzeit_tick` | – | < 5 µs | – |
| 1 | **CAN empfangen**: ohne Arbeit nur `digitalRead(D2)`; sonst `receive()` bis leer, höchstens `CAN_RX_JE_TICK` = 32 (Rest zählt `rx_stau`), einordnen, Befehl anwenden und quittieren, Ping beantworten | leerer Poll: INT-Register · je Frame: FIFOUA + 74 Byte + UINC | 5 µs ohne Arbeit, 40 µs leerer Poll, 150 µs je Frame | ~0,7 ms bei 4 Frames |
| 2 | Befehle aus der Queue (`x`: OPMOD 4 anfordern) | ein Byte | < 50 µs | 80 µs |
| 3 | Taster → Druck → `X_LED_BEFEHL` sofort | ein Sendeauftrag | 100 µs bei Druck | 150 µs |
| 4 | Blinken, LED ausgeben, Pegelprobe | – | < 50 µs | – |
| 5 | Partner-Tick, Zyklussender mit der Diagnose als Slot, dann Flut – in Rangfolge, höchstens 2 Sendungen je Tick (4.3; vorher Flut ≤ 2 je Tick vor dem Zyklussender) | je Frame ein Sendeauftrag | 100 µs | 300 µs |
| 6 | im Moduswechsel OPMOD je Tick; die Diagnose (CiTREC, OPMOD) alle 100 ms steht seit 4.3 in Schritt 5 | 2 Register | 60 µs | 120 µs |
| 7 | Tastgrad lesen, Snapshot, Quittungen | – | 10 µs | 20 µs |

Alle Zeiten sind [abgeleitet] aus der Zahl der SPI-Bytes bei 16 MHz samt Mutex; gemessen werden sie als
`can.max_us`, `can.max_us_1s` und `tasks.anwendung_max_us`.

- **Summe:** in der Schleife [abgeleitet] 0,2–0,4 ms je Tick, in der Flut ~0,5 ms. An die Grenze von
  1 ms (LNFA-06) kommt der Tick nur, wenn im selben Tick 4 Frames empfangen und 3 gesendet werden **und**
  die Diagnose fällig ist.
  - **Gemessen 2026-09-12 – die Summe ist zu niedrig.** Der Empfangstick nach einem Druck liest zwei Rahmen, sendet zwei und
    dauert im Median 735 µs (T-L09a F2). Geht im Drucktakt der Ping mit hinaus, liest der Empfangstick drei Rahmen und sendet
    drei. Diese Empfangsticks arbeiteten bei 3 von 3 Drücken über 1000 µs hinaus (T-L09a H6). Ob dabei die Diagnose
    dazukam, ist offen.
  - **Frist:** 1 ms gilt erst mit dem Weckruf (4.2); mit `xTaskDelayUntil` waren es ~500 µs (4.1).
- **Interruptsperre:** `taskDISABLE_INTERRUPTS` sperrt Core 1 je SPI-Zugriff für ≤ ~150 µs [abgeleitet].
  - Der Tick-Interrupt verschiebt sich um so viel; der Jitter wird gemessen.
  - Taster-Flanken können in der ISR verschmelzen. `rohflanken` ist ohnehin eine Untergrenze (README,
    „Rohflanken“).
- **Latenz:** Empfang ≤ 1 Tick nach Ankunft im Controller. L1s ≈ gut 1 ms, RTT ≈ 2 Ticks [abgeleitet];
  LNFA-11 erlaubt 3 ms Soll und 10 ms Grenze.
- **solo:** Die CAN-Haken stehen unter `#if CAN_AKTIV` und fehlen dort ganz. Zur Laufzeit wirkt nur zweierlei:
  der Zustand ist um die CAN-Blöcke größer (~300 Byte [Schätzung], eine Kopie mehr im Spinlock), und das
  JSON trägt `can.aktiv = false`.

### 4.1 Takt- und Stempeldiagnose (Nachtrag 2026-09-12)

**Anlass:** `verfehlt` stieg bei offenem Dashboard (T-L09a C1, T-L10a D1), obwohl die Arbeit je Tick unter
1 ms blieb; die Abweichung seit Start lag in allen Läufen bei 482–511 µs. `direkt` lag 345–403 µs über der
Formel (T-L09a C3).

**Befund an der Quelle** [Fakt, ESP-IDF v4.4.7 im Arduino-Kern 2.0.17]:
- `components/freertos/port/port_systick.c`, `vPortSetupTimer`: Die Systicks von Core 0 und Core 1 sind um
  eine halbe Periode versetzt („SysTick of core 0 and core 1 are shifted by half of period“), bei
  `CONFIG_FREERTOS_HZ=1000` also 500 µs. Das vorkompilierte `libfreertos.a` des Kerns referenziert den Aufruf
  `systimer_hal_counter_value_advance`.
- `components/freertos/tasks.c:3195–3216`, `xTaskIncrementTick`: Nur Core 0 zählt den Tick und macht wartende
  Tasks bereit; der Tick-Interrupt von Core 1 kehrt sofort zurück. Einen Interrupt an den anderen Kern
  (`taskYIELD_OTHER_CORE`) gibt es nur beim Wecken über ein Ereignis (`tasks.c:3821`).
- `components/freertos/tasks.c:1463–1558`, `xTaskDelayUntil`: wartet nur, solange der Weckzeitpunkt noch aussteht
  (`:1512`), und gibt das als `xShouldDelay` zurück (`:1558`).

**Drei Deutungen** [abgeleitet]; `frueh` trennt die Reihenfolge, `ohne Warten` den Überlauf:

| Deutung | Folge der Abstände | erwartet |
|---|---|---|
| Versatz: `task_anwendung` startet sonst am Tick von Core 1; ein Scheduler-Aufruf auf Core 1 in der halben Periode davor startet sie früher | ≈ 500 µs, dann ≈ 1500 µs | `frueh fremd` ≈ `verfehlt`, `ohne Warten` ≈ 0 |
| Verspätung: der Tick selbst kommt zu spät, `xTaskDelayUntil` holt auf | 1100–1500 µs, dann früh | `frueh eigen` ≈ `verfehlt` |
| Überlauf: ein Tick dauert länger als die halbe Periode bis zum nächsten Tick von Core 0, `xTaskDelayUntil` wartet nicht (Nachtrag nach T-L07 E3; der Versatz allein ergab in `solo` keinen verfehlten Tick) | W, dann 2000 µs − W, mit 500 µs < W < 900 µs | `ohne Warten` ≈ `frueh fremd` ≈ `verfehlt` |

**Umsetzung:**
- **`diag/laufzeit`:** `tick_frueh_eigen` zählt Abstände unter `TICK_FRUEH_US` = 900 µs, solange die Verspätung
  verfehlter Ticks nicht aufgeholt ist; `tick_frueh_fremd` zählt sie ohne diesen Rückstand, und ein Abstand im
  Takt löscht ihn. Dazu `ticks` und alle Abstände in einer `Verteilung` (2.5). `tick_ohne_warten` zählt Ticks, vor
  denen `xTaskDelayUntil` nicht wartete (Rückgabe `pdFALSE`).
  - Die Verteilung liegt anders als L1 und RTT im Snapshot, weil `t` sie aus `task_http` liest – rund
    280 Byte mehr je Kopie [abgeleitet aus den Feldern].
  - Ein Fach sättigt bei 65 535: die Fächer um 1000 µs nach gut einer Minute, die seltenen daneben nicht.
- **`t`** bekommt die Zeilen `Frueh` und `Abstaende` (README, „Tasks“). JSON und Karte 04 bleiben unverändert;
  `tick_verfehlt` zählt weiter wie in Auftrag 7.6.
- **`app/can_knoten`, nur in der Schleife:** Tick-Nummer und Lage im Tick für Druck (t0), Empfang (t_rx),
  `ledcWrite` (nach) und Quittung (t3), als Log-Satz `stempel_l1` nach `quittung_l1` (7). Damit lässt sich
  direkt − Formel = (a − b)/2 in Tick-Abstände und Lagen zerlegen.

**Grenzen:**
- [Einschätzung] Die Zähler zeigen, welche Folge auftritt, nicht was Core 1 geweckt hat.
- [abgeleitet] Folgt auf den langen Abstand nach einem fremden Tick sofort der nächste fremde, zählt er als eigen.
- [abgeleitet] Beim Überlauf zählt der frühe Tick als `fremd`, obwohl die eigene Überlänge ihn auslöst; `ohne Warten`
  zeigt den Anlass.

### 4.2 Weckruf per Hardware-Timer auf Core 1 (gebaut und gemessen 2026-09-12)

Entscheidung Jan 2026-09-12 nach T-L09a Durchgang 2; ändert Architektur §3 und weicht von Auftrag §5.3 ab (11).

**Anlass** [gemessen, T-L09a F1 und F2]: Die Task startet 500 µs nach dem Systick von Core 0. Jeder Tick mit mehr als
500 µs Arbeit lässt `xTaskDelayUntil` nicht warten; der Empfangstick dauert im Median 735 µs.

**Ziel:** Der Weckruf kommt von einem Hardware-Timer, dessen Interrupt auf Core 1 liegt. Als Frist gilt dann die volle
Periode von 1000 µs, unabhängig von der Phase der Systicks.

**Belege** [Fakt]:
- **Arduino-Kern 2.0.17,** `cores/esp32/esp32-hal-timer.c`:
  - `timerBegin` (`:187–209`) startet den Zähler sofort (`:206`).
  - `timerAttachInterruptFlag` (`:224–229`) meldet über `timer_isr_callback_add` an und verwirft dessen Rückgabewert.
  - Der Wrapper `timerFnWrapper` (`:216–222`) gibt immer `false` zurück und fordert selbst keinen Taskwechsel an.
- **ESP-IDF v4.4.7,** `components/driver/timer.c`:
  - `timer_isr_callback_add` (`:223–240`) meldet `timer_isr_default` an (`:234`).
  - `timer_isr_register` (`:256–268`) ruft `esp_intr_alloc_intrstatus`.
  - `timer_isr_default` (`:186–221`, `IRAM_ATTR`) ruft den Rückruf unter der Sperre der Gruppe (`:198–216`, Aufruf
    `:208`) und wechselt nur, wenn er `true` meldet (`:218–220`).
  - Das Treiberobjekt liegt im internen RAM (`:280`, `MALLOC_CAP_INTERNAL`).
- **ESP-IDF v4.4.7,** `components/esp_hw_support/include/esp_intr_alloc.h`:
  - `:129`: „The interrupt will always be allocated on the core that runs this function.“
  - `:131–132`: Mit `ESP_INTR_FLAG_IRAM` muss der Handler im IRAM liegen, sonst `ESP_ERR_INVALID_ARG`; geprüft in
    `intr_alloc.c:456`.
- **ESP-IDF v4.4.7,** `components/esp_hw_support/intr_alloc.c`:
  - `:548–553`: Interrupts ohne das Flag kommen in `non_iram_int_mask`.
  - `:782–797`: `esp_intr_noniram_disable` sperrt sie während eines Flash-Zugriffs.
- **ESP-IDF v4.4.7,** `components/freertos/tasks.c`:
  - `vTaskGenericNotifyGiveFromISR` (`:5910` ff.) meldet „höher geweckt“ nur für eine Task, die auf diesem Kern laufen
    darf und über der laufenden steht (`:5971`).
  - `ulTaskGenericNotifyValueClear` (`:6032–6053`) liest und maskiert in einem kritischen Abschnitt (`:6043–6050`).
  - `ulTaskGenericNotifyTake` (`:5476–5541`) braucht zwei (`:5484–5513`, `:5515–5538`).
- **ESP-IDF v4.4.7,** `components/freertos/port/xtensa/`:
  - `port.c:369` ff.: `portYIELD_FROM_ISR` endet in `_frxt_setup_switch` (`:382`, `:389`).
  - `portasm.S:68–73`: Diese Funktion setzt nur `port_switch_flag`.
  - `portasm.S:180`, `:210–213`: Gelesen wird die Marke in `_frxt_int_exit`, also beim Verlassen des Interrupts.
- **Name:** Die Funktion heißt `vTaskNotifyGiveFromISR` (`tools/sdk/esp32s3/include/freertos/include/freertos/task.h:2876`).
  Der Entwurf nannte `xTaskNotifyGiveFromISR`; so bricht der Bau mit „not declared in this scope“ ab [gemessen].

**Ablauf** (`src/hal/weckruf.*`):

| Schritt | wo | was |
|---|---|---|
| Einrichten | `weckruf_einrichten()` in `setup()`, also in `loopTask` auf Core 1 (Nachtrag unten; bis `1dc4fef` im ersten Durchlauf von `task_anwendung`) | `timerBegin(WECKRUF_TIMER = 0, APB-Takt / 1 MHz)` – 1 µs je Zählschritt; `timerAttachInterruptFlag(…, ESP_INTR_FLAG_IRAM)`, der Interrupt liegt auf Core 1; der Alarm bleibt aus |
| Starten | `weckruf_starten()` im ersten Durchlauf von `task_anwendung` | Task für die ISR merken; Alarm alle `TICK_MS` · 1000 µs mit Nachladen; Zähler auf 0, dann Alarm an – nur Register |
| ISR `weckruf_isr` | Core 1, IRAM | `vTaskNotifyGiveFromISR`, dann `portYIELD_FROM_ISR(hoeher)` – der Wrapper des Kerns tut es nicht |
| Tick | `weckruf_warten()` | `ulTaskNotifyValueClear(nullptr, 0)` liest, ob ein Weckruf ansteht; `ulTaskNotifyTake(pdTRUE, WECKRUF_ZEITLIMIT_MS = 2)` wartet und löscht angesammelte Weckrufe |
| Messung | `diag/laufzeit` | unverändert bis auf den Zähler `tick_zeitlimit`; `gewartet` heißt, dass beim Eintritt noch kein Weckruf anstand; `t` zeigt `Zeitlimit` in der Zeile `Frueh` |

**Beim Bau geklärt:**
- **Timer 0 der Gruppe 0 ist frei** [gemessen am ELF, Bau von `3a488a9`]:
  - Weder `solo` noch `knoten_a` linkten `timer_init`, `timer_isr_register` oder `timerBegin`.
  - Eigener Code und ACAN2517FD rufen keinen Timer auf (`grep` in `src/` und `.pio/libdeps/`).
  - `esp_timer` läuft über SYSTIMER (`qio_opi/include/sdkconfig.h:399`).
  - Die Watchdogs haben eigene Register neben `hw_timer[2]` (`soc/timer_group_struct.h:531–532`).
- **„Stand schon an“:** `ulTaskNotifyValueClear` mit der Maske 0 – ein kritischer Abschnitt statt der zwei eines
  `ulTaskNotifyTake` ohne Wartezeit. Kommt der Alarm zwischen Lesen und Warten, zählt der Tick als gewartet
  [abgeleitet]: beim Eintritt stand er noch nicht an.
- **IRAM: ja** [gemessen am ELF von `knoten_a` mit `nm` und `objdump`, `solo` gleich]:
  - Die ISR-Kette liegt zwischen `SOC_IRAM_LOW` 0x40370000 und `SOC_IRAM_HIGH` 0x403E0000 (`soc/soc.h:260–261`).
    Das sind `timer_isr_default` 0x40375680, `timerFnWrapper` 0x4037AA34, `weckruf_isr` 0x40375444,
    `vTaskGenericNotifyGiveFromISR` 0x4037F86C, `vPortEvaluateYieldFromISR` 0x4037891C und `_frxt_setup_switch`.
  - Dasselbe gilt für alle direkten Sprungziele darin: `xPortInIsrContext`, `xPortEnterCriticalTimeout`,
    `vPortExitCritical`, `uxListRemove`, `vListInsertEnd`, `taskYIELD_OTHER_CORE` und `__assert_func`.
  - `geweckt`, `p_timer_obj` und `timer_spinlock` liegen im DRAM.
  - Grund für FreeRTOS: Es kommt bis auf `port.*` und `port_common.*` nach `.iram0.text` (`qio_opi/sections.ld:183`, `:207`).
- **Zeitlimit** [abgeleitet]: 2 Systicks enden frühestens 1000 µs nach dem Blockieren, also nie vor einem pünktlichen
  Alarm.
  - Nach Ablauf macht Core 0 die Task bereit, ohne Interrupt an Core 1 (4.1); wirksam sind so bis ~2,5 ms.
  - `tick_zeitlimit` zählt diese Ticks. Schweigt der Timer ganz, ist `Zeitlimit` gleich `Ticks` – etwa wenn
    `timer_isr_callback_add` scheitert, was der Kern nicht meldet.

**Gebaut** [gemessen 2026-09-12]:
- `solo` und `knoten_a` bauen ohne Warnung (`-Werror`), Flash laut PlatformIO 856 193 bzw. 884 577 Byte.
- Tests: Unity 80/80 (neu `test_ohne_warten_weckruf`, `test_zeitlimit`), node 18/18, `can_dbc_check` 10/10.
- Geflasht von Jan: `solo` gegen 17:31, `knoten_a` gegen 17:48.

**Grenzen** [abgeleitet]:
- **Interruptsperren:** Die Sperren der Treiberaufrufe (1.1) verschieben den Timer-Interrupt nur, solange
  `task_anwendung` selbst sperrt – dann läuft sie ohnehin.
- **Mehr als 1000 µs Arbeit:** Ein solcher Tick bleibt verfehlt.
  - Der Weckruf steht dann schon an, der nächste Tick beginnt sofort (`ohne Warten`), der übernächste am nächsten
    Alarm.
  - Anders als mit `xTaskDelayUntil` folgt der frühe Abstand dem langen und zählt als `frueh eigen`
    (`test_ohne_warten_weckruf`).
- **Höhere Priorität auf Core 1:** Läuft dort eine Task über Priorität 4, etwa `arduino_events` (Architektur §3, offene
  Frage 6), fordert die ISR keinen Wechsel an (`tasks.c:5971`). Der Tick beginnt erst, wenn diese Task blockiert.

**Prüfung nach dem Bau:** T-L07 N2 (`solo`) und T-L09a Durchgang 2 (`knoten_a`) wiederholen. Erwartet sind `verfehlt 0`,
`ohne Warten 0` und `Zeitlimit 0`, solange keine Arbeit 1000 µs erreicht, und besetzte Fächer nur zwischen 900 und
1100 µs.

**Geprüft** [gemessen 2026-09-12]:
- **`solo`, T-L07 §6:** 10 min am Stück bei offenem Dashboard `verfehlt 0`, Abweichung seit Start 18 µs, Abstände max
  1017 µs. Die Zahlen zu `ohne Warten` und `Zeitlimit` gingen im letzten `t` verloren (B1); beim ersten standen beide auf 0.
- **`knoten_a`, T-L09a §7:** nach 100 Drücken und 10 min Ruhe, bei 848 s: `verfehlt 6`, `ohne Warten 15`, `Zeitlimit 0`,
  `frueh eigen 6`, `fremd 0`. Durchgang 2 hatte bei 819 s 399 verfehlt. In der Ruhe kam kein verfehlter Tick hinzu,
  in Durchgang 2 waren es 127.
- **Die sechs verfehlten** stammen aus Drücken, deren Empfangstick über 1100 µs arbeitete (T-L09a H2). Es wirkt die Grenze
  „mehr als 1000 µs Arbeit“ oben, nicht mehr die halbe Periode.
- **Stempel:** Der Quittungstick beginnt im Takt; direkt − Formel sinkt von 322 auf 205 µs (T-L09a H3).

**Nachtrag – Einrichten in `setup()`** (2026-09-12 abends, nach dem Gutachten zu T-L09a §7):
- **Anlass** [Fakt]: Das Einrichten legt Speicher an:
  - `timer_init` mit `heap_caps_calloc` (`components/driver/timer.c:280`);
  - `esp_intr_alloc_intrstatus` mit `heap_caps_malloc` (`components/esp_hw_support/intr_alloc.c:480`);
  - `timerBegin` über `addApbChangeCallback` mit `malloc` (`cores/esp32/esp32-hal-cpu.c:93`).

  Aus `task_anwendung` heraus war das Heap nach `setup()` in der HAL, gegen LNFA-08 und Auftrag §8.
- **Kern** [Fakt]: `setup()` läuft in `loopTask` auf `ARDUINO_RUNNING_CORE` (`cores/esp32/main.cpp:71`), im Board-JSON
  `-DARDUINO_RUNNING_CORE=1`. `esp_intr_alloc` legt den Interrupt auf den rufenden Kern (`esp_intr_alloc.h:129`), also bleibt
  er auf Core 1.
- **Schnitt:**
  - `weckruf_einrichten()` steht in `setup()` direkt vor `anwendung_starten()`. `timerBegin` lässt den Alarm aus
    (`esp32-hal-timer.c:200`).
  - `weckruf_starten()` im ersten Durchlauf von `task_anwendung` merkt die Task für die ISR und gibt den Alarm frei.
  - Die Aufrufe darin schreiben nur Register unter der Sperre der Timergruppe (`timer.c:82–91`, `:133–135`, `:156–158`,
    `:174–184`).
- **Stack** [Einschätzung]: Der tiefere Aufrufpfad des Einrichtens dürfte die 252 Byte erklären, die `solo` seit `1dc4fef`
  weniger frei hat (T-L07 G3). Der Rumpf der ISR läuft nicht auf dem Stack der Task: Der Port wechselt beim äußersten
  Interrupt auf einen eigenen Stack je Kern (`portasm.S:102–137`, `CONFIG_FREERTOS_ISR_STACKSIZE` 2096).
- **Gebaut** [gemessen 2026-09-12]:
  - `solo` belegt 856 225 Byte Flash, `knoten_a` 884 621 Byte; beide bauen ohne Warnung.
  - Unity 80/80, node 18/18, `can_dbc_check` 10/10.
  - Nicht geflasht.

### 4.3 Sendedeckel mit Rangfolge (gebaut 2026-09-12, nicht geflasht)

Auftrag Jan 2026-09-12 nach T-L09a H6: Synthese aus einer Lastformung und R5 (12). Der Entwurf ändert 5.7, `can/zyklus`,
`app/can_knoten` und `diag/laufzeit` und weicht von Auftrag §6 „bei Änderung sofort“ ab (11). Jan hat ihn am 2026-09-12 mit den
vier offenen Punkten freigegeben; gebaut wurde am selben Abend („Gebaut“ am Ende dieses Abschnitts).

**Anlass** [gemessen, T-L09a F2 und H6]:
- **Grundlast:** Der Empfangstick eines Drucks liest in der Schleife zwei Rahmen (Befehl, Taster) und sendet zwei (Quittung,
  LED-Status). Er dauert im Median 735 µs, 693–892 µs.
- **Zusammenfall:** Kommt ein Rahmen dazu, den der Drucktakt gesendet hat, reicht der Tick über 1000 µs – mit dem Ping bei 3 von
  3 Drücken, mit dem Heartbeat bei 1 von 2. Ein im Empfangstick zusätzlich gesendeter Planrahmen kippte ihn bei 1 von 4.
- **Kosten** [abgeleitet aus H6, grob]:
  - Ein Rahmen allein kostet samt Polls ≈ 150 µs (`Druck` +161 bis +176 µs gegen 15 µs).
  - Ein dritter Rahmen zu zweien kostet ≈ 100 µs (`Empfang` 425 gegen 326 µs).
  - Ping lesen und Pong senden kosten zusammen ≈ 230 µs.

  Die 150 µs je Frame aus Abschnitt 4 stimmen also; zu niedrig geschätzt war der Rest des Ticks.

**Ziel:** Der Empfangstick trägt nur, was L1 und RTT brauchen. Alles andere geht in einen ruhigen Tick danach, höchstens
`ZYKLUS_WEICHEN_MAX_MS` später. Ein Tick heißt *ruhig*, wenn er bis zum Beginn von Schritt 5 nichts empfangen und nichts gesendet hat.

**Rangfolge:**

| Rang | Sendung | Regel | bisher |
|---|---|---|---|
| 1 | `X_QUITTUNG`, `X_PONG` | sofort beim Empfang (Schritt 1); nie verschoben, auch nicht vom Deckel | sofort |
| 2 | `X_LED_BEFEHL` bei Druck | sofort im Drucktakt (Schritt 3); nie verschoben | sofort |
| 3 | Raster: Ping, Befehlswiederholung, Taster, LED-Status, Heartbeat, Fehler; dazu die Diagnose (CiTREC, OPMOD) als Slot ohne Rahmen | nur in einem ruhigen Tick | im Raster |
| 4 | Änderung: Taster, LED-Status, Fehler | frühestens im Tick nach dem Auslöser, dann nur in einem ruhigen Tick; Mindestabstand 10 ms wie bisher | sofort |
| 5 | Flut-Heartbeats | was vom Deckel bleibt; `flut_soll` holt nach | ≤ 2 je Tick |

- **Deckel:** `CAN_TX_JE_TICK` = 2 Sendungen je Tick über alle Ränge.
  - Rang 1 und 2 zählen mit, gehen aber immer.
  - Rang 3 bis 5 senden nur, solange der Zähler unter 2 liegt, in dieser Reihenfolge.
  - Die Diagnose zählt als eine Sendung [Einschätzung: zwei Register lesen kostet an SPI-Bytes etwa so viel wie ein
    Sendeauftrag].
- **Schranke:** Nach `ZYKLUS_WEICHEN_MAX_MS` = 5 gilt für Rang 3 und 4 nur noch der Deckel. Ohne Schranke ließe eine Flut des
  Partners in 2b den Plan verhungern [Einschätzung]. Die 5 ms liegen über der längsten Kette nach einem Druck (unten) und unter
  dem Abstand der Slots von 10 ms.
- **Abweichung vom Gutachten:** Dort steht für Rang 4 „immer einen Tick hinter dem Auslöser“. Wörtlich genommen ginge der Taster
  aus dem Drucktakt im Empfangstick hinaus. Der Empfangstick trüge dann 1 RX und 2 TX, nicht 1 und 1. Deshalb wartet Rang 4 hier
  auch auf einen ruhigen Tick.

**Ablauf in der Schleife** [abgeleitet], Rahmen je Tick als RX / TX:

| Tick | Druck ohne Planrahmen, bisher | … mit Rangfolge | Druck bei fälligem Ping, bisher | … mit Rangfolge |
|---|---|---|---|---|
| P (Druck) | 0 / 2 – Befehl, Taster | 0 / 1 – Befehl | 0 / 3 – Befehl, Ping, Taster | 0 / 1 – Befehl |
| R (Empfang) | 2 / 2 – Quittung, LED-Status; LEDC | 1 / 1 – Quittung; LEDC | 3 / 3 – Quittung, Pong, LED-Status; LEDC | 1 / 1 – Quittung; LEDC |
| R+1 | 2 / 0 | 1 / 0 | 3 / 0 | 1 / 0 |
| R+2 | – | 0 / 2 – Taster, LED-Status | – | 0 / 2 – Ping (3 ms nach dem Raster), Taster |
| R+3 | – | 2 / 0 | – | 2 / 1 – Pong |
| R+4, R+5 | – | – | – | 1 / 0, dann 0 / 1 – LED-Status |

- **Beide Abläufe:** Kein Tick trägt mehr als 2 RX und 2 TX, und keine Sendung wartet länger als 4 ms. Für alle Versätze
  prüft das der Host-Test.
- **Ping im Drucktakt beantwortet (Lage 1):** Der Empfangstick liest den Pong mit und trägt 2 RX und 1 TX – weniger als heute
  die Grundlast.
- **Dauer:** Der Empfangstick kommt auf rund 500–550 µs [abgeleitet: Grundlast ohne einen gelesenen und einen gesendeten
  Rahmen].

**Was bleibt** [Fakt]:
- **Quittung und Pong** gehen im Tick ihres Empfangs hinaus (Rang 1).
- **Ping-RTT:** Der Ping trägt den Zeitstempel seiner tatsächlichen Sendung (`can_knoten.cpp:324`). Weicht er, verfälscht das die
  RTT nicht.
- **Raster:** `zyklus_gesendet` rückt `naechst_ms` um die Periode vor (`zyklus.cpp:80–85`). Ein Slot, der weicht, kommt beim
  nächsten Mal wieder am alten Versatz – er holt nichts nach und driftet nicht.
- **DBC:** Perioden, Versatz und Mindestabstand bleiben, `can_dbc_check` ändert sich nicht.
- **Dashboard:** Es liest den Snapshot, nicht die Rahmen.

**Was sich ändert** [abgeleitet]:
- **L1 und RTT werden kürzer, nicht gleich.** Befehl und Quittung liegen jeweils ohne den zweiten Rahmen in ihrem Tick. Erwartet:
  - `Empfang` und `Quittung` rund 150–230 µs statt 326 und 310 µs (T-L09a 7.3);
  - RTT rund 2140–2220 µs statt im Median 2296 µs;
  - direkt − Formel rund 110–150 µs statt 205 µs (Formel aus H3).
- **Später beim Partner:** Taster, LED-Status und Fehler kommen dort 2–5 ms später an.
- **Diagnose:** Sie bekommt einen eigenen Versatz von 5 ms. Heute läuft sie zuerst im Starttick des Plans
  (`can_knoten.cpp:371`, `:480–483`) und fällt damit auf den Ping, bis ein übersprungener Millisekundenwert sie verschiebt.

**2b und 3** [abgeleitet]:
- **Empfänger B:** B liest den Befehl von A allein, weil A den Taster zurückstellt. Ungünstig fällt ein Planrahmen von A in
  denselben Tick. Mit dem Ping sind das 2 RX und 2 TX (Quittung, Pong) – so viel wie heute die Grundlast der Schleife.
  - **Nachtrag 2026-09-16:** Das gilt nur, wenn alle Rahmen eines Ticks von A beim nächsten Tick von B ankommen. Bei
    geteilter Lage kommen die Rahmen aus Schritt 5 einen Tick später als die aus Schritt 1–3; der Empfangstick trägt dann bis
    zu 3 RX, mit Flut von A bis zu 4. TX bleibt bei 2. Gemessen am Host in `test_zwei_knoten` (`stufe-2b.md` §4 und „Gebaut“).
- **Stufe 3:** `X_DIAGNOSE` (FD, 64 Byte, 1 s) ist Rang 3.
  - **Nachtrag 2026-09-16:** gebaut als Slot `diagnose_fd`, fällig nur im Format FD; ohne FD bleiben die Zahlen gleich
    (`stufe-3.md` §9 und §17).

**Schnitt** (LNFA-10: `app/can_knoten.cpp` hat 487 Zeilen):
- **`can/zyklus`** (hostfähig) hält den Tick: empfangen, gesendet, ruhig.
  - `zyklus_tick_beginnen(z, jetzt_ms)` am Anfang von Schritt 1, auch wenn der Empfang ausfällt.
  - `zyklus_empfangen(z, n)` nach dem Empfang; `zyklus_sendung(z)` je gelungene Sendung aus `senden()`.
  - `zyklus_runde(z)` am Anfang von Schritt 5 legt „ruhig“ fest. Vor Schritt 5 senden nur Rang 1 und 2, eine eigene Kennung
    brauchen sie deshalb nicht.
  - `zyklus_aendern(z, slot, jetzt_ms)` merkt „frühestens ab jetzt_ms + 1“.
  - `zyklus_faellig` prüft Rang, Deckel und Schranke; `zyklus_frei(z)` nennt den Rest des Deckels für die Flut.
  - `Slot::diagnose` ohne Rahmen, Periode `CAN_DIAGNOSE_MS`, Versatz 5 ms.
- **`app/can_knoten`:** `diagnose_ms` entfällt. Schritt 5 in der Folge Raster und Änderungen, Diagnose, Flut – heute steht die
  Flut vor dem Zyklussender (`:478–479`). Die Zeilenzahl bleibt etwa gleich [Schätzung].
- **`diag/laufzeit`:** die Zusätze unten.

**Zusätze in derselben Firmware** (Gutachten zu T-L09a H4):
- **`ohne_warten_ms`:** Laufzeit des letzten Ticks, der ohne Warten begann, also direkt nach einer Überlänge (4 Byte).
- **`anwendung_max_ms`:** Laufzeit des Ticks mit der längsten Arbeit seit Start (4 Byte). `laufzeit_tick` merkt dazu
  `jetzt_ms`; die Signatur von `laufzeit_arbeit` bleibt.
- **Vorschlag, `anwendung_max_rx` und `anwendung_max_tx`:** die Rahmen dieses Ticks (je 1 Byte). Das prüft die Rangfolge
  am Board direkt.
- **`t`:** eine Zeile mehr, `Zuletzt    ohne Warten bei … s; laengste Arbeit … us bei … s (rx …, tx …)`. JSON und
  Karte 04 bleiben.

**Grenzen** [abgeleitet]:
- **Unerklärte Mehrarbeit:** Bei den Zählern 37, 39 und 85 (T-L09a H6) liegt sie vor Schritt 3 im Drucktakt und vor dem Befehl
  im Empfangstick; dort greift die Rangfolge nicht.
  - Die Diagnose scheidet aus, sie läuft erst in Schritt 6.
  - Kandidaten [Einschätzung]: die ISR der USB-Schnittstelle auf Core 1 (`Serial` ist `HWCDC`, `esp_intr_alloc` in
    `HWCDC.cpp:346`, aufgerufen aus `setup()`) oder `arduino_events`. Im Fenster standen allerdings keine WLAN-Ereignisse,
    nur 152 Live-Abrisse und -Aufbauten während der Drücke.
  - Die Zusätze zeigen, ob ein solcher Tick wieder der längste ist.
- **Empfang bleibt unverschiebbar:** Was ankommt, wird gelesen (`CAN_RX_JE_TICK` bleibt 32). Ein Partner kann den Empfangstick
  also weiter belasten.

**Tests** (Unity):
- **`test_zyklus`:**
  - Änderung frühestens im nächsten Tick und nur ruhig; Raster nur ruhig; Deckel 2, Rang 1 und 2 darüber hinaus.
  - Schranke: Bei dauerndem Empfang (Flut) gehen Raster und Änderung spätestens nach 5 ms.
  - Das Raster bleibt nach dem Weichen am alten Versatz.
  - Schleife auf dem Host: Ein Rahmen aus Tick τ kommt in τ + 1 an, aus dem Befehl wird eine Quittung, aus dem Ping ein Pong.
    Geprüft wird ein Druck bei jedem Versatz 0–99 ms, je 300 ms lang.
    - Quittung und Pong nie verschoben.
    - Im Empfangstick höchstens 2 RX und 1 TX, genau 1 und 1, wenn der Drucktakt nichts beantwortet hat.
    - Je Tick höchstens 2 Sendungen.
    - Keine Änderung verloren, jede binnen 5 ms gesendet.
  - Die bestehenden Tests zu „Änderung sofort“ gehen auf „nächster ruhiger Tick“.
- **`test_laufzeit`:** beide Stempel und die Rahmenzahl beim neuen Maximum.

**Prüfung nach dem Bau:** ein Firmwarestand für alle Messungen: T-L07 vollständig, T-L08a/b, T-L09a und T-L10a. T-L07 braucht
`solo`, die übrigen brauchen `knoten_a` – es sind also zwei Flashes desselben Commits. Die Vorlagen stehen in `docs/messungen/`.
- **T-L09a:** über 100 Drücke und 10 min Ruhe `verfehlt 0` und `ohne Warten 0`; Arbeit je Tick max unter 1000 µs; besetzt nur
  900–1100 µs; die Stempel wie unter „Was sich ändert“.
- **T-L10a:** 30 000 gesendet und empfangen, `tick_verfehlt +0`.

**Freigabe** (Jan, 2026-09-12) – alle vier Punkte wie vorgeschlagen:
1. Rang 4 wartet auf einen ruhigen Tick – nicht genau einen Tick hinter dem Auslöser wie im Gutachten.
2. Schranke `ZYKLUS_WEICHEN_MAX_MS` = 5.
3. Diagnose als Rang 3 mit eigenem Versatz von 5 ms.
4. Rahmenzahl des längsten Ticks (2 Byte) zusätzlich zu den beiden Stempeln.

**Beim Bau festgelegt:**
- **Schnittstelle** (`src/can/zyklus.h`): wie im Schnitt oben, mit drei Abweichungen.
  - `zyklus_tick_beginnen(z)` braucht keine Zeit.
  - `zyklus_faellig` meldet `Faellig::nein`, `raster` oder `aenderung`.
  - Die Rangfolge steht im hostfähigen Kern: `zyklus_naechster(z, jetzt_ms, slot)` nennt erst alle Raster, dann die Änderungen,
    je in der Folge von `Slot`. `app/can_knoten` ruft ihn, bis nichts mehr hinaus darf. So prüft der Host-Test dieselbe Reihenfolge
    wie das Target.
- **„Frühestens im nächsten Tick“** rechnet in Millisekunden: `zyklus_aendern` merkt `jetzt_ms + 1`. Fallen zwei Ticks in dieselbe
  Millisekunde, wartet die Änderung einen Tick länger [abgeleitet].
- **Schranke:** Sie zählt ab der Fälligkeit – im Raster ab dem Takt, bei einer Änderung ab dem Tick nach dem Auslöser, frühestens ab
  dem Ende des Mindestabstands. Eine zweite Meldung derselben offenen Änderung verschiebt sie nicht.
- **Raster trägt die Änderung:** Geht ein Slot im Raster hinaus, während für ihn eine Änderung offen ist, gilt sie als gesendet. Der
  Rahmen trägt den neuen Zustand, und der Mindestabstand beginnt – wie bisher.
- **Befehl bei Druck misslungen** (`tx_voll`): Die Änderung bleibt offen und folgt als Rang 4.
- **Deckel:**
  - Er zählt gelungene Sendungen (`zyklus_sendung` in `senden()`) und die Diagnose (`zyklus_gesendet` mit `Slot::diagnose`).
  - `FLUT_JE_TICK` entfällt; die Flut sendet, solange `zyklus_frei` > 0.
- **Nach einem Moduswechsel** beginnt der Plan neu, und eine offene Änderung darf sofort.
- **Stempel** (`diag/laufzeit`):
  - `laufzeit_tick` merkt `tick_ms`, bei einem Tick ohne Warten auch `ohne_warten_ms`.
  - `laufzeit_rahmen(lauf, rx, tx)` meldet am Ende von Schritt 5 die Rahmen des Ticks, gesättigt auf 255.
  - `laufzeit_arbeit` übernimmt beim neuen Maximum `anwendung_max_ms`, `anwendung_max_rx` und `anwendung_max_tx`; bei gleicher Dauer
    bleibt der erste Tick.
  - In `solo` bleiben rx und tx 0.
- **`t`:** nach `Anwendung` die Zeile `Zuletzt    ohne Warten bei … s; laengste Arbeit … us bei … s (rx …, tx …)`.
  - `keiner` steht dort, solange kein Tick ohne Warten begann.
  - In `solo` fehlt der Teil in Klammern.

**Gebaut** [gemessen 2026-09-12]:
- **Bau:** `solo` 856 581 Byte Flash, RAM 65 744 Byte; `knoten_a` 885 437 Byte Flash, RAM 68 432 Byte; beide ohne Warnung
  (`-Werror`). `app/can_knoten.cpp` hat 489 Zeilen (LNFA-10).
- **Tests:** Unity 87/87, node 18/18, `can_dbc_check` 10/10.
  - Neu in `test_zyklus`: `test_ruhig`, `test_rangfolge_und_deckel`, `test_schranke`, `test_schranke_nach_abstand`,
    `test_raster_bleibt` und `test_schleife`.
  - Neu in `test_laufzeit`: `test_zuletzt`.
- **Schleife auf dem Host** (`test_schleife`), ein Druck bei jedem Versatz 0–99 ms:
  - Der Empfangstick sendet nur die Quittung und liest nur, was der Drucktakt sandte. Zwei Rahmen liest er allein bei Versatz 1:
    Dort beantwortet der Drucktakt den Ping aus Lage 0.
  - Kein Tick belegt mehr als 2 Plätze. Die längste Wartezeit einer Sendung beträgt 4 ms, und keine Änderung geht verloren.
  - Die Tabelle „Ablauf in der Schleife“ stimmt Tick für Tick: bei Versatz 60 ohne Planrahmen, bei Versatz 0 mit fälligem Ping.
- **Gegenprobe:** Gilt jeder Tick als ruhig, scheitern 5 Tests, darunter `test_schleife` mit 2 statt 1 Sendung im Empfangstick. Ohne
  Deckel scheitern 3, auch hier `test_schleife`. Danach ist die Quelle wiederhergestellt (`cmp`).
- **Nicht geflasht.**

## 5 Automaten

### 5.1 Fern-LED, Sender (`app/kreuz`)

| Zustand | Ereignis | Bedingung | nach | Ausgang |
|---|---|---|---|---|
| – | entprellte Druckflanke, `t0 = zeit_us()` | – | offen | `soll = partner.led bekannt ? !partner.led.soll : true`; `zaehler++` (nach 255 folgt 1, 0 heißt „kein Befehl“); `X_LED_BEFEHL` sofort (im Moduswechsel danach); Log `taster_kreuz` |
| offen | Quittung | `zaehler` und `echo` gleich dem offenen Befehl | – | `rtt = t3 − echo` (Differenz in `uint32`), `l1 = (rtt − intern)/2 + intern`, bei `intern > rtt` gilt `rtt`; Verteilung; `> L1_DEADLINE_US` → `deadline_verfehlt++`; Log `quittung_l1`; `aenderung_nr++` |
| jeder | Quittung | anderer Zähler oder nicht offen | unverändert | `quittung_fremd++` |
| – | Zyklus 100 ms | – | – | letzten Befehl mit demselben Zähler wiederholen; vor dem ersten Druck mit Zähler 0 |

### 5.2 Fern-LED, Empfänger, Ping/Pong

| Ereignis | Bedingung | Ausgang |
|---|---|---|
| Partner-`LED_BEFEHL`, `t_rx = zeit_us()` beim Empfang | `zaehler ≠ 0` und `zaehler ≠ quittiert` | `led_schalten(soll, can)` → LEDC → `quittiert = zaehler` → `intern = zeit_us() − t_rx` → `X_QUITTUNG{zaehler, echo, intern}` sofort; in der Schleife `l1_direkt = zeit_us() − zeitstempel_us`; Log `led_can` |
| dasselbe | sonst | nichts – Wiederholungen überschreiben keine lokale Schaltung |
| Partner-`PING` | – | `X_PONG{echo, folge, intern}` sofort |
| Partner-`PONG` | Folge unter den letzten `PONG_FENSTER` = 8 gesendeten | RTT in die Verteilung, `pongs++` |
| Partner-`PONG` | sonst | `pong_fremd++` |
| Partner-`TASTER`, `LED_STATUS`, `FEHLER` | – | übernehmen; geänderter Taster oder geänderter LED-Soll → `aenderung_nr++` |

### 5.3 Partner

| von | Ereignis | nach | Ausgang |
|---|---|---|---|
| unbekannt | Heartbeat | lebt | Basis `alive`, `letzter_hb_ms`; Log `partner_lebt`; `aenderung_nr++` |
| lebt | Heartbeat | lebt | `verpasst += (alive − letzt − 1) & 0xFF` (gleicher Alive: keine Lücke); `alive_empfangen++` |
| lebt, abwesend | Heartbeat mit kleinerer `laufzeit_s` | lebt | Neustart des Partners: `neustarts++`, `quittiert = 0` – sonst ginge sein erster Befehl verloren, wenn er den zuletzt quittierten Zähler trägt; keine Lücke |
| lebt | Tick, `jetzt − letzter_hb_ms ≥ PARTNER_TIMEOUT_MS` = 500 (LFA-07) | abwesend | `timeouts++`; Log `partner_abwesend`; `aenderung_nr++`; die LED bleibt |
| unbekannt | Tick, `jetzt − erwartet_ms ≥ PARTNER_TIMEOUT_MS`; die Frist beginnt im ersten Tick und mit jedem fertigen Moduswechsel | abwesend | **ohne** `timeouts++` – ausgefallen ist nichts, was nie gehört wurde; Log `partner_abwesend` mit „ohne ersten Heartbeat“; `aenderung_nr++`; die LED bleibt (Nachtrag 2026-09-12, T-L08a B5) |
| abwesend | Heartbeat | lebt | neue Basis ohne `verpasst` (die Pause zählt `timeouts`); Log |
| jeder | Moduswechsel fertig | unbekannt | ohne `timeouts++`; `erwartet_ms = jetzt` |

### 5.4 Moduswechsel `x`

Folge Normal → Schleife extern → Schleife intern → Normal (LFA-12). Kein `end()/begin()`: `begin()`
wartet bis 10 ms mit `delay` und legt Speicher an, `end()` wartet bis 2 ms mit gesperrten Interrupts
(CPP:528–577).

| Zustand | Ereignis | Bedingung | nach | Aktion |
|---|---|---|---|---|
| stabil | Befehl `can_modus` | `begin() ≠ 0` | stabil | Quittung `nicht_bereit` |
| stabil | dasselbe | Flut läuft oder im Nachlauf | stabil | Quittung `laeuft_schon` |
| stabil | dasselbe | bereit | konfig_warten | `ziel = naechster(modus)`; Polls und Senden aus; OPMOD 4 anfordern |
| konfig_warten | Tick | OPMOD = 4 | ziel_warten | OPMOD des Ziels anfordern |
| konfig_warten | Tick | `MODUS_PHASE_MS` = 50 um | stabil | altes OPMOD anfordern; `modus_zeit++`; Quittung `zeit`; Log FEHLER |
| ziel_warten | Tick | OPMOD = Ziel | stabil | `modus = ziel`, `schleife` setzen; Partner und Statistik neu, rx/tx/tx_voll/rx_stau/rx_fremd 0, neue Basis für den Hardware-Überlauf; Polls und Senden an; Quittung `ok`; Log; `aenderung_nr++` |
| ziel_warten | Tick | 50 ms um | stabil | Zustand konfig bleibt sichtbar; `modus_zeit++`; Quittung `zeit`; Log FEHLER |
| konfig_warten, ziel_warten | Befehl `can_modus` | – | unverändert | Quittung `laeuft_schon` |

Die CLI wartet `MODUS_QUITTUNG_MS` = 150 auf die Quittung. Im Configuration-Modus leert der Controller
seine FIFOs und nimmt TEC/REC zurück [erwartet, Datenblatt MCP2518FD prüfen]; Frames im Treiberpuffer
gehen danach unverändert an den Controller – deshalb `ThreeAttempts` und das Pong-Fenster.

### 5.5 CAN-Zustand

Alle `CAN_DIAGNOSE_MS` = 100 und nach jedem Wechsel; OPMOD aus CiCON, CiTREC aus `errorCounters()`.
Die erste zutreffende Zeile gilt:

| Bedingung | Zustand |
|---|---|
| `begin() ≠ 0`, Wechsel läuft oder OPMOD = 4 | konfig (TXBO wird hier nicht gewertet) |
| TXBO (Bit 21) | bus_off |
| Bits 16–20 (EWARN, RXWARN, TXWARN, RXBP, TXBP) oder OPMOD = 7 | eingeschraenkt |
| sonst | normal |

- **Zustand wechselt:** Log `can_zustand`, `aenderung_nr++`, `X_FEHLER` sofort.
- **OPMOD weicht ab:** Weicht OPMOD außerhalb eines Wechsels vom Soll ab, gilt „eingeschraenkt“, dazu
  eine Log-Zeile.
- **Normal mit einem Knoten** fehlt die Bestätigung: TEC steigt bis zur Fehlerpassivität [erwartet] –
  ein Befund, kein Fehler (T-L08a).

### 5.6 Flut `f`

| Zustand | Ereignis | Bedingung | nach | Aktion |
|---|---|---|---|---|
| aus | Befehl `flut(1)` | nicht bereit oder Wechsel läuft | aus | Quittung `nicht_bereit` |
| aus | dasselbe | bereit | läuft | Basiswerte merken; Heartbeat-Slot aus; `aenderung_nr++`; Quittung `ok` |
| läuft | Tick | `gesendet < flut_soll(t)` | läuft | so viele `X_HEARTBEAT` (Alive++), wie der Deckel nach Rang 1 bis 4 übrig lässt, höchstens 2 (4.3; vorher `FLUT_JE_TICK` = 2) – Erfolg `gesendet++`, sonst `tx_voll++` |
| läuft | Diagnose | – | läuft | `tec_max`, `bus_off` merken |
| läuft | 60 s um oder Befehl `flut(0)` | – | nachlauf | Heartbeat-Slot an; Quittung `ok` |
| läuft, nachlauf | Befehl `can_modus` | – | unverändert | Quittung `laeuft_schon` |
| nachlauf | Tick | `FLUT_NACHLAUF_MS` = 100 um | aus | Bilanz; Log `flut_ende1/2`; `aenderung_nr++` |

- **`flut_soll(t)`** = min(vergangen · 500 / 1000, 30 000) (LNFA-05, -12).
- **Nachtrag 2026-09-16 (Stufe 2b):** Die Bilanz aus den Partnerzählern gilt nur in der Schleife. Mit zwei Knoten rechnet der
  Empfänger über das Flag `flut` im Heartbeat ab, der Sender nennt nur seine Seite (`stufe-2b.md` §5). Der Automat oben steht
  seit `def995a` in `app/flut`.
- **Verlust** = (gesendet − empfangen) / gesendet. `empfangen` zählt `alive_empfangen` im Partner-Automaten;
  in der Schleife sind Sender und Empfänger derselbe Knoten.
- **Grenze LNFA-12:** ≤ 0,1 %, also ≤ 30 von 30 000.
- **RTT:** Die Pings laufen weiter (10 je Sekunde); ihre Statistik setzt die Flut nicht zurück.

### 5.7 Zyklussender (`can/zyklus`)

- **Fälligkeit** je Slot:
  `(aenderung && jetzt − letzte_aenderung ≥ abstand) || jetzt − letzte ≥ periode`, Vergleiche wrap-sicher.
- **Mindestabstand** `GenMsgDelayTime` = 10 ms: gilt nur zwischen zwei Änderungssendungen. Eine zyklische
  Wiederholung kurz vorher verzögert eine Änderung nicht – sonst verlöre LNFA-11 bis zu 10 ms.
- **Versatz** `GenMsgStartDelayTime` gegen den Start des Plans: Ping 0, LED_BEFEHL 10, TASTER 20,
  LED_STATUS 30, HEARTBEAT 40, FEHLER 50 ms. So kommt höchstens ein zyklischer Frame je Tick.
- **Pause:** Im Moduswechsel pausiert der Sender; danach beginnt der Plan neu.
- **Rangfolge und Deckel** (4.3, gebaut): Die Fälligkeit oben gilt nur noch in einem ruhigen Tick oder nach 5 ms Weichen, und nur,
  solange der Deckel Platz hat. Eine Änderung darf frühestens im Tick nach ihrem Auslöser.
- **Diagnose:** ein Slot ohne Rahmen, Periode `CAN_DIAGNOSE_MS` = 100, Versatz `CAN_DIAGNOSE_VERSATZ_MS` = 5 ms.

## 6 Signalkatalog `src/can/lab_can.dbc`

Die Tabelle nennt die Nachrichten von Knoten A, B spiegelt sie. Byteordnung Intel, alle Signale ohne
Vorzeichen, Faktor 1; die Bitbreiten nach Auftrag §6, die Lage ist eine Festlegung dieses Entwurfs
(möglichst bytebündig). Den vollständigen Katalog erzeugt `make can` nach `docs/entwurf/signalkatalog.md`.

| A | B | Nachricht | DLC | Sendeart | Zyklus, Versatz | Signale (Startbit, Länge) |
|---|---|---|---|---|---|---|
| 0x080 | 0x082 | `X_PING` | 8 | cyclic | 100, 0 ms | `zeitstempel_us` 0,32 · `folge` 32,8 |
| 0x083 | 0x081 | `X_PONG` | 8 | event | – | `echo_zeitstempel_us` 0,32 · `folge` 32,8 · `intern_us` 40,16 |
| 0x100 | 0x110 | `X_LED_BEFEHL` | 8 | cyclicAndEvent | 100, 10 ms | `soll` 0,1 · `zaehler` 8,8 · `zeitstempel_us` 16,32 |
| 0x101 | 0x111 | `X_TASTER` | 8 | cyclicAndEvent | 100, 20 ms | `gedrueckt` 0,1 · `betaetigungen` 8,16 · `rohflanken` 24,16 · `druckdauer_ms` 40,16 |
| 0x102 | 0x112 | `X_LED_STATUS` | 8 | cyclicAndEvent | 100, 30 ms | `soll` 0,1 · `blinkt` 1,1 · `hell_prozent` 8,7 [0–100] · `hz_stufe` 16,2 [0–2] · `quelle` 18,3 [0–5] · `seit_ms` 24,16 |
| 0x103 | 0x113 | `X_QUITTUNG` | 8 | event | – | `zaehler` 0,8 · `echo_zeitstempel_us` 8,32 · `intern_us` 40,16 |
| 0x120 | 0x121 | `X_HEARTBEAT` | 8 | cyclic | 100, 40 ms | `alive` 0,8 · `laufzeit_s` 8,24 · `zustand` 32,3 · `fd` 35,1 · `stufe` 36,2 |
| 0x130 | 0x131 | `X_FEHLER` | 8 | cyclicAndEvent | 1000, 50 ms | `tec` 0,8 · `rec` 8,8 · `bus_off` 16,1 · `rx_ueberlauf` 24,8 · `deadline_verfehlt` 32,16 · `partner_timeout` 48,8 |
| 0x140 | 0x141 | `X_DIAGNOSE` (FD, Stufe 3) | 64 | cyclic | 1000, 60 ms | `heap_frei` 0,32 · `heap_min` 32,32 · `tick_max_us` 64,32 · `http_max_us` 96,32 · `rtt_p50_us` 128,16 · `rtt_p95_us` 144,16 · `rtt_max_us` 160,16 · `bau_kennung_1` 176,64 · `bau_kennung_2` 240,64 |

- **Werte:** `quelle` 0 start · 1 taster · 2 befehl · 3 dashboard · 4 blinktest · 5 can (Auftrag §6);
  `hz_stufe` 0 = 100 Hz · 1 = 1 kHz · 2 = 5 kHz (Auftrag §12.2). Code 0 kommt seit 2026-09-12 nicht mehr vor: 100 Hz ist
  keine Stufe mehr (`architektur.md` §13).
- **`zustand` im Heartbeat** ist OPMOD (CiCON, 3 Bit): 0 normal_fd · 1 sleep · 2 schleife_intern ·
  3 nur_hoeren · 4 konfiguration · 5 schleife_extern · 6 normal_classic · 7 eingeschraenkt. Der Partner
  sieht so, ob der andere in der Schleife steht; den Fehlerzustand trägt `X_FEHLER`.
- **`bau_kennung_1/2`** tragen je 8 ASCII-Byte, little endian – die DBC kennt keinen Text.
- **Sättigung:** Werte über der Signalbreite sättigen beim Packen (`betaetigungen`, `rohflanken`,
  `druckdauer_ms`, `seit_ms`, `intern_us`, `deadline_verfehlt`).

### 6.1 ID-Abbildung in der Schleife (Auftrag §3)

In der Schleife liest der Knoten eine **eigene** Kennung als die Kennung derselben Art vom Partner:

| Art | A sendet → gelesen als | B sendet → gelesen als |
|---|---|---|
| PING | 0x080 → 0x082 | 0x082 → 0x080 |
| PONG | 0x083 → 0x081 | 0x081 → 0x083 |
| LED_BEFEHL … QUITTUNG | 0x100–0x103 → 0x110–0x113 | 0x110–0x113 → 0x100–0x103 |
| HEARTBEAT | 0x120 → 0x121 | 0x121 → 0x120 |
| FEHLER | 0x130 → 0x131 | 0x131 → 0x130 |

- **Einordnung:** Kennungen des echten Partners zählen in der Schleife als `rx_fremd` – dort dürfte kein
  zweiter Knoten senden. Ohne Schleife gilt umgekehrt: Partner-IDs → Partner, eigene IDs → `rx_fremd`.
- **FD-Nachrichten und fremde Kennungen:** 0x140/0x141 im Classic-Build und unbekannte Kennungen werden
  verworfen.
- **Wo die Abbildung sitzt:** in `can/signale`, nicht im Adapter (Auftrag §7.4).

### 6.2 Buslast [abgeleitet]

- **Rahmenlänge:** Ein Classic-Datenrahmen mit 11-Bit-Kennung und n Datenbyte ist höchstens
  47 + 8n + ⌊(33 + 8n)/4⌋ Bit lang, Zwischenraum und Stopfbits eingeschlossen (Davis u. a., Real-Time
  Systems 35, 2007). Bei n = 8 sind das 135 Bit.
- **Frames je Knoten:** 51 zyklische je Sekunde (fünfmal 10, einmal 1), dazu 10 Pongs als Antwort.

| Betrieb | Frames/s | Bit/s | bei 500 kbit/s |
|---|---|---|---|
| zwei Knoten, normal | 122 | 16 470 | 3,3 % |
| ein Knoten, Schleife | 61 | 8 235 | 1,6 % |
| ein Knoten, Schleife, Flut | 561 | 75 735 | 15,1 % |
| zwei Knoten, Flut eines Knotens | 622 | 83 970 | 16,8 % |

Auftrag §5.2 nennt ≈ 120 Frames/s und ≈ 3 %. `can_dbc_check` rechnet die Werte aus der DBC nach und
verlangt normal < 5 % und mit Flut < 30 %.

## 7 Befehle, Quittungen, Log-Sätze, CLI

**Befehle** (zusätzlich zu architektur.md §5):

| `typ` | Sender | `wert` | Wirkung | Ergebnis |
|---|---|---|---|---|
| `can_modus` | CLI `x` | – | 5.4 | ok · `laeuft_schon` · `nicht_bereit` · `zeit` |
| `flut` | CLI `f` | – | startet den Flut-Test; läuft er schon, bricht er ab (5.6) | ok · `nicht_bereit` |

`Ergebnis` bekommt `nicht_bereit = 4`; die HTTP-API bildet ihn nicht ab (keine neuen Routen).

**Log-Sätze:** `LogSatz` bekommt das Feld `d`. Die Zeilen sind ASCII:

| `typ` | Zeile |
|---|---|
| `taster_kreuz` | `Taster gedrueckt    #n      Rohflanken r  -> Partner-LED an (Zaehler z)` |
| `led_can` | `LED an (CAN, Zaehler z, intern u us)` – in der Schleife dazu `, seit Druck d us` |
| `quittung_l1` | `Quittung Zaehler z: L1 x us, RTT y us, intern u us` bzw. mit `-- UEBER 10 ms` |
| `stempel_l1` | nur in der Schleife, nach `quittung_l1`: `Stempel Zaehler z: Druck +x us, Empfang +r us (Tick +k), ledcWrite +n us, Quittung +s us (Tick +m)` – Lagen im Tick, k und m in Ticks (4.1) |
| `partner_lebt` | `Partner lebt (Alive a)` |
| `partner_abwesend` | `Partner abwesend nach 500 ms -- Timeouts n, LED bleibt` |
| `can_modus` | `CAN Modus Schleife intern (nach n ms)` bzw. `CAN FEHLER: Modus ... ohne Antwort binnen 50 ms, OPMOD o` |
| `can_zustand` | `CAN Zustand normal -> eingeschraenkt (TEC t, REC r)` |
| `flut_ende1` | `Flut Ende: gesendet g, empfangen e, Luecken l, rx_ueberlauf u` |
| `flut_ende2` | `Flut Ende: tx_voll v, rx_stau s, tick_verfehlt +t, TEC max m, Bus-Off nein` |

Nachtrag 2026-09-16: `flut_ende1` außer der Schleife ohne empfangen und Lücken; dazu `flut_partner_beginn`, `flut_partner1/2`,
`stempel_druck` und `stempel_befehl` (`stufe-2b.md` §5.3 und §6).

**Kopf der Knoten** (solo wortgleich wie bisher):

```text
=== Knoten A -- XIAO ESP32S3 mit MCP2518FD (CAN 500 kbit/s), LED an D0 (PWM), Taster an D1, Dashboard ueber WLAN ===
...
CAN        MCP2518FD begin 0x00000000 ok, 500000 bit/s Classic, SPI D8/D9/D10 CS D3, INT D2 gepollt, Modus Schleife extern
```

Bei einem Fehler nennt die Zeile alle gesetzten Bits mit Namen, etwa
`CAN        FEHLER begin 0x00010000: RequestedModeTimeOut -- 5 V am Modul, SPI-Leitungen, Quarz?`

**Neue Befehle der CLI** (nur Knoten; die Hilfe bekommt vier Zeilen):

| Zeichen | Ausgabe |
|---|---|
| `c` | begin-Code, Modus und OPMOD, Zustand; rx, tx, tx_voll, rx_stau, rx_fremd, rx_ueberlauf; TEC, REC, Bus-Off, Warnbits; größter Füllstand der Treiberpuffer, Polls, Tick-Anteil; Stack frei der Handler-Task; Flut |
| `p` | Pings, Pongs, fremd; RTT p50/p95/max · L1 Anzahl, letzte, direkt, p95, max, über 10 ms, Quittungen fremd · Partner Lage, Alter, Alive, verpasst, Timeouts |
| `f` | Flut starten; erneut: abbrechen |
| `x` | nächster Modus; wartet auf die Quittung und meldet sie |

Die Tasterzeile der Hilfe lautet in Knoten-Builds „jeder Druck schaltet die LED des Partners um (Schleife:
die eigene ueber CAN)“.

## 8 JSON v2 – Stufe-2a-Teil

Die Blöcke stehen zwischen `http` und `konst`; `konst` bleibt der letzte:

```text
can     {aktiv, modus, opmod, wechsel, schleife, zustand, bitrate, bitrate_daten, tec, rec, bus_off,
         rx, tx, rx_ueberlauf, ueberlauf_gesaettigt, tx_voll, rx_stau, rx_fremd, fehler_treiber,
         tx_puffer_max, rx_puffer_max, polls, max_us, max_us_1s, modus_zeit, handler_stack_frei,
         flut{laeuft, rest_ms, gesendet, empfangen, luecken}}
partner {id, zustand, lebt, alter_ms, alive, verpasst, timeouts, betriebsart, laufzeit_s,
         taster{gedrueckt, betaetigungen}, led{soll, hell_prozent, quelle, blinkt}}
latenz  {l1_letzte_us, l1_direkt_us, l1_max_us, l1_p95_us, l1_anzahl, deadline_verfehlt,
         rtt_p50_us, rtt_p95_us, rtt_max_us, pings, pongs}
konst   {..., partner_timeout_ms, l1_deadline_us}
```

- **Puffer:** Der ungünstigste Fall mit allen CAN-Blöcken braucht 4711 Byte [gemessen 2026-09-12,
  `test_zustand_json`]. `JSON_PUFFER_BYTE` wächst deshalb von 4096 auf 6144 Byte, das sind 30 % Reserve.
  - Nachtrag 2026-09-16: Mit `can.flut.schleife` und `can.flut_partner` (`stufe-2b.md` §8) sind es 4929 Byte, 20 % Reserve.
- **`aenderung_nr`** steigt nur bei Zustandswechseln: Partner, Partner-Taster oder -LED, LED über CAN,
  Modus, CAN-Zustand, neues L1, Beginn und Ende der Flut – nicht bei jedem Heartbeat. Den Rest bringt
  der Live-Push jede Sekunde (architektur.md §6.6).

## 9 Dashboard

- **Sichtbarkeit:** Karten 05 und 06 stehen mit `hidden` im Gerüst und erscheinen nur bei `can.aktiv`.
  Fehlt der Block (Firmware Stufe 1), bleiben sie verborgen; solo bleibt pixelgleich.
- **Verborgener Chip:** `layout.css` bekommt `[hidden]{display:none!important}`, weil
  `.chip{display:inline-flex}` das `hidden` des Browsers überstimmt.
- **Karte 05 „CAN · MCP2518FD“** (`s7`, Akzent `--orange`):
  - Soll: Modus, OPMOD, `begin()`.
  - Ist: rx, tx, tx_voll, rx_ueberlauf, rx_stau, TEC/REC.
  - Urteil: good bei begin 0, normal, TEC/REC 0 · warn bei eingeschraenkt oder laufendem Wechsel · bad bei
    bus_off oder `fehler_treiber ≠ 0`.
  - Flut-Zeile nur während der Flut; Hinweis „In der Schleife deuten TEC/REC ≠ 0 auf SPI oder Bitzeit,
    nicht auf den Bus“.
  - Keine Knöpfe – `x` gibt es nur seriell.
- **Karte 06 „Partner · Kreuz“** (`s5`, Akzent `--green`):
  - Lage (unbekannt/lebt/abwesend), in der Schleife mit Hinweis „Partner = dieser Knoten“.
  - Alter, Alive, verpasst, Timeouts; Taster und LED des Partners.
  - L1 letzte/direkt/p95/max, über 10 ms; RTT p50/p95/max, Pings/Pongs.
  - Urteil: L1 p95 ≤ 3 ms in der Schleife (LNFA-11), sonst ≤ 5 ms (LNFA-01).
- **`modell.js`:** `KARTEN.can = ['can', 'knoten']`, `KARTEN.partner = ['partner', 'latenz', 'can', 'konst']`,
  `mitCan(z)`.
- **LED-Karte:** zeigt die Quelle `can` als „CAN“.

## 10 Tests

### 10.1 Unity (`native`)

| Test | Fälle |
|---|---|
| `test_can_signale` (T-L04) | Roundtrip jeder Art × Rolle A/B mit min, max, Mitte und 1000 Zufallswerten (fester Seed); `signale_id` gleich `LAB_CAN_*_FRAME_ID`; Abbildung in der Schleife für Rolle A und B (6.1); ohne Schleife eigen/partner; Partner-IDs in der Schleife → fremd; falsche Länge, 0x7FF, 0x140/0x141 → verworfen; Sättigung; `quelle` gleich den Value-Table-Makros; `hz_stufe` |
| `test_zyklus` | Versatz samt Diagnose, Periode, Änderung im nächsten ruhigen Tick, zweite Änderung < 10 ms wartet, Wiederholung kurz vorher verzögert nicht, Pause, Überlauf von `millis`, `flut_soll` 500/s und Deckel 30 000; ruhiger Tick, Rangfolge und Deckel 2, Schranke auch nach dem Mindestabstand, Raster nach dem Weichen, Schleife auf dem Host mit einem Druck bei jedem Versatz (4.3) |
| `test_can_betrieb` | CiTREC-Bits, Zustandstabelle samt TXBO in Konfig und OPMOD 7, Folge der Modi, OPMOD je Modus, Wechsel ok, Zeitlimit in beiden Phasen, Befehl im Wechsel, nicht bereit |
| `test_kreuz` | Soll bei bekanntem und unbekanntem Partner, Zähler 255 → 1, neu und Wiederholung, Zähler 0, L1 (2000/300 → 1150), Überlauf von `micros`, Deadline, fremde und doppelte Quittung, Pong-Fenster, Partner unbekannt → lebt → abwesend → lebt, Lücken 1/2/5, Alive 255 → 0 ohne Verlust, `kreuz_modus_neu` |
| `test_latenz` | leer, ein Wert, p50/p95 einer bekannten Folge, Überlauffach → Maximum, Sättigung |
| `test_led` (ergänzt) | `led_schalten(…, can)` bricht den Blinktest mit Vorzustand ab; `quelle_name(can) == "can"` |
| `test_zustand_json` (ergänzt) | solo `"can":{"aktiv":false`; Knoten mit Partner und Latenz; neues Ende von `konst`; ungünstigster Fall mit allen Feldern in `JSON_PUFFER_BYTE` |

### 10.2 node (T-L06)

- **Fixtures:** solo und Knoten.
- **`mitCan`:** false für solo und für v2 ohne `can`-Block.
- **Flags:** nur `can`, wenn `can` wechselt; `partner`, wenn `latenz` wechselt.

### 10.3 `can_dbc_check` (T-L04, zehn Schritte)

1. `load_file(strict=True)`.
2. Knoten {KNOTEN_A, KNOTEN_B}; die Menge der Kennungen wie Abschnitt 6, eindeutig, 11 Bit.
3. DLC 8 für Classic und 64 für FD; FD nur 0x140/0x141.
4. Signale mit den Breiten aus Auftrag §6, ohne Überlappung, Intel, ohne Vorzeichen.
5. Attribute: Sender und Empfänger, Sendeart, Zyklus > 0 für zyklische und 0 für event, Versatz,
   Mindestabstand 10 ms bei cyclicAndEvent.
6. Symmetrie A/B: gleiche Layouts, Kennungsschema, Sender und Empfänger vertauscht.
7. Roundtrip min/max/Zufall je Nachricht.
8. Value-Tables `quelle`, `hz_stufe`, `zustand`.
9. Generat und Katalog passen zur DBC (`dbc_generieren.sh --pruefen`).
10. Buslast normal < 5 %, mit Flut < 30 % (6.2).

## 11 Abweichungen vom Auftrag

| Auftrag | Stufe 2a | Grund |
|---|---|---|
| §5.3/§7.4 ISR, Handler-Task liest, „Bibliothek synchronisiert sich selbst“ | INT = 255, D2 als Pegel gepollt, alle Treiberaufrufe in `task_anwendung`; die Handler-Task entsteht, blockiert aber | 1.1; Entscheidung Jan |
| §7.4 `receive()` bis leer | Poll nur bei Arbeit, zweiter Aufruf nach leerem erstem | Reihenfolge `remove` vor Poll (CPP:792–796) |
| §5.3 `lib_deps @^2.1.16` | `@2.1.16` | 1.1 gilt nur für diese Version |
| §5.3 `knoten_a, knoten_b` | `knoten_b` erst HP2b | HP2a nennt nur `knoten_a` |
| §6 `A_Ping`, `Knoten_A`, `Zeitstempel_us`, `VFrameFormat = CAN_FD` | `A_PING`, `KNOTEN_A`, `zeitstempel_us`, `StandardCAN_FD` | §0 Regel 9; cantools |
| §6 Mindestabstand 10 ms | nur zwischen zwei Änderungssendungen | 5.7 |
| §6 Heartbeat `Zustand 3` ohne Bedeutung | OPMOD 0–7 | 6 |
| §6 `Bau_Kennung 16 Byte ASCII` | zwei 64-Bit-Signale | DBC kennt keinen Text |
| §7.3 p95 aus Ringpuffer 64 | Verteilung 128 × 100 µs | 2.5 |
| §7.4 `tx_voll` bei 16 | `tx_voll` = `tryToSend() == false` | FIFO-Größen 2.2 |
| Vorgaben der Bibliothek TX 1/64, RX 27/64, unbegrenzt | 16/8, 32/8, `ThreeAttempts` | 2.2 |
| §10 T-L08a „Kopf zeigt Schleife intern“ | Kopf zeigt extern, T-L08a beginnt mit `x` | 2.3 |
| §5.3 Dateiliste | zusätzlich `can/betrieb`, `app/can_knoten`, `app/knoten_signale`, `cli/seriell_can`, `hal/can_frame.h`, `tools/can_modell.py` | „Namen dürfen angepasst werden, Schnitt nicht“; `app/can_knoten.cpp` bliebe sonst nicht unter 500 Zeilen |
| – | `l1_direkt_us` in der Schleife | Gegenprobe zu LNFA-11 (2.6) |
| – | `tick_frueh_eigen`, `tick_frueh_fremd`, `tick_ohne_warten`, `ticks` und die Verteilung der Tick-Abstände im Snapshot; Log-Satz `stempel_l1` | Diagnose zu T-L09a C1/C3 und T-L10a D1 (4.1); Entscheidung Jan 2026-09-12 |
| §5.3 „Tick 1 ms (vTaskDelayUntil)“ | Weckruf per Hardware-Timer auf Core 1; `task_anwendung` wartet mit `ulTaskNotifyTake`, Zeitlimit 2 Systicks; `t` zeigt `Zeitlimit` | 4.2: mit `xTaskDelayUntil` blieben der Arbeit je Tick ~500 µs (T-L09a §6); Entscheidung Jan 2026-09-12 |
| §6 Zyklus „bei Änderung sofort“ | frühestens im nächsten Tick, nur in einem ruhigen Tick, spätestens nach 5 ms; Mindestabstand 10 ms bleibt; höchstens 2 Sendungen je Tick | 4.3: mit einem dritten Rahmen reichte der Empfangstick eines Drucks über 1 ms (T-L09a H6); Auftrag und Freigabe Jan 2026-09-12 |
| LFA-07 „angezeigt und gezählt“ | ein Partner ohne Heartbeat seit Start oder Moduswechsel gilt nach 500 ms als `abwesend`, zählt aber nicht als Timeout | Auslegung: ohne vorheriges Leben kein Ausfall (5.3); T-L08a B5, Entscheidung Jan 2026-09-12 |
| – | `LogSatz.d`, `Ergebnis::nicht_bereit`, Statistik-Reset beim Moduswechsel, `f` erneut bricht ab | Flut-Bilanz; T-L08b „rx = tx“ je Modus |

Die Abweichungen der Stufe 2b stehen in `stufe-2b.md` §11.

## 12 Risiken und offene Fragen

| # | Risiko | Erkennung | Rückfall |
|---|---|---|---|
| R1 | `-Werror` greift in Headern der Bibliothek (`build_src_flags` gelten für `hal/can_mcp2518fd.cpp`) | erster Bau `knoten_a` | Extra-Skript mit `-isystem` auf das Bibliotheksverzeichnis; kein `#pragma` |
| R2 | das generierte `.c` bekommt in `native` doch `-std=gnu++17` | erster `pio test` | `-std` per Extra-Skript nur an CXXFLAGS; SCons legt `-std=…++` sonst selbst dorthin (`tool-scons/scons-local-4.11.1/SCons/Environment.py:1176–1181`) |
| R3 | Warnungen im Generat | Bau solo | Grenzen oder Optionen der DBC anpassen, nie unterdrücken |
| R4 | Moduswechsel ohne `end()/begin()` lässt den Treiber in einem unerwarteten Zustand | T-L08a „Zyklus über Normal“, `c` | Senden und Polls im Wechsel aus; notfalls Neustart vor T-L08b, dokumentiert |
| R5 | SPI im Tick verletzt LNFA-06 | `can.max_us`, `tick_verfehlt` in T-L10a | `CAN_RX_JE_TICK` 32 → 8, TX ≤ 2 je Tick, Diagnose seltener; sonst Entscheidung Jan. Eingetreten (T-L09a H6): Deckel mit Rangfolge, 4.3 (gebaut, am Board nicht gemessen) |
| R6 | Stack von `task_anwendung` (4096) mit der SPI-Kette im Tick (74-Byte-Puffer und `CANFDMessage` in `receiveInterrupt`, CPP:954–1010) | `t` Stack frei | Frame-Puffer `static`; notfalls 6144 – der Auftrag nennt 4096, Entscheidung Jan |
| R7 | `hardwareReceiveBufferOverflowCount` sättigt bei 255; Alive hat 8 Bit | `ueberlauf_gesaettigt`; Bilanz über `alive_empfangen` | Anzeige „≥ 255“ |
| R8 | `CAN_START_SCHLEIFE=1` bleibt in HP2b stehen | Kommentar in `platformio.ini` | Checkliste HP2b – erledigt 2026-09-16 (`949e8ac`) |
| R9 | D2 = GPIO3 ist ein Strapping-Pin des ESP32-S3 (JTAG-Quelle, nur bei gesetzter eFuse wirksam) [Einschätzung, Datenblatt prüfen] | Board startet nicht | Hinweis in der README |
| R10 | erster Bau braucht Netz für `lib_deps` | `pio run` | Meldung übernehmen |

**Offen für Jan an HP2a:**
- Reicht die Poll-Variante im Flut-Test (T-L10a)?
- Bleibt der Stack von `task_anwendung` bei 4096?
