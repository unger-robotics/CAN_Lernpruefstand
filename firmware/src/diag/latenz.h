/* Latenzverteilung -- p50 und p95 ueber eine ganze Messreihe, ohne Sortieren.
 *
 * Zweck:          L1 und RTT der Stufe 2 (Auftrag LNFA-01, -03, -11) und die Abstaende
 *                 der Ticks (diag/laufzeit) in Faechern zu
 *                 LATENZ_FACH_US, dazu Ueberlauf und exaktes Maximum. Das Quantil ist
 *                 die Obergrenze des Fachs, in dem es liegt, hoechstens das Maximum --
 *                 eine obere Schranke mit der Aufloesung eines Fachs.
 *                 docs/entwurf/stufe-2a.md, Abschnitte 2.5 und 4.1.
 * Besitzer-Task:  task_anwendung; app/can_knoten haelt die Verteilungen von L1 und RTT
 *                 ausserhalb des Snapshots, die der Tick-Abstaende steht in Laufzeit
 *                 und damit im Snapshot, weil t sie aus task_http liest.
 * Schnittstelle:  eintragen O(1), Quantil O(LATENZ_FAECHER). Ein Fach saettigt bei
 *                 65 535 Eintraegen; reicht die Summe der Faecher dann nicht an den
 *                 Rang, liefert das Quantil das Maximum.
 * Zeitverhalten:  eintragen unter 1 us, Quantil unter 50 us [erwartet].
 * Quellen:        -
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstdint>

#include "../konfig/parameter.h"

struct Verteilung {
    uint16_t fach[LATENZ_FAECHER] = {};
    uint32_t ueberlauf            = 0;  /* Werte ab LATENZ_FAECHER * LATENZ_FACH_US */
    uint32_t anzahl               = 0;
    uint32_t max_us               = 0;
};

void     verteilung_leeren(Verteilung &verteilung);
void     verteilung_eintragen(Verteilung &verteilung, uint32_t us);

/* promille: 500 = p50, 950 = p95; 0 ohne Eintrag. */
uint32_t verteilung_quantil_us(const Verteilung &verteilung, uint32_t promille);
