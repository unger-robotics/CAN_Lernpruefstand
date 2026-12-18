# Entwurf – Plus-Chip besser ausnutzen

Stand 2026-09-13 · **freigegeben 2026-09-13 (P0), Umfang P0 und P1**; §2.3 und §3.1 nach der Messung, §3.2–3.4 weiter
P4 · nichts davon ist gebaut oder geflasht. Anlass: Vergleich der Firmware mit dem Hardware-Bericht des Boards
`E0:72:A1:D8:63:F8` (XIAO ESP32S3 Plus).

Kennzeichnung wie in der README: `[gemessen]`, `[erwartet]`, `[abgeleitet]`, dazu `[Einschätzung]`. Budgets und
Grenzen ohne Kennzeichnung sind Vorgaben dieses Entwurfs.

Belege:
- **Bericht:** `~/Downloads/xiao_seeed_esp32s3_test/xiao_esp32s3_pro.md`, ausgelesen 2026-09-13 20:35 mit dem
  XIAO-Testprogramm, nicht mit dieser Firmware. Seine Zahlen beschreiben den Chip, nicht die Laufzeiten von `solo`.
- **Arduino-Kern:** relativ zu `~/.platformio/packages/framework-arduinoespressif32/` (2.0.17); sdkconfig heißt hier
  `tools/sdk/esp32s3/qio_opi/include/sdkconfig.h`.
- **Board-JSON:** `~/.platformio/platforms/espressif32/boards/seeed_xiao_esp32s3.json`.

---

## 1 Ergebnis in Kürze

Die Firmware nutzt den Chip für ihr Ziel, den 1-ms-Takt, schon so, wie der Bericht es nahelegt. Eine Stelle weicht ab:
`arduino_events` läuft auf Core 1 (§2, offene Frage 6 der Architektur). Alles Weitere ist Absicherung oder Reserve (§3).

| Bericht [gemessen 2026-09-13] | Firmware | Urteil |
|---|---|---|
| Periodendauer bei 1 ms, max. Abweichung: Hardware-Timer-ISR 0 µs, `esp_timer` 13 µs, `vTaskDelay(1)` 147 µs | Weckruf per Timer-ISR mit `ESP_INTR_FLAG_IRAM` auf Core 1 (`src/hal/weckruf.cpp:40`, `stufe-2a.md` §4.2) | passt |
| Hinweis „WLAN/BLE laufen auf Kern 0“ | `task_anwendung` Core 1 Prio 4, `task_http` Core 0 (`src/konfig/parameter.h:58–66`); WLAN-Treiber, lwIP, mDNS und BT auf Core 0 (sdkconfig `CONFIG_ESP32_WIFI_TASK_PINNED_TO_CORE_0`, `CONFIG_LWIP_TCPIP_TASK_AFFINITY_CPU0`, `CONFIG_MDNS_TASK_AFFINITY_CPU0`, `CONFIG_BT_CTRL_PINNED_TO_CORE_0`) | passt, bis auf `arduino_events` (§2) |
| `float` 2,87 Mio. Iter./s, `double` 0,23 Mio. Iter./s (Faktor 12,7) | CAN nur über `_pack`/`_unpack` mit Ganzzahlen, erzeugt mit `--no-floating-point-numbers` (`tools/dbc_generieren.sh:46`); `double` nur in der Pegelprobe (`src/diag/pegelprobe.cpp:56–57`, Prio 1) | passt |
| `memcpy` intern 363,1 MiB/s, PSRAM 21,4 MiB/s | JSON- und SSE-Puffer statisch (`src/net/http_api.cpp:38`, `src/net/sse.cpp:19`); kein Heap nach `setup()` (LNFA-08) | passt |
| Flash 16 MB, Puya `0x852018` | gebaut für 8 MB (README Zeilen 704–708); Bootloader- und App-Header im Flash-Abbild melden `8MB` [gemessen 2026-09-13] | Reserve (§3.2) |
| PSRAM 8 MB, Octal, 80 MHz | von der Firmware nicht benutzt | Reserve (§3.3) |
| Plus-Pads D11–D19 | Firmware nutzt D0–D3 und D8–D10 (`src/konfig/pins.h:24–35`) | Reserve (§3.4) |
| ESP32-S3R8: Umgebungstemperatur nur −40…65 °C (eFuse-Hinweis) | Laboraufbau | Randbedingung, keine Änderung |

## 2 Punkt 1 – `arduino_events` von Core 1 nach Core 0

### 2.1 Ausgangslage

- Das Board-JSON setzt `-DARDUINO_EVENT_RUNNING_CORE=1`. `libraries/WiFi/src/WiFiGeneric.cpp:578` legt damit
  `arduino_events` auf Core 1 an, mit Priorität `ESP_TASKD_EVENT_PRIO - 1`.
  - `ESP_TASKD_EVENT_PRIO` ist `configMAX_PRIORITIES - 5` (`tools/sdk/esp32s3/include/esp_system/include/esp_task.h:54`).
  - `configMAX_PRIORITIES` ist 25 (`tools/sdk/esp32s3/include/freertos/include/esp_additions/freertos/FreeRTOSConfig.h:81`).
  - Die Task läuft also mit Priorität 19 [abgeleitet], `task_anwendung` mit 4.
- Läuft `arduino_events`, fordert die Weckruf-ISR keinen Wechsel an; der Tick beginnt erst, wenn die Task blockiert
  (`stufe-2a.md` §4.2, Grenzen).
- Der Define kommt in Kern und Bibliotheken nur an dieser einen Stelle vor [gemessen 2026-09-13, grep über `cores/`
  und `libraries/`]. Die Umstellung betrifft also nur diese Task.
- Die Architektur führt das als offene Frage 6 mit der Regel „erst messen“ (`architektur.md` §3 und Zeilen 436–438).
- Gezielt gemessen ist es noch nicht. T-L07 §6 vermerkt zwischen Live-Verbindung und `t` „keine Trennung, kein
  Gerätewechsel“. Auch im Fenster der unerklärten Mehrarbeit aus T-L09a H6 standen keine WLAN-Ereignisse
  (`stufe-2a.md` Zeilen 504–506).

### 2.2 Messung vorher (HP P1, Jan)

Firmware `solo` aus `38e5e41`, wie derzeit geflasht – kein neuer Flash. Vorlage als neuer Abschnitt 8 in `T-L07.md`.
Für `knoten_a` gilt derselbe Ablauf als Abschnitt 9 in `T-L09a.md` (Abschnitt 8 ist dort der Sendedeckel) oder als
Abschnitt 8 in `T-L10a.md`, sobald `knoten_a` geflasht ist.

| # | Schritt | erwartet |
|---|---|---|
| 8.0 | USB-Seriennummer vergleichen, dann `s` | `E0:72:A1:D8:63:F8`; Kopf wie T-L07 7 |
| 8.1 | Reset über RTS, Handy im Access Point `AMR-ESP32S3`, Live-Verbindung abwarten; `t` zweimal (T-L07 G2) | wie T-L07 7 |
| 8.2 | 5 min ohne Wechsel, dann `t` zweimal | Referenz: `Takt` Abweichung letzte Sekunde und seit Start, `verfehlt`; `Frueh` eigen/fremd, `ohne Warten`, `Zeitlimit`; `Zuletzt … laengste Arbeit` |
| 8.3 | 20 Verbindungswechsel: WLAN am Handy aus, 15 s warten, an, Live-Verbindung abwarten (kommt sie nach 10 s nicht: Seite neu laden), 15 s warten. Der Mitschreiber sendet 8 s nach jeder Live-Verbindung `t` zweimal, am Ende `s` | LNFA-06: Abweichung letzte Sekunde ≤ 200 µs, seit Start ≤ 1000 µs; `verfehlt 0` |

**Was ein Wechsel auslöst** [Fakt, `libraries/WiFi/src/WiFiGeneric.cpp`, nachgelesen 2026-09-13]:
- `WIFI_EVENT_AP_STACONNECTED`, `WIFI_EVENT_AP_STADISCONNECTED` und `IP_EVENT_AP_STAIPASSIGNED` (`:405–424`) gehen über
  `postArduinoEvent` (`:315–331`, `malloc` und Queue) an `arduino_events` (`:302–313`).
- `_eventCallback` setzt dafür nur Statusbits; bei der Abmeldung fragt es zusätzlich `esp_wifi_ap_get_sta_list` ab
  (`:1115–1121`).
- Eigene Rückrufe gibt es nicht: kein `onEvent` in `src/`, in `libraries/ESPmDNS/src/ESPmDNS.cpp:68` auskommentiert.
- Je Ereignis arbeitet `arduino_events` also wenig [abgeleitet]. Ob es für den Tick wenig genug ist, zeigt erst die Messung.

**Zuordnung:**
- Die Firmware stempelt jeden Wechsel selbst: `WLAN Access Point: n Geraet(e) verbunden` (`src/net/wlan.cpp:186–193`,
  einmal je Sekunde geprüft), `HTTP Live-Verbindung von …` und `HTTP Live-Verbindung getrennt` (`src/net/sse.cpp:73`, `:102`).
- „seit Start“ ist ein Maximum, ein `t` am Ende ordnet also nichts zu. In T-L07 §7 stieg der Wert von 13 µs (7.1) auf 88 µs
  (7.7); wann, ist offen [gemessen]. Deshalb `t` nach jedem Wechsel.
- Dass das trägt, zeigten T-L07 N2 und N3 auf `eec81af`, noch mit `xTaskDelayUntil`: Zwischen `t` bei 673,2 s (23 µs) und
  683,3 s (52 µs) kam das Handy zurück, Live-Verbindung ab 679,4 s [gemessen]. `t` selbst verschiebt nichts: in 7.8 alle 10 s
  über 100 s, der Wert blieb bei 88 µs [gemessen].
- Eine Verdrängung mitten in der Arbeit eines Ticks verlängert `Zuletzt … laengste Arbeit … bei … s`.
- Die Live-Verbindung kommt nicht sicher von selbst zurück: Nach der Abmeldung bei 890 s (1 s lang) steht bis zum Neuladen
  der Seite bei 2118 s keine Zeile `Live-Verbindung` im Mitschrieb von T-L07 §7 [gemessen].

**Entscheidungsregel** (Schwelle 100 µs bestätigt, Entscheidung Jan 2026-09-13): Liegt die Abweichung seit Start nach 8.3
um mehr als 100 µs über der nach 8.2, oder steigt `verfehlt` oder eine der Zahlen der Zeile `Frueh` (eigen, fremd), folgt
§2.3. Sonst schließt die Messung Frage 6 als „kein Einfluss gemessen“; die Umstellung bleibt dann eine Vorbeugung, über die
Jan entscheidet.

Warum beide Zahlen der Zeile `Frueh` [abgeleitet aus `src/diag/laufzeit.cpp:43–54`, `src/konfig/parameter.h:54–55`]: Beginnt
ein Tick um d zu spät, zeigt sich d bis 100 µs nur in der Abweichung. Darüber zählt er als `verfehlt`, und der nächste
Abstand, 1000 µs − d, als `Frueh eigen`, weil er den Rückstand aufholt. `fremd` bleibt dabei 0.

### 2.3 Änderung (HP P2, Claude baut, flasht nicht)

`platformio.ini`, Abschnitt `[basis]`:

```ini
build_unflags = -std=gnu++11 -DARDUINO_EVENT_RUNNING_CORE=1
build_flags   = -std=gnu++17 -DARDUINO_EVENT_RUNNING_CORE=0
```

Darüber ein ASCII-Kommentar mit Verweis auf Frage 6 und `WiFiGeneric.cpp:578`. `[env:solo]` und `[knoten]` erben beide
Zeilen über `extends = basis`; `[env:native]` hat eine eigene Sektion und bleibt unberührt.

**Vorab belegt** [gemessen 2026-09-13, Wegwerfprojekt mit demselben Board-JSON und `-Wall -Wextra -Werror` für `src/`]:
- `pio run -v` übersetzt `WiFiGeneric.cpp` und beide `main.cpp` (Sketch und Kern) nur mit `-DARDUINO_EVENT_RUNNING_CORE=0`.
- Keine Meldung „redefined“, Ergebnis `SUCCESS`.
- Im Projekt selbst, also mit Vorbau und `embed_files`, ist das noch nicht gebaut.

Prüfung nach dem Bau:
- `make bauen ENV=solo` und `make bauen ENV=knoten_a` ohne Warnung (LNFA-09).
- `pio run -e solo -v` zeigt für `WiFiGeneric.cpp` nur `=0`. Die Firmware selbst zeigt die Kernzuordnung nicht an; der
  Bau-Log ist der Beleg.
- `make test` wie bisher grün; Flash- und RAM-Größe beider Umgebungen notieren [gemessen, PlatformIO].

### 2.4 Messung nachher (HP P3, Jan flasht)

Derselbe Durchgang wie §2.2 auf dem neuen Bau. Erwartet: Nach 8.3 steht dieselbe Abweichung wie nach 8.2 [erwartet].

### 2.5 Mitzuziehen

| Datei | Änderung |
|---|---|
| `platformio.ini` | §2.3 |
| `docs/entwurf/architektur.md` §3 | Punkt „`arduino_events` auf **Core 1**“ als Nachtrag auf Core 0 umstellen; offene Frage 6 durchstreichen, mit Verweis auf T-L07 8 |
| `docs/entwurf/stufe-2a.md` §4.2 | Grenze „Höhere Priorität auf Core 1“ (Zeilen 353–354) und Kandidatenliste (Zeilen 504–506) mit Nachtrag, nicht löschen (Auftrag §0.6) |
| `README.md`, „Knoten und Umgebungen“ (Zeilen 141–142) | Bau-Commit, Größen, Flash-Stand |
| `docs/messungen/T-L07.md` Abschnitt 8, `T-L09a.md` Abschnitt 9 | als Vorlage, dann gemessen; T-L07 8 liegt seit 2026-09-13 als Vorlage vor |
| Commit | ein Thema, etwa `ESP32S3: arduino_events auf Core 0 (offene Frage 6)` |

## 3 Was außer Punkt 1 ansteht

| Nr. | Änderung | nötig? | Dateien |
|---|---|---|---|
| 3.1 | D0 gegen einen stehen gebliebenen RTC-IO-Mux absichern | empfohlen, spätestens vor Stufe 2b | `src/hal/led_pwm.cpp` |
| 3.2 | 16 MB Flash nutzen | derzeit nicht | `platformio.ini`, `Makefile`, `README.md` |
| 3.3 | PSRAM als Messaufzeichnung | optional | neues Modul, HTTP-API, Dashboard, Tests, README |
| 3.4 | Takt-Marke auf einem Plus-Pad | optional, nur Plus | `src/konfig/pins.h`, `src/app/anwendung.cpp`, `platformio.ini`, README |
| 3.5 | USB-Interrupt (`HWCDC`) auf Core 1 | nur messen | – |

### 3.1 D0 gegen einen stehen gebliebenen RTC-IO-Mux absichern

**Befund** [gemessen 2026-09-13, dieses Board]:
- Nach dem ADC-Test des XIAO-Testprogramms und dem Zurückspielen von `solo` meldete die Pegelprobe
  `D0 LED Soll aus 0 % Pad LOW 100.0 % von 17677 Proben ABWEICHUNG -- zieht aussen etwas an D0?`.
- In den RTC-IO-Registern (`esptool dump_mem 0x60008400 0x100`) stand `MUX_SEL` (Bit 19 in `RTC_IO_TOUCH_PADn_REG`) an
  GPIO1 und GPIO3–13 auf 1, an GPIO2 (D1) auf 0.
- Nach Stromtrennen standen alle auf 0, und D0 meldete wieder `ok`. Der Mux liegt in der RTC-Domäne und übersteht den
  Reset über USB (`rst:0x15`) [abgeleitet].

**Warum nur D0:** `led_pwm_starten()` (`src/hal/led_pwm.cpp:13–19`) meldet D0 mit `ledcSetup`, `ledcAttachPin` und
`PIN_INPUT_ENABLE` an – bewusst ohne `pinMode()` (Kommentar Zeilen 9–12). Die anderen Pins laufen über `pinMode()` und
damit über `gpio_config()`, das den Mux zurücksetzt:
- D1: `src/hal/taster_gpio.cpp:19, 22` – am Board belegt, GPIO2 stand auf 0 [gemessen].
- D2 `src/hal/can_mcp2518fd.cpp:27`, D3 `ACAN2517FD.h:233/245`, D8–D10 `cores/esp32/esp32-hal-spi.c:194, 232, 270`
  [abgeleitet, in `knoten_a` nicht gemessen].

**Auslöser in der Praxis** [Einschätzung]: Das Sense- und das Standard-Board tragen noch eine Fassung des
Testprogramms, die beim Start alle Analog-Pins misst und den Mux stehen lässt. Wird eines davon Knoten B und nur mit
`make flashen` bespielt, bleibt die LED an D0 dunkel, bis das Board stromlos war. Das Testprogramm gibt die Pins seit
2026-09-13 frei; Boards mit älterem Stand betrifft das nicht.

**Änderung** in `led_pwm_starten()`, vor `ledcAttachPin()`:

```cpp
#include <driver/rtc_io.h>

    /* Ein ADC-Zugriff einer vorher geflashten Firmware laesst D0 im RTC-IO-Mux; das
     * uebersteht den Reset ueber USB, und ledcAttachPin() setzt es nicht zurueck. Kein
     * gpio_config() -- die Begruendung oben gilt weiter. */
    rtc_gpio_deinit(static_cast<gpio_num_t>(PIN_LED));
```

- `rtc_gpio_deinit()` (`driver/rtc_io.h:75`) holt das Pad an den Digital-Mux zurück. Im Testprogramm stand danach
  `MUX_SEL` auf 0, die RTC-Pulls blieben aus [gemessen 2026-09-13].
- Im Takt kostet es nichts, weil es einmal in `setup()` läuft [abgeleitet].
- **Prüfung:** Bau warnungsfrei; T-L07-Kopf und Pegelprobe D0 wie bisher. Gegenprobe als Vorschlag: eine Firmware, die
  `analogRead(D0)` ausführt, flashen, danach `solo` ohne Stromtrennen – D0 meldet `ok`.
- **Mitzuziehen:** README-Tabelle „Knoten und Umgebungen“, eigener Commit.
- **Gebaut 2026-09-16** mit Stufe 2b (`docs/entwurf/stufe-2b.md` §2.5), weil Knoten B ein Standard- oder Sense-Board ist
  (offener Punkt 2). `rtc_gpio_deinit` steht zwischen `ledcSetup` und `ledcAttachPin` [gemessen: `objdump` am ELF von
  `solo`]. `solo` belegt 856 569 statt 856 565 Byte Flash, `knoten_a` 885 433 statt 885 429 Byte; beide ohne Warnung,
  Unity 87/87 [gemessen 2026-09-16]. Die Gegenprobe mit `analogRead(D0)` steht aus.

### 3.2 16 MB Flash nutzen – derzeit nicht nötig

- **Stand:** gebaut für 8 MB, Begründung in README Zeilen 704–708. `firmware.bin` von `solo` hat 856 928 Byte, die
  App-Partition 3 342 336 Byte; belegt ist also rund 26 % [abgeleitet].
- **Wann sinnvoll:** Dateisystem für Aufzeichnungen, größere Images oder OTA – nichts davon steht im Auftrag [Einschätzung].
- **Wenn doch:** eigene Umgebungen, etwa `solo_plus` und `knoten_a_plus`, mit `board_upload.flash_size = 16MB`,
  `board_upload.maximum_size = 16777216` und `board_build.partitions = default_16MB.csv`. Nicht in `[basis]`: Standard
  und Sense haben 8 MB, und eines davon könnte Knoten B werden.
- **Kommt automatisch mit:** `konst.flash_gebaut_mb` folgt `upload.flash_size` (`tools/pio_vorbau.py:37–39`), das
  Dashboard zeigt dann „gebaut für 16 MB“ (`web/src/js/karten/board.js:15`) – keine Codeänderung.
- **Partitionen:** `nvs` (0x9000), `otadata` (0xE000) und `app0` (0x10000) liegen in beiden Tabellen gleich; `app0`
  wächst von 3,19 auf 6,25 MiB, `spiffs` von 1,50 auf 3,38 MiB [gemessen 2026-09-13: Flash-Abbild und Bericht].
- **Mitzuziehen:** `Makefile`-Hilfe (Zeile 61 nennt nur `solo` und `knoten_a`), README-Umgebungstabelle und Zeilen 704–708.

### 3.3 PSRAM als Messaufzeichnung – optional

- **Stand:** 8 MB als Heap bereit, von der Firmware nicht benutzt. Laut sdkconfig können `malloc` ab 4096 Byte
  (`CONFIG_SPIRAM_USE_MALLOC`, `CONFIG_SPIRAM_MALLOC_ALWAYSINTERNAL`) und WLAN-/lwIP-Puffer
  (`CONFIG_SPIRAM_TRY_ALLOCATE_WIFI_LWIP`) dort landen. Das betrifft Core 0, nicht den Tick [abgeleitet].
- **Idee:** ein Ringpuffer im PSRAM, einmal in `setup()` angelegt (LNFA-08), für Tick-Abstände, Arbeit je Tick, L1 und
  RTT. `task_anwendung` schreibt weiter nur in die bestehende Queue; `task_http` auf Core 0 überträgt in den Puffer,
  weil PSRAM rund 17-mal langsamer kopiert (Bericht: 363,1 zu 21,4 MiB/s) [abgeleitet].
- **Nutzen:** Die Durchgänge T-L07 bis T-L10a hingen nicht mehr allein an der seriellen Mitschrift, deren Zeilen
  Zahlen verloren haben (T-L07 B1, G2) [Einschätzung].
- **Folgearbeit:** neues Modul unter `src/diag/` (≤ 500 Zeilen, LNFA-10), eine Route unter `/api/` mit handgebautem
  Format (E8), Dashboard-Karte aus `web/src` (E7), Host-Test unter `test/`, README „HTTP-API“ und Prüfschritte. Das ist
  eine neue Funktion und damit eine Erweiterung des Auftrags – Entscheidung Jan.

### 3.4 Takt-Marke auf einem Plus-Pad – optional, nur Plus

- **Idee:** `task_anwendung` schaltet zu Beginn jedes Ticks ein freies Pad um. Das Oszilloskop, das für LNFA-02 ohnehin
  misst, zeigt dann den Tick-Jitter gegen LNFA-06 unabhängig von den Zeitstempeln der Firmware.
- **Pad:** GPIO38 (D11 am Plus). GPIO39–42 (D12–D15) führen Pad-JTAG (`docs/Seeed_XIAO_ESP32-S3_Plus_notiz.md:87–90`).
- **Randbedingungen:**
  - Die Variante `XIAO_ESP32S3` des Kerns 2.0.17 kennt kein D11 [gemessen 2026-09-13, grep `variants/XIAO_ESP32S3/pins_arduino.h`];
    die GPIO-Nummer steht also direkt in `pins.h`.
  - Beim Sense ist GPIO38 die VSYNC-Leitung der Kamera (`~/Downloads/xiao_seeed_esp32s3_test/src/board.h:27`). Die
    Marke darf nur in einer Plus-Umgebung eingeschaltet sein (Build-Flag), sonst treibt der Pin gegen den Sensor.
  - Im Tick nur ein Registerzugriff (`GPIO.out1_w1ts` / `GPIO.out1_w1tc` für GPIO ≥ 32), kein `digitalWrite()` [Einschätzung].
  - Das Pad muss angelötet werden.
- **Folgearbeit:** `src/konfig/pins.h`, `src/app/anwendung.cpp`, Plus-Umgebung in `platformio.ini`, README-Verdrahtung,
  Messschritt in T-L07.

### 3.5 USB-Interrupt auf Core 1 – nur messen

`stufe-2a.md` Zeilen 504–506 nennt neben `arduino_events` die ISR von `Serial` (`HWCDC`, angemeldet aus `setup()`, also
auf Core 1) als Kandidaten [Einschätzung dort]. Ein Umzug hieße `Serial.begin()` auf Core 0 und stieße sich mit
`architektur.md` §3 („Tasks entstehen erst nach ‚Bereit.‘“). Ohne Messbefund kein Änderungsvorschlag.

### 3.6 Bewusst nicht

- **TWAI des S3 statt MCP2518FD:** Der Chip hat einen TWAI-Controller für klassisches CAN (Bericht). E3 und E4 legen
  ACAN2517FD und CAN FD als eigene Umgebung fest – nicht neu verhandeln (Auftrag §2).
- **Takt über `esp_timer` oder `vTaskDelay`:** Beide streuen laut Bericht mehr als die Timer-ISR; der Weckruf bleibt.

## 4 Reihenfolge und Haltepunkte

| HP | Inhalt | wer |
|---|---|---|
| P0 | Entwurf freigeben, Auswahl aus §3 – erledigt 2026-09-13: Umfang P0 und P1, §3.1 mit P2, Schwelle 100 µs | Jan |
| P1 | Messung vorher (§2.2) auf `solo` aus `38e5e41`; Vorlage T-L07 8 und Mitschreiber liefert Claude | Jan misst |
| P2 | Bau §2.3, wenn die Entscheidungsregel greift oder Jan die Umstellung als Vorbeugung will; §3.1 als eigener Commit; Bau, Test, Größen | Claude |
| P3 | Flashen, Messung nachher (§2.4), Doku nach §2.5 | Jan flasht und misst, Claude dokumentiert |
| P4 | §3.2–3.4 nur mit eigener Freigabe | Jan |

An jedem HP anhalten und den Stand berichten (Auftrag §0.3). Geflasht wird nur durch Jan (Auftrag §0.2).

## 5 Offene Punkte

1. ~~**Schwelle**~~ der Entscheidungsregel in §2.2 – geklärt: 100 µs, Entscheidung Jan 2026-09-13.
2. ~~Wird Knoten B (Stufe 2b) ein Plus oder ein Standard/Sense?~~ Geklärt 2026-09-16 (Jan): ein Standard- oder Sense-Board
   mit USB-Seriennummer `E8:06:90:A0:E5:14` [gemessen, `ioreg`]. §3.1 ist deshalb mit Stufe 2b gebaut; §3.2 und §3.4 bleiben
   Plus-Umgebungen vorbehalten.
3. Soll die Gegenprobe aus §3.1 ein fester Schritt in T-L07 werden?
