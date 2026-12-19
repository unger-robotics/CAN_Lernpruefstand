# Testprogramm Seeed Studio XIAO ESP32S3

Prüft ein XIAO ESP32S3 mit **roter LED an D0** und **Taster an D1** — beide
**massegeschaltet**, also aktiv LOW. Die LED läuft über **PWM, beim Start mit 1 kHz und 50 %**;
**jeder Tastendruck schaltet sie um**. Dazu liefert das Board ein **Dashboard
über WLAN** aus: es zeigt LED, PWM und Taster in Echtzeit und stellt Leuchtanteil, Frequenz, LED und
Blinktest ein — siehe „Dashboard über WLAN". Keine fachliche Phase und kein
Lernpfad-Artefakt, sondern eine Inbetriebnahmeprobe: Board, Verdrahtung und Werkzeugkette in
einem Durchgang.

**Zum Einstieg:** Bedienen und Ablesen des Prüfstands mit zwei Knoten, Classic und FD, beschreibt `docs/benutzerinfo.md`, den
Aufbau der Firmware `docs/entwicklerdoku.md` – beide mit Stand 2026-09-18. Diese README bleibt die Gesamtbeschreibung samt
Messgeschichte.

Seit dem 2026-09-11 ist es **Stufe 1** des Auftrags `docs/plan/auftrag-lab-can.md`: in Module und
FreeRTOS-Tasks geschnitten, das Dashboard aus Modulquellen gebaut, dazu Host-Tests – Verhalten und
Ausgaben wie zuvor. Den Schnitt begründet `docs/entwurf/architektur.md`; hier siehe „Knoten und
Umgebungen“ und „Tasks“.

Stand 2026-09-10: die PWM-Fassung `26cf708` läuft auf dem Board mit der MAC
`E0:72:A1:D8:63:F8` und ist dort gemessen — Kopf, Tastgrad an D0 und Taster. Seit demselben Abend
trägt das Board die **Dashboard-Fassung** (noch ohne Commit), bisher nur als Access Point
gebaut. Gemessen sind Kopf, Pegelprobe, Umschalten per Taster, `l` und Dashboard sowie die
Live-Verbindung — siehe „Dashboard-Fassung" unter „Gemessene Ausgabe".

**Stand 2026-09-13:** Das Board trägt `solo` aus `38e5e41`. Die Messwerte unter „Gemessene Ausgabe“ gelten weiter der
Fassung vor Stufe 1; was Stufe 1 und 2a am Board zeigen, halten die Protokolle unter `docs/messungen/` fest.

**Stufe 1** (ab `9da3867`) ist am 2026-09-12 auf `eec81af` und `1dc4fef` gemessen, zuletzt am 2026-09-13 auf `38e5e41`
(`docs/messungen/T-L07.md`, Abschnitt 7): Prüfschritte 1–11 und D1–D9 ok, 10 min am Stück `verfehlt 0`. N9, N10, D10
und N12 sind ausgelassen, Entscheidung Jan – G-L1 ist damit nicht vollständig.

**Stufe 2a** „CAN solo, Schleife“ (ab `ee59640`) ist am 2026-09-12 gemessen, auf `8e7c941` und in zwei weiteren
Durchgängen von T-L09a (ab `3a488a9`, dann `1dc4fef`).
- Die Umgebung `knoten_a` bringt den MCP2518FD dazu.
- Im Schleifenmodus liest der Knoten seine eigenen Nachrichten als die des Partners; der Taster schaltet so
  die eigene LED über CAN.
- Den Entwurf enthält `docs/entwurf/stufe-2a.md`, hier siehe „Knoten A mit CAN“.
- Die Messungen beschreiben `docs/messungen/T-L08a.md`, `T-L09a.md` und `T-L10a.md`.
- **Offen** ist der Takt: zuletzt `verfehlt 6` bei 100 Drücken (`T-L09a.md` 7.4), G-L2a steht damit aus. Der Stand mit
  Sendedeckel (`38e5e41`) ist als `knoten_a` gebaut, aber noch nicht geflasht; die Durchgänge dafür liegen als
  Vorlagen bereit.

**Stufe 2b** „CAN Classic Kreuz“ (ab `c19d41d`) ist am 2026-09-16 gebaut und am 2026-09-18 auf `04f3e51` gemessen – G-L2b
erfüllt, siehe „Prüfschritte zwei Knoten“.
- Zwei Knoten am Bus: Taster A schaltet LED B, Taster B schaltet LED A. Neu ist die Umgebung `knoten_b`; beide Knoten starten
  in Normal.
- Die Flut rechnet jetzt der Empfänger ab, über das Flag `flut` im Heartbeat. Beide Knoten stempeln ihre Hälfte von L1.
- Den Entwurf enthält `docs/entwurf/stufe-2b.md`, hier siehe „Zwei Knoten (Stufe 2b)“. Die Vorlagen heißen
  `docs/messungen/T-L08.md` bis `T-L11.md`.
- **Board A** (`E0:72:A1:D8:63:F8`) trug vom 2026-09-16 bis zum 2026-09-18 `knoten_a`, **Board B** (`E8:06:90:A0:E5:14`)
  `knoten_b`, beide aus `04f3e51`; seitdem tragen sie die FD-Builds (Stufe 3). Beide waren im Normalbetrieb verbunden: TEC 0,
  REC 0, `Partner lebt`, RTT p50 1200–2200 µs [gemessen, `T-L08.md` Vorlauf]. Seit dem Anlauf über Konfiguration verliert ein Knoten auch beim Start nichts mehr (V2), und in der
  Flut wartet keine Sendung länger als 5 ms (G1, am Host) – Entwurf 2b §16.

**Stufe 3** „CAN FD“ (ab `4520f23`) ist am 2026-09-16 gebaut und am 2026-09-18 umgebaut (`4a903f2` bis `ba3465f`). Seit dem
2026-09-18 tragen beide Boards `knoten_a_fd` bzw. `knoten_b_fd` aus `70cf2a7`; T-L12 ist dort gemessen – G-L3 erfüllt
(Entscheidung Jan), siehe „Prüfschritte CAN FD“.
- Neu sind die Umgebungen `knoten_a_fd` und `knoten_b_fd`. Sie starten im Format FD: 1 Mbit/s nominal, 5 Mbit/s in der
  Datenphase, alle Rahmen mit Bitratenumschaltung; im Format Classic 1 Mbit/s mit 8 Byte (bis 2026-09-18 500 kbit/s und
  2 Mbit/s). Classic und FD wählt `d` oder der Umschalter in Karte 05 zur Laufzeit, jeder Knoten für sich.
- Der MCP2518FD stempelt jeden Rahmen mit seinem Time Base Counter (1 µs): Empfang im RX-Objekt, Senden über die Transmit
  Event FIFO. `m` zeigt den Mitschnitt, `z` und `k` schicken einen Sende-Zug und rechnen aus den Abständen die Bitzeit nach.
  Dafür binden die FD-Builds eine gepatchte Kopie von ACAN2517FD ein (`lib_fd/`).
- Im Format FD sendet jeder Knoten je Sekunde `X_DIAGNOSE` mit 64 Byte, darin die Bau-Kennung aus Commit und Bauzeit. Sieht
  ein Knoten im Format FD Rahmen im anderen Format, meldet er Mischbetrieb.
- `knoten_a` und `knoten_b` bleiben reine Classic-Builds; Kopf und Hilfe sind wortgleich [gemessen: Zeichenketten des ELF].
- Den Entwurf enthält `docs/entwurf/stufe-3.md`, hier siehe „CAN FD (Stufe 3)“. Das Protokoll heißt `docs/messungen/T-L12.md`.

## Verdrahtung

| Pin | Bauteil  | Beschaltung                                                 | aktiv          |
|-----|----------|-------------------------------------------------------------|----------------|
| D0  | rote LED | 3V3 → 3,9 kΩ → LED (Anode → Kathode) → D0                   | LOW = leuchtet |
| D1  | Taster   | 3V3 → 10 kΩ → D1 (externer Pull-up), Taster von D1 nach GND | LOW = gedrückt |

```text
3V3 ──[3k9]──▶|── D0          D0 = LOW  → Strom fließt, LED leuchtet
             LED              D0 = HIGH → beide Enden auf 3,3 V, LED aus

3V3 ──[10k]──┬── D1           offen    → D1 = HIGH über den externen Pull-up
             └──o/ o── GND    gedrückt → D1 = LOW
               Taster
```

Die Anode gehört an **3V3**, nicht an 5V: der HIGH-Pegel sperrt die LED nur, wenn ihre Anode
auf demselben Potenzial liegt. Mit 3,9 kΩ fließen (3,3 V − U_F) / 3,9 kΩ ≈ 0,35 mA — gerechnet
mit einer angenommenen Flussspannung U_F ≈ 1,9 V, nicht gemessen. Für den Pin ist das
unkritisch; die LED leuchtet damit eher schwach. Unter der PWM fließt dieser Strom nur in der
LOW-Hälfte jeder Periode, im Mittel also rund 0,18 mA — ebenso gerechnet.

Der Pull-up an D1 ist **extern**. `src/hal/taster_gpio.cpp` lässt den internen deshalb aus (`INPUT` statt
`INPUT_PULLUP`): eingeschaltet hielte er D1 auch ohne den 10-kΩ-Widerstand auf HIGH und
verdeckte dessen Fehlen. Genau das ist in der ersten Fassung geschehen; was die Gegenprobe
danach meldete, steht unter „Fassung ohne PWM".

`D0` und `D1` kommen aus der Variante `XIAO_ESP32S3` des Arduino-Kerns, nicht als
GPIO-Nummern von Hand (dort `D0 = 1`, `D1 = 2`). Die Umkehr durch die Masseschaltung steht an
**einer** Stelle — `LED_AKTIV_LOW` und `TASTER_AKTIV_LOW` in `src/konfig/parameter.h` — und nirgends
sonst; `src/konfig/pins.h` leitet daraus die Pegel `LED_AN` und `TASTER_GEDRUECKT` ab.

## PWM an D0

| Größe      | Wert                                                        | im Quelltext                                 |
|------------|-------------------------------------------------------------|----------------------------------------------|
| Peripherie | LEDC, Kanal 0                                               | `PWM_KANAL`                                  |
| Frequenz   | Start 1 kHz; im Dashboard 1 kHz oder 5 kHz – 100 Hz seit 2026-09-12 gestrichen (Entwurf `architektur.md` §13) | `PWM_START_HZ`, `PWM_STUFEN_HZ`, `led.pwm_hz` |
| Auflösung  | 8 Bit, eine Periode = 256 Schritte                          | `PWM_BITS`, `PWM_PERIODE`                    |
| „LED an"   | leuchtet mit dem Leuchtanteil: Start 50 %, im Dashboard 0–100 % | `LED_HELL_START_PROZENT`, `led.hell_prozent` |
| „LED aus"  | D0 dauernd HIGH                                             | Tastgrad 0 %                                 |

Die Konstanten stehen in `src/konfig/parameter.h`, der Zustand der LED in `LedZustand`
(`src/app/led_automat.h`).

LEDC zählt die **HIGH-Zeit** einer Periode, die LED leuchtet aber bei **LOW**. `tastgrad()`
rechnet deshalb aus der Leuchtzeit ihr Komplement — ob es eins braucht, entscheidet allein
`LED_AN`. „LED an" ergibt so beim Startwert 50 % Tastgrad HIGH 128/256. Für „dauernd HIGH" nimmt `ledcWrite()` im
Arduino-Kern 2.0.17 den Wert 255 entgegen und setzt selbst 256 ein
(`cores/esp32/esp32-hal-ledc.c`); ein echtes 255/256 gibt es damit nicht.

Der Taster, `l` und der Blinktest schalten weiter über `led_setzen()` (`src/app/led_automat.cpp`) —
der Automat rechnet den Tastgrad, `src/hal/led_pwm.cpp` schreibt ihn. Zwei Dinge sind gegenüber
`digitalWrite()` neu, beide in `led_pwm_starten()`:

- **Der Eingang von D0 wird wieder zugeschaltet.** `ledcAttachPin()` ruft
  `ledc_channel_config()`, und die stellt das Pad per `gpio_set_direction()` auf reinen
  Ausgang; `digitalRead()` läse dann nicht mehr das Pad, und die Pegelprobe wäre blind.
  `PIN_INPUT_ENABLE` setzt nur das Eingangsbit im IO-MUX und lässt die PWM-Leitung in der
  GPIO-Matrix stehen. `pinMode()` wäre der falsche Weg: es konfiguriert D0 über
  `gpio_config()` neu.
- **Beim Start blitzt die LED kurz auf.** `ledcAttachPin()` übernimmt den Tastgrad, den der
  Kanal gerade hat — nach dem Reset 0, also D0 LOW —, bis `led_setzen(false)` greift. So steht
  es im Quelltext des Kerns; beobachtet ist es nicht.

## Voraussetzungen

- **PlatformIO Core** unter `~/.local/bin/pio`, demselben Pfad, den
  `phase-00-gesamtsystem/Makefile` erwartet. Einrichtung: `pipx install platformio`.
  Der erste Bau lädt Plattform, Toolchain und Arduino-Kern nach `~/.platformio/` — einmalig,
  rund zwei Minuten. Die gemessenen Versionen stehen im Kopf von `platformio.ini`.
- Board per USB-C angeschlossen (Datenkabel). Es meldet sich als `/dev/cu.usbmodem…`,
  Espressif „USB JTAG_serial debug unit".
- **cantools** ab Stufe 2a, nur für den Signalkatalog und `make test`: `make can-venv` legt `.venv/` aus
  `requirements-can.txt` an (cantools 43.0.2, gepinnt am 2026-09-12 unter Python 3.14.7). Es ist ein eigener
  Python-Kontext, gitignoriert. `make bauen` braucht ihn nicht, der generierte Code ist versioniert.

## Bauen, Flashen, Monitor

```bash
make -C firmware                  # Zielliste, baut nichts
make -C firmware bauen            # nur übersetzen (ENV=solo), baut das Dashboard mit
make -C firmware bauen ENV=knoten_a   # Knoten A mit CAN
make -C firmware bauen ENV=knoten_b   # Knoten B mit CAN (Stufe 2b)
make -C firmware test             # Host-Tests: Signalkatalog, Kerne (Unity), Dashboard (node) -- ohne Board
make -C firmware dashboard        # nur src/dashboard.html aus web/src
make -C firmware can-venv         # .venv/ mit cantools anlegen -- einmal, braucht Netz
make -C firmware can              # Generat und Signalkatalog aus src/can/lab_can.dbc
make -C firmware can-pruefen      # Signalkatalog in zehn Schritten prüfen
make -C firmware flashen          # auf das Board -- nie automatisch
make -C firmware monitor          # serielle Ausgabe, Ende mit Strg-C
make -C firmware zugang           # src/zugang.h aus der Vorlage -- überschreibt nie
make -C firmware ports            # je /dev/cu.usbmodem* die USB-Seriennummer (MAC) -- ohne Reset
make -C firmware flashen ENV=knoten_a PORT=/dev/cu.usbmodem101
```

`flashen` greift auf Hardware zu und läuft nie automatisch mit — dieselbe Klasse wie
`esp32-flash` im Lernpfad. Es überschreibt, was auf dem Board liegt. Mit zwei Boards am Mac vorher `make ports`: Die
Portnamen wechseln mit dem Steckplatz, die Seriennummer nicht (Tabelle unter „Zwei Knoten“).

## Knoten und Umgebungen

| Umgebung | Zweck | Stand |
|---|---|---|
| `solo` | dieses Testprogramm, ein Board, ohne CAN (`-DSTUFE=1`) – Vorgabe von `make` | gebaut 2026-09-16 aus `04f3e51`, nicht geflasht; Flash 860 249, RAM 66 064 Byte [gemessen, PlatformIO]; auf `c0f26ac` 865 117 und 66 472 Byte. Seit `641e909` holt es D0 aus dem RTC-IO-Mux (Plus-Entwurf §3.1). Zuletzt geflasht und gemessen: `38e5e41` (`T-L07.md` 7) |
| `knoten_a` | Knoten A mit CAN, Start in Normal (`-DSTUFE=2 -DKNOTEN_ID=1 -DCAN_AKTIV=1`, ACAN2517FD 2.1.16); bis `949e8ac` mit `-DCAN_START_SCHLEIFE=1` in Schleife extern | geflasht 2026-09-16 aus `04f3e51` auf `E0:72:A1:D8:63:F8`, bis 2026-09-18 auf dem Board, Anlauf geprüft (`T-L08.md`, Vorlauf); Flash 891 481, RAM 68 824 Byte [gemessen, PlatformIO]; auf `c0f26ac` 898 225 und 71 128 Byte. Die Vorlagen zu 2a gelten `38e5e41` |
| `knoten_b` | Knoten B mit CAN, Start in Normal (`-DSTUFE=2 -DKNOTEN_ID=2 -DCAN_AKTIV=1`) | geflasht 2026-09-16 aus `04f3e51` auf `E8:06:90:A0:E5:14`, bis 2026-09-18 auf dem Board, Anlauf geprüft (`T-L08.md`, Vorlauf); Flash 891 477, RAM 68 824 Byte [gemessen, PlatformIO]; auf `c0f26ac` 898 221 und 71 128 Byte |
| `knoten_a_fd`, `knoten_b_fd` | Knoten A und B, FD-fähig: Start im Format FD, Classic und FD zur Laufzeit, 1/5 Mbit/s, Zeitstempel des Controllers (`-DSTUFE=3 -DKNOTEN_ID=1/2 -DCAN_AKTIV=1 -DCAN_FD=1`, ACAN2517FD aus `lib_fd/`) | geflasht 2026-09-18 aus `70cf2a7` auf `E0:72:A1:D8:63:F8` (A) und `E8:06:90:A0:E5:14` (B), Flash 908 149 Byte; aus `142dead` Flash je 908 081, RAM je 75 640 Byte [gemessen, PlatformIO]; auf `c0f26ac` 899 777 und 71 128 Byte. Gemessen: `T-L12.md` |
| `native` | Host-Tests der Kerne ohne `Arduino.h` und FreeRTOS (Unity) | 138 von 138 bestanden [gemessen, Stand `142dead`] |

`make bauen ENV=…` wählt die Umgebung; eine Umgebungsvariable `ENV` der Shell wirkt absichtlich
nicht. `pio test` ohne `-e` überspringt `solo` (`test_ignore = *`) und spielt so nie eine
Test-Firmware auf das Board. Die Plattform `native` lädt PlatformIO beim ersten `make test` nach
`~/.platformio` (2026-09-11: native 1.2.1); Unity linkt dort als Objektdateien, weil der Linker von
Apple clang 21 das Archiv ablehnt.

| Test (`make test`) | prüft |
|---|---|
| `test/test_taster` (T-L01) | Entprellung mit den Prellfolgen dieser README: 1, 2, 3 und 11 Rohflanken, 44 ms kürzester Druck, 20 ms stabil |
| `test/test_led` (T-L02, T-L03) | LED-Automat, Blinktest und Abbruch, Leuchtanteil, Frequenz-Rückfall, `tastgrad()` |
| `test/test_json`, `test/test_zustand_json` (T-L05) | JSON-Schreiber, Maskierung der SSID, Schema v2 mit den Blöcken der Stufe 2 für solo und Knoten, Flut beider Seiten in Normal; ungünstigster Fall 4929 Byte im Puffer von 6144 [gemessen 2026-09-16] |
| `test/test_laufzeit` | Abweichung vom Takt, verfehlte und frühe Ticks, ohne Warten, Zeitlimit, Werte je Sekunde; wann der letzte Tick ohne Warten und der längste lief, samt dessen Rahmen |
| `tools/can_dbc_check.py` (T-L04) | Signalkatalog in zehn Schritten: strict laden, Kennungen, DLC, Signale, Attribute, Symmetrie A/B, Roundtrip, Wertetabellen, Generat diff-frei, Buslast |
| `test/test_can_signale` (T-L04) | Packen und Entpacken jeder Nachricht für A und B mit und ohne Schleife, Gegenprobe mit dem Generat, ID-Abbildung, Einordnung |
| `test/test_zyklus`, `test/test_can_betrieb` | Sendeplan mit Versatz und Mindestabstand, Takt der Flut; CiTREC, CAN-Zustand, Moduswechsel mit Zeitlimit |
| `test/test_kreuz`, `test/test_latenz`, `test/test_knoten_signale` | Befehl, Quittung und L1, Ping und Pong, Partner-Automat; Verteilung für p50 und p95; Signale des Knotens aus dem Zustand |
| `test/test_flut`, `test/test_stempel` | Flut des Senders; Bilanz beim Empfänger über das Flag: vollständig, verlorene Rahmen, Abbruch, Neustart, Schleife; Stempel in der Schleife und auf zwei Knoten |
| `test/test_zwei_knoten` | zwei gekoppelte Zyklussender mit geteilter Lage, ein Druck bei jedem Versatz gegen jeden Planversatz, mit und ohne Flut: Deckel, Wartezeit, Rahmen im Empfangs- und Quittungstick |
| `web/test/*.test.js` (T-L06) | Zahlenformate des Dashboards, Schemaprüfung, Neustart-Erkennung, Historie, Änderungsflags, Sichtbarkeit der Karten 05 und 06 |

## Tasks

Seit Stufe 1 gibt es keinen Superloop mehr. `setup()` prüft und meldet wie bisher der Reihe nach –
Kopf, Pegelprobe, Blinktest, Hilfe, `Bereit.` –, erst danach entstehen drei Tasks:

| Task | Core | Prio | Takt | macht |
|---|---|---|---|---|
| `task_anwendung` | 1 | 4 | 1 ms, geweckt vom Hardware-Timer | Befehle, Taster, LED, Blinktest, Pegelprobe anfordern, Snapshot – schreibt als einzige den Zustand und LEDC |
| `task_diag` | 1 | 1 | auf Auftrag | Pegelprobe |
| `task_http` | 0 | 2 | Durchlauf, dann 1 ms Pause | WLAN, Webserver, Live-Push, serielle Befehle; einzige Ausgabestelle für `Serial` |

`l`, das Dashboard und `s` schalten nicht mehr selbst: `task_http` legt einen Befehl in eine Queue,
`task_anwendung` führt ihn im nächsten Tick aus und quittiert. Die Antwort wartet darauf – höchstens
100 ms, bei der Pegelprobe 250 ms –, sonst kommt 503. Blockiert der Webserver, steht nur `task_http`;
Taster, LED und Blinktest laufen weiter. Tasterzeilen legt die Anwendung als Log-Satz ab, gedruckt
werden sie in `task_http` mit dem Zeitstempel der Flanke.

`t` im Monitor zeigt, ob der Takt hält – hier nur der Aufbau; gemessene Werte stehen in `docs/messungen/T-L07.md` (`solo`)
und `T-L09a.md` (`knoten_a`):

```text
Takt       Abweichung max … us letzte Sekunde, … us seit Start; verfehlt … (Abstand ueber 1100 us)
Frueh      eigen … (holt auf), fremd … (ohne); Abstand unter 900 us; ohne Warten …; Zeitlimit …; Ticks …
Abstaende  … seit Start, max … us; je 100 us: 900-1000 …, 1000-1100 …
Anwendung  Arbeit je Tick max … us letzte Sekunde, … us seit Start; Stack frei … Byte
Zuletzt    ohne Warten bei … s; laengste Arbeit … us bei … s
Diagnose   Pegelprobe max … us, letzte #… mit … Proben, groesste Luecke … us; Stack frei … Byte
HTTP       handleClient max … ms; Stack frei … Byte
Verworfen  Log …, Befehle …, Pegelproben …, Zeitueberschreitungen …
Heap       frei … Byte, min. … Byte seit Start; Laufzeit … s
```

Grenzen laut Auftrag (LNFA-06/07): Abweichung höchstens 1 ms, Jitter höchstens 0,2 ms, `verfehlt 0`
über 10 min bei offenem Dashboard.
- **`solo` hält sie:** auf `38e5e41` 10 min am Stück `verfehlt 0`, `ohne Warten 0`, `Zeitlimit 0`, Abweichung höchstens
  8 µs in der letzten Sekunde und 88 µs seit Start [gemessen 2026-09-13, `docs/messungen/T-L07.md` 7.7].
- **`knoten_a` noch nicht:** mit Weckruf (`1dc4fef`) `verfehlt 6` nach 100 Drücken, in 10 min Ruhe danach keiner mehr
  [gemessen 2026-09-12, `T-L09a.md` 7.4 und 7.5]. Den Stand mit Sendedeckel misst `T-L09a.md` 8.

Den Takt gibt ein Hardware-Timer vor (Entwurf Stufe 2a, Abschnitt 4.2): Timer 0 der Gruppe 0 löst jede
Millisekunde einen Interrupt auf Core 1 aus, und der weckt `task_anwendung`. Als Frist der Arbeit je Tick gilt
damit die volle Millisekunde. Bis zum 2026-09-12 wartete die Task mit `xTaskDelayUntil`; sie startete 500 µs nach
dem Systick von Core 0, und schon mehr als 500 µs Arbeit kosteten den Takt (Entwurf 4.1, `T-L09a.md` §6).

`Frueh` und `Abstaende` zeigen, woher ein verfehlter Tick kommt (Entwurf Stufe 2a, Abschnitt 4.1):
- **`eigen`** zählt Abstände unter 900 µs, solange die Verspätung verfehlter Ticks nicht aufgeholt ist – der
  Takt holt nach.
- **`fremd`** zählt dieselben ohne diesen Rückstand – die Task startete vor ihrem Takt. Ein Abstand im Takt
  löscht den Rückstand.
- **`ohne Warten`** zählt Ticks, bei deren Beginn der Weckruf schon anstand – der Tick davor arbeitete über den
  nächsten Alarm hinaus.
- **`Zeitlimit`** zählt Ticks, die nach 2 Systicks ohne Weckruf begannen – der Timer schweigt oder kam zu spät.
  Schweigt er ganz, steht hier dieselbe Zahl wie bei `Ticks`.
- **`Abstaende`** nennt nur besetzte Fächer; ein `+` heißt gesättigt (65 535).
- **`Zuletzt`** nennt, bei welcher Laufzeit der letzte Tick ohne Warten begann (`keiner`, solange es keinen gab) und
  wann der Tick mit der längsten Arbeit seit Start lief (Entwurf Stufe 2a, Abschnitt 4.3). So lässt sich ein Ausreißer
  einem Druck, einem `t` oder dem Anlauf zuordnen.

In `knoten_a` erledigt `task_anwendung` in jedem Tick zusätzlich die CAN-Schritte
(`src/app/can_knoten.cpp`, Ablauf und Zeitbudget im Entwurf, Abschnitt 4):
- vor den Befehlen empfangen;
- nach der Pegelprobe Partner, Zyklussender samt Diagnose, Flut und Moduswechsel.

Welcher Rahmen wann hinausgeht, regelt eine Rangfolge (Entwurf 4.3):
- **sofort:** Quittung und Pong im Tick ihres Empfangs, der Befehl im Tick des Drucks;
- **im nächsten ruhigen Tick:** Raster und Änderungen. Ruhig ist ein Tick, der bis dahin nichts gelesen und nichts
  gesendet hat. Nach 4 ms Weichen gehen sie auch in einem unruhigen Tick, ist der Deckel voll, einen Tick später –
  länger als 5 ms warten sie nicht [gemessen am Host, Entwurf 2b 16.1; bis 2026-09-16 Schranke 5 ms, bis 6 ms];
- **Rest:** die Flut bekommt, was vom Deckel bleibt. Je Tick gehen höchstens 2 Sendungen hinaus, die Diagnose zählt
  als eine; Quittung, Pong und Befehl gehen auch darüber hinaus.

Nur diese Task spricht mit dem MCP2518FD. Die Handler-Task der Bibliothek (`ACAN2517Handler`) entsteht
zwar, bleibt aber blockiert. In `t` endet die Zeile `Zuletzt` dort mit `(rx …, tx …)`, den gelesenen und
gesendeten Rahmen des längsten Ticks, und am Ende steht eine Zeile mehr:

```text
CAN        Arbeit je Tick max … us letzte Sekunde, … us seit Start; Polls …; ACAN2517Handler Stack frei … Byte
```

Erwartet waren 0,2 bis 0,4 ms je Tick in der Schleife und rund 0,5 ms in der Flut [abgeleitet, Entwurf 4]. Gemessen
dauerte der Empfangstick eines Drucks 693–892 µs (`docs/messungen/T-L09a.md`, F2); mit der Rangfolge sind rund
500–550 µs erwartet [abgeleitet, Entwurf 4.3].

## Knoten A mit CAN

Stufe 2a, Umgebung `knoten_a`: **ein** XIAO ESP32S3 mit dem Modul DEBO CAN MCP2518 (Soldered 333020). Seit Stufe 2b startet
`knoten_a` in Normal; für die Schleife einmal `x` (Normal → Schleife extern). Zwei Knoten: „Zwei Knoten (Stufe 2b)“.
- Der Controller MCP2518FD läuft im Schleifenmodus, am Bus hängt nichts weiter.
- Den Schnitt begründet `docs/entwurf/stufe-2a.md`, die Abweichungen vom Auftrag stehen dort in Abschnitt 11.
- Am 2026-09-12 am Board gemessen, zuletzt auf `1dc4fef` (`docs/messungen/T-L08a.md` bis `T-L10a.md`). Der Stand
  mit Sendedeckel (`38e5e41`) ist gebaut, aber **nicht geflasht**. Alles unter „erwartet“ folgt aus Quelltext und
  Entwurf.

### CAN-Verdrahtung

Nach Auftrag 5.2, dort belegt mit dem Schaltplan Soldered V1.1.1. LED an D0 und Taster an D1 bleiben wie
unter „Verdrahtung“.

| XIAO | GPIO | Modul | Hinweis |
|---|---|---|---|
| 5V | – | 5V | das Modul braucht 5 V: LDO auf 3V3 für den MCP2518FD, Transceiver ATA6561 an 5 V |
| GND | – | GND | |
| D8 | 7 | SCK | SPI mit 16 MHz nach der Initialisierung (40 MHz · 2/5, Auftrag 5.2) – Leitungen kurz halten |
| D10 | 9 | SDI | MOSI |
| D9 | 8 | SDO | MISO, 3,3-V-Pegel |
| D3 | 4 | nCS | die Variante setzt SS auf 44, CS geht deshalb ausdrücklich an `SPI.begin()` |
| D2 | 3 | INT | Sammelinterrupt, nur als Pegel gelesen – keine ISR (Entwurf 2.1) |

- **Pins:** Sie stehen in `src/konfig/pins.h`.
- **Abschluss:** Mit einem Knoten ist **JP1 auf dem Modul geschlossen** (120 Ω zwischen CANH und CANL), sonst
  hängt nichts am Bus. Im Ruhezustand liegen CANH und CANL gegen GND je bei etwa 2,5 V [erwartet,
  Auftrag 5.2].
- **Zweiter Satz (Stufe 2b):** JP1 auch dort schließen; spannungsfrei gemessen ergeben sich dann 60 Ω.

**D2 ist GPIO3, ein Strapping-Pin des ESP32-S3.** Er wählt die JTAG-Quelle, wirksam nur bei gesetzter eFuse
[Einschätzung, Datenblatt prüfen]. Startet das Board mit gestecktem Modul nicht, INT probeweise lösen
(Entwurf, Risiko R9).

### Schleife statt Partner

Im Schleifenmodus kommen die eigenen Rahmen zurück. `src/can/signale.cpp` bildet jede eigene Kennung auf die
gleichartige des Partners ab. So wird zum Beispiel 0x100 `A_LED_BEFEHL` als 0x110 `B_LED_BEFEHL` gelesen; die
Tabelle steht im Signalkatalog. Damit läuft die ganze Kreuzlogik mit einem Board:

- **Taster:** Jeder Druck schickt `A_LED_BEFEHL` mit neuem Zähler und schaltet die LED **nicht** selbst.
  1. Der Befehl kommt als Partnerbefehl zurück.
  2. Er schaltet die eigene LED mit der Quelle `CAN` und wird quittiert.
  3. Aus der Quittung rechnet die Firmware L1 = (RTT − intern)/2 + intern (Auftrag 7.3). In der Schleife misst
     sie L1 zusätzlich direkt auf derselben Uhr.
- **`l`, Dashboard, Blinktest** schalten weiter lokal.
- **Heartbeat:** Der eigene gilt als der des Partners. Kurz nach `Bereit.` meldet der Monitor `Partner lebt`.
- **Ping und Pong** alle 100 ms messen die RTT.

Der Startmodus war bis Stufe 2a **Schleife extern** (`CAN_START_SCHLEIFE=1`): Der Transceiver treibt den Bus gegen JP1. Seit
Stufe 2b startet jeder Knoten in Normal; Schleife extern liegt ein `x` entfernt.

`x` wechselt ohne Neustart weiter: Normal → Schleife extern → Schleife intern → Normal. Normal ohne zweiten
Knoten ist ein Befund, kein Fehler:
- Die Bestätigung fehlt, und TEC steigt.
- Die eigenen Rahmen kommen nicht zurück; nach 500 ms gilt der Partner als abwesend. Als Timeout zählt das
  nicht, denn in diesem Modus war er nie zu hören.

### Signalkatalog

`src/can/lab_can.dbc` beschreibt 18 Nachrichten, je Knoten neun:
- **Classic, 8 Byte:** Ping, Pong, LED-Befehl, Taster, LED-Status, Quittung, Heartbeat, Fehler;
- **CAN FD, 64 Byte:** Diagnose. Sie gibt es nur im Format FD (Stufe 3); dort gehen auch die übrigen Nachrichten als FD.

Daraus entstehen mit cantools 43.0.2:
- `src/can/generiert/lab_can.{h,c}`: Packen und Entpacken; versioniert, nie von Hand ändern;
- `docs/entwurf/signalkatalog.md`: Kennungen, Zyklen, Signale, ID-Abbildung, Buslast.

| Kennungen | Nachrichten | Sendeart |
|---|---|---|
| 0x080–0x083 | Ping und Pong | Ping alle 100 ms, Pong sofort als Antwort |
| 0x100–0x103, 0x110–0x113 | LED-Befehl, Taster, LED-Status, Quittung | Befehl bei Druck sofort, Taster und LED-Status bei Änderung im nächsten ruhigen Tick, sonst alle 100 ms; die Quittung sofort als Antwort |
| 0x120, 0x121 | Heartbeat | alle 100 ms |
| 0x130, 0x131 | Fehler | bei Änderung im nächsten ruhigen Tick, sonst alle 1000 ms |
| 0x140, 0x141 | Diagnose | alle 1000 ms, nur im Format FD (Stufe 3) |

Die Buslast mit einem Knoten in der Schleife beträgt 1,6 % von 500 kbit/s, mit Flut 15,1 %; mit zwei Knoten 3,3 %, mit der
Flut eines Knotens 16,8 % [abgeleitet, Signalkatalog]. Seit Stufe 2b trägt der Heartbeat das Flag `flut` (Bit 38). Im Format
FD mit 1/5 Mbit/s belegt der Bus mit zwei Knoten 0,7 % der Zeit, mit der Flut eines Knotens 3,6 %; im Format Classic eines
FD-Builds (1 Mbit/s) 1,6 und 8,4 % [abgeleitet, obere Schranke, Signalkatalog und `can_dbc_check`].

- **`make can`** erzeugt Generat und Katalog neu und schreibt nur bei echter Änderung. Die Datumszeile, die
  cantools in das Generat setzt, zählt dabei nicht.
- **`make can-pruefen`** ist Teil von `make test` und prüft in zehn Schritten, unter anderem die Symmetrie
  A/B, den Roundtrip der Signale und ob das Generat zur DBC passt.

### Serielle Befehle und Zeilen

Diese Befehle gibt es nur in Knoten-Builds, die Hilfe nennt sie nach `h`. Kopf und Hilfe von `solo` bleiben
wortgleich.

| Zeichen | zeigt oder tut |
|---|---|
| `c` | begin-Code, Modus, OPMOD, CAN-Zustand; rx, tx, tx_voll, rx_stau, rx_fremd, rx_ueberlauf; TEC, REC, Bus-Off, Warnbits; Füllstand der Treiberpuffer, Polls, Arbeit je Tick; Stack der Handler-Task; Flut; außer der Schleife die Flut des Partners |
| `p` | Pings, Pongs, RTT letzte/p50/p95/max; L1 Anzahl, letzte, direkt, p95, max, über 10 ms; Partner mit Lage, Alter, Alive, verpasst, Timeouts |
| `f` | Flut-Test: 60 s lang 500 Heartbeats je Sekunde, jeder mit dem Flag `flut`; `f` erneut bricht ab |
| `x` | nächster CAN-Modus, ohne Neustart |
| `d` | nur `knoten_a_fd`/`_b_fd`: Format Classic ↔ FD, ohne Neustart; `c` zeigt dort die Zeilen `Format` und `Stempel`, `p` die Zeile `Diagnose` des Partners |
| `m` | nur `knoten_a_fd`/`_b_fd`: Mitschnitt, die letzten 64 Rahmen mit dem Zeitstempel des Controllers |
| `z` | nur `knoten_a_fd`/`_b_fd`: Sende-Zug, 8 Rahmen im aktuellen Format (Classic 8, FD 64 Byte); Abstände, Soll und Bitzeit |
| `k` | nur `knoten_a_fd`/`_b_fd`: Sende-Zug mit 8 Byte; im Format FD mit `z` zusammen die Bitzeit nominal und Daten getrennt |

Kopf und die vier Zeilen eines Tastendrucks in der Schleife. Gezeigt ist nur der Aufbau; gemessene Zeilen
stehen in `docs/messungen/T-L08a.md` und `T-L09a.md`:

```text
=== Knoten A -- XIAO ESP32S3 mit MCP2518FD (CAN 500 kbit/s), LED an D0 (PWM), Taster an D1, Dashboard ueber WLAN ===
CAN        MCP2518FD begin 0x00000000 ok, 500000 bit/s Classic, SPI D8/D9/D10 CS D3, INT D2 gepollt, Modus Schleife extern

[… s] Taster gedrueckt    #n      Rohflanken r  -> Partner-LED an (Zaehler z)
[… s] LED an (CAN, Zaehler z, intern … us, seit Druck … us)
[… s] Quittung Zaehler z: L1 … us, RTT … us, intern … us
[… s] Stempel Zaehler z: Druck +… us, Empfang +… us (Tick +…), ledcWrite +… us, Quittung +… us (Tick +…)
```

`Stempel` nennt, wo Druck, Empfang, `ledcWrite` und Quittung in ihrem Tick lagen und wie viele Ticks dazwischen
vergingen (Entwurf, Abschnitt 4.1).

Meldet der Kopf `FEHLER begin 0x…`, nennt er die gesetzten Bits mit Namen. Dann 5 V am Modul, die
SPI-Leitungen und den Quarz prüfen. Die übrigen Zeilen (Partner, Moduswechsel, CAN-Zustand, Flut-Bilanz)
stehen im Entwurf, Abschnitt 7.

### Prüfschritte CAN

Drei Protokolle in `docs/messungen/`, in dieser Reihenfolge. Zusammen bilden sie das Gate G-L2a.

| Vorlage | prüft | Kern der Erwartung |
|---|---|---|
| `T-L08a.md` (mit T-L08b) | Verdrahtung, Kopf, `x` durch alle Modi, 20 Tastendrücke je Schleifenmodus | `begin 0x00000000`; Partner lebt; LED schaltet mit Quelle `CAN`; in Schleife extern TEC 0, REC 0, rx = tx, CANH ≈ CANL ≈ 2,5 V |
| `T-L09a.md` | L1 über 100 Drücke, RTT über 1000 Pings, Takt bei offenem Dashboard | L1 p95 ≤ 3 ms, max ≤ 10 ms (LNFA-11); `verfehlt 0` |
| `T-L10a.md` | 10 min Dauerlauf, Flut 60 s, Abbruch der Flut | 0 von 6000 Heartbeats verpasst; in der Flut Verlust ≤ 0,1 %, kein Bus-Off, kein Reset (LNFA-12) |

Gemessen am 2026-09-12, zuerst auf `8e7c941` [gemessen, Urteile in den Protokollen]:
- **T-L08a/T-L08b:** ok – TEC 0, REC 0, CANH und CANL je 2,5 V, rx = tx; offen blieben Karte 06 und 3.3 (B5).
- **T-L09a:** LNFA-11 ok mit p95 1,3 ms und max 1,7 ms; der Takt verfehlte bis 1127 s 398 Ticks. Mit Weckruf
  (`1dc4fef`, Durchgang 3) p95 und max je 1,3 ms, `verfehlt 6`.
- **T-L10a:** 0 von 6058 Heartbeats verpasst; die Flut ohne Verlust, ohne Bus-Off und ohne Reset. Der Takt verfehlte
  57 Ticks, in der Flut 6 dazu.

Offen ist damit vor allem der Takt (LNFA-06/07). Die Durchgänge auf `38e5e41` mit Sendedeckel – T-L08a 7, T-L09a 8
und T-L10a 7 – liegen als Vorlagen bereit, gemessen ist davon noch nichts.

Vor dem Flashen die MAC des Boards vergleichen (T-L08a, Schritt 0.3). Geflasht wird nur von Hand.

## Zwei Knoten (Stufe 2b)

Umgebungen `knoten_a` und `knoten_b`: zwei XIAO ESP32S3 mit je einem Modul DEBO CAN MCP2518 am selben Bus. Taster A schaltet
LED B, Taster B schaltet LED A; der eigene Taster schaltet die eigene LED nicht. `l`, Dashboard und Blinktest wirken lokal.
Entwurf: `docs/entwurf/stufe-2b.md`. **Gebaut, auf beide Boards geflasht und am 2026-09-18 gemessen.**

### Bus und Boards

- **Verdrahtung** je Knoten wie unter „CAN-Verdrahtung“; zwischen den Modulen CANH–CANH, CANL–CANL und GND–GND.
- **Abschluss:** JP1 auf beiden Modulen geschlossen; spannungsfrei zwischen CANH und CANL ≈ 60 Ω [erwartet, T-L11].
- **Sense-Board als Knoten:** die Erweiterung mit dem SD-Slot abnehmen, sie teilt GPIO7–9 mit dem SPI [Einschätzung, Entwurf R3].

| Rolle | Board | USB-Seriennummer (= MAC) | Port am 2026-09-16 |
|---|---|---|---|
| A | XIAO ESP32S3 Plus, 16 MB | `E0:72:A1:D8:63:F8` | `/dev/cu.usbmodem101` |
| B | XIAO ESP32S3 Standard oder Sense, 8 MB | `E8:06:90:A0:E5:14` | `/dev/cu.usbmodem1101` |

`make ports` liest die Zuordnung aus der IORegistry, ohne den Port zu öffnen – das Board startet also nicht neu. Die Ports
wechseln mit dem Steckplatz; vor jedem Flash neu nachsehen. Laufen beide Boards als dieselbe Rolle, senden sie dieselben
Kennungen: `rx_fremd` steigt, TEC steigt.

### Start und Partner

- **Start in Normal.** Wer zuerst allein sendet, bekommt keine Bestätigung: `CAN Zustand normal -> eingeschraenkt (TEC 128,
  REC 0)`, nach 500 ms `Partner abwesend nach 500 ms ohne ersten Heartbeat` [gemessen 2026-09-16 an A allein, `T-L08.md`
  Vorlauf]. Mit dem Partner folgt `Partner lebt`, nach rund 0,5 s wieder `normal`, TEC 0 nach rund 2 s [abgeleitet].
- **Anlauf:** Der erste Tick schickt den Controller einmal durch Configuration zurück in den Startmodus; die Zeile heißt
  `CAN Modus Normal (nach 1 ms, Anlauf)`. So liegen keine Rahmen aus Pegelprobe und Blinktest mehr im FIFO. Bis `ab92f3b` standen
  nach dem Start `verpasst` 6–7 und `rx_ueberlauf` 1, seit `04f3e51` 0 [gemessen 2026-09-16, `T-L08.md` V2].
- **Dashboard:** zwei Seiten zugleich nur mit `src/zugang.h` im Heimnetz, unter `http://amr-knoten-a.local/` und
  `http://amr-knoten-b.local/`. Ohne `zugang.h` spannt jeder Knoten seinen eigenen Access Point auf.
- **L1** rechnet der Drücker aus RTT und `intern`; ein direktes Maß gibt es mit zwei Uhren nicht.

Zeilen eines Drucks auf A, nur der Aufbau:

```text
A  [… s] Taster gedrueckt    #n      Rohflanken r  -> Partner-LED an (Zaehler z)
B  [… s] LED an (CAN, Zaehler z, intern … us)
B  [… s] Stempel Zaehler z: Empfang +… us, ledcWrite +… us; Empfangstick rx …, tx …, Schritt 5 bis +… us
A  [… s] Quittung Zaehler z: L1 … us, RTT … us, intern … us
A  [… s] Stempel Zaehler z: Druck +… us, Quittung +… us (Tick +…); Quittungstick rx …, tx …, Schritt 5 bis +… us
```

### Flut beim Empfänger

In der Schleife ist der Sender sein eigener Empfänger. Mit zwei Knoten zählt nur der Empfänger die Lücken im Alive:
- **Flag:** Jeder Flut-Heartbeat trägt `flut` = 1.
- **Empfänger:** rechnet vom ersten Heartbeat mit Flag bis zum ersten ohne ab. Er meldet `Flut des Partners beginnt`, dann
  `Flut des Partners Ende: empfangen …, Luecken … (Verlust … %)` und `… vollstaendig`. Er bricht ab bei Abwesenheit,
  Neustart des Partners oder eigenem `x`.
- **Sender:** nennt nur seine Seite: `Flut Ende: gesendet …, rx_ueberlauf … -- empfangen und Luecken zaehlt der Partner`.
- **Anzeige:** `c` und Karte 05 zeigen beide Seiten; im JSON stehen `can.flut.empfangen` und `luecken` dann auf `null`, die
  Bilanz des Empfängers in `can.flut_partner`.

### Host-Test zweier Knoten

`test_zwei_knoten` koppelt zwei Zyklussender, auch mit geteilter Lage (Rahmen aus Schritt 5 kommen einen Tick nach denen
aus Schritt 1–3 an) [gemessen 2026-09-16, Host]:
- ohne Flut: keine Sendung wartet über 4 ms; der Empfangstick von B trägt in 97 % 1 RX und 1 TX, höchstens 3 RX und 2 TX;
- mit Flut: bis 5 ms Wartezeit – einen Tick über die Schranke von 4 ms, wenn der Deckel dort schon voll ist (mit der
  früheren Schranke 5 ms waren es 6 ms); höchstens 4 RX und 2 TX; die Flut hinkt höchstens 1 hinter ihrem Soll.

### Prüfschritte zwei Knoten

Vier Protokolle in `docs/messungen/`. Zusammen bilden sie das Gate G-L2b.

| Vorlage | prüft | Kern der Erwartung |
|---|---|---|
| `T-L08.md` | Aufbau, `make ports`, Start, Kreuz A → B und B → A je 20, lokale Quellen, Karten | beide `begin 0`, `Partner lebt`, TEC/REC 0, `rx_fremd 0`; LED des Partners schaltet mit Quelle `CAN` (LFA-03/04) |
| `T-L09.md` | L1 je 100 Drücke, RTT 1000 Pings, Takt, L2-Stichprobe | L1 p95 ≤ 5 ms, keine über 10 ms (LNFA-01); RTT p95 ≤ 5 ms (LNFA-03); `verfehlt 0` |
| `T-L10.md` | 10 min Ruhe, Flut von A, Flut von B, Abbruch | 0 verpasst (LNFA-04); Empfänger vollständig, Verlust ≤ 0,1 %, kein Bus-Off (LNFA-05) |
| `T-L11.md` | 60 Ω, Ruhepegel, Ausfall durch Ziehen von CANH | 60 Ω; beide `abwesend` nach 500 ms, LED bleibt (LFA-07) |

Gemessen am 2026-09-18 auf `04f3e51` [gemessen, Urteile in den Protokollen]; G-L2b ist damit erfüllt:
- **T-L08:** Kreuz A → B und B → A je 20, lokale Quellen, „Zustand statt Ereignis“, Karten 05 und 06 – ok.
- **T-L09:** L1 p95 1200 µs je Richtung, max 1206 bzw. 1702 µs, keine über 10 ms (LNFA-01); RTT p95 2300 µs (LNFA-03);
  nach 10 min mit beiden Dashboards `verfehlt 0` (LNFA-06/07).
- **T-L10:** 10 min Ruhe je +6040 Heartbeats, verpasst 0 (LNFA-04); Flut von A und von B je 30 000 gesendet und empfangen,
  Lücken 0, kein Bus-Off (LNFA-05).
- **T-L11:** 60,3 Ω spannungsfrei, Ruhepegel 2,5–2,6 V; Ausfall durch Ziehen von CANH: beide `abwesend` nach 500 ms, LED bleibt.

Offen blieben Befunde außerhalb des Gates:
- **Bus-Off:** Nach einem Bus-Off bleibt der MCP2518FD in Configuration, die Firmware holt ihn nicht zurück; nur ein Reset hilft
  (T-L11 B1).
- **Wiederverbinden:** Nach einer Pause zählt der Empfänger einen Neustart des Partners oder springt in `verpasst`, und ein Befehl
  kann doppelt wirken; dazu verfehlt B Ticks (T-L11 B2, T-L08 V6).
- **Doppelflut:** Mit der Flut beider Knoten zugleich verfehlt B einen Tick (T-L10 B3).

## CAN FD (Stufe 3)

Umgebungen `knoten_a_fd` und `knoten_b_fd`: dieselben zwei Knoten wie in Stufe 2b, aber FD-fähig. Entwurf:
`docs/entwurf/stufe-3.md`, seit 2026-09-18 mit 1/5 Mbit/s und Zeitstempeln (§2.5–2.7, §18, §19). **Gebaut, auf beide Boards
geflasht und am 2026-09-18 gemessen.**

### Format zur Laufzeit

- **Controller:** `begin()` richtet ihn einmal mit 1 Mbit/s nominal, Datenphase 5 Mbit/s und FIFOs für 64 Byte ein: TX 8, TEF 8,
  RX 18 mit Zeitstempel, zusammen 2040 von 2048 Byte Controller-RAM [abgeleitet, Entwurf 3 §18.3; am Host nachgerechnet mit
  `ramUsage()`]. Danach wählt nur die Betriebsart das Format, OPMOD 0 (FD) oder 6 (Classic) – über Configuration, wie `x`. Ein
  zweites `begin()` legte Speicher an und bleibt deshalb aus.
- **Bitzeit** [abgeleitet, Entwurf 3 §18.2]: nominal 40 TQ, Abtastpunkt 80 %; Daten 8 TQ (PS1 6, PS2 1, SJW 1), Abtastpunkt
  87,5 %, TDCO 6. Der Kopf nennt sie in der Zeile `Bitzeit`, weil `begin()` nur die Arbitrationsrate prüft.
- **Rahmen:** Im Format FD gehen alle Rahmen als FD mit Bitratenumschaltung, im Format Classic als Classic. Die Layouts sind
  dieselben.
- **Bedienen:** seriell `d`, im Dashboard der Umschalter „Classic | FD“ in Karte 05, per HTTP `POST /api/can_format` mit `fd=0`
  oder `fd=1`. Jeder Knoten wechselt für sich; der Partner folgt nicht.
- **Zeilen:** `CAN Modus Normal, Format Classic (nach … ms)`; ohne Antwort `CAN FEHLER: Modus …, Format … ohne Antwort …`.
  Der Wechsel setzt Partner, Latenz und Zähler zurück wie `x`.
- **Classic im FD-Build** ist nicht derselbe Aufbau wie `knoten_a`: die FIFOs sind kleiner. Messungen zu 2b gehören auf
  `knoten_a`/`knoten_b`.

```text
=== Knoten A -- XIAO ESP32S3 mit MCP2518FD (CAN FD 1000/5000 kbit/s), LED an D0 (PWM), Taster an D1, Dashboard ueber WLAN ===
CAN        MCP2518FD begin 0x00000000 ok, 1000000 bit/s, Daten 5000000 bit/s, RAM 2040 Byte, SPI D8/D9/D10 CS D3, INT D2 gepollt, Modus Normal, Format FD
CAN        Bitzeit BRP 1; nominal 40 TQ (PS1 31, PS2 8, SJW 8, Abtastpunkt 80.0 %), Daten 8 TQ (PS1 6, PS2 1, SJW 1, Abtastpunkt 87.5 %), TDCO 6, exakt ja; Zeitstempel 1 us; FIFO TX 8, TEF 8, RX 18
```

So am Board gesehen, auf B wortgleich mit `Knoten B` [gemessen 2026-09-18, `T-L12.md` 1.1].

### Zeitstempel, Mitschnitt und Sende-Zug

- **Zeitstempel:** Der Time Base Counter des MCP2518FD zählt in µs (40 MHz / 40). Er stempelt jeden Rahmen am Abtastpunkt des
  SOF: den Empfang im RX-Objekt (RXTSEN), das Senden in der Transmit Event FIFO samt fortlaufender SEQ. Belege: Datenblatt
  DS20006027B, Entwurf 3 §18.1.
- **Treiber:** ACAN2517FD 2.1.16 kann das nicht. `lib_fd/ACAN2517FD` ist eine Kopie mit Patch (`LABOR.md`: Stellen, Belege,
  Erratum DS80000789E Nr. 6); nur `knoten_*_fd` binden sie ein, `knoten_a/_b` und `solo` bleiben Byte für Byte beim Stand von 2b.
- **`m`:** die letzten 64 Rahmen, älteste zuerst: Nr, Stempel, Abstand, rx/tx, Kennung, `Classic`/`FD+BRS`, Länge, SEQ. Die Nr
  zeigt, welche Zeilen USB verliert.
- **`z` und `k`:** 8 Rahmen mit Kennung 0x7AA (A) bzw. 0x7AB (B) und Füllmuster 0x55 ohne Lücke; die Firmware liest die
  TEF-Stempel und vergleicht den mittleren Abstand mit der Bitzahl. Zug-Rahmen zählen nicht in `rx`.

  | Zug | Soll [abgeleitet, Entwurf 3 §18.7] |
  |---|---|
  | Classic, 8 Byte, 1 Mbit/s | 111 µs = 111 Bit |
  | FD mit BRS, 64 Byte | 139 µs = 29 Bit nominal + 550 Bit Daten |
  | FD mit BRS, 8 Byte | 48,4 µs = 29 + 97 Bit |

  Aus `z` und `k` im Format FD trennt die Firmware Daten- und Nominalbitzeit: erwartet 200 ns und 1000 ns. TBC und Bitzeit
  laufen vom selben Quarz – eine Abweichung des Quarzes in ppm zeigt das nicht.

### Diagnose und Bau-Kennung

- **`X_DIAGNOSE`** (0x140/0x141, 64 Byte) geht im Format FD einmal je Sekunde hinaus: Heap frei und minimal, längster
  `handleClient()` (beides je Sekunde aus `task_http` über ein Postfach), Takt max, RTT p50/p95/max und die Bau-Kennung.
- **Bau-Kennung:** 16 Zeichen, etwa `c0f26ac+09162250` – Kurzhash, `+` bei nicht committeten Änderungen unter `firmware/`,
  Bauzeit MMTThhmm. `tools/pio_vorbau.py` schreibt sie vor jedem Bau nach `src/konfig/bau_kennung.h` (gitignoriert). Das JSON
  trägt sie als `knoten.kennung`.
- **Anzeige:** `p` (Zeile `Diagnose`), Karte 06 (Block „Partner · Diagnose über CAN FD“), JSON `partner.diagnose` – bis zur
  ersten Diagnose `null`.

### Mischbetrieb

Ein Controller im Format Classic zerstört FD-Rahmen, einer im Format FD nimmt Classic-Rahmen an [erwartet, Entwurf 3 §8;
gemessen in `T-L12.md` §5]. Deshalb meldet nur der Knoten im Format FD:
- **Erkannt** an Rahmen einer Partner-Kennung im falschen Format (`rx_format`) oder an einem Heartbeat mit anderem Bit `fd`:
  `CAN Mischbetrieb Classic/FD -- der Partner sendet nicht FD (rx_format …); Format an beiden Knoten gleich stellen (d)`.
- **Ende** nach 500 ms ohne solchen Rahmen: `CAN Mischbetrieb beendet …`; ein Formatwechsel setzt zurück.
- **Anzeige:** `c` (Zeile `Format`), Karte 05 mit rotem Urteil, JSON `can.rx_format` und `can.mischbetrieb`.
- **Der Knoten im Format Classic** sieht nur `Partner abwesend` und steigenden REC.

### Prüfschritte CAN FD

| Vorlage | prüft | Kern der Erwartung |
|---|---|---|
| `T-L12.md` | Start im Format FD, Diagnose, Kreuz, L1/RTT, Verlust und Flut wie T-L08 bis T-L10; Formatwechsel und Mischbetrieb; Bitzeit am Zeitstempel | `begin 0` mit 1/5 Mbit/s und RAM 2040; Diagnose beidseitig; LNFA-01, -03, -04 im Format FD; Mischbetrieb gemeldet (LFA-10); Zug 139, 48,4 und 111 µs, Trennung 200/1000 ns |

Gemessen am 2026-09-18 auf `80e0f6c`, ab 18:55 auf `70cf2a7` [gemessen, Urteile in `T-L12.md` §7]; G-L3 ist erfüllt
(Entscheidung Jan):
- **Start und Diagnose:** `begin 0` mit 1/5 Mbit/s, RAM 2040 Byte, OPMOD 0; `X_DIAGNOSE` in beide Richtungen, in `p` und Karte 06.
- **Kreuz, L1 und RTT:** Kreuz je 20 Drücke wie T-L08. L1 p95 1234 bzw. 1241 µs bei je 100 Drücken, keine über 10 ms
  (LNFA-01); RTT p95 2300 µs, je über 6500 Pings (LNFA-03). Mehr Quittungen als in T-L09 fallen schon in den ersten Tick,
  p50 der RTT lag bei 1300 statt 2200 µs.
- **Verlust und Flut:** 10 min je +6030 Heartbeats, verpasst 0 (LNFA-04); Flut von A und von B je 30 000 gesendet und
  empfangen, Lücken 0, `rx_ueberlauf 0`, TEF beim Sender ohne Überlauf.
- **Mischbetrieb:** gemeldet auf dem Knoten im Format FD und in Karte 05; Formatwechsel ohne Neustart (LFA-10).
- **Bitzeit am Zeitstempel:** Zug FD 64 Byte 139,14–139,29 µs, FD 8 Byte 48,57 µs, Classic 111,14 µs; Daten 199,9–200,2 ns, nominal
  1005–1006 ns. Je Rahmen rund 0,14–0,29 µs über der Bitzahl, in der Schleife ohne Bus genau – vermutlich die
  Nachsynchronisation im ACK-Feld (T-L12 B1).

Offen blieben Befunde außerhalb des Gates:
- **Takt:** B verfehlte in T-L12 §3 einen Tick (1089 µs Arbeit); im Format FD kostet die Arbeit je Tick mehr als in 2b (T-L12 B8,
  B10).
- **Rückkehr des Partners:** Kommt ein Knoten aus Schleife oder Mischbetrieb zurück, gehen die gestauten Rahmen des anderen
  dicht hintereinander hinaus: TEF-Überlauf auf B, ein Tick mit bis zu 15 Rahmen und `verfehlt`, `verpasst 254` und RTT bis
  109 ms (T-L12 B6, B9, B11).
- **Heap:** Die Niedrigmarke fällt beim Laden der Dashboards um rund 20 kB und bleibt dann stehen (T-L12 B7).

## Dashboard über WLAN

`src/net/http_api.cpp` startet einen Webserver aus dem Arduino-Kern (`WebServer`, `WiFi`, `ESPmDNS`,
keine Fremdbibliothek) und liefert unter `/` die Seite `src/dashboard.html` aus. Sie ist eine
einzige Datei im AMR-Farbdesign (`latex/AMR-Dashboard-Farbdesign.pdf`) und als Rohbytes in die
Firmware gelinkt (`board_build.embed_files` in `platformio.ini`). Gebaut wird sie aus `web/src` –
Gerüst, drei CSS-Dateien, elf JS-Module, Reihenfolge in `web/manifest.txt` – von
`tools/dashboard_bauen.py`, das `make bauen` vorab aufruft; `src/dashboard.html` von Hand zu ändern
ist zwecklos. Sie läuft auf Handy, Tablet und
Rechner. Jede Änderung — Taster, Knopf, `l`, Blinktest, Leuchtanteil, Frequenz — schickt das
Board sofort über `/api/live` (Server-Sent Events), sonst jede Sekunde den ganzen Zustand. Nur
solange diese Verbindung fehlt, fragt die Seite `/api/zustand` alle 300 ms ab.

### Zugang

```bash
make -C firmware zugang    # legt src/zugang.h aus src/konfig/zugang_vorlage.h an
# Platzhalter ersetzen, dann bauen und flashen
```

| in `src/zugang.h`            | Wirkung                                                                              |
|------------------------------|--------------------------------------------------------------------------------------|
| `WLAN_SSID`, `WLAN_PASSWORT` | erst das Heimnetz; ohne Verbindung nach 15 s (`WLAN_TIMEOUT_MS`) ein Access Point, wenn einer erlaubt ist, sonst weitere Versuche |
| `AP_PASSWORT`                | Access Point mit WPA2; 8 bis 63 Zeichen und nicht der Platzhalter der Vorlage, sonst bricht der Bau ab (`static_assert`) |
| `AP_OFFEN_ERLAUBT`           | nur ohne `AP_PASSWORT`: Access Point **ohne Passwort**, für einen abgeschirmten Laboraufbau — seriell und im Dashboard als Warnung |
| Datei fehlt                  | kein WLAN; seriell die Zeile `WLAN AUS`, Bedienung nur über USB                      |

Bis 19.12.2026 öffnete das Board ohne `src/zugang.h` sofort einen Access Point ohne Passwort. Boards,
die mit einem älteren Stand ohne `src/zugang.h` geflasht sind, tun das weiter, bis sie neu geflasht werden.

`src/zugang.h` ist gitignoriert, versioniert ist nur die Vorlage. Passwörter gibt die Firmware
nirgends aus. `make bauen` nennt vor dem Bau, welche Variante entsteht.

Die Adresse steht seriell in der Zeile `WLAN` des Kopfs und nach `s`:

- **Heimnetz:** `http://amr-esp32s3.local/` oder die IP aus dieser Zeile. `.local` löst nicht
  jedes Gerät auf, die IP geht immer.
- **Access Point:** mit dem WLAN `AMR-ESP32S3` verbinden, dann `http://192.168.4.1/`. Das ist die
  Vorgabe des Kerns; die Firmware liest die Adresse trotzdem aus `WiFi.softAPIP()`. Das Gerät hat
  dort kein Internet, die Seite nimmt dann Systemschriften statt Oswald und JetBrains Mono.

Steht das Heimnetz einmal, bleibt die Firmware dabei: Verlust und Wiederkehr meldet sie seriell,
einen Access Point öffnet sie zur Laufzeit nicht mehr. Modem-Sleep ist aus
(`WiFi.setSleep(false)`), damit Abfragen ohne Schlafpause beantwortet werden; dafür nimmt das
Board mehr Strom auf. Vor dem Test prüfen, ob die Antenne am U.FL-Anschluss steckt.

### Was die Seite zeigt

| Karte           | Soll — Zustand der Firmware                                         | Ist — am Board erfasst                                                  |
|-----------------|---------------------------------------------------------------------|-------------------------------------------------------------------------|
| 01 LED an D0    | Zustand, Leuchtanteil, Tastgrad HIGH aus `ledcRead()`, letzte Quelle | — die Helligkeit misst niemand, das LED-Symbol folgt dem Soll          |
| 02 PWM an D0    | Sollverlauf über drei Perioden, Frequenz laut LEDC-Treiber          | Pegelprobe: Anteil LOW am Pad, Proben, Fenster, Urteil                  |
| 03 Taster an D1 | —                                                                   | Pad, entprellter Zustand, Betätigungen, Rohflanken, letzte 16 Flanken   |
| 04 Board & WLAN | —                                                                   | Chip, Flash, PSRAM, MAC, Pull-up-Gegenprobe, WLAN, Heap, Takt der Tasks |
| 05 CAN · MCP2518FD | Modus, OPMOD, `begin()`                                          | rx, tx, tx_voll, TEC/REC, Überlauf, Stau, Arbeit je Tick; Urteil; Flut |
| 06 Partner · Kreuz | —                                                                | Lage, Alter, Alive, verpasst, Timeouts, LED des Partners; L1 und RTT mit Urteil |

Die Karten 05 und 06 erscheinen nur, wenn das JSON `can.aktiv` meldet. Das Urteil der Karte 06 gilt L1 p95:
höchstens 3 ms in der Schleife (LNFA-11), sonst höchstens 5 ms (LNFA-01). In `solo` sieht die Seite aus wie
bisher; die Pixelprobe vom 2026-09-12 zeigt bei 1280 px keinen Unterschied, bei 400 px nur Rauschen in
derselben Höhe wie zwischen zwei Aufnahmen der alten Seite.

Die Pegelprobe blockiert ihr Fenster lang – seit Stufe 1 nur `task_diag`, nicht mehr den Taster.
Sie läuft trotzdem nur, **solange das Dashboard
offen ist** (Live-Verbindung offen oder letzte Anfrage jünger als 3 s): im Sekundentakt und 30 ms nach jeder Änderung an D0 —
nie während des Blinktests und nie, solange eine Tasterflanke entprellt wird. Ohne Dashboard
misst die Firmware wie bisher nur auf `s`. Ändert sich D0 während des Fensters, verwirft die
Anwendung die Probe und fordert eine neue an.

Der Blinktest blockiert nicht, `task_anwendung` schaltet ihn weiter. Jede ausdrückliche Schaltung —
Taster, `l`, der Knopf „LED umschalten" — bricht ihn ab: erst gilt wieder der Zustand von vorher,
dann die Schaltung. Beim Start wartet `setup()` den Blinktest ab wie bisher, der Taster wird
dabei nicht ausgewertet.

### HTTP-API

| Methode | Pfad           | Parameter             | Wirkung                                | Antwort                               |
|---------|----------------|-----------------------|----------------------------------------|---------------------------------------|
| GET     | `/`            | –                     | die Seite                              | 200                                   |
| GET     | `/api/zustand` | –                     | Gesamtzustand als JSON                 | 200                                   |
| GET     | `/api/live`    | –                     | Zustand als Server-Sent Events: nach jeder Änderung sofort (höchstens alle 50 ms), sonst jede Sekunde; bis zu 4 Verbindungen | 200, bleibt offen |
| POST    | `/api/led`     | –                     | LED umschalten wie `l`                 | 200 mit Zustand                       |
| POST    | `/api/blinken` | –                     | dreimal blinken wie `b`                | 200 · 409, wenn er schon läuft        |
| POST    | `/api/hell`    | `prozent`, 0 bis 100  | Leuchtanteil                           | 200 · 400                             |
| POST    | `/api/pwm`     | `hz` aus `pwm.stufen` | Frequenz über `ledcChangeFrequency()`  | 200 · 400 · 500, wenn der Treiber 0 liefert |
| POST    | `/api/pegel`   | –                     | Pegelprobe sofort                      | 200 · 409 während des Blinktests      |
| POST    | `/api/can_format` | `fd`, 0 oder 1     | nur `knoten_a_fd`/`_b_fd`: Format Classic oder FD (Stufe 3) | 200 · 400 · 409 bei laufendem Wechsel oder Flut · 503; sonst 404 |

Andere Methoden auf `/api/…` bekommen 405, unbekannte Pfade 404. Parameter gehen als Formular,
etwa `curl -d prozent=40 http://<ip>/api/hell`; `prozent` und `hz` nehmen nur 1 bis 5 Ziffern an.
Jede Aktion meldet sich seriell mit Zeitstempel, etwa `LED an (Dashboard)`.

Neu seit Stufe 1: **503** mit `{"fehler": …}`, wenn die Befehls-Queue voll ist oder die Anwendung
nicht binnen 100 ms quittiert (Pegelprobe: 250 ms, dazu ihr Zeitlimit von 500 ms). Das JSON trägt
`"v":2`; was sich gegenüber v1 geändert hat – `knoten`, `tasks` statt `schleife`, `konst` –, steht in
`docs/entwurf/architektur.md`, Abschnitt 9. Bekommt die Seite ein anderes Schema, zeigt sie einen
Hinweis statt Werten.

Seit Stufe 2a gilt dasselbe Schema v2 mit diesen Ergänzungen:
- **Neue Blöcke:** `can`, `partner` und `latenz` stehen immer zwischen `http` und `konst`.
- **`konst`** bekommt `partner_timeout_ms` und `l1_deadline_us`.
- **solo:** `can.aktiv` meldet false, die Zähler stehen auf 0.
- **Felder:** Sie stehen in `docs/entwurf/stufe-2a.md`, Abschnitt 8.
- **Puffer:** Der ungünstigste Fall braucht 4711 Byte von 6144 [gemessen 2026-09-12, `test_zustand_json`].
- **Routen:** Neue gibt es nicht. Moduswechsel und Flut gehen nur seriell.

Seit Stufe 3 kommen nur Felder dazu, das Schema bleibt v2 (`docs/entwurf/stufe-3.md`, Abschnitt 10):
- **`knoten.kennung`**: die Bau-Kennung, in allen Builds.
- **`can`:** `fd_faehig`, `format`, `format_wechsel`, `rx_format`, `mischbetrieb`; `bitrate_daten` trägt im Format FD die
  Datenrate, sonst 0.
- **`partner`:** `fd` aus dem Heartbeat und `diagnose`.
- **Puffer:** Der ungünstigste Fall braucht 5550 Byte von 6144 [gemessen 2026-09-16, `test_zustand_json`].
- **Route:** `POST /api/can_format`, nur in FD-fähigen Builds.

**Grenzen.**

- Keine Anmeldung, nur HTTP: jeder im selben Netz kann schalten, beim offenen Access Point
  (`AP_OFFEN_ERLAUBT`) jeder in Reichweite. CORS bleibt aus.
- Der Webserver des Kerns bedient einen Client zur Zeit, und solange er sendet, steht `task_http` –
  seit Stufe 1 nur sie: Taster, LED und Blinktest laufen in `task_anwendung` weiter, eine Schaltung
  aus dem Dashboard wartet. Wie lange, zeigt die Karte 04 (`tasks.http_max_ms`).
- Taster, `l` und Dashboard schalten denselben Zustand um; es gilt, wer zuletzt schaltet. Wer das
  war, zeigt die Karte 01 als Quelle.
- Live-Verbindungen bedient die Firmware nicht blockierend (`MSG_DONTWAIT`): wer nicht nachkommt,
  wird getrennt, und `EventSource` verbindet selbst neu. Eine fünfte Verbindung verdrängt die
  erste. Ein verdeckter Tab schließt seine Verbindung und gibt den Platz frei.

### Prüfschritte am Dashboard

Die Spalte „erwartet" folgt aus dem Quelltext; was davon am Board gemessen ist, steht unter
„Dashboard-Fassung" in „Gemessene Ausgabe". Stand 2026-09-10, gebaut ohne zugang.h: gemessen
sind D1, D3 und D4, von D2, D5, D6 und D7 nur die seriellen Zeilen der Schaltungen – ohne s,
also ohne Pegelprobe, und nur mit 5 kHz und 1 kHz. Offen waren 100 Hz, D8, D9 und D10. Für die Fassung ab Stufe 1 fasst `docs/messungen/T-L07.md`
diese Schritte, die Prüfschritte 1–11 und `t` zu einem Protokoll zusammen. Auf `38e5e41` sind dort D1–D9 bestanden
[gemessen 2026-09-13, Abschnitt 7.6]; D10 ist ausgelassen, und 100 Hz gibt es seit 2026-09-12 nicht mehr.

| #  | Schritt                               | erwartet                                                           |
|----|---------------------------------------|--------------------------------------------------------------------|
| D1 | Kopf lesen                            | Zeile WLAN mit Heimnetz und IP oder mit Access Point AMR-ESP32S3   |
| D2 | Adresse im Browser öffnen             | Chip live · Push vom Board, Karten gefüllt, Pegelprobe im Sekundentakt |
| D3 | Taster drücken                        | LED an, Zeile Taster gedrueckt … -> LED an, Dashboard ohne sichtbare Verzögerung |
| D4 | Taster erneut drücken                 | LED aus, Zeile … -> LED aus; Loslassen ändert nichts               |
| D5 | LED umschalten im Dashboard, dann s   | Soll an, Pegelprobe um den Leuchtanteil, Quelle Dashboard          |
| D6 | Leuchtanteil 20 %                     | Tastgrad HIGH 205/256, Pegelprobe um 20 %                          |
| D7 | Frequenz 5 kHz, dann s                | PWM-Zeile mit 5 kHz, Pegelprobe über 100 Perioden (bis 2026-09-12: 100 Hz) |
| D8 | Blinktest, dabei Taster drücken       | Blinken bricht ab, der Druck schaltet den Zustand von vorher um    |
| D9 | Tastenserie                           | Betätigungen und Rohflanken wie in den seriellen Zeilen            |
| D10 | falsche SSID in zugang.h             | nach 15 s Zeile „nicht erreicht", danach Access Point              |

## Prüfschritte

Die Reihenfolge ist Absicht: jeder Schritt setzt nur voraus, was der vorige gezeigt hat. Was in
Backticks steht, ist am 2026-09-10 so gemessen; `…` steht für Zahlen, die von Lauf zu Lauf
schwanken.

| #  | Schritt                      | erwartet                                                                                               | trennt                            |
|----|------------------------------|--------------------------------------------------------------------------------------------------------|-----------------------------------|
| 1  | Monitor öffnen               | Kopf mit Chip, Flash, PSRAM, MAC                                                                       | Board und Werkzeugkette           |
| 2  | Gegenprobe im Kopf lesen     | `Pull-up D1 extern, haelt gegen den internen Pull-down  ok`                                            | 10-kΩ-Widerstand angeschlossen?   |
| 3  | PWM-Zeile im Kopf lesen      | `PWM D0     1000 Hz, 8 Bit, LEDC-Kanal 0 -- LED an: 50 %, Tastgrad HIGH 128/256`                       | LEDC eingerichtet                 |
| 4  | Pegelprobe im Kopf lesen     | `D0 LED     Soll aus   0 %  Pad LOW    0.0 % von … Proben  ok` und `D1 Taster  Pad HIGH  -> offen`     | Kurzschluss, klemmender Taster    |
| 5  | `s` zweimal, ohne zu drücken | `Rohflanken gesamt 0`                                                                                  | D1 floatet nicht                  |
| 6  | LED-Test beim Start          | LED blinkt dreimal, gedimmt                                                                            | LED-Zweig allein, ohne Taster     |
| 7  | Taster drücken               | LED leuchtet gedimmt, Zeile `Taster gedrueckt    #1`                                                   | Taster-Zweig                      |
| 8  | Taster halten, dabei `s`     | `D0 LED     Soll an   50 %  Pad LOW   49.3 % von … Proben  ok` und `D1 Taster  Pad LOW   -> gedrueckt` | Taster schaltet die PWM           |
| 9  | Taster loslassen             | LED aus, Zeile `Taster losgelassen` mit Druckdauer in ms                                               |                                   |
| 10 | `l` im Monitor               | LED schaltet ohne Taster um                                                                            | LED-Fehler gegen Taster-Fehler    |
| 11 | danach `s`                   | `D0 LED     Soll an   50 %  Pad LOW   49.3 % von … Proben  ok`                                         | PWM erreicht das Pad, ohne Taster |

**Seit dem Dashboard schaltet jeder Tastendruck die LED um.** Die Schritte 7 bis 9 und ihre
Messwerte gelten der PWM-Fassung `26cf708`, in der die LED nur leuchtete, solange der Taster
gedrückt war. Für die heutige Fassung stehen die Schritte unter „Prüfschritte am Dashboard".

Den Kopf verpasst, weil der Monitor zu spät offen war? `s` gibt Chip, Gegenprobe, PWM und
Pegel erneut aus. Die Gegenprobe selbst läuft nur beim Start — nach einer Änderung an der
Verdrahtung die Reset-Taste drücken. Beim Mitlesen mit pyserial hat schon das Öffnen des Ports
das Board neu gestartet (`rst:0x15`), obwohl DTR und RTS aus gesetzt waren; ob `make monitor`
das ebenso tut, ist nicht geprüft.

### Gegenprobe zum Pull-up

Beim Start schaltet das Programm für 5 ms den internen Pull-down an D1. Er ist schwach; ein
angeschlossener 10-kΩ-Pull-up hält D1 dagegen auf HIGH. Fällt D1 auf LOW, fehlt der Pull-up —
oder der Taster war in diesem Moment gedrückt. Die Interrupt-Routine wird erst danach
angemeldet, damit die Probe keine Rohflanken erzeugt.

### Tastgrad an D0

Unter der PWM sagt ein einzelner Lesewert an D0 nichts. Die Pegelprobe liest D0 deshalb rund
20 ms lang in ganzen PWM-Perioden (`MESS_FENSTER_MS`: bei 1 kHz 20, bei 5 kHz 100),
so oft die Schleife es schafft, und zählt, wie oft das Pad
LOW liegt. Die Schleife läuft nicht im Takt der PWM, die Proben verteilen sich so über die
Periode. `ok` heißt: höchstens 5 Prozentpunkte vom Soll entfernt — 0 % bei „aus", 50 % bei
„an". Die Zahl der Proben steht dabei, damit man sieht, wie dicht gelesen wurde. Am Board
waren es rund 19 500 in 20 ms, knapp eine je Mikrosekunde — bei 1 kHz und ohne WLAN. Seit Stufe 1 tastet `task_diag`, und `task_anwendung` unterbricht sie
jede Millisekunde: die Probenzahl sinkt [erwartet], und `t` nennt die größte Lücke zwischen zwei
Proben (offene Frage 5 im Entwurf).

### Rohflanken — wie stark prellt der Taster?

Entprellt wird zeitbasiert: ein neuer Zustand gilt erst, wenn der Pegel 20 ms unverändert
stand. Daneben zählt eine Interrupt-Routine **jede** Flanke an D1. `Rohflanken n` nennt, wie
viele es seit der letzten entprellten Flanke waren. **1 heißt sauber**; jede weitere ist ein
Prellen, das ohne Entprellung als eigener Tastendruck gezählt worden wäre.

Steigt `Rohflanken gesamt` ohne jeden Tastendruck, prellt nichts — dann floatet D1.

## Gemessene Ausgabe

Alles am 2026-09-10 an dem Board mit der MAC `E0:72:A1:D8:63:F8`, mitgelesen über die serielle
Schnittstelle. Der erste Abschnitt gilt der Dashboard-Fassung (noch ohne Commit), die nächsten
beiden der PWM-Fassung `26cf708`, der letzte der Fassung ohne PWM. Stufe 1 und Stufe 2a stehen nicht hier:
ihre Messungen vom 2026-09-12 und 2026-09-13 halten die Protokolle `docs/messungen/T-L07.md` bis `T-L10a.md` fest.

### Dashboard-Fassung

Gebaut ohne `src/zugang.h`, also nur Access Point. Geflasht mit Freigabe: 809 824 Byte ab
`0x10000`, `Hash of data verified`. Mitgelesen rund 505 s mit dem Python von PlatformIO
(pyserial 3.5); schon das Öffnen des Ports startete das Board neu (`rst:0x15`). Kopf ohne
ROM-Meldungen:

```text
[    0.243 s] WLAN Access Point "AMR-ESP32S3" OFFEN (kein AP_PASSWORT), IP 192.168.4.1 -- http://192.168.4.1/

=== Testprogramm XIAO ESP32S3 -- LED an D0 (PWM), Taster an D1, aktiv LOW, Dashboard ueber WLAN ===
Chip       ESP32-S3 Rev. 0, 2 Kerne, 240 MHz
Flash      16 MB laut Flash-ID
PSRAM      8.00 MB als Heap
MAC        E0:72:A1:D8:63:F8
ESP-IDF    v4.4.7-dirty, Arduino-Kern 2.0.17
WLAN       Access Point "AMR-ESP32S3" OFFEN, IP 192.168.4.1, 0 Geraet(e) -- http://192.168.4.1/

Pull-up D1 extern, haelt gegen den internen Pull-down  ok
PWM D0     1000 Hz, 8 Bit, LEDC-Kanal 0 -- LED an: 50 %, Tastgrad HIGH 128/256
D0 LED     Soll aus   0 %  Pad LOW    0.0 % von 19356 Proben  ok
D1 Taster  Pad HIGH  -> offen
```

Der Blinktest beim Start lief von 0,316 bis 1,500 s (Zeitstempel des Mitlesens). Danach ohne
Dashboard und ohne Tastendruck:

| Befehl       | Pegelprobe, Ausschnitt             | Proben in 20 ms | Urteil |
|--------------|------------------------------------|-----------------|--------|
| `s`          | `Soll aus   0 %  Pad LOW    0.0 %` | 19 354          | ok     |
| `l`, dann `s` | `Soll an   50 %  Pad LOW   49.1 %` | 19 120          | ok     |
| `l`, dann `s` | `Soll aus   0 %  Pad LOW    0.0 %` | 19 321          | ok     |

Bei laufendem Access Point liest die Pegelprobe weniger dicht als die PWM-Fassung ohne WLAN
(19 456 bis 19 594), und „an" steht bei 49,1 statt 49,3 % – aus je einer Probe, ohne Statistik.
`Betaetigungen 0, Rohflanken gesamt 0` bis zum ersten Tastendruck: D1 floatet nicht.

**Taster und Dashboard.** Danach von Hand gedrückt und am Handy im WLAN `AMR-ESP32S3` bedient,
ohne weitere seriellen Befehle:

|                                  | gemessen                                                                        |
|----------------------------------|---------------------------------------------------------------------------------|
| Tastendrücke                     | 77, jeder mit `-> LED an` oder `-> LED aus` im Wechsel                          |
| Rohflanken beim Drücken          | 77-mal `1`                                                                      |
| Rohflanken beim Loslassen        | 56-mal `1`, 11-mal `2`, 6-mal `3`, 2-mal `4`, je einmal `9` und `11`             |
| Druckdauer                       | 103 bis 225 ms                                                                  |
| Schaltungen aus dem Dashboard    | 11-mal `LED an`/`LED aus (Dashboard)`, 2 Blinktests, `PWM D0 5000 Hz` und zurück auf 1000 Hz, Leuchtanteil von 5 bis 100 % |
| Folge aller Schaltzustände       | kein Zustand zweimal hintereinander – Taster, `l` und Dashboard schalten denselben um |
| Live-Verbindungen                | `192.168.4.2` ab 87,1 s, `192.168.4.3` ab 198,6 s                               |
| Handy verlässt das WLAN (127,1 s) | `HTTP Live-Verbindung getrennt` bei 129,9 s                                    |

- **Umschalten geht.** Auf `LED an (Dashboard)` folgt beim nächsten Tastendruck `-> LED aus`, auf
  einen Tastendruck die Gegenrichtung aus dem Dashboard.
- **Das Prellbild bleibt:** der Taster schließt sauber und prellt beim Öffnen, 21 von 77
  Loslass-Werten liegen über 1. 13 davon sind gerade – dort ist mindestens eine Flanke nicht
  gezählt worden.
- **Beobachtet, nicht gemessen:** die LED schaltet bei jedem Tastendruck sichtbar um, und das
  Dashboard am Handy springt beim Tastendruck ohne spürbare Verzögerung um. Beim Ziehen des
  Leuchtanteil-Reglers lagen die Anfragen meist 18 bis 30 ms auseinander, einzeln bis 63 ms. Weil
  die Seite die nächste erst nach der Antwort schickt, brauchte ein Befehl vom Handy samt Antwort
  meist höchstens 30 ms [abgeleitet].
- **Nicht gemessen:** die Pegelprobe bei offenem Dashboard (dafür fehlte ein `s`), 100 Hz, das
  Heimnetz, der Blinktest mit gleichzeitigem Tastendruck, die Zähler im Dashboard gegen die
  seriellen Zeilen, die Helligkeit. Warum das Handy das WLAN nach 55 s verließ, ist nicht geklärt.

### Kopf und Pegelprobe

Neustart über den USB-Port (`rst:0x15`); der Port blieb dabei offen, der Kopf kam deshalb
vollständig an. ROM-Meldungen weggelassen:

```text
=== Testprogramm XIAO ESP32S3 -- LED an D0 (PWM 50 %), Taster an D1, aktiv LOW ===
Chip       ESP32-S3 Rev. 0, 2 Kerne, 240 MHz
Flash      16 MB laut Flash-ID
PSRAM      8.00 MB als Heap
MAC        E0:72:A1:D8:63:F8
ESP-IDF    v4.4.7-dirty, Arduino-Kern 2.0.17

Pull-up D1 extern, haelt gegen den internen Pull-down  ok
PWM D0     1000 Hz, 8 Bit, LEDC-Kanal 0 -- LED an: 50 %, Tastgrad HIGH 128/256
D0 LED     Soll aus   0 %  Pad LOW    0.0 % von 19571 Proben  ok
D1 Taster  Pad HIGH  -> offen

LED-Test: dreimal blinken ...

Befehle (ein Zeichen):
  s  Status: Chip, PWM, Pegel, Zaehler
  l  LED umschalten -- unabhaengig vom Taster
  b  LED dreimal blinken
  h  diese Hilfe
Taster: die LED leuchtet mit 50 %, solange er gedrueckt ist.
Rohflanken je Flanke: 1 = sauber, mehr = geprellt.

Bereit.
```

Danach rund 9 s lang Befehle, ohne Tastendruck:

| Befehl                | Pegelprobe, Ausschnitt             | Proben in 20 ms   | Urteil |
|-----------------------|------------------------------------|-------------------|--------|
| `s`, zweimal          | `Soll aus   0 %  Pad LOW    0.0 %` | 19 594 und 19 578 | ok     |
| `l`, dann fünfmal `s` | `Soll an   50 %  Pad LOW   49.3 %` | 19 456 bis 19 474 | ok     |
| erneut `l`, dann `s`  | `Soll aus   0 %  Pad LOW    0.0 %` | 19 587            | ok     |

`Betaetigungen` und `Rohflanken gesamt` standen durchgehend auf 0.

- **Die PWM erreicht das Pad, und die Pegelprobe liest es.** Bei „aus" liegt D0 dauernd HIGH,
  bei „an" knapp die Hälfte der Zeit LOW. `digitalRead()` liest das Pad also auch unter LEDC;
  wie es ohne `PIN_INPUT_ENABLE` aussähe, ist nicht ausprobiert.
- **D1 bleibt ruhig, während D0 taktet.** Zwischen den beiden `l` lief die PWM rund 5,6 s bei
  offenem Taster; D1 hing in der Zeit nur am 10-kΩ-Pull-up und zählte keine Flanke.
- **49,3 % statt 50 %**, sechsmal genau gleich, auch bei gedrücktem Taster (nächster
  Abschnitt): kein Rauschen, sondern ein fester Versatz von 0,7 Prozentpunkten, weit innerhalb
  der Toleranz von 5. Geklärt ist er nicht. Bei „an" zählt die Schleife weniger Proben als bei
  „aus" (19 456 bis 19 475 gegen 19 571 bis 19 594), braucht für einen LOW-Wert also länger und
  unterzählt LOW. Nach Überschlag erklärt das nur rund 0,3 der 0,7 Prozentpunkte. Ob der Rest
  am Pad liegt oder an der Abtastung, zeigte ein Oszilloskop an D0.

Drei Werte, die man leicht falsch liest:

- **Flash 16 MB** kommt aus der JEDEC-ID des Flash-Chips (`EspClass::getFlashChipSize()` im
  Arduino-Kern 2.0.17). Gebaut wird trotzdem für 8 MB: `seeed_xiao_esp32s3.json` setzt
  `upload.flash_size` auf `8MB` und die Partitionstabelle `default_8MB.csv`. Die
  Hardwaredoku des AMR-Projekts nennt für den XIAO ESP32S3 8 MB; die Flash-ID dieses
  Exemplars meldet einen 16-MB-Chip.
- **PSRAM** ist der Heap im PSRAM (`total_free_bytes + total_allocated_bytes`) und liegt knapp
  unter den verbauten 8 MB — eine Ganzzahldivision zeigte dafür `7`.
- **`-dirty`** steht so im vorgebauten ESP-IDF des Arduino-Kerns, das dessen `versions.txt`
  als `v4.4.7` führt; es betrifft nicht dieses Projekt.

### Taster unter PWM

Rund 16 s von Hand gedrückt: zwölfmal kurz, einmal rund 2 s gehalten. Schon das Öffnen des
Ports hatte das Board neu gestartet; gedrückt wurde erst nach `Bereit.`, die Zähler beginnen
deshalb sauber bei #1. Während des Haltens schickte das Mitleseskript ein `s` — Ausschnitt,
Chip- und Laufzeitzeilen weggelassen:

```text
[   25.515 s] Taster gedrueckt    #11      Rohflanken 1
PWM D0     1000 Hz, 8 Bit, LEDC-Kanal 0 -- LED an: 50 %, Tastgrad HIGH 128/256
D0 LED     Soll an   50 %  Pad LOW   49.3 % von 19475 Proben  ok
D1 Taster  Pad LOW   -> gedrueckt
Betaetigungen 11, Rohflanken gesamt 22
[   27.610 s] Taster losgelassen   2095 ms  Rohflanken 3
```

|                               | gemessen                                               |
|-------------------------------|--------------------------------------------------------|
| Betätigungen                  | 13, jede mit ihrem Loslassen                           |
| Druckdauer                    | zwölfmal 158 bis 247 ms, einmal 2 095 ms               |
| Rohflanken beim Drücken       | 13-mal `1`                                             |
| Rohflanken beim Loslassen     | 11-mal `1`, je einmal `2` und `3`                      |
| `Rohflanken gesamt` am Ende   | 29 = 13 + 16, keine außerhalb der Betätigungen         |
| D0 nach dem letzten Loslassen | `Soll aus   0 %  Pad LOW    0.0 %`                     |
| LED beim Drücken              | leuchtet sichtbar gedimmt — beobachtet, nicht gemessen |

**Der Taster schaltet die LED über die PWM ein.** Bei gehaltenem Taster meldet die Pegelprobe
denselben Tastgrad wie nach `l`, und die LED leuchtet sichtbar gedimmt. Nach dem Loslassen
liegt D0 wieder dauernd HIGH.

Das Prellbild passt zur Messung ohne PWM — der Taster schließt sauber und prellt beim Öffnen —,
diesmal seltener: 2 von 13 Loslass-Werten über 1, damals 17 von 52. Gedrückt wurde aber
langsamer (158 bis 247 ms gegen 44 bis 179 ms), und 13 Werte tragen keinen Vergleich. Wie damals
ist ein gerader Wert dabei (`2` bei #4); dort ist mindestens eine Flanke nicht gezählt worden.

**Nicht gemessen:** die Helligkeit selbst und das Aufblitzen beim Start.

### Fassung ohne PWM

Gemessen an `1233276`, die D0 noch als einzelnen Pegel las. Ihren Kopf zeigt
`git show 1233276:Code/esp32s3/README.md`.

Vier Statusabfragen über rund 5 s nach dem Start, ohne Tastendruck: D1 durchgehend `HIGH`,
`Rohflanken gesamt` blieb 0. Dieselbe Firmware hatte kurz zuvor `Pull-up D1 FEHLT?` und rund
2 800 Rohflanken/s bei 0 Betätigungen gemeldet, D1 mal HIGH, mal LOW: D1 floatete.

Nach `l` meldete `s` die Zeile `D0 LED     Soll an   Pad LOW   ok`: D0 zieht also auch unter
der Last des LED-Zweigs auf LOW. Ob die LED dabei **leuchtet**, sieht nur, wer vor dem Board
sitzt — das ist hier nicht gemessen.

#### Taster und Prellen

Am 2026-09-10 rund 22 s lang von Hand gedrückt und über die serielle Schnittstelle mitgelesen.
Ausgewertet sind die Betätigungen #2 bis #53:

|                           | gemessen                     |
|---------------------------|------------------------------|
| Betätigungen              | 52, jede mit ihrem Loslassen |
| Druckdauer                | 44 bis 179 ms                |
| Rohflanken beim Drücken   | 52-mal `1`                   |
| Rohflanken beim Loslassen | 35-mal `1`, 17-mal 2 bis 11  |

**#1 zählt nicht.** Der Taster war schon während des LED-Tests gedrückt, der `setup()`
blockiert: die ISR sammelte in der Zeit Flanken, die Entprellung lief erst danach an. Daher
die 21 ms Druckdauer und die 5 Rohflanken dieser ersten Zeile. `Rohflanken gesamt` stand am
Ende auf 167, #1 eingeschlossen.

Der Taster **schließt sauber und prellt beim Öffnen**, mit bis zu 11 gezählten Flanken. Auf
eine durchgerutschte Scheinbetätigung deutet nichts: die kürzeste dauerte 44 ms, mehr als das
Doppelte der Entprellzeit, und jede hat ihr Loslassen. Ob 53 genau der Zahl der Drücke
entspricht, sagt die Messung allein nicht.

Die Rohflanken sind eine **Untergrenze**. Ein Wechsel von LOW nach HIGH braucht eine ungerade
Zahl von Flanken, doch 6 der 52 Loslass-Werte sind gerade (2, 4, 6) — dort ist mindestens eine
Flanke nicht als Interrupt gezählt worden.

## Dateien

```text
esp32s3/
├── README.md              diese Datei
├── Makefile               bauen · test · dashboard · can · can-pruefen · can-venv · flashen · monitor · ports · zugang · clean
├── platformio.ini         Umgebungen solo, knoten_a, knoten_b, knoten_a_fd, knoten_b_fd und native; bettet das Dashboard ein, Vorbau tools/pio_vorbau.py
├── lib_fd/ACAN2517FD/     ACAN2517FD 2.1.16 mit Patch für Zeitstempel, TEF und Sende-Zug -- nur knoten_*_fd; LABOR.md nennt die Stellen
├── requirements-can.txt   cantools samt Abhängigkeiten, gepinnt -- für .venv/
├── src/main.cpp           Start: Prüfungen und Kopf wie bisher, dann drei Tasks
├── src/konfig/            Parameter und Polarität, Pins, Knotenrolle, Vorlage der Zugangsdaten; Bau-Kennung (bau_kennung.h gitignoriert)
├── src/app/               Taster- und LED-Automat, Zustand und Kanäle, task_anwendung; Kreuz, Flut, Stempel, Mischbetrieb, CAN-Schritte des Ticks und Modus-/Formatwechsel; Mitschnitt und Sende-Zug am Knoten
├── src/can/               lab_can.dbc und Generat (generiert/); Signale mit ID-Abbildung, Zyklussender, Betriebsmodi
├── src/diag/              Pegelprobe (task_diag), Laufzeitmessung, Latenzverteilung; Mitschnitt und Sende-Zug (hostfähig)
├── src/net/               WLAN, HTTP-API, JSON v2, Live-Push
├── src/cli/, src/log/     serielle Befehle s l b h t, in Knoten-Builds c p f x, FD-fähig d m z k; einzige Ausgabestelle für Serial
├── src/hal/               LEDC, Taster-GPIO mit ISR, Zeit; MCP2518FD über ACAN2517FD 2.1.16, FD-fähig über die Kopie in lib_fd/
├── src/dashboard.html     das Dashboard -- erzeugt aus web/src, nicht von Hand ändern
├── src/zugang.h           Zugangsdaten -- gitignoriert, `make zugang` legt sie an
├── web/                   Dashboard-Quellen (src/, manifest.txt) und node-Tests (test/)
├── test/                  Host-Tests (Unity): Taster, LED, JSON, JSON v2, Laufzeit, CAN-Signale, CAN FD, Zyklus, Betrieb, Kreuz, Latenz, Knotensignale, Flut, Stempel, Mischbetrieb, Mitschnitt, Sende-Zug, zwei Knoten; gemeinsam/ mit den Bausteinen der Simulation
├── tools/                 dashboard_bauen.py, pio_vorbau.py; dbc_generieren.sh, can_dbc_check.py, can_signalkatalog.py, can_modell.py
├── docs/                  Benutzerinfo, Entwicklerdoku; Auftrag (plan/), Entwurf und Signalkatalog (entwurf/), Protokolle T-L07 bis T-L12 (messungen/), Code-Erklärung (Stand vor dem Dashboard), Spannungsberechnung, CAN-Notizen
├── images/                Schaltbild LED, Taster und PWM; Codeablauf (SVG, Stand vor Stufe 1); CAN-Lernprüfstand mit zwei Knoten (SVG); Aufbaufoto (JPEG)
├── .venv/                 cantools -- gitignoriert, `make can-venv` legt es an
└── .pio/                  Bau -- gitignoriert, `make clean` räumt es weg
```
