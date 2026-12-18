# Auftrag: Labor XIAO ESP32-S3 – Tasks, Module, CAN-Kreuzschaltung

Stand 2026-09-11 · Version 1.1 · Auftraggeber Jan · Bearbeiter Claude Code
Ablage: `Code/esp32s3/docs/plan/auftrag-lab-can.md`

**Hardware-Stand [Fakt]:** Verfügbar ist **ein** XIAO ESP32-S3 mit **einem** DEBO CAN MCP2518
und dem Breadboard (LED, Taster). Der zweite Satz ist bestellt. Deshalb ist Stufe 2 geteilt:
2a läuft mit einem Knoten im Schleifenmodus des MCP2518FD, 2b (Kreuz) wartet auf die Lieferung.
Alles für 2b wird trotzdem gebaut und mit Protokollvorlage abgelegt; nur Gate G-L2b bleibt offen.

**Hauptziel.** Zwei Seeed XIAO ESP32-S3 mit je einem DEBO CAN MCP2518 (Soldered 333020),
Taster, PWM und LED. Kreuzschaltung: Taster A schaltet LED B, Taster B schaltet LED A.
Jeder Knoten liefert sein eigenes Dashboard über WLAN. Das bestehende Testprogramm
(`src/main.cpp`, `src/dashboard.html`) wird dafür in drei Stufen umgebaut – wartbar,
echtzeitfähig, nach dem Prinzip „teile und herrsche".

Der Auftrag folgt dem Kernprozess nach Schäuffele/Zurawka (Kap. 4.3–4.12): erst logische
Architektur, dann technische, dann Software-Architektur und Komponenten, dann Test und
Integration. Vor jeder Implementierung steht ein Entwurf als Tabelle oder Pseudocode
(Goll/Stamm: Problem → Algorithmus → Zustände → erst dann C).

---

## 0. Grundregeln für die Bearbeitung

1. **Zuerst lesen:** `CLAUDE.md` (falls vorhanden), `README.md`, `platformio.ini`, `Makefile`,
   `src/main.cpp`, `src/dashboard.html`, `src/zugang_vorlage.h`, `docs/`. Danach Ist-Stand in
   drei Sätzen bestätigen, bevor etwas geändert wird.
2. **Nie flashen.** `make flashen` läuft nur durch Jan. Claude Code baut (`pio run`), testet
   (`pio test -e native`, `node --test`) und liefert Protokollvorlagen.
3. **Haltepunkte (HP) einhalten** – siehe Abschnitt 9. An jedem HP anhalten, Stand berichten,
   Freigabe abwarten.
4. **Sprache:** Deutsch in Doku, Bezeichnern und Kommentaren. Kommentare im Quelltext ohne
   Umlaute (ASCII, wie bisher in `main.cpp`: „ueber", „Aenderung"); Markdown mit Umlauten.
5. **Berichte trennen** `[gemessen]` / `[erwartet]` / `[abgeleitet]` wie die README. Keine
   Zahl ohne Herkunft.
6. **Nichts stillschweigend streichen.** Jede Funktion des heutigen Programms (seriell `s l b h`,
   alle `/api/*`-Routen, Pegelprobe, Prell-Historie, Pull-up-Gegenprobe, Blinktest, WLAN
   STA→AP) bleibt erhalten und muss die README-Prüfschritte 1–11 und D1–D10 weiterhin bestehen.
7. **Bibliotheken:** neu nur `pierremolinaro/ACAN2517FD` (geprüft 2.1.16). Kein ArduinoJson,
   kein AsyncWebServer. JSON bleibt handgebaut (kein Heap, deterministisch), zieht aber in ein
   eigenes Modul.
8. **Commits** klein, deutsch, ein Thema je Commit; generierte Dateien (`can/generiert/`,
   `src/dashboard.html`) werden mit versioniert.
9. **Repos:** Das Labor liegt im Lernpfad-Repo unter `Code/esp32s3`. Der DBC-Werkzeugweg aus
   `amr-projekt` (K2: cantools, `can_dbc_check`, Signalkatalog) wird als Muster übernommen –
   Skripte nach `tools/` kopieren und anpassen, Namenskonvention von `amr_vehicle.dbc`
   beibehalten. Pfad zu `amr-projekt` bei Jan erfragen, falls nicht im Dateisystem sichtbar.

---

## 1. Ausgangslage [Fakt]

- Firmware: eine Übersetzungseinheit, 1300 Zeilen, 41 Zustandsvariablen auf Dateiebene,
  Superloop mit `delay(1)`; Arduino-Kern 2.0.17 auf ESP-IDF 4.4.7, PlatformIO 6.2.0,
  espressif32 7.1.2, C++17, `-Wall -Wextra` nur für `src/`.
- Blockierend im Anwendungspfad: `pegel_messen()` 20 ms Busy-Loop; `server.handleClient()`
  (Kern wartet bis 5 s auf Client-Daten, `WiFiClient::write` bis 10 × 1 s); `Serial.printf`
  in `taster_auswerten()`.
- Gut und zu erhalten: Umkehr nur in `LED_AN`/`TASTER_GEDRUECKT`; `Quelle`-Verfolgung;
  405/400/409; JSON-Überlauf → 500; SSE mit `MSG_DONTWAIT`; `zugang.h`-Muster
  (`__has_include`, gitignoriert, `static_assert`); Selbstmessung `schleife.max_ms`,
  `http.max_ms`; Rohflanken-ISR als Diagnosewert.
- Dashboard: eine Datei (46 KB), CSS/JS inline, Tokens in `:root`, SSE mit Polling-Rückfall,
  Regler-Koaleszierung, Neustart-Erkennung, aria-live. Schwächen: DOM-IDs und JSON-Felder in
  jeder Anzeigefunktion verschweißt; `zeichnen()` rendert alles; `HISTORIE_MAX=16` und
  „gebaut für 8 MB" fest im JS; Schema-Feld `v` im JSON vorhanden, aber ungelesen.
- Gemessen (README 2026-09-10): Pegelprobe ok, 49,1–49,3 % bei Soll 50 %, ~19 500 Proben/20 ms;
  Taster schließt sauber, prellt beim Öffnen (bis 11 Rohflanken); Dashboard-Befehl vom Handy
  samt Antwort meist ≤ 30 ms [abgeleitet].

## 2. Getroffene Entscheidungen (nicht neu verhandeln)

| Nr. | Entscheidung |
|---|---|
| E1 | Topologie symmetrisch: beide Knoten WLAN + CAN + eigenes Dashboard |
| E2 | Funktion Kreuz: Taster A → LED B, Taster B → LED A; `l` und Dashboard schalten lokal |
| E3 | Classic CAN 500 kbit/s als Hauptpfad; CAN FD (500 kbit/s + 2 Mbit/s) als eigene Build-Umgebung |
| E4 | Arduino-Kern bleibt; FreeRTOS-Tasks darunter; Treiber ACAN2517FD |
| E5 | Latenzbudget: siehe LNFA-01/02 in Abschnitt 4 |
| E6 | Signalkatalog als `.dbc`, Werkzeugweg aus K2 (cantools, `can_dbc_check`) |
| E7 | Dashboard aus Modulquellen gebaut, Ergebnis eine Datei, ohne npm/Bundler |
| E8 | Hand-JSON bleibt, im eigenen Modul; Schema-Version `v` wird auf 2 gehoben und geprüft |

## 3. Stufen und Gates

```
Stufe 1   "Tasks ohne CAN"       Modulschnitt, Tasks, Dashboard-Module, Host-Tests
          Verhalten identisch zu heute.            Hardware: 1 Board       Gate G-L1
Stufe 2a  "CAN solo, Schleife"   Knoten-Konfig, MCP2518FD-Inbetriebnahme, DBC, Kreuz-
          logik gegen sich selbst (Schleife intern/extern), Latenz L1s, Verlust,
          Karten 05/06                             Hardware: 1 Board + 1 Modul   Gate G-L2a
Stufe 2b  "CAN Classic Kreuz"    zwei Knoten, Kreuz, L1, RTT, Verlust, 60 Ohm
                                                   Hardware: 2 Boards + 2 Module Gate G-L2b
Stufe 3   "CAN FD"               *_fd-Umgebungen, FD-Nachrichten, Messungen wiederholt
                                                   Hardware: 2 Boards + 2 Module Gate G-L3
```

Jede Stufe endet mit einem Haltepunkt; Jan flasht und misst; die Messwerte kommen in die
README unter „Gemessene Ausgabe". Stufe 2b wird vollständig implementiert, solange der zweite
Satz fehlt – Knoten-Umgebungen, DBC, Kreuz, Protokollvorlagen –, nur die Messung wartet.

**Schleifenmodus (Stufe 2a).** Der MCP2518FD kennt `InternalLoopBack` (ohne Transceiver, ohne
Bus) und `ExternalLoopBack` (über den Transceiver, Frames erscheinen auf CANH/CANL, keine
Bestätigung durch einen zweiten Knoten nötig). In beiden Modi empfängt der Knoten seine eigenen
Frames. Die Firmware bildet dann empfangene eigene IDs auf die Partner-IDs ab
(0x10x ↔ 0x11x, 0x120 ↔ 0x121, 0x130 ↔ 0x131, 0x080 → 0x082, 0x083 → 0x081) – der Knoten ist
sein eigener Partner: Taster A schaltet über den CAN-Umweg LED A, Quelle `can`. Das prüft SPI,
Treiber, Zyklussender, Packen/Entpacken, Kreuzlogik und die Tasks am echten Controller. Was es
**nicht** prüft: Arbitrierung, Bestätigung, Buslast durch einen zweiten Sender, Abschluss
60 Ω. Die Schleifenlatenz L1s ist deshalb eine untere Schranke für L1, kein Ersatz.

---

## 4. Anforderungen

### 4.1 Funktional (LFA)

| Nr. | Anforderung | Stufe |
|---|---|---|
| LFA-01 | Alle heutigen Funktionen bleiben (Abschnitt 0, Regel 6) | 1 |
| LFA-02 | Knotenrolle A/B kommt aus der Build-Umgebung; Hostname `amr-knoten-a`/`-b`, AP-SSID `AMR-KNOTEN-A`/`-B` | 2 |
| LFA-03 | Taster A schaltet LED B um, Taster B schaltet LED A um; der lokale Taster schaltet die lokale LED **nicht** | 2 |
| LFA-04 | `l`, Dashboard-Knopf und Blinktest wirken lokal; Quelle `can` kommt hinzu | 2 |
| LFA-05 | Leuchtanteil und Frequenzstufe sind lokal (eigenes Dashboard); der Partner überträgt nur Soll | 2 |
| LFA-06 | Jeder Knoten sendet Heartbeat, Taster, LED-Befehl, LED-Status, Quittung, Ping/Pong, Fehler (Abschnitt 6) | 2 |
| LFA-07 | Partner-Ausfall (kein Heartbeat 500 ms) wird angezeigt und gezählt; die LED behält ihren Zustand | 2 |
| LFA-08 | Dashboard zeigt Karten 05 CAN und 06 Partner; Schema `v=2`; bei fremdem Schema Hinweis statt Absturz | 2 |
| LFA-09 | Seriell neu: `c` CAN-Status, `p` Ping-Statistik, `f` Flut-Test 60 s, `t` Task-Statistik | 2 |
| LFA-10 | FD-Umgebung: Datenphase 2 Mbit/s, Nachricht `X_Diagnose` 64 Byte; Mischbetrieb Classic/FD wird als Fehler gemeldet | 3 |
| LFA-11 | Ausbaustufe `solo` (ohne CAN) bleibt baubar – das ist das Breadboard-Testprogramm | 1–3 |
| LFA-12 | Schleifenmodus zur Laufzeit: seriell `x` schaltet Normal → Schleife extern → Schleife intern → Normal; im Schleifenmodus gelten empfangene eigene Nachrichten als Partner-Nachrichten (ID-Abbildung, Abschnitt 3); Karte 05 und `c` zeigen den Modus; Startmodus per `build_flags` (`-DCAN_START_SCHLEIFE=1` für 2a) | 2a |

### 4.2 Nicht funktional (LNFA)

| Nr. | Anforderung | Soll | Deadline / Grenze | Messung |
|---|---|---|---|---|
| LNFA-01 | L1 Software-Kette: entprellte Druckflanke auf A bis `ledcWrite` auf B | ≤ 5 ms | 10 ms | Abschnitt 7.3, Zähler `deadline_verfehlt` |
| LNFA-02 | L2 physisch: Tastendruck bis LED leuchtet | ≤ 30 ms | 50 ms bei 1 kHz, 60 ms bei 100 Hz | abgeleitet L1 + 20 ms + Periode; Stichprobe Oszilloskop D1(A)/D0(B) |
| LNFA-03 | Umlauf Ping → Pong | ≤ 5 ms | 10 ms | 1000 Pings, p50/p95/max |
| LNFA-04 | Frameverlust Normalbetrieb | 0 | 0 von 6000 je Knoten (10 min Heartbeat 100 ms) | Alive-Lücken |
| LNFA-05 | Flut-Test 500 Frames/s über 60 s | 0 | ≤ 0,1 % Verlust, kein Bus-Off, kein Reset | `f`, Zähler `rx_ueberlauf` |
| LNFA-06 | Tick der Anwendungstask 1 ms | Jitter ≤ 0,2 ms | max ≤ 1 ms | `tick_max_us`, `tick_verfehlt` |
| LNFA-07 | HTTP darf die Anwendung nie verzögern | – | `http.max_ms` ohne Wirkung auf LNFA-06 | Test T-L09 bei offenem Dashboard |
| LNFA-08 | Kein Heap-Bedarf nach `setup()` in Anwendung, CAN, HAL | – | `heap.min_frei` stabil über 10 min | Karte 04 |
| LNFA-09 | Bau warnungsfrei: `-Wall -Wextra -Werror` für `src/` | – | 0 Warnungen, alle Umgebungen | `pio run` |
| LNFA-10 | Dateien ≤ 500 Zeilen (Firmware und Web); Ausnahme generierter Code | – | – | `wc -l` |
| LNFA-11 | L1s Schleife extern: entprellte Druckflanke bis `ledcWrite` derselben LED über den CAN-Umweg (ein Knoten) | ≤ 3 ms | 10 ms | wie LNFA-01 mit Quittung an sich selbst; untere Schranke für L1 |
| LNFA-12 | Verlust Schleife extern: 10 min Heartbeat 100 ms + Flut `f` 60 s | 0 | 0 von 6000; Flut ≤ 0,1 % | Alive-Lücken, `rx_ueberlauf` |

Herleitung LNFA-01 [abgeleitet]: Tick A ≤ 1 ms, SPI + 8-Byte-Frame bei 500 kbit/s ≈ 0,3 ms,
Arbitrierung ≤ 0,3 ms (zwei Knoten), Treiber-Task → Anwendung B ≤ 1 ms, Tick B ≤ 1 ms,
`ledcWrite` → erste LOW-Flanke ≤ 1 ms bei 1 kHz. Summe ≈ 4–5 ms, Deadline mit Faktor 2.
50 ms für L2 liegt mit Faktor 2 unter der Wahrnehmungsschwelle von ~100 ms.

---

## 5. Architektur

### 5.1 Logische Systemarchitektur (Funktion ≠ Steuergerät)

```
Funktionen                          Signale (Sender -> Empfaenger)
F1 Taster erfassen (lokal)          X_Taster:      Gedrueckt, Betaetigungen, Rohflanken
F2 Fern-LED anfordern               X_LED_Befehl:  Soll, Zaehler, Zeitstempel     (X -> Partner)
F3 LED stellen (lokal, PWM)         X_LED_Status:  Soll, Blinkt, Hell, Hz, Quelle
F4 Befehl quittieren                X_Quittung:    Zaehler, Echo_Zeitstempel, Intern_us
F5 Lebenszeichen                    X_Heartbeat:   Alive, Laufzeit, Zustand, FD, Stufe
F6 Latenz messen                    X_Ping / X_Pong
F7 Fehler melden                    X_Fehler:      TEC, REC, Bus_Off, RX_Ueberlauf, Deadline_Verfehlt
F8 Bedienen/Anzeigen (HTTP/SSE)     lokal
F9 Diagnose (Pegel, Latenz, Tasks)  lokal
```

**Regel „Zustand statt Ereignis":** Der Befehl an den Partner trägt den gewünschten
Zustand und einen Zähler, nicht „toggle". Der Empfänger wendet ihn nur an, wenn der Zähler
sich ändert. Wiederholungen heilen einen Frameverlust, überschreiben aber keine lokale
Schaltung. Beispiel: A drückt → `Soll = !partner.led_soll`, `Zaehler++`; B setzt LED = Soll,
wenn `Zaehler != quittiert`, und antwortet mit `B_Quittung`.

**Zustandsautomaten** (Entwurfsnotiz vor dem Code, HP0):

| Automat | Zustände | Ereignisse | Ausgänge |
|---|---|---|---|
| Taster | offen, prellt, gedrueckt | Rohpegelwechsel, 20 ms stabil | entprellte Flanke, Ereignis im Ringpuffer |
| LED lokal | aus, an, blinkt | Befehl(Quelle), Blinkschritt, Abbruch | Tastgrad, `Quelle`, `seit_ms` |
| Fern-LED (Kreuz) | – (Zähler + Soll) | entprellte Druckflanke, Quittung | `X_LED_Befehl`, Latenz L1 |
| Partner | unbekannt, lebt, abwesend | Heartbeat, 500 ms ohne Heartbeat | Karte 06, Zähler `partner_timeout` |
| CAN | konfig, normal, eingeschraenkt, bus_off | Treiberstatus, Fehlerzähler | Karte 05, `X_Fehler` |
| Netz | verbinde, heimnetz, access_point | wie heute | wie heute |

### 5.2 Technische Systemarchitektur

Je Knoten [Fakt, Schaltplan Soldered V1.1.1]:

```
XIAO ESP32-S3                DEBO CAN MCP2518 (Soldered 333020)
5V   -------------------- 5V      Modul braucht 5 V: LDO SE5218 -> 3V3 fuer MCP2518FD
GND  -------------------- GND     und VIO des ATA6561; Transceiver-VCC 5 V; STBY an GND
D8  GPIO7  SCK ---------- SCK
D10 GPIO9  MOSI --------- SDI
D9  GPIO8  MISO --------- SDO     3,3-V-Pegel (MCP2518FD an 3V3) -> ESP32-S3-sicher
D3  GPIO4  ------------- nCS
D2  GPIO3  ------------- INT      Sammelinterrupt; INT0/INT1 bleiben frei
D0  GPIO1  LED (PWM, aktiv LOW)   wie bisher: 3V3 -[3k9]->|- D0
D1  GPIO2  Taster (aktiv LOW)     wie bisher: 3V3 -[10k]- D1, Taster nach GND
CANH/CANL beider Module verdrillt, GND mitfuehren
JP1 (120 Ohm) auf BEIDEN Modulen schliessen -> 60 Ohm messbar (spannungsfrei)
```

Quarz 40 MHz → `ACAN2517FDSettings::OSC_40MHz`. SPI-Takt der Bibliothek nach Init
= 40 MHz · 2/5 = 16 MHz: Leitungen kurz, `begin()`-Fehlercode im seriellen Kopf ausgeben.
Bitraten: Classic 500 kbit/s (`Normal20B`); FD 500 kbit/s + `DataBitRateFactor::x4`
(`NormalFD`, ISO-CRC an). Buslast im Normalbetrieb [abgeleitet]: ≈ 120 Frames/s · ~130 Bit
≈ 16 kbit/s ≈ 3 % bei 500 kbit/s.

**Aufbau mit einem Knoten (Stufe 2a):** Verdrahtung wie oben, JP1 auf dem einen Modul
geschlossen (120 Ω zwischen CANH und CANL), nichts weiter am Bus. Schleife extern treibt den
Transceiver gegen diesen Abschluss; mit dem Multimeter [erwartet, nach eigener CAN-Notiz]:
CANH ≈ CANL ≈ 2,5 V im Ruhezustand, unter Frames sinkt der Mittelwert an CANL und steigt an
CANH; Differenz ≈ 2 V nur mit Oszilloskop während dominanter Bits sichtbar. Kommt der zweite
Satz, JP1 dort ebenfalls schließen und die 60 Ω spannungsfrei messen (T-L11).

### 5.3 Software-Architektur

Schichten, Abhängigkeiten nur nach unten; `app/` kennt weder HTTP noch SPI noch `millis()`:

```
app/    Zustand (ein Schreiber), Automaten, Kreuzlogik, Befehls-Queue      hostfaehig
can/    Signalkatalog (generiert), Packen/Entpacken, Zyklusplan             hostfaehig
diag/   Pegelprobe, Laufzeit-/Task-Messung, Latenzstatistik
net/    WLAN, HTTP-Routen, JSON-Schreiber, SSE
cli/    serielle Befehle
log/    Log-Queue -> Serial (nie aus der Anwendung heraus drucken)
hal/    LEDC, GPIO+ISR, ACAN2517FD-Adapter
konfig/ pins.h, knoten.h (aus build_flags), zugang.h (gitignoriert)
```

Tasks (Arduino: `setup()`/`loop()` laufen auf Core 1; WiFi/lwIP auf Core 0):

```
ACAN2517Handler  Bibliothek  Prio 16  ungepinnt  INT -> Semaphore -> SPI -> Treiber-FIFO
task_anwendung   Core 1      Prio 4   Stack 4096 Tick 1 ms (vTaskDelayUntil):
                                                  receive() leeren -> Befehls-Queue lesen ->
                                                  Taster -> LED -> Kreuz -> Zyklussender ->
                                                  Snapshot schreiben
task_diag        Core 1      Prio 1   Stack 2048 Pegelprobe auf Anforderung (Busy-Wait erlaubt)
task_http        Core 0      Prio 2   Stack 8192 handleClient(), SSE, CLI, Log-Ausgabe
loop()           beendet sich nach setup() mit vTaskDelete(NULL)
```

Datenfluss:

```
HTTP/CLI/CAN-RX ---Befehl{typ, wert, quelle, t_us}---> Queue(16) ---> task_anwendung
task_anwendung  ---Zustand (memcpy unter Mutex, <= 50 us)---> Snapshot ---> HTTP/SSE/CLI/diag
task_diag       ---Befehl{pegel_ergebnis}---> Queue
task_anwendung  ---Log{96 Zeichen}---> Log-Queue(16) ---> task_http -> Serial
```

**Regel „ein Schreiber":** Nur `task_anwendung` schreibt `Zustand`. Alle anderen lesen Kopien
und senden Befehle. Der ISR-Zähler `rohflanken` bleibt `volatile` und wird nur in der
Anwendung gelesen. `tryToSend()`/`receive()` nur aus `task_anwendung`; die Bibliothek
synchronisiert sich mit ihrer eigenen Task selbst.

Dateien (Vorgabe, Namen dürfen angepasst werden, Schnitt nicht):

```
src/main.cpp                     nur Start: knoten.h, Module init, Tasks anlegen
src/konfig/pins.h                D0..D10 -> Bedeutung
src/konfig/knoten.h              KNOTEN_ID, HOSTNAME, AP_SSID, STUFE, CAN_AKTIV, CAN_FD
src/konfig/zugang_vorlage.h      wie heute
src/app/zustand.h/.cpp           struct Zustand, Snapshot, struct Befehl, Queue
src/app/led_automat.h/.cpp       tastgrad(), Quellen, Blinktest
src/app/taster.h/.cpp            Entprellung, Ereignisringpuffer (Zeit als Parameter)
src/app/kreuz.h/.cpp             Befehl/Quittung, Partner-Ueberwachung, L1-Berechnung
src/app/anwendung.cpp            task_anwendung
src/can/zyklus.h/.cpp            Sendeplan: "bei Aenderung sofort, sonst alle N ms"
src/can/signale.h                Wrapper um can/generiert/lab_can.h
src/hal/led_pwm.*  hal/taster_gpio.*  hal/can_mcp2518fd.*
src/diag/pegelprobe.*  diag/laufzeit.*  diag/latenz.*
src/net/wlan.*  net/http_api.*  net/json.*  net/sse.*
src/cli/seriell.*   src/log/log.*
```

Build-Umgebungen in `platformio.ini`:

| env | build_flags | Zweck |
|---|---|---|
| `solo` | `-DSTUFE=1` | heutiges Testprogramm, ein Board, ohne CAN (Breadboard) |
| `knoten_a`, `knoten_b` | `-DSTUFE=2 -DKNOTEN_ID=1/2 -DCAN_AKTIV=1` | Classic 500 kbit/s |
| `knoten_a_fd`, `knoten_b_fd` | zusätzlich `-DCAN_FD=1` | FD 500 k + 2 M |
| `native` | `platform = native`, `test_framework = unity` | Host-Tests für `app/`, `can/`, `net/json` |

`lib_deps = pierremolinaro/ACAN2517FD@^2.1.16` nur in den Knoten-Umgebungen.
`build_src_flags` um `-Werror` ergänzen. Makefile: `ENV=solo` als Vorgabe, `make bauen
ENV=knoten_a`, `make flashen ENV=knoten_a PORT=…`, neu `make dashboard`, `make test`.

### 5.4 Dashboard

```
web/src/index.html                Geruest, Karten 01-06
web/src/css/tokens.css            :root-Tokens (AMR-Farbdesign, unveraendert)
web/src/css/layout.css  karten.css
web/src/js/format.js              zahl, dauer, hzText, zeitText   (UMD: node + Browser)
web/src/js/modell.js              Zustand halten, Schema pruefen (v=2), Neustart erkennen,
                                  Historie-Map, Aenderungsflags je Karte
web/src/js/transport.js           SSE + Polling + Backoff + visibilitychange
web/src/js/karten/led.js pwm.js taster.js board.js can.js partner.js
web/manifest.txt                  Reihenfolge der Dateien
web/test/*.test.js                node --test fuer format.js, modell.js
tools/dashboard_bauen.py          inliniert nach src/dashboard.html (extra_scripts = pre:)
```

Regeln: kein npm, kein Bundler; jede JS-Datei ein IIFE, das sich in `window.Dash`
registriert; `zeichnen()` ruft nur Karten mit gesetztem Änderungsflag; Konstanten, die die
Firmware kennt (Ringpuffergröße, Flash-Sollgröße, Toleranz), kommen aus dem JSON, nicht aus
dem JS; `innerHTML` nur mit Zahlen oder durch DOM-Bausteine ersetzen. Das Erscheinungsbild
bleibt pixelgleich zur heutigen Seite (Karten 01–04); Karten 05 und 06 folgen demselben
Kartenmuster (`.card`, `.sec-head`, `.block` Soll/Ist, `.readouts`, `.verdict`).

JSON-Erweiterung (`v: 2`):

```
knoten  {id, rolle, stufe, fd, bau}
can     {aktiv, modus, bitrate, bitrate_daten, tec, rec, bus_off, rx, tx,
         rx_ueberlauf, tx_voll, fehler_treiber}
partner {id, lebt, alter_ms, alive, verpasst, taster{gedrueckt, betaetigungen},
         led{soll, hell_prozent, quelle}, timeouts}
latenz  {l1_letzte_us, l1_max_us, l1_p95_us, deadline_verfehlt,
         rtt_p50_us, rtt_p95_us, rtt_max_us, pings, pongs}
tasks   {tick_max_us, tick_verfehlt, anwendung_max_us, diag_max_us, http_max_ms,
         log_verworfen}          (ersetzt "schleife")
konst   {ereignis_anzahl, flash_gebaut_mb, toleranz_pp, entprell_ms, partner_timeout_ms}
```

---

## 6. Signalkatalog `can/lab_can.dbc`

Knoten `Knoten_A`, `Knoten_B`. Ein Katalog für Classic und FD; FD-Nachrichten tragen
`VFrameFormat = CAN_FD` und werden im Classic-Build ausgeschlossen. Zyklus: „bei Änderung
sofort, sonst alle N ms" (Attribut `GenMsgCycleTime`), Mindestabstand 10 ms.

| ID | Nachricht | Sender | DLC | Zyklus | Signale (Bit) |
|---|---|---|---|---|---|
| 0x080 | `A_Ping` | A | 8 | 100 ms | Zeitstempel_us 32, Folge 8 |
| 0x081 | `B_Pong` | B | 8 | Antwort | Echo_Zeitstempel_us 32, Folge 8, Intern_us 16 |
| 0x082 | `B_Ping` | B | 8 | 100 ms | wie A_Ping |
| 0x083 | `A_Pong` | A | 8 | Antwort | wie B_Pong |
| 0x100 | `A_LED_Befehl` | A | 8 | Änd. + 100 ms | Soll 1, Zaehler 8, Zeitstempel_us 32 |
| 0x101 | `A_Taster` | A | 8 | Änd. + 100 ms | Gedrueckt 1, Betaetigungen 16, Rohflanken 16, Druckdauer_ms 16 |
| 0x102 | `A_LED_Status` | A | 8 | Änd. + 100 ms | Soll 1, Blinkt 1, Hell_Prozent 7, Hz_Stufe 2, Quelle 3, Seit_ms 16 |
| 0x103 | `A_Quittung` | A | 8 | Antwort | Zaehler 8, Echo_Zeitstempel_us 32, Intern_us 16 |
| 0x110–0x113 | `B_LED_Befehl` … `B_Quittung` | B | | | wie A |
| 0x120 | `A_Heartbeat` | A | 8 | 100 ms | Alive 8, Laufzeit_s 24, Zustand 3, FD 1, Stufe 2 |
| 0x121 | `B_Heartbeat` | B | | | |
| 0x130 | `A_Fehler` | A | 8 | 1 s | TEC 8, REC 8, Bus_Off 1, RX_Ueberlauf 8, Deadline_Verfehlt 16, Partner_Timeout 8 |
| 0x131 | `B_Fehler` | B | | | |
| 0x140 | `A_Diagnose` (FD) | A | 64 | 1 s | Heap_Frei 32, Heap_Min 32, Tick_Max_us 32, HTTP_Max_us 32, RTT_p50/p95/max 3×16, Bau_Kennung 16 Byte ASCII |
| 0x141 | `B_Diagnose` (FD) | B | 64 | 1 s | wie A |

Ping/Pong haben die niedrigsten IDs, damit die Latenzmessung nicht hinter Heartbeats wartet.
Quelle-Werte: 0 start, 1 taster, 2 befehl, 3 dashboard, 4 blinktest, 5 can.
`tools/can_dbc_check.py` prüft: IDs eindeutig, Classic-DLC ≤ 8, Signale ohne Überlappung,
jede Nachricht hat Sender und Zyklus, FD-Attribut nur auf 0x140/0x141.
`tools/dbc_generieren.sh` erzeugt `can/generiert/lab_can.{h,c}` mit cantools.

---

## 7. Komponenten und Verhalten (4.6)

### 7.1 Taster (`app/taster`)

Schnittstelle: `void taster_tick(Taster&, bool roh_gedrueckt, uint32_t jetzt_ms,
uint32_t rohflanken)` → liefert `Flanke{keine, gedrueckt, losgelassen}`. Zeitbasierte
Entprellung 20 ms wie heute; Rohflanken-Differenz ins Ereignis; Ringpuffer 16 mit
fortlaufender `nr`. Kein `millis()`, kein `digitalRead()` in der Datei.

### 7.2 LED (`app/led_automat`)

`tastgrad()` unverändert (255-Regel, Kommentar behalten). `led_setzen(an, quelle)`,
`hell_setzen()`, `frequenz_setzen()`; Blinktest als Automat mit `blink_rest`;
ausdrückliche Schaltung bricht ab wie heute. Ausgabe ist ein Struct `LedAusgabe{tastgrad,
hz}`, das die HAL schreibt – der Automat ruft `ledcWrite` nicht selbst.

### 7.3 Kreuz (`app/kreuz`)

```
Druckflanke lokal (t0 = micros):
    befehl.soll     = !partner.led_soll   (letzter bekannter Status, sonst true)
    befehl.zaehler += 1
    befehl.t_us     = t0
    -> X_LED_Befehl sofort senden; Zyklussender wiederholt alle 100 ms

Empfang Y_LED_Befehl (t_rx = micros beim receive()):
    wenn zaehler != quittiert:
        LED lokal = soll, Quelle = can
        quittiert = zaehler
        intern_us = micros() - t_rx
        -> X_Quittung{zaehler, echo = t_us, intern_us} sofort senden

Empfang Y_Quittung (t3 = micros):
    rtt = t3 - echo  (uint32-Differenz, wrap-sicher)
    l1  = (rtt - intern_us) / 2 + intern_us      [Annahme: Hin- und Rueckweg gleich]
    Statistik l1_letzte, l1_max, p95 (Ringpuffer 64); deadline_verfehlt++ wenn l1 > 10 ms
```

Partner: Heartbeat-Alive lückenlos zählen (`verpasst`), `alter_ms` seit letztem Heartbeat,
`lebt = alter_ms < 500`. Bei Übergang lebt → abwesend: `timeouts++`, Log-Zeile, LED bleibt.

### 7.4 CAN-Adapter (`hal/can_mcp2518fd`)

`begin()` mit `ACAN2517FD can(PIN_CAN_CS, SPI, PIN_CAN_INT)`, `SPI.begin(D8, D9, D10, D3)`,
Settings je Umgebung (5.2). Fehlercode von `begin()` seriell und im JSON (`fehler_treiber`).
Fehlerzähler aus `errorCounters()` (TEC/REC), Modus aus `currentOperationMode()`,
`hardwareReceiveBufferOverflowCount()`, `driverTransmitBufferCount()` (tx_voll bei 16).
Classic-Frames als `CANFDMessage` mit `type = CAN_DATA`. Empfang: `receive()` in einer
Schleife bis leer, höchstens 32 je Tick, Rest zählt `rx_stau`.

Schleifenmodus: `setOperationMode(ExternalLoopBack | InternalLoopBack | Normal20B/NormalFD)`
zur Laufzeit über Befehl `can_modus` aus der CLI (`x`). Die ID-Abbildung eigene → Partner-IDs
sitzt **nicht** im Adapter, sondern im Wrapper `can/signale` hinter einem Flag `schleife` im
Zustand: der Adapter liefert rohe Frames, der Wrapper entscheidet, als wessen Nachricht ein
Frame gilt. So bleibt der Adapter identisch für 2a und 2b, und die Abbildung ist hostfähig
testbar (T-L04). Im Schleifenmodus zählt `X_Fehler.TEC/REC` weiter – Werte ungleich 0 sind
dort ein Hinweis auf SPI- oder Bitzeit-Probleme, nicht auf den Bus.

### 7.5 Pegelprobe (`diag/pegelprobe`)

Unverändert im Verfahren (ganze Perioden, `digitalRead` am Pad, Toleranz 5 pp), aber in
`task_diag`; Anforderung über Befehl `pegel_anfordern`, Ergebnis über Befehl
`pegel_ergebnis`. Läuft nie während Blinktest oder offener Entprellung (Prüfung in der
Anwendung vor der Anforderung). Erwartung: Probenzahl sinkt gegenüber 19 500/20 ms, weil
`task_anwendung` jede Millisekunde verdrängt – Wert dokumentieren, nicht „reparieren".

### 7.6 Laufzeitmessung (`diag/laufzeit`)

`tick_max_us` (Abstand zweier Ticks − 1000), `tick_verfehlt` (> 1100 µs),
`anwendung_max_us` (Dauer eines Ticks), `http_max_ms`, `diag_max_us`; je Sekunde und seit
Start wie heute. Sichtbar in Karte 04, seriell `t`, und in `X_Diagnose` (FD).

### 7.7 Netz, HTTP, SSE, CLI

Verhalten wie heute; `net/http_api` liest nur den Snapshot und sendet Befehle. `handleClient()`
bleibt synchron – in `task_http` darf er blockieren. Neue Routen: keine; die Erweiterung
kommt über das JSON. CLI ergänzt `c p f t`.

---

## 8. Design- und Kodierregeln (4.7)

- C++17, `-Wall -Wextra -Werror` für `src/`. Keine Warnung wird mit `#pragma` unterdrückt.
- Kein `new`/`malloc`/`String` in `app/ can/ hal/ diag/`; `String` nur in `net/` für
  IP-Text wie bisher. Feste Puffer, Größen als `constexpr` mit Einheit im Namen
  (`_ms`, `_us`, `_hz`, `_byte`).
- `app/` und `can/` ohne `Arduino.h`: Zeit und Pegel kommen als Parameter (hostfähig).
- ISR nur `IRAM_ATTR`, nur Zähler oder Semaphore.
- Kein `Serial` aus `task_anwendung`; `log_schreiben()` in die Log-Queue, `log_verworfen`
  zählt Überlauf.
- Zeitvergleiche wrap-sicher (`(int32_t)(jetzt - faellig) >= 0`) wie heute.
- Jede Headerdatei beginnt mit: Zweck, Besitzer-Task, Schnittstelle, Zeitverhalten
  (geschätzte Maximaldauer), Quellenhinweis auf Kern-/Bibliotheksstellen wie in `main.cpp`.
- Generierter Code wird nicht editiert; Anpassungen über den Wrapper `can/signale.h`.
- `zugang.h`-Mechanik unverändert; `knoten.h` liest ausschließlich `build_flags`.

---

## 9. Haltepunkte und Abnahme

| HP | Nach | Lieferung | Freigabe durch |
|---|---|---|---|
| HP0 | Lesen + Entwurf | `docs/entwurf/architektur.md`: Schichten, Tasks, Datenfluss, alle Automaten aus 5.1 als Tabellen, Dateiliste, offene Fragen | Jan |
| HP1 | Stufe 1 gebaut | `solo` und `native` grün, `-Werror`, Dashboard aus Modulen pixelgleich, Protokollvorlage T-L07 | Jan flasht, misst T-L07; G-L1 |
| HP2a | Stufe 2a gebaut | `knoten_a` grün mit `-DCAN_START_SCHLEIFE=1`, DBC + Check + generierter Code, ID-Abbildung getestet, Karten 05/06, Protokollvorlagen T-L08a/T-L09a/T-L10a | Jan flasht das eine Board, misst; G-L2a |
| HP2b | Stufe 2b gebaut | `knoten_a/b` grün, Protokollvorlagen T-L08–T-L11; bis zur Lieferung nur Bau und Host-Tests | Jan misst nach Lieferung; G-L2b |
| HP3 | Stufe 3 gebaut | `*_fd` grün, Diagnose 64 Byte, Protokollvorlage T-L12 | Jan misst; G-L3 |

Reihenfolge, solange der zweite Satz fehlt: HP0 → HP1 → HP2a → HP2b (Bau) → HP3 (Bau).
Die Messungen zu HP2b und HP3 folgen nach der Lieferung; bis dahin gilt der Stand als
„gebaut, nicht gemessen" und wird so in der README geführt.

Gate-Kriterien:
- **G-L1:** T-L01–T-L07 bestanden; README-Prüfschritte 1–11 und D1–D10 mit denselben
  Werten wie 2026-09-10 (Pegelprobe ok, Rohflanken-Muster, Umschalten aus drei Quellen);
  `t` zeigt `tick_verfehlt = 0` über 10 min bei offenem Dashboard (LNFA-06/07).
- **G-L2a:** T-L08a–T-L10a bestanden; `begin()` = 0; LNFA-06/07 mit aktivem CAN; LNFA-11
  und -12 erfüllt; Karte 05 zeigt Modus, TEC/REC = 0 in Schleife extern.
- **G-L2b:** T-L08–T-L11 bestanden; LNFA-01, -03, -04, -05 erfüllt; 60 Ω gemessen.
- **G-L3:** T-L12 bestanden; LNFA-01/03/04 im FD-Betrieb erneut erfüllt.

---

## 10. Tests (4.8–4.12)

| Nr. | Ebene | Inhalt | Wer |
|---|---|---|---|
| T-L01 | native | Entprellung: Prellfolgen aus der README (1, 2, 3, 11 Rohflanken; 44 ms kürzester Druck) ergeben genau eine Flanke je Richtung; 20 ms stabil | CC |
| T-L02 | native | LED-Automat: Quellenwechsel, Blinktest ×3 (200 ms), Abbruch stellt Vorzustand her, `hell_setzen` wirkt nur bei „an" | CC |
| T-L03 | native | `tastgrad()`: 0 % → 255, 50 % → 128, 100 % → 0, 255-Regel | CC |
| T-L04 | native | DBC: Packen/Entpacken jeder Nachricht Round-Trip; `can_dbc_check` grün | CC |
| T-L05 | native | JSON-Schreiber: Überlauf → `voll`, Escaping der SSID | CC |
| T-L06 | node | `format.js` (Beispiele aus dem heutigen JS), `modell.js` (v≠2 → Hinweis; Laufzeit sinkt → Neustart) | CC |
| T-L07 | Board solo | Regression README 1–11 und D1–D10; `t` über 10 min | Jan |
| T-L08a | ein Knoten, Schleife intern | Kopf zeigt `CAN begin 0`, Modus „Schleife intern"; eigener Heartbeat kommt als Partner-Heartbeat an (Alive lückenlos, Karte 06 „lebt"); Taster schaltet die eigene LED über CAN um ×20, Quelle `can`; `l` und Dashboard weiterhin lokal; `x` wechselt den Modus ohne Neustart | Jan |
| T-L08b | ein Knoten, Schleife extern | wie T-L08a über den Transceiver; TEC/REC bleiben 0; Multimeter CANH/CANL im Ruhezustand ≈ 2,5 V (5.2); Karte 05 zeigt rx = tx | Jan |
| T-L09a | ein Knoten, Schleife extern | L1s: 100 Drücke bei offenem Dashboard; `l1_p95`, `l1_max`, `deadline_verfehlt` (LNFA-11); RTT 1000 Pings gegen sich selbst | Jan |
| T-L10a | ein Knoten, Schleife extern | Verlust 10 min (`verpasst = 0`); Flut `f` 60 s (LNFA-12); `heap.min_frei` stabil; `tick_verfehlt = 0` | Jan |
| T-L08 | zwei Knoten | Kreuz-Matrix: Taster A → LED B an/aus ×20, B → A ×20; `l` und Dashboard lokal; Quelle `can` angezeigt; Partner-Karte beidseitig | Jan |
| T-L09 | zwei Knoten | L1: 100 Drücke bei offenem Dashboard beider Knoten; `l1_p95`, `l1_max`, `deadline_verfehlt`; RTT 1000 Pings | Jan |
| T-L10 | zwei Knoten | Verlust: 10 min Normalbetrieb (`verpasst = 0`); Flut `f` 60 s (LNFA-05) | Jan |
| T-L11 | Hardware | 60 Ω zwischen CANH/CANL spannungsfrei; Partner-Ausfall durch Ziehen von CANH: Karte 06 „abwesend" nach 500 ms, LED bleibt | Jan |
| T-L12 | zwei Knoten FD | T-L08–T-L10 im FD-Build; `X_Diagnose` 64 Byte sichtbar; Mischbetrieb Classic/FD wird gemeldet | Jan |

Für T-L07–T-L12 (einschließlich T-L08a–T-L10a) liefert Claude Code Protokollvorlagen in `docs/messungen/` im Stil der
README-Tabellen (Spalten: Schritt, erwartet, gemessen, Urteil). Messwerte trägt Jan ein.

---

## 11. Dokumentation

- `README.md`: Abschnitte „Knoten und Umgebungen", „CAN-Verdrahtung" (5.2), „Signalkatalog",
  „HTTP-API" (JSON v2), „Prüfschritte CAN", „Gemessene Ausgabe" (Vorlagen).
- `docs/entwurf/architektur.md` (HP0), `docs/entwurf/signalkatalog.md` (aus DBC erzeugt).
- `docs/messungen/T-L07.md` … `T-L12.md` (Vorlagen).
- Schaltbild `images/…CAN…svg`: nicht Teil dieses Auftrags (Jan).

## 12. Offene Punkte (im Entwurf HP0 klären)

1. ACAN2517FD legt seine Task mit Stack 1024 an – prüfen, ob das auf dem S3 mit
   `taskDISABLE_INTERRUPTS` in `isr_poll_core` stabil ist (Flut-Test); sonst Fork mit
   größerem Stack als `lib/` einbinden.
2. Hz-Stufen-Kodierung (100 Hz, 1 kHz, 5 kHz → 0, 1, 2) im DBC als Value-Table.
3. Ob `A_Ping` und `A_LED_Befehl` dieselbe Latenzstatistik speisen oder getrennt bleiben
   (Vorschlag: getrennt – Ping ist Dauermessung, L1 ist Nutzweg).
4. Pfad zu den K2-Skripten in `amr-projekt`.

## Quellen

Hochgeladene Dateien (`main.cpp`, `dashboard.html`, `README.md`, `platformio.ini`,
`zugang_vorlage.h`); Schaltplan und BOM Soldered 333020 V1.1.1 (Hardware-Repo, 2021-07-12);
ACAN2517FD 2.1.16 Quelltext (`ACAN2517FD.cpp`, ESP32-Hinweis, Zeilen 15–56, 504–512, 353);
Schäuffele/Zurawka, Automotive Software Engineering, 7. Aufl., Kap. 2.4, 2.5, 2.6, 4.3–4.12;
Goll/Stamm, C als erste Programmiersprache, 9. Aufl., Kap. 22–23; Frei, Fehlerdiagnose an
vernetzten Systemen, 5. Aufl., S. 27–31, 35–36 (Gateway, Fehlererkennung); eigene CAN-Notiz
(Abschlusswiderstand 60 Ω, Bitraten 500 k/2 M).
