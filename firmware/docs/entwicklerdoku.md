# Entwicklerdoku – Labor XIAO ESP32S3 mit CAN und CAN FD

Stand 2026-09-18 · HEAD `adf0f13`, Firmware-Stand `70cf2a7` · Auftrag `plan/auftrag-lab-can.md` v1.1, Stufen 1 bis 3 gebaut

Einstieg für alle, die an der Firmware, am Dashboard oder an den Werkzeugen arbeiten. Das Dokument ist eine Landkarte: Es sagt,
wie die Teile zusammenhängen und wo die Einzelheiten stehen. Die Entscheidungen selbst und ihre Begründung stehen in den
Entwürfen unter `entwurf/`. Bedienen und Ablesen des Prüfstands beschreibt `benutzerinfo.md`.

Kennzeichnung wie in der README: [gemessen], [erwartet], [abgeleitet], [Einschätzung]. `Datei:Zeile` bezieht sich auf
`firmware/` und gilt für `adf0f13`.

## 1 Stand

| Stufe | Umgebungen | Gate | Stand |
|---|---|---|---|
| 1 Tasks ohne CAN | `solo` | G-L1 nicht vollständig | T-L07 auf `38e5e41`: Prüfschritte 1–11 und D1–D9 ok, 10 min `verfehlt 0`; N9, N10, D10, N12 ausgelassen (Entscheidung Jan) [`messungen/T-L07.md` §7] |
| 2a CAN solo, Schleife | `knoten_a` | G-L2a offen | LNFA-11 ok, L1 p95 1,3 ms; Takt `verfehlt 6` nach 100 Drücken [`T-L09a.md` 7.4]. Der Stand mit Sendedeckel (`38e5e41`) ist nie als `knoten_a` gemessen |
| 2b CAN Classic Kreuz | `knoten_a`, `knoten_b` | G-L2b erfüllt | T-L08 bis T-L11 am 2026-09-18 auf `04f3e51` |
| 3 CAN FD | `knoten_a_fd`, `knoten_b_fd` | G-L3 erfüllt (Entscheidung Jan) | T-L12 am 2026-09-18 auf `80e0f6c` und `70cf2a7`; offen nur 6.10 (Oszilloskop, verschoben) |

- **Boards:** A (`E0:72:A1:D8:63:F8`, Plus) und B (`E8:06:90:A0:E5:14`) tragen `knoten_a_fd`/`knoten_b_fd` aus `70cf2a7`, Bau-Kennung
  `70cf2a7 09181854` [gemessen, `T-L12.md` B2].
- **Host-Tests** [gemessen 2026-09-18 auf `adf0f13`, `make test`]: `can_dbc_check` 10 von 10, Unity 138 von 138 in 18 Suiten, node 19
  von 19.
- **Bau** [gemessen, Entwurf 3 §19, ohne `src/zugang.h`, alle ohne Warnung]:

  | Umgebung | Flash | RAM | Stand |
  |---|---|---|---|
  | `solo` | 865 117 Byte | 66 472 Byte | `142dead` |
  | `knoten_a`, `knoten_b` | 898 225 / 898 221 Byte | je 71 128 Byte | `142dead` |
  | `knoten_a_fd`, `knoten_b_fd` | je 908 149 Byte | je 75 640 Byte | `70cf2a7` |

- **Eine Stufe 4 kennt der Auftrag nicht.** Was als Nächstes kommt, entscheidet Jan; die offenen Befunde stehen in Abschnitt 13.

## 2 Dokumente und was in ihnen gilt

| Datei | Rolle | wird geändert |
|---|---|---|
| `plan/auftrag-lab-can.md` | Auftrag: Entscheidungen E1–E8, Anforderungen LFA/LNFA, Stufen, Gates, Kodierregeln (§8), Tests T-L01–T-L12 | nur durch Jan |
| `entwurf/architektur.md` | Stufe 1: Schichten, Tasks, Kanäle, Befehle, Automaten Taster und LED, Snapshot, JSON v2, Zeilenbudget | Nachträge |
| `entwurf/stufe-2a.md` | CAN mit einem Knoten: Treiber, Tick (§4), Weckruf (§4.2), Sendedeckel (§4.3), Automaten (§5), Signalkatalog (§6), Befehle und Log-Sätze (§7) | Nachträge |
| `entwurf/stufe-2b.md` | zwei Knoten: Flut beim Empfänger (§5), Stempel (§6), `make ports` (§7), Anlauf und Schranke 4 ms (§16) | Nachträge |
| `entwurf/stufe-3.md` | CAN FD: Format zur Laufzeit (§7), Mischbetrieb (§8), Diagnose (§5); Umbau auf 1/5 Mbit/s, Zeitstempel, Zug (§18), Gebaut (§17, §19) | Nachträge |
| `entwurf/plus-optimierung.md` | Entwurf für den Plus-Chip; gebaut ist davon nur §3.1, D0 aus dem RTC-IO-Mux (`641e909`, mit Stufe 2b) | – |
| `entwurf/signalkatalog.md` | aus der DBC erzeugt | nie von Hand, `make can` |
| `messungen/T-L07.md` … `T-L12.md` | Protokolle: Schritt, erwartet, gemessen, Urteil, Befunde | „gemessen“ nur aus Mitschrift oder von Jan |
| `../lib_fd/ACAN2517FD/LABOR.md` | Herkunft und Patch-Stellen P1–P9 der Treiberkopie | mit jedem Patch |
| `../README.md` | Gesamtbeschreibung samt Messgeschichte | mit jeder Stufe |
| `CAN_CAN-FD_Ueberblick.md` u. a. in `docs/` | Lernnotizen, Hintergrund; nicht Teil des Auftrags | – |

Die Entwürfe bauen aufeinander auf: Was 2a festlegt, gilt in 2b und 3 weiter, solange ein späterer Entwurf es nicht ausdrücklich
ändert. Wer eine Stelle sucht, liest vom jüngsten zum ältesten.

## 3 Werkzeugkette

| Werkzeug | Stand | Hinweis |
|---|---|---|
| PlatformIO Core | 6.2.0 unter `~/.local/bin/pio` | `pipx install platformio` |
| espressif32 | 7.1.2: Arduino-Kern 2.0.17 auf ESP-IDF v4.4.7, Toolchain xtensa-esp32s3 8.4.0 | Kopf von `platformio.ini` |
| native | 1.2.1 | Unity linkt nur mit `lib_archive = no` (Apple clang 21) |
| ACAN2517FD | 2.1.16 aus der Registry (`knoten_a/_b`); 2.1.16-labor.1 aus `lib_fd/` (`*_fd`) | exakt gepinnt |
| cantools | 43.0.2 in `.venv/` | eigener Python-Kontext, `make can-venv`; nur für `make can` und `make test` |
| node | für `web/test` (hier v24) | `node --test`, kein npm |

| Ziel (`make -C firmware …`) | Wirkung |
|---|---|
| `hilfe` (Vorgabe) | Ziele, Dashboard-Adressen, Bauvariante – baut nichts |
| `bauen ENV=…` | `pio run -e $(ENV)`; der Vorbau baut das Dashboard und die Bau-Kennung mit |
| `test` | `can-pruefen`, dann `pio test -e native`, dann `node --test web/test/*.test.js` – ohne Board |
| `dashboard` | nur `src/dashboard.html` aus `web/src` |
| `can` | Generat und `entwurf/signalkatalog.md` aus `src/can/lab_can.dbc`; schreibt nur bei echter Änderung |
| `can-pruefen` | `tools/can_dbc_check.py`, zehn Schritte |
| `can-venv` | `.venv/` aus `requirements-can.txt` – einmal, braucht Netz |
| `flashen ENV=… PORT=…` | spielt auf das Board – **nie automatisch** |
| `monitor ENV=… PORT=…` | serielle Ausgabe |
| `ports` | je `/dev/cu.usbmodem*` die USB-Seriennummer (= MAC) aus der IORegistry, ohne den Port zu öffnen |
| `zugang` | `src/zugang.h` aus der Vorlage, überschreibt nie |
| `clean` | `rm -rf .pio` |

`ENV` wirkt nur auf der Kommandozeile von make; eine Umgebungsvariable `ENV` der Shell ist absichtlich ohne Wirkung (`:=`).

## 4 Umgebungen und Schalter

`platformio.ini` baut aus Abschnitten auf:

| Abschnitt | erbt | setzt |
|---|---|---|
| `[warnungen]` | – | `-Wall -Wextra -Werror` und die Klassen, die die Flags des Kerns abschalten |
| `[basis]` | – | Board `seeed_xiao_esp32s3`, Arduino, `-std=gnu++17`, Warnungen nur für `src/`, `embed_files = src/dashboard.html`, `extra_scripts = pre:tools/pio_vorbau.py`, `test_ignore = *` |
| `env:solo` | basis | `-DSTUFE=1`; ohne alle Dateien, die ACAN2517FD einbinden |
| `[knoten]` | basis | `-DCAN_AKTIV=1`, `pierremolinaro/ACAN2517FD@2.1.16`; ohne Mitschnitt und Sende-Zug |
| `env:knoten_a`, `_b` | knoten | `-DSTUFE=2 -DKNOTEN_ID=1` bzw. `2` |
| `[knoten_fd]` | knoten | `lib_deps = symlink://lib_fd/ACAN2517FD`, alle Quellen |
| `env:knoten_a_fd`, `_b_fd` | knoten_fd | `-DSTUFE=3 -DKNOTEN_ID=1/2 -DCAN_FD=1` |
| `env:native` | – | Unity, nur die 17 hostfähigen Quellen (Liste in `build_src_filter`) |

| Schalter | Vorgabe | wirkt |
|---|---|---|
| `STUFE` | 1 | nur im JSON und im Heartbeat; steht in jeder Umgebung selbst, ein zweites `-D` wäre eine Neudefinition |
| `KNOTEN_ID` | 0 | Rolle, Kennungen, `HOSTNAME` `amr-knoten-a/-b`, `AP_SSID` `AMR-KNOTEN-A/-B` |
| `CAN_AKTIV` | 0 | `#if`-Haken in `app/anwendung.cpp`, `cli/seriell.cpp`, `main.cpp`, `net/http_api.cpp` |
| `CAN_FD` | 0 | „FD-fähig“: Einstellungen des Controllers, `d m z k`, Route, Mitschnitt und Zug |
| `CAN_START_FD` | = `CAN_FD` | Startformat; keine Umgebung setzt es |
| `CAN_START_SCHLEIFE` | 0 | Start in Schleife extern (bis Stufe 2a); keine Umgebung setzt es |

`src/konfig/knoten.h` prüft die Kombinationen mit `static_assert` (etwa: `CAN_FD` verlangt `CAN_AKTIV` und `STUFE` 3).
`hal/can_mcp2518fd.cpp:17` und `:20` brechen mit `#error` ab, wenn Build und Treiberfassung nicht zusammenpassen.

**Vorbau** `tools/pio_vorbau.py`, vor jedem Bau einer Board-Umgebung:
1. `src/dashboard.html` aus `web/src` bauen, nur bei geänderten Bytes;
2. `FLASH_GEBAUT_MB` aus `upload.flash_size` der Board-Definition;
3. `src/konfig/bau_kennung.h` (gitignoriert) mit der Bau-Kennung: Kurzhash, `+` bei nicht committeten Änderungen unter
   `firmware/`, Bauzeit MMTThhmm – 16 Zeichen.

**Zugangsdaten:** `src/net/wlan.cpp:19` bindet `src/zugang.h` über `__has_include` ein. Fehlt sie, bleibt das WLAN aus (seit 19.12.2026; vorher entstand ein offener Access Point). Einen Access Point gibt es
nur mit `AP_PASSWORT` (WPA2) oder ausdrücklich offen mit `AP_OFFEN_ERLAUBT`; der Platzhalter der Vorlage bricht den Bau ab.
Die Datei ist gitignoriert; `AP_PASSWORT` muss 8–63 Zeichen haben, sonst bricht der Bau ab.

## 5 Architektur

### 5.1 Schichten

| Ordner | Inhalt | hostfähig |
|---|---|---|
| `konfig/` | Parameter (`parameter.h`, alle Konstanten), Pins, Knotenrolle, Bau-Kennung, Vorlage `zugang` | außer `pins.h` |
| `hal/` | LEDC, Taster-GPIO mit ISR, Zeit, Hardware-Timer (`weckruf`), Adapter MCP2518FD, `CanFrame` | nur `can_frame.h` und die Header |
| `app/` | Zustand und Kanäle, Automaten Taster, LED, Kreuz, Flut, Stempel, Mischbetrieb; `task_anwendung`; CAN-Schritte des Ticks (`can_knoten`), Modus- und Formatwechsel (`can_wechsel`), Mitschnitt und Zug am Knoten (`can_zug`) | die Kerne ja, `anwendung`, `can_*` und `zustand.cpp` nein |
| `can/` | DBC und Generat, Wrapper `signale` (Kennungen, Schleife, Format, Packen), `zyklus` (Sendeplan), `betrieb` (CiTREC, Moduswechsel) | ja |
| `diag/` | Pegelprobe (`task_diag`), Laufzeit, Latenzverteilung, Mitschnitt, Sende-Zug | außer `pegelprobe.cpp` |
| `net/` | WLAN, HTTP-Routen, JSON-Schreiber, JSON v2 des Zustands, Server-Sent Events | `json`, `zustand_json` |
| `cli/`, `log/` | serielle Befehle; einzige Ausgabestelle für `Serial` nach dem Start | nein |

**Regel:** Abhängigkeiten nur nach unten. `app/` und `can/` binden kein `Arduino.h` ein; Zeit und Pegel kommen als Parameter. So
laufen die Kerne unverändert in `native` (Auftrag §5.3, §8).

### 5.2 Tasks

| Task | Core | Prio | Stack | Takt | macht |
|---|---|---|---|---|---|
| `task_anwendung` | 1 | 4 | 4096 | 1 ms, geweckt von Timer 0 der Gruppe 0 | Befehle, Taster, LED, Pegelprobe anfordern, alle CAN-Schritte, Snapshot; einziger Schreiber des Zustands, einziger Nutzer von SPI und LEDC |
| `task_diag` | 1 | 1 | 2048 | auf Auftrag | Pegelprobe an D0 (Busy-Wait erlaubt) |
| `task_http` | 0 | 2 | 8192 | Durchlauf, dann 1 ms Pause | WLAN, Webserver, SSE, serielle Befehle, Log-Ausgabe, Postfach Diagnose |
| `ACAN2517Handler` | ungepinnt | 16 | 1024 | – | von der Bibliothek angelegt, bleibt blockiert: der INT-Pin wird gepollt (Entwurf 2a §2.1) |

Werte aus `src/konfig/parameter.h:53–72`. Bis zum 2026-09-12 wartete `task_anwendung` mit `xTaskDelayUntil`; sie startete 500 µs
nach dem Systick von Core 0, und schon mehr als 500 µs Arbeit kosteten den Takt. Seitdem weckt der Hardware-Timer jede
Millisekunde, und die Frist ist die volle Millisekunde (Entwurf 2a §4.1, §4.2).

### 5.3 Kanäle

| Kanal | von → nach | Größe | Stelle |
|---|---|---|---|
| Befehls-Queue | `task_http` (CLI, HTTP), `task_diag` → `task_anwendung` | 16 | `befehl_zustellen()`, `app/zustand.cpp:38`; Quittung per Task-Notification |
| Snapshot | `task_anwendung` → alle | eine Kopie des `Zustand` | Spinlock `snapshot_sperre`, `app/zustand.cpp:17` |
| Log-Queue | `task_anwendung` → `task_http` | 16 Sätze | `log/log.cpp`; `task_anwendung` druckt nie selbst |
| Pegelauftrag, -ergebnis | `task_anwendung` ↔ `task_diag` | je 1 | `app/zustand.cpp:27–28` |
| Postfach Diagnose | `task_http` → `task_anwendung` | 1, überschreibend | Heap und HTTP-Maximum für `X_DIAGNOSE` (Entwurf 3 §5.2) |
| Mitschnitt, Zug | `task_anwendung` → `task_http` | Kopien unter Spinlock | `app/can_zug.h` |

**Regel „ein Schreiber“:** Nur `task_anwendung` schreibt den Zustand. Alle anderen lesen Kopien und schicken Befehle. Wer einen
Befehl zustellt, wartet auf die Quittung – 100 ms, bei der Pegelprobe 250 ms, bei Modus- und Formatwechsel 150 ms. Ohne Quittung
antwortet HTTP mit 503, die CLI mit einer Zeile `FEHLER`.

## 6 Der 1-ms-Tick in Knoten-Builds

`task_anwendung`, `src/app/anwendung.cpp:226–263`:

| # | Schritt | Stelle |
|---|---|---|
| 0 | auf den Weckruf warten, `laufzeit_tick()` | `anwendung.cpp:230–233` |
| 1 | **CAN empfangen:** im ersten Tick der Anlauf über Configuration; in FD-Builds zuerst die TEF leeren; `can_hal_empfangen()` bis 32 Rahmen; je Rahmen `signale_einordnen()` und `verarbeiten()` – Befehl anwenden und quittieren, Ping beantworten | `can_knoten_empfangen()`, `app/can_knoten.cpp:337`; TEF `:355`, Empfang `:358`, Einordnung `:377` |
| 2 | Befehle aus der Queue ausführen | `anwendung.cpp:238–241`, `befehl_ausfuehren()` `:74` |
| 3 | Taster; bei Druck `can_knoten_druck()` – Befehl an den Partner sofort | `taster_bearbeiten()` `anwendung.cpp:187`, `can_knoten.cpp:417` |
| 4 | Blinktest, LED ausgeben, Pegelprobe | `anwendung.cpp:243–245` |
| 5 | **CAN verwalten:** Modus- oder Formatwechsel; sonst Mischbetrieb, Partner, Änderungen melden, Zug, Zyklussender (Rang 3 und 4 samt Diagnose), Flut (Rang 5); Stempel und Laufzeit des Ticks | `can_knoten_verwalten()`, `can_knoten.cpp:431` |
| 6 | Tastgrad zurücklesen, Arbeitszeit messen, Snapshot schreiben, dann erst die gemerkten Quittungen an `task_http` | `anwendung.cpp:253–261` |

In `solo` fehlen die Schritte 1 und 5, und ein Druck schaltet die eigene LED.

**Sende-Rangfolge** (Entwurf 2a §4.3, Kopf von `src/can/zyklus.h`):

| Rang | was | wann |
|---|---|---|
| 1 | Quittung, Pong | sofort, im Tick ihres Empfangs |
| 2 | Befehl bei Druck | sofort, im Tick des Drucks |
| 3 | Raster: Heartbeat, Ping, zyklische Wiederholungen, `X_DIAGNOSE` (nur im Format FD), das Lesen von CiTREC/OPMOD | im nächsten ruhigen Tick |
| 4 | Änderung: Taster, LED-Status, Fehler | frühestens im Tick nach dem Auslöser, im nächsten ruhigen Tick |
| 5 | Flut | was vom Deckel bleibt |

- **Ruhig** ist ein Tick, der bis Schritt 5 nichts gelesen und nichts gesendet hat. Nach `ZYKLUS_WEICHEN_MAX_MS` = 4 ms Weichen gehen
  Rang 3 und 4 auch in einem unruhigen Tick; mit vollem Deckel einen Tick später. Keine Sendung wartet so länger als 5 ms
  [gemessen am Host, Entwurf 2b §16.1].
- **Deckel:** `CAN_TX_JE_TICK` = 2 Sendungen je Tick über Rang 3 bis 5; Rang 1 und 2 gehen darüber hinaus.
- **Zeitbudget:** Ein Rahmen über SPI kostet rund 150 µs [abgeleitet, Entwurf 2a §4]. Gemessen arbeiteten Empfangsticks mit 2 bis 3
  Rahmen bis über 1000 µs (`T-L09a.md` H6); im Format FD kommen das Leeren der TEF und die 64-Byte-Diagnose dazu, die längste
  Arbeit lag in T-L12 §3 bei 1036 bzw. 1089 µs [gemessen, `T-L12.md` 3.3, B10]. **Die Reserve im Format FD ist klein.**

## 7 CAN-Stack

```text
src/can/lab_can.dbc ──cantools──▶ src/can/generiert/lab_can.{h,c}      (versioniert, nie von Hand)
        │                                   │
        └──tools/can_signalkatalog.py──▶ docs/entwurf/signalkatalog.md
                                            ▼
can/signale      Kennung → Art, Schleifen-Abbildung, Format prüfen, Packen/Entpacken
can/zyklus       Sendeplan: Raster, Änderung, Rang, Deckel
can/betrieb      CiTREC, CAN-Zustand, Automat für Modus (x) und Format (d)
app/can_knoten   die CAN-Schritte des Ticks, verbindet Kerne und Adapter
hal/can_mcp2518fd  Adapter: CanFrame ↔ CANFDMessage, INT gepollt, Stempel, TEF, Zug
ACAN2517FD 2.1.16 (knoten_a/_b)  bzw.  lib_fd/ACAN2517FD 2.1.16-labor.1 (*_fd)
```

**Signalkatalog:** 18 Nachrichten, je Knoten neun; Kennungen 0x080–0x083 Ping/Pong, 0x100–0x103 und 0x110–0x113 LED-Befehl, Taster,
LED-Status, Quittung, 0x120/0x121 Heartbeat, 0x130/0x131 Fehler, 0x140/0x141 `X_DIAGNOSE` (64 Byte, nur im Format FD). Der Sende-Zug
nutzt 0x7AA/0x7AB außerhalb des Katalogs. Einzelheiten: `entwurf/signalkatalog.md`.

**Schleife:** In Schleife extern und intern bildet `can/signale` jede eigene Kennung auf die gleichartige des Partners ab
(0x100 → 0x110 usw.); der Adapter liefert rohe Rahmen. So läuft die ganze Kreuzlogik mit einem Board (Entwurf 2a §6.1).

**Controller** (Quarz 40 MHz, SPI 16 MHz nach der Initialisierung):

| | `knoten_a/_b` | `*_fd` |
|---|---|---|
| Bitrate | 500 kbit/s Classic | 1 Mbit/s nominal, 5 Mbit/s Daten (`x5`); Classic 1 Mbit/s |
| Bitzeit | – | nominal 40 TQ, Abtastpunkt 80 %, SJW 8; Daten 8 TQ, 87,5 %, SJW 1; TDCO 6 [gemessen, Kopf, `T-L12.md` 1.1] |
| FIFOs | TX 16, RX 32, je 8 Byte | TX 8, TEF 8, RX 18 mit Stempel, je 64 Byte: 2040 von 2048 Byte RAM |
| Format | Classic | OPMOD 0 (FD) oder 6 (Classic), gewechselt über Configuration; `begin()` nur einmal |
| Zeitstempel | – | Time Base Counter 1 µs (Teiler 40): RX im Objekt, TX in der TEF samt SEQ |

**Laborfassung des Treibers** (`lib_fd/ACAN2517FD/LABOR.md`): P1–P9, jede Stelle mit `LABOR-PATCH` markiert. Kern: TSCON mit TBC, RXTSEN,
TEF mit Stempel und SEQ, `receiveTEF()` ohne FIFOCI (Erratum DS80000789E Nr. 6), `tryToSendBurst()` – n Objekte nur mit UINC, dann
einmal TXREQ. Ohne die neuen Einstellungen verhält sich die Kopie wie 2.1.16. Nicht nach `lib/` legen: den Ordner durchsucht
PlatformIO für jede Umgebung.

**Weg eines Befehls vom Controller zur LED** (`X_LED_BEFEHL` auf B):
1. `can_hal_empfangen()` (`hal/can_mcp2518fd.cpp:141`): ohne INT und ohne Rest sofort zurück; sonst `receive()`, `CANFDMessage` →
   `CanFrame`, in FD-Builds den RX-Stempel ablegen.
2. `signale_einordnen()` (`can/signale.cpp:247`): Kennung suchen, eigen/fremd je nach Schleife, Format und Länge prüfen, entpacken →
   `Einordnung::partner`.
3. `verarbeiten()` (`app/can_knoten.cpp:163`) → `kreuz_befehl_neu()` (`app/kreuz.cpp:24`) verwirft bekannte Zähler.
4. `led_schalten(…, Quelle::can, …)` (`app/led_automat.cpp:41`) → `anwendung_led_ausgeben()` (`app/anwendung.cpp:37`) → `ledcWrite`.
5. Quittung über `senden()` (`app/can_knoten.cpp:135`) → `can_hal_senden()` (`hal/can_mcp2518fd.cpp:184`), dazu Stempel und Log-Satz
   `led_can`.

## 8 Automaten

| Automat | Datei | Kern | Entwurf |
|---|---|---|---|
| Taster | `app/taster` | zeitbasierte Entprellung 20 ms, Rohflanken aus der ISR, Ringpuffer 16 | architektur §6.1 |
| LED | `app/led_automat` | Soll, Quelle, Tastgrad (aktiv LOW → Komplement), Blinktest, Abbruch stellt den Vorzustand her | architektur §6.2 |
| Kreuz | `app/kreuz` | „Zustand statt Ereignis“: Befehl mit Soll und Zähler, angewandt nur bei neuem Zähler; L1 = (RTT − intern)/2 + intern | 2a §5.1–5.2 |
| Partner | `app/kreuz` | unbekannt → lebt → abwesend nach 500 ms ohne Heartbeat; `verpasst` aus dem Alive; Laufzeit rückwärts = Neustart | 2a §5.3 |
| CAN-Zustand | `can/betrieb` | aus CiTREC: normal, eingeschränkt, Bus-Off; alle 100 ms als Slot | 2a §5.5 |
| Modus- und Formatwechsel | `can/betrieb`, `app/can_wechsel` | über Configuration mit Zeitlimit je Phase 50 ms; setzt Partner, Latenz und Zähler zurück; Anlauf im ersten Tick | 2a §5.4, 3 §7, 2b §16.2 |
| Mischbetrieb | `app/mischbetrieb` | nur im Format FD: Rahmen einer Partner-Kennung als Classic oder Heartbeat mit anderem `fd` → Beginn; 500 ms ohne → Ende | 3 §8 |
| Flut | `app/flut` | 500 Heartbeats/s für 60 s mit Flag `flut`; die Bilanz zieht der Empfänger | 2a §5.6, 2b §5 |
| Stempel | `app/stempel` | Lage von Druck, Empfang, `ledcWrite`, Quittung im Tick | 2a §4.1, 2b §6 |

## 9 Dashboard und JSON v2

- **Quellen:** `web/src/index.html`, drei CSS, elf JS-Module; die Reihenfolge steht in `web/manifest.txt`. Jedes Modul ist eine IIFE und
  registriert sich in `window.Dash`; `format.js` und `modell.js` laufen auch unter `node --test`.
- **Bau:** `tools/dashboard_bauen.py` → `src/dashboard.html` (versioniert, nie von Hand) → als Rohbytes in die Firmware
  (`board_build.embed_files`). Eine `.css` oder `.js`, die nicht im Manifest steht, bricht den Bau ab.
- **JSON** (`net/zustand_json.cpp`, Schema `v` = 2): `knoten`, LED und PWM, `pegel`, `taster`, Board und WLAN, `tasks`, `http`, `can`,
  `partner`, `latenz`, `konst`. Stufe 3 hat nur Felder ergänzt (Entwurf 3 §10). Puffer `JSON_PUFFER_BYTE` = 6144, der ungünstigste Fall braucht
  5550 Byte [gemessen 2026-09-16, `test_zustand_json`].
- **Routen:** `GET /`, `/api/zustand`, `/api/live` (SSE, bis 4 Verbindungen); `POST /api/led`, `/api/blinken`, `/api/hell`, `/api/pwm`,
  `/api/pegel`, in FD-Builds `/api/can_format`. Eingerichtet in `http_einrichten()`, `net/http_api.cpp:351`.
- **Karten 05 und 06** zeigt die Seite nur, wenn `can.aktiv` wahr ist; bei anderem `v` zeigt sie einen Hinweis statt Werten.

## 10 Tests

| Ebene | Umfang | Aufruf |
|---|---|---|
| `can_dbc_check` | zehn Schritte: strict laden, Kennungen, DLC, Signale, Attribute, Symmetrie A/B, Roundtrip, Wertetabellen, Generat diff-frei, Buslast | `make can-pruefen` |
| Unity (`native`) | 18 Suiten, 138 Fälle: Taster, LED, JSON, JSON v2, Laufzeit, CAN-Signale, CAN FD, Zyklus, Betrieb, Kreuz, Latenz, Knotensignale, Flut, Stempel, Mischbetrieb, Mitschnitt, Sende-Zug, zwei Knoten | `pio test -e native` bzw. `-f test_zyklus` für eine Suite |
| node | 19 Fälle: Zahlformate, Schema, Neustart, Historie, Änderungsflags, Sichtbarkeit der Karten | `node --test "web/test/*.test.js"` |
| Board | Protokolle T-L07 bis T-L12 | von Hand, mit Mitschrift |

- **`test/gemeinsam/knoten_sim.h`** simuliert Zyklussender eines oder zweier Knoten; `test_zwei_knoten` koppelt zwei davon und prüft
  Wartezeiten und Rahmen je Tick bei jedem Versatz.
- **Gegenprobe:** Ein neuer Test wird einmal rot gemacht, indem man die geprüfte Regel verletzt (etwa Stopfgrenze 6 statt 5 →
  `test_sendezug` rot), dann per `cmp` zurückgenommen (Entwurf 3 §19).
- **Classic-Builds unverändert halten:** Nach Änderungen, die nur FD betreffen, `knoten_a/_b` auf gleiche Sektionsgrößen und gleiches
  Disassemblat prüfen – bis auf die Bau-Kennung (Entwurf 3 §18.10).

## 11 Rezepte

**Neue CAN-Nachricht**
1. In `src/can/lab_can.dbc` eintragen, für A und B spiegelbildlich, mit Sender, Zyklus und Versatz.
2. `make can` erzeugt Generat und Katalog neu; `make can-pruefen` muss 10 von 10 bleiben – Symmetrie, Roundtrip und Buslast prüft es mit.
3. In `can/signale` Art, Kennungstabelle, Packen und Entpacken ergänzen, die Schleifen-Abbildung mit.
4. Zyklisch? Einen Slot in `can/zyklus` mit Rang; einmalig? Aufruf in `app/can_knoten`.
5. Tests in `test_can_signale` und, wenn der Plan sich ändert, `test_zyklus` und `test_zwei_knoten`.

**Neuer serieller Befehl**
1. Zeichen annehmen: allgemein in `cli_bearbeiten()` (`cli/seriell.cpp:216`), nur CAN in `cli_can_bearbeiten()`
   (`cli/seriell_can.cpp:313`), nur FD in `cli_zug_bearbeiten()` (`cli/seriell_zug.cpp:230`); die Hilfezeile daneben.
2. Ändert er den Zustand: neuer Wert in `BefehlTyp` (`app/zustand.h:146`), zustellen mit `befehl_zustellen()`; `task_http` wartet auf
   die Quittung.
3. Ausführen in `befehl_ausfuehren()` (`app/anwendung.cpp:74`); CAN-Befehle weiter an `can_knoten_befehl()`
   (`app/can_knoten.cpp:390`). Rückgabe true quittiert sofort, false später über `can_knoten_verwalten()` – so läuft `d`
   (`can_wechsel_befehl()`, `app/can_wechsel.cpp:16`).
4. Ausgabe aus der Anwendung nur als Log-Satz: `LogTyp` (`app/zustand.h:175`) und `satz_ausgeben()` (`log/log.cpp:17`).
5. Soll er auch über HTTP gehen: Route in `http_einrichten()` und Test in `test_zustand_json`/`web/test`, falls das JSON wächst.

**Neues JSON-Feld mit Anzeige**
1. `net/zustand_json.cpp`, Schema bleibt `v` = 2, solange nur Felder dazukommen.
2. `test_zustand_json`: ungünstigster Fall muss unter 6144 Byte bleiben.
3. Karte in `web/src/js/karten/…`, Test in `web/test/`, dann `make dashboard` oder `make bauen`.

**Neuer Messdurchgang**
- Vorlage unter `docs/messungen/` im Stil der vorhandenen: Schritt, erwartet (mit Herkunft), gemessen, Urteil; Urteil und Befunde am
  Ende. Firmware-Commit und Bau-Kennung in den Kopf. „gemessen“ trägt nur ein, was am Board abgelesen ist.

## 12 Regeln und Fallen

**Kodierregeln** (Auftrag §8):
- C++17, `-Werror` für `src/` und die Tests; keine Warnung per `#pragma` unterdrücken.
- Kein `new`, `malloc` oder `String` in `app/ can/ hal/ diag/`; feste Puffer, Größen als `constexpr` mit Einheit im Namen.
- Jede Headerdatei beginnt mit Zweck, Besitzer-Task, Schnittstelle, Zeitverhalten und Quellen.
- Zeitvergleiche wrap-sicher: `(int32_t)(jetzt - faellig) >= 0`.
- Eigene Dateien höchstens 500 Zeilen (LNFA-10), ausgenommen Generat und `lib_fd/`. `app/can_knoten.cpp` hat 478.
- Kommentare im Quelltext ASCII ohne Umlaute, Markdown mit Umlauten.

**Fallen:**
- **Generierte Dateien** – `src/can/generiert/*`, `src/dashboard.html`, `entwurf/signalkatalog.md`, `src/konfig/bau_kennung.h` – nie von
  Hand ändern.
- **Dateien nur für FD-Builds** gehören in die `build_src_filter` von `solo` und `[knoten]`. Sonst behält der Linker in `knoten_a/_b`
  40 Byte `.eh_frame`, obwohl der Code wegfällt [gemessen, Entwurf 3 §19].
- **`embed_files`, nicht `embed_txtfiles`:** letzteres hängt beim Bau ein Nullbyte an die versionierte Seite an (Kommentar in
  `platformio.ini`).
- **Flashen nur auf ausdrückliche Anweisung** und erst nach `make ports`: Ports wechseln mit dem Steckplatz. A und B einzeln flashen.
- **Das Öffnen des Ports kann das Board neu starten.** Zähler nach einem Lauf nachzulesen geht dann nicht; die Protokolle setzen `t`
  deshalb an feste Stellen, jeweils zweimal (`T-L07.md` G2).
- **USB verliert Bytes**, auch 64-Byte-Blöcke (`T-L08a.md` B1). Maßgeblich sind die Zähler der Firmware, nicht gezählte Zeilen.
- **zsh teilt `$var` nicht in Wörter:** Flag-Listen oder „ENV PORT“-Paare nicht über eine Variable schleifen; Flashes einzeln aufrufen
  und den Erfolg am Exit-Code prüfen.
- **Kennzeichnung:** Jede Zahl in README, Entwurf oder Protokoll trägt ihre Herkunft; „nicht gemessen“ ist ein gültiger Eintrag.

## 13 Offene Befunde

Alle außerhalb der Gates; ob und wie sie behoben werden, entscheidet Jan.

| Befund | Protokoll | Kern |
|---|---|---|
| Bus-Off ohne Rückkehr | `T-L11.md` B1 | Der MCP2518FD bleibt in OPMOD 4; `can/betrieb` erkennt Bus-Off, holt den Controller aber nicht zurück. Eine Rückkehr fordert der Auftrag nicht |
| Wiederverbinden | `T-L11.md` B2, `T-L08.md` V6 | Nach einer Unterbrechung liest B einen Stoß alter Rahmen: `kreuz_heartbeat` wertet eine kleinere Laufzeit als Neustart, setzt `quittiert` zurück, ein Befehl wirkt doppelt |
| Stau bei Rückkehr des Partners | `T-L12.md` B6, B9, B11 | Aus Schleife oder Mischbetrieb zurück: TEF-Überlauf beim Partner, ein Tick mit bis zu 15 Rahmen und `verfehlt`, `verpasst 254`, RTT bis 109 ms |
| Takt im Format FD | `T-L12.md` B8, B10 | längste Arbeit 1036/1089 µs, B `verfehlt 1` in 10 min; Vorschlag im Protokoll: TEF seltener leeren |
| Doppelflut | `T-L10.md` B3 | Flut beider Knoten zugleich: B verfehlt einen Tick |
| Bitzeit auf dem Bus | `T-L12.md` B1 | je Rahmen +0,14–0,29 µs gegen die Bitzahl, vermutlich ACK-Nachsynchronisation; Datenblatt ATA6561 und ISO 11898-1 nicht nachgeschlagen |
| Heap-Niedrigmarke | `T-L12.md` B7 | −20 kB beim Laden der Dashboards, danach stabil |
| Oszilloskop | `T-L12.md` 6.10 | Bitbreite am Bus – verschoben |
| Stufe 2a | `T-L08a.md` 7, `T-L09a.md` 8, `T-L10a.md` 7 | Durchgänge auf `38e5e41` mit Sendedeckel als Vorlagen, nie gemessen; G-L2a offen |
| LNFA-02 | `T-L09.md` §5 | Zeit vom Druck bis zum Leuchten mit dem Oszilloskop – ausgelassen |

Kleinigkeiten im Bestand: Der Kommentar im `Makefile` nennt `main.cpp` als Ort des `__has_include` für `zugang.h`, tatsächlich steht er
in `src/net/wlan.cpp:19`. `KNOTEN_CAN` in `src/konfig/knoten.h` wird nirgends benutzt.
