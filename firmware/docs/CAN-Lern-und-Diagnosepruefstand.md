---
title: "Eigenständiger CAN-Lern- und Diagnoseprüfstand"
subtitle: "Zwei XIAO ESP32-S3 und zwei DEBO CAN MCP2518 – Taster, PWM und LED"
lang: de-DE
document_type: "Aufbau-, Lern- und Prüfplan"
version: "1.0.0"
created: "2026-09-10"
updated: "2026-09-10"
status: "entwurf"
implementation_status: "CAN-Erweiterung noch nicht implementiert"
verification_status: "Lokaler Vorversuch im Anhang dokumentiert; CAN-Prüfstand nicht gemessen"
scope: "Eigenständiger Steckbrettaufbau ohne AMR und ohne Raspberry Pi"
hardware:
  - "2 × Seeed Studio XIAO ESP32-S3, seitliche Anschlüsse D0–D10"
  - "2 × DEBO CAN MCP2518 / Soldered 333020, gezeigte ATA6561-Ausführung"
  - "Je Knoten: rote LED, 3,9-kOhm-Vorwiderstand, Taster, 10-kOhm-Pull-up"
software_basis: "Arduino-ESP32; lokaler Vorversuch mit Kern 2.0.17 dokumentiert"
source_files:
  - file: "README(5).md"
    sha256: "f585d8cafaf7167dd6deda3c4d020cf2a3c55431cefaa3827561274a5bbbf03c"
  - file: "main(4).cpp"
    sha256: "41f00e9ef42c897b1a47e9645a66f4b0200f27e1dfc293b900082fe9fb104d97"
evidence_types:
  - "Quelltextbefund und im Anhang berichtete Messung"
  - "Herstellerdokumentation"
  - "Theoretische Herleitung mit ausdrücklich genannten Annahmen"
  - "Neue Entwurfsfestlegung und noch offene Abnahme"
tags: [CAN, MCP2518FD, ESP32-S3, Steckbrett, Taster, PWM, LED, Diagnose]
---

# Eigenständiger CAN-Lern- und Diagnoseprüfstand

> [!warning] Überholt in Abschnitt 10 und den darauf aufbauenden Teilen (Stand 21.11.2026)
>
> Dieses Dokument ist der Plan vom 10.09.2026, vor der Umsetzung. Verbindlich für die Botschaften ist der Signalkatalog `src/can/lab_can.dbc` (Übersicht `entwurf/signalkatalog.md`, Entwicklerdoku Abschnitt 7):
>
> - Bitrate 500 kbit/s Classic (`knoten_a`, `knoten_b`), in den FD-Umgebungen 1 Mbit/s nominal, nicht 125 kbit/s.
> - `0x100` ist `A_LED_BEFEHL` mit `soll`, `zaehler` und `zeitstempel_us`, nicht der Aufbau aus Abschnitt 10.2.
> - `0x101` ist `A_TASTER`, Sender A. Die Rückmeldung von B ist `B_QUITTUNG` (`0x113`), die von A `A_QUITTUNG` (`0x103`).
>
> Die Prüffälle T06 bis T12 (Abschnitt 14) und Abschnitt 12.3 nennen noch die alte Kennung `0x101` als Rückmeldung. Die Grundlagen zu PWM, Strom und Messung (Abschnitte 7 bis 9) bleiben gültig. Abweichung dort: 100 Hz ist seit 12.09.2026 keine PWM-Stufe mehr, es gibt nur 1 000 und 5 000 Hz (`PWM_STUFEN_HZ` in `src/konfig/parameter.h`).


## 1. Leitfrage und Ausgangspunkt

**Wie lässt sich ein Tastendruck auf Knoten A über CAN übertragen, auf Knoten B in eine lokale LED-PWM umsetzen und der gesamte Weg getrennt prüfen?**

Der Prüfstand erweitert den vorhandenen Einzelboard-Test: **LED an D0, Taster an D1, beide aktiv LOW**. Zuerst wird diese lokale Funktion an beiden Boards geprüft. Danach steuert der Taster von A die LED von B über CAN. Der Raspberry Pi und das AMR-Projekt bleiben außerhalb des Aufbaus. [^F1-basis]

Die Anhänge belegen unterschiedliche Funktionsstände. Sie werden nicht als ein bereits vollständig getesteter CAN-Aufbau behandelt:

| Grundlage | Tatsächlich enthalten | Grenze des Nachweises |
|---|---|---|
| `README(5).md` | Lokaler LED-/Tastertest, PWM mit 1 kHz und 50 %, berichtete Messungen zur Fassung `26cf708` | Kein CAN-Nachweis; Messungen betreffen das dort genannte einzelne Board. |
| `main(4).cpp` | Zusätzlich WLAN, Dashboard-Anbindung, einstellbarer Leuchtanteil und PWM-Frequenzen 100/1 000/5 000 Hz | Keine MCP2518FD-Ansteuerung und kein CAN-Nachrichtenaustausch. |
| Dieses Dokument | Verdrahtung, Rollen, Nachrichten, Fehlerreaktion, Rechnungen und Abnahme für zwei Knoten | Neuer Entwurf, keine bereits ausgeführte Implementierung. |

Der Quelltext bindet `dashboard.html` als eingebettete Datei ein und verweist auf weitere Projektdateien. `dashboard.html`, `platformio.ini`, `Makefile` und Zugangsvorlagen liegen diesem Auftrag nicht bei. Die vollständige Firmware lässt sich deshalb aus den beiden Anhängen allein nicht reproduzieren. [^F2-netz]

**Wichtige Änderung gegenüber dem bisherigen CAN-Plan: `INT` liegt nun auf D7/GPIO44. D1 bleibt ausschließlich Tastereingang.**

## 2. Funktionsbild und Betriebsarten

Im **Lokalmode** schaltet jeder Taster die eigene LED. Das entspricht dem elektrischen Grundversuch. Im **CAN-Modus** übernimmt A die Bedienung; B setzt ausschließlich den empfangenen Befehl um.

| Knoten | Taster D1 | LED D0 | Aufgabe im CAN-Modus |
|---|---|---|---|
| **A – Bedienknoten** | Erzeugt den entprellten Schaltzustand | Lokale Anzeige des angeforderten Zustands | Sendet Tasterzustand, Leuchtanteil und Frequenz; prüft die Rückmeldung. |
| **B – Ausgabeknoten** | Zunächst nur im ausdrücklich gewählten Lokalmode aktiv | Zeigt den gültigen CAN-Befehl als PWM | Prüft Nachrichten, setzt PWM, meldet den angewendeten Zustand zurück. |

Diese Rollen sind eine **neue Entwurfsfestlegung**. Der zweite Taster bleibt für den lokalen Gegentest erhalten; eine Gegenrichtung B → A ist eine spätere Erweiterung.

```text
Taster A → Entprellung A → CAN-Befehl → Prüfung B → PWM B → LED B
                              ↑                         │
                 Leuchtanteil/Frequenz                  │
                   als Sollwerte               Zustandsrückmeldung
                                                        │
                                                        ▼
                                                  Diagnose auf A
```

**CAN transportiert die Sollwerte, nicht die einzelnen PWM-Flanken.** Die PWM läuft am Ausgabeknoten mit dessen eigener Hardwareperipherie weiter. Der MCP2518FD übernimmt die CAN-Kommunikation über SPI; der zusätzliche SN65HVD230 und der interne TWAI-CAN-Treiber des ESP32 werden für diesen Aufbau nicht verwendet. [^W3]

## 3. Bauteile und Vorbereitung

Die folgende Stückliste ist eine Festlegung für den symmetrisch verdrahteten Prüfstand:

| Anzahl | Bauteil | Verwendung |
|---:|---|---|
| 2 | XIAO ESP32-S3 mit verlöteten Stiftleisten | Bedien- und Ausgabeknoten |
| 2 | DEBO CAN MCP2518 / Soldered 333020 | Je eine vollständige CAN-Anbindung |
| 2 | Rote LED | D0, stromsenkend und aktiv LOW |
| 2 | Widerstand 3,9 kΩ | LED-Vorwiderstand wie im vorhandenen Versuch |
| 2 | Taster, Schließer | D1 gegen GND |
| 2 | Widerstand 10 kΩ | Externer Pull-up von D1 nach 3V3 |
| 2, optional | Widerstand 120 Ω | Steckbare Abschlüsse; nur bei offenen JP1-Lötbrücken |
| nach Aufbau | Steckbretter, Steckleitungen, verdrilltes Leitungspaar | Versorgung, SPI und CAN |
| 2 | USB-Datenkabel | Je ein Knoten pro USB-Anschluss |
| 1 | Multimeter | Spannung und stromlose Widerstandsprüfung |
| optional | Oszilloskop oder geeigneter Logikanalysator | PWM-Timing und Übertragungsverzögerung |

Vor dem Flashen vorhandene Firmwarestände sichern. Ein separates Verzeichnis hält die Dateien vom AMR getrennt; ein Flashvorgang ersetzt trotzdem das Programm auf dem jeweiligen XIAO. Die vorliegende Überarbeitung ändert keine Firmwaredatei. [^F1-basis]

## 4. Gemeinsamer Pinplan für beide Knoten

Die D-Bezeichnungen sind Boardanschlüsse, die GPIO-Zahlen bezeichnen ESP32-Pins. Die Zuordnung folgt Seeed. D3 als Chip Select und D7 als Interrupt sind hier gewählte Anschlüsse. [^W1]

| XIAO | GPIO | Anschluss/Ziel | Bedeutung |
|---|---:|---|---|
| **D0** | 1 | LED-Kathode | PWM-Ausgang, LOW = LED leitend |
| **D1** | 2 | Taster und 10-kΩ-Pull-up | Eingang, LOW = gedrückt |
| **D3** | 4 | DEBO **NCS** | Chip Select, Auswahl des SPI-Geräts |
| **D7** | 44 | DEBO **INT** | Ereignismeldung, aktiv LOW |
| **D8** | 7 | DEBO **SCK** | SPI-Takt |
| **D9** | 8 | DEBO **SDO** | MISO: Daten vom DEBO zum XIAO |
| **D10** | 9 | DEBO **SDI** | MOSI: Daten vom XIAO zum DEBO |
| **5V** | — | DEBO **VCC** | Versorgung des CAN-Moduls |
| **3V3** | — | LED-Widerstand und Taster-Pull-up | Versorgung der beiden lokalen Signalzweige |
| **GND** | — | DEBO, Taster, gemeinsamer Busbezug | Masse |

`CLKO`, `INT0` und `INT1` bleiben unbeschaltet. Ein angeschlossenes `INT` ersetzt keine Einrichtung der Interruptquellen im CAN-Treiber. [^W2]

Die Pinbilanz je XIAO lautet:

$$
N_{\mathrm{frei}}=11-5_{\mathrm{CAN}}-1_{\mathrm{LED}}-1_{\mathrm{Taster}}=4.
$$

**Unbelegt bleiben D2/GPIO3, D4/GPIO5, D5/GPIO6 und D6/GPIO43.** D2/GPIO3 ist zugleich ein Strapping-Pin, dessen Pegel beim Reset eine Konfiguration beeinflusst; „unbelegt“ bedeutet dort nicht uneingeschränkt verwendbar. D7 ist der hier als Eingang genutzte UART-RX-Pin; D6/UART-TX bleibt frei. Die übrigen Erweiterungskontakte werden in dieser seitlichen Pinbilanz nicht mitgezählt. [^W1]

## 5. LED und Taster verdrahten

### 5.1 Rote LED an D0

Die vorhandene Schaltung bleibt unverändert. Die Anode liegt **über den Widerstand**, nicht direkt, an 3V3. [^F1-basis]

```text
3V3 ──[ 3,9 kΩ ]── Anode LED Kathode ── D0

D0 LOW:   Strom fließt → LED an
D0 HIGH:  näherungsweise kein Strom → LED aus
```

Der GPIO zieht den Strom nach Masse. Die Schaltung arbeitet deshalb **aktiv LOW**. 5 V sind hier keine alternative LED-Versorgung: Der Signalzweig bleibt am 3,3-V-System des XIAO. [^F1-basis]

### 5.2 Taster an D1

```text
3V3 ──[ 10 kΩ ]──┬── D1
                 │
              Taster
                 │
                GND
```

Der externe **Pull-up** hält den offenen Eingang auf HIGH. Beim Drücken verbindet der Taster D1 mit Masse. Im vorhandenen Programm bleibt der interne Pull-up ausgeschaltet: `INPUT`, nicht `INPUT_PULLUP`. So kann der interne Widerstand einen fehlenden externen Pull-up nicht verdecken. [^F2-io]

Die vorhandene Entprellung akzeptiert einen Pegel nach **20 ms unverändert beobachtetem Zustand**. Zusätzlich zählt eine Interrupt-Routine Rohflanken. Diese Zählung ist eine Diagnosehilfe, keine lückenlos nachgewiesene Erfassung aller Kontaktflanken. Die README berichtet selbst über vermutlich verpasste Flanken. [^F2-taster] [^F1-messung]

Die Pull-up-Gegenprobe schaltet beim Start kurz einen internen Pull-down zu. Ein LOW-Ergebnis unterscheidet **nicht** zwischen fehlendem externem Pull-up und gleichzeitig gedrücktem Taster. Auch eine Abweichung der PWM-Pegelprobe benennt noch keine eindeutige Fehlerursache. [^F2-io] [^F2-probe]

## 6. Versorgung und CAN-Verbindung

### 6.1 Versorgung je Knoten getrennt halten

Beim über USB versorgten XIAO steht die USB-Spannung am Anschluss 5V bereit. Der Hersteller-Pinplan des gezeigten DEBO nennt **VCC = 5 V**. Die Modulversorgung ist von den 3,3-V-Signalzweigen zu unterscheiden. [^W1] [^W2-pinout]

```text
USB A → XIAO A 5V → DEBO A VCC
USB B → XIAO B 5V → DEBO B VCC
```

**Die beiden 5-V-Schienen und die beiden 3V3-Ausgänge nicht miteinander verbinden.** Getrennte Plus-Schienen auf dem Steckbrett verwenden. Zwischen den Knoten werden nur CANH, CANL und GND geführt. Widerstandsprüfung und Änderungen an der Verdrahtung erfolgen mit beiden USB-Kabeln abgezogen.

### 6.2 Busleitungen und Abschlüsse

| DEBO A | DEBO B |
|---|---|
| CANH | CANH |
| CANL | CANL |
| GND der Stiftleiste | GND der Stiftleiste |

Die CAN-Klemme hat zwei Anschlüsse; GND kommt separat von der Stiftleiste. Die Ausrichtung der Zeichnung ist unerheblich: Maßgeblich ist die Beschriftung auf der tatsächlichen Platine. [^W2-pinout]

Als gewählte Anfangsabmessungen gelten ungefähr **10 cm SPI-Leitung je Knoten** und **30 cm verdrilltes CANH/CANL-Paar** zwischen den Modulen. Das sind Aufbauvorgaben, keine zugesicherten Längengrenzen.

Für zwei Busenden werden zwei Abschlüsse verwendet. Am DEBO schaltet **JP1** den Abschluss hinzu; **JP2** gehört zur Betriebs-LED. Für abziehbare Diagnosewiderstände bleiben beide JP1 offen und an jedem Ende sitzt stattdessen ein externer 120-Ω-Widerstand. Interne und externe Abschlüsse nicht doppelt einschalten. [^W2] [^W3]

Stromlos ergibt sich theoretisch:

$$
R_{\mathrm{CANH,CANL}}=120\,\Omega\parallel120\,\Omega
=\frac{120\,\Omega\cdot120\,\Omega}{240\,\Omega}
=60\,\Omega.
$$

Ungefähr 60 Ω sind der erwartete Wert; ungefähr 120 Ω passen zu einem einzelnen Abschluss. Widerstand nahe null verlangt eine Kurzschlussprüfung. Der korrekte Gesamtwiderstand bestätigt noch nicht jeden einzelnen Anschluss.

## 7. PWM: LOW-Anteil und HIGH-Tastgrad trennen

**Pulsweitenmodulation (PWM)** verändert die Einschaltdauer innerhalb einer Periode. Die LEDC-Peripherie des ESP32 erzeugt diese Impulse. Im vorhandenen Code startet sie mit 1 kHz, 8 Bit und 50 % angefordertem Leuchtanteil. Über das Dashboard sind die Stufen 100 Hz, 1 kHz und 5 kHz vorgesehen. [^F2-pwm]

Die Periodendauer ist:

$$
T=\frac{1}{f_{\mathrm{PWM}}}.
$$

Mit dem LED-Leuchtanteil $d_{\mathrm{LED}}$ und dem HIGH-Tastgrad des GPIOs $d_{\mathrm H}$ gilt für diesen aktiv-LOW-Aufbau:

$$
d_{\mathrm{LED}}=\frac{t_{\mathrm{LOW}}}{T},
\qquad d_{\mathrm H}=1-d_{\mathrm{LED}}.
$$

Bei 1 kHz und 50 %:

$$
T=1\,\mathrm{ms},\qquad
 t_{\mathrm{LOW}}=t_{\mathrm{HIGH}}=0{,}5\,\mathrm{ms}.
$$

| Angeforderter Leuchtanteil | LOW-Anteil | HIGH-Anteil | LED-Zustand |
|---:|---:|---:|---|
| 0 % | 0 % | 100 % | Aus; D0 dauerhaft HIGH |
| 25 % | 25 % | 75 % | Ein Viertel der Periode leitend |
| 50 % | 50 % | 50 % | Halbe Periode leitend |
| 75 % | 75 % | 25 % | Drei Viertel der Periode leitend |
| 100 % | 100 % | 0 % | Dauerhaft leitend; D0 LOW |

**50 % Leuchtanteil bedeuten nicht nachgewiesene 50 % wahrgenommene Helligkeit.** Das Dokument steuert einen zeitlichen Anteil; eine optische Helligkeitsmessung liegt nicht vor. [^F1-messung]

### 7.1 Umsetzung mit dem vorhandenen `tastgrad()`

Bei 8 Bit hat die Periode $N=2^8=256$ Zählschritte. Für einen ganzzahligen Prozentwert $p$ berechnet der vorhandene Code:

$$
n_{\mathrm{LOW}}=\left\lfloor\frac{256p}{100}\right\rfloor,
\qquad n_{\mathrm{HIGH}}=256-n_{\mathrm{LOW}}.
$$

Der Aufrufwert ist auf 255 begrenzt. Im dokumentierten Arduino-Kern **2.0.17** wird der Maximalwert 255 intern auf dauerhaft HIGH umgesetzt. Dieser Sonderfall ist im Herstellerquelltext bestätigt. Deshalb bedeutet `ledcWrite(..., 255)` hier LED aus; ein tatsächliches HIGH-Verhältnis 255/256 lässt sich mit diesem Aufruf nicht auswählen. [^F2-pwm] [^W4]

| $p$ | Aufrufwert `tastgrad(p)` | Wirksamer Leuchtanteil im idealen Zählermodell |
|---:|---:|---:|
| 0 | 255 | 0 % |
| 25 | 192 | 25 % |
| 50 | 128 | 50 % |
| 75 | 64 | 75 % |
| 100 | 0 | 100 % |

Andere Werte werden quantisiert: Für $p=33$ sind es $84/256=32{,}8125\,\%$. Der Sollwert der messtechnischen Prüfung muss zwischen angefordertem Prozentwert und dem tatsächlich darstellbaren Zählerverhältnis unterscheiden.

Die APIs dürfen nicht stillschweigend auf einen anderen Kern übertragen werden. Arduino-ESP32 3.x hat unter anderem `ledcSetup()` und `ledcAttachPin()` entfernt und die LEDC-Schnittstelle geändert. Entweder wird die bisherige Werkzeugkette reproduziert oder die Migration wird als eigene Änderung geprüft. [^W5]

## 8. Strom, Spannung und Leistung berechnen

### 8.1 Annahmen der Beispielrechnung

Die folgenden Werte sind **theoretische Sollwerte**, keine neuen Messungen:

$$
U_{\mathrm{3V3}}=3{,}3\,\mathrm V,\qquad
R_{\mathrm{LED}}=3{,}9\,\mathrm{k\Omega},\qquad
R_{\mathrm{PU}}=10\,\mathrm{k\Omega}.
$$

Wie in der README wird $U_F=1{,}9\,\mathrm V$ als angenommene LED-Flussspannung verwendet. Zusätzlich werden $U_{\mathrm{OL}}\approx0\,\mathrm V$, der HIGH-Pegel $\approx3{,}3\,\mathrm V$, vernachlässigbare Leckströme und ideale Schaltflanken angenommen. Der tatsächliche LED-Typ und seine Flussspannung bei diesem kleinen Strom sind nicht vermessen. [^F1-basis]

### 8.2 LED während der LOW-Phase

$$
I_{\mathrm{LED,ein}}
=\frac{U_{\mathrm{3V3}}-U_F-U_{\mathrm{OL}}}{R_{\mathrm{LED}}}
\approx\frac{3{,}3\,\mathrm V-1{,}9\,\mathrm V}{3900\,\Omega}
=0{,}359\,\mathrm{mA}.
$$

Damit liegen am Vorwiderstand während der Einschaltphase ungefähr 1,4 V. Für konstante Einschaltwerte gilt:

$$
\overline I_{\mathrm{LED}}=d_{\mathrm{LED}}\,I_{\mathrm{LED,ein}},
\qquad
I_{\mathrm{LED,rms}}=\sqrt{d_{\mathrm{LED}}}\,I_{\mathrm{LED,ein}}.
$$

Bei 50 % Leuchtanteil:

$$
\overline I_{\mathrm{LED}}\approx0{,}179\,\mathrm{mA},
\qquad I_{\mathrm{LED,rms}}\approx0{,}254\,\mathrm{mA}.
$$

### 8.3 Mittlere Leistungen des LED-Zweigs

$$
\overline P_R=d_{\mathrm{LED}}\,I_{\mathrm{LED,ein}}^2R_{\mathrm{LED}},
$$

$$
\overline P_{\mathrm{LED}}\approx d_{\mathrm{LED}}\,U_F I_{\mathrm{LED,ein}},
\qquad
\overline P_{\mathrm{Zweig}}=U_{\mathrm{3V3}}\,\overline I_{\mathrm{LED}}.
$$

| Leuchtanteil | Mittlerer LED-Strom | Vorwiderstand | LED | Gesamter LED-Zweig |
|---:|---:|---:|---:|---:|
| 0 % | 0 mA | 0 mW | 0 mW | 0 mW |
| 25 % | 0,0897 mA | 0,1256 mW | 0,1705 mW | 0,2962 mW |
| 50 % | 0,1795 mA | 0,2513 mW | 0,3410 mW | 0,5923 mW |
| 75 % | 0,2692 mA | 0,3769 mW | 0,5115 mW | 0,8885 mW |
| 100 % | 0,3590 mA | 0,5026 mW | 0,6821 mW | 1,1846 mW |

Die Spaltensummen können durch Rundung leicht abweichen. Verluste des GPIO-Ausgangstreibers sind durch die Annahme $U_{\mathrm{OL}}=0$ vernachlässigt.

**Bei PWM gilt für den Widerstand nicht einfach $\overline P_R=\overline I^2R$.** Maßgeblich ist der Effektivwert beziehungsweise der zeitliche Mittelwert der momentanen Leistung:

$$
\overline P_R=I_{\mathrm{rms}}^2R
=\frac{1}{T}\int_0^T\frac{u_R^2(t)}{R}\,\mathrm dt.
$$

### 8.4 Taster-Pull-up

Bei offenem Taster gilt idealisiert $U_{D1}\approx3{,}3\,\mathrm V$ und $I_{\mathrm{PU}}\approx0$. Bei geschlossenem Taster:

$$
U_{D1}\approx0\,\mathrm V,\qquad
I_{\mathrm{PU}}=\frac{3{,}3\,\mathrm V}{10\,\mathrm{k\Omega}}=0{,}330\,\mathrm{mA},
$$

$$
P_{\mathrm{PU}}=\frac{(3{,}3\,\mathrm V)^2}{10\,\mathrm{k\Omega}}
=1{,}089\,\mathrm{mW}.
$$

Dieser Strom fließt während des gesamten Tastendrucks; die LED-PWM halbiert ihn nicht. Bei gehaltenem Taster und 50-%-LED-PWM beträgt die Summe dieser **beiden Signalzweige** ungefähr $1{,}681\,\mathrm{mW}$. XIAO, CAN-Modul, USB und WLAN sind darin nicht enthalten. Im Fernversuch liegen Tasterzweig und entfernte LED auf unterschiedlichen Knoten.

## 9. Was bei PWM tatsächlich gemessen wird

Für eine ideale Rechteck-PWM ergeben sich aus den genannten Annahmen die zeitlichen Mittelwerte:

$$
\overline U_{D0}\approx(1-d_{\mathrm{LED}})\,U_{\mathrm{3V3}},
$$

$$
\overline U_R\approx d_{\mathrm{LED}}(U_{\mathrm{3V3}}-U_F),
\qquad
\overline U_{\mathrm{LED}}\approx d_{\mathrm{LED}}\,U_F.
$$

Bei 50 % wären das ungefähr **1,65 V an D0 gegen GND**, **0,70 V über dem Vorwiderstand** und **0,95 V über der LED**. Die LED-Anode läge gegen GND im Mittel bei ungefähr **2,60 V**. Ein Multimeter zeigt diese Werte nur näherungsweise, sofern sein gewählter Messbereich den entsprechenden Mittelwert erfasst; die konkrete Fluke-Modellfunktion ist hier nicht dokumentiert.

Eine während PWM angezeigte Spannung über der LED ist daher **nicht automatisch ihre Flussspannung während der leitenden Phase**. Für deren Bestimmung den 100-%-Leuchtfall oder eine zeitaufgelöste Messung verwenden.

### 9.1 Grenzen der vorhandenen Pegelprobe

`pegel_messen()` liest das GPIO-Pad ungefähr 20 ms lang in einer Schleife und zählt LOW-Proben. Die README berichtet 49,3 % statt des Sollwerts 50 %. Das ist ein berichtetes Ergebnis dieses Verfahrens, kein unabhängiger Nachweis einer tatsächlichen PWM von 49,3 %. Der Einfluss des Abtastverfahrens ist im Anhang ausdrücklich nicht vollständig geklärt. [^F2-probe] [^F1-messung]

Die mathematische Schätzung lautet:

$$
\widehat d_{\mathrm{LED}}=\frac{N_{\mathrm{LOW}}}{N_{\mathrm{Proben}}}.
$$

Der bisherige Selbstcheck akzeptiert eine Abweichung von höchstens **5 Prozentpunkten**. Er misst weder LED-Strom noch Helligkeit. Auch bei unterbrochener LED kann das GPIO-Pad weiter die erwartete PWM zeigen. Für eine unabhängige Timing-Prüfung eignet sich die Erfassung der Flanken über mehrere Perioden; für die tatsächliche LED-Funktion kommen Strommessung oder eine ausdrücklich als Beobachtung bezeichnete Sichtprüfung hinzu.

Bei einem massebezogenen Oszilloskop kommen die Masseanschlüsse an GND, niemals an die geschaltete LED-Kathode oder an CANH/CANL. Spannungen über der LED gegebenenfalls aus zwei gegen GND gemessenen Kanälen differenzieren; die zulässige Gerätebeschaltung ist maßgeblich.

## 10. CAN-Nachrichten für Taster und PWM

Alle Festlegungen dieses Abschnitts sind **neu und noch zu implementieren**. Classical CAN genügt für die acht Datenbyte. Die beiden IDs stehen für Nachrichtenarten, nicht für eine vom CAN-Protokoll vergebene Geräteadresse. [^W6]

### 10.1 Anfangsparameter

| Parameter | Festlegung | Herkunft |
|---|---|---|
| CAN-Bitrate | 125 kbit/s, beide Knoten | Gewählter Einstieg |
| CAN-Modus | Classical CAN, Normalbetrieb | Gewählter Einstieg |
| Identifier | 11 Bit | Gewähltes Rahmenformat |
| Datenlänge | 8 Byte, keine Remote- oder FD-Rahmen | Protokollfestlegung |
| DEBO-Quarz | 40 MHz bei der dokumentierten Ausführung | Herstellerstückliste [^W3] |
| Sendeintervall A | 100 ms | Gewählter Versuchswert |
| PWM B | Anfangs 1 kHz und 50 % bei gedrücktem Taster | Aus lokalem Grundversuch übernommen |
| Erlaubte Frequenzen | 100, 1 000, 5 000 Hz | Im beigefügten Quelltext enthalten [^F2-pwm] |
| Empfangszeitüberschreitung B | 500 ms ohne neuen gültigen Befehl | Gewählte LED-Fehlerreaktion |

**40-MHz-Quarz, SPI-Takt, 125-kbit/s-CAN-Bitrate, 10-Hz-Nachrichtenrate und 1-kHz-PWM sind verschiedene Größen.** Die SPI-Frequenz wird separat passend zur verwendeten Bibliothek und Verdrahtung festgelegt und im Messprotokoll vermerkt.

### 10.2 `0x100`: Bedienbefehl A → B

| Byte | Feld | Bedeutung |
|---|---|---|
| 0–3 | `seq` | Vorzeichenloser 32-Bit-Zähler, Little Endian: niederwertiges Byte zuerst |
| 4 | `taster` | 0 = losgelassen; 1 = entprellt gedrückt; andere Werte ungültig |
| 5 | `leucht_prozent` | Ganzzahlig 0–100; Sollwert während des Tastendrucks |
| 6–7 | `pwm_hz` | Vorzeichenlose 16-Bit-Frequenz, Little Endian |

A sendet den Zustand **zyklisch auch bei losgelassenem Taster**. Eine reine Meldung der Drückflanke reicht nicht: B muss Freigabe, Loslassen und Aktualität unterscheiden können. Der Zähler steigt bei jedem neu erzeugten zyklischen Befehl, nicht bei einer Wiederholung desselben Rahmens durch den CAN-Controller.

Testvektor: Zähler 42, Taster gedrückt, 50 %, 1 kHz:

```text
CAN-ID 0x100, DLC 8
2A 00 00 00 01 32 E8 03
```

Dieser Vektor ist rechnerisch erzeugt, nicht vom Bus aufgezeichnet.

### 10.3 `0x101`: Zustandsrückmeldung B → A

Nach Annahme und Anwendung eines neuen Befehls meldet B:

| Byte | Feld | Bedeutung |
|---|---|---|
| 0–3 | `seq_echo` | Zähler des zugehörigen Befehls |
| 4 | `status` | Bit 0: Befehl angenommen; Bit 1: frisch; Bit 2: LED freigegeben; Bit 3: PWM-Konfiguration erfolgreich; Bit 4: wartet auf Loslassen; Bit 5–7: 0 |
| 5 | `leucht_aktiv` | Tatsächlich angeforderter lokaler Leuchtanteil; 0 bei ausgeschaltetem Ausgang |
| 6–7 | `pwm_hz_aktiv` | Vom lokalen PWM-Treiber gemeldete Frequenz; 0 bei fehlgeschlagener Initialisierung |

**„Angewendet“ ist eine Software-/Konfigurationsrückmeldung, keine optische Bestätigung.** Die gemessene Pad-PWM gehört separat in die Diagnose und darf nicht aus dem Sollwert erfunden werden.

### 10.4 Annahme, Zähler und Wiedereinstieg

B prüft ID, Rahmenart, DLC, Tasterwert, Prozentbereich und erlaubte Frequenz **vor** einer Ausgangsänderung. Fehlerhafte Nachrichten setzen den Frische-Timer nicht zurück. Doppelte oder rückwärts laufende Zählerstände verlängern ihn ebenfalls nicht.

Für laufende Kommunikation kann der Fortschritt modulo $2^{32}$ geprüft werden:

$$
\Delta=(s_{\mathrm{neu}}-s_{\mathrm{alt}})\bmod2^{32},
\qquad 0<\Delta<2^{31}.
$$

Das ist eine Fortschrittsregel für diesen Versuch, keine Authentisierung. Nach Reset oder Timeout wartet B bei ausgeschalteter LED auf einen gültigen **Loslassen-Befehl**. Dieser synchronisiert den Zähler neu; erst ein nachfolgender neuer Drückbefehl darf wieder einschalten. Ein Senderneustart mit zurückgesetztem Zähler wird nicht durch bloßes Akzeptieren alter eingeschalteter Zustände kaschiert.

Vor dem ersten gezählten Testlauf wird dieser Wiedereinstieg einmal mit einem Loslassen-Befehl durchlaufen. Der Zustandspfad lautet:

```text
START / TIMEOUT → AUS, AUF LOSLASSEN WARTEN
                      │ gültiger Loslassen-Befehl
                      ▼
                  BEREIT, AUS
                      │ neuer gültiger Drückbefehl
                      ▼
                  PWM FREIGEGEBEN
```

Das ist ein bewusst gewähltes Wiedereinstiegsverhalten für eine LED, kein Nachweis einer funktionalen Sicherheitsfunktion.

## 11. Firmware und Dashboard aus dem Bestand ableiten

### 11.1 Was übernommen und was getrennt wird

| Bestehender Teil | Verwendung im neuen Entwurf |
|---|---|
| `PIN_LED = D0`, `PIN_TASTER = D1` | Unverändert übernehmen. |
| `tastgrad()`, `led_setzen()`, Frequenzprüfung | Als lokale Ausgangsschicht verwenden; Kernabhängigkeit dokumentieren. |
| `pullup_pruefen()`, Rohflankenzähler, Entprellung | Für lokalen Tastertest und Bedienzustand übernehmen. |
| `s`, `l`, `b`, `h` | Im Lokalmode erhalten; im CAN-Modus keine verdeckte lokale Übersteuerung von B. |
| `Quelle` | Um eine klar ausgewiesene CAN-Quelle und Fehlerreaktion ergänzen. |
| WLAN-/Webfunktionen | Optional weiterverwenden, aber nicht für die CAN-Grundfunktion erforderlich machen. |
| MCP2518FD-Treiber, Sende-/Empfangslogik, Timeout | Neu implementieren. |

Der vorliegende Code lässt Taster, serielle Befehle und Webaktionen denselben Ausgang verändern. Im neuen CAN-Modus ist das am Ausgabeknoten nicht erlaubt: **Nur die gültige CAN-Zustandslogik darf LED B steuern.** Lokale Blink- oder LED-Befehle werden dort zurückgewiesen, bis bewusst auf Lokalmode umgeschaltet wurde. [^F2-taster] [^F2-web]

### 11.2 Blockierende Diagnose nicht übersehen

Die vorhandene Pegelprobe blockiert etwa **20 ms**. Im Startablauf wird außerdem auf drei Blinkzyklen gewartet; bei 200 ms je Halbperiode sind das rechnerisch ungefähr **1,2 s**. `server.handleClient()` liegt ebenfalls in der Hauptschleife. Diese Eigenschaften sind im Quelltext sichtbar. [^F2-probe] [^F2-loop]

**Neue Implementierungsregel:** CAN-Empfang, Frischeprüfung und Ausgangsreaktion werden regelmäßig bearbeitet, bevor lang laufende Diagnosearbeit startet. Für den ersten Timing-Nachweis bleiben WLAN und automatische Pegelproben aus. Später werden diese Funktionen einzeln zugeschaltet; die tatsächlich längste Bearbeitungslücke wird protokolliert.

Die Taster-ISR bleibt kurz. SPI-Transaktionen, Webausgaben und längere Messschleifen gehören nicht in eine selbst ergänzte Interrupt-Routine. Die ISR-Anbindung des CAN-Bausteins folgt der ausdrücklich ausgewählten Bibliothek, statt deren Aufrufkontext zu erraten.

Der bisherige Start-Blinktest ist ein lokaler Funktionstest und wird im CAN-Modus nicht automatisch ausgeführt. Das im vorhandenen Kommentar genannte mögliche Aufblitzen beim PWM-Anschalten ist **nicht gemessen**. Ein über den gesamten Bootvorgang garantiert ausgeschalteter Ausgang wird hier nicht behauptet; dafür wären Initialisierung und gegebenenfalls Hardware gesondert zu prüfen. [^F1-messung] [^F2-pwm]

### 11.3 Dashboard: Sollwert und Rückmeldung auseinanderhalten

Das vorhandene `main(4).cpp` enthält Webhandler für LED, Blinken, Leuchtanteil, Frequenz und Pegelprobe. Für den CAN-Modus entsteht daraus eine andere Bedienlogik: Auf A werden Leuchtanteil und Frequenz als **ausgehende Sollwerte** eingestellt; B zeigt **empfangene und angewendete Werte** an. Die bestehenden direkten LED-/Blinkaktionen von B sind nur im Lokalmode verfügbar. [^F2-web]

Die künftige Anzeige muss mindestens Tasterzustand, Sendezähler, letzten angewendeten Zähler, Rückmeldungsalter, Leuchtanteil, Frequenz, Betriebsart und CAN-Fehlerzustand trennen. `0 %` ist nicht automatisch „Verbindung ausgefallen“: Es kann auch ein gültiger Aus-Befehl sein.

Die beiden Geräte erhalten verschiedene Hostnamen, beispielsweise `can-a` und `can-b`, statt zweimal `amr-esp32s3`. Ohne Zugangskonfiguration eröffnete der damalige Code einen offenen Access Point; seit 19.12.2026 bleibt das WLAN dann aus. Für einen weiterverwendeten Dashboard-Betrieb wird deshalb eine bewusste Netzkonfiguration mit getrennten Gerätenamen und geschütztem Zugang vorgesehen. Der Browser transportiert keine CAN-Befehle zwischen den Boards. [^F2-netz]

## 12. Zeitverhalten und Fehlerreaktion

### 12.1 Tastendruck bis LED

Für den gewählten zyklischen Ansatz lässt sich die Reaktionszeit zerlegen:

$$
t_{\mathrm{Reaktion}}
=t_{\mathrm{Entprellung}}+t_{\mathrm{Warten,TX}}
+t_{\mathrm{CAN}}+t_{\mathrm{Bearbeitung,B}}+t_{\mathrm{PWM-Phase}}.
$$

Bei regelmäßig bearbeiteter Entprellung sind 20 ms vorgesehen; bis zum nächsten 100-ms-Sendezeitpunkt können fast 100 ms hinzukommen. Warteschlangen, Laufzeitunterbrechungen und die Lage der nächsten PWM-Flanke müssen zusätzlich gemessen werden. **Die Formel ist keine Worst-Case-Garantie aus den bisherigen Dateien.**

Ein gewähltes erstes Prüfziel ist **höchstens 150 ms bei 1 kHz und ohne Dashboard** vom stabilen Tasterpegel bis zur ersten entsprechenden LED-PWM-Phase. Dafür beide Signale mit derselben Zeitbasis erfassen. Zeitstempel zweier nicht synchronisierter ESP32 dürfen nicht unmittelbar voneinander abgezogen werden.

Alternativ misst A die Rundlaufzeit mit seiner eigenen Uhr:

$$
t_{\mathrm{RTT}}=t_{\mathrm{Antwort,empfangen,A}}-t_{\mathrm{Befehl,abgesendet,A}}.
$$

Sie enthält Hinweg, Verarbeitung und Rückweg und ist **nicht** identisch mit der Einwegreaktion der LED.

### 12.2 Empfangszeitüberschreitung

B verwaltet den Zeitpunkt des letzten neuen, gültigen Bedienbefehls:

$$
t_{\mathrm{Alter}}=t_{\mathrm{jetzt,B}}-t_{\mathrm{RX,gueltig,B}}.
$$

Bei $t_{\mathrm{Alter}}\ge500\,\mathrm{ms}$ wird der LED-Leuchtanteil null: **D0 dauerhaft HIGH**. Der Zustand wird als Timeout gespeichert, und der Wiedereinstieg verlangt Loslassen. Als erstes Abnahmefenster werden **500 bis 550 ms ab dem letzten gültigen Empfang** gewählt. Auch dieses Fenster ist erst nach Messung erfüllt.

Ein stillstehendes Hauptprogramm führt seine Timeoutprüfung nicht mehr aus. Die hier beschriebene Softwarelogik deckt einen ausgefallenen Nachrichtenstrom ab, nicht sämtliche denkbaren Hardware- und Firmwarefehler.

### 12.3 ACK, Rückmeldung und Licht sind drei verschiedene Nachweise

Ein CAN-ACK bestätigt den korrekten Empfang auf der Protokollebene. Die Rückmeldung `0x101` bestätigt dagegen die Verarbeitung durch die Anwendung. Die LED-Funktion muss zusätzlich elektrisch oder optisch geprüft werden. [^W6]

Im **Listen-only-Modus** sendet ein Controller kein ACK. Bei genau zwei Knoten fehlt dem verbleibenden Sender dann der bestätigende Teilnehmer. Ein solcher Versuch prüft fehlende CAN-Bestätigung; er ist kein normaler Betrieb mit einem unabhängigen dritten Beobachter. Der konkrete Fehlerzustand wird protokolliert, nicht pauschal als Bus-off vorausgesetzt. [^W7]

## 13. Phasenweise Inbetriebnahme

Alle neuen Phasen stehen offen. Der berichtete Vorversuch ersetzt die Prüfung des zweiten Boards und des neuen Aufbaus nicht.

| Phase | Aufgabe | Abnahmekriterium |
|---|---|---|
| **P0 – Bestand sichern** | Quelldateien, Werkzeugversionen und Board-/Portzuordnung festhalten | Reproduzierbare Rückkehr zum lokalen Versuch möglich |
| **P1 – Lokal A und B** | LED/Taster je Board getrennt prüfen, ohne CAN-Wirkung | HIGH/LOW-Zustände korrekt; lokale PWM und Entprellung funktionieren |
| **P2 – CAN-Hardware** | Pinplan, Versorgung, SPI-Verbindung und Abschlüsse prüfen | Keine Pinüberschneidung; ungefähr 60 Ω stromlos; Controller ansprechbar |
| **P3 – Nachrichten** | Nach Loslassen-Freigabe künstlichen Befehl und Rückmeldung testen | 1 000 Befehle mit zugeordneten Rückmeldungen ohne Abweichung |
| **P4 – Taster → entfernte LED** | Entprellten Zustand von A zyklisch senden | Drücken und Loslassen wirken an B; kein lokaler Nebenpfad steuert B |
| **P5 – PWM und Fehler** | Leuchtanteil, Frequenz, ungültige Daten und Timeout prüfen | Alle dokumentierten Grenzfälle bestanden |
| **P6 – Dashboard** | Optional WLAN/Web schrittweise zuschalten | Bedienpfade eindeutig; erneuter Timing- und Lastnachweis |

CAN FD, höhere Buslast und die Gegenrichtung B → A sind spätere eigene Versuche. Sie werden nicht gleichzeitig mit Taster, PWM und Dashboard eingeführt.

## 14. Prüffälle und Diagnose

Die folgende Tabelle enthält **Sollverhalten**, keine neuen Messwerte.

| ID | Test | Erwarteter Befund |
|---|---|---|
| T01 | Beide USB-Kabel abziehen, CANH–CANL messen | Ungefähr 60 Ω bei zwei wirksamen Abschlüssen |
| T02 | Taster offen, dann gedrückt | D1 ungefähr 3,3 V, dann ungefähr 0 V |
| T03 | Lokaler Modus, 1 kHz und 50 % | Gedrückt: PWM; losgelassen: D0 HIGH; beide Boards einzeln prüfen |
| T04 | Leuchtanteile 0/25/50/75/100 % | Verhältnis und Endpunkte gemäß Abschnitt 7; 0 % wirklich aus |
| T05 | 100/1 000/5 000 Hz bei 50 % | Periodendauern 10/1/0,2 ms, unabhängig von der CAN-Nachrichtenrate |
| T06 | CAN, 1 000 Befehle bei 100-ms-Intervall | 1 000 passende Anwendungen/Rückmeldungen; etwa 100 s Versuchsdauer |
| T07 | Taster A drücken/loslassen, B bleibt CAN-gesteuert | LED B folgt; B-Taster oder Web-LED-Befehl übersteuern nicht |
| T08 | A stoppt Befehlsnachrichten, beide CAN-Controller bleiben normal aktiv | B schaltet nach Timeout aus, obwohl andere CAN-Kommunikation möglich bleibt |
| T09 | B stoppt nur Anwendungsrückmeldungen | A erkennt fehlende `0x101`; ein CAN-ACK allein gilt nicht als Erfolg |
| T10 | B auf Listen-only | A erhält kein reguläres ACK; Fehler- und Sendezustände protokollieren |
| T11 | Gültiger CAN-Rahmen mit Prozentwert 101 oder falscher Datenlänge | Anwendung verwirft ihn; Frische-Timer wird nicht erneuert |
| T12 | Immer denselben Zähler senden | Duplikate verlängern die Freigabe nicht; B erreicht Timeout |
| T13 | B neu starten, Taster A währenddessen gehalten | Nach Initialisierung aus bleiben; erst Loslassen und erneutes Drücken geben frei |
| T14 | Spannungsfrei einen Abschluss entfernen | Widerstand ungefähr 120 Ω; Kommunikation/Signalform messen, Ausfall nicht erzwingen |
| T15 | Dashboard/automatische Pegelprobe zuschalten | Gegenprobe zu Laufzeit, Empfang und 500–550-ms-Timeoutfenster |
| T16 | Im CAN-Modus Befehl `l` oder `b` an B | Keine verdeckte Ausgangsänderung; Hinweis auf erforderlichen Lokalmode |

Ein fehlender Abschluss muss bei einem kurzen Prüfstand nicht sofort Nachrichtenverlust erzeugen. Deshalb bleibt die elektrisch richtige Beschaltung ein eigenes Kriterium. Ein erfolgreicher kurzer Versuch mit falschem Abschluss hebt die Aufbauvorgabe nicht auf.

**Diagnosefolge:** Versorgung und Masse → Abschluss → SPI/Controllerinitialisierung → gültiger CAN-Empfang → gültige Anwendung/Rückmeldung → PWM-Pad → LED-Zweig. Aus „LED dunkel“ folgt nicht automatisch „CAN defekt“.

An D1 unaufgefordert gezählte Flanken weisen auf einen instabilen Eingang hin. Fehlender Pull-up, Kontaktprobleme oder Störungen sind zu unterscheiden; der Rohflankenzähler allein benennt die Ursache nicht. Die bereits vorhandene Gegenprobe und die Spannungsmessung liefern zusätzliche Information.

## 15. Messprotokoll und Abschlusskriterium

Für jeden Lauf folgende Angaben festhalten; leere Felder bleiben **offen**, nicht „bestanden“:

| Feld | Eintrag |
|---|---|
| Datum, Test-ID, Betriebsart | offen |
| Firmwarestand und Bibliotheksversionen | offen |
| Board A / Board B, USB-Portzuordnung | offen |
| Tatsächliche DEBO-Revision und Quarz | offen |
| VCC und 3V3 je Knoten | offen |
| Abschlusswiderstand, Leitungsabmessungen | offen |
| CAN-Bitrate und SPI-Frequenz | offen |
| Angeforderte und angewendete PWM | offen |
| Neue Befehle, Rückmeldungen, Duplikate, Zählerlücken | offen |
| Controllerfehler, Überläufe, verlorene Sendeaufträge | offen |
| Reaktionszeit oder RTT, Messmethode | offen |
| Timeoutreaktion, größter Schleifenabstand | offen |
| Sichtbeobachtung / elektrische Messung | getrennt eintragen |
| Rohdaten und Urteil | offen |

Eine zweckmäßige Kennzahl des 1 000-Nachrichten-Tests ist:

$$
q_{\mathrm{fehlende\ Rueckmeldung}}
=\frac{N_{\mathrm{Befehle}}-N_{\mathrm{eindeutig\ bestaetigten\ Befehle}}}
{N_{\mathrm{Befehle}}}\cdot100\,\%.
$$

Sie beschreibt fehlende Anwendungsrückmeldungen, **keine physikalische Bitfehlerrate**. Doppelte Antworten zählen nicht mehrfach. Erzeugte, in den Treiber übernommene, auf dem Bus bestätigte und von B angewendete Nachrichten werden getrennt gezählt, soweit der Treiber diese Nachweise bereitstellt.

- [ ] Beide lokalen Taster-/LED-Zweige geprüft.
- [ ] Pinplan und Versorgung ohne Konflikte aufgebaut.
- [ ] 1 000 Befehle mit eindeutigen Rückmeldungen nachgewiesen.
- [ ] PWM-Grenzfälle und Frequenzen geprüft.
- [ ] Timeout, ungültige Nachrichten und Wiedereinstieg geprüft.
- [ ] Dashboard separat zugeschaltet und erneut geprüft, sofern verwendet.
- [ ] Istwerte, Rohdaten und verbleibende Grenzen dokumentiert.

**Abgeschlossen ist der Grundversuch, wenn Tastendruck, CAN-Übertragung, angewendete PWM und Fehlerreaktion jeweils einen eigenen überprüfbaren Nachweis besitzen.** Eine blinkende LED allein genügt dafür nicht.

## 16. Quellen und Geltungsbereich

Dateiquellen beziehen sich auf die beiden bereitgestellten Anhänge. Herstellerquellen wurden am **10. September 2026** gelesen. Alle neuen Rollen, CAN-IDs, Nachrichtenfelder, Timingziele und Phasen sind Entwurfsfestlegungen dieses Dokuments. Die elektrische Rechnung folgt aus den angegebenen Annahmen; die historischen Messwerte sind als berichtete Ergebnisse kenntlich gemacht.

[^F1-basis]: Bereitgestellte Datei `README(5).md`, Abschnitte „Verdrahtung“, „PWM an D0“, „Bauen, Flashen, Monitor“. Grundlage: aktive-LOW-LED D0, Taster D1, 3,9 kΩ, 10 kΩ, angenommene Flussspannung 1,9 V sowie Überschreiben der Firmware beim Flashen.

[^F1-messung]: Bereitgestellte Datei `README(5).md`, Abschnitte „Gemessene Ausgabe“, „Tastgrad an D0“, „Taster unter PWM“ und „Fassung ohne PWM“. Berichtete Messung vom 2026-09-10: unter anderem 49,3 % LOW-Proben bei 50-%-Soll, 13 Betätigungen in der PWM-Fassung und ausdrücklich nicht gemessene Helligkeit/Startblitz. Keine erneute Messung für dieses Dokument.

[^F2-io]: Bereitgestellte Datei `main(4).cpp`, `PIN_LED`, `PIN_TASTER`, `pullup_pruefen()` und `pullup_ausgeben()`; externer Pull-up und 5-ms-Gegenprobe.

[^F2-pwm]: Bereitgestellte Datei `main(4).cpp`, `PWM_START_HZ`, `PWM_STUFEN_HZ`, `PWM_BITS`, `tastgrad()`, `led_setzen()`, `frequenz_setzen()` und `pwm_starten()`.

[^F2-taster]: Bereitgestellte Datei `main(4).cpp`, `ENTPRELL_MS`, `taster_isr()` und `taster_auswerten()`; lokale LED-Steuerung und Rohflankenzählung.

[^F2-probe]: Bereitgestellte Datei `main(4).cpp`, `pegel_messen()`, `pegel_bearbeiten()` und `pegel_ausgeben()`; blockierendes Messfenster und 5-Prozentpunkte-Selbstcheck.

[^F2-netz]: Bereitgestellte Datei `main(4).cpp`, eingebettete `dashboard.html`, Zugangskonfiguration, `HOSTNAME`, `AP_SSID`, `ap_starten()` und `wlan_starten()`. Die referenzierten weiteren Projektdateien wurden nicht mitgeliefert.

[^F2-web]: Bereitgestellte Datei `main(4).cpp`, Webhandler `web_led()`, `web_blinken()`, `web_hell()`, `web_pwm()`, `server_einrichten()` und `befehl_ausfuehren()`.

[^F2-loop]: Bereitgestellte Datei `main(4).cpp`, `setup()` und `loop()`, insbesondere Start-Blinkschleife, Pegelprobe, Webserverbearbeitung und Schleifenzeitmessung.

[^W1]: Seeed Studio, „Getting Started with Seeed Studio XIAO ESP32-S3 Series“, Tabellen „Pin Map“, „Power Pins“ und „Strapping Pins“. Quelle: `https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/`.

[^W2]: Soldered, „CAN Transciever MCP2518 – Hardware details“, Anschluss- und Jumpertabellen. Quelle: `https://docs.soldered.com/mcp2518/hardware/`.

[^W2-pinout]: Soldered, Hersteller-Pinout zu 333020, insbesondere Kennzeichnung „VCC: 5V“. Quelle: `https://docs.soldered.com/assets/images/pinout-75866eed6bb67c9ab129b64d509657e8.png`.

[^W3]: Soldered-Hardwarearchiv, Stückliste V1.1.1: MCP2518FDT-E/SL, ATA6561-GAQW-N, 40-MHz-Quarz und 120-Ω-Widerstand. Quelle: `https://github.com/SolderedElectronics/CAN-Transceiver-MCP2518-board-hardware-design/blob/main/OUTPUTS/V1.1.1/CAN%20Transceiver%20MCP2518%20board%20BOM.csv`. Ergänzend Microchip zum externen Controller über SPI: `https://www.microchip.com/en-us/product/mcp2518fd`.

[^W4]: Espressif, Arduino-ESP32, Tag `2.0.17`, `cores/esp32/esp32-hal-ledc.c`, Funktion `ledcWrite()`: Maximalwert wird auf dauerhaft HIGH umgesetzt. Quelle: `https://github.com/espressif/arduino-esp32/blob/2.0.17/cores/esp32/esp32-hal-ledc.c`.

[^W5]: Espressif, „Migration from 2.x to 3.0“, Abschnitt LEDC. Quelle: `https://docs.espressif.com/projects/arduino-esp32/en/latest/migration_guides/2.x_to_3.0.html`.

[^W6]: CAN in Automation, „CAN CC“, insbesondere Rahmenformat, Nutzdatenlänge und ACK-Feld. Quelle: `https://www.can-cia.org/can-knowledge/can-cc`.

[^W7]: Microchip, Online-Dokumentation „Listen Only Mode“: passiver Empfang ohne ACK und ohne gesendete Fehlerflags. Allgemeine Modusbeschreibung, keine hier geprüfte Bibliotheksimplementierung für den Prüfstand. Quelle: `https://onlinedocs.microchip.com/oxy/GUID-7112B2B7-9230-4367-BBFB-942C5B51D8BF-en-US-15/GUID-86622665-D7A1-46DA-B104-1CDF4212597E.html`.
