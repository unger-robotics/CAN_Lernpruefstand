---
title: "Seeed Studio XIAO ESP32-S3 Plus"
subtitle: "Unterschiede zum Standardboard und Folgen für Sensoren, PWM und CAN-Prüfstand"
date: "2026-09-13"
---

# Seeed Studio XIAO ESP32-S3 Plus – auf Deutsch erklärt

**Leitfrage: Was bietet die Plus-Version gegenüber dem normalen XIAO ESP32-S3, und was bedeutet das für Sensoren, PWM und den CAN-Prüfstand?**

Der **XIAO ESP32-S3 Plus ist vor allem eine Anschluss- und Speichererweiterung**: Er verwendet weiterhin einen ESP32-S3, führt aber neun zusätzliche GPIO-Signale heraus und besitzt **16 MB Flash-Speicher**. Das „Plus“ bedeutet deshalb nicht automatisch mehr Rechenleistung. ([Seeed Studio][1])

Die Erklärung stützt sich auf die verlinkte Seeed-Seite, die Plus-Pinbelegung, den Plus-Schaltplan und die offiziellen Espressif-Unterlagen. Das ist hier wichtig: Einige Angaben der gemeinsamen Dokumentation für **Standard, Sense und Plus** sind nicht konsistent.

## 1. Was steckt auf dem Board?

Ein **Mikrocontroller** verbindet Prozessor, Speicher und Schnittstellen in einem Baustein. Das XIAO-Board ergänzt ihn unter anderem um USB-Anschluss, Spannungsversorgung und herausgeführte Anschlüsse.

| Eigenschaft                  | XIAO ESP32-S3 Plus                                        | Bedeutung                                 |
|------------------------------|-----------------------------------------------------------|-------------------------------------------|
| Prozessor                    | ESP32-S3R8, zwei 32-Bit-Xtensa-LX7-Kerne, bis **240 MHz** | Ausführen der Firmware                    |
| Flash                        | **16 MB**                                                 | Dauerhafter Programm- und Datenspeicher   |
| PSRAM                        | **8 MB**                                                  | Zusätzlicher Arbeitsspeicher              |
| Funk                         | **2,4-GHz-WLAN**, Bluetooth Low Energy 5.0                | Drahtlose Kommunikation                   |
| Abmessungen                  | **21 × 17,8 mm**                                          | Sehr kompakte Bauform                     |
| Seitliche Standardanschlüsse | **D0 bis D10**                                            | Elf GPIO-Signale                          |
| Zusätzliche Plus-Anschlüsse  | **D11 bis D19**                                           | Neun weitere GPIO-Signale über Lötflächen |

Die technischen Grunddaten stammen von Seeed; die zusätzlichen Pinbezeichnungen sind außerdem in der offiziellen Arduino-Boarddefinition hinterlegt. ([Seeed Studio Wiki][2])

### Flash und PSRAM erfüllen unterschiedliche Aufgaben

**Flash** speichert beispielsweise Firmware und dauerhaft abgelegte Konfigurationen. Die tatsächlich verfügbare Größe für das Programm hängt vom **Partitionsschema** ab – also davon, wie der Flash in Bereiche für Programm, Dateisystem und gegebenenfalls weitere Firmware-Images aufgeteilt wird. **16 MB Flash bedeuten nicht automatisch 16 MB Platz für ein einzelnes Programm.** ([Espressif Systems][3])

**PSRAM – Pseudo-Static Random Access Memory – erweitert den Arbeitsspeicher.** Er eignet sich beispielsweise für größere Datenpuffer. Er ist jedoch nicht in jeder Hinsicht mit dem internen RAM gleichzusetzen; Espressif dokumentiert Einschränkungen und unterschiedliche Möglichkeiten der Speicherzuweisung. ([Espressif Systems][4])

Für einen CAN-Datenlogger wäre die gedankliche Trennung: Ein Empfangspuffer hält Daten zunächst im Arbeitsspeicher; eine dauerhafte Aufzeichnung benötigt anschließend einen geeigneten nichtflüchtigen Speicher.

### Plus ist nicht Sense

Die **Sense-Version** ergänzt Kamera, Mikrofon und SD-Karten-Unterstützung. Die **Plus-Version** bringt diese Sensorik nicht automatisch mit.

Besonders wichtig: Laut Seeed ist der **B2B-Steckverbinder**, also der Board-to-Board-Anschluss, beim Plus **nicht mit der aufsteckbaren Sense-Kameraplatine kompatibel**. Ein ähnlich aussehender Anschluss ist deshalb kein ausreichender Kompatibilitätsnachweis. ([Seeed Studio Wiki][2])

## 2. Der entscheidende Unterschied: die zusätzlichen Pins

### D-Bezeichnung und GPIO-Nummer sind nicht dasselbe

Ein **GPIO – General Purpose Input/Output – ist ein programmierbarer Ein- oder Ausgang**.

Beim XIAO existieren zwei Bezeichnungsebenen:

* **D3** bezeichnet einen Anschluss des Boards.
* **GPIO4** bezeichnet das zugehörige Signal am ESP32-S3.

In der Arduino-Definition gilt daher `D3 = 4`. `digitalWrite(D3, HIGH)` spricht GPIO4 an; `digitalWrite(3, HIGH)` dagegen GPIO3. Diese Unterscheidung verhindert typische Verdrahtungs- und Softwarefehler.

### Die elf bekannten Anschlüsse D0 bis D10

Die seitliche Belegung bleibt bei der Plus-Version vertraut:

| XIAO-Pin | ESP32-S3-Signal | Übliche Verwendung                        |
|----------|----------------:|-------------------------------------------|
| D0       |           GPIO1 | Digital oder Analogeingang                |
| D1       |           GPIO2 | Digital oder Analogeingang                |
| D2       |           GPIO3 | Digital oder Analogeingang; Strapping-Pin |
| D3       |           GPIO4 | Digital oder Analogeingang                |
| D4       |           GPIO5 | I²C: SDA; auch analog nutzbar             |
| D5       |           GPIO6 | I²C: SCL; auch analog nutzbar             |
| D6       |          GPIO43 | UART: TX                                  |
| D7       |          GPIO44 | UART: RX                                  |
| D8       |           GPIO7 | SPI: SCK; auch analog nutzbar             |
| D9       |           GPIO8 | SPI: MISO; auch analog nutzbar            |
| D10      |           GPIO9 | SPI: MOSI; auch analog nutzbar            |

Grundlage sind die offizielle Front-Pinbelegung und die Arduino-Pinzuordnung.

**I²C** verbindet beispielsweise Sensoren über Datenleitung SDA und Taktleitung SCL. **UART** verwendet Sende- und Empfangsleitung TX/RX. **SPI** verwendet einen Takt und getrennte Datenleitungen; ein zusätzliches Auswahl-Signal bestimmt üblicherweise den angesprochenen Baustein. Diese Funktionen nutzen dieselben GPIOs – sie sind keine zusätzlichen Anschlüsse neben den Tabellenzeilen. ([Seeed Studio Wiki][5])

### Die neun zusätzlichen Plus-Anschlüsse

| XIAO-Pin | ESP32-S3-Signal | Mögliche beziehungsweise vorgesehene Verwendung |
|----------|----------------:|-------------------------------------------------|
| D11      |          GPIO38 | Digital; I²S-Audiodaten                         |
| D12      |          GPIO39 | Digital; I²S-Takt; JTAG                         |
| D13      |          GPIO40 | Digital; I²S-Wortauswahl; JTAG                  |
| D14      |          GPIO41 | Digital; zweiter UART-RX; JTAG                  |
| D15      |          GPIO42 | Digital; zweiter UART-TX; JTAG                  |
| D16      |          GPIO10 | Digital; ADC1                                   |
| D17      |          GPIO13 | Digital; zweiter SPI-Takt; ADC2                 |
| D18      |          GPIO12 | Digital; zweiter SPI-MISO; ADC2                 |
| D19      |          GPIO11 | Digital; zweiter SPI-MOSI; ADC2                 |

**I²S** ist eine Schnittstelle für digitale Audiosignale. **JTAG** dient unter anderem der Fehlersuche im laufenden Programm. Die Tabelle zeigt mögliche Belegungen, nicht gleichzeitig zusätzlich verfügbare Funktionen.

**Achtung beim Übertragen von Beispielen:** Die Bezeichnungen D11 und D12 sind zwischen Plus und Standard/Sense nicht gleich zugeordnet. Beim Plus gilt **D11 = GPIO38 und D12 = GPIO39**. ([Seeed Studio Wiki][5])

### Warum stehen in der Dokumentation sowohl 18 als auch 20 GPIOs?

Die Übersichtstabelle nennt **18 GPIOs**. Die Plus-Pinliste und die Arduino-Definition führen dagegen **D0 bis D19** auf – also **20 unterschiedliche GPIO-Signale**. Für die konkrete Anschlussplanung ist diese vollständige Zuordnung maßgeblich. ([Seeed Studio Wiki][2])

Der mechanische Haken: Die zusätzlichen Signale sind für **SMD-Verbindungen**, also das Auflöten auf eine Trägerplatine, vorgesehen. Zwei gewöhnliche seitliche Stiftleisten machen diese neun zusätzlichen Lötflächen nicht automatisch auf dem Steckbrett zugänglich. ([Seeed Studio][1])

**Praktische Konsequenz:** Ohne passende Herausführung der zusätzlichen Pads bleibt der unmittelbare Steckbrettnutzen weitgehend bei den bekannten D0–D10.

## 3. Analogmessung und PWM: Was ist tatsächlich möglich?

### Analogeingänge: Nicht jeder GPIO kann Spannung messen

Ein **ADC – Analog-Digital-Wandler – wandelt eine Eingangsspannung in einen Zahlenwert um**.

Aus der Plus-Pinbelegung und der ADC-Zuordnung des ESP32-S3 ergeben sich **13 herausgeführte ADC-fähige GPIOs**:

| ADC-Einheit | Herausgeführte GPIOs | Zugehörige XIAO-Anschlüsse |
|-------------|----------------------|----------------------------|
| ADC1        | GPIO1 bis GPIO10     | D0–D5, D8–D10 und D16      |
| ADC2        | GPIO11 bis GPIO13    | D19, D18 und D17           |

**GPIO38 bis GPIO42 besitzen keine ADC-Funktion.** Die vereinzelten ADC-Einträge für solche Pins in der Seeed-Tabelle dürfen deshalb nicht als Anschlussfreigabe übernommen werden. Entscheidend ist die Analogfunktionstabelle des ESP32-S3-Datenblatts.

Außerdem verwendet WLAN ebenfalls ADC2-Ressourcen. Espressif beschreibt dafür eine Koordination im Treiber. Für ein Messprojekt mit gleichzeitigem WLAN sind ADC1-Pins deshalb eine naheliegende erste Wahl; ADC2 erfordert zusätzliche Beachtung der Betriebsart und Treiberbedingungen. Der Spannungsmessbereich hängt zudem von der ADC-Einstellung ab, und genaue Spannungswerte erfordern Kalibrierung. ([Espressif Systems][6])

### PWM: Viele mögliche Pins, aber begrenzte Hardwarekanäle

**PWM – Pulsweitenmodulation – verändert das Verhältnis zwischen Einschalt- und Ausschaltzeit eines digitalen Signals.** Damit lässt sich beispielsweise eine LED dimmen.

Der ESP32-S3 besitzt für die **LEDC-PWM-Einheit acht Kanäle und vier Timer**. Ein Timer legt unter anderem den zeitlichen Takt fest. Deshalb bedeuten 20 herausgeführte GPIOs **nicht 20 unabhängige LEDC-PWM-Kanäle**; auch unterschiedliche Frequenzen sind durch die Timer begrenzt. ([Espressif Systems][7])

Für die vorhandene einzelne PWM-LED ist die Zahl der Hardwarekanäle somit kein Grund, von Standard auf Plus zu wechseln.

## 4. Versorgung: 5 V am Board sind nicht 5 V am GPIO

### USB, 3V3 und Akku sind verschiedene Anschlüsse

Der Plus-Schaltplan zeigt den USB-Versorgungspfad, den geregelten **3,3-V-Ausgang** und einen getrennten Akkuanschluss mit Ladeschaltung. **5V/VBUS und 3V3 dürfen nicht gleichgesetzt werden.** Ebenso sind Versorgungsanschlüsse keine GPIOs.

**Die GPIO-Signale arbeiten mit 3,3-V-Logik. 5-V-Signale oder Kfz-Bordnetzspannung dürfen nicht direkt an diese Pins.** Auch ein GPIO-Ausgang ist keine Versorgung für Motoren oder Relais; dafür ist eine geeignete Treiberstufe erforderlich.

Beim gleichzeitigen Anschluss von USB und einer externen Versorgung am 5-V-Anschluss muss eine unerwünschte Rückspeisung verhindert werden. Die vorhandenen Strompfade sind dafür anhand des Board-Schaltplans zu prüfen. Im reinen Akkubetrieb erzeugt das Board außerdem **keine automatisch verfügbare 5-V-Versorgung am VBUS-Pin**.

Das ist für einen externen CAN-Baustein wichtig: Ein laufender XIAO bedeutet nicht automatisch, dass ein angeschlossenes 5-V-Modul ebenfalls korrekt versorgt wird.

### Die Bezeichnung `ADC_BAT` ist noch keine fertige Akkumessung

Die Softwaredefinition bezeichnet GPIO10 auch als `ADC_BAT`. Im verlinkten Plus-Schaltplan ist jedoch **kein integrierter Spannungsteiler zwischen Akku und diesem Eingang eingezeichnet**. Der Name allein belegt daher keine automatisch nutzbare Akkuspannungsmessung. Für eine externe Messschaltung müssen Spannungsteilung und zulässiger ADC-Eingangsbereich berücksichtigt werden.

### Stromaufnahme: Betriebszustand und Variante beachten

Für den Plus nennt die aktuelle Tabelle im **Deep-Sleep typisch 33,51 µA bei 3,8 V**. Die ebenfalls genannte Zahl von **14 µA** gehört zur Standardvariante. Solche Herstellerwerte sind keine garantierte Stromaufnahme eines vollständigen Aufbaus mit LEDs, Sensoren und CAN-Modul. ([Seeed Studio Wiki][2])

## 5. Programmierung mit der Arduino IDE

### Das richtige Board auswählen

Die Seeed-Seite enthält beim Plus noch einen Hinweis auf eine zukünftige Veröffentlichung. In der geprüften offiziellen **Arduino-ESP32-Version 3.3.11** existiert bereits der Eintrag:

```text
XIAO_ESP32S3_PLUS
```

Für die Plus-Version sollte dieser Eintrag verwendet werden, nicht lediglich die Standardvariante.

Nach Installation des ESP32-Pakets von Espressif sind insbesondere diese Einstellungen zu prüfen:

| Einstellung      | Passender Wert beziehungsweise Prüfpunkte              |
|------------------|--------------------------------------------------------|
| Board            | `XIAO_ESP32S3_PLUS`                                    |
| Flash Size       | `16MB (128Mb)`                                         |
| PSRAM            | `OPI PSRAM`, damit der zusätzliche RAM genutzt wird    |
| USB CDC On Boot  | `Enabled` für serielle Ausgaben über USB               |
| CPU Frequency    | Für den ersten Test beispielsweise `240MHz`            |
| Partition Scheme | Passend zur gewünschten Aufteilung des Flash-Speichers |

Diese Optionen sind in der offiziellen Plus-Boarddefinition enthalten. **OPI** bezeichnet die acht Datenleitungen umfassende Speicheranbindung des PSRAM.

**CDC** ist hier die USB-Gerätefunktion für eine serielle Kommunikationsschnittstelle. Das Partitionsschema bestimmt dagegen, wie viel Flash tatsächlich dem Programm und einem Dateisystem zugeordnet wird; es verändert nicht die physisch verbaute Speichergröße. ([Espressif Systems][3])

### BOOT und RESET unterscheiden

**RESET** startet das Programm neu. Der **BOOT-Taster** beeinflusst beim Neustart den Startmodus. Für den Upload-Modus lässt sich BOOT gedrückt halten, während das Board per USB verbunden beziehungsweise zurückgesetzt wird. Anschließend BOOT loslassen und den Upload starten. ([Seeed Studio Wiki][2])

Ein weiterer Sonderfall ist **D2/GPIO3**: Dieser Strapping-Pin wird beim Reset für eine Startkonfiguration ausgewertet, konkret für die JTAG-Signalquelle. Eine externe Beschaltung muss diesen Zustand berücksichtigen; GPIO3 ist deshalb nicht pauschal unbenutzbar.

### Ein erster Funktionstest: LED und Speichergrößen

Die eingebaute Benutzer-LED liegt an **GPIO21** und ist **aktiv LOW**: LOW schaltet sie ein, HIGH aus. Die Ladeanzeige ist eine andere LED und wird von der Ladeschaltung angesteuert.

Dieses Beispiel lässt die Benutzer-LED blinken und gibt die erkannten Speichergrößen aus. Die verwendeten Abfragefunktionen gehören zur offiziellen Arduino-ESP32-API.

```cpp
#include <Arduino.h>

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, HIGH);  // Benutzer-LED aus

  Serial.begin(115200);

  // Höchstens 3 Sekunden auf den seriellen Monitor warten.
  const uint32_t start = millis();
  while (!Serial && (millis() - start < 3000U)) {
    delay(10);
  }

  Serial.printf("CPU:   %u MHz\n",
                static_cast<unsigned>(ESP.getCpuFreqMHz()));

  Serial.printf("Flash: %u Byte\n",
                static_cast<unsigned>(ESP.getFlashChipSize()));

  Serial.printf("PSRAM: %u Byte\n",
                static_cast<unsigned>(ESP.getPsramSize()));
}

void loop() {
  digitalWrite(LED_BUILTIN, LOW);   // LED ein
  delay(500);

  digitalWrite(LED_BUILTIN, HIGH);  // LED aus
  delay(500);
}
```

Bei passender Konfiguration sind als Sollwerte **240 MHz**, **16 777 216 Byte Flash** und **8 388 608 Byte PSRAM** zu erwarten. Meldet PSRAM `0`, sind zunächst dessen Aktivierung und Initialisierung zu prüfen. Die Größenabfrage ist allerdings **kein vollständiger Speichertest**.

Aus dem Beispiel selbst folgt: Die LED ist jeweils ungefähr **500 ms ein und 500 ms aus**. Für einen späteren CAN-Empfangstest sollte diese blockierende Blinkschleife nicht unverändert als Ablaufsteuerung übernommen werden.

## 6. Was bedeutet Plus für den vorhandenen CAN-Prüfstand?

### Der ESP32-S3 besitzt weiterhin keinen internen CAN-FD-Controller

Der ESP32-S3 enthält einen **TWAI-Controller**. Das ist Espressifs Bezeichnung für seine mit **Classical CAN** kompatible Schnittstelle. Sie benötigt einen externen **Transceiver**, also den elektrischen Bustreiber, und unterstützt **keine CAN-FD-Frames**. Die Plus-Platine ändert diese Chip-Eigenschaft nicht. ([Espressif Systems][8])

Mit dem externen **MCP2518FD** bleibt die Aufgabenteilung:

**XIAO-Firmware → SPI → MCP2518FD-CAN-Controller → CAN-Transceiver → CAN_H/CAN_L.**

Das Soldered-Modul unterstützt über den MCP2518FD sowohl Classical CAN als auch CAN FD. Die CAN-FD-Fähigkeit stammt dabei aus dem externen Controller, nicht aus dem „Plus“ des XIAO. ([Soldered Documentation][9])

### Die bisherige Signalbelegung passt weiterhin

Für die bisher verwendete Belegung mit LED an D0 und Taster an D1 ergibt sich:

| Aufgabe                          | XIAO-Anschluss | GPIO |
|----------------------------------|----------------|-----:|
| Externe PWM-LED                  | D0             |    1 |
| Taster                           | D1             |    2 |
| MCP2518FD-Interrupt              | D2             |    3 |
| MCP2518FD-Chip-Select `nCS`      | D3             |    4 |
| SPI-Takt `SCK`                   | D8             |    7 |
| SPI-Daten vom Modul `SDO → MISO` | D9             |    8 |
| SPI-Daten zum Modul `MOSI → SDI` | D10            |    9 |

Die Plus-Zuordnung dieser Anschlüsse entspricht der bisherigen Zuordnung. Soldered beschreibt `nCS`, `SDI`, `SDO`, `SCK` und `INT` mit den entsprechenden Funktionen.

### Wie viele Signale bleiben frei?

**Annahme:** Ein MCP2518FD verwendet drei SPI-Signale, einen Chip-Select und einen Interrupt. Hinzu kommen jeweils ein GPIO für LED und Taster. Weitere Funktionen belegen keine Pins.

Damit sind:

$$
N_{\text{belegt}}
=
3_{\text{SPI}}
+
1_{\text{CS}}
+
1_{\text{INT}}
+
1_{\text{LED}}
+
1_{\text{Taster}}
=
7
$$

Von den elf seitlichen GPIOs bleiben:

$$
11-7=\boxed{4}
$$

Das sind **D4, D5, D6 und D7**.

Beim Plus kommen die neun zusätzlichen Lötflächen hinzu. Sind sie zugänglich und nicht anderweitig belegt, bleiben insgesamt:

$$
20-7=\boxed{13}
$$

Die Differenz beträgt also genau **neun zusätzliche freie GPIOs**. Versorgungsanschlüsse wie 5V, 3V3 und GND gehen nicht in diese Rechnung ein.

## Einordnung für den Lernaufbau

**Für den bisherigen Aufbau aus MCP2518FD, einer PWM-LED und einem Taster ist die Plus-Version nicht erforderlich:** Die gezeigte Belegung lässt bereits vier seitliche GPIOs frei.

Der Plus bietet einen konkreten Vorteil, sobald zusätzliche Ein- und Ausgänge benötigt werden **und die rückseitigen beziehungsweise zusätzlichen Lötflächen tatsächlich herausgeführt werden**. Der größere Flash kann außerdem eine umfangreichere Programm- oder Dateisystemaufteilung ermöglichen. Daraus folgt jedoch weder automatisch mehr Rechenleistung noch ein zusätzlicher interner CAN-FD-Controller. ([Seeed Studio][1])

**Merksatz: Der XIAO ESP32-S3 Plus erweitert vor allem die Anschlussmöglichkeiten und den Flash-Speicher. Entscheidend bleiben die tatsächliche GPIO-Zuordnung, die gemeinsam genutzten Hardwarefunktionen und eine passende elektrische Beschaltung.**

[1]: https://www.seeedstudio.com/Seeed-Studio-XIAO-ESP32S3-Plus-p-6361.html "Seeed Studio XIAO ESP32-S3 Plus"
[2]: https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/ "Getting Started with Seeed Studio XIAO ESP32-S3 Series | Seeed Studio Wiki"
[3]: https://docs.espressif.com/projects/arduino-esp32/en/latest/guides/tools_menu.html "Arduino IDE Tools Menu - - — Arduino ESP32 latest documentation"
[4]: https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/external-ram.html "Support for External RAM - ESP32-S3 - — ESP-IDF Programming Guide v6.1 documentation"
[5]: https://wiki.seeedstudio.com/xiao_esp32s3_pin_multiplexing/ "Pin Multiplexing with Seeed Studio XIAO ESP32-S3 (Sense) | Seeed Studio Wiki"
[6]: https://docs.espressif.com/projects/esp-idf/en/v5.5.1/esp32s3/api-reference/peripherals/adc_oneshot.html "Analog to Digital Converter (ADC) Oneshot Mode Driver - ESP32-S3 - — ESP-IDF Programming Guide v5.5.1 documentation"
[7]: https://docs.espressif.com/projects/arduino-esp32/en/latest/api/ledc.html "LED Control (LEDC) - - — Arduino ESP32 latest documentation"
[8]: https://docs.espressif.com/projects/esp-idf/en/v5.4/esp32s3/api-reference/peripherals/twai.html "Two-Wire Automotive Interface (TWAI) - ESP32-S3 - — ESP-IDF Programming Guide v5.4 documentation"
[9]: https://docs.soldered.com/mcp2518/overview "CAN Transciever MCP2518 - Overview | Soldered Documentation"
