/* Pegelprobe an D0 -- Anteil LOW am Pad ueber ganze PWM-Perioden.
 *
 * Zweck:          pruefen, ob der Soll-Tastgrad das Pad erreicht (README "Tastgrad
 *                 an D0"). Verfahren unveraendert (Auftrag 7.5); neu ist
 *                 luecke_max_us, der groesste Abstand zweier Proben.
 * Besitzer-Task:  task_diag (Core 1, Prio 1, Stack 2048). pegel_messen() ruft auch
 *                 setup() direkt, bevor die Tasks laufen.
 * Schnittstelle:  pegel_messen() blockiert; pegel_task_starten() legt task_diag an,
 *                 die auf Auftraege wartet und Ergebnisse zurueckgibt (app/zustand.h).
 * Zeitverhalten:  MESS_FENSTER_MS in ganzen Perioden (20 ms), dazu die Verdraengung
 *                 durch task_anwendung jede Millisekunde. Die Probenzahl sinkt deshalb
 *                 gegenueber rund 19 500 je 20 ms [gemessen 2026-09-10, README].
 * Quellen:        cores/esp32/esp32-hal-gpio.c (digitalRead); offene Frage 5 in
 *                 docs/entwurf/architektur.md (phasenstarre Verdraengung).
 */
#pragma once

#include <cstdint>

#include "../app/zustand.h"

/* MESS_FENSTER_MS in ganzen Perioden: 1 kHz -> 20, 5 kHz -> 100. */
uint32_t pegel_perioden(uint32_t hz);

Pegelprobe pegel_messen(const PegelAuftrag &auftrag);

void     pegel_task_starten();
uint32_t pegel_stack_frei();
