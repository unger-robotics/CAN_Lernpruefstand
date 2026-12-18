**Wie verarbeitet `main(3).cpp` einen Tastendruck und steuert damit die LED?**

Das Programm prüft eine kleine Schaltung am Seeed Studio XIAO ESP32S3: Ein Taster an D1 schaltet nach Entprellung eine rote LED an D0. Bei eingeschalteter LED erzeugt die PWM-Hardware ein Signal mit 1 kHz und 50 % Leuchtzeit. Zusätzlich meldet das Programm Gerätedaten, prüft den externen Pull-up, zählt registrierte Tasterflanken und nimmt serielle Befehle entgegen.

Grundlage dieser Erklärung ist die vollständig gelesene Datei `main(3).cpp` mit 345 Zeilen. Sie ist inhaltlich identisch mit der zuvor bereitgestellten Datei `main(2).cpp`. Die Erklärung und die SVG beschreiben den Quelltext. Die Firmware wurde für diese Erklärung nicht verändert, neu gebaut oder auf Hardware ausgeführt.

**Die elektrische Bedeutung der beiden Pins.** Beide Zweige sind aktiv LOW: Ein niedriger Pegel entspricht dem aktiven Zustand. Beim Taster bedeutet LOW „gedrückt“. Die LED leuchtet während der LOW-Phase von D0, weil D0 dann den Strompfad zur Masse schließt.

| Element | Bedeutung im Code | Elektrischer Bezug |
| --- | --- | --- |
| `PIN_LED = D0` | PWM-Ausgang für die LED | 3V3 → 3,9 kΩ → LED → D0 |
| `PIN_TASTER = D1` | Eingang für den Taster | Externer 10-kΩ-Pull-up nach 3V3; Taster nach GND |
| `LED_AN = LOW` | Aktiver LED-Pegel | LOW-Phase lässt die LED leuchten |
| `TASTER_GEDRUECKT = LOW` | Aktiver Tasterpegel | Geschlossener Taster zieht D1 nach GND |
| `led_soll` | Zuletzt angeforderter LED-Zustand | Kann auch durch den seriellen Befehl `l` geändert werden |

`D0` und `D1` sind Board-Bezeichnungen aus der Arduino-Variante. Der Code verwendet diese Symbole und setzt keine GPIO-Nummern von Hand ein. Ein Pull-up ist ein Widerstand, der einen ansonsten offenen Eingang auf HIGH zieht. Der interne Pull-up bleibt im normalen Betrieb abgeschaltet, damit der externe Widerstand überprüfbar bleibt.

**Drei Abläufe erfüllen unterschiedliche Aufgaben.** Die Hauptschleife fragt den Taster ab und bearbeitet Befehle. Ein Interrupt unterbricht den normalen Programmablauf, wenn ein entsprechendes Ereignis eintrifft; hier erhöht die Interrupt-Service-Routine, kurz ISR, den Rohflankenzähler. Die LEDC-Hardware ist die PWM-Peripherie des ESP32 und erzeugt das Ausgangssignal selbstständig. Deshalb erzeugt `delay(1)` in der Hauptschleife nicht die PWM-Frequenz.

| Ablauf | Auslöser | Aufgabe |
| --- | --- | --- |
| `setup()` | Nach Programmstart beziehungsweise Reset | Einmalige Einrichtung und Startdiagnose |
| `loop()` | Wiederholter Aufruf durch die Arduino-Laufzeit | Taster auswerten, seriellen Befehl bearbeiten, 1 ms Pause anfordern |
| `taster_isr()` | Registrierter Pegelwechsel an D1 | `rohflanken` um eins erhöhen |
| LEDC-Hardware | Konfigurierter Hardware-Zähler | PWM an D0 mit dem zuletzt geschriebenen Tastgrad erzeugen |

**Was beim Start geschieht.** Die Reihenfolge in `setup()` ist für die Diagnose relevant:

1. `pwm_starten()` richtet den PWM-Kanal ein, verbindet ihn mit D0, aktiviert das digitale Zurücklesen des Pins und fordert anschließend „LED aus“ an.
2. `pullup_pruefen()` schaltet für 5 ms einen internen Pull-down an D1 ein. Anschließend wird D1 gelesen. Danach folgt `INPUT`, also Betrieb ohne internen Pull-Widerstand, und eine weitere Wartezeit von 5 ms.
3. `attachInterrupt(..., CHANGE)` meldet die ISR an. Damit beginnt die Zählung nach der Pull-up-Gegenprobe; deren künstliche Pegeländerungen werden nicht mitgezählt.
4. `Serial.begin(115200)` initialisiert die serielle Schnittstelle. Auf eine Verbindung zum Monitor wird höchstens ungefähr 3 s gewartet.
5. Chipdaten, Pull-up-Befund, PWM-Konfiguration und die Pegelprobe werden ausgegeben. Ein bereits LOW stehender Taster erzeugt zusätzlich eine Meldung.
6. `blinken(3)` schaltet dreimal für 200 ms auf „an“ und für 200 ms auf „aus“. Die angeforderten Wartezeiten summieren sich auf 1,2 s.
7. Hilfe und „Bereit“ werden ausgegeben; danach beginnt die laufende Tasterauswertung.

Die Pull-up-Gegenprobe liefert ein Indiz für einen nach HIGH ziehenden externen Strompfad. Ein LOW-Ergebnis kann auch durch einen während der Probe gedrückten Taster entstehen. Ein HIGH-Ergebnis bestimmt weder den Widerstandswert noch beweist es allein die vollständige korrekte Verdrahtung.

**Wie die LED-PWM berechnet wird.** PWM bedeutet Pulsweitenmodulation: Innerhalb einer festen Periode wechselt der Ausgang zwischen HIGH und LOW. Der Tastgrad ist der Zeitanteil eines festgelegten Pegels. Hier zählt LEDC die HIGH-Zeit, während für die LED die LOW-Zeit die Leuchtzeit ist.

Die Konstanten legen fest:

$$
f_\mathrm{PWM}=1000\,\mathrm{Hz},\qquad
T=\frac{1}{f_\mathrm{PWM}}=1\,\mathrm{ms},\qquad
N=2^8=256.
$$

`PWM_PERIODE = 1UL << PWM_BITS` verschiebt eine binäre Eins um acht Stellen nach links. Das ergibt 256 mögliche Zählschritte pro Periode. `LED_HELL_PROZENT = 50` beschreibt den gewünschten Leuchtzeitanteil. Eine Aussage über 50 % der wahrgenommenen Helligkeit wird damit nicht kalibriert.

Die zentrale Umrechnung lautet:

```cpp
const uint32_t leuchtet = PWM_PERIODE * hell_prozent / 100;
const uint32_t high = LED_AN == LOW ? PWM_PERIODE - leuchtet : leuchtet;
```

Bei „LED an“ folgt:

$$
N_\mathrm{leuchtet}=256\cdot\frac{50}{100}=128,
\qquad
N_\mathrm{HIGH}=256-128=128.
$$

`led_setzen(true)` ruft somit `ledcWrite(0, 128)` auf: Kanal 0 erhält einen HIGH-Anteil von 128/256. Die übrigen 128 Schritte sind LOW. Die LED leuchtet pro Periode etwa 0,5 ms.

Bei „LED aus“ wird `tastgrad(0)` aufgerufen: `leuchtet` wird null, `high` wird 256, und die letzte Zeile von `tastgrad()` gibt dafür 255 zurück. Der Quelltextkommentar und die zuvor gelieferte README beschreiben für den verwendeten Arduino-Kern 2.0.17 die Sonderbehandlung dieses Werts als dauerhaft HIGH. Die Rückgabe 255 ist direkt im vorliegenden Code nachvollziehbar; die interne Umwandlung des Kerns ist in dieser Datei selbst nicht implementiert.

| Aufruf | Übergebener Leuchtzeitanteil | Ergebnis von `tastgrad()` | Beabsichtigter D0-Zustand |
| --- | ---: | ---: | --- |
| `led_setzen(true)` | 50 % | 128 | 50 % HIGH und 50 % LOW |
| `led_setzen(false)` | 0 % | 255 | Dauerhaft HIGH über den beschriebenen Kern-Sonderfall |

`led_setzen()` merkt außerdem den Zustand in `led_soll`. Taster, serieller LED-Befehl und Blinktest verwenden alle diese eine Ausgabefunktion. Dadurch wird die elektrische Aktiv-LOW-Umkehr an einer gemeinsamen Stelle behandelt.

**Warum D0 gleichzeitig zurückgelesen wird.** `pwm_starten()` enthält `PIN_INPUT_ENABLE(GPIO_PIN_MUX_REG[PIN_LED])`. Laut Quelltextkommentar wird damit nach dem Anschluss der PWM der digitale Eingangspfad des Pins wieder aktiviert, damit `digitalRead(D0)` den Pad-Pegel lesen kann. Die PWM-Verbindung soll dabei erhalten bleiben. Das ist eine ESP32-spezifische Registeroperation.

Der Kommentar beschreibt außerdem einen möglichen kurzen LOW-Zustand beim Anschließen des PWM-Kanals, bevor `led_setzen(false)` greift. Ein dadurch mögliches Aufblitzen ist hier eine aus dem beschriebenen Startverhalten abgeleitete Möglichkeit; eine neue Beobachtung dieses Effekts liegt nicht vor.

**Wie der Taster entprellt wird.** Mechanische Kontakte können beim Betätigen mehrfach kurz öffnen und schließen. Diese schnellen Wechsel heißen Prellen. Der Code trennt deshalb den zuletzt gelesenen Rohzustand vom bereits bestätigten Zustand.

| Variable | Aufgabe |
| --- | --- |
| `roh_gedrueckt` | Zuletzt beim Abfragen erkannter Zustand; `true` entspricht D1 LOW |
| `roh_seit_ms` | Zeitpunkt der letzten beim Abfragen erkannten Rohzustandsänderung |
| `gedrueckt` | Bestätigter, entprellter Tasterzustand |
| `gedrueckt_seit_ms` | Zeitpunkt, an dem ein Tastendruck bestätigt wurde |
| `betaetigungen` | Anzahl bestätigter Übergänge nach „gedrückt“ |
| `rohflanken` | Anzahl registrierter ISR-Aufrufe auf D1-Pegelwechsel |
| `flanken_bisher` | Zählerstand bei der vorherigen bestätigten Tasteränderung |

Zuerst wird der elektrische Pegel in einen logischen Tasterzustand übersetzt:

```cpp
const bool roh = digitalRead(PIN_TASTER) == TASTER_GEDRUECKT;
```

Weicht `roh` vom gespeicherten Rohzustand ab, merkt sich der Code den neuen Zustand, setzt `roh_seit_ms` auf `jetzt` und beendet diesen Aufruf. Die LED wird dabei noch nicht verändert.

Beim folgenden Aufruf wird nur dann weitergearbeitet, wenn beide Bedingungen erfüllt sind:

$$
\text{roh}\ne\text{gedrueckt}
\qquad\text{und}\qquad
\text{jetzt}-\text{roh\_seit\_ms}\ge20\,\mathrm{ms}.
$$

Dann übernimmt `gedrueckt = roh` den neuen Zustand. Beim Drücken werden die Betätigungen erhöht, der Startzeitpunkt gespeichert und `led_setzen(true)` aufgerufen. Beim Loslassen folgt `led_setzen(false)` und die Ausgabe der Zeit zwischen den bestätigten Zustandswechseln.

Die 20 ms beziehen sich auf die beim Abfragen beobachteten Pegel. Die Schleife beobachtet den Eingang nicht lückenlos; kurze Zwischenwechsel können unbemerkt bleiben. Die ausgegebene Druckdauer bezieht sich auf die bestätigten Zustände und enthält die zeitlichen Eigenschaften dieser Auswertung.

Das folgende Beispiel illustriert die Logik; es ist kein neuer Messverlauf:

| Abfragezeit | D1 | Reaktion |
| --- | --- | --- |
| 100 ms | LOW nach zuvor HIGH | Neuen Rohzustand merken; Zeitmessung neu starten |
| 103 ms | HIGH | Rohzustand erneut ändern; Zeitmessung neu starten |
| 106 ms | LOW | Rohzustand erneut ändern; Zeitmessung neu starten |
| 125 ms | Weiterhin LOW | Erst 19 ms seit letzter erkannter Änderung; LED bleibt unverändert |
| 126 ms | Weiterhin LOW | 20 ms erreicht; Tastendruck bestätigen und LED-PWM einschalten |

**Warum zusätzlich Interrupts gezählt werden.** `taster_isr()` macht nur `++rohflanken`. Die Routine bleibt dadurch kurz. `IRAM_ATTR` kennzeichnet sie für die Ablage im internen Instruktions-RAM. `volatile` zeigt dem Compiler an, dass sich `rohflanken` außerhalb des normalen Programmablaufs verändern kann; es ersetzt allgemein keine Synchronisationslogik.

Bei einer bestätigten Tasteränderung wird die Differenz zum vorherigen Zählerstand ausgegeben. Mehrere registrierte Flanken können Prellen sichtbar machen. Der Zähler erfasst jedoch registrierte Interrupts, nicht nachweislich jeden physikalischen Kontaktwechsel. Die Ausgabe „1 = sauber“ ist deshalb als Diagnosehinweis zu lesen.

Die ISR ist bereits während des Wartens auf USB und während des Startblinkens aktiv. Die eigentliche Entprellung beginnt erst in `loop()`. Die erste ausgegebene Flankendifferenz kann daher Ereignisse aus der Startphase enthalten.

**Was die Pegelprobe tatsächlich prüft.** `pegel_pruefen()` liest den digitalen D0-Pegel in einem Zeitfenster, das aus 20 Perioden der Sollfrequenz berechnet wird:

$$
t_\mathrm{Fenster}=20\cdot\frac{1}{1000\,\mathrm{Hz}}=20\,\mathrm{ms}.
$$

Aus der Zahl der LOW-Proben und der Gesamtzahl der Proben berechnet sie:

$$
a_\mathrm{LOW}=100\cdot\frac{n_\mathrm{LOW}}{n_\mathrm{gesamt}}\,\%.
$$

Bei „aus“ ist der Sollwert 0 %, bei „an“ 50 %. `ok` erscheint, wenn der gemessene Probenanteil höchstens fünf Prozentpunkte davon abweicht. Bei eingeschalteter LED ist damit beispielsweise der Bereich von 45 % bis 55 % gemeint.

Die Schleife ermittelt eine digitale Abtaststatistik. Gleichmäßig über die PWM-Periode verteilte Proben werden durch den Code nicht garantiert. Eine Abweichung weist deshalb nicht eindeutig einen Kurzschluss nach. Die Prüfung bestimmt auch keine analoge Spannung, keinen LED-Strom, keine optische Helligkeit und nicht unabhängig die PWM-Frequenz. Die früheren Fluke-DC-Messungen betreffen den zeitlichen Spannungsmittelwert; diese Programmfunktion zählt HIGH- und LOW-Ergebnisse digitaler Abfragen.

**Was die seriellen Befehle bewirken.** In jedem Schleifendurchlauf wird höchstens ein verfügbares Zeichen verarbeitet.

| Zeichen | Wirkung | Zusammenhang mit dem Taster |
| --- | --- | --- |
| `s` | Chipdaten, gespeicherten Pull-up-Befund, PWM-Konfiguration, neue Pegelprobe und Zähler ausgeben | Verändert den LED-Sollzustand nicht; die Pegelprobe beansprucht ungefähr 20 ms zuzüglich Ausgabezeit |
| `l` | `led_setzen(!led_soll)` schaltet den LED-Sollzustand um | Kann den durch den Taster gesetzten Zustand überschreiben |
| `b` | Dreimal blinken und danach den vorherigen LED-Sollzustand wiederherstellen | Pausiert die Tasterauswertung für mindestens die angeforderten 1,2 s |
| `h` oder `?` | Hilfe ausgeben | Keine LED-Änderung |
| Zeilenumbruch, Wagenrücklauf, Leerzeichen | Ignorieren | Keine Zustandsänderung |
| Anderes Zeichen | Meldung „unbekannt“ | Keine LED-Änderung |

Der Pull-up wird durch `s` nicht erneut elektrisch geprüft. `s` gibt den bei `setup()` gespeicherten Befund aus; für eine neue Gegenprobe ist ein erneuter Programmstart erforderlich.

Der Taster setzt die LED nur bei einer neuen bestätigten Tasterflanke. Ein `l`-Befehl wird deshalb nicht schon beim nächsten Schleifendurchlauf vom gleichbleibenden Tasterzustand überschrieben. Außerdem läuft `befehl_ausfuehren()` nach `taster_auswerten()`: Treffen ein bestätigter Tastendruck und ein `l` im selben Durchlauf zusammen, wirkt der serielle LED-Befehl zuletzt.

**Wartezeiten und ihre Wirkung.** `loop()` besteht aus drei Anweisungen:

```cpp
taster_auswerten(millis());
befehl_ausfuehren();
delay(1);
```

Die 1 ms sind die angeforderte Pause am Schleifenende. Sie legen keine feste Schleifenfrequenz von 1 kHz fest, weil Funktionslaufzeiten und blockierende Diagnose- oder Blinkvorgänge hinzukommen. Die LEDC-PWM läuft während dieser Pausen weiter. Die ISR kann weiterhin registrierte Flanken zählen, obwohl die Hauptschleife den Taster gerade nicht auswertet. Ein kurzer vollständiger Tastendruck während eines Blinktests kann deshalb als Rohflanken auftauchen, ohne als eigene entprellte Betätigung verarbeitet zu werden.

**Zuordnung aller Funktionen.**

| Funktion | Verantwortung |
| --- | --- |
| `setup()` | Einrichtung, Gegenprobe, Interrupt-Anmeldung und Startdiagnose in fester Reihenfolge |
| `loop()` | Wiederholte Tasterauswertung und Befehlsverarbeitung |
| `pwm_starten()` | LEDC konfigurieren, D0 zuordnen, Zurücklesen ermöglichen, LED ausschalten |
| `tastgrad()` | Leuchtzeitanteil in HIGH-Zählschritte übersetzen und den oberen Endwert behandeln |
| `led_setzen()` | LED-Sollzustand speichern und Tastgrad schreiben |
| `blinken()` | LED zeitweise umschalten und vorherigen Sollzustand wiederherstellen |
| `taster_isr()` | Rohflankenzähler erhöhen |
| `taster_auswerten()` | Beobachtete Tasterzustände entprellen und bestätigte Änderungen verarbeiten |
| `pullup_pruefen()` | Einmalige elektrische Gegenprobe gegen einen internen Pull-down |
| `pullup_ausgeben()` | Gespeichertes Ergebnis dieser Gegenprobe ausgeben |
| `pegel_pruefen()` | Digitalen LOW-Probenanteil an D0 und aktuellen D1-Pegel ausgeben |
| `pwm_ausgeben()` | PWM-Konfiguration und Rückgabefrequenz von `ledcSetup()` ausgeben |
| `chip_ausgeben()` | Chip, Flash-ID-basierte Größe, PSRAM-Heap, MAC und Softwareversionen melden |
| `status_ausgeben()` | Diagnosefunktionen und Zählerausgaben bündeln |
| `befehl_ausfuehren()` | Ein empfangenes Zeichen auswerten |
| `hilfe_ausgeben()` | Befehlsübersicht ausgeben |
| `zeitstempel()` | Aktuelle Laufzeit in Sekunden formatieren |

`pwm_ausgeben()` meldet einen Fehler, wenn `ledcSetup()` null geliefert hat. Der vorliegende Code enthält an dieser Stelle keine Abschaltung des restlichen Programmablaufs.

**C++-Bausteine im Quelltext.** `constexpr` bezeichnet hier Werte, die bereits zur Übersetzungszeit feststehen. `uint8_t` und `uint32_t` sind vorzeichenlose Ganzzahlen mit fester Breite. `static` begrenzt bei diesen globalen Funktionen und Variablen die Sichtbarkeit auf die Quelldatei; die Zustandsvariablen bleiben zwischen Aufrufen erhalten. Der Ausdruck `bedingung ? wert_a : wert_b` wählt abhängig von einer Bedingung einen von zwei Werten. `PRIu32` aus `<cinttypes>` stellt das passende `printf`-Format für `uint32_t` bereit. `std::fabs()` aus `<cmath>` berechnet den Absolutbetrag der Abweichung beim Pegelvergleich. `millis()` liefert die Zeitbasis für Entprellung und Druckdauer; `micros()` wird für das kurze Abtastfenster verwendet.

Die Konstante `MB = 1024 * 1024` nutzt eine binäre Größenbasis. Obwohl die serielle Ausgabe „MB“ schreibt, entsprechen die so berechneten Größen der MiB-Basis. Die Flash-Angabe wird laut Code aus der Chip-ID gewonnen; die PSRAM-Angabe bezieht sich auf den bereitgestellten Heap.

**Versionsbezug.** Die Datei verwendet die Arduino-ESP32-2.x-Schnittstelle mit `ledcSetup()`, `ledcAttachPin()` und einem Kanalargument bei `ledcWrite()`. Espressif dokumentiert für den Wechsel auf 3.0 die Entfernung der ersten beiden Funktionen und den Wechsel vom Kanal- zum Pinargument. Eine Verwendung mit einem anderen Hauptversionsstand erfordert daher eine passende Portierung. Die mitgelieferte README nennt Arduino-Kern 2.0.17. [Espressif: Migration von Arduino-ESP32 2.x auf 3.0](https://docs.espressif.com/projects/arduino-esp32/en/latest/migration_guides/2.x_to_3.0.html#ledc).

Quellenbasis: `main(3).cpp` für Programmablauf und Berechnungen; die zuvor bereitgestellte `README(4).md` für den genannten Kernstand und dessen beschriebenen PWM-Endwert. Der Versionshinweis ist zusätzlich mit der offiziellen Espressif-Migrationsdokumentation abgeglichen. Die Bibliotheksimplementierung des Endwert-Sonderfalls ist nicht Bestandteil der beigefügten C++-Datei.
