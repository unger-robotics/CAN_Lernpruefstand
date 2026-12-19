# Entwurf Stufe 1 – Architektur des Labors XIAO ESP32-S3

Stand 2026-09-11 · Haltepunkt HP0 · freigegeben mit dem Plan am 2026-09-11 (Jan: „Plan gilt als
Freigabe“). Auftrag: `docs/plan/auftrag-lab-can.md` v1.1. Gilt für **Stufe 1 „Tasks ohne CAN“**;
Stufe 2 und 3 stehen nur als Vorschau da, wo der Schnitt sie schon trägt.

Kennzeichnung wie in der README: `[gemessen]`, `[erwartet]`, `[abgeleitet]`. Kernbelege stehen als
`Datei:Zeile` relativ zu `~/.platformio/packages/framework-arduinoespressif32/` (Arduino-Kern
2.0.17, ESP-IDF 4.4.7, Board-Variante `qio_opi`). Budgets und Grenzen ohne Kennzeichnung sind
Vorgaben dieses Entwurfs, keine Messwerte.

---

## 1 Ist-Stand

1. `src/main.cpp` ist eine Übersetzungseinheit mit 1300 Zeilen, 41 Zustandsvariablen auf
   Dateiebene und einem Superloop mit `delay(1)`. Blockierend im Anwendungspfad sind die
   Pegelprobe (Busy-Wait über `MESS_FENSTER_MS` = 20 ms), `server.handleClient()` samt `send()`
   und `Serial.printf` in `taster_auswerten()`.
2. `src/dashboard.html` (1004 Zeilen) trägt CSS und JS inline, liest JSON `v:1` ohne Prüfung,
   hält `HISTORIE_MAX = 16` und „gebaut für 8 MB“ fest im JS, und `zeichnen()` rendert jede Karte
   bei jedem Zustand.
3. Werkzeuge [gemessen 2026-09-11]: PlatformIO 6.2.0, espressif32 7.1.2, Plattform `native` 1.2.1
   (am selben Tag installiert), Node 24.19, Apple clang 21. Aus dem Kern: `CONFIG_FREERTOS_HZ 1000`,
   `loopTask` auf Core 1 mit Priorität 1 und ohne Watchdog (`cores/esp32/main.cpp:69–71`), der
   Task-Watchdog prüft nur die Idle-Task von CPU0 (`CONFIG_ESP_TASK_WDT_CHECK_IDLE_TASK_CPU0`,
   Zeitlimit 5 s).

## 2 Schichten

Abhängigkeiten nur nach unten. Hostfähig heißt: ohne `Arduino.h`, ohne FreeRTOS, Zeit und Pegel
kommen als Parameter; die Datei baut in der Umgebung `native`.

| Schicht   | Inhalt                                                            | darf nutzen                 | hostfähig                               |
|-----------|-------------------------------------------------------------------|-----------------------------|-----------------------------------------|
| `konfig/` | Konstanten und Polarität, Pins, Knotenrolle, Vorlage `zugang.h`   | –                           | `parameter.h`, `knoten.h`               |
| `app/`    | Taster- und LED-Automat, Zustand und Befehle, `task_anwendung`    | `konfig/`, `hal/`-Header, `diag/laufzeit.h` | `taster`, `led_automat`, `zustand.h` |
| `diag/`   | Pegelprobe (`task_diag`), Laufzeitmessung                         | `konfig/`, `app/zustand.h`, `hal/` | `laufzeit` – hängt nur an `konfig/` |
| `net/`    | WLAN, HTTP-Routen, JSON-Schreiber, Zustand als JSON, SSE          | `konfig/`, `app/`, `log/`   | `json`, `zustand_json`                  |
| `cli/`    | serielle Befehle `s l b h t`                                      | `app/`, `net/`, `log/`      | –                                       |
| `log/`    | Log-Queue lesen, **einzige** Ausgabestelle für `Serial`           | `app/zustand.h`             | –                                       |
| `hal/`    | LEDC, GPIO mit ISR, Zeitquelle, Weckruf per Hardware-Timer        | `konfig/`, Arduino-Kern; der Weckruf auch FreeRTOS | –                |

`app/` bindet nie `Arduino.h` ein. `app/anwendung.cpp` und `app/zustand.cpp` sind die beiden
Target-Dateien der Schicht: sie nutzen FreeRTOS und rufen die HAL über deren Header, die selbst
keinen Arduino-Typ zeigen.

## 3 Tasks

| Task             | Core | Prio | Stack | Takt                              | einziger Schreiber von                      | blockiert                         |
|------------------|------|------|-------|-----------------------------------|---------------------------------------------|-----------------------------------|
| `task_anwendung` | 1    | 4    | 4096  | 1 ms, Weckruf per Hardware-Timer (`stufe-2a.md` §4.2); bis 2026-09-12 `xTaskDelayUntil` | `Zustand`, LEDC-Kanal 0 | nie; Spinlock höchstens ein memcpy |
| `task_diag`      | 1    | 1    | 2048  | auf Auftrag                       | laufende Pegelprobe                         | Busy-Wait ein Fenster, verdrängbar |
| `task_http`      | 0    | 2    | 8192  | Durchlauf, dann `vTaskDelay(1)`   | WLAN, WebServer, Live-Clients, CLI, `Serial` | darf: `handleClient()`, Quittung   |
| `loopTask` (Kern) | 1   | 1    | 8192  | –                                 | `setup()`                                   | endet in `loop()` mit `vTaskDelete(NULL)` |
| ISR `taster_isr` | –    | –    | –     | jede Flanke an D1                 | Zähler `rohflanken` (`volatile`)            | `IRAM_ATTR`, nur `++`             |
| ISR `weckruf_isr` | 1   | –    | –     | Alarm von Timer 0 der Gruppe 0 alle 1000 µs | – (Notification an `task_anwendung`) | `IRAM_ATTR`, `ESP_INTR_FLAG_IRAM`; angemeldet in `setup()`, Alarm frei ab `task_anwendung` |

Mitspieler aus Kern und IDF, die das Zeitverhalten mitbestimmen:

- `arduino_events` auf **Core 1** mit Priorität `ESP_TASKD_EVENT_PRIO - 1`
  (`libraries/WiFi/src/WiFiGeneric.cpp:578`; Board-JSON `-DARDUINO_EVENT_RUNNING_CORE=1`). Sie
  verdrängt `task_anwendung` bei WLAN-Ereignissen – offene Frage 6.
- lwIP (`CONFIG_LWIP_TCPIP_TASK_AFFINITY_CPU0`) und der WLAN-Treiber auf Core 0.
- Idle-Task von CPU0: vom Task-Watchdog überwacht (5 s). Idle-Task von CPU1: nicht überwacht.

Begründungen:

- **`task_http` gibt jede Runde mit `vTaskDelay(1)` ab.** `server.enableDelay(false)` bleibt wie
  heute. Ohne Client kehrt `handleClient()` dann sofort zurück (`libraries/WebServer/src/WebServer.cpp:276–282`),
  mit wartendem Client nur mit `yield()` (`:316–321`, `:339–341`). `yield()` gibt niedrigere
  Prioritäten nicht frei; ohne eigenes Abgeben verhungerte die Idle-Task von CPU0, und der
  Watchdog griffe nach 5 s. Den Client hält `handleClient()` über Aufrufe hinweg bis
  `HTTP_MAX_DATA_WAIT` = 5000 ms (`WebServer.h:49`); blockierend sind darin `_parseRequest()` und
  `send()` – `WiFiClient::write()` versucht es bis zu 10-mal je 1 s (`WiFiClient.cpp:27–28, 392–425`).
- **Tasks entstehen erst nach „Bereit.“.** `setup()` läuft in `loopTask` mit Priorität 1. Eine
  Task mit Priorität 4 auf Core 1 verdrängte `setup()` sofort, und zwei Schreiber auf `Serial`
  mischten Zeilen: `HWCDC::write()` sperrt nur je Aufruf (`cores/esp32/HWCDC.cpp:403`), Zeitstempel
  und Text sind zwei Aufrufe.
- **`vTaskDelete(NULL)` in `loop()` ist ohne Nebenwirkung.** `loopTask` ruft danach nur noch
  `serialEventRun()` (`main.cpp:51`), und ein `serialEvent` definiert das Programm nicht;
  `loopTaskWDTEnabled` ist `false` (`main.cpp:69`). `loopTaskHandle` zeigt danach ins Leere –
  `enableLoopWDT()` wird deshalb nie gerufen.
- **Die Pegelprobe darf auf Core 1 busy-waiten**, weil die Idle-Task von CPU1 nicht überwacht
  wird. `task_anwendung` verdrängt sie jede Millisekunde; die Probenzahl sinkt gegenüber
  19 500 je 20 ms [gemessen 2026-09-10, README] – dokumentieren, nicht reparieren (Auftrag §7.5).
- **Stacks** sind Vorgaben des Auftrags. `t` zeigt das Stack-Hochwasser jeder Task
  (`uxTaskGetStackHighWaterMark`); `task_anwendung` formatiert deshalb nichts.

## 4 Kanäle und Datenfluss

```text
                 Befehl{nr, typ, wert, quelle}
  task_http  ───────── Queue befehle (16) ─────────▶  task_anwendung ──── Tastgrad ───▶ hal/led_pwm
  HTTP · CLI                                            │   │    ▲
      ▲  ◀────── xTaskNotify: (nr << 8) | ergebnis ─────┘   │    │   ISR taster_isr
      │                                                     │    └── volatile rohflanken
      │  ◀────── Snapshot: Kopie unter portMUX ──────────────┤
      │                                                     │  Auftrag{hz, soll, soll_prozent, generation}
      │                                                     ├──── Queue pegel_auftrag (1) ────▶ task_diag
      │                                                     ◀──── Queue pegel_ergebnis (1) ─────┘
      └───────── Log-Queue (16): LogSatz{typ, t_ms, a, b, c} ◀──┘
```

| Kanal            | Richtung               | Größe | wenn voll                                          | Zweck                                        |
|------------------|------------------------|-------|----------------------------------------------------|----------------------------------------------|
| `befehle`        | `task_http` → Anwendung | 16   | Sender erfährt es sofort: HTTP 503, CLI-Zeile, `befehle_verworfen++` | jede Schaltung von außen            |
| Quittung         | Anwendung → `task_http` | 1 Wert | überschreibt (`eSetValueWithOverwrite`)          | Ergebnis zum Befehl `nr`                     |
| Snapshot         | Anwendung → alle Leser | 1 Kopie | –                                                | Lesen ohne Wettlauf                          |
| `pegel_auftrag`  | Anwendung → `task_diag` | 1    | überschreibt (`xQueueOverwrite`)                   | Messparameter                                |
| `pegel_ergebnis` | `task_diag` → Anwendung | 1    | überschreibt                                       | fertige Probe                                |
| `log`            | Anwendung → `task_http` | 16   | verworfen, `log_verworfen++`                       | Tasterzeilen ohne `Serial` in der Anwendung  |

**Regel „ein Schreiber“.** Nur `task_anwendung` schreibt `Zustand`. Was dem Netz gehört –
`netz`, `live_offen`, `http_anfragen`, `letzte_anfrage_ms`, `http_max_us` –, schreibt nur
`task_http`. Ob das Dashboard offen ist, erfährt die Anwendung als Befehl `dashboard_offen`, den
`task_http` bei jedem Wechsel sendet.

**Snapshot unter Spinlock.** `task_anwendung` kopiert `Zustand` am Ende jedes Ticks unter einem
`portMUX_TYPE` in die Snapshot-Ablage; Leser kopieren ihn unter demselben Spinlock heraus und
arbeiten nur mit ihrer Kopie. Der Auftrag nennt einen Mutex (§5.3). Ein Mutex hielte den Tick auf,
solange sein Inhaber `task_http` auf Core 0 von WLAN-Treiber und lwIP verdrängt ist; der
Spinlock lässt den Schreiber höchstens eine Kopierdauer warten. Grenze: 50 µs (Auftrag §5.3).

**Quittung per Task-Benachrichtigung.** HTTP und CLI laufen beide in `task_http`, es wartet also
nie mehr als einer. `task_http` löscht die Benachrichtigung (`xTaskNotifyStateClear`), legt den
Befehl mit fortlaufender `nr` ab und wartet mit `xTaskNotifyWait`. `task_anwendung` schreibt erst
den Snapshot und benachrichtigt dann – was `task_http` danach liest, enthält die Wirkung schon.
Eine Benachrichtigung mit fremder `nr` wird verworfen.

## 5 Befehle

| `typ`             | Sender                               | `wert`                       | Wirkung in `task_anwendung`                                    | Ergebnis                    |
|-------------------|--------------------------------------|------------------------------|----------------------------------------------------------------|-----------------------------|
| `led_umschalten`  | CLI `l` (Quelle `befehl`), `POST /api/led` (Quelle `web`) | –            | Blinktest abbrechen, dann umschalten                           | ok                          |
| `blinken`         | CLI `b`, `POST /api/blinken`         | 3                            | `blinken_starten(3)`                                           | ok · `laeuft_schon` → 409   |
| `hell`            | `POST /api/hell`                     | 0–100, geprüft in `net/` (400) | `hell_setzen()`                                              | ok                          |
| `frequenz`        | `POST /api/pwm`                      | eine Stufe, geprüft in `net/` (400) | `ledcChangeFrequency()` mit Rückfall                    | ok · `treiber` → 500        |
| `pegel_messen`    | CLI `s`, `POST /api/pegel`           | –                            | Probe anfordern, quittieren, sobald ein Ergebnis übernommen ist | ok · `laeuft_schon` → 409 · `zeit` |
| `dashboard_offen` | `task_http` bei Wechsel              | 0 oder 1                     | Bedingung der selbsttätigen Probe                              | keine Quittung              |

Neu gegenüber heute, weil es heute keine Queue gibt: **HTTP 503** mit JSON-Fehlertext, wenn die
Befehls-Queue voll ist oder die Quittung ausbleibt (100 ms, bei `pegel_messen` 250 ms), und bei
`/api/pegel`, wenn die Probe ihr Zeitlimit von 500 ms überschreitet.

## 6 Automaten

### 6.1 Taster (`app/taster`, hostfähig)

`taster_tick(Taster&, bool roh_gedrueckt, uint32_t jetzt_ms, uint32_t rohflanken)` → `Flanke`.
„prellt“ ist `entprellung_offen()`: Rohpegel ≠ entprellter Zustand oder jünger als 20 ms.

| von         | Ereignis im Tick                                   | nach        | Ausgang                                                              |
|-------------|----------------------------------------------------|-------------|----------------------------------------------------------------------|
| offen       | Rohpegel „gedrückt“                                | prellt      | `roh_seit = jetzt`                                                   |
| gedrueckt   | Rohpegel „offen“                                   | prellt      | `roh_seit = jetzt`                                                   |
| prellt      | Rohpegel wechselt erneut                           | prellt      | `roh_seit = jetzt`                                                   |
| prellt      | 20 ms stabil, Rohpegel = entprellter Zustand       | wie vorher  | keine Flanke                                                         |
| prellt      | 20 ms stabil, gedrückt ≠ entprellt                 | gedrueckt   | `Flanke::gedrueckt`, `betaetigungen++`, Ereignis `{d:1, roh}`        |
| prellt      | 20 ms stabil, offen ≠ entprellt                    | offen       | `Flanke::losgelassen`, Ereignis `{d:0, roh, dauer}`                  |

`roh` ist die Differenz des ISR-Zählers seit der letzten entprellten Flanke; der Ringpuffer hält
16 Ereignisse mit fortlaufender `nr` ab 1. Die Anwendung schaltet bei `Flanke::gedrueckt` die LED
um (Quelle `taster`) und legt den Log-Satz ab.

### 6.2 LED lokal (`app/led_automat`, hostfähig)

Jeder Aufruf von `led_setzen()` erhöht `generation` – auch ohne Änderung, wie heute jedes
`led_setzen()` die Pegelprobe um 30 ms verschiebt und `live_faellig` setzt. Die Anwendung schreibt
bei neuer `generation` den Tastgrad in die HAL, setzt `pegel_faellig = jetzt + 30 ms` und erhöht
`aenderung_nr`.

| von      | Ereignis                                  | nach       | Ausgang                                                                          |
|----------|-------------------------------------------|------------|----------------------------------------------------------------------------------|
| aus, an  | `led_umschalten(q)`                       | an, aus    | `led_setzen(!soll, q)`; `seit_ms` neu, wenn Soll oder Quelle wechseln            |
| aus, an  | `hell_setzen(p)`                          | unverändert | `hell = min(p, 100)`; nur bei „an“ `led_setzen(true, bisherige Quelle)`         |
| aus, an  | `frequenz`, Treiber liefert `neu` ≠ 0     | unverändert | `pwm_hz = neu`, `led_setzen(soll, quelle)`                                      |
| aus, an  | `frequenz`, Treiber liefert 0             | unverändert | alte Frequenz zurück, **nur wenn sie ≠ 0 war**; `led_setzen(soll, quelle)`; 500 |
| aus, an  | `blinken_starten(n)`, n > 0               | blinkt     | `vorher = (soll, quelle)`, `rest = 2n`, `led_setzen(true, blinktest)`            |
| blinkt   | Tick, 200 ms seit letztem Schritt         | blinkt     | `rest--`; `led_setzen(rest gerade, blinktest)`                                   |
| blinkt   | Tick, 200 ms, `rest` wird 0               | vorher     | `led_setzen(vorher.soll, vorher.quelle)`                                         |
| blinkt   | `led_umschalten(q)` (Taster, `l`, Dashboard) | an, aus | **erst** `led_setzen(vorher)`, **dann** `led_setzen(!soll, q)`                  |
| blinkt   | `blinken_starten(n)`                      | blinkt     | abgelehnt: `laeuft_schon`                                                        |
| blinkt   | `hell_setzen(p)`                          | blinkt     | `hell = min(p, 100)`; war Soll an: `led_setzen(true, blinktest)`                 |

`tastgrad(hell_prozent)` bleibt: LEDC zählt die HIGH-Zeit, ob das die Leuchtzeit ist, entscheidet
allein die Polarität; „ganze Periode HIGH“ geht als 255 an `ledcWrite()`, das selbst 256 einsetzt
(`cores/esp32/esp32-hal-ledc.c:89–94`). Das JSON zeigt wie heute den **zurückgelesenen** Wert
`ledcRead()` – bei „aus“ also 256, nicht 255. Direkt nach dem Schreiben
liefert `ledcRead()` ihn aber noch nicht: es liest das Register `duty_rd`, den laufenden Tastgrad,
und der wechselt erst mit der nächsten PWM-Periode
(`tools/sdk/esp32s3/include/hal/esp32s3/include/hal/ledc_ll.h:321–323`) – bei 1 kHz bis zu 1 ms
später. `task_anwendung` liest ihn deshalb in jedem Tick; wechselt er, steigt `aenderung_nr`.

### 6.3 Pegelprobe-Anforderung (`task_anwendung` ↔ `task_diag`)

| Zustand     | Ereignis                                    | Bedingung                                                     | nach        | Ausgang                                                                                 |
|-------------|---------------------------------------------|---------------------------------------------------------------|-------------|-----------------------------------------------------------------------------------------|
| bereit      | Tick                                        | `dashboard_offen`, nicht `blinkt`, nicht `entprellung_offen`, `jetzt ≥ pegel_faellig` | angefordert | Auftrag mit `generation`                                           |
| bereit      | Befehl `pegel_messen`                       | nicht `blinkt`                                                | angefordert | Auftrag; `explizit = nr`                                                                |
| angefordert | Befehl `pegel_messen`                       | nicht `blinkt`                                                | angefordert | `explizit = nr`, kein zweiter Auftrag                                                   |
| jeder       | Befehl `pegel_messen`                       | `blinkt`                                                      | unverändert | Quittung `laeuft_schon`                                                                 |
| angefordert | Ergebnis                                    | `generation` unverändert                                      | bereit      | übernehmen, `pegel.nr = ++pegel_nr`, `pegel_faellig = t + 1000 ms`; `explizit` → ok     |
| angefordert | Ergebnis                                    | `generation` geändert                                         | bereit      | verwerfen, `pegel_verworfen++`; `explizit` → sofort neuer Auftrag                        |
| angefordert | 500 ms ohne Ergebnis                        | –                                                             | bereit      | `pegel_zeitueberschreitung++`; `explizit` → Quittung `zeit`                              |

Wie heute prüfen `s` und `/api/pegel` nur den Blinktest, weder Entprellung noch offenes Dashboard,
und eine Probe allein erhöht `aenderung_nr` nicht. Die Probe in `setup()` läuft synchron vor dem
Start der Tasks und setzt `pegel_faellig` ebenso auf +1000 ms.

### 6.4 Befehlsquittung (`task_http`)

| Zustand | Ereignis                               | nach    | Ausgang                                                                 |
|---------|----------------------------------------|---------|-------------------------------------------------------------------------|
| frei    | Aktion aus HTTP oder CLI               | wartet  | `xTaskNotifyStateClear`, `nr = ++befehl_nr`, `xQueueSend(…, 0)`        |
| frei    | `xQueueSend` scheitert                 | frei    | HTTP 503 · CLI-Zeile · `befehle_verworfen++`                            |
| wartet  | Benachrichtigung mit fremder `nr`      | wartet  | verwerfen                                                               |
| wartet  | Benachrichtigung mit `nr`              | frei    | Snapshot lesen; 200 mit Zustand, 409 oder 500; serielle Zeile wie heute |
| wartet  | Zeitlimit                              | frei    | HTTP 503 · CLI-Zeile                                                    |

### 6.5 CLI `s` (`task_http`)

Reihenfolge und Wortlaut wie heute, die README-Prüfschritte 1–11 zitieren sie:
Chip → WLAN → Pull-up → PWM → *Blinktest im Snapshot?* „Pegelprobe ausgelassen“ : Befehl
`pegel_messen`, warten, Pegelzeilen aus dem Snapshot → Betätigungen und Rohflanken → Laufzeit und
Heap. Eine Tasterzeile, die während des Wartens entsteht, erscheint vor den Pegelzeilen – heute
blockiert `s` und kann das nicht zeigen.

### 6.6 Live-Verbindungen (`net/sse`)

| Zustand       | Ereignis                                     | Ausgang                                                                  |
|---------------|----------------------------------------------|--------------------------------------------------------------------------|
| keine offen   | Durchlauf                                    | `gesendet_nr = aenderung_nr` (heute `live_faellig = false`)             |
| offen         | `aenderung_nr ≠ gesendet_nr`, ≥ 50 ms seit Senden | an alle senden                                                      |
| offen         | ≥ 1000 ms seit Senden                        | an alle senden                                                           |
| offen         | Senden scheitert (`MSG_DONTWAIT`)            | Client schließen, Zeile „HTTP Live-Verbindung getrennt“                  |
| –             | `GET /api/live`                              | Kopf und Zustand; freier Platz, sonst weicht Platz 0; `live_offen` neu zählen, Zeile |

`aenderung_nr` steigt nur dort, wo heute `live_faellig` gesetzt wird: in `led_setzen()` und beim
Ablegen eines Tasterereignisses – dazu, sobald der gelesene Tastgrad wechselt (Abschnitt 6.2), also
höchstens einmal je Schaltung. `live_offen` wird wie heute nur beim Senden und Anmelden gezählt.

### 6.7 Netz (`net/wlan`) – geändert 2026-12-19

Ein Access Point ist nur erlaubt mit `AP_PASSWORT` oder `AP_OFFEN_ERLAUBT` („AP erlaubt“). Vorher öffnete
das Board ohne `src/zugang.h` einen Access Point ohne Passwort.

| von          | Ereignis                     | nach         | Ausgang                                         |
|--------------|------------------------------|--------------|-------------------------------------------------|
| – (ohne `WLAN_SSID`, AP erlaubt) | Start    | access_point | `softAP`, mDNS, Server, Zeile                   |
| – (ohne `WLAN_SSID`, kein AP) | Start       | aus          | `WiFi.mode(WIFI_OFF)`, Zeile `WLAN AUS`, kein Server |
| verbinde     | `WL_CONNECTED`               | heimnetz     | mDNS, Server, Zeile mit Dauer und IP            |
| verbinde     | 15 s ohne Verbindung, AP erlaubt | access_point | `disconnect(true)`, `softAP`, Zeile         |
| verbinde     | 15 s ohne Verbindung, kein AP | verbinde    | `disconnect(false)`, neues `begin()`, Zeile nur beim ersten Mal |
| heimnetz     | Verbindung wechselt          | heimnetz     | Zeile „verloren“ oder „wieder verbunden“        |
| access_point | 1 s vergangen, Geräte anders | access_point | Zeile mit Geräteanzahl                          |

### 6.8 Vorschau Stufe 2 – nicht gebaut

Fern-LED (Zähler + Soll, Quittung, L1), Partner (unbekannt, lebt, abwesend) und CAN (konfig,
normal, eingeschraenkt, bus_off) wie Auftrag §5.1 und §7.3. Der Schnitt trägt sie: `Befehl` bekommt
die Quelle `can`, `Zustand` die Blöcke `partner`, `can`, `latenz`. Den Entwurf für Stufe 2a enthält
`docs/entwurf/stufe-2a.md` (2026-09-12).

## 7 Snapshot `Zustand` (`app/zustand.h`)

| Block     | Felder                                                                                              |
|-----------|-----------------------------------------------------------------------------------------------------|
| `led`     | `LedZustand` aus dem Automaten; dazu `tastgrad_gelesen` (`ledcRead()`)                               |
| `taster`  | `Taster` aus dem Automaten (Ringpuffer 16); dazu `pad_high` und `rohflanken` dieses Ticks            |
| `pegel`   | letzte übernommene `Pegelprobe` inkl. `luecke_max_us`; `pegel_nr`                                    |
| `start`   | `pullup_gehalten` aus `setup()`                                                                     |
| `lauf`    | `tick_max_us`, `tick_max_us_1s`, `tick_verfehlt`, `anwendung_max_us`, `anwendung_max_us_1s`, `diag_max_us`, `log_verworfen`, `pegel_verworfen`, `pegel_zeitueberschreitung`; seit 2026-09-12 dazu `tick_frueh_eigen`, `tick_frueh_fremd`, `tick_ohne_warten`, `ticks` und die Verteilung `abstaende` (`stufe-2a.md` §4.1), mit dem Weckruf `tick_zeitlimit` (§4.2) |
| Kopf      | `aenderung_nr`, `t_ms` des Ticks                                                                    |

Größe [abgeleitet]: das Ereignisfeld (16 × 20 Byte) dominiert, zusammen unter 1 KB. `laufzeit_ms`
und alle Alter rechnet `task_http` beim Schreiben des JSON aus `millis()`, wie heute.

## 8 Log-Sätze (`log/`)

| `typ`                | Felder                                  | Zeile – Wortlaut von heute                                                |
|----------------------|-----------------------------------------|---------------------------------------------------------------------------|
| `taster_gedrueckt`   | `t_ms`, Betätigung, Rohflanken, LED an  | `[%9.3f s] Taster gedrueckt    #n      Rohflanken r  -> LED an`           |
| `taster_losgelassen` | `t_ms`, Dauer, Rohflanken               | `[%9.3f s] Taster losgelassen  %5u ms  Rohflanken r`                      |

Alles andere schreibt `task_http` direkt über `log_zeile()`. **Vor jeder direkten Zeile leert
`log_zeile()` die Log-Queue**, damit die Zeitstempel nie rückwärts laufen. Formatiert wird nur in
`log/`; `task_anwendung` ruft kein `printf`.

## 9 JSON `v: 2` – Stufe-1-Teil

| Änderung                | Inhalt                                                                                     |
|-------------------------|--------------------------------------------------------------------------------------------|
| `v`                     | 2; das Dashboard zeigt bei anderem Wert einen Hinweis statt abzustürzen                   |
| neu `knoten`            | `{id, rolle, stufe, fd, bau}` – `bau` wandert von der obersten Ebene hierher               |
| `schleife` entfällt     | ersetzt durch `tasks{tick_max_us, tick_max_us_1s, tick_verfehlt, anwendung_max_us, anwendung_max_us_1s, diag_max_us, http_max_ms, log_verworfen, befehle_verworfen, pegel_verworfen, pegel_zeitueberschreitung, stack_frei{anwendung, diag, http}}`; die Tick-Werte sind der Betrag der Abweichung vom 1-ms-Abstand (Abschnitt 13) |
| `http`                  | `{anfragen, live}`; `max_ms` wandert nach `tasks.http_max_ms`                              |
| `pegel`                 | zusätzlich `luecke_max_us`; `toleranz_pp` wandert nach `konst`                             |
| `taster`                | `entprell_ms` wandert nach `konst`                                                         |
| neu `konst`             | `{ereignis_anzahl, flash_gebaut_mb, toleranz_pp, entprell_ms}`                              |
| `can`, `partner`, `latenz` | Stufe 2                                                                                  |

`flash_gebaut_mb` kommt aus `board_upload.flash_size` der Board-Definition (`8MB`) und wird im
Vorbau-Skript als Define gesetzt; die Firmware selbst kennt nur die Flash-ID
(`cores/esp32/Esp.cpp:337–341`). Der ungünstigste Fall – 16 Ereignisse, jede Zahl zehnstellig,
SSID aus 32 Steuerzeichen – braucht 3250 Byte [gemessen 2026-09-11, `test/test_zustand_json`]; der
Puffer wächst deshalb von 3072 auf 4096 Byte, zweimal im RAM (HTTP-Antwort, Live-Ereignis).

## 10 Dateien und Zeilenbudget

Grenze 500 Zeilen je Datei (LNFA-10); generierter Code ausgenommen. Budgets sind Schätzungen.

| Datei                                  | Inhalt                                                        | hostfähig | Budget | Schritt |
|----------------------------------------|---------------------------------------------------------------|-----------|--------|---------|
| `src/main.cpp`                         | `setup()`: PWM, Pull-up-Gegenprobe, ISR, Serial, WLAN, Kopf, erste Probe, Blinktest, Tasks | – | 180 | C5 |
| `src/konfig/parameter.h`               | Polarität, PWM, Entprellung, Blinken, Pegelprobe, WLAN, Live   | ja        | 90     | C3      |
| `src/konfig/pins.h`                    | `PIN_LED = D0`, `PIN_TASTER = D1`, `LED_AN`, `TASTER_GEDRUECKT` | –       | 40     | C3      |
| `src/konfig/knoten.h`                  | `STUFE`, `KNOTEN_ID`, Rolle, `HOSTNAME`, `AP_SSID` aus `build_flags` | ja  | 60     | C3      |
| `src/konfig/zugang_vorlage.h`          | wie heute; `zugang.h` bleibt `src/zugang.h`                    | –         | 30     | C3      |
| `src/app/led_automat.h/.cpp`           | 6.2                                                            | ja        | 90/150 | C3      |
| `src/app/taster.h/.cpp`                | 6.1                                                            | ja        | 70/90  | C3      |
| `src/app/zustand.h`                    | `Zustand`, `Befehl`, `Pegelprobe`, `LogSatz`, Ergebnis-Codes   | ja        | 180    | C5      |
| `src/app/zustand.cpp`                  | Queues, Spinlock-Snapshot, Quittung                            | –         | 160    | C5      |
| `src/app/anwendung.h/.cpp`             | `task_anwendung`, 6.3                                          | –         | 40/320 | C5      |
| `src/hal/led_pwm.h/.cpp`               | `ledcSetup`, `ledcAttachPin`, `PIN_INPUT_ENABLE`, Schreiben mit Rücklesen, Frequenz | – | 50/80 | C5 |
| `src/hal/taster_gpio.h/.cpp`           | Pull-up-Gegenprobe, ISR, Rohpegel                              | –         | 50/70  | C5      |
| `src/hal/zeit.h/.cpp`                  | `zeit_ms()`, `zeit_us()`                                       | –         | 30/20  | C5      |
| `src/hal/weckruf.h/.cpp`               | Hardware-Timer, ISR, Warten auf den Weckruf (`stufe-2a.md` §4.2) | –       | 40/60  | 2a §4.2 |
| `src/diag/pegelprobe.h/.cpp`           | `task_diag`, Messung mit `luecke_max_us`                       | –         | 60/140 | C5      |
| `src/diag/laufzeit.h/.cpp`             | Tick- und Laufzeitstatistik, je Sekunde und seit Start         | ja        | 50/70  | C5      |
| `src/net/json.h/.cpp`                  | Puffer-Schreiber, `voll`, `json_text`                          | ja        | 50/80  | C3      |
| `src/net/zustand_json.h/.cpp`          | Gesamtzustand v2 aus reinen Structs                            | ja        | 80/220 | C5      |
| `src/net/wlan.h/.cpp`                  | 6.7, Ausgabe der WLAN-Zeile                                    | –         | 60/260 | C5      |
| `src/net/http_api.h/.cpp`              | Routen, 405/404/400, Befehl und Quittung, Seite                 | –         | 50/320 | C5      |
| `src/net/sse.h/.cpp`                   | 6.6                                                            | –         | 40/150 | C5      |
| `src/cli/seriell.h/.cpp`               | `s l b h t`, 6.5                                               | –         | 30/260 | C5      |
| `src/log/log.h/.cpp`                   | Log-Queue, `log_zeile()`, 8                                     | –         | 60/150 | C5      |
| `test/test_taster/`, `test_led/`, `test_json/` | T-L01, T-L02/03, T-L05                                  | host      | je 250 | C3      |
| `test/test_zustand_json/`, `test_laufzeit/` | T-L05 für JSON v2 samt ungünstigstem Fall, Laufzeitmessung | host      | je 250 | C5      |
| `web/…`, `tools/dashboard_bauen.py`, `tools/pio_vorbau.py` | Dashboard aus Modulen (§5.4)                      | –         | je 500 | C4, C5  |

Nach C5 [gemessen 2026-09-11, `wc -l`]: die längste Datei ist `src/net/http_api.cpp` mit 344 Zeilen;
keine liegt über 500.

## 11 Zuordnung: jede Funktion aus `main.cpp`

Nachweis zu Auftrag §0 Regel 6 („nichts stillschweigend streichen“).

| heute in `main.cpp`                                                   | künftig                                                                 |
|-----------------------------------------------------------------------|-------------------------------------------------------------------------|
| Konstanten `PWM_*`, `LED_HELL_START_PROZENT`, `ENTPRELL_MS`, `BLINK_MS`, `USB_WARTEN_MS`, `UMLADEN_MS`, `MESS_FENSTER_MS`, `TOLERANZ_PP`, `MB`, `WLAN_TIMEOUT_MS`, `PEGEL_*`, `DASHBOARD_AKTIV_MS`, `LIVE_*`, `EREIGNIS_ANZAHL`, `JSON_PUFFER` | `konfig/parameter.h` |
| `PIN_LED`, `PIN_TASTER`, `LED_AN`, `TASTER_GEDRUECKT`                 | `konfig/pins.h`; Polarität als `LED_AKTIV_LOW`/`TASTER_AKTIV_LOW` in `parameter.h` |
| `HOSTNAME`, `AP_SSID`                                                 | `konfig/knoten.h` (solo: unverändert `amr-esp32s3`, `AMR-ESP32S3`)      |
| `dashboard_html_start/_end`, `web_seite()`                            | `net/http_api.cpp`                                                      |
| `enum Quelle`, `quelle_name()`                                        | `app/led_automat`                                                       |
| `enum Netz`, `netz_name()`, `netz_ip()`, `wlan_ssid()`, `ap_offen()`, `netz_bereit()`, `ap_starten()`, `wlan_status_text()`, `wlan_starten()`, `wlan_bearbeiten()`, `wlan_ausgeben()` | `net/wlan` |
| `struct Pegelprobe`, `pegel_perioden()`, `pegel_messen()`             | `app/zustand.h` (Struct), `diag/pegelprobe` (Messung), `app/anwendung` (Übernahme, `nr`, Fälligkeit) |
| `pegel_ausgeben()`                                                    | `cli/seriell` (Wortlaut unverändert)                                    |
| `struct TasterEreignis`, `ereignis_merken()`, `entprellung_offen()`   | `app/taster`                                                            |
| `taster_isr()`, `pullup_pruefen()`                                    | `hal/taster_gpio`                                                       |
| `taster_auswerten()`                                                  | `app/taster` (`taster_tick`) + `app/anwendung` (LED umschalten, Log-Satz) + `log/` (Zeile) |
| `tastgrad()`, `hell_setzen()`, `frequenz_erlaubt()`, `blinkt()`, `blinken_starten()`, `blinken_bearbeiten()`, `blinken_abbrechen()` | `app/led_automat` |
| `led_setzen()`                                                        | `app/led_automat` (Zustand) + `hal/led_pwm` (Schreiben, Rücklesen) + `app/anwendung` (Fälligkeit, `aenderung_nr`) |
| `frequenz_setzen()`                                                   | `app/led_automat` (Rückfallregel) + `hal/led_pwm` (`ledcChangeFrequency`) |
| `pwm_starten()`                                                       | `hal/led_pwm` + `main.cpp`                                              |
| `chip_ausgeben()`, `pullup_ausgeben()`, `pwm_ausgeben()`, `hilfe_ausgeben()`, `status_ausgeben()`, `befehl_ausfuehren()` | `cli/seriell`; neu `t`             |
| `zeitstempel()`                                                       | `log/` (Präfix jeder Zeile)                                             |
| `dashboard_offen()`, `pegel_bearbeiten()`                             | `net/http_api` (Befehl bei Wechsel) + `app/anwendung` (6.3)             |
| `wahr()`, `json_beginnen()`, `json_anhaengen()`, `json_text()`        | `net/json`                                                              |
| `json_zustand()`                                                      | `net/zustand_json` (v2)                                                 |
| `anfrage_zaehlen()`, `fehler_senden()`, `zustand_senden()`, `methode_pruefen()`, `zahl_lesen()`, `web_zustand()`, `web_led()`, `web_blinken()`, `web_hell()`, `web_pwm()`, `web_pegel()`, `web_unbekannt()`, `server_einrichten()` | `net/http_api` |
| `live_senden()`, `live_ereignis()`, `web_live()`, `live_bearbeiten()` | `net/sse`                                                               |
| `schleife_messen()`                                                   | `diag/laufzeit` – ersetzt durch Tick- und Task-Messung (`schleife` → `tasks`) |
| `setup()`                                                             | `main.cpp`, Reihenfolge unverändert; am Ende Tasks anlegen              |
| `loop()`                                                              | `main.cpp`: `vTaskDelete(NULL)`                                          |

Serielle Befehle `s l b h ?`, stumme Zeichen `\r \n` und Leerzeichen, Meldung bei unbekanntem
Zeichen – unverändert; neu `t`. HTTP-Routen, Methoden und Antwortcodes wie README „HTTP-API“; neu
nur 503 (Abschnitt 5).

## 12 Build-Umgebungen

| env      | Zweck                                             | Besonderheiten                                                                 |
|----------|---------------------------------------------------|--------------------------------------------------------------------------------|
| `solo`   | heutiges Testprogramm, ein Board, ohne CAN        | `-DSTUFE=1`; bettet `src/dashboard.html` ein; `test_ignore = *`, damit `pio test` ohne `-e` keine Test-Firmware auf das Board spielt |
| `native` | Host-Tests                                        | `platform = native`, Unity, `test_build_src = yes`, `build_src_filter` nur hostfähige Dateien; `-std=gnu++17` nur in `build_src_flags`, weil `unity.c` C ist |
| `knoten_a`, `knoten_b`, `*_fd` | Stufe 2 und 3                         | nicht in Stufe 1                                                               |

Warnungen für `src/` (und die Tests): `-Wall -Wextra -Werror` und zusätzlich `-Wunused-parameter
-Wsign-compare -Werror=unused-function -Werror=unused-variable -Werror=unused-but-set-variable
-Werror=deprecated-declarations`. Der Grund: die Framework-Flags des Kerns schalten diese Klassen
mit `-Wno-…` bzw. `-Wno-error=…` ab, und eine spezifische Option schlägt `-Werror` unabhängig von
der Reihenfolge – auf dem Target blieben sie sonst stumm, auf dem Host nicht.

`Makefile`: `ENV := solo` statt `ENV ?= solo` – `?=` übernähme eine Umgebungsvariable `ENV`, die
POSIX-Shells als Startdatei kennen; die Kommandozeile `make bauen ENV=…` überschreibt `:=`
trotzdem. Neu `make test` (`pio test -e native`, `node --test "web/test/*.test.js"`) und
`make dashboard`.

## 13 Abweichungen vom Auftrag

| Auftrag                                              | Entwurf                                                        | Grund                                                    |
|------------------------------------------------------|----------------------------------------------------------------|----------------------------------------------------------|
| §5.3 Snapshot „memcpy unter Mutex“                   | `portMUX`-Spinlock                                             | Abschnitt 4                                              |
| §5.3 `task_diag` → `Befehl{pegel_ergebnis}` → Queue  | eigener Kanal `pegel_ergebnis` (1, überschreibend)             | ein Ergebnis darf nicht an einer vollen Befehls-Queue scheitern |
| §5.3 „Snapshot schreiben“, Quittung offen            | Quittung per `xTaskNotify`                                     | Abschnitt 4                                              |
| §4.1 LFA-09: `t` in Stufe 2                          | `t` schon in Stufe 1                                           | G-L1 verlangt `t`                                        |
| §5.3 `src/konfig/zugang_vorlage.h`                   | Vorlage dort, `zugang.h` bleibt `src/zugang.h`                 | `.gitignore` des Eltern-Repos schützt nur diesen Pfad    |
| §5.3 Makefile `ENV=solo`                             | `ENV := solo`                                                  | Abschnitt 12                                             |
| §5.4 `tasks{…}`                                      | zusätzlich `_1s`-Werte, Zähler für Verworfenes, Stack-Hochwasser; `pegel.luecke_max_us` | „je Sekunde und seit Start wie heute“ (§7.6); offene Frage 5 |
| §7.2 `LedAusgabe{tastgrad, hz}`                      | `LedZustand` trägt Tastgrad und `pwm_hz`; `task_anwendung` liest `ledcRead()` je Tick | JSON zeigt heute `ledcRead()` (Abschnitt 6.2)            |
| –                                                    | HTTP 503 bei voller Queue oder ausbleibender Quittung          | heute gibt es keine Queue                                |
| §7.6 `tick_max_us` = Abstand zweier Ticks − 1000     | Betrag \|Abstand − 1000 µs\|; verfehlt ab 1100 µs              | der Takt holt einen späten Tick mit einem frühen nach (Timer-Alarm, bis 2026-09-12 `xTaskDelayUntil`) – beide sind Jitter |
| §5.3 `diag/` als eigene Schicht über `app/`          | `diag/laufzeit.h` ist hostfähig und hängt nur an `konfig/`; `app/zustand.h` bindet sie ein | die Messwerte stehen im Snapshot, geschrieben von `task_anwendung` |
| JSON-Puffer 3072 Byte (Firmware bis 2026-09-10)      | 4096 Byte                                                      | ungünstigster Fall v2: 3250 Byte (Abschnitt 9)           |
| §12.2 Frequenzstufen 100 Hz, 1 kHz, 5 kHz; LNFA-02 mit einer Grenze bei 100 Hz | nur 1 kHz und 5 kHz (`PWM_STUFEN_HZ`); `hz_stufe` behält die Codes der DBC, 0 = 100 Hz kommt nicht mehr vor | `ledcChangeFrequency(100 Hz)` lieferte am Board 0 (T-L07 §7, Vorlauf). Der Teiler des LEDC-Timers hat 18 Bit, davon 8 Nachkommabits, reicht ganzzahlig also bis 1023; 100 Hz bei 8 Bit bräuchten über APB (80 MHz) 3125, über XTAL 1562 [abgeleitet aus `soc/ledc_struct.h:78`, `hal/ledc_ll.h:20`]. Entscheidung Jan 2026-09-12 |

## 14 Offene Fragen

1. ~~**ACAN2517FD-Stack**~~ (Auftrag §12.1) – geklärt in `stufe-2a.md` §2.1: der Adapter pollt den
   INT-Pegel, die Handler-Task der Bibliothek bleibt blockiert; ihr Stack-Hochwasser zeigt `c`.
2. ~~**Kodierung der Hz-Stufen**~~ (§12.2) – geklärt in `stufe-2a.md` §6: Value-Table `hz_stufe`
   0 = 100 Hz, 1 = 1 kHz, 2 = 5 kHz. Code 0 kommt seit 2026-09-12 nicht mehr vor (Abschnitt 13).
3. ~~**Ping und L1 getrennt**~~ (§12.3) – geklärt in `stufe-2a.md` §2.5: getrennte Verteilungen.
4. ~~**K2-Skripte**~~ (§12.4) – geklärt in `stufe-2a.md` §1: sie liegen nur auf dem Pi 5 und sind nicht
   nach GitHub gepusht (`amr-projekt/transfer/auswertung-k2.md`); `ssh amr` lief am 2026-09-12 zweimal in
   einen Timeout, und auf GitHub fehlen sie ebenfalls (nur `main`, den K2-Commit `7dd12bf` gibt es dort nicht). Generator und Check sind nach der dortigen Beschreibung nachgebaut, cantools 43.0.2 liegt
   in `firmware/.venv/`.
5. **Phasenstarre Verdrängung der Pegelprobe** [abgeleitet]. Der 1-ms-Tick und der LEDC-Takt
   hängen am selben Quarz. Bei 1 kHz fällt jede Verdrängung durch `task_anwendung` auf dieselbe
   PWM-Phase, bei 5 kHz ebenso (5 Perioden je Tick); der fehlende Phasenbereich verschiebt den
   Anteil systematisch – grob `Lücke / Periode × Anteil`, bei 60 µs Lücke und 1 kHz rund 3 pp.
   Bei 100 Hz verteilten sich die Lücken auf zehn Phasenlagen. Ob schon der heutige feste Versatz
   von −0,7 pp (README) vom Tick-Interrupt stammt, der den Superloop ebenso phasenstarr unterbricht,
   ist offen [Einschätzung]. T-L07 sollte deshalb 1 kHz **und** 100 Hz messen. Seit 2026-09-12 gibt es
   100 Hz nicht mehr (Abschnitt 13); 1 kHz und 5 kHz sind beide phasenstarr und trennen die Deutung
   nicht [abgeleitet]. T-L07 misst beide und liest `luecke_max_us`.
   Rückfälle nach der Messung, Entscheidung Jan: `task_diag` auf Core 0 (dort weckt `task_http`
   ebenfalls im Millisekundentakt – nur bedingt besser) oder Auswertung nach Phasenlage statt
   Probenanteil (ändert das Verfahren, Auftrag §7.5 sagt „unverändert“).
6. **`arduino_events` auf Core 1.** Bei WLAN-Ereignissen kann sie den Tick verzögern. Erst messen
   (`tick_max_us`, `tick_verfehlt` bei Verbindungswechseln); Rückfall `-DARDUINO_EVENT_RUNNING_CORE=0`
   über `build_unflags` und `build_flags`.
7. ~~**JSON-Puffer**~~ – geklärt mit C5: der ungünstigste Fall braucht 3250 Byte, der Puffer hat
   jetzt 4096 (Abschnitt 9).
