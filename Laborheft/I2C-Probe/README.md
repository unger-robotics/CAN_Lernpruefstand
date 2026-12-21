# Einzelversuch mit dem XIAO ESP32-S3

> Nur am USB-versorgten Tischaufbau messen. Akku, Ladegerät, Fahrzeug, Motor und externe Versorgung bleiben getrennt. Leitungen und Jumper nur spannungsfrei umstecken.

V10 und V11 sind wahlweise mit dem INA226 oder dem ADS1115 möglich. V12 benötigt den INA226 oder lässt sich rechnerisch lösen. Die Zusatzplatinen aus E01 sind Entwürfe. Im A/B-Programm gibt es keinen passenden I²C-Lesebefehl.

| Variante | SDA · Daten | SCL · Takt | 7-Bit-Adresse |
| --- | --- | --- | --- |
| BMS · INA226 | D0 / GPIO1 · J5/1 | D1 / GPIO2 · J5/2 | 0x40 · A1/A0 an GND |
| Sensor · ADS1115 | D4 / GPIO5 · J5/3 | D5 / GPIO6 · J5/4 | 0x48 · ADDR an GND |

**Eigener Prüfaufbau**

Nur einen freien XIAO ESP32-S3 und ein für 3,3 V geeignetes Einzelmodul verwenden. A und B unverändert lassen. Alternativ einen getrennten V0.2-Knoten ohne CAN-Modul nutzen. USB vor dem Stecken entfernen. JP2, JP3 und JP4 offen, J6 frei.

**Versorgung und Pull-ups**

J5/9 ist GND, J5/10 ist 3,3 V. SDA und SCL benötigen je einen wirksamen Pull-up nach 3,3 V. Bestückung prüfen, beispielsweise je 4,7 kΩ, falls noch keine vorhanden sind. Keine Pull-ups nach 5 V. Messleitungen kurz halten. Unbenutzte Analogeingänge gemäß Modulplan behandeln.

**Leitungen nicht vertauschen**

Am BMS sind J5/3 und /4 für UART reserviert. Auf V0.2 liegen R3/R4 bzw. R5/R6 mit je 330 Ω im Signalweg. Ein direkter Steckbrettanschluss ohne diese Widerstände ist ein anderer Messaufbau. Masse zuerst an TP1 bzw. XIAO-GND anschließen.

### Separates PlatformIO-Projekt

Der Zusatzcode ist ein separater Versuch. Die Ablauflogik wurde auf dem Rechner mit simulierten Schnittstellen getestet. Eine Übersetzung für den ESP32-S3 und ein Hardwaretest stehen aus.

Im entpackten Ordner I2C-Probe mit PlatformIO ausführen. Für den ADS1115 in beiden Aufrufen sensor_ads1115 einsetzen. XYZ durch den tatsächlichen Port ersetzen. Der Upload überschreibt die Firmware des gewählten Ziels. Nur auf einem dafür vorgesehenen freien XIAO ausführen.

```bash
pio device list
pio run -e bms_ina226
pio run -e bms_ina226 -t upload --upload-port /dev/cu.usbmodemXYZ
pio device monitor -p /dev/cu.usbmodemXYZ -b 115200
```

| Taste | Wirkung im separaten I²C-Programm |
| --- | --- |
| h | Baustein, GPIO-Nummern und Adresse anzeigen |
| 1 oder 4 | Solltakt auf 100 bzw. 400 kHz setzen, noch kein Zugriff |
| i | Einmal Registerzeiger setzen und zwei Byte lesen |
| v | Nur beim INA226 die Busspannung aus Register 0x02 lesen |

Die Taste i erzeugt genau eine kombinierte Transaktion. Der XIAO sendet die Schreibadresse und den Registerzeiger. Nach einem erneuten START sendet er die Leseadresse und liest zwei Bytes. Er bestätigt das erste mit ACK und beendet den Empfang nach dem zweiten mit NACK und STOP.

### Erwartete Antwort

INA226 mit A1/A0 an GND antwortet auf 0x40. Schreibbyte 0x80, Zeiger 0xFE, Lesebyte 0x81, Rückgabe 0x54 0x49. ADS1115 mit ADDR an GND nutzt 0x48. Auf 0x90 0x01 und 0x91 folgt nach Reset typischerweise 0x85 0x83.

Bei NACK schon nach der Adresse die Rolle, die Adressbrücken, die tatsächlichen Pins und Pull-ups prüfen. Das letzte NACK ist gewollt. Ein abweichendes ADS-Register kann eine frühere Konfiguration anzeigen.

### Leitungsprüfung

SCL zeigt bei 100 kHz etwa 10 µs Periodendauer, bei 400 kHz 2,5 µs. Die steigende Flanke kann durch Pull-up und Kapazität gerundet sein. Die 330 Ω in der Signalleitung können den örtlichen LOW-Pegel beeinflussen.

Nach NXP UM10204 beträgt die maximale Anstiegszeit von 30 % bis 70 % im Standard-Mode 1 000 ns und im Fast-Mode 300 ns. Beide Leitungen und die korrekte Antwort getrennt bewerten.

Die Messanleitung steht auf den Seiten 13–16 in [CAN-Laborheft.pdf](../docs/CAN-Laborheft.pdf).

### Quellen

[NXP · UM10204, Rev. 7.0, Kap. 3 und 6](https://www.nxp.com/docs/en/user-guide/UM10204.pdf)

[TI · INA226, Register 0xFE und 0x02](https://www.ti.com/lit/ds/symlink/ina226.pdf)

[TI · ADS1115, Adressauswahl und Register 0x01](https://www.ti.com/lit/ds/symlink/ads1115.pdf)

[Espressif · Arduino-ESP32 2.0.17, Wire.cpp](https://github.com/espressif/arduino-esp32/blob/2.0.17/libraries/Wire/src/Wire.cpp)

[J1 bis J6, TP1, Jumper und Widerstände](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/knoten/scripts/soll/verbindungen_soll.csv)

[J5/X11 und J5/X41 im Vier-Knoten-Entwurf](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/doku/schaltplan/Leitungsverzeichnis.csv#L36-L64)

[BMS-Entwurf U41 und Pull-ups](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/doku/schaltplan/gen_akku_bms_schaltplan.py#L411-L466)

[Sensorentwurf U42 und Pull-ups](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/doku/schaltplan/gen_sensor_schaltplan.py#L218-L250)

[Verfügbare PlatformIO-Umgebungen und Versionen](https://github.com/unger-robotics/CAN_Lernpruefstand/blob/99915b2e5e8250b8a20ea34ee9397cf2bd62e019/firmware/platformio.ini)
