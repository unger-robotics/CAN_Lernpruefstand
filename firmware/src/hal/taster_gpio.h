/* Taster an D1 -- Pull-up-Gegenprobe, Flanken-ISR, Rohpegel.
 *
 * Zweck:          die Hardware des Tasters fuer app/taster: Pegel und
 *                 Flankenzaehler je Tick.
 * Besitzer-Task:  taster_pullup_pruefen() und taster_isr_anmelden() in setup(); die
 *                 ISR laeuft auf dem Kern, der sie anmeldet (Core 1). Pegel und
 *                 Zaehler liest danach task_anwendung.
 * Schnittstelle:  ohne Arduino-Typen.
 * Zeitverhalten:  Gegenprobe 2 x UMLADEN_MS; ISR nur ein Inkrement; Lesen konstant.
 * Quellen:        cores/esp32/esp32-hal-gpio.c (attachInterrupt, digitalRead).
 */
#pragma once

#include <cstdint>

/* Kurz zieht der interne Pull-down an D1; der 10-kOhm-Pull-up haelt dagegen.
 * Laeuft vor taster_isr_anmelden(), sonst zaehlten die Probeflanken als Prellen. */
bool taster_pullup_pruefen();

void     taster_isr_anmelden();
bool     taster_pad_high();
bool     taster_roh_gedrueckt();
uint32_t taster_rohflanken();
