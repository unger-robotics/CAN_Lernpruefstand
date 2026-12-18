/* task_anwendung -- der 1-ms-Takt: Befehle, Taster, LED, Pegelprobe, Snapshot.
 *
 * Zweck:          einziger Schreiber von Zustand und LEDC. Ablauf je Tick und der
 *                 Automat der Pegelprobe-Anforderung: docs/entwurf/architektur.md,
 *                 Abschnitte 3 und 6.3.
 * Besitzer-Task:  task_anwendung (Core 1, Prio 4, Stack 4096), angelegt von setup().
 * Schnittstelle:  anwendung_starten() einmal, nach "Bereit."; anwendung_led_ausgeben()
 *                 auch fuer setup(), solange die Task noch nicht laeuft.
 * Zeitverhalten:  ein Tick ohne Wartezeit, ohne printf; Grenze LNFA-06 (max 1 ms),
 *                 gemessen in tasks.anwendung_max_us. Quittungen erst nach dem Snapshot.
 * Quellen:        Takt aus hal/weckruf (Hardware-Timer, docs/entwurf/stufe-2a.md 4.2);
 *                 dessen Zeitlimit in Systicks, CONFIG_FREERTOS_HZ 1000
 *                 (tools/sdk/esp32s3/qio_opi/include/sdkconfig.h).
 */
#pragma once

#include <cstdint>

#include "zustand.h"

/* Hat der LED-Automat eine neue generation, geht der Tastgrad an LEDC; die
 * Pegelprobe wird PEGEL_NACHLAUF_MS spaeter faellig, und aenderung_nr steigt --
 * wie frueher jedes led_setzen(). Den laufenden Tastgrad liest der Tick selbst. */
void anwendung_led_ausgeben(Zustand &zustand, uint32_t jetzt_ms);

/* Schreibt den Startzustand als ersten Snapshot und legt die Task an. */
void     anwendung_starten(const Zustand &start);
uint32_t anwendung_stack_frei();
