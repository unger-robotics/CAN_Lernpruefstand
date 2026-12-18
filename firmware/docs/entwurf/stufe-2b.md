# Entwurf Stufe 2b – CAN Classic Kreuz, zwei Knoten

Stand 2026-09-16 · HP2b: gebaut (15, 16), beide Boards auf `04f3e51` geflasht, T-L08 bis T-L11 nicht gemessen · freigegeben mit dem Plan am 2026-09-16. Auftrag: `docs/plan/auftrag-lab-can.md` v1.1.
Baut auf `docs/entwurf/stufe-2a.md` auf; dort ändern sich nur Nachträge (13).

Kennzeichnung wie in der README: `[gemessen]`, `[erwartet]`, `[abgeleitet]`, dazu `[Einschätzung]`. Budgets und Grenzen
ohne Kennzeichnung sind Vorgaben dieses Entwurfs.

---

## 1 Ausgangslage

1. **Firmware** (`5b79af4`): Stufe 2a ist rollenneutral geschnitten.
   - `can/signale` ordnet Rahmen nach Rolle und Schleife ein.
   - `app/kreuz` und `can/zyklus` kennen keinen Knoten, sondern nur „eigen“ und „Partner“.
   - Rolle B prüfen bisher nur die Host-Tests (`test_can_signale`).
2. **Umgebungen:** `knoten_a` startet in Schleife extern (`-DCAN_START_SCHLEIFE=1`); `knoten_b` fehlt. Beides war für HP2b
   vorgemerkt (2a §2.3, R8).
3. **Gemessen am Vortag des Plans** [gemessen 2026-09-16, `make bauen`, `make test` auf `5b79af4`]:
   - `solo` Flash 856 565, RAM 65 744 Byte; `knoten_a` Flash 885 429, RAM 68 432 Byte; beide ohne Warnung.
   - Unity 87/87, node 18/18, `can_dbc_check` 10/10.
4. **Hardware** (Jan, 2026-09-16): Der zweite Satz ist da.

   | Rolle | Board | USB-Seriennummer (= MAC) | Port am 2026-09-16 |
   |---|---|---|---|
   | A | XIAO ESP32S3 Plus, 16 MB | `E0:72:A1:D8:63:F8` | `/dev/cu.usbmodem101` |
   | B | XIAO ESP32S3 Standard oder Sense, 8 MB | `E8:06:90:A0:E5:14` | `/dev/cu.usbmodem1101` |

   Seriennummern und Ports [gemessen 2026-09-16 mit `ioreg -r -c IOUSBHostDevice -l -w0`, ohne Reset]. Die Ports
   wechseln mit dem Steckplatz; maßgeblich ist die Seriennummer.
5. **Befund am Code – die Flut-Bilanz stimmt mit zwei Knoten nicht.** `flut_bearbeiten` in `app/can_knoten.cpp` rechnet
   `empfangen` und `Luecken` aus den Partnerzählern des **Senders** (ebenso `c` in `cli/seriell_can.cpp` und der JSON-Block
   `can.flut`). In der Schleife sind Sender und Empfänger derselbe Knoten, mit zwei Knoten meldete A die rund 600
   Heartbeats von B statt der 30 000 eigenen [abgeleitet].

## 2 Entscheidungen

### 2.1 Umgebungen (R8)

| env | `build_flags` | Zweck |
|---|---|---|
| `knoten_a` | `-DSTUFE=2 -DKNOTEN_ID=1 -DCAN_AKTIV=1` | Knoten A, Start in Normal |
| `knoten_b` | `-DSTUFE=2 -DKNOTEN_ID=2 -DCAN_AKTIV=1` | Knoten B, Start in Normal |

- **Startmodus:** `CAN_START_SCHLEIFE` bleibt als Schalter in `konfig/knoten.h`, steht aber in keiner Umgebung mehr. Stufe 2a
  auf neuem Stand beginnt mit `x` (Normal → Schleife extern).
- **Offene Vorlagen 2a:** T-L08a §7, T-L09a §8 und T-L10a §7 nennen ausdrücklich `38e5e41` und bleiben so gültig.
- **Dashboard:** mit `src/zugang.h` im Heimnetz unter `amr-knoten-a.local` und `amr-knoten-b.local`, sonst Access Point
  `AMR-KNOTEN-A` bzw. `-B` (LFA-02, `konfig/knoten.h`). Zwei Dashboards zugleich öffnet der Mac nur im Heimnetz, weil er
  selbst im Heimnetz-WLAN bleibt.

### 2.2 Flag `flut` im Heartbeat (Entscheidung Jan, 2026-09-16)

- **Signal:** `flut` 1 Bit an Startbit 38 in `A_HEARTBEAT` und `B_HEARTBEAT` (frei: `zustand` 32,3 · `fd` 35,1 ·
  `stufe` 36,2). 1, solange die eigene Flut läuft (`FlutStand.laeuft`), also in jedem Flut-Heartbeat; im Nachlauf sendet
  der Knoten keinen Heartbeat, danach wieder mit 0.
- **Grund:** Nur der Empfänger zählt die Alive-Lücken. Mit dem Flag weiß er ohne Heuristik, welche Heartbeats zur Flut
  gehören – Zustand statt Ereignis (Auftrag §5.1).
- **Verworfen:**
  - ohne Protokolländerung von Hand mit `p` vor und nach der Flut rechnen: hängt an der seriellen Mitschrift, die Bytes
    verliert (T-L08a B1);
  - Ratenerkennung (Abstand unter 50 ms): Anfang und Ende unscharf, sobald der Takt des Senders stockt.
- **Verträglichkeit:** Eine ältere Firmware ignoriert Bit 38; DLC und Buslast bleiben gleich [abgeleitet].

### 2.3 Stempel beidseitig (Entscheidung Jan, 2026-09-16)

In der Schleife zerlegt `stempel_l1` die Kette Druck → Empfang → `ledcWrite` → Quittung auf einer Uhr (2a §4.1). Mit zwei
Knoten liegen die Hälften auf zwei Uhren; jeder Knoten stempelt deshalb, was er selbst sieht (6).

### 2.4 `make ports` (Entscheidung Jan, 2026-09-16)

Mit zwei Boards am Mac muss vor jedem Flash feststehen, welcher Port welches Board ist. `make ports` liest dazu die
IORegistry (7) – ohne den Port zu öffnen, also ohne Reset.

### 2.5 D0 aus dem RTC-IO-Mux (Plus-Entwurf §3.1)

B ist ein Standard- oder Sense-Board und trug zuletzt womöglich das XIAO-Testprogramm, das die Analog-Pins misst. Der
Commit folgt `plus-optimierung.md` §3.1 wörtlich, vor dem Bau von `knoten_b`.

## 3 Schnitt

`app/can_knoten.cpp` hat 489 Zeilen (LNFA-10). Flut und Stempel ziehen deshalb in hostfähige Module:

| Datei | Inhalt | hostfähig |
|---|---|---|
| `src/app/flut.{h,cpp}` | `FlutStand` (aus `zustand.h`), Sender: Start, Ende, offene Sendungen, Bilanz; Empfänger: `FlutPartner` (5) | ja |
| `src/app/stempel.{h,cpp}` | Lagen von Druck, Empfang, `ledcWrite` und Quittung; Log-Sätze in der Schleife und im Normalbetrieb (6) | ja |
| `src/app/can_knoten.cpp` | ruft beide; hält weiter `zyklus` (samt `heartbeat_aus`), Verteilungen und das Senden | nein |
| `src/can/lab_can.dbc` samt Generat, `docs/entwurf/signalkatalog.md`, `tools/can_dbc_check.py` | Flag (2.2) | – |
| `src/log/log.cpp`, `src/cli/seriell_can.cpp`, `src/net/zustand_json.cpp`, `web/src/js/karten/can.js`, `web/src/index.html` | Ausgabe (8) | – |
| `test/test_flut`, `test/test_stempel`, `test/test_zwei_knoten`, `test/gemeinsam/knoten_sim.h` | Host-Tests (9) | ja |

Zeilen danach [Schätzung]: `can_knoten.cpp` ≈ 450, `seriell_can.cpp` ≈ 215, `log.cpp` ≈ 150, `zustand_json.cpp` ≈ 245,
`can.js` ≈ 95. Keine Datei kommt an 500.

## 4 Zwei Knoten am Bus [abgeleitet]

- **Start:** Der erste Knoten sendet allein, ohne Bestätigung. TEC steigt je Versuch um 8 bis zur Fehlerpassivität (128); ein
  ACK-Fehler im fehlerpassiven Zustand zählt nicht weiter, Bus-Off folgt also nicht (ISO 11898-1). Zustand `eingeschraenkt`,
  nach 500 ms `Partner abwesend … ohne ersten Heartbeat`. So gemessen mit einem Knoten in Normal (T-L08a 3).
- **Partner kommt:** Jeder bestätigte Rahmen senkt TEC um 1. Unter 128 gilt der Knoten wieder als fehleraktiv, unter 96
  fallen die Warnbits: `normal` nach gut 30 Rahmen, rund 0,5 s bei 61 Rahmen je Sekunde; TEC 0 nach rund 2 s.
- **`rx_fremd`:** Im Normalbetrieb kommen eigene Rahmen nicht zurück; erwartet ist `rx_fremd 0`. Steigt es um rund 61 je
  Sekunde, laufen beide Boards als dieselbe Rolle – dann senden beide dieselben Kennungen, und die Bitfehler treiben TEC.
- **Lagen geteilt – Korrektur zu 2a §4.3 „2b und 3“:** Die Ticks von A und B haben eine beliebige Phase. Rahmen aus Schritt 1–3
  eines Ticks (Quittung, Pong, Befehl) können beim anderen einen Tick früher ankommen als Rahmen aus Schritt 5 (Raster,
  Änderungen, Flut) desselben Ticks. Der Empfangstick von B liest dann den Befehl, einen Pong und dazu, was A im Tick davor
  aus Schritt 5 sandte: bis zu 3 RX ohne Flut, bis zu 4 mit Flut von A. TX bleibt bei 2 – Quittung und Pong sind Rang 1, der
  Rest wartet auf einen ruhigen Tick. Der Satz „mit dem Ping 2 RX und 2 TX“ in 2a gilt nur ohne geteilte Lage. Der Host-Test
  (9.3) prüft die Grenzen, die Stempel (6) zeigen die Zahl am Board.
- **RTT und L1:** Befehl und Quittung brauchen je rund 0,3 ms auf dem Bus samt SPI; gelesen werden sie im nächsten Tick des
  Empfängers. Erwartet sind eine RTT von rund 1–2 ms, bei ungünstiger Phase 3 ms, und L1 um 0,6–1,6 ms. Die Quarze laufen
  auseinander, die Phase wandert über Minuten durch alle Werte [Einschätzung]; die Verteilung der RTT hat deshalb mehr als
  einen Gipfel.
- **Buslast:** Zwei Knoten normal 3,3 %, Flut eines Knotens 16,8 % (2a §6.2). Fluten beide, sind es 1102 Rahmen je Sekunde,
  also 29,8 % – der zyklische Heartbeat ist in der Flut aus. `tools/can_modell.py` zählt ihn mit und käme auf 30,3 %, über
  der Grenze des Checks. Der Fall steht deshalb nur hier, nicht in `BETRIEBE`.
- **Neustart des Partners:** `kreuz_heartbeat` erkennt ihn an einer kleineren `laufzeit_s`. Kommt er schneller zurück, als
  sein altes Leben dauerte, bleibt er unerkannt; trägt sein erster Befehl dann den zuletzt quittierten Zähler, geht dieser
  eine Druck verloren (R4).

## 5 Flut beim Empfänger (`app/flut`)

### 5.1 Sender

Verhalten wie 2a §5.6, mit zwei Änderungen:
- `FlutStand.schleife` merkt beim Start, ob der Knoten in der Schleife steht. Ein Moduswechsel während der eigenen Flut ist
  gesperrt (`laeuft_schon`), der Wert bleibt also bis zur Bilanz gültig.
- **In Normal** trägt die Bilanz des Senders nur die Senderseite. `flut_ende1` bekommt dann `b = c = UINT32_MAX`:
  `Flut Ende: gesendet g, rx_ueberlauf u -- empfangen und Luecken zaehlt der Partner`. `c` zeigt dazu „Empfang zaehlt der
  Partner“, das JSON `null`. In der Schleife bleiben alle Zeilen wortgleich.

Schnittstelle:

```cpp
void     flut_starten(Zustand &z, uint32_t jetzt_ms);                 /* Basis, schleife, aenderung_nr */
void     flut_beenden(FlutStand &f, uint32_t jetzt_ms);
uint32_t flut_offen(const FlutStand &f, uint32_t frei, uint32_t jetzt_ms); /* min(frei, flut_soll - gesendet) */
void     flut_diagnose(FlutStand &f, uint32_t trec);                  /* TEC max, Bus-Off */
bool     flut_tick(Zustand &z, uint32_t jetzt_ms, LogSatz saetze[2]); /* true: Bilanz steht, zwei Saetze */
FlutSicht flut_sicht(const Zustand &z);                               /* fuer c und JSON */
```

`can_knoten` sendet weiter selbst: je Tick `flut_offen` Heartbeats, ein misslungener zählt `tx_voll` und bricht ab. Es
schaltet `zyklus.heartbeat_aus` beim Start ein und nach der Bilanz aus.

### 5.2 Empfänger

Der Automat läuft nur **außerhalb der Schleife**. In der Schleife empfängt ein Knoten seine eigenen Flut-Heartbeats; dort
rechnet wie bisher der Sender ab, und `flut_partner_heartbeat` reicht den Rahmen nur an `kreuz_heartbeat` weiter.

| Zustand | Ereignis | nach | Aktion |
|---|---|---|---|
| aus | Heartbeat mit Flag | läuft | Basis **vor** dem Zählen dieses Rahmens: `alive_empfangen`, `verpasst`, `rx_ueberlauf`, `rx_stau`, `tick_verfehlt`; `ab_anfang` = der Partner lebte schon und startete nicht neu; Beginn melden |
| läuft | Heartbeat mit Flag | läuft | – `kreuz_heartbeat` zählt |
| läuft | Heartbeat ohne Flag | aus | nach `kreuz_heartbeat`: empfangen = Δ`alive_empfangen` − 1, Lücken = Δ`verpasst` – die Lücke vor diesem Rahmen gehört zur Flut; Δ Überlauf, Stau, verfehlt; Dauer; `ende = vollstaendig`; `nr++`; Ende melden |
| läuft | Heartbeat mit kleinerer `laufzeit_s` | aus – trägt er das Flag, gleich wieder läuft mit `ab_anfang = false` | Bilanz bis vor diesem Rahmen, `ende = neustart` |
| läuft | Partner abwesend (`kreuz_partner_tick`) | aus | Bilanz bis jetzt, `ende = abwesend` |
| läuft | eigener `x` (`konfig_anfordern`) | aus | `ende = moduswechsel` – vor dem Nullsetzen der Zähler, das erst `fertig_ok` bringt |

- **Summe** [abgeleitet]: Bei `vollstaendig` und `ab_anfang` gilt empfangen + Lücken = gesendet beim Sender, solange keine
  Lücke 255 Rahmen erreicht (Alive hat 8 Bit, R7 in 2a). Geht der letzte Heartbeat vor der Flut oder der erste danach
  verloren, zählt er als Lücke der Flut – unterscheiden lässt sich das nicht.
- **Verlust** = Lücken / (empfangen + Lücken); Grenze LNFA-05: ≤ 0,1 %.
- **Zeitpunkt:** Die Bilanz des Empfängers steht rund 100 ms nach dem Ende beim Sender: dessen Nachlauf, dann der
  überfällige Heartbeat im nächsten Tick [abgeleitet].
- **Beide fluten:** `FlutStand` und `FlutPartner` sind unabhängig. `x` sperrt weiter nur die eigene Flut.
- **Neustart des Empfängers:** Seine Bilanz ist fort; die nächste Flut rechnet er neu ab.

Schnittstelle:

```cpp
enum class FlutEnde : uint8_t { vollstaendig, abwesend, neustart, moduswechsel };
/* Bits: beginn und ende koennen beim Neustart des Partners zugleich kommen. */
inline constexpr uint8_t FLUT_MELDUNG_BEGINN = 1, FLUT_MELDUNG_ENDE = 2;

PartnerEreignis flut_partner_heartbeat(Zustand &z, const SigHeartbeat &hb, uint32_t jetzt_ms, uint8_t &meldung);
bool            flut_partner_abbrechen(Zustand &z, FlutEnde grund, uint32_t jetzt_ms);  /* true: lief */
uint32_t        flut_partner_saetze(const Zustand &z, uint8_t meldung, uint32_t jetzt_ms, LogSatz saetze[3]);
FlutSicht       flut_partner_sicht(const Zustand &z);
```

`FlutPartner` liegt in `CanBlock` neben `FlutStand`. Jede Meldung erhöht `aenderung_nr`.

### 5.3 Log-Sätze

| `typ` | Felder | Zeile |
|---|---|---|
| `flut_ende1` | wie 2a; in Normal b = c = `UINT32_MAX` | `Flut Ende: gesendet g, rx_ueberlauf u -- empfangen und Luecken zaehlt der Partner` |
| `flut_partner_beginn` | a Alive, b `ab_anfang` | `Flut des Partners beginnt (Alive a)` bzw. mit `-- Partner vorher nicht gehoert, Bilanz ohne Anfang` |
| `flut_partner1` | a empfangen, b Lücken, c `rx_ueberlauf`, d Dauer ms | `Flut des Partners Ende: empfangen e, Luecken l (Verlust x.xxx %), rx_ueberlauf u, Dauer d ms` |
| `flut_partner2` | a `rx_stau`, b `tick_verfehlt`, c nr, d `ende` \| `ab_anfang` << 8 | `Flut des Partners Ende (#n): rx_stau s, tick_verfehlt +v, vollstaendig` bzw. `abgebrochen: Partner abwesend`, `… Neustart des Partners`, `… Moduswechsel` |

Den Verlust in Prozent rechnet `log.cpp` in `task_http`.

## 6 Stempel beidseitig (`app/stempel`)

- **Schleife:** `stempel_l1` bleibt in Typ, Bitlage, Text und Zeitpunkt (nach `quittung_l1`, im Tick der Quittung).
- **Normal:** Jeder Knoten merkt die Lagen seiner Hälfte mit `laufzeit_lage` und legt den Satz erst am Ende von Schritt 5
  ab. Dann stehen die Rahmen des Ticks fest (`zyklus.tick.rx/tx`), und das Ende von Schritt 5 ist bekannt.

| Knoten | gemerkt | LogTyp | a | b | c | d |
|---|---|---|---|---|---|---|
| Drücker | Druck (Schritt 3), Quittung beim Empfang | `stempel_druck` | Zähler \| Ticks bis Quittung << 8 \| rx << 16 \| tx << 24 des Quittungsticks | Druck µs | Quittung µs | Ende Schritt 5 µs |
| Empfänger | Empfang des Befehls und `ledcWrite` | `stempel_befehl` | Zähler \| rx << 16 \| tx << 24 des Empfangsticks | Empfang µs | `ledcWrite` µs | Ende Schritt 5 µs |

Zeilen:

```text
Stempel Zaehler z: Druck +x us, Quittung +s us (Tick +m); Quittungstick rx a, tx b, Schritt 5 bis +w us
Stempel Zaehler z: Empfang +r us, ledcWrite +n us; Empfangstick rx a, tx b, Schritt 5 bis +w us
```

- Tick-Abstand, rx und tx sättigen bei 255.
- Ein Knoten kann im selben Tick Befehl und Quittung lesen, wenn beide drücken; dann folgen zwei Sätze.
- Je Druck entstehen auf dem Drücker 3 Log-Sätze (`taster_kreuz`, `quittung_l1`, `stempel_druck`), auf dem Empfänger 2
  (`led_can`, `stempel_befehl`), in verschiedenen Ticks. Die Log-Queue hat 16 Plätze.

Schnittstelle:

```cpp
void     stempel_druck(Stempel &s, uint8_t zaehler, const TickLage &druck);
void     stempel_befehl(Stempel &s, uint8_t zaehler, const TickLage &empfang, const TickLage &geschrieben, bool schleife);
bool     stempel_quittung(Stempel &s, uint8_t zaehler, const TickLage &quittung, bool schleife, uint32_t t_ms,
                          LogSatz &satz);  /* true in der Schleife: stempel_l1 sofort */
uint32_t stempel_tickende(Stempel &s, uint32_t rx, uint32_t tx, uint32_t ende_us, uint32_t t_ms, LogSatz saetze[2]);
```

## 7 `make ports`

- **Quelle:** `ioreg -r -c IOUSBHostDevice -l -w0`. Unter jedem USB-Gerät stehen `USB Serial Number` und, tiefer bei
  `IOSerialBSDClient`, `IOCalloutDevice` [gemessen 2026-09-16 mit beiden Boards]. `ioreg -p IOUSB` zeigt die Seriennummer,
  aber keinen Port.
- **Ausgabe:** je Zeile Port, Seriennummer, Produktname; ohne Board „kein /dev/cu.usbmodem* -- Datenkabel pruefen“.
- **Rolle:** Die Zuordnung Seriennummer → Rolle steht in der README (1), nicht im Makefile – ein Board kann die Rolle
  wechseln.
- **Befund** [gemessen 2026-09-16]: Unter beiden Boards hing ein `AppleUSBHostDeviceUserClient` von „Google Chrome“. Hält eine
  Seite den Port über Web Serial offen, scheitert das Flashen; dann die Seite schließen.

## 8 Ausgabe

- **`c`** (nur Knoten):
  - Zeile `Flut` wie bisher; in Normal endet sie mit `-- Empfang zaehlt der Partner` und nennt weder empfangen noch Lücken.
  - Neue Zeile nur außerhalb der Schleife: `Flut       des Partners laeuft: empfangen e, Luecken l, seit s s` bzw.
    `… aus -- letzte (#n): empfangen e, Luecken l, rx_ueberlauf u, tick_verfehlt +v, <ende>` bzw. `… aus -- noch keine`.
- **JSON** (Schema bleibt `v = 2`, Felder kommen nur dazu):
  - `can.flut` bekommt `schleife`; `empfangen` und `luecken` sind `null`, wenn der Empfang beim Partner zählt.
  - neu `can.flut_partner {laeuft, empfangen, luecken, rx_ueberlauf, verfehlt, dauer_ms, nr, ende, ab_anfang}`.
  - `JSON_PUFFER_BYTE` bleibt 6144, solange der ungünstigste Fall unter 5000 Byte bleibt (`test_zustand_json` misst).
- **Karte 05:**
  - Die Flut-Zeile fängt `null` ab – `zahl(null)` ergäbe „0“ – und schreibt „Empfang zählt der Partner“.
  - Neue Zeile „Flut des Partners“, sichtbar während und nach einer Flut des Partners.
  - Das Urteil „eingeschränkt“ in Normal endet mit „– ohne Partner oder Abschluss fehlt die Bestätigung“.

## 9 Tests

### 9.1 `test_flut`

- Sender: Bilanz in der Schleife Satz für Satz wie bisher; in Normal `UINT32_MAX`; `flut_offen` mit Deckel und Soll; Ende
  nach `FLUT_DAUER_MS`, Bilanz nach dem Nachlauf.
- Empfänger mit dem echten `kreuz_heartbeat` über synthetische Folgen: vollständig; erster und letzter Flut-Rahmen
  verloren; Beginn aus `unbekannt` (`ab_anfang = false`); Abbruch durch Abwesenheit, Neustart (auch Neustart mit Flag) und
  Moduswechsel; Schleife lässt den Empfänger aus; beide fluten.

### 9.2 `test_stempel`

Bitlage und Zeitpunkt von `stempel_l1` wie bisher; `stempel_druck` und `stempel_befehl` mit Sättigung; beide im selben Tick;
nichts in der Schleife am Tickende.

### 9.3 `test_zwei_knoten`

- **Modell:** zwei `Zyklus` mit unabhängigem Planstart. Je Index k rechnet erst A, dann B. Je Richtung ein Verzug in Ticks
  für Rahmen aus Schritt 1–3 und aus Schritt 5: (1,1), (1,2) oder (2,2); (1,2) ist die geteilte Lage aus 4. Neun
  Kombinationen für A→B und B→A.
- **Raster:** Planversatz von B 0–99 ms × Druckversatz 0–99 ms × 9 Verzüge ohne Flut; mit Flut von A, von B und von beiden
  ein kleineres Raster des Planversatzes. Je Kombination einschwingen, dann für jeden Druckversatz den Zustand kopieren und
  60 Ticks rechnen. Ziel: unter 5 s Laufzeit.
- **Prüfungen:**
  - Quittung und Pong im Tick ihres Empfangs, Befehl im Drucktakt;
  - Deckel: `belegt` ≤ 2, Rang 1 und 2 darüber hinaus;
  - keine Änderung bleibt offen; keine Wartezeit über `ZYKLUS_WEICHEN_MAX_MS`;
  - Empfangstick von B: TX ≤ 2; RX ≤ 2 ohne geteilte Lage, ≤ 3 mit, ≤ 4 mit Flut; ebenso der Quittungstick von A;
  - die Flut hinkt höchstens 2 hinter `flut_soll`;
  - die Verteilung der Rahmenzahlen geht als `TEST_MESSAGE` aus und kommt in „Gebaut“.
- **Hilfen:** Die Rahmen-Bausteine aus `test_schleife` ziehen nach `test/gemeinsam/knoten_sim.h`; `test_schleife` liefert
  danach dieselben Zahlen (`warten_max` 4, `lage_eins` 1).

### 9.4 Ergänzt

`test_can_signale` (Flag im Roundtrip), `test_knoten_signale` (Flag aus `flut.laeuft`), `test_zustand_json`
(`flut.schleife`, `null`, `flut_partner`, ungünstigster Fall), `web/test` (Flut-Zeilen), `can_dbc_check` (Breite 1).

## 10 Vorlagen T-L08 bis T-L11

Stil wie T-L08a: Schritt, erwartet, gemessen, Urteil. Ein Commit für beide Knoten, je Port ein Mitschreiber, maßgeblich
sind die Zähler der Firmware.

| Vorlage | prüft | Kern der Erwartung |
|---|---|---|
| T-L08 | Aufbau, Start, Kreuz-Matrix A → B und B → A je 20, lokale Quellen, Karten | beide `begin 0`, `Partner lebt`, TEC/REC 0, `rx_fremd 0`; LED des Partners schaltet mit Quelle `CAN`, die eigene nicht (LFA-03/04) |
| T-L09 | L1 je 100 Drücke je Richtung, RTT 1000 Pings, Takt, L2-Stichprobe | L1 p95 ≤ 5 ms, max ≤ 10 ms (LNFA-01); RTT p95 ≤ 5 ms (LNFA-03); `verfehlt 0` (LNFA-06/07) |
| T-L10 | 10 min Ruhe, Flut von A, Flut von B, Abbruch | 0 verpasst (LNFA-04); Empfänger vollständig, Verlust ≤ 0,1 %, kein Bus-Off, kein Reset (LNFA-05) |
| T-L11 | 60 Ω spannungsfrei, Ruhepegel, Ausfall durch Ziehen von CANH | 60 Ω; beide `abwesend` nach 500 ms, LED bleibt (LFA-07); danach wieder `lebt` |

T-L09 kommt vor T-L11: Ein Druck während des Ausfalls geht erst mit der Wiederholung nach dem Stecken hinaus und zählt dann
als über 10 ms [abgeleitet].

## 11 Abweichungen vom Auftrag

| Auftrag | Stufe 2b | Grund |
|---|---|---|
| §6 `X_Heartbeat` ohne Flut-Signal | Signal `flut` 1 Bit an 38 | 2.2; Entscheidung Jan |
| §5.3 Dateiliste | zusätzlich `app/flut`, `app/stempel` | LNFA-10 (3) |
| §5.4 JSON | `can.flut.schleife`, `null` in `can.flut`, `can.flut_partner` | 5, 8 |
| §7 Log-Sätze | `flut_partner_beginn`, `flut_partner1/2`, `stempel_druck`, `stempel_befehl` | 5.3, 6 |
| §11 Makefile | Ziel `ports` | 2.4 |
| – | D0 mit `rtc_gpio_deinit` vor `ledcAttachPin` | 2.5 |

## 12 Risiken

| # | Risiko | Erkennung | Rückfall |
|---|---|---|---|
| R1 | Geteilte Lage: Der Empfangstick liest 3–4 Rahmen, der Tick reicht über 1000 µs (vgl. T-L09a H6) | Stempel rx/tx und `verfehlt` in T-L09 | Entscheidung Jan, etwa weniger SPI je Tick (2a R5) |
| R2 | Beide Boards als dieselbe Rolle geflasht | `rx_fremd` steigt, TEC steigt | `make ports` vor dem Flash |
| R3 | Sense: Der SD-Slot der Erweiterung teilt GPIO7–9 mit dem SPI [Einschätzung] | `begin()` ≠ 0 oder TEC/REC | Erweiterung abnehmen |
| R4 | Neustart des Partners unerkannt (4) | erster Druck ohne Schaltung | zweiter Druck |
| R5 | Fehler im letzten EOF-Bit: Der Empfänger nimmt einen Rahmen an, den der Sender wiederholt [Einschätzung, selten] | empfangen + Lücken > gesendet | als Befund notieren |
| R6 | Beide fluten: Buslast 29,8 % | T-L10 §5 | nur optional |
| R7 | `test_zwei_knoten` läuft zu lange | Laufzeit in `make test` | Raster verkleinern und hier nennen – gemessen rund 3 s, volles Raster (15) |
| R8 | Chrome hält einen Port offen (7) | Flash scheitert mit „Resource busy“ | Seite schließen |

## 13 Nachträge in anderen Dokumenten

- `stufe-2a.md`: §2.3 und §12 R8 (erledigt), §4.3 „2b und 3“ (geteilte Lage, 4), §5.6 (Bilanz in Normal, 5), §7 und §8
  (neue Sätze und Felder), §11 (Verweis). Nichts wird gelöscht.
- `plus-optimierung.md`: offener Punkt 2 (B ist Standard oder Sense), §3.1 gebaut.
- `README.md`: Umgebungen, zwei Knoten, `make ports`, Prüfschritte T-L08 bis T-L11.
- **Nachtrag 2026-09-16 (Stufe 3):** `stufe-3.md` baut darauf auf. `knoten_a` und `knoten_b` bleiben Classic und behalten Kopf und
  Hilfe; `STUFE` steht seitdem in jeder Umgebung, `wechsel_tick` hat keinen Parameter `fd` mehr. `test_zwei_knoten` liefert ohne
  FD dieselben Zahlen wie §16.3 (`stufe-3.md` §17).

## 14 Prüfung nach dem Bau

- `make bauen` für `solo`, `knoten_a`, `knoten_b` ohne Warnung; Flash und RAM notieren.
- `make test`: Unity, node, `can_dbc_check` 10/10; `make can` ohne Änderung.
- `wc -l` aller Dateien unter `src/` und `web/src` ≤ 500 (Generat ausgenommen).
- `solo`: Kopf und Hilfe wortgleich (Zeichenketten des ELF vor und nach).
- Gegenproben je Commit mit absichtlichem Fehler, danach Quelle per `cmp` wiederhergestellt.

## 15 Gebaut (2026-09-16)

**Commits:** `c19d41d` Entwurf · `641e909` D0 aus dem RTC-IO-Mux · `949e8ac` `knoten_b`, Start in Normal · `3f1ceb9`
`make ports` · `8c45886` Flag `flut` · `def995a` Flut-Sender nach `app/flut` · `4b6f21b` Flut beim Empfänger · `47c4493` JSON und
Karte 05 · `d8aec0b` `test_zwei_knoten` · `ab92f3b` Stempel beidseitig · `362c7db` Vorlagen T-L08 bis T-L11.

**Bau** [gemessen, PlatformIO, Stand `ab92f3b`, ohne `src/zugang.h`]:

| Umgebung | Flash | RAM | vorher (`5b79af4`) |
|---|---|---|---|
| `solo` | 860 217 Byte | 66 064 Byte | 856 565 / 65 744 |
| `knoten_a` | 891 325 Byte | 68 824 Byte | 885 429 / 68 432 |
| `knoten_b` | 891 321 Byte | 68 824 Byte | – |

Alle drei ohne Warnung (`-Werror`). `solo` wächst um die neuen Log- und JSON-Zeichenketten und das Dashboard; Kopf und Hilfe
sind wortgleich [gemessen: Zeichenketten des ELF vor und nach].

**Tests** [gemessen]: Unity 112/112 (vorher 87; neu `test_flut` 15, `test_stempel` 5, `test_zwei_knoten` 4, dazu
`test_knoten_normal`), node 18/18, `can_dbc_check` 10/10; `make can` ohne Änderung. `test_zwei_knoten` läuft rund 3 s.

**Gegenproben**, jede danach per `cmp` zurückgenommen [gemessen]:
- Breite `flut: 2` in `can_dbc_check` → Schritt 4 FEHLER; Entpacken ohne `flut` → `test_heartbeat` rot.
- Ende der Flut mit `>` statt `>=` → `test_ende_und_bilanz` rot.
- Basis des Empfängers nach dem Zählen des ersten Rahmens → sechs Tests rot, darunter `test_partner_verloren` (97 statt 98);
  Schutz gegen die Schleife entfernt → `test_partner_schleife` rot.
- Jeder Tick ruhig → `test_ohne_flut` rot („Quittungstick A: nur Rang 1“); ohne Deckel → alle drei Flut-Tests rot (Deckel).
- rx und tx in der Bitlage der Stempel vertauscht → `test_druecker` und `test_empfaenger` rot.

**Beim Bau festgelegt:**
- **Schnittstelle Empfänger:** statt `flut_partner_sicht` liefert `flut_partner_stand(z, jetzt_ms)` eine ganze `FlutBilanz`
  (laufend gegen die Basis, sonst die letzte); `c` und JSON lesen daraus. `FlutPartner.letzte` hält die letzte Bilanz, damit
  Ende und Beginn beim Neustart des Partners mit demselben Rahmen gemeldet werden können.
- **Neustart** erkennt `flut_partner_heartbeat` an `partner.neustarts` vor und nach `kreuz_heartbeat` – die Regel bleibt an
  einer Stelle.
- **`FlutSicht.zaehlt_hier`** folgt der letzten Flut (`FlutStand.schleife`), vor der ersten dem aktuellen Modus.
- **`test/gemeinsam/knoten_sim.h`:** Rahmen, `rahmen_von`, offene Änderungen und Wartezeit. `wartet_ms` meldet den Heartbeat
  während der Flut als nicht wartend – er ist dort aus. PlatformIO baut das Verzeichnis nicht als Suite [gemessen].
  `test_schleife` liefert mit dem Header dieselben Zahlen.

**`test_zwei_knoten`** [gemessen am Host]; rx/tx des Ticks und wie oft:

| Szenario | Läufe | Wartezeit max | Empfangstick B | Quittungstick A |
|---|---|---|---|---|
| ohne Flut | 90 000 | 4 ms | 1/1 87 615 · 2/1 2073 · 2/2 297 · 3/1 12 · 3/2 3 | 1/0 88 205 · 2/0 1491 · 2/1 299 · 3/0 4 · 3/1 1 |
| Flut von A | 18 000 | 6 ms | 1/1 8910 · 2/1 8828 · 3/1 194 · 3/2 60 · 4/1 8 | 1/0 8432 · 1/1 9206 · 1/2 4 · 2/0 194 · 2/1 138 · 2/2 24 · 3/1 2 |
| Flut von B | 18 000 | 6 ms | 1/1 8720 · 1/2 8806 · 2/1 238 · 2/2 230 · 3/1 2 · 3/2 4 | 1/0 8850 · 1/1 18 · 2/0 8957 · 2/1 28 · 3/0 115 · 3/1 31 · 4/1 1 |
| Flut von beiden | 18 000 | 6 ms | 1/1 5780 · 1/2 2980 · 2/1 3180 · 2/2 5940 · 3/2 120 | 1/0 5802 · 1/1 3018 · 2/0 2854 · 2/1 6226 · 3/1 80 · 3/2 20 |

Der Rückstand der Flut lag in allen Fluten bei höchstens 1.

**Befunde:**
- **G1 – mit Flut wartet eine Sendung bis 6 ms.** Die Schranke `ZYKLUS_WEICHEN_MAX_MS` = 5 erlaubt die Sendung; ist der Deckel
  in diesem Tick schon voll (Rang 1 oder ein zweiter überfälliger Slot), folgt sie einen Tick später [abgeleitet aus dem
  Ablauf, gemessen am Host]. Ohne Flut greift die Schranke nie (höchstens 4 ms). Der Test prüft ohne Flut ≤ 4 ms und „nur
  Rang 1“ im Empfangs- und Quittungstick, mit Flut ≤ 6 ms. Eine Änderung der Firmware folgt daraus nicht – Entscheidung Jan.
- **G2 – Board B antwortete zunächst nicht am USB.** esptool meldete `No serial data received`, auch mit
  `--before usb_reset`; nach einem Reset über RTS kam kein Byte [gemessen 2026-09-16]. Beim nächsten Anlauf sandte B Daten
  und nahm `knoten_b` an; Ursache ungeklärt (`T-L08.md`, V1). A allein: `eingeschraenkt (TEC 128)` und `Partner abwesend …
  ohne ersten Heartbeat` wie in §4 erwartet.
- **G3 – beide Knoten am Bus** [gemessen 2026-09-16, `T-L08.md` Vorlauf]: `begin 0x00000000 ok`, Normal, TEC 0, REC 0,
  `rx_fremd 0`, `Partner lebt`, RTT p50 2200 µs. Direkt nach dem Start `verpasst` 6–7, auf B `rx_ueberlauf 1`; 36 s später
  unverändert. Vermutet wird der volle Empfangs-FIFO (32) in den gut 1,5 s zwischen `begin()` und dem ersten Tick
  [Einschätzung] – ein Grenzfall, den §4 nicht vorhergesagt hat. Rückfall, Entscheidung Jan: Zähler nach dem Anlauf
  zurücksetzen oder den FIFO vor dem ersten Tick leeren. T-L10 zählt bis dahin Zuwächse.

## 16 Nachtrag – Anlauf ohne Verluste (V2) und Wartezeit höchstens 5 ms (G1)

Entscheidung Jan, 2026-09-16: „beides beheben“ – nach den Befunden G1 (15) und G3 (V2 in `T-L08.md`).

### 16.1 G1: Schranke 4 statt 5 ms

**Ursache** [gemessen am Host, Ausgabe des Ticks]: Ein Slot erreicht in einem unruhigen Tick die Schranke von 5 ms. Der
Deckel ist dort schon voll – eine Quittung oder ein Pong (Rang 1) und ein zweiter überfälliger Slot. Er geht einen Tick
später, bei 6 ms.

**Versuche in `test_zwei_knoten`** [gemessen am Host 2026-09-16], Wartezeit max in der Flut:

| Variante | Flut A | Flut B | beide | ohne Flut |
|---|---|---|---|---|
| bisher: Schranke 5, Raster vor Änderung | 6 ms | 6 ms | 6 ms | 4 ms |
| Schranke 5, die älteste Sendung zuerst | 5 ms | 6 ms | 6 ms | 4 ms |
| **Schranke 4, Raster vor Änderung** | 4 ms | 5 ms | 5 ms | 4 ms |

**Entscheidung:** `ZYKLUS_WEICHEN_MAX_MS` = 4. Die Rangfolge (2a §4.3) bleibt, der Deckel bleibt streng bei 2 – TX je Tick
höchstens 2 außer Rang 1 und 2.
- Ohne Flut greift die Schranke weiter nie: Empfangs- und Quittungstick senden nur Rang 1, `test_schleife` liefert dieselben
  Zahlen.
- Die Garantie „höchstens 5 ms“ ist am Host gemessen, nicht bewiesen: eine Schranke, dann höchstens ein Tick mit vollem
  Deckel.
- **Verworfen:** Überfällige Sendungen über den Deckel lassen – das hebt die Grenze der Tick-Arbeit gerade in der Flut auf.

**Tests:** `test_zyklus` rechnet mit der Konstante statt mit 5. `test_zwei_knoten` prüft in der Flut `≤ ZYKLUS_WEICHEN_MAX_MS
+ 1` = 5 ms.

### 16.2 V2: Anlauf über Konfiguration im ersten Tick

**Ursache** [abgeleitet, T-L08 V2]:
- `begin()` in `setup()` setzt den MCP2518FD zurück und schaltet ihn in den Startmodus. Er bestätigt und empfängt ab dann.
- Bis zum ersten Tick von `task_anwendung` vergehen gut 1,5 s (Pegelprobe, Blinktest, Hilfe). Der laufende Partner sendet
  rund 61 Rahmen je Sekunde, und der Empfangs-FIFO (32) läuft über.
- Der erste Tick liest die ältesten Rahmen, der nächste die frischen. Die Lücke dazwischen zählt als `verpasst`, alte Pongs
  als `fremd`.
- Ein Neustart des ESP32-S3 allein setzt den Controller nicht zurück, er hängt an eigenen 5 V. Deshalb bestätigt er auch
  weiter, bis `begin()` ihn zurücksetzt.

**Entscheidung:** Der erste Tick schickt den Controller einmal durch die Konfiguration zurück in den Startmodus. Der Weg ist
derselbe wie bei `x` (2a §5.4); `fertig_ok` setzt Partner, Statistik und Überlaufbasis neu.
- Im Configuration-Modus leert der Controller seine FIFOs [erwartet, Datenblatt nicht geprüft – T-L08 misst es].
- Der Partner bekommt nur für die Dauer des Wechsels keine Bestätigung. Das sind 1–2 ms, bisher gemessen „nach 1 ms“ (T-L08a 3.4).
- **Verworfen:**
  - `begin()` erst direkt vor dem Start der Tasks: Die Hilfe läuft über USB-CDC und kann ohne Monitor blockieren. Die Zeit
    bis zum ersten Tick wäre nicht begrenzt, und der Kopf verlöre seine Reihenfolge.
  - Konfiguration schon in `setup()`: Der Partner bliebe 1,5 s ohne Bestätigung, TEC stiege auf 128.
  - Rahmen im ersten Tick lesen und verwerfen: bis zu 64 Rahmen SPI in einem Tick.

**Schnittstelle** (`can/betrieb`, hostfähig):

```cpp
/* Anlauf im ersten Tick: ueber Konfiguration zurueck in den aktuellen Modus. Kein Befehl, keine Quittung,
 * zaehlt nicht als Moduswechsel. keine, wenn begin() scheiterte. */
WechselAktion wechsel_anlauf(ModusWechsel &wechsel, bool bereit, uint32_t jetzt_ms);
```

- `ModusWechsel.anlauf` merkt den Anlauf. `fertig_ok` zählt `wechsel` nur ohne ihn, `fertig_zeit` zählt
  `zeitueberschreitungen` wie jeder Wechsel.
- **`app/can_knoten`:** `can_knoten_empfangen` startet den Anlauf beim ersten Aufruf vor dem ersten Poll. Es fordert OPMOD 4
  an und pausiert den Zyklus; den Rest erledigt `wechsel_bearbeiten` wie bei `x`.
- **Log:** `can_modus` bekommt `c` = 1 für den Anlauf: `CAN Modus Normal (nach n ms, Anlauf)`.

**Tests:** `test_can_betrieb` prüft den Anlauf ok samt Zähler, Nicht bereit, Zeitlimit, und dass ein späteres `x` weiter zählt.

**Prüfung am Board:** A über RTS zurücksetzen, während B läuft; nach 5 s `p` und `c` auf A. Erwartet: `verpasst 0`,
`rx_ueberlauf 0`, `Pongs fremd 0` sowie die Zeile `CAN Modus Normal (nach … ms, Anlauf)`. B bleibt `normal` ohne Zeile
`eingeschraenkt`.

### 16.3 Gebaut und geprüft (2026-09-16)

**Commits:** `999d897` Entwurf 16 · `5cb967c` Schranke 4 ms (G1) · `04f3e51` Anlauf über Konfiguration (V2).

**Bau** [gemessen, PlatformIO, ohne `src/zugang.h`]: `solo` 860 249 / 66 064, `knoten_a` 891 481 / 68 824, `knoten_b`
891 477 / 68 824 Byte Flash / RAM; ohne Warnung. Unity 113/113 (neu `test_anlauf`), node 18/18, `can_dbc_check` 10/10.

**G1** [gemessen am Host, `test_zwei_knoten`]: Wartezeit max ohne Flut 4 ms, Flut von A 4 ms, Flut von B und von beiden 5 ms;
Rückstand der Flut max 1. Die RX/TX-Verteilungen sind bis auf den Quittungstick von A in den Fluten von B gleich geblieben:

| Szenario | Quittungstick A |
|---|---|
| Flut von B | 1/0 8856 · 1/1 12 · 2/0 8939 · 2/1 46 · 3/0 115 · 3/1 31 · 4/1 1 |
| Flut von beiden | 1/0 5820 · 1/1 2992 · 1/2 8 · 2/0 2854 · 2/1 6206 · 2/2 20 · 3/1 80 · 3/2 20 |

Die Gegenprobe mit Schranke 5 lässt alle drei Flut-Tests an der Grenze 5 ms scheitern.

**V2** [gemessen am Board 2026-09-16, beide Knoten auf `04f3e51`, Mitschrift beider Ports]:

| Probe | Anlauf-Zeile | `p` rund 8 s nach dem Reset | `c` | Partner |
|---|---|---|---|---|
| Reset A, B läuft | `[1.513 s] CAN Modus Normal (nach 1 ms, Anlauf)`, `[1.584 s] Partner lebt (Alive 157)` | Pings 68 = Pongs 68, fremd 0; verpasst 0, Timeouts 0 | rx_ueberlauf 0, rx_fremd 0, TEC 0, REC 0, Moduswechsel 0 | B: `abwesend … Timeouts 1`, dann `lebt (Alive 1)`; keine Zeile `eingeschraenkt`, TEC 0 |
| Reset B, A läuft | `[1.534 s] CAN Modus Normal (nach 1 ms, Anlauf)`, `[1.618 s] Partner lebt (Alive 116)` | Pings 68 = Pongs 68, fremd 0; verpasst 0 | rx_ueberlauf 0, TEC 0, REC 0 | A wie oben, TEC 0 |

30 s danach auf B: Pings 400 = Pongs 400, empfangen 399, verpasst 0, rx_ueberlauf 0. Auf A ging die Zeile `Partner` in der
seriellen Ausgabe verloren (T-L08a B1); `rx_ueberlauf 0`, TEC 0, Pings 515 und Pongs 500 – die 15 fehlenden Pongs fallen in
den Reset von B.

Damit leert der Wechsel über Configuration den Empfangs-FIFO [gemessen, indirekt: keine alten Rahmen nach dem Anlauf]. Den
Satz im Datenblatt hat niemand nachgeschlagen.

Nebenbei: Nach dem Reset von A lag die RTT dort bei p50 1200 µs, sonst bei 2200 µs – die Phase der Takte, wie in §4
erwartet [gemessen, zwei Werte].
