/* LED an D0 ueber LEDC -- die HAL des LED-Automaten.
 *
 * Zweck:          Kanal einrichten, Tastgrad schreiben und lesen, Frequenz wechseln.
 * Besitzer-Task:  led_pwm_starten() in setup(); danach nur task_anwendung --
 *                 ledcWrite() und ledcChangeFrequency() teilen im Kern
 *                 channels_resolution[] ohne Sperre.
 * Schnittstelle:  ohne Arduino-Typen; alle Werte in Schritten von PWM_PERIODE bzw. Hz.
 * Zeitverhalten:  Schreiben und Lesen konstant [erwartet: unter 100 us, nicht
 *                 gemessen]; ledcChangeFrequency() stellt den Timer neu.
 * Quellen:        cores/esp32/esp32-hal-ledc.c:78 und :209 (channels_resolution),
 *                 :89-94 (aus 255 wird 256), :100 (ledcRead), :188 (ledcChangeFrequency);
 *                 tools/sdk/esp32s3/include/hal/esp32s3/include/hal/ledc_ll.h:321-323
 *                 (ledcRead liest das Register duty_rd, den laufenden Tastgrad).
 */
#pragma once

#include <cstdint>

/* Liefert die Frequenz laut Treiber, 0 = Fehler. Danach steht D0 noch auf dem
 * Tastgrad des Kanals -- nach dem Reset 0, also LOW: die LED blitzt kurz auf,
 * bis der erste Tastgrad geschrieben ist. */
uint32_t led_pwm_starten();

/* Schreibt den Tastgrad. led_pwm_lesen() liefert ihn nicht sofort: duty_rd
 * wechselt erst mit der naechsten PWM-Periode. */
void led_pwm_schreiben(uint32_t tastgrad);

/* Laufender Tastgrad laut Register -- task_anwendung liest ihn je Tick. */
uint32_t led_pwm_lesen();

/* Liefert die neue Frequenz laut Treiber, 0 = Fehler. */
uint32_t led_pwm_frequenz(uint32_t hz);
