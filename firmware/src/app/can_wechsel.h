/* Moduswechsel x und Formatwechsel d -- Befehl und Automat ueber mehrere Ticks.
 *
 * Zweck:          nimmt die Befehle can_modus und can_format an und fuehrt den Wechsel ueber
 *                 Konfiguration zum Ziel: Modus (Normal, Schleife extern, Schleife intern)
 *                 und Format (Classic oder FD, nur in FD-faehigen Builds). Der Automat
 *                 selbst ist hostfaehig in can/betrieb (docs/entwurf/stufe-2a.md, 5.4;
 *                 docs/entwurf/stufe-3.md, 7).
 * Besitzer-Task:  task_anwendung; nur CAN-Builds.
 * Schnittstelle:  wie app/can_knoten -- can_knoten_befehl() und can_knoten_verwalten()
 *                 rufen hierher.
 * Zeitverhalten:  je Aufruf hoechstens zwei SPI-Transaktionen (OPMOD lesen, anfordern);
 *                 fertig_ok dazu die Diagnose.
 * Quellen:        ACAN2517FD 2.1.16 setOperationMode() :1231-1235.
 */
#pragma once

#include <cstdint>

#include "zustand.h"

/* true: sofort erledigt, ergebnis gesetzt; false: die Quittung folgt aus can_wechsel_bearbeiten(). */
bool can_wechsel_befehl(Zustand &z, const Befehl &befehl, uint32_t jetzt_ms, Ergebnis &ergebnis);

/* Je Tick, solange ein Wechsel laeuft. true: eine Quittung ist faellig. */
bool can_wechsel_bearbeiten(Zustand &z, uint32_t jetzt_ms, uint32_t &nr, Ergebnis &ergebnis);
