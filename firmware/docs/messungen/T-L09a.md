# T-L09a – Latenz L1s und RTT, ein Knoten in Schleife extern (Umgebung `knoten_a`)

Protokoll · Stand 2026-09-13 · Auftrag `docs/plan/auftrag-lab-can.md`, Abschnitt 10 · Gate G-L2a

- **Entwurf:** `docs/entwurf/stufe-2a.md`.
- **Firmware:** Stufe 2a ab Commit `ee59640`.
- **Durchgänge**, die ersten drei am 2026-09-12 gemessen:
  1. auf `8e7c941`: Abschnitte 0 bis 3, Urteil in 4, Befunde in 5;
  2. ab `3a488a9`: Takt-Diagnose, ohne Warten und Stempel (Abschnitt 6);
  3. auf `1dc4fef`: Weckruf per Hardware-Timer (Abschnitt 7);
  4. auf `38e5e41`: Sendedeckel mit Rangfolge (Abschnitt 8) – vorbereitet, noch nicht gemessen.
- **Voraussetzung:** T-L08a und T-L08b bestanden.

Kennzeichnung wie in der README: `[gemessen]`, `[erwartet]`, `[abgeleitet]`. Urteil: ok · Abweichung · offen.

**Durchgang 2026-09-12, 13:30 bis 13:39:**
- **Firmware:** dieselbe wie in T-L08a, also `knoten_a` aus `8e7c941`, ohne `src/zugang.h`.
- **Reset:** über RTS statt über die Reset-Taste. Die Wirkung ist dieselbe: `rst:0x15`, die Statistik beginnt bei 0.
- **Rollen:** Die seriellen Befehle sendet Claude. Taster und Dashboard (Handy) bedient Jan; seine Ablesungen tragen „(Jan)“.
- **Zählweise:** Gezählt wird über die Zähler der Firmware, weil die serielle Ausgabe Bytes verliert (T-L08a, B1).

**LNFA-11:** L1s ist die Kette von der entprellten Druckflanke bis `ledcWrite` derselben LED über den CAN-Umweg.
Das Soll ist höchstens 3 ms, die Grenze 10 ms. Der Wert ist eine untere Schranke für L1 zwischen zwei
Knoten.

Die Firmware zeigt L1 zweifach:
- **nach der Formel:** L1 = (RTT − intern)/2 + intern (Auftrag 7.3);
- **direkt:** Druck bis `ledcWrite` auf derselben Uhr, weil Sender und Empfänger derselbe Knoten sind
  (Entwurf 2.6).

Der Unterschied beider Werte zeigt, wie gut die Annahme gleicher Hin- und Rückwege trägt.

## 0 Vorbereitung

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 0.1 | Reset-Taste – die Statistik beginnt bei 0 | Kopf wie T-L08a 1.1 und 1.2, Modus Schleife extern | Reset über RTS um 13:30:13 (`rst:0x15`). Kopf wortgleich wie T-L08a 1.1 und 1.2 mit `begin 0x00000000 ok`, Modus Schleife extern; `[    1.550 s] Partner lebt (Alive 1)` | ok |
| 0.2 | Dashboard öffnen und offen lassen | Chip „live · Push vom Board“, Karten 05 und 06 sichtbar | Das Handy war 1,0 s nach dem Reset wieder im WLAN; die Live-Verbindung steht ab 154,8 s. Karten 05 und 06 sichtbar (Jan) | ok |
| 0.3 | `p` | L1 Anzahl 0, Pings steigen | bei 155 s: L1 Anzahl 0; Pings 1540 = Pongs 1540; RTT max schon 4261 us | ok |

## 1 L1s – 100 Drücke

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 1.1 | Taster 100-mal drücken, mit mindestens 200 ms Pause | 100 Zeilen `Quittung Zaehler n: L1 … us`, keine mit `-- UEBER 10 ms` | 104 Drücke von 238,9 bis 451,7 s. Abstand zwischen zwei Drücken 1431–4242 ms, Median 1967 ms; Druckdauer 98–289 ms. Lesbar sind 96 Quittungszeilen (B1), keine davon mit `-- UEBER 10 ms` | ok |
| 1.2 | `p` | `L1 Anzahl 100`; p95 ≤ 3000 us; max ≤ 10 000 us; `ueber 10 ms 0`; `Quittungen fremd 0` | `L1 Anzahl 104, letzte 994 us, direkt 1351 us, p95 1300 us, max 1689 us, ueber 10 ms 0; Quittungen fremd 0` | ok – p95 1,3 ms ≤ 3 ms, max 1,7 ms ≤ 10 ms |
| 1.3 | letzte zehn Zeilenpaare: `seit Druck` (direkt) gegen `L1` (Formel) | Differenz je Druck notieren | Die zehn letzten lesbaren Paare, Zähler 88–103, als direkt − Formel: 353, 345, 359, 369, 368, 376, 358, 360, 386, 403 us. Direkt lag bei 1317–1454 us, die Formel bei 958–1068 us | notiert |
| 1.4 | Karte 06, Urteil | „ok – L1 p95 … höchstens 3 ms (LNFA-11)“ | wie erwartet (Jan) | ok |
| 1.5 | Karte 01 | Quelle `CAN`, der Soll wechselt je Druck | Quelle `CAN`, der Soll wechselte je Druck (Jan); seriell wechselt der Befehl je Druck zwischen an und aus | ok |

## 2 RTT – 1000 Pings

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 2.1 | mindestens 100 s warten (ein Ping je 100 ms), `p` | Pings ≥ 1000, Pongs = Pings (±1), fremd 0 | bei 531 s: Pings 5289 = Pongs 5289, fremd 0; Partner lebt, empfangen 5288, verpasst 0, Timeouts 0 | ok |
| 2.2 | RTT p50, p95 und max aus `p` | notieren; LNFA-03 (≤ 5 ms) gilt für zwei Knoten, hier untere Schranke | p50 2200 us, p95 2200 us, max 4261 us. Der Höchstwert stand schon vor dem ersten Druck (0.3) | notiert |
| 2.3 | Karte 06, Zeile RTT | dieselben Werte wie `p` | 2200 · 2200 · 4261 µs, wie `p` (Jan) | ok |

## 3 Takt bei offenem Dashboard

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 3.1 | `t` | `verfehlt 0`; Abweichung seit Start ≤ 1000 us, letzte Sekunde ≤ 200 us (LNFA-06); CAN-Arbeit je Tick notieren | bei 461 s: `Abweichung max 10 us letzte Sekunde, 511 us seit Start; verfehlt 365`. Arbeit je Tick seit Start: Anwendung max 1095 us, CAN max 979 us; `handleClient` max 244,5 ms; Pegelproben verworfen 2. Stack frei: Anwendung 2912, Diagnose 1176, HTTP 5248, `ACAN2517Handler` 316 Byte. Heap frei 247 624, min. 218 480 Byte. Danach ohne Drücke: `verfehlt 369` bei 531,5 s und bei 541,5 s; bei 1127,4 s, weiter ohne Drücke und bei offenem Dashboard, `verfehlt 398`, Abweichung seit Start unverändert 511 us | Abweichung – `verfehlt` 365 statt 0 (LNFA-06); Abweichung seit Start und letzte Sekunde ok |
| 3.2 | Karte 04, Zeile Tasks | dieselben Takt-Werte wie `t` | Karte 04: `359 verfehlt` (Jan). Die Karte zeigt dasselbe Feld `tick_verfehlt` wie `t` (`web/src/js/karten/board.js`). Abgelesen wurde nach 13:44, also nach mehr als 820 s Laufzeit [abgeleitet aus der Uhrzeit], als `t` schon mindestens 369 meldete | offen – Karte und `t` stimmen nicht überein, ungeklärt |
| 3.3 | Karte 05, CAN-Arbeit je Tick | max letzte Sekunde und seit Start notieren | seriell (`c` bei 462 s): max 503 us letzte Sekunde, 979 us seit Start. Karte 05: 979 µs seit Start, wie `c` (Jan) | ok |

## 4 Urteil

| Kriterium | Urteil |
|---|---|
| LNFA-11: L1 p95 ≤ 3 ms, max ≤ 10 ms, 0 über der Grenze (1.2) | ok – 104 Drücke, p95 1300 us, max 1689 us, 0 über 10 ms |
| Differenz L1 direkt gegen Formel notiert (1.3) | ok – direkt liegt 345–403 us über der Formel |
| RTT über 1000 Pings gemessen (2.1, 2.2) | ok – 5289 Pings, p50 2200 us, p95 2200 us, max 4261 us |
| LNFA-06/07: `verfehlt 0` bei offenem Dashboard (3.1) | **Abweichung** – `verfehlt 365` nach 461 s, 369 nach 531 s, 398 nach 1127 s (C1) |

## 5 Befunde des Durchgangs 2026-09-12

- **C1 – der Takt verfehlt Ticks.**
  - **Messung:** `verfehlt` stand bei 461 s auf 365, bei 531 s auf 369 und bei 1127 s auf 398. Zwischen 541 und 1127 s wurde nicht gedrückt, das Dashboard war offen: 29 in 586 s.
  - **Spitzen:** Die Arbeit je Tick erreichte seit Start 1095 us in der Anwendung und 979 us im CAN-Teil. Erwartet sind 0,2–0,4 ms je CAN-Tick (README, „Tasks“). Wann die Spitzen fielen, zeigt `t` nicht.
  - **Vergleich:** In T-L08a 1.7 (22 s nach dem Reset, ohne Dashboard und ohne Drücke) stand `verfehlt 0`.
  - **Eingegrenzt:** Drücke sind keine Voraussetzung – der Zähler steigt auch ohne sie. Ob das offene Dashboard der Auslöser ist, trennt erst eine Messung ohne Dashboard; T-L10a 1.3 misst 10 min mit offenem Dashboard und ohne Drücke.
- **C2 – Ausreißer bei der Latenz.**
  - **RTT:** Der Höchstwert 4261 us fiel in die ersten 155 s, vor dem ersten Druck.
  - **L1:** Fünf Drücke liegen bei 1670–1689 us, jeweils mit RTT 3287–3313 us (Zähler 25, 31, 47, 49 und 80). Die übrigen lesbaren Werte liegen bei 923–1297 us, Median 985 us.
- **C3 – direkt liegt über der Formel.** Der Unterschied beträgt 345–403 us und bestätigt T-L08a, B4.
- **C4 – Live-Verbindung.** Sie wurde seit dem Reset 28-mal getrennt und 28-mal neu aufgebaut, wie in T-L08a, B2.
- **C5 – serielle Ausgabe.**
  - **Quittungen:** Von 104 Quittungszeilen sind 96 lesbar.
  - **`p` in 1.2:** Der Ausgabe fehlen RTT p95 und max samt dem Anfang der L1-Zeile; die Werte oben stammen aus einem zweiten `p` bei 531 s (T-L08a, B1).
- **Rohflanken.** Beim Drücken 103-mal `1`. Beim Loslassen 86-mal `1`, 14-mal `2`, 3-mal `3` und einmal `4`.

## 6 Durchgang 2 – Takt-Diagnose, ohne Warten und Stempel (gemessen 2026-09-12)

**Anlass:** T-L07 E3 und Entwurf 2a, Abschnitt 4.1. Die Schritte folgen Abschnitt 1 und 3; neu sind die Zeilen
`Frueh` mit `ohne Warten`, `Abstaende` und `Stempel`.
- **Firmware:** `knoten_a` ab `3a488a9`, ohne `src/zugang.h`; geflasht von Jan.
- **Dashboard:** Handy im WLAN `AMR-KNOTEN-A`, Seite offen, Bildschirmsperre aus.
- **Mitschrift:** Mitschreiber mit Rechnerzeit; die Befehle sendet Claude. Gezählt wird über die Zähler der Firmware
  (T-L08a, B1).

**Durchgang 2026-09-12 ab 16:35:**
- **Reset:** über RTS um 16:35:12 (`rst:0x15`); das Öffnen des Ports hatte das Board 3 s vorher schon einmal neu gestartet.
- **Dashboard:** Das Handy war 1,0 s nach dem Reset im WLAN. Die Seite verband sich erst nach dem Neuladen, Live-Verbindung
  ab 37,4 s.
- **Drücke:** Zähler 1 bei 58,1 s, Zähler 100 bei 195,1 s (Jan).
- **Befehle:** `p` bei 210,6 s und `t` bei 214,7 s auf Jans „fertig“, danach 10 min Ruhe.
- **Ruhe und Ende:** Ruhe von 16:38:50 bis 16:48:51, dann `t`, `c`, `p` und `s`; Ende 16:49:09.

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 6.0 | MAC vergleichen, dann `make -C Code/esp32s3 flashen ENV=knoten_a PORT=…` (Jan) | `MAC: e0:72:a1:d8:63:f8`; `Hash of data verified`; Flash 878 817 Byte [gemessen 2026-09-12, Bau von `3a488a9`] | Die Ausgabe des Flash-Laufs liegt nicht vor (Jan: „knoten_a ist geflasht“). `t` zeigt die Zeile `ohne Warten`; die Firmware stammt also mindestens aus `3a488a9` | offen – MAC und Hash nicht notiert |
| 6.1 | Reset über RTS, `t` nach `Bereit.` | Kopf wie T-L08a 1.1 und 1.2; Zeile `Frueh` mit `ohne Warten`, Zeile `Abstaende`; `verfehlt 0` | Kopf `begin 0x00000000 ok`, Modus Schleife extern; `[    1.550 s] Partner lebt (Alive 1)`. `t` bei 1,6 s: `Abweichung max 0 us letzte Sekunde, 6 us seit Start; verfehlt 0`; `Frueh eigen 0, fremd 0`, `ohne Warten 0`; lesbar die Fächer 900–1000 8 und 1000–1100 35; Arbeit je Tick max 473 us, CAN 416 us seit Start; Heap frei 242 628 Byte, min. 238 124 Byte | ok |
| 6.2 | Live-Verbindung, dann `t` | Karten 05 und 06 sichtbar; `t` notieren | Live-Verbindung erst ab 37,4 s, nach dem Neuladen der Seite. `t` bei 38,4 s: `Abweichung max 475 us letzte Sekunde, 487 us seit Start; verfehlt 13`; `Frueh eigen 1, fremd 12`, die Zahl zu `ohne Warten` fehlt (B1); Abstände max 1479 us, Fächer 500–600 11, 600–700 1, 700–800 1, 900–1000 2904, 1000–1100 33 992, 1200–1300 1, 1300–1400 1, 1400–1500 11; Arbeit je Tick max 723 us (652 us letzte Sekunde), CAN 568 us; Heap frei 248 644 Byte, min. 230 448 Byte | notiert – 13 verfehlt schon vor dem ersten Druck |
| 6.3 | Taster 100-mal drücken, mindestens 200 ms Pause | je Druck vier Zeilen, die vierte `Stempel Zaehler z: Druck +… us, Empfang +… us (Tick +1), ledcWrite +… us, Quittung +… us (Tick +1)` [erwartet: Empfang und Quittung je im nächsten Tick, Entwurf 4] | 100 Drücke (`L1 Anzahl 100` in 6.4), Zähler 1 bei 58,1 s bis Zähler 100 bei 195,1 s. Lesbar sind 86 Quittungs-, 50 LED- und 92 Stempel-Zeilen (B1). Empfang im Tick +1 bei 91 von 92, einmal +2; Quittung im Tick +1 bei allen 92. Lagen im Tick als Median (min–max): Druck 18 us (15–279), Empfang 295 us (276–439), `ledcWrite` 362 us (340–518), Quittung 256 us (176–532) | ok – Empfang und Quittung im nächsten Tick |
| 6.4 | `p` und `t` | L1 p95 ≤ 3000 us, max ≤ 10 000 us (LNFA-11); `t` notieren | `p` bei 210,6 s: `L1 Anzahl 100, letzte 1012 us, direkt 1341 us, p95 1200 us, max 1504 us, ueber 10 ms 0; Quittungen fremd 0`; Pings 2093 = Pongs 2093, RTT p50 2200 us, p95 2200 us, max 4186 us; Partner lebt, verpasst 0, Timeouts 0. `t` bei 214,7 s: `Abweichung max 7 us letzte Sekunde, 516 us seit Start; verfehlt 272`; `Frueh eigen 22 (holt auf), fremd 250 (ohne)`; `ohne Warten` 259 – der Bezeichner ist zum Teil verloren, die Zahl steht an seiner Stelle vor `Ticks 213233` (B1); Abstände max 1516 us, lesbar 400–500 9, 800–900 11, 900–1000 18 889, 1000–1100 65 535+, 1100–1200 11, 1200–1300 87, 1300–1400 25, 1400–1500 141, 1500–1600 8, die Fächer von 500 bis 800 us fehlen; Arbeit je Tick max 1051 us seit Start; Pegelprobe #275, größte Lücke 204 us; `handleClient` max 262,5 ms; Verworfen alles 0; Heap frei 246 168 Byte, min. 218 860 Byte | ok – LNFA-11 mit p95 1,2 ms und max 1,5 ms; Takt: Überlauf (F1) |
| 6.5 | 10 min ohne Bedienung bei offenem Dashboard, dann `t`, `c`, `p` | `t` notieren; rx = tx, verpasst 0 | Ruhe von 218,6 bis 819,2 s ohne Druck (die Quittungszeilen blieben bei 88); 4 Abrisse der Live-Verbindung. `t` bei 819,4 s: `Abweichung max 9 us letzte Sekunde, 516 us seit Start; verfehlt 399`; die Zeile `Frueh` fehlt ganz (B1); Abstände 817 928 seit Start, max 1516 us, Fächer 400–500 22, 500–600 244, 600–700 34, 700–800 88, 800–900 11, 900–1000 und 1000–1100 je 65 535+, 1100–1200 11, 1200–1300 88, 1400–1500 251, 1500–1600 10, das Fach 1300–1400 fehlt; Arbeit je Tick max 375 us letzte Sekunde, 1051 us seit Start; CAN max 943 us seit Start; Pegelprobe #866, größte Lücke 35 us; `handleClient` max 262,5 ms; Verworfen alles 0; Heap frei 249 292 Byte, min. 217 636 Byte. `c`: rx 50 639 = tx 50 639, tx_voll 0, rx_stau 0, rx_fremd 0, rx_ueberlauf 0; TEC 0, REC 0; RX-Puffer max 3/32. `p`: Pings 8261, Pongs 8260, fremd 0; RTT p50 2200 us, p95 2200 us, max 4186 us; Partner lebt, empfangen 8260, verpasst 0, Timeouts 0. `s`: `1 Geraet(e)`, Pegelprobe ok, `Betaetigungen 100, Rohflanken gesamt 218` | ok – rx = tx, verpasst 0; Takt: 127 verfehlt in 604,7 s Ruhe (F5) |
| 6.6 | Stempel auswerten | je Druck die Lagen von Druck, Empfang, `ledcWrite` und Quittung und die Tick-Abstände; daraus a und b wie in 1.3 | 43 Drücke mit allen drei Zeilen, 79 mit Quittung und Stempel [abgeleitet aus den lesbaren Zeilen]. a = t_rx − t0: Median 1282 us (1105–2112), gleich 1000 us + Empfang − Druck bis auf −4 bis 14 us – der Empfangstick begann im Takt. b = t3 − `ledcWrite`: Median 625 us (547–1031). Die RTT liegt bei 77 von 79 Drücken um 108 bis 307 us (Median 265 us) unter 1000 us × (Ticks) + Quittung − Druck – der Quittungstick begann früh. direkt − Formel: Median 322 us (142–687, n = 41) | ok – F2, F3 |

**Deutung von 6.4 und 6.5** [abgeleitet, Entwurf 2a, 4.1]:

| Befund | Deutung |
|---|---|
| `ohne Warten` ≈ `frueh fremd` ≈ `verfehlt`; besetzte Fächer zwischen 500 und 900 µs und zwischen 1100 und 1500 µs; Arbeit je Tick max über 500 µs | Überlauf der halben Periode |
| `frueh eigen` ≈ `verfehlt` | Verspätung des Weckrufs |
| `frueh fremd` ≈ `verfehlt`, `ohne Warten` ≈ 0 | früher Start durch einen Scheduler-Aufruf auf Core 1 |

### Befunde Durchgang 2

- **F1 – der Überlauf der halben Periode ist bestätigt.**
  - **Zähler** [gemessen, 6.4]: `ohne Warten` 259, `frueh fremd` 250, `verfehlt` 272, `frueh eigen` 22. Die späten Fächer
    von 1100 bis 1600 µs enthalten zusammen 272 Abstände – so viele, wie `verfehlt` zählt.
  - **Deutung** [abgeleitet]: erste Zeile der Tabelle oben. Die 22 eigenen und die Fächer 400–500 und 1500–1600 µs
    (9 und 8) deuten auf einige verspätete Weckrufe daneben [Einschätzung].
- **F2 – der Empfangstick dauert länger als die halbe Periode.**
  - **Messung** [abgeleitet aus den Stempeln, 6.6]: Bei 77 von 79 Drücken begann der Quittungstick 108 bis 307 µs zu
    früh. Der Empfangstick dauerte also 693 bis 892 µs, im Median 735 µs: Empfang, `ledcWrite` und das Senden der
    Quittung liegen im selben Tick.
  - **Folge:** Fast jeder Druck erzeugt einen verfehlten Tick. Weitere entstehen ohne Druck, sobald ein Tick länger als
    500 µs arbeitet – 13 schon vor dem ersten Druck, bei Arbeit bis 723 µs (6.2).
- **F3 – B4 und C3 sind erklärt.**
  - **Rechnung:** direkt − Formel = (a − b)/2. Der Hinweg a ist 1000 µs + Empfang − Druck, weil der Druck früh im Tick
    liegt (Median 18 µs) und der Empfang spät (295 µs). Der Rückweg b schrumpft um den frühen Start des Quittungsticks:
    b = Dauer des Empfangsticks + Quittung − `ledcWrite`.
  - **Werte:** (1282 − 625)/2 = 328 µs gegen gemessen 322 µs im Median [abgeleitet]. Bei den zwei Drücken mit
    Quittungstick im Takt lag direkt − Formel bei 172 und 267 µs.
  - **Einordnung:** Die Formel unterschätzt L1 in der Schleife, weil die Quittung zu früh ankommt – nicht, weil der
    Hinweg länger als ein Tick dauert. Zwischen zwei Knoten hängt der Fehler zusätzlich von der Phasenlage beider Takte
    ab [Einschätzung].
- **F4 – Pegelprobe:** größte Lücke 204 µs gegen 34–36 µs in `solo` (T-L07 N2, N2b) [gemessen].
- **F5 – auch in der Ruhe verfehlt der Takt, jedes Mal mit einem frühen Tick.**
  - **Messung:** 127 verfehlt in 604,7 s ohne Druck bei offenem Dashboard, rund 12,6 je Minute [abgeleitet aus 399 − 272].
    Die frühen Fächer von 400 bis 900 µs enthalten zusammen 399 Abstände – so viele, wie `verfehlt` zählt [gemessen].
  - **Vergleich:** T-L10a D1 nach 120 s rund 3,6 je Minute mit `8e7c941`, K1 ohne Gerät 0. Warum die Rate hier höher liegt,
    ist offen.
- **F6 – Live-Verbindung:** 59 Abrisse zwischen der ersten Live-Verbindung und dem 100. Druck, keiner bis zum Beginn der
  Ruhe, 4 in der Ruhe [gemessen]. Nach dem Reset verband sich die Seite erst nach dem Neuladen (37,4 s).

## 7 Durchgang 3 – Weckruf per Hardware-Timer (gemessen 2026-09-12)

**Anlass:** F1 und F2, Entwurf 2a, Abschnitt 4.2. Seit `1dc4fef` weckt Timer 0 der Gruppe 0 die Task `task_anwendung`;
als Frist gilt die volle Periode statt ~500 µs. Die Schritte sind die von Abschnitt 6.
- **Firmware:** `knoten_a` aus `1dc4fef`, ohne `src/zugang.h`.
- **Dashboard:** Handy im WLAN `AMR-KNOTEN-A`, Seite offen, Bildschirmsperre aus.
- **Mitschrift:** wie in Abschnitt 6, aber `t` an jeder festen Stelle zweimal (T-L07 G2).

**Durchgang 2026-09-12 ab 17:48:**
- **Flashen:** Jan, unmittelbar vor dem Durchgang; die Ausgabe liegt im Gespräch vor.
- **Reset:** über RTS um 17:48:56 (`rst:0x15`).
- **Dashboard:** Das Handy war 1,0 s nach dem Reset im WLAN, die Live-Verbindung steht ab 1,74 s – diesmal ohne Neuladen.
- **Drücke:** Zähler 1 bei 77,4 s, Zähler 100 bei 213,9 s (Jan).
- **Befehle:** Auf Jans „fertig“ gingen um 17:52:47 `p` und zweimal `t` hinaus.
- **Ruhe und Ende:** Ruhe von 17:52:59 bis 18:03:00, dann `t`, `t`, `c`, `p` und `s`; Ende 18:03:22.

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 7.0 | USB-Seriennummer vergleichen, dann `make -C Code/esp32s3 flashen ENV=knoten_a PORT=…` | `E0:72:A1:D8:63:F8` vor dem Flashen; esptool `MAC: e0:72:a1:d8:63:f8`, `Hash of data verified`; PlatformIO Flash 884 577 Byte, `firmware.bin` 884 944 Byte [gemessen 2026-09-12, Bau von `1dc4fef`] | Die Seriennummer ist nur vor dem Flashen von `solo` verglichen (T-L07 6.0). Flash-Lauf (Jan): esptool `MAC: e0:72:a1:d8:63:f8`, viermal `Hash of data verified`, 884 944 Byte ab `0x10000`; PlatformIO Flash 884 577 Byte, RAM 68 272 Byte, `SUCCESS` nach 10,5 s | ok |
| 7.1 | Reset über RTS, `t` nach `Bereit.` | Kopf wie 6.1; `Frueh` mit `ohne Warten 0; Zeitlimit 0`; `verfehlt 0` | Kopf wie 6.1 mit `CAN MCP2518FD begin 0x00000000 ok`, Modus Schleife extern; `[    1.555 s] Partner lebt (Alive 1)`; Pegelprobe im Kopf 18 429 Proben ok. Erstes `t` bei 1,6 s, unvollständig (B1): lesbar `Abweichung max 0 us letzte Sekunde, 9 us seit Start`, `fremd 0`, `ohne Warten 0`, das Fach 900–1000 mit 11; Arbeit je Tick max 541 us seit Start, CAN 466 us; Stack frei Anwendung 2976, Diagnose 1176, HTTP 5288, `ACAN2517Handler` 316 Byte; Heap frei 242 192 Byte, min. 237 536 Byte. Zweites `t` bei 5,6 s, vollständig: `Abweichung max 9 us letzte Sekunde, 16 us seit Start; verfehlt 0`; `Frueh eigen 0 (holt auf), fremd 0 (ohne)`; `ohne Warten 0; Zeitlimit 0; Ticks 4056`; Abstände 4055, max 1016 us, Fächer 900–1000 395 und 1000–1100 3660 | ok |
| 7.2 | Live-Verbindung, dann `t` | `verfehlt 0`, `ohne Warten 0`, `Zeitlimit 0`; besetzt nur 900–1100 µs. In 6.2 standen hier schon 13 verfehlt | Live-Verbindung ab 1,74 s. `t` bei 9,6 und 13,6 s: `Abweichung max 8` bzw. `13 us letzte Sekunde, 16 us seit Start`; `fremd 0`, `ohne Warten 0; Zeitlimit 0`; Ticks 8063 bzw. 12 108; Abstände max 1016 us, Fächer 900–1000 833 bzw. 1251 und 1000–1100 7229 bzw. 10 856. Die Zahl hinter `verfehlt` fehlt beide Male (B1); mit Abständen von höchstens 1016 µs ist sie 0 [abgeleitet]. Arbeit je Tick max 541 us seit Start; Pegelprobe größte Lücke 315 us bei 5,6 s, 45 und 47 us danach; `handleClient` max 10,1 ms; Heap frei 248 756 Byte, min. 237 536 Byte; CAN max 466 us seit Start, Polls 2224 | ok – `verfehlt 0`; in 6.2 standen bei 38,4 s schon 13 |
| 7.3 | Taster 100-mal drücken, mindestens 200 ms Pause | je Druck vier Zeilen wie 6.3; Empfang und Quittung je im Tick +1 | 100 Drücke, Zähler 1 bei 77,4 s bis Zähler 100 bei 213,9 s (Jan). Lesbar sind 99 Taster-, 97 Quittungs- (96 vollständig), 78 LED- (53 mit `seit Druck`) und 100 Stempel-Zeilen (B1), keine mit `-- UEBER 10 ms`. Empfang und Quittung liegen bei allen 100 Drücken im Tick +1. Lagen im Tick als Median (min–max): Druck 15 us (13–257), Empfang 327 us (305–457), `ledcWrite` 411 us (388–573), Quittung 310 us (209–417) | ok – Empfang und Quittung im nächsten Tick |
| 7.4 | `p` und `t` | LNFA-11 wie 6.4. Takt: `verfehlt 0`, `ohne Warten 0`, `Zeitlimit 0`, `Frueh` eigen und fremd 0, besetzt nur 900–1100 µs, solange Arbeit je Tick max unter 1000 µs bleibt. Liegt sie darüber (6.4: 1051 µs), zählt jeder solche Tick `ohne Warten`, ab einem Abstand über 1100 µs auch `verfehlt`, und der Tick danach `frueh eigen` [abgeleitet, Entwurf 4.2, Grenzen] | `p` bei rund 231 s: `L1 Anzahl 100, letzte 1186 us, direkt 1384 us, p95 1300 us, max 1337 us, ueber 10 ms 0; Quittungen fremd 0`; Pings 2298 = Pongs 2298, fremd 0; RTT letzte 2140 us, p50 2200 us, p95 2200 us, max 2394 us; Partner lebt, empfangen 2298, verpasst 0, Timeouts 0, Neustarts 0. `t` bei 235,3 und 239,3 s, beide unvollständig (B1). Lesbar: `Abweichung max 12` bzw. `11 us letzte Sekunde, 211 us seit Start`; `verfehlt 6` (239,3 s); `Frueh eigen 6` (239,3 s), `fremd 0` (beide); `ohne Warten 15` (235,3 s). Die Zahl hinter `Zeitlimit` fehlt beide Male. Abstände max 1207 us (235,3 s); bei 239,3 s die Fächer 700–800 1, 800–900 5, 900–1000 28 119, 1000–1100 65 535+, 1100–1200 5, 1200–1300 1 – sechs Abstände über 1100 µs und sechs unter 900 µs, wie `verfehlt 6` und `eigen 6`. Arbeit je Tick max 311 bzw. 411 us letzte Sekunde, 1193 us seit Start; CAN max 1048 us seit Start. Stack frei: Anwendung 2928, Diagnose 1176, HTTP 5256, `ACAN2517Handler` 316 Byte. Pegelprobe #301, größte Lücke 304 us, Pegelproben verworfen 2; `handleClient` max 16,3 ms; Heap frei 245 744 Byte, min. 216 852 Byte. Gegen 6.4: `verfehlt` 6 statt 272, `ohne Warten` 15 statt 259, `fremd` 0 statt 250, Abweichung seit Start 211 statt 516 us; L1 p95 1300 statt 1200 us, max 1337 statt 1504 us; RTT max 2394 statt 4186 us | ok – LNFA-11 mit p95 1,3 ms und max 1,3 ms. Takt: `verfehlt 6` statt 0, im Muster der Grenze aus Entwurf 4.2 (`eigen` = `verfehlt`, `fremd 0`, Arbeit je Tick über 1000 µs) |
| 7.5 | 10 min ohne Bedienung bei offenem Dashboard, dann `t`, `c`, `p`, `s` | wie 7.4; rx = tx, verpasst 0. In 6.5 kamen in der Ruhe 127 verfehlt dazu | Ruhe von 243 bis 844 s ohne Druck: keine Quittungs- und keine Tasterzeile, kein Abriss der Live-Verbindung. `t` bei 844,2 und 848,2 s, das zweite vollständig: `Abweichung max 13 us letzte Sekunde, 211 us seit Start; verfehlt 6`; `Frueh eigen 6 (holt auf), fremd 0 (ohne)`; `ohne Warten 15; Zeitlimit 0; Ticks 846728`. Abstände 846 727 seit Start, max 1207 us, Fächer 700–800 1, 800–900 5, 900–1000 und 1000–1100 je 65 535+, 1100–1200 5, 1200–1300 1 – außerhalb von 900–1100 µs dieselben wie bei 239,3 s. Arbeit je Tick max 588 us (844 s) bzw. 369 us letzte Sekunde, 1193 us seit Start; CAN max 1048 us seit Start. Pegelprobe #898, größte Lücke 100 bzw. 235 us; `handleClient` max 16,3 ms; Pegelproben verworfen 2; Heap frei 248 880 Byte, min. 216 852 Byte. `c`: `begin 0x00000000, Modus Schleife extern, OPMOD 5`; rx 52 396 = tx 52 396, tx_voll 0, rx_stau 0, rx_fremd 0; TX-Puffer max 0/16, RX-Puffer max 3/32; TEC, REC und `rx_ueberlauf` fehlen (B1). `p`: Pings 8548 = Pongs 8548, fremd 0; RTT p50 2200 us, p95 2200 us, max 2409 us; L1 unverändert; Partner lebt, empfangen 8548, verpasst 0, Timeouts 0. `s`: `1 Geraet(e)`, Pegelprobe ok, `Betaetigungen 100, Rohflanken gesamt 219` | ok – rx = tx, verpasst 0; in der Ruhe kein verfehlter Tick, `Zeitlimit 0` (H1) |
| 7.6 | Stempel auswerten wie 6.6 | Quittungstick im Takt: RTT = 2000 µs + Quittung − Druck, statt im Median 265 µs darunter. direkt − Formel = (Empfang − Druck + `ledcWrite` − Quittung)/2, mit den Medianen aus 6.3 rund 190 µs statt 322 µs [abgeleitet aus F3] | Aus den Zeilen von 7.3 [abgeleitet]: a = t_rx − t0 im Median 1310 us (1089–1412, n = 53), gleich 1000 us + Empfang − Druck bis auf −9 bis +5 us – der Empfangstick begann im Takt. RTT im Median 2296 us (2025–2554, n = 96), gleich 2000 us + Quittung − Druck bis auf −7 bis +202 us: bei keinem Druck mehr als 50 us darunter, der Quittungstick begann also nie früh. Bei 8 Drücken lag sie 84 bis 202 us darüber (Zähler 34, 37, 39, 43, 72, 85, 88, 92): so spät begann der Quittungstick, der Empfangstick dauerte also über 1000 µs. b = t3 − `ledcWrite` im Median 888 us (755–1128, n = 51). direkt − Formel im Median 205 us (89–324, n = 51); L1 nach der Formel im Median 1190 us (1055–1337), direkt 1395 us (1174–1545) | ok – Quittungstick im Takt, direkt − Formel 205 statt 322 µs (H2, H3) |

### Befunde Durchgang 3

- **H1 – der Überlauf der halben Periode ist beseitigt.**
  - **Zähler** [gemessen, 7.4 und 7.5]: nach den Drücken (239 s) und nach der Ruhe (848 s) je `verfehlt 6`, `frueh eigen 6`,
    `fremd 0` und `ohne Warten 15`; `Zeitlimit 0` über 848 s. Durchgang 2: bei 214,7 s 272 verfehlt, 250 fremd und
    259 ohne Warten, bei 819,4 s 399 verfehlt.
  - **Ruhe:** kein weiterer verfehlter Tick in 601 s; Durchgang 2 hatte in 604,7 s 127 (F5).
  - **Muster** [abgeleitet]: `eigen` = `verfehlt` bei `fremd 0` ist die Grenze aus Entwurf 4.2 – ein Tick mit mehr als
    1000 µs Arbeit kommt spät, der nächste am Alarm früh. Das Muster des Überlaufs (`fremd` ≈ `verfehlt`) tritt nicht mehr auf.
- **H2 – alle sechs verfehlten Ticks stammen aus Empfangsticks über 1100 µs.**
  - **Stempel** [abgeleitet, 7.6]: Der Quittungstick begann bei keinem Druck früh. Bei 8 Drücken begann er 84 bis 202 µs zu
    spät, bei sechs davon um mehr als 100 µs (Zähler 37, 39, 43, 72, 85, 88). Um so viel arbeitete der Empfangstick davor
    über 1000 µs hinaus.
  - **Fächer** [abgeleitet]: Diese sechs Drücke ergeben sechs Abstände von 1100 bis 1300 µs und danach, am nächsten
    Alarm, sechs von 700 bis 900 µs. Genau so sind in 7.4 und 7.5 die Fächer außerhalb von 900–1100 µs besetzt.
  - **Arbeit** [gemessen]: je Tick max 1193 µs seit Start, im CAN-Teil 1048 µs; in 6.4 waren es 1051 µs.
- **H3 – die Formel unterschätzt L1 in der Schleife weniger.**
  - **Werte** [gemessen, 7.6]: direkt − Formel im Median 205 µs (89–324) statt 322 µs; RTT im Median 2296 µs.
  - **Rechnung** [abgeleitet]: Mit dem Quittungstick im Takt gilt RTT = 2000 µs + Quittung − Druck, mit den Medianen aus
    7.3 also 2295 µs. Und direkt − Formel = (Empfang − Druck + `ledcWrite` − Quittung)/2 = 207 µs.
- **H4 – offen.**
  - **`ohne Warten`:** 15 Ticks, davon 8 den Drücken aus H2 zugeordnet. Die übrigen 7 zeigen die Stempel nicht; ihre
    Abstände blieben unter 1100 µs, sonst hätte `verfehlt` sie gezählt [abgeleitet].
    - **Zeitraum** [gemessen]: zwischen 13,6 s (`ohne Warten 0`) und 235,3 s (15), also in Anlauf, 100 Drücken und `p` bei
      231 s. In der Ruhe kam keiner hinzu. Auch die Ausgaben von `t` bei 235,3, 239,3 und 844,2 s mit je acht Zeilen zählten
      keinen: Bei 848,2 s standen weiter 15.
    - **Kandidaten** [abgeleitet aus den Stempeln, H6]: Zähler 21 mit einem Quittungstick 30 µs zu spät, knapp auch Zähler 23
      mit 9 µs (die Streuung reicht bis −7 µs). Dazu kommen die 10 Drücke ohne auswertbare Zeilen. Der Rest lässt sich nicht
      zuordnen.
  - **Überlänge:** zugeordnet in H6. Für `verfehlt 0` bei Drücken müsste der Empfangstick unter 1000 µs bleiben. Rückfälle
    sind eine Lastformung oder weniger SPI je Tick (Risiko R5 im Entwurf) – Entscheidung Jan.
- **H5 – Nebenwerte** [gemessen]:
  - RTT max 2409 µs gegen 4186 µs.
  - rx = tx 52 396, Pings 8548 = Pongs 8548, verpasst 0.
  - 78 Abrisse der Live-Verbindung bis zum Beginn der Ruhe, keiner in der Ruhe (Durchgang 2: 59 und 4).
  - Größte Lücke der Pegelprobe je `t` zwischen 19 und 315 µs.
  - Stack frei der Anwendung 2928 Byte, Heap min. 216 852 Byte.
  - In `c` fehlen TEC, REC und `rx_ueberlauf` (B1).
- **H6 – Kollisionsprüfung: vier der acht späten Drücke fallen auf einen planmäßigen Rahmen im Drucktakt** (nachträglich aus
  der Mitschrift, 2026-09-12 abends).
  - **Bezug** [abgeleitet]:
    - Der Plan des Zyklussenders beginnt bei 1514 ms. `Partner lebt (Alive 1)` kam bei 1555 ms; der Heartbeat liegt 40 ms nach
      dem Start und wird im Tick danach gelesen.
    - Die Lage eines Drucks im Plan ist (P − 1514 ms) mod 100 ms, mit P als Drucktakt aus der Tasterzeile.
    - Auswertbar sind 90 Drücke mit Quittungs- und Stempelzeile. Es fehlen die Zähler 6, 14, 17, 20, 38, 52, 62, 67, 70
      und 82 (B1).
  - **Gegenprobe des Bezugs** [abgeleitet]: Alle 8 Drücke, deren Drucktakt laut Plan selbst einen Rahmen liest, zeigen `Druck`
    +161 bis +257 µs statt im Median 15 µs. Das sind die Lagen 1 (Ping, dazu der Pong), 2 (Pong), 21 (Taster) und 31
    (LED-Status).
  - **Empfangstick R** [abgeleitet aus den Stempeln]:

    | `Empfang` in R | Drücke | Quittungstick über 50 µs zu spät |
    |---|---|---|
    | ab 380 µs, Median 425 µs | 9 | 7 – Zähler 34, 37, 39, 43, 85, 88, 92 |
    | unter 380 µs, Median 326 µs | 81 | 1 – Zähler 72 |

  - **Dem Plan zugeordnet:**
    - **Lage 0:** Der Ping geht im Drucktakt mit hinaus. R liest ihn mit den beiden anderen Rahmen und sendet den Pong. Zu spät
      waren alle 3 Drücke (Zähler 34, 43, 88; 94–116 µs).
    - **Lage 40:** Der Heartbeat geht im Drucktakt mit hinaus, R liest ihn. Zu spät war 1 von 2 (Zähler 92 mit 84 µs,
      Zähler 63 nicht).
    - **Lage 9, 19, 39:** R sendet zusätzlich einen planmäßigen Rahmen. Zu spät war 1 von 4 (Zähler 72, Heartbeat, 151 µs).
    - **Lage 50:** Der Fehler-Rahmen kommt nur jede Sekunde. Beide Drücke dort zeigen keinen dritten Rahmen, keiner kam zu spät.
  - **Nicht zugeordnet:** die Zähler 37, 39 und 85 an den Lagen 66, 98 und 12.
    - Sie zeigen Mehrarbeit schon im Drucktakt (`Druck` +82 bis +118 µs) und in R `Empfang` ab 425 µs.
    - An diesen Lagen sieht der Plan keinen Rahmen vor.
    - Die Lage der Diagnose (alle 100 ms) ist nicht rekonstruierbar: Ihr Startwert fällt in `setup()`, und jeder
      übersprungene Millisekundenwert verschiebt sie.
  - **Folge für eine Lastformung** [abgeleitet]:
    - Die Regel „kein planmäßiger Rahmen und keine Diagnose in einem Tick, der empfangen hat“ hätte von den acht nur
      Zähler 72 erfasst.
    - Bei den Zählern 34, 43, 88 und 92 empfing der Drucktakt nichts (`Druck` +13 bis +16 µs). Der planmäßige Rahmen ging
      dort hinaus und kam in R zurück.
    - Eine Regel müsste deshalb an der Kette Drucktakt → Empfangstick ansetzen – Entwurf und Entscheidung Jan.

## 8 Durchgang 4 – Sendedeckel mit Rangfolge (Vorlage, 2026-09-12)

**Anlass:** H2 und H6, Entwurf 2a §4.3. Seit `4cb1613` gilt:
- Quittung, Pong und der Befehl bei Druck gehen sofort.
- Raster und Änderungen warten auf einen ruhigen Tick, höchstens 5 ms.
- Je Tick gehen höchstens 2 Sendungen hinaus.

Der Empfangstick eines Drucks liest und sendet damit nur noch je einen Rahmen. Nur bei Lage 1 liest er zwei: Dort beantwortet der
Drucktakt den Ping. Die Schritte sind die von Abschnitt 7.
- **Firmware:** `knoten_a` aus `38e5e41`, ohne `src/zugang.h` – derselbe Flash wie T-L08a 7.0.
- **Dashboard:** Handy im WLAN `AMR-KNOTEN-A`, Seite offen, Bildschirmsperre aus.
- **Mitschrift:** wie in Abschnitt 7, `t` an jeder festen Stelle zweimal.

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 8.0 | nur, wenn T-L08a 7 nicht unmittelbar davor lief: Seriennummer vergleichen und flashen wie T-L08a 7.0 | wie T-L08a 7.0 | | |
| 8.1 | Reset über RTS, nach `Bereit.` zweimal `t` | Kopf wie 7.1. `verfehlt 0`, `ohne Warten 0`, `Zeitlimit 0`. Neue Zeile `Zuletzt    ohne Warten keiner; laengste Arbeit … us bei … s (rx …, tx …)` | | |
| 8.2 | Live-Verbindung, dann zweimal `t` | wie 7.2 | | |
| 8.3 | Taster 100-mal drücken, mindestens 200 ms Pause | je Druck vier Zeilen wie 7.3; Empfang und Quittung je im Tick +1. Lagen im Tick [abgeleitet, Entwurf 4.3]: `Druck` rund 15 µs wie in 7.3; `Empfang` und `Quittung` je rund 150–230 µs statt 327 und 310 µs; `ledcWrite` rund 84 µs nach `Empfang` wie in 7.3 | | |
| 8.4 | `p` und zweimal `t` | LNFA-11 wie 6.4. Takt: `verfehlt 0`, `ohne Warten 0`, `Zeitlimit 0`, `Frueh` eigen 0 und fremd 0, besetzt nur 900–1100 µs; Arbeit je Tick max unter 1000 µs [abgeleitet: der Empfangstick eines Drucks rund 500–550 µs, 4.3]. `Zuletzt`: rx und tx des längsten Ticks je höchstens 2 [abgeleitet, `test_schleife`]. RTT aus `p` notieren | | |
| 8.5 | 10 min ohne Bedienung, dann zweimal `t`, `c`, `p`, `s` | wie 7.5: `verfehlt 0`, `ohne Warten 0`; rx = tx, verpasst 0. `Zuletzt` wie in 8.4, solange in der Ruhe kein längerer Tick kam | | |
| 8.6 | Stempel auswerten wie 7.6 | Empfangs- und Quittungstick im Takt: a = 1000 µs + Empfang − Druck; RTT = 2000 µs + Quittung − Druck, im Median rund 2140–2220 µs statt 2296 µs. direkt − Formel = (Empfang − Druck + `ledcWrite` − Quittung)/2, rund 110–150 µs statt 205 µs. Kein Quittungstick über 50 µs zu spät (H2) [abgeleitet, Entwurf 4.3] | | |
| 8.7 | Kollisionsprüfung wie H6, Bezug wie dort | Lage 0: Der Ping geht nicht im Drucktakt, sondern 3 ms später hinaus; R hat 1 RX und 1 TX. Lage 1: R liest Befehl und Pong. Lagen 9, 19, 39 und 40: kein Planrahmen im Drucktakt oder in R. `Druck` über +80 µs ohne Rahmen im Drucktakt (Muster der Zähler 37, 39, 85) notieren – dort greift die Rangfolge nicht (Entwurf 4.3, Grenzen) | | |
| 8.8 | Ausreißer zuordnen: `Zuletzt` gegen die Zeitstempel der Taster-, Quittungs- und `t`-Zeilen | Für H4: fällt der längste Tick auf einen Druck, ein `t` oder den Anlauf? Mit rx/tx des Ticks | | |
