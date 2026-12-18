# T-L08a und T-L08b – ein Knoten in der Schleife (Umgebung `knoten_a`)

Protokoll · Stand 2026-09-13 · Auftrag `docs/plan/auftrag-lab-can.md`, Abschnitt 10 · Gate G-L2a

- **Entwurf:** `docs/entwurf/stufe-2a.md`.
- **Firmware:** Stufe 2a ab Commit `ee59640`.
- **Durchgänge:** am 2026-09-12 auf `8e7c941` gemessen (Abschnitte 0 bis 4, Urteil in 5, Befunde in 6). Durchgang 2 auf
  `38e5e41` mit Sendedeckel (Abschnitt 7) ist vorbereitet, aber noch nicht gemessen.
- **Spalten:** „gemessen“ trägt Jan ein. „erwartet“ folgt aus dem Quelltext und dem Entwurf.
- **Kennzeichnung** wie in der README: `[gemessen]`, `[erwartet]`, `[abgeleitet]`. Urteil: ok · Abweichung · offen.

**Durchgang 2026-09-12:**
- **Firmware:** `knoten_a` aus Stand `8e7c941`, ohne `src/zugang.h`. Geflasht um 12:03 an `/dev/cu.usbmodem1201`.
- **Mitschrift:** serieller Mitschnitt mit Rechnerzeit über pyserial 3.5, nicht versioniert. Die Befehle sendet Claude.
- **Hardware:** Taster, Multimeter und Dashboard bedient Jan, am Handy im WLAN `AMR-KNOTEN-A`.
- **Kennzeichen:** Werte mit „(Jan)“ hat Jan abgelesen oder gemessen, alle übrigen stammen aus der seriellen Ausgabe.

**Gate G-L2a** (Auftrag, Abschnitt 9):
- T-L08a bis T-L10a bestanden, `begin()` = 0.
- LNFA-06/07 gelten mit aktivem CAN; LNFA-11 und -12 sind erfüllt.
- Karte 05 zeigt den Modus, TEC/REC = 0 in Schleife extern.

Auf dem Rechner sind am 2026-09-12 bestanden [gemessen]: Unity 72 von 72, node 18 von 18 und
`can_dbc_check` 10 von 10 (T-L04, T-L06).

Der Knoten liest in der Schleife seine eigenen Nachrichten als die des Partners (Auftrag, Abschnitt 3).
Taster A schaltet deshalb über den CAN-Umweg die eigene LED, Quelle `can`. Dieses Protokoll prüft **nicht**
Arbitrierung, Bestätigung durch einen zweiten Knoten und den Abschluss 60 Ω – das folgt mit T-L08 bis T-L11.

## 0 Aufbau und Vorbereitung

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 0.1 | Verdrahtung nach Auftrag 5.2 | 5V, GND; D8 → SCK, D10 → SDI, D9 ← SDO, D3 → nCS, D2 ← INT; LED an D0 und Taster an D1 wie bisher | aufgebaut nach README „CAN-Verdrahtung“ (Jan); `begin 0x00000000` in 1.2 zeigt, dass SPI, 5 V und Quarz arbeiten | ok |
| 0.2 | JP1 auf dem Modul geschlossen, CANH–CANL spannungsfrei messen | ≈ 120 Ω [erwartet, Auftrag 5.2] | JP1 gelötet; 120,3 Ω, abzüglich 0,5 Ω Messleitungen 119,8 Ω (Jan, Fluke; eine erste Messung zeigte 125 Ω) | ok |
| 0.3 | MAC des Boards vor dem Flashen vergleichen | `E0:72:A1:D8:63:F8` (README) | USB-Seriennummer `E0:72:A1:D8:63:F8` (ioreg, ohne Reset); esptool beim Flashen `MAC: e0:72:a1:d8:63:f8` | ok |
| 0.4 | `make -C Code/esp32s3 bauen ENV=knoten_a` | `SUCCESS` ohne Warnung; PlatformIO meldet Flash 875 949 Byte [gemessen 2026-09-12, ohne `src/zugang.h`] | `SUCCESS`, Flash 875 949 Byte, RAM 66 424 Byte; keine Warnung in der Ausgabe (Bau aus dem Cache, 0,98 s) | ok |
| 0.5 | `make -C Code/esp32s3 flashen ENV=knoten_a PORT=…` (Jan) | `Hash of data verified` | viermal `Hash of data verified`, 876 320 Byte ab `0x10000`, `SUCCESS` nach 10,3 s; ausgeführt von Claude auf Anweisung von Jan | ok |
| 0.6 | Bauvariante notieren | ohne `src/zugang.h`: Access Point `AMR-KNOTEN-A`, offen; mit: Heimnetz, Hostname `amr-knoten-a` | ohne `src/zugang.h`: `WLAN Access Point "AMR-KNOTEN-A" OFFEN (kein AP_PASSWORT), IP 192.168.4.1` | ok |

## 1 Kopf und Start

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 1.1 | Monitor öffnen | `=== Knoten A -- XIAO ESP32S3 mit MCP2518FD (CAN 500 kbit/s), LED an D0 (PWM), Taster an D1, Dashboard ueber WLAN ===` | wortgleich. Das Öffnen des Ports startete das Board diesmal nicht neu; der Kopf kam nach einem RTS-Puls wie bei esptool (`rst:0x15`) | ok |
| 1.2 | CAN-Zeile im Kopf | `CAN        MCP2518FD begin 0x00000000 ok, 500000 bit/s Classic, SPI D8/D9/D10 CS D3, INT D2 gepollt, Modus Schleife extern` | wortgleich; Pull-up-Gegenprobe `ok`, Pegelprobe D0 `0.0 % von 18426 Proben  ok` | ok |
| 1.3 | nur bei Fehler | `CAN        FEHLER begin 0x…: <Namen>` – dann hier abbrechen: 5 V am Modul, SPI-Leitungen, Quarz | kein Fehler | – |
| 1.4 | Hilfe nach dem Blinktest | zusätzlich die Zeilen `c`, `p`, `f`, `x`; Tasterzeile `Taster: jeder Druck schaltet die LED des Partners um (Schleife: die eigene ueber CAN).` | Zeilen `c`, `p`, `f`, `x` und die Tasterzeile wortgleich | ok |
| 1.5 | kurz nach `Bereit.` | `[… s] Partner lebt (Alive 1)` | `[    1.550 s] Partner lebt (Alive 1)`, in derselben Sekunde wie `Bereit.` | ok |
| 1.6 | `c` | `Modus Schleife extern`, `OPMOD 5 (schleife_extern)`, `Zustand normal`, `RAM 768 Byte` [erwartet, Entwurf 2.2]; rx ≈ tx; TEC 0, REC 0, Bus-Off nein | bei 22 s: Modus Schleife extern, OPMOD 5 (schleife_extern), Zustand normal, RAM 768 Byte; rx 1258 = tx 1258; tx_voll 0, rx_stau 0, rx_fremd 0, rx_ueberlauf 0; TEC 0, REC 0, Bus-Off nein; RX-Puffer max 2/32 | ok |
| 1.7 | `t` | Zeile `CAN        Arbeit je Tick max …`; Stack frei aller Tasks > 0; Stack frei `ACAN2517Handler` notieren | `CAN        Arbeit je Tick max 233 us letzte Sekunde, 323 us seit Start`; Stack frei: Anwendung 3000, Diagnose 1232, HTTP 6088, `ACAN2517Handler` 324 Byte; Takt max 4 us / 11 us, verfehlt 0 | ok |

## 2 T-L08a – Schleife intern

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 2.1 | `x` | `[… s] CAN Modus Schleife intern (nach … ms)`; kein Neustart – die Laufzeit läuft weiter | `[   23.254 s] CAN Modus Schleife intern (nach 1 ms)`, danach `Partner lebt (Alive 219)`; Laufzeit weiter | ok |
| 2.2 | `c` | `OPMOD 2 (schleife_intern)`, Zustand normal; rx und tx neu ab 0 und gleich | OPMOD 2 (schleife_intern), Zustand normal; rx 44 = tx 44; TEC 0, REC 0. Der Ausgabe fehlen 64 Byte (B1) | ok |
| 2.3 | 1 s warten, `p` | Partner lebt, Alive steigt, verpasst 0; Pongs = Pings (±1) | nach 1,2 s: Pings 19, Pongs 19, fremd 0; RTT 2123 us; Partner lebt, Alive 236, empfangen 18, verpasst 0, Timeouts 0 | ok |
| 2.4 | Taster 20-mal drücken | je Druck drei Zeilen: `Taster gedrueckt … -> Partner-LED an/aus (Zaehler n)`, `LED an/aus (CAN, Zaehler n, intern … us, seit Druck … us)`, `Quittung Zaehler n: L1 … us, RTT … us, intern … us`; die LED schaltet jedes Mal um | 36 Drücke; Zähler 1–36 lückenlos, an und aus im Wechsel; die drei Zeilen je Druck, soweit lesbar (B1). L1 918–1018 us, Ausreißer 1091, 1222, 1676 und 1714 us; RTT 1783–1964 us, Ausreißer bis 3361 us; intern 55–96 us. `p` nach 36 Drücken: L1 Anzahl 36, p95 1700 us, max 1714 us, über 10 ms 0, Quittungen fremd 0. Die LED schaltete bei jedem Druck sichtbar um (Jan) | ok |
| 2.5 | Karte 01 | Quelle `CAN` | Quelle `CAN` beim Taster (Jan) | ok |
| 2.6 | `l`, dann Knopf „LED umschalten“ im Dashboard | beide schalten lokal: `LED … (Befehl)` bzw. `LED … (Dashboard)`, Quelle serieller Befehl bzw. Dashboard; keine CAN-Zeile | `[ 1389.679 s] LED an (Befehl)`; Knopf: `LED an (Dashboard)`, `LED aus (Dashboard)` mehrfach, etwa bei 1274,405 s; keine CAN-Zeile dazu. Karte 01 nach dem Knopf: Quelle `Dashboard` (Jan); nach `l` nicht abgelesen | ok |
| 2.7 | Rohflanken der 20 Tasterzeilen | notieren; unter den CAN-Polls können Flanken verschmelzen [abgeleitet, Entwurf 4] | Drücken: 36-mal `1`. Loslassen: 29-mal `1`, 4-mal `2`, je einmal `3`, `4`, `8` – dasselbe Bild wie am 2026-09-10 (README) | notiert |
| 2.8 | Karte 06 | Lage `lebt`, Notiz „Schleife · Partner = dieser Knoten“, L1 letzte · direkt, p95 · max | Karte nicht abgelesen; mit dem Moduswechsel in 3.1 begann die Statistik neu. Seriell nach 36 Drücken: lebt, `Schleife: Partner = dieser Knoten`, L1 letzte 984 · direkt 1331 us, p95 1700 · max 1714 us | offen – Karte nicht abgelesen, seriell ok |

## 3 Zyklus über Normal

**Vorgeschichte im Durchgang 2026-09-12:**
- **Neustart:** Zwischen Abschnitt 2 und 3 war das Board abgezogen, für die zweite Messung in 0.2 (Port weg von 12:53:20 bis 13:04:37). Es startete danach in Schleife extern.
- **Folge der Wechsel:** extern → intern (402,2 s) → Normal (417,2 s) → extern (531,4 s).
- **Zeitstempel:** Die Laufzeiten unten zählen ab diesem Neustart.
- **Zweiter Durchlauf (13:16:55 bis 13:18:18),** auf Wunsch von Jan für Karte 06 und die Messung 4.2: extern → intern (739,3 s) → Normal (741,3 s) → extern (756,3 s). Er bestätigt 3.1 bis 4.3:
  - **Normal:** `eingeschraenkt (TEC 128, REC 0)` 125 ms nach dem Wechsel; nach 12 s `Partner unbekannt … Timeouts 0`, Pings 123, Pongs 0.
  - **Zurück in extern:** TEC 0, REC 0, rx 97 = tx 97.
  - **66 s später:** rx 4031 = tx 4031, tx_voll, rx_stau, rx_fremd und rx_ueberlauf 0, TEC 0, REC 0.

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 3.1 | `x` (intern → Normal) | `CAN Modus Normal (nach … ms)` | `[  417.239 s] CAN Modus Normal (nach 1 ms)` | ok |
| 3.2 | 2 s warten, `c` | ohne zweiten Knoten fehlt die Bestätigung: TEC steigt, Zustand `eingeschraenkt`, tx_voll oder rx < tx [erwartet] – ein Befund, kein Fehler | 52 ms nach dem Wechsel `CAN Zustand normal -> eingeschraenkt (TEC 128, REC 0)`. `c` nach 1,5 s: OPMOD 6 (normal_classic), eingeschraenkt, TEC 128, REC 0, Warnbits TXBP, rx 0, tx 81, tx_voll 0. Nach 6 s tx 312, nach 66 s tx 3372 – TEC blieb 128, Bus-Off nein | ok – Befund wie erwartet |
| 3.3 | nach 500 ms ohne Heartbeat | `Partner abwesend nach 500 ms -- Timeouts 1, LED bleibt`; Karte 06 zeigt `abwesend` | `p` nach 5 s: `Partner    unbekannt, Alter 0 ms, Alive 0, empfangen 0, verpasst 0, Timeouts 0`; keine Zeile `Partner abwesend`; Pings 51, Pongs 0. Karte 06 nicht beobachtet: in beiden Normal-Fenstern hatte das Dashboard keine Verbindung (kein Gerät im WLAN von 13:04:37 bis 13:18:07) | Abweichung von der Vorlage – die Firmware folgt Entwurf 5.3 (B5); Karte nicht geprüft |
| 3.4 | `x` (Normal → extern) | `CAN Modus Schleife extern (nach … ms)`; kurz danach `Partner lebt` | `[  531.444 s] CAN Modus Schleife extern (nach 1 ms)`, `[  531.485 s] Partner lebt (Alive 172)` | ok |
| 3.5 | `c` | TEC 0 und REC 0 nach dem Wechsel [erwartet: der Konfigurationsmodus setzt die Zähler zurück – Datenblatt prüfen]; sonst Werte notieren (Entwurf, Risiko R4) | `c` nach 1,5 s: OPMOD 5, Zustand normal, TEC 0, REC 0, Bus-Off nein – TEC fiel über den Wechsel von 128 auf 0 | ok – R4 am Board beantwortet |

## 4 T-L08b – Schleife extern

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 4.1 | `c` | `OPMOD 5 (schleife_extern)`, Zustand normal, TEC 0, REC 0 | `c` nach 5,5 s: OPMOD 5 (schleife_extern), Zustand normal, TEC 0, REC 0, Bus-Off nein; rx 340 = tx 340, tx_voll 0, rx_ueberlauf 0. `p`: Pings 45 = Pongs 45, Partner lebt, verpasst 0 | ok |
| 4.2 | Multimeter im Ruhezustand: CANH gegen GND, CANL gegen GND | je ≈ 2,5 V [erwartet, Auftrag 5.2] | CANH 2,5 V, CANL 2,5 V in Schleife extern, nach dem zweiten Wechsel (Jan, Fluke). Zuvor gemeldet: CANH 2,532 V, CANL 2,502 V (Jan) – Modus und Zeitpunkt dieser Messung nicht zugeordnet | ok |
| 4.3 | 60 s warten, `c` | rx = tx (±2 unterwegs), rx_fremd 0, rx_ueberlauf 0, rx_stau 0 | `c` 66 s nach dem Wechsel: rx 4000 = tx 4000, tx_voll 0, rx_stau 0, rx_fremd 0, rx_ueberlauf 0; TEC 0, REC 0, Bus-Off nein | ok |
| 4.4 | Taster 20-mal drücken | wie 2.4 | 21 Drücke nach dem zweiten Wechsel (Zähler 20–40; #1–#19 fielen schon vor Abschnitt 3 in Schleife extern). `p`: L1 Anzahl 21, letzte 991 us, direkt 1361 us, p95 1600 us, max 1720 us, über 10 ms 0, Quittungen fremd 0; Pings 4350 = Pongs 4350, RTT p50 2200 us, max 3217 us; Partner lebt, verpasst 0, Timeouts 0. `c` danach: rx 26 573 = tx 26 573, tx_voll 0, rx_stau 0, rx_fremd 0, rx_ueberlauf 0, TEC 0, REC 0, RX-Puffer max 3/32; CAN-Arbeit je Tick max 382 us letzte Sekunde, 719 us seit Start. Lesbare Zeilen: L1 959–1075 us, ein Ausreißer 1597 us (Zähler 27; RTT 3138 us, direkt 1182 us). Rohflanken beim Drücken 18-mal `1`, einmal `2` (Zähler 29); beim Loslassen 16-mal `1`, 3-mal `2`, je einmal `3` und `4`. Die LED schaltete bei jedem Druck um (Jan) | ok |
| 4.5 | Karte 05 | Modus Schleife extern, Urteil „normal – Schleife extern, TEC 0, REC 0“ | Modus `Schleife extern`, TEC / REC `0 / 0`, Urteil „normal – Schleife extern …“ (Jan) | ok |

## 5 Urteil

| Kriterium | Urteil |
|---|---|
| `begin()` = 0 (1.2) | ok |
| T-L08a: eigener Heartbeat als Partner, 20-mal Taster über CAN mit Quelle `can`, `l` und Dashboard lokal, `x` ohne Neustart | ok – 36 Drücke in Schleife intern mit Quelle `CAN` (2.4, 2.5), `l` und Dashboard lokal (2.6), `x` ohne Neustart (Moduswechsel 6, ohne Antwort 0); offen bleiben Karte 06 (2.8) und die Abweichung in 3.3 (B5) |
| T-L08b: TEC/REC 0, CANH ≈ CANL ≈ 2,5 V im Ruhezustand, rx = tx | ok – TEC 0, REC 0 (3.5, 4.1, 4.3), CANH und CANL je 2,5 V (4.2), rx = tx bis 26 573 (4.4), Karte 05 mit Modus, TEC/REC 0 / 0 und Urteil normal (4.5) |

## 6 Befunde des Durchgangs 2026-09-12

- **B1 – die serielle Ausgabe verliert Bytes.**
  - **Umfang:** Von 547 Zeilen zwischen Reset und 12:30 beginnen 93 nicht wie erwartet; 7 brechen ab.
  - **Muster:** In 2.2 fehlen genau 64 Byte am Stück, so groß ist ein USB-Paket.
  - **Folge:** Wer Zeilen im Log zählt, unterschätzt. Maßgeblich sind die Zähler der Firmware (`p`, `c`).
  - **Ursache:** nicht geklärt. Vermutet wird die USB-Serial/JTAG-Ausgabe des ESP32-S3 unter Last [Einschätzung, nicht geprüft].
- **B2 – die Live-Verbindung des Dashboards reißt ab.**
  - **Umfang:** Zwischen 12:19:45 und 12:30 wurde sie 24-mal getrennt und 21-mal neu aufgebaut.
  - **Geräte:** zeitweise zwei (192.168.4.2 und .3).
  - **Einordnung:** Die Firmware trennt jeden Client, der nicht nachkommt (README, „Grenzen“). Warum das hier so oft geschieht, ist offen.
- **B3 – die beiden größten L1-Werte fallen mit der Live-Verbindung zusammen.**
  - **Fälle:** L1 1676 us (Zähler 5) und 1714 us (Zähler 18); die RTT war dort um rund 1,4 ms länger.
  - **Zeitlicher Abstand:** Beide liegen höchstens 0,1 s neben einer Trennung oder einem Neuaufbau der Live-Verbindung [Einschätzung, zwei Fälle].
- **B4 – direkt liegt über der Formel.**
  - **Messung:** „seit Druck“ ist meist 1325–1351 us, L1 nach der Formel meist 961–1018 us.
  - **Differenz:** Direkt liegt rund 0,34–0,37 ms höher [abgeleitet aus den lesbaren Zeilenpaaren]. Beim Ausreißer mit Zähler 18 kehrt sich das um (direkt 1441, Formel 1714 us).
  - **Weiter:** Dieser Unterschied ist Gegenstand von T-L09a 1.3.
- **B5 – nach einem Moduswechsel bleibt der Partner `unbekannt`.**
  - **Messung:** In Normal ohne zweiten Knoten meldet `p` `Partner unbekannt … Timeouts 0`; eine Zeile `Partner abwesend` erscheint nicht (3.3).
  - **Grund:** Entwurf 5.3 setzt den Partner mit jedem fertigen Moduswechsel auf `unbekannt`, ohne `timeouts++`; eine Zeitüberschreitung gibt es nur aus `lebt`. Die Firmware folgt damit dem Entwurf.
  - **Widerspruch:** Diese Vorlage (3.3) und die README („Schleife statt Partner“: „nach 500 ms gilt der Partner als abwesend“) erwarten `abwesend` mit Timeouts 1.
  - **Offen:** Welche Seite gilt, entscheidet Jan; bis dahin steht 3.3 auf Abweichung.

## 7 Durchgang 2 – Sendedeckel mit Rangfolge (Vorlage, 2026-09-12)

**Anlass:** Entwurf 2a §4.3 legt fest: Alle Messungen von G-L2a laufen auf einem Firmwarestand, `38e5e41`. Neu gegenüber `8e7c941`
(Durchgang oben):
- Takt-Diagnose (4.1) und Weckruf per Hardware-Timer (4.2);
- ein Partner ohne ersten Heartbeat gilt nach 500 ms als abwesend, zählt aber nicht als Timeout (5.3, Entscheidung Jan nach B5);
- Sendedeckel mit Rangfolge (4.3) und in `t` die Zeile `Zuletzt`;
- PWM-Stufen nur noch 1 kHz und 5 kHz (`architektur.md` §13, T-L07 V3).

Die Schritte folgen den Abschnitten 1 bis 4; Abschnitt 0 gilt bis auf das Flashen weiter.
- **Firmware:** `knoten_a` aus `38e5e41`, ohne `src/zugang.h`. Derselbe Flash dient T-L09a 8 und T-L10a 7.
- **Dashboard:** Handy im WLAN `AMR-KNOTEN-A`, Seite offen, Bildschirmsperre aus.
- **Mitschrift:** Mitschreiber mit Rechnerzeit; die Befehle sendet Claude, `t` an jeder festen Stelle zweimal (T-L07 G2). Taster
  und Dashboard bedient Jan. Gezählt wird über die Zähler der Firmware (B1).

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 7.0 | USB-Seriennummer vergleichen, dann `make -C Code/esp32s3 flashen ENV=knoten_a PORT=…` (Jan) | `E0:72:A1:D8:63:F8` vor dem Flashen; esptool `MAC: e0:72:a1:d8:63:f8`, `Hash of data verified`; PlatformIO Flash 885 429 Byte, RAM 68 432 Byte, `firmware.bin` 885 792 Byte [gemessen 2026-09-12, Bau von `38e5e41`] | | |
| 7.1 | Reset über RTS; Kopf, Hilfe, `Partner lebt` | wie 1.1, 1.2, 1.4 und 1.5 | | |
| 7.2 | `c`, dann zweimal `t` | wie 1.6 und 1.7. Dazu `verfehlt 0`, `ohne Warten 0`, `Zeitlimit 0` und die Zeile `Zuletzt    ohne Warten keiner; laengste Arbeit … us bei … s (rx …, tx …)` mit rx und tx je höchstens 2 [abgeleitet, `test_schleife`] | | |
| 7.3 | `x` → Schleife intern, `c`, nach 1 s `p` | wie 2.1 bis 2.3 | | |
| 7.4 | Taster 20-mal drücken; Karte 01 | wie 2.4 und 2.5. Nach jeder Quittung folgt die Zeile `Stempel`, denn auch Schleife intern gilt als Schleife (`betrieb_schleife`) | | |
| 7.5 | `l`, dann Knopf im Dashboard; Rohflanken; Karte 06 | wie 2.6 bis 2.8; Karte 06 diesmal ablesen (2.8 blieb offen) | | |
| 7.6 | `x` → Normal, nach 2 s `c` | wie 3.1 und 3.2 | | |
| 7.7 | 500 ms ohne Heartbeat abwarten, dann `p` | Zeile `Partner abwesend nach 500 ms ohne ersten Heartbeat -- Timeouts 0, LED bleibt`; `p`: `Partner    abwesend`, Timeouts 0; Karte 06 zeigt `abwesend` [erwartet, Entwurf 5.3 nach B5] | | |
| 7.8 | `x` → Schleife extern, `c` | wie 3.4, 3.5 und 4.1 | | |
| 7.9 | 60 s warten, `c`; Taster 20-mal drücken; Karte 05 | wie 4.3 bis 4.5: rx = tx, TEC 0, REC 0. Die Multimeter-Messung 4.2 hängt nicht an der Firmware [Einschätzung] – wiederholen nur auf Jans Wunsch | | |
| 7.10 | zweimal `t` | `verfehlt 0`, `ohne Warten 0`, `Zeitlimit 0`; `Zuletzt` mit rx und tx je höchstens 2 | | |
