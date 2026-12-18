# Hardware-Bericht XIAO ESP32S3 Plus

Ausgelesen am 13.09.2026 20:35 über `/dev/cu.usbmodem1201` mit dem Testprogramm (`pio run -e xiao_esp32s3_plus`, Gesamtbericht über Menütaste `a`). Dauer des Berichts: 22.4 s.

Werte stammen direkt aus dem ESP32-S3 (eFuse, Register, SDK) oder aus Messungen auf dem Board. Board-Angaben (Antenne, USB, Batteriemessung, Pinfunktionen) lt. Seeed-Wiki/Schaltplan.

Vor dem Test lief auf dem Board die Labor-Firmware aus `automatisiertes-fahren/Code/esp32s3` in der Umgebung `solo` (Stufe 1, ohne CAN). app0 im Backup ist byteweise identisch mit `.pio/build/solo/firmware.bin` (Bau 13.09.2026 10:12, ELF-SHA256 0865f45d…). Für dieses Labor sieht das Projekt eine rote LED an D0 und einen Taster an D1 vor, beide massegeschaltet (aktiv LOW). GPIO- und ADC-Werte hängen von der Beschaltung zum Zeitpunkt der Messung ab. Auffällig: Alle 13 Analog-Pins lagen am oberen Ende des Messbereichs (ADC1 3128 mV, ADC2 3117 mV, σ = 0), während offene Pins beim Standard-Board Zufallswerte zeigten. Die Firmware wurde vor dem Test vollständig gesichert (`backups/xiao_E072A1D863F8_flash_16MB_vor_testfirmware.bin`) und danach zurückgespielt.

## Board / Variante

| Größe | Wert |
|---|---|
| Erkannte Variante | XIAO ESP32S3 Plus |
| Erkennungsmethode | Flash-Größe (JEDEC) |
| Flash physisch | 16777216 B (16.00 MiB) |
| Build-Environment | xiao_esp32s3_plus |
| Antenne | extern, U.FL-Buchse |
| USB | nativ USB-Serial/JTAG (GPIO19/20), kein USB-UART-Chip |
| Batteriemessung | GPIO10 (ADC_BAT) – kein Teiler auf dem Board, extern nachrüsten |

**Pinbelegung**

| Pin | GPIO | Funktion |
|---|---|---|
| D0/A0 | 1 | ADC1_CH0, Touch T1 |
| D1/A1 | 2 | ADC1_CH1, Touch T2 |
| D2/A2 | 3 | ADC1_CH2, Touch T3, Strapping-Pin |
| D3/A3 | 4 | ADC1_CH3, Touch T4 |
| D4/A4 | 5 | SDA, ADC1_CH4, Touch T5 |
| D5/A5 | 6 | SCL, ADC1_CH5, Touch T6 |
| D6 | 43 | TX UART0 (Boot-Log des ROM) |
| D7 | 44 | RX UART0 |
| D8/A8 | 7 | SCK, ADC1_CH6, Touch T7 |
| D9/A9 | 8 | MISO, ADC1_CH7, Touch T8 |
| D10/A10 | 9 | MOSI, ADC1_CH8, Touch T9 |
| BOOT | 0 | Taste mit Pull-up, Strapping-Pin |
| LED | 21 | User-LED, aktiv LOW |
| D11 | 38 | I2S_SD |
| D12 | 39 | I2S_SCK |
| D13 | 40 | I2S_WS |
| D14 | 41 | RX1 |
| D15 | 42 | TX1 |
| D16 | 10 | ADC1_CH9, ADC_BAT (ohne Teiler auf dem Board) |
| D17 | 13 | SCK1, ADC2_CH2 |
| D18 | 12 | MISO1, ADC2_CH1 |
| D19 | 11 | MOSI1, ADC2_CH0 |

> Hinweis: Board-Angaben lt. Seeed-Wiki/Schaltplan; alle weiteren Abschnitte werden aus dem IC gelesen

> Hinweis: Nicht beschalten: GPIO19/20 (USB), GPIO26–32 (Flash/PSRAM), GPIO33–37 (Octal-PSRAM)

## Firmware / Build

| Größe | Wert |
|---|---|
| Projekt | arduino-lib-builder |
| Build-Zeitpunkt | Mar  5 2024 12:12:53 |
| Arduino-ESP32 Core | 2.0.17 |
| ESP-IDF | v4.4.7-dirty |
| FreeRTOS | V10.4.3 |
| Compiler | GCC 8.4.0 |
| ELF-SHA256 (Anfang) | 71c3c9a5789f18bf |
| Programmgröße | 1467936 B (1.40 MiB) |
| Freier Platz für OTA-Image | 6553600 B (6.25 MiB) |
| Programm-MD5 | 77580a73ba96f9b8c1aa2e698167caaf |
| Laufende Partition | app0 @ 0x010000 |

## SoC / Chip

| Größe | Wert |
|---|---|
| Modell | ESP32-S3 |
| Bestellcode (aus eFuse abgeleitet) | ESP32-S3R8 |
| Gehäuse | ESP32-S3 (QFN56) |
| Chip-Revision | v0.2 |
| CPU-Kerne | 2 |
| CPU-Architektur | Xtensa LX7 (32 Bit) |
| Hardware-FPU (float, nicht double) | ja |
| ULP-RISC-V-Coprozessor | ja |
| Hardware-Breakpoints | 2 |
| Hardware-Watchpoints | 2 |
| WLAN 2,4 GHz b/g/n | ja |
| Bluetooth LE | ja |
| Bluetooth Classic | nein |
| IEEE 802.15.4 (Thread/Zigbee) | nein |
| Flash im Gehäuse (eFuse) | nein |
| PSRAM im Gehäuse (eFuse) | ja |
| Basis-MAC (eFuse) | E0:72:A1:D8:63:F8 |
| MAC WLAN Station | E0:72:A1:D8:63:F8 |
| MAC WLAN Access Point | E2:72:A1:D8:63:F8 |
| MAC Bluetooth | E0:72:A1:D8:63:F9 |
| Kunden-MAC (eFuse) | nicht programmiert |
| Optionale Unique-ID (128 Bit) | F12225C767483998B15A333C9EB73200 |

## eFuse: Fertigung, Kalibrierung, Sicherheit

| Größe | Wert |
|---|---|
| Wafer-Version | 0.2 |
| Kalibrierdaten-Version (BLK2) | 1.4 |
| Eingebetteter Flash | keiner |
| Eingebettetes PSRAM | 8 MB |
| PSRAM-Temperaturklasse | 85 °C |
| PSRAM-Typ | AP 3,3 V |
| Temperatursensor-Offset (eFuse) | -10.6 °C |
| ADC-OCode | 75 |
| ADC-Kalibrierversion | 1 |
| ADC-Kalibrierung (Two-Point + Fit) | ja |
| Flash-Verschlüsselung aktiv | nein |
| Secure Boot aktiv | nein |
| Anti-Rollback-Zähler | 0 |
| Download-Modus gesperrt | nein |
| Nur sicherer Download-Modus | nein |
| USB-JTAG gesperrt | nein |
| Pad-JTAG dauerhaft gesperrt | nein |
| USB-Serial/JTAG gesperrt | nein |
| USB D+/D- vertauscht | nein |
| ROM-Bootmeldungen | immer |
| Schlüsselblöcke KEY0–5 (Zweck-ID) | 0,0,0,0,0,0 |
| VDD_SPI (Flash-Versorgung) | 3,3 V (per eFuse) |
| Flash-Bus (eFuse) | 4 Datenleitungen |
| Flash-Einschaltwartezeit | 0 ms |

> Hinweis: ESP32-S3R8 (Octal-PSRAM): lt. Espressif-Datenblatt Umgebungstemperatur nur -40…65 °C

## Takte & Scheduler

| Größe | Wert |
|---|---|
| CPU-Takt | 240 MHz |
| Hauptquarz | 40 MHz |
| APB-Bustakt | 80000000 Hz |
| RTC-Slow-Clock-Quelle | interner RC-Oszillator |
| RTC-Slow-Clock nominal | 136000 Hz |
| RTC-Slow-Clock kalibriert | 143771.8 Hz |
| FreeRTOS-Tickrate | 1000 Hz |
| loop() läuft auf Kern | 1 |
| FreeRTOS-Tasks | 9 |
| Stack loop()-Task | 8192 B (8.0 KiB) |
| Stack-Reserve loop() (Minimum) | 5728 B (5.6 KiB) |
| Laufzeit seit Boot | 26.855 s |

> Hinweis: Sleep-Timer läuft auf RC-Oszillator: temperaturabhängige Drift, für genaue Zeitbasis 32-kHz-Quarz

## Reset, Wakeup, Brownout, Watchdogs

| Größe | Wert |
|---|---|
| Reset-Grund | Reset über USB (z.B. nach dem Flashen) |
| ROM-Reset-Code CPU0 | 21 (USB_UART_CHIP) |
| ROM-Reset-Code CPU1 | 21 (USB_UART_CHIP) |
| Wakeup-Quelle | keine (kein Sleep-Wakeup) |
| Boots seit Power-On | 1 |
| Brownout-Detektor konfiguriert | ja |
| Brownout-Schwelle (nominal) | Level 7 = 2,44 V |
| Brownout-Detektor im RTC-Register | ja |
| Task-Watchdog Timeout | 5 s |
| Interrupt-Watchdog Timeout | 300 ms |

## Chip-Temperatur (interner Sensor)

| Größe | Wert |
|---|---|
| Chip-Temperatur Mittelwert | 32.6 °C |
| Minimum (16 Messungen) | 32.6 °C |
| Maximum (16 Messungen) | 32.6 °C |
| Messbereich / max. Fehler | -10…80 °C / ±1 °C |

> Hinweis: Sperrschicht-Temperatur, nicht Umgebungstemperatur – WLAN und CPU-Last heizen den Chip

## Arbeitsspeicher (SRAM / PSRAM)

**Heap nach Speicherart**

| Bereich | gesamt | frei | min. frei | größter Block |
|---|---|---|---|---|
| intern (SRAM, 8 Bit) | 323780 B (316.2 KiB) | 277496 B (271.0 KiB) | 136112 B (132.9 KiB) | 204788 B (200.0 KiB) |
| DMA-fähig | 315604 B (308.2 KiB) | 269712 B (263.4 KiB) | 128328 B (125.3 KiB) | 204788 B (200.0 KiB) |
| ausführbar (IRAM) | 282836 B (276.2 KiB) | 258716 B (252.7 KiB) | 128320 B (125.3 KiB) | 204788 B (200.0 KiB) |
| RTC-Fast-Memory | 8176 B (8.0 KiB) | 7784 B (7.6 KiB) | 7784 B (7.6 KiB) | 7668 B (7.5 KiB) |
| PSRAM | 8388607 B (8.00 MiB) | 8386051 B (8.00 MiB) | 6288867 B (6.00 MiB) | 8257524 B (7.87 MiB) |

| Größe | Wert |
|---|---|
| PSRAM initialisiert | ja |
| PSRAM-Chipgröße | 8388608 B (8.00 MiB) |
| PSRAM-Bus (Build) | Octal-SPI |
| PSRAM-Takt (Build) | 80 MHz |
| Heap-Integrität | ja |

## Flash-Speicher

| Größe | Wert |
|---|---|
| JEDEC-ID | 0x852018 |
| Hersteller | Puya |
| Speichertyp-Code | 0x20 |
| Kapazitätscode (2^n Byte) | 24 |
| Physische Größe | 16777216 B (16.00 MiB) |
| Konfiguriert (Bootloader-Header) | 16777216 B (16.00 MiB) |
| Unique-ID des Flash-Chips | 0x4145303439313809 |
| SPI-Modus | QIO |
| SPI-Takt | 80 MHz |

## Partitionstabelle & NVS

**Partitionen**

| Name | Typ | Offset | Größe | läuft |
|---|---|---|---|---|
| nvs | data/nvs | 0x009000 | 20480 B (20.0 KiB) |  |
| otadata | data/ota | 0x00E000 | 8192 B (8.0 KiB) |  |
| app0 | app/ota_0 | 0x010000 | 6553600 B (6.25 MiB) | ja |
| app1 | app/ota_1 | 0x650000 | 6553600 B (6.25 MiB) |  |
| spiffs | data/spiffs | 0xC90000 | 3538944 B (3.38 MiB) |  |
| coredump | data/coredump | 0xFF0000 | 65536 B (64.0 KiB) |  |

| Größe | Wert |
|---|---|
| Partitionen belegen bis | 16777216 B (16.00 MiB) |
| NVS-Einträge belegt | 139 |
| NVS-Einträge frei | 491 |
| NVS-Namespaces | 4 |

## Peripherie des SoC

| Größe | Wert |
|---|---|
| GPIO-Pads | 45 |
| RTC-GPIOs (Wakeup aus Deep Sleep) | 22 |
| ADC (SAR) | 2 Einheiten × 10 Kanäle, 12 Bit, DMA 611…83333 Hz |
| DAC | keiner – PWM mit RC-Tiefpass verwenden |
| LEDC-PWM | 8 Kanäle, bis 14 Bit |
| MCPWM (Motorsteuerung) | 2 Gruppen × 3 Timer, 12 Ausgänge, je Gruppe 3 Fault- und 3 Capture-Eingänge |
| Pulszähler PCNT (Encoder) | 4 Einheiten × 2 Kanäle, 16-Bit-Zähler |
| RMT (Pulsfolgen, Schrittmotor, WS2812) | 8 Kanäle (4 TX / 4 RX) |
| TWAI (CAN 2.0) | 1 Controller, Prescaler 2…16384, externer Transceiver nötig |
| UART | 3, FIFO 128 B, max. 5000000 Bd |
| I2C-Controller | 2 |
| SPI | 3 Controller (SPI2/SPI3 frei), max. 6 CS |
| I2S | 2 |
| Timer-Gruppen | 2 × 2 Timer, 54 Bit |
| Touch-Kanäle | 15 |
| Dedizierte GPIOs (CPU-direkt) | je Kern 8 Aus- / 8 Eingänge |
| USB-OTG Full-Speed | ja |
| SD/MMC-Host-Slots | 2 |
| LCD- und Kamera-Interface | ja |
| Krypto-Hardware | AES-256, SHA, RSA bis 4096 Bit, HMAC, Signatur |

**LEDC: max. PWM-Frequenz je Auflösung (APB-Takt)**

| Auflösung | max. Frequenz |
|---|---|
| 8 Bit | 312500 Hz |
| 10 Bit | 78125 Hz |
| 11 Bit | 39063 Hz |
| 12 Bit | 19531 Hz |
| 13 Bit | 9766 Hz |
| 14 Bit | 4883 Hz |

## GPIO-Zustand (IO-MUX-Register, nur lesend)

| Größe | Wert |
|---|---|
| Strapping-Register | 0x002B |
| Boot-Modus beim Reset | SPI-Flash-Boot |

**Pins**

| Pin | GPIO | IO_MUX | Richtung | Pegel | Pull | Treiber |
|---|---|---|---|---|---|---|
| D0/A0 | 1 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| D1/A1 | 2 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| D2/A2 | 3 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| D3/A3 | 4 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| D4/A4 | 5 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| D5/A5 | 6 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| D6 | 43 | F0 | Eingang | 1 | up | ~20 mA |
| D7 | 44 | F0 | Eingang | 1 | up | ~20 mA |
| D8/A8 | 7 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| D9/A9 | 8 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| D10/A10 | 9 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| BOOT | 0 | F0 | Eingang | 1 | up | ~20 mA |
| LED | 21 | F0 | hochohmig | - | - | ~20 mA |
| D11 | 38 | F0 | Eingang | 0 | - | ~20 mA |
| D12 | 39 | F0 | Eingang | 1 | - | ~20 mA |
| D13 | 40 | F0 | Eingang | 0 | - | ~20 mA |
| D14 | 41 | F0 | Eingang | 0 | - | ~20 mA |
| D15 | 42 | F0 | Eingang | 0 | - | ~20 mA |
| D16 | 10 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| D17 | 13 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| D18 | 12 | F1 (GPIO) | hochohmig | - | - | ~20 mA |
| D19 | 11 | F1 (GPIO) | hochohmig | - | - | ~20 mA |

> Hinweis: IO_MUX F1 = GPIO-Matrix, sonst Direktfunktion lt. IO-MUX-Tabelle des ESP32-S3-Datenblatts

> Hinweis: Pull-Angaben aus IO_MUX; Pegel nur gültig bei aktivem Eingangspuffer

## ADC-Messung an den Analog-Pins (11 dB, 12 Bit, 64 Samples)

**Kanäle**

| Pin | Kanal | Mittel | min | max | Rauschen σ | Zeit/Sample |
|---|---|---|---|---|---|---|
| D0/A0 | ADC1_CH0 | 3128 mV | 3128 mV | 3128 mV | 0.0 mV | 94 µs |
| D1/A1 | ADC1_CH1 | 3128 mV | 3128 mV | 3128 mV | 0.0 mV | 94 µs |
| D2/A2 | ADC1_CH2 | 3128 mV | 3128 mV | 3128 mV | 0.0 mV | 94 µs |
| D3/A3 | ADC1_CH3 | 3128 mV | 3128 mV | 3128 mV | 0.0 mV | 94 µs |
| D4/A4 | ADC1_CH4 | 3128 mV | 3128 mV | 3128 mV | 0.0 mV | 94 µs |
| D5/A5 | ADC1_CH5 | 3128 mV | 3128 mV | 3128 mV | 0.0 mV | 94 µs |
| D8/A8 | ADC1_CH6 | 3128 mV | 3128 mV | 3128 mV | 0.0 mV | 95 µs |
| D9/A9 | ADC1_CH7 | 3128 mV | 3128 mV | 3128 mV | 0.0 mV | 95 µs |
| D10/A10 | ADC1_CH8 | 3128 mV | 3128 mV | 3128 mV | 0.0 mV | 95 µs |
| D16 | ADC1_CH9 | 3128 mV | 3128 mV | 3128 mV | 0.0 mV | 95 µs |
| D17 | ADC2_CH2 | 3117 mV | 3117 mV | 3117 mV | 0.0 mV | 87 µs |
| D18 | ADC2_CH1 | 3117 mV | 3117 mV | 3117 mV | 0.0 mV | 87 µs |
| D19 | ADC2_CH0 | 3117 mV | 3117 mV | 3117 mV | 0.0 mV | 87 µs |

> Hinweis: Offene Pins zeigen Zufallswerte; Messung setzt die Pins in den Analog-Modus (hochohmig)

> Hinweis: ADC2-Kanäle sind bei aktivem WLAN nicht nutzbar

## Batteriespannung

| Größe | Wert |
|---|---|
| Status | nicht konfiguriert |

> Hinweis: Plus: GPIO10 (ADC_BAT) hat keinen Teiler auf dem Board – extern nachrüsten und Build-Flags setzen, z.B. -DXIAO_VBAT_PIN=10 -DXIAO_VBAT_DIVIDER=2.0

## Rechenleistung & Datendurchsatz

| Größe | Wert |
|---|---|
| Integer-Arithmetik | 47.6 Mio. Iter./s |
| float (Hardware-FPU) | 2.87 Mio. Iter./s |
| double (Software-Emulation) | 0.23 Mio. Iter./s |
| Faktor float / double | 12.7 × |
| sinf() · sqrtf() | 737 Tsd./s |
| PID-Regler + Filter (float) | 1641958 Iter./s |
| PID-Rechenzeit je Zyklus | 609.0 ns |
| digitalRead() | 202 ns |
| memcpy intern (SRAM) | 363.1 MiB/s |
| memcpy PSRAM | 21.4 MiB/s |
| Flash lesen (App-Partition) | 11.72 MiB/s |
| SHA-256 (Hardware-Beschleuniger) | 89.57 MiB/s |

> Hinweis: Rechenintensive Regelalgorithmen in float statt double schreiben

## Echtzeitverhalten (Sollperiode 1 ms)

**Periodendauer**

| Quelle | Perioden | Mittel | min | max | σ | max. Abweichung |
|---|---|---|---|---|---|---|
| Hardware-Timer-ISR | 2000 | 1000.0 µs | 1000 µs | 1000 µs | 0.0 µs | 0 µs |
| esp_timer (Task-Dispatch) | 2000 | 1000.0 µs | 987 µs | 1000 µs | 0.3 µs | 13 µs |
| vTaskDelay(1) | 500 | 1000.3 µs | 1000 µs | 1147 µs | 6.6 µs | 147 µs |

| Größe | Wert |
|---|---|
| Aufrufdauer esp_timer_get_time() | 831.9 ns |

> Hinweis: Harte Regelschleifen: Hardware-Timer oder auf Kern 1 gepinnter Task; WLAN/BLE laufen auf Kern 0

## WLAN-Test (Scan inkl. verborgener Netze)

| Größe | Wert |
|---|---|
| MAC-Adresse | E0:72:A1:D8:63:F8 |
| max. Sendeleistung | 20.00 dBm |
| Ländereinstellung | CN, Kanal 1–13 |
| Scan-Dauer | 7.01 s |
| Gefundene Netze | 24 |
| Kanalbelegung (Kanal:Netze) | 1:4 3:1 4:2 6:5 7:1 10:2 11:8 13:1 |
| Stärkstes Signal | -48 dBm |

**Stärkste Netze**

| SSID | RSSI | Kanal | Sicherheit |
|---|---|---|---|
| n2g | -48 dBm | 11 | WPA2/WPA3 |
| n2g | -54 dBm | 11 | WPA2/WPA3 |
| n2g | -57 dBm | 11 | WPA2 |
| Shapes 2392 | -68 dBm | 3 | offen |
| MIPTown | -68 dBm | 4 | WPA2 |

## Bluetooth-LE-Test (aktiver Scan, 3 s)

| Größe | Wert |
|---|---|
| BLE-Adresse | E0:72:A1:D8:63:F9 |
| Gefundene Geräte | 48 |
| Stärkstes Signal | -8 dBm |
