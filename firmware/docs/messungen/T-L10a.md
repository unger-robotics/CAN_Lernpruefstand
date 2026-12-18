# T-L10a – Verlust und Flut, ein Knoten in Schleife extern (Umgebung `knoten_a`)

Protokoll · Stand 2026-09-13 · Auftrag `docs/plan/auftrag-lab-can.md`, Abschnitt 10 · Gate G-L2a

- **Entwurf:** `docs/entwurf/stufe-2a.md`, Abschnitt 5.6 (Flut).
- **Firmware:** Stufe 2a ab Commit `ee59640`.
- **Durchgänge:** am 2026-09-12 auf `8e7c941` gemessen (Abschnitte 0 bis 3, Urteil in 4, Befunde in 5), dazu der
  Kontrolllauf K1 ohne WLAN-Gerät auf demselben Stand (Abschnitt 6). Durchgang 2 auf `38e5e41` mit Sendedeckel
  (Abschnitt 7) ist vorbereitet, aber noch nicht gemessen.
- **Voraussetzung:** T-L08b bestanden.

Kennzeichnung wie in der README: `[gemessen]`, `[erwartet]`, `[abgeleitet]`. Urteil: ok · Abweichung · offen.

**Durchgang 2026-09-12, 13:49 bis 14:00:**
- **Firmware:** dieselbe wie in T-L08a und T-L09a, also `knoten_a` aus `8e7c941`, ohne `src/zugang.h`.
- **Reset:** über RTS statt über die Reset-Taste (`rst:0x15`).
- **Rollen:** Die seriellen Befehle sendet Claude in fester Folge. Das Dashboard lief auf Jans Handy mit eingeschaltetem Bildschirm; Ablesungen von Jan tragen „(Jan)“.
- **Dashboard:** Die Live-Verbindung stand ab 20 s ohne Unterbrechung bis zum Ende, die Flut eingeschlossen.
- **Zusatz:** Außerhalb der Vorlage kam bei 120 s ein `t`, das den Ablauf nicht berührt.
- **Wächter:** Er lief über das Log und meldete von 13:52 bis 14:00 weder Neustart noch Absturz, weder `Partner abwesend` noch einen Wechsel des CAN-Zustands.

Die Grenzen:

| Anforderung | Grenze |
|---|---|
| LNFA-12, Dauerlauf | 10 min Heartbeat alle 100 ms, 0 von 6000 verpasst |
| LNFA-12, Flut `f` | 60 s mit 500 Heartbeats je Sekunde, höchstens 0,1 % Verlust (30 von 30 000), kein Bus-Off, kein Reset |
| LNFA-08 | `heap.min_frei` stabil |
| LNFA-06 | `tick_verfehlt` 0 |

Die Flut sendet `X_HEARTBEAT` mit fortlaufendem Alive. Den Verlust zählen die Alive-Lücken beim Empfänger;
in der Schleife ist das derselbe Knoten.

## 0 Vorbereitung

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 0.1 | Reset-Taste, Dashboard öffnen und offen lassen | Modus Schleife extern, Karten 05 und 06 sichtbar | Reset über RTS um 13:49:02 (`rst:0x15`); `begin 0x00000000 ok`, Modus Schleife extern; `[    1.549 s] Partner lebt (Alive 1)`. Das Handy war nach 3,0 s im WLAN, die Live-Verbindung stand ab 3,8 s, nach einer Trennung bei 4,8 s wieder ab 7,2 s. Karten 05 und 06: (Jan) | ok seriell; Karten offen |
| 0.2 | `t` | Heap: frei und min. notieren (Start) | bei 4,1 s: Heap frei 242 696 Byte, min. 224 528 Byte. Schon jetzt `verfehlt 5`, Abweichung max 482 us seit Start, `handleClient` max 8,9 ms | notiert |

## 1 Dauerlauf 10 min

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 1.1 | 10 min nichts bedienen, dann `p` | Partner lebt, empfangen ≥ 6000, verpasst 0, Timeouts 0 | bei 607 s: Partner lebt, empfangen 6058, verpasst 0, Timeouts 0, Neustarts 0; Pings 6058 = Pongs 6058; RTT p50 2200 us, p95 2200 us, max 4096 us | ok |
| 1.2 | `c` | rx_ueberlauf 0, rx_stau 0, tx_voll 0, TEC 0, REC 0 | rx 37 016 = tx 37 016, tx_voll 0, rx_stau 0, rx_fremd 0, rx_ueberlauf 0; TEC 0, REC 0 (der Rest der Zeile fehlt, T-L08a B1) | ok |
| 1.3 | `t` | `verfehlt 0`; Heap min. wie in 0.2 – Abweichung notieren (LNFA-08) | bei 609,3 s: `Abweichung max 11 us letzte Sekunde, 505 us seit Start; verfehlt 57`. Heap frei 251 328 Byte, min. 224 528 Byte – gleich wie in 0.2. Arbeit je Tick seit Start: Anwendung 662 us, CAN 533 us; `handleClient` max 152,2 ms. Verlauf: `verfehlt` 5 bei 4,1 s, 28 bei 120 s (zusätzliches `t`; Karte 04 kurz davor `24 verfehlt`, Jan), 57 bei 609 s | Abweichung – `verfehlt 57` statt 0 (LNFA-06); Heap min. stabil (LNFA-08) ok |

## 2 Flut 60 s

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 2.1 | `f` | `[… s] Flut laeuft: 500 Heartbeats/s ueber 60 s -- f erneut bricht ab` | `[  610.347 s] Flut laeuft: 500 Heartbeats/s ueber 60 s -- f erneut bricht ab` | ok |
| 2.2 | nach etwa 20 s `c` | Zeile `Flut       laeuft: gesendet …` mit rund 500 je Sekunde, Lücken 0; Karte 05 zeigt die Flut-Zeile | `Flut       laeuft: gesendet 10039, empfangen 10038, Luecken 0, tx_voll 0, noch 39 s` – rund 500 je Sekunde; rx 48 204, tx 48 205; TEC 0, REC 0. Karte 05: (Jan) | ok seriell; Karte offen |
| 2.3 | nach 60 s und 100 ms Nachlauf | `Flut Ende: gesendet 30000, empfangen 30000, Luecken 0, rx_ueberlauf 0` und `Flut Ende: tx_voll 0, rx_stau 0, tick_verfehlt +0, TEC max 0, Bus-Off nein` [erwartet] | `[  670.447 s] Flut Ende: gesendet 30000, empfangen 30000, Luecken 0, rx_ueberlauf 0` und `[  670.447 s] Flut Ende: tx_voll 0, rx_stau 0, tick_verfehlt +6, TEC max 0, Bus-Off nein` | Abweichung nur bei `tick_verfehlt +6` statt +0; sonst wie erwartet |
| 2.4 | Verlust = (gesendet − empfangen) / gesendet | ≤ 0,1 %, also höchstens 30 (LNFA-12) | (30 000 − 30 000) / 30 000 = 0 % [abgeleitet] | ok |
| 2.5 | `t` | Laufzeit weiter – kein Reset; CAN-Arbeit je Tick max notieren; Stack frei aller Tasks > 0 | bei 672,4 s, die Laufzeit lief weiter; `verfehlt 63`. CAN-Arbeit je Tick max 232 us letzte Sekunde, 533 us seit Start – die Flut hob den Höchstwert nicht. Stack frei: Anwendung 2980, Diagnose 1176, HTTP 5232, `ACAN2517Handler` 316 Byte. Die Pegelprobe stand auf #393 wie bei 609 s: in der Flut lief keine | ok |
| 2.6 | `c` und Karte 05 | `letzte (#1)` mit denselben Zahlen wie 2.3 | `Flut       aus -- letzte (#1): gesendet 30000, empfangen 30000, Luecken 0, tx_voll 0`; rx 70 392 = tx 70 392. Karte 05: (Jan) | ok seriell; Karte offen |
| 2.7 | `p` | Partner lebt; RTT-Statistik ist weitergelaufen | Partner lebt, empfangen 36 129, verpasst 0, Timeouts 0; RTT p50 2200 us, p95 2200 us, max 4096 us. Die Zahl der Pings fehlt in dieser Ausgabe (B1); ein `p` um 14:02:27 zeigt Pings 8042 = Pongs 8042 gegen 6058 in 1.1 – die Zählung lief weiter | ok |

## 3 Abbruch

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 3.1 | `f`, nach etwa 5 s erneut `f` | `Flut abgebrochen -- die Bilanz folgt nach 100 ms Nachlauf`; danach die zwei Zeilen `Flut Ende` mit gesendet < 30 000 und Lücken 0 | `f` bei 675,5 s, erneut nach 5,1 s: `[  680.619 s] Flut abgebrochen -- die Bilanz folgt nach 100 ms Nachlauf`, dann `Flut Ende: gesendet 2539, empfangen 2539, Luecken 0, rx_ueberlauf 0` und `Flut Ende: tx_voll 0, rx_stau 0, tick_verfehlt +0, TEC max 0, Bus-Off nein`. `c` danach: `letzte (#2): gesendet 2539, empfangen 2539, Luecken 0, tx_voll 0` | ok |
| 3.2 | während der Flut `x` | `CAN Moduswechsel abgelehnt -- ein Wechsel oder die Flut laeuft` | `x` 2 s nach dem Start der zweiten Flut: `[  677.573 s] CAN Moduswechsel abgelehnt -- ein Wechsel oder die Flut laeuft` | ok |

## 4 Urteil

| Kriterium | Urteil |
|---|---|
| LNFA-12, Dauerlauf: 0 von 6000 verpasst (1.1) | ok – 0 von 6058 verpasst, Timeouts 0 |
| LNFA-12, Flut: Verlust ≤ 0,1 %, kein Bus-Off, kein Reset (2.3 bis 2.5) | ok – 30 000 gesendet und empfangen, Verlust 0 %, TEC max 0, kein Bus-Off, kein Reset |
| LNFA-08: Heap min. stabil (1.3) | ok – min. 224 528 Byte bei 4 s, 609 s und 672 s |
| LNFA-06: `tick_verfehlt` 0 auch während der Flut (2.3, 2.5) | **Abweichung** – `verfehlt 57` nach 609 s ohne Bedienung, `tick_verfehlt +6` in der Flut, +0 im Abbruch (D1) |

## 5 Befunde des Durchgangs 2026-09-12

- **D1 – verfehlte Ticks auch ohne Bedienung.**
  - **Verlauf:** `verfehlt` 5 bei 4,1 s, 28 bei 120 s, 57 bei 609 s, 63 bei 672 s (+6 in der Flut).
  - **Rate:** In den ersten zwei Minuten rund 12 je Minute [abgeleitet: 23 in 116 s], danach rund 3,6 je Minute [abgeleitet: 29 in 489 s], in der Flut 6 in 60 s.
  - **Dashboard:** Die Live-Verbindung stand ab 20 s ohne Unterbrechung – anders als in T-L09a (28 Trennungen). Die Rate hängt also nicht an den Trennungen.
  - **Pegelprobe:** In der Flut lief keine (#393 bei 609 s und bei 672 s), die 6 fielen trotzdem. Ob die Pause gewollt ist, ist nicht geprüft.
  - **Arbeit je Tick:** Die Spitzen blieben unter 1 ms (Anwendung 662 us, CAN 533 us seit Start); die Flut hob sie nicht. `verfehlt` zählt Abstände über 1100 us. Wenn die eigene Arbeit unter 1 ms bleibt, muss die Anwendung zu spät geweckt worden sein [Einschätzung, nicht geprüft].
  - **Offen:** Ob das offene Dashboard der Auslöser ist, trennt erst ein Lauf ohne Dashboard. Zusammenhang: T-L09a, C1.
  - **Nachtrag:** Kontrolllauf K1 (Abschnitt 6) ohne Gerät im WLAN: 0 verfehlt in 578,6 s. Die Einschätzung „zu spät
    geweckt“ ist damit nicht geprüft; die Gegendeutung steht in Entwurf 2a, Abschnitt 4.1.
- **D2 – RTT-Höchstwert in der Anlaufphase.** Schon das `p` in 0.2 (5 s) zeigte `RTT letzte 4096 us`; der Höchstwert 4096 us blieb bis zum Ende. Wie T-L09a, C2.
- **D3 – Karte 04 folgt `t`.** Kurz vor dem zusätzlichen `t` bei 120 s (`verfehlt 28`) las Jan auf Karte 04 `24 verfehlt`.
- **D4 – serielle Ausgabe.** In 1.2, 2.7 und weiteren Zeilen fehlen Bytes (T-L08a, B1). Die Werte oben stammen aus lesbaren Stellen.

## 6 Kontrolllauf K1 – ohne WLAN-Gerät (Nachtrag 2026-09-12)

**Zweck:** Grundlinie zu D1 – derselbe Knoten ohne Gerät im WLAN, also ohne Dashboard, Live-Verbindung und
selbsttätige Pegelprobe. Erwartet sind ≈ 0 verfehlte Ticks. Die beiden Deutungen aus Entwurf 2a, Abschnitt 4.1
trennt der Lauf nicht, denn beide erwarten 0.

**Durchgang 15:30 bis 15:41:**
- **Firmware:** unverändert `knoten_a` aus `8e7c941`, ohne `src/zugang.h` – noch ohne die Zeilen `Frueh` und
  `Abstaende` aus `08a3181`.
- **Ablauf:** Mitschreiber mit Rechnerzeit (pyserial 3.5, nicht versioniert). Die Befehle sendet Claude.
  1. Warten, bis 30 s lang kein Gerät im Access Point ist: Meldung `WLAN Access Point: 0 Geraet(e) verbunden` um
     15:30:16, `s` um 15:30:32 mit `0 Geraet(e)`.
  2. Reset über RTS um 15:30:47 (`rst:0x15`), 20 s Wache auf eine WLAN-Anmeldung, dann `t`.
  3. Bei 600 s nach dem Reset `t`, `c`, `p` und `s`.
- **Bedienung:** keine; Jan hatte das Handy aus dem WLAN genommen.
- **Wache:** Zwischen dem ersten und dem letzten `t` steht keine einzige Zeile im Log – keine WLAN-Anmeldung, keine
  Live-Verbindung, kein Wechsel von Partner oder CAN-Zustand.

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| K1.1 | Kopf nach dem Reset | `begin 0x00000000 ok`, Schleife extern, `Partner lebt` | CAN-Zeile wortgleich wie T-L08a 1.2; WLAN-Zeile `0 Geraet(e)`; `[    1.553 s] Partner lebt (Alive 1)` | ok |
| K1.2 | `t` bei 21,6 s | notieren | `Abweichung max 5 us letzte Sekunde, 453 us seit Start; verfehlt 1`. Arbeit je Tick max 526 us, CAN 424 us seit Start; `handleClient` max 0,3 ms; Pegelprobe `letzte #1`, also nur die aus `setup()`; Heap frei 253 792 Byte, min. 244 700 Byte | notiert |
| K1.3 | `t` bei 600,2 s | `verfehlt` wie in K1.2 | `Abweichung max 3 us letzte Sekunde, 453 us seit Start; verfehlt 1`. Arbeit je Tick max 526 us, CAN 424 us seit Start; Pegelprobe weiter `#1`; Heap frei 253 792 Byte, min. 244 700 Byte | ok – 0 verfehlt in 578,6 s |
| K1.4 | `c` bei 604 s | rx = tx, TEC 0, REC 0 | rx 36 772 = tx 36 772, tx_voll 0, rx_stau 0, rx_fremd 0, rx_ueberlauf 0; TEC 0, REC 0, Bus-Off nein; TX-Puffer max 0/16, RX-Puffer max 2/32. Teile zweier Zeilen fehlen (T-L08a, B1) | ok |
| K1.5 | `p` bei 608 s | Partner lebt, verpasst 0 | Pings 6068 = Pongs 6068, fremd 0; RTT letzte 2120 us, p50 2200 us, p95 2200 us, max 3198 us; Partner lebt, empfangen 6068, verpasst 0, Timeouts 0 | ok |
| K1.6 | `s` bei 612 s | `0 Geraet(e)` | WLAN-Zeile `0 Geraet(e)`; `D0 LED Soll aus 0 % Pad LOW 0.0 % von 17507 Proben ok` | ok |

**Vorlauf 15:14, abgebrochen:** Das Handy war noch im WLAN und meldete sich 1,0 s nach dem Reset an; eine
Live-Verbindung entstand nicht. `t` bei 21,6 s: `Abweichung max 9 us letzte Sekunde, 494 us seit Start;
verfehlt 4`; Arbeit je Tick max 568 us, `handleClient` max 2,1 ms, Heap min. 244 636 Byte. Danach brach der
Mitschreiber wie vorgesehen ab.

### Befunde K1

- **K1-1 – ohne WLAN-Gerät kein verfehlter Tick im Lauf.**
  - **Messung:** Zwischen 21,6 und 600,2 s blieb `verfehlt` bei 1 [gemessen].
  - **Vergleich:** Mit der Rate aus D1 nach 120 s (29 in 489 s) wären in 578,6 s rund 34 zu erwarten gewesen
    [abgeleitet].
- **K1-2 – ein verfehlter Tick in den ersten 21,6 s**, Abweichung 453 µs, ohne Gerät im WLAN. T-L08a 1.7 zeigte bei
  22 s `verfehlt 0`. Woher er kommt, zeigt `t` nicht [offen].
- **K1-3 – mit angemeldetem Handy ohne Seite** (Vorlauf) standen nach 21,6 s schon 4, Abweichung 494 µs. Das ist ein
  einzelner Punkt, kein Lauf [Einschätzung].
- **K1-4 – Nebenwerte ohne WLAN** [gemessen]:
  - RTT max 3198 µs statt 4096–4261 µs mit Dashboard (1.1, T-L09a 2.2).
  - CAN-Arbeit max 424 µs statt 533–979 µs (1.3, T-L09a 3.3).
  - Heap min. über 578,6 s unverändert (LNFA-08); 0 von 6068 Heartbeats verpasst (LNFA-12, Dauerlauf).
- **Einordnung:** Die Höchstwerte der Abweichung liegen wieder knapp unter 500 µs (453 und 494 µs). Welche Deutung aus
  Entwurf 2a, Abschnitt 4.1 trägt, zeigt erst eine Firmware ab `08a3181` mit den Zeilen `Frueh` und `Abstaende`.

## 7 Durchgang 2 – Sendedeckel mit Rangfolge (Vorlage, 2026-09-12)

**Anlass:** D1, K1 und Entwurf 2a §4.3. Seit `4cb1613` gilt:
- Die Flut sendet nur, was der Deckel von 2 Sendungen je Tick nach Quittung, Pong, Raster und Änderungen übrig lässt.
- Raster und Änderungen weichen ihr höchstens 5 ms.
- Dazu wirken hier erstmals der Weckruf (4.2) und die Takt-Diagnose (4.1); der Durchgang oben lief mit `8e7c941`.

Die Schritte folgen den Abschnitten 0 bis 3.
- **Firmware:** `knoten_a` aus `38e5e41`, ohne `src/zugang.h` – derselbe Flash wie T-L08a 7.0 und T-L09a 8.
- **Dashboard:** Handy im WLAN `AMR-KNOTEN-A`, Seite offen, Bildschirmsperre aus.
- **Mitschrift:** Mitschreiber mit Rechnerzeit, die Befehle sendet Claude in fester Folge, `t` an jeder festen Stelle zweimal
  (T-L07 G2).

| # | Schritt | erwartet | gemessen | Urteil |
|---|---|---|---|---|
| 7.0 | Reset über RTS, Dashboard öffnen, zweimal `t` | wie 0.1; `verfehlt 0`, `ohne Warten 0`, `Zeitlimit 0`; Heap frei und min. notieren (Start) | | |
| 7.1 | 10 min nichts bedienen, dann `p`, `c` und zweimal `t` | wie 1.1 und 1.2. `verfehlt 0`, `ohne Warten 0`, besetzt nur 900–1100 µs; Heap min. wie in 7.0 (LNFA-08); `Zuletzt` notieren. In 1.3 standen hier 57 verfehlt | | |
| 7.2 | `f` | wie 2.1 | | |
| 7.3 | nach etwa 20 s `c` | wie 2.2: rund 500 je Sekunde, Lücken 0, tx_voll 0 | | |
| 7.4 | nach 60 s und 100 ms Nachlauf | `Flut Ende: gesendet 30000, empfangen 30000, Luecken 0, rx_ueberlauf 0` und `Flut Ende: tx_voll 0, rx_stau 0, tick_verfehlt +0, TEC max 0, Bus-Off nein` [erwartet]. Je 100 ms bleiben der Flut mindestens 193 von 200 Plätzen, sie braucht 50 [abgeleitet: höchstens 5 Raster-Rahmen, 1 Pong und 1 Diagnose]. Füllen Rang 1 bis 4 im letzten Tick den Deckel, kann `gesendet` bei 29 999 enden [abgeleitet] | | |
| 7.5 | Verlust = (gesendet − empfangen) / gesendet | ≤ 0,1 % (LNFA-12) | | |
| 7.6 | zweimal `t` | Laufzeit läuft weiter, `verfehlt` wie in 7.1, `ohne Warten 0`; CAN-Arbeit je Tick max notieren; Stack frei aller Tasks > 0. Fällt der längste Tick in die Flut, zeigt `Zuletzt` rx und tx je höchstens 2 [abgeleitet, 4.3] | | |
| 7.7 | `c` und `p` | wie 2.6 und 2.7; die RTT-Statistik ist weitergelaufen | | |
| 7.8 | `f`, nach etwa 5 s erneut `f`; 2 s nach dem ersten `f` ein `x` | wie 3.1 und 3.2 | | |
