/* Pins des Labors -- Bedeutung von D0 bis D10.
 *
 * Zweck:          welcher Pin was traegt und welcher Pegel "an" bzw. "gedrueckt"
 *                 heisst. Beschaltung: README.md, Abschnitt Verdrahtung.
 * Besitzer-Task:  keiner, nur Konstanten.
 * Schnittstelle:  inline constexpr; nur Target -- D0 und D1 kommen aus Arduino.h.
 * Zeitverhalten:  -
 * Quellen:        variants/XIAO_ESP32S3/pins_arduino.h des Arduino-Kerns (D0 = 1,
 *                 D1 = 2); die Polaritaet selbst steht in konfig/parameter.h.
 */
#pragma once

#include <Arduino.h>

#include "parameter.h"

/* D0 und D1 kommen aus der Variante XIAO_ESP32S3 des Arduino-Kerns, nicht als
 * GPIO-Nummer von Hand.
 *
 *   3V3 --[3k9]--|>|-- D0            D0 = LOW   -> LED leuchtet
 *   3V3 --[10k]--+-- D1              D1 = LOW   -> Taster gedrueckt
 *                `--o/ o-- GND
 */
inline constexpr uint8_t PIN_LED    = D0;
inline constexpr uint8_t PIN_TASTER = D1;

/* DEBO CAN MCP2518 ab Stufe 2 (Auftrag 5.2): SPI an D8 (SCK, GPIO7), D9 (MISO,
 * GPIO8) und D10 (MOSI, GPIO9), nCS an D3 (GPIO4). INT an D2 (GPIO3) liest der
 * Adapter nur als Pegel (docs/entwurf/stufe-2a.md, 2.1). Die Variante setzt SS
 * auf 44 -- CS geht deshalb ausdruecklich an SPI.begin(). */
inline constexpr uint8_t PIN_CAN_CS   = D3;
inline constexpr uint8_t PIN_CAN_INT  = D2;
inline constexpr uint8_t PIN_SPI_SCK  = D8;
inline constexpr uint8_t PIN_SPI_MISO = D9;
inline constexpr uint8_t PIN_SPI_MOSI = D10;

inline constexpr uint8_t LED_AN           = LED_AKTIV_LOW ? LOW : HIGH;
inline constexpr uint8_t TASTER_GEDRUECKT = TASTER_AKTIV_LOW ? LOW : HIGH;
