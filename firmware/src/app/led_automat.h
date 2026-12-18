/* LED-Automat -- Soll, Quelle, Leuchtanteil, Frequenz und Blinktest der LED an D0.
 *
 * Zweck:          der Zustand der LED ohne Hardware: welcher Tastgrad an LEDC
 *                 gehoert, wer zuletzt geschaltet hat, ob der Blinktest laeuft.
 *                 Automat: docs/entwurf/architektur.md, Abschnitt 6.2.
 * Besitzer-Task:  task_anwendung (Stufe 1 bis C5: loop()) -- einziger Schreiber.
 * Schnittstelle:  freie Funktionen auf LedZustand, Zeit als Parameter. Jedes
 *                 led_setzen() erhoeht generation; wer eine neue generation sieht,
 *                 schreibt led.tastgrad in die HAL.
 * Zeitverhalten:  konstant, ohne Schleife ueber Daten [erwartet: wenige Mikrosekunden].
 * Quellen:        cores/esp32/esp32-hal-ledc.c:89-94 (ledcWrite macht aus 255 selbst 256).
 * Hostfaehig:     ja, kein Arduino.h.
 */
#pragma once

#include <cstdint>

#include "../konfig/parameter.h"

/* Wer die LED zuletzt geschaltet hat -- das Dashboard zeigt es an. Die Zahlen
 * sind festgelegt (Auftrag, Abschnitt 6: 0 start ... 4 blinktest, 5 can) und
 * gehen so in das Signal quelle von X_LED_STATUS (src/can/lab_can.dbc). */
enum class Quelle : uint8_t { start = 0, taster = 1, befehl = 2, web = 3, blinken = 4, can = 5 };

struct LedZustand {
    bool     soll                = false;
    uint32_t hell_prozent        = LED_HELL_START_PROZENT;
    Quelle   quelle              = Quelle::start;
    uint32_t seit_ms             = 0;
    uint32_t pwm_hz              = 0;  /* Rueckgabe des Treibers, 0 = Fehler */
    uint32_t tastgrad            = 0;  /* gehoert an LEDC, sobald generation steigt */
    uint32_t generation          = 0;  /* zaehlt jedes led_setzen() */
    uint32_t blink_rest          = 0;  /* verbleibende Halbperioden, 0 = blinkt nicht */
    uint32_t blink_schritt_ms    = 0;  /* letztes Umschalten */
    bool     blink_vorher        = false;
    Quelle   blink_vorher_quelle = Quelle::start;
};

/* Ergebnis von ledcChangeFrequency() bewertet: welche Frequenz gilt, und muss
 * die alte zurueckgeschrieben werden? */
struct FrequenzWechsel {
    uint32_t pwm_hz;
    bool     zurueckstellen;
    bool     ok;
};

const char *quelle_name(Quelle quelle);

/* LEDC zaehlt die HIGH-Zeit einer Periode. Ob das die Leuchtzeit ist oder ihr
 * Rest, folgt allein aus LED_AKTIV_LOW. "Ganze Periode HIGH" nimmt ledcWrite()
 * als PWM_PERIODE - 1 entgegen und setzt selbst PWM_PERIODE ein; ein echtes
 * 255/256 gibt es damit nicht. */
uint32_t tastgrad(uint32_t hell_prozent);

void led_setzen(LedZustand &led, bool an, Quelle quelle, uint32_t jetzt_ms);

/* Jede ausdrueckliche Schaltung (Taster, `l`, Dashboard): erst endet ein
 * laufender Blinktest mit dem Zustand von vorher, dann wirkt die Schaltung. */
void led_umschalten(LedZustand &led, Quelle quelle, uint32_t jetzt_ms);

/* Ein Befehl ueber CAN setzt einen Soll statt umzuschalten (Auftrag 5.1, "Zustand
 * statt Ereignis"). Auch er ist eine ausdrueckliche Schaltung: ein laufender
 * Blinktest endet vorher mit dem Zustand von vorher. */
void led_schalten(LedZustand &led, bool an, Quelle quelle, uint32_t jetzt_ms);

/* Der Taster schaltet danach mit diesem Anteil. Leuchtet die LED gerade, wirkt
 * er sofort -- mit der bisherigen Quelle. */
void hell_setzen(LedZustand &led, uint32_t prozent, uint32_t jetzt_ms);

bool frequenz_erlaubt(uint32_t hz);

/* Liefert der Treiber 0, gilt die alte Frequenz weiter und wird nur dann
 * zurueckgeschrieben, wenn sie selbst nicht 0 war. */
FrequenzWechsel frequenz_bewerten(uint32_t alt_hz, uint32_t neu_hz);

bool blinkt(const LedZustand &led);

/* Nicht blockierend: blinken_bearbeiten() schaltet jede Halbperiode weiter. Am
 * Ende gilt wieder der Zustand von vorher. false, wenn er schon laeuft. */
bool blinken_starten(LedZustand &led, uint32_t anzahl, uint32_t jetzt_ms);
void blinken_bearbeiten(LedZustand &led, uint32_t jetzt_ms);
void blinken_abbrechen(LedZustand &led, uint32_t jetzt_ms);
