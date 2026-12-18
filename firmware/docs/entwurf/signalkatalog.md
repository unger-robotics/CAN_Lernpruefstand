# Signalkatalog `lab_can.dbc`

Erzeugt aus `src/can/lab_can.dbc` mit `tools/can_signalkatalog.py` (`make -C firmware can`) – nicht von Hand ändern. Prüfung: `make -C firmware can-pruefen`. Entwurf: `docs/entwurf/stufe-2a.md`, Abschnitt 6, und `docs/entwurf/stufe-3.md`; Auftrag: `docs/plan/auftrag-lab-can.md`, Abschnitt 6.

Die Spalte Format nennt das Format der DBC. Die FD-fähigen Builds (Stufe 3, `knoten_a_fd` und `knoten_b_fd`) laufen nominal mit 1 000 000 bit/s, auch im Format Classic; im Format FD gehen alle Nachrichten als CAN FD mit Bitratenumschaltung, Datenphase 5 mal so schnell. Die Diagnose gibt es nur dort. Die Kennungen 0x7AA und 0x7AB trägt dort der Sende-Zug der Befehle `z` und `k`; sie stehen nicht im Katalog.

Bus CAN mit 500 000 bit/s (`knoten_a`, `knoten_b`). Byteordnung Intel, alle Signale ohne Vorzeichen, Faktor 1, Versatz 0.

## Knoten

| Knoten | Rolle |
|---|---|
| `KNOTEN_A` | Knoten A, platformio.ini env knoten_a (KNOTEN_ID 1). In der Schleife (Stufe 2a) liest er seine eigenen Nachrichten als die von KNOTEN_B. |
| `KNOTEN_B` | Knoten B, env knoten_b (KNOTEN_ID 2), ab Stufe 2b. |

## Nachrichten

| Kennung | Nachricht | Sender → Empfänger | DLC | Format | Sendeart | Zyklus | Versatz | Mindestabstand |
|---|---|---|---|---|---|---|---|---|
| 0x080 | `A_PING` | KNOTEN_A → KNOTEN_B | 8 | Classic | cyclic | 100 ms | 0 ms | – |
| 0x081 | `B_PONG` | KNOTEN_B → KNOTEN_A | 8 | Classic | event | – | – | – |
| 0x082 | `B_PING` | KNOTEN_B → KNOTEN_A | 8 | Classic | cyclic | 100 ms | 0 ms | – |
| 0x083 | `A_PONG` | KNOTEN_A → KNOTEN_B | 8 | Classic | event | – | – | – |
| 0x100 | `A_LED_BEFEHL` | KNOTEN_A → KNOTEN_B | 8 | Classic | cyclicAndEvent | 100 ms | 10 ms | 10 ms |
| 0x101 | `A_TASTER` | KNOTEN_A → KNOTEN_B | 8 | Classic | cyclicAndEvent | 100 ms | 20 ms | 10 ms |
| 0x102 | `A_LED_STATUS` | KNOTEN_A → KNOTEN_B | 8 | Classic | cyclicAndEvent | 100 ms | 30 ms | 10 ms |
| 0x103 | `A_QUITTUNG` | KNOTEN_A → KNOTEN_B | 8 | Classic | event | – | – | – |
| 0x110 | `B_LED_BEFEHL` | KNOTEN_B → KNOTEN_A | 8 | Classic | cyclicAndEvent | 100 ms | 10 ms | 10 ms |
| 0x111 | `B_TASTER` | KNOTEN_B → KNOTEN_A | 8 | Classic | cyclicAndEvent | 100 ms | 20 ms | 10 ms |
| 0x112 | `B_LED_STATUS` | KNOTEN_B → KNOTEN_A | 8 | Classic | cyclicAndEvent | 100 ms | 30 ms | 10 ms |
| 0x113 | `B_QUITTUNG` | KNOTEN_B → KNOTEN_A | 8 | Classic | event | – | – | – |
| 0x120 | `A_HEARTBEAT` | KNOTEN_A → KNOTEN_B | 8 | Classic | cyclic | 100 ms | 40 ms | – |
| 0x121 | `B_HEARTBEAT` | KNOTEN_B → KNOTEN_A | 8 | Classic | cyclic | 100 ms | 40 ms | – |
| 0x130 | `A_FEHLER` | KNOTEN_A → KNOTEN_B | 8 | Classic | cyclicAndEvent | 1000 ms | 50 ms | 10 ms |
| 0x131 | `B_FEHLER` | KNOTEN_B → KNOTEN_A | 8 | Classic | cyclicAndEvent | 1000 ms | 50 ms | 10 ms |
| 0x140 | `A_DIAGNOSE` | KNOTEN_A → KNOTEN_B | 64 | CAN FD | cyclic | 1000 ms | 60 ms | – |
| 0x141 | `B_DIAGNOSE` | KNOTEN_B → KNOTEN_A | 64 | CAN FD | cyclic | 1000 ms | 60 ms | – |

## Schleife: eigene Kennung gilt als Kennung des Partners

Auftrag Abschnitt 3, Entwurf Abschnitt 6.1. Die Abbildung sitzt in `src/can/signale.cpp`, nicht im Adapter; die Diagnose kommt nur im Format FD vor.

| Art | A sendet | gelesen als | B sendet | gelesen als |
|---|---|---|---|---|
| PING | 0x080 | 0x082 | 0x082 | 0x080 |
| PONG | 0x083 | 0x081 | 0x081 | 0x083 |
| LED_BEFEHL | 0x100 | 0x110 | 0x110 | 0x100 |
| TASTER | 0x101 | 0x111 | 0x111 | 0x101 |
| LED_STATUS | 0x102 | 0x112 | 0x112 | 0x102 |
| QUITTUNG | 0x103 | 0x113 | 0x113 | 0x103 |
| HEARTBEAT | 0x120 | 0x121 | 0x121 | 0x120 |
| FEHLER | 0x130 | 0x131 | 0x131 | 0x130 |
| DIAGNOSE | 0x140 | 0x141 | 0x141 | 0x140 |

## Buslast [abgeleitet]

Ein Classic-Datenrahmen mit 11-Bit-Kennung und n Datenbyte ist höchstens 47 + 8n + ⌊(33 + 8n)/4⌋ Bit lang, Stopfbits und Zwischenraum eingeschlossen (Davis u. a., Real-Time Systems 35, 2007) – bei n = 8 sind das 135 Bit. Zyklische Nachrichten aus `GenMsgCycleTime`, Pongs so oft wie die Pings des Partners, Quittungen ohne Tastendruck 0, Flut 500 Heartbeats je Sekunde.

| Betrieb | Frames/s | Bit/s | Anteil an 500 000 bit/s |
|---|---|---|---|
| zwei Knoten, normal | 122 | 16 470 | 3,3 % |
| ein Knoten, Schleife | 61 | 8 235 | 1,6 % |
| ein Knoten, Schleife, Flut | 561 | 75 735 | 15,1 % |
| zwei Knoten, Flut eines Knotens | 622 | 83 970 | 16,8 % |

### Format FD (Stufe 3)

Alle Nachrichten als FD mit Bitratenumschaltung, die Diagnose eingeschlossen, mit 1 000 000 bit/s nominal und 5 000 000 bit/s in der Datenphase. Ein Rahmen belegt höchstens 34 Bit nominal und 113 Bit in der Datenphase bei 8 Byte, 34 und 678 bei 64 Byte (`tools/can_modell.py`, `fd_rahmen_bits`; Feldbreiten nach ISO 11898-1:2015, nicht am Normtext geprüft). Der Anteil ist die belegte Zeit je Sekunde.

| Betrieb | Frames/s | Anteil der Zeit |
|---|---|---|
| zwei Knoten, normal | 124 | 0,7 % |
| ein Knoten, Schleife | 62 | 0,4 % |
| ein Knoten, Schleife, Flut | 562 | 3,2 % |
| zwei Knoten, Flut eines Knotens | 624 | 3,6 % |

## Signale

### 0x080 `A_PING`

Laufzeitmessung: A sendet, B antwortet sofort mit B_PONG. Niedrigste Kennungen, damit Ping und Pong nicht hinter Heartbeats warten.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `zeitstempel_us` | 0 | 32 | 0 – 4 294 967 295 | us |  | micros() des Senders beim Senden; kommt als echo_zeitstempel_us zurueck. |
| `folge` | 32 | 8 | 0 – 255 |  |  | fortlaufend; der Empfaenger des Pongs ordnet nur die letzten 8 gesendeten zu. |

### 0x081 `B_PONG`

Antwort von B auf A_PING.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `echo_zeitstempel_us` | 0 | 32 | 0 – 4 294 967 295 | us |  |  |
| `folge` | 32 | 8 | 0 – 255 |  |  |  |
| `intern_us` | 40 | 16 | 0 – 65 535 | us |  | Zeit beim Antwortenden von receive() bis zum Senden, gesaettigt. |

### 0x082 `B_PING`

wie A_PING, Sender B.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `zeitstempel_us` | 0 | 32 | 0 – 4 294 967 295 | us |  |  |
| `folge` | 32 | 8 | 0 – 255 |  |  |  |

### 0x083 `A_PONG`

Antwort von A auf B_PING, wie B_PONG.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `echo_zeitstempel_us` | 0 | 32 | 0 – 4 294 967 295 | us |  |  |
| `folge` | 32 | 8 | 0 – 255 |  |  |  |
| `intern_us` | 40 | 16 | 0 – 65 535 | us |  |  |

### 0x100 `A_LED_BEFEHL`

Zustand statt Ereignis: gewuenschter Soll der LED des Partners und ein Zaehler. Der Empfaenger wendet nur einen neuen Zaehler an und quittiert mit B_QUITTUNG. Die zyklische Wiederholung heilt Frameverlust, ueberschreibt aber keine lokale Schaltung.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `soll` | 0 | 1 | 0 – 1 |  |  |  |
| `zaehler` | 8 | 8 | 0 – 255 |  |  | 1 bis 255, nach 255 folgt 1; 0 heisst: noch kein Befehl. |
| `zeitstempel_us` | 16 | 32 | 0 – 4 294 967 295 | us |  | micros() der entprellten Druckflanke (t0 der Latenz L1). |

### 0x101 `A_TASTER`

Zustand des Tasters an D1.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `gedrueckt` | 0 | 1 | 0 – 1 |  |  |  |
| `betaetigungen` | 8 | 16 | 0 – 65 535 |  |  | entprellte Betaetigungen seit dem Start, gesaettigt. |
| `rohflanken` | 24 | 16 | 0 – 65 535 |  |  | Flanken der ISR seit dem Start, gesaettigt; Untergrenze. |
| `druckdauer_ms` | 40 | 16 | 0 – 65 535 | ms |  | laufender oder letzter Druck, gesaettigt. |

### 0x102 `A_LED_STATUS`

Zustand der LED an D0 aus Sicht der Firmware.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `soll` | 0 | 1 | 0 – 1 |  |  |  |
| `blinkt` | 1 | 1 | 0 – 1 |  |  |  |
| `hell_prozent` | 8 | 7 | 0 – 100 | % |  | Leuchtanteil fuer jedes Einschalten. |
| `hz_stufe` | 16 | 2 | 0 – 2 |  | 0 = hz_100, 1 = hz_1000, 2 = hz_5000 |  |
| `quelle` | 18 | 3 | 0 – 5 |  | 0 = start, 1 = taster, 2 = befehl, 3 = dashboard, 4 = blinktest, 5 = can | wer zuletzt geschaltet hat. |
| `seit_ms` | 24 | 16 | 0 – 65 535 | ms |  | Alter des Zustands, gesaettigt. |

### 0x103 `A_QUITTUNG`

Quittung von A auf B_LED_BEFEHL: Zaehler und Zeitstempel des Befehls.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `zaehler` | 0 | 8 | 0 – 255 |  |  |  |
| `echo_zeitstempel_us` | 8 | 32 | 0 – 4 294 967 295 | us |  |  |
| `intern_us` | 40 | 16 | 0 – 65 535 | us |  | Zeit beim Quittierenden von receive() bis nach ledcWrite, gesaettigt. |

### 0x110 `B_LED_BEFEHL`

wie A_LED_BEFEHL, Sender B.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `soll` | 0 | 1 | 0 – 1 |  |  |  |
| `zaehler` | 8 | 8 | 0 – 255 |  |  |  |
| `zeitstempel_us` | 16 | 32 | 0 – 4 294 967 295 | us |  |  |

### 0x111 `B_TASTER`

wie A_TASTER, Sender B.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `gedrueckt` | 0 | 1 | 0 – 1 |  |  |  |
| `betaetigungen` | 8 | 16 | 0 – 65 535 |  |  |  |
| `rohflanken` | 24 | 16 | 0 – 65 535 |  |  |  |
| `druckdauer_ms` | 40 | 16 | 0 – 65 535 | ms |  |  |

### 0x112 `B_LED_STATUS`

wie A_LED_STATUS, Sender B.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `soll` | 0 | 1 | 0 – 1 |  |  |  |
| `blinkt` | 1 | 1 | 0 – 1 |  |  |  |
| `hell_prozent` | 8 | 7 | 0 – 100 | % |  |  |
| `hz_stufe` | 16 | 2 | 0 – 2 |  | 0 = hz_100, 1 = hz_1000, 2 = hz_5000 |  |
| `quelle` | 18 | 3 | 0 – 5 |  | 0 = start, 1 = taster, 2 = befehl, 3 = dashboard, 4 = blinktest, 5 = can |  |
| `seit_ms` | 24 | 16 | 0 – 65 535 | ms |  |  |

### 0x113 `B_QUITTUNG`

wie A_QUITTUNG, Sender B.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `zaehler` | 0 | 8 | 0 – 255 |  |  |  |
| `echo_zeitstempel_us` | 8 | 32 | 0 – 4 294 967 295 | us |  |  |
| `intern_us` | 40 | 16 | 0 – 65 535 | us |  |  |

### 0x120 `A_HEARTBEAT`

Lebenszeichen; der Partner gilt nach 500 ms ohne Heartbeat als abwesend. Im Flut-Test f 500 je Sekunde.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `alive` | 0 | 8 | 0 – 255 |  |  | fortlaufend; Luecken zaehlen als verpasst. |
| `laufzeit_s` | 8 | 24 | 0 – 16 777 215 | s |  |  |
| `zustand` | 32 | 3 | 0 – 7 |  | 0 = normal_fd, 1 = sleep, 2 = schleife_intern, 3 = nur_hoeren, 4 = konfiguration, 5 = schleife_extern, 6 = normal_classic, 7 = eingeschraenkt | Betriebsart des MCP2518FD (OPMOD aus CiCON). |
| `fd` | 35 | 1 | 0 – 1 |  |  |  |
| `stufe` | 36 | 2 | 0 – 3 |  |  | Stufe des Auftrags (build_flags STUFE). |
| `flut` | 38 | 1 | 0 – 1 |  |  | 1, solange die Flut des Senders laeuft; der Empfaenger rechnet damit ab (Stufe 2b). |

### 0x121 `B_HEARTBEAT`

wie A_HEARTBEAT, Sender B.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `alive` | 0 | 8 | 0 – 255 |  |  |  |
| `laufzeit_s` | 8 | 24 | 0 – 16 777 215 | s |  |  |
| `zustand` | 32 | 3 | 0 – 7 |  | 0 = normal_fd, 1 = sleep, 2 = schleife_intern, 3 = nur_hoeren, 4 = konfiguration, 5 = schleife_extern, 6 = normal_classic, 7 = eingeschraenkt |  |
| `fd` | 35 | 1 | 0 – 1 |  |  |  |
| `stufe` | 36 | 2 | 0 – 3 |  |  |  |
| `flut` | 38 | 1 | 0 – 1 |  |  |  |

### 0x130 `A_FEHLER`

Fehlerzaehler; bei Aenderung des CAN-Zustands sofort, sonst jede Sekunde.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `tec` | 0 | 8 | 0 – 255 |  |  |  |
| `rec` | 8 | 8 | 0 – 255 |  |  |  |
| `bus_off` | 16 | 1 | 0 – 1 |  |  |  |
| `rx_ueberlauf` | 24 | 8 | 0 – 255 |  |  | Ueberlaeufe des Controller-Empfangs-FIFO seit dem letzten Moduswechsel, gesaettigt. |
| `deadline_verfehlt` | 32 | 16 | 0 – 65 535 |  |  |  |
| `partner_timeout` | 48 | 8 | 0 – 255 |  |  |  |

### 0x131 `B_FEHLER`

wie A_FEHLER, Sender B.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `tec` | 0 | 8 | 0 – 255 |  |  |  |
| `rec` | 8 | 8 | 0 – 255 |  |  |  |
| `bus_off` | 16 | 1 | 0 – 1 |  |  |  |
| `rx_ueberlauf` | 24 | 8 | 0 – 255 |  |  |  |
| `deadline_verfehlt` | 32 | 16 | 0 – 65 535 |  |  |  |
| `partner_timeout` | 48 | 8 | 0 – 255 |  |  |  |

### 0x140 `A_DIAGNOSE`

Diagnose 64 Byte, nur CAN FD (Stufe 3). bau_kennung_1 und _2 tragen je 8 ASCII-Byte, little endian.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `heap_frei` | 0 | 32 | 0 – 4 294 967 295 | Byte |  |  |
| `heap_min` | 32 | 32 | 0 – 4 294 967 295 | Byte |  |  |
| `tick_max_us` | 64 | 32 | 0 – 4 294 967 295 | us |  |  |
| `http_max_us` | 96 | 32 | 0 – 4 294 967 295 | us |  |  |
| `rtt_p50_us` | 128 | 16 | 0 – 65 535 | us |  |  |
| `rtt_p95_us` | 144 | 16 | 0 – 65 535 | us |  |  |
| `rtt_max_us` | 160 | 16 | 0 – 65 535 | us |  |  |
| `bau_kennung_1` | 176 | 64 | 0 – 18 446 744 073 709 551 615 |  |  |  |
| `bau_kennung_2` | 240 | 64 | 0 – 18 446 744 073 709 551 615 |  |  |  |

### 0x141 `B_DIAGNOSE`

wie A_DIAGNOSE, Sender B.

| Signal | Startbit | Länge | Bereich | Einheit | Werte | Bedeutung |
|---|---|---|---|---|---|---|
| `heap_frei` | 0 | 32 | 0 – 4 294 967 295 | Byte |  |  |
| `heap_min` | 32 | 32 | 0 – 4 294 967 295 | Byte |  |  |
| `tick_max_us` | 64 | 32 | 0 – 4 294 967 295 | us |  |  |
| `http_max_us` | 96 | 32 | 0 – 4 294 967 295 | us |  |  |
| `rtt_p50_us` | 128 | 16 | 0 – 65 535 | us |  |  |
| `rtt_p95_us` | 144 | 16 | 0 – 65 535 | us |  |  |
| `rtt_max_us` | 160 | 16 | 0 – 65 535 | us |  |  |
| `bau_kennung_1` | 176 | 64 | 0 – 18 446 744 073 709 551 615 |  |  |  |
| `bau_kennung_2` | 240 | 64 | 0 – 18 446 744 073 709 551 615 |  |  |  |
