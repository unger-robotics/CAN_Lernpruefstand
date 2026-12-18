/* Zeitquelle -- millis() und micros() fuer Aufrufer ohne Arduino.h.
 *
 * Zweck:          app/ bekommt die Zeit ueber diese Schnittstelle (Auftrag 8).
 * Besitzer-Task:  jede; beide Aufrufe sind reentrant.
 * Schnittstelle:  zeit_ms() laeuft nach 49,7 Tagen ueber, zeit_us() nach 71,6 min
 *                 -- Vergleiche immer als Differenz, wrap-sicher.
 * Zeitverhalten:  konstant, esp_timer_get_time() [erwartet: unter 10 us].
 * Quellen:        cores/esp32/esp32-hal-misc.c (millis, micros).
 */
#pragma once

#include <cstdint>

uint32_t zeit_ms();
uint32_t zeit_us();
