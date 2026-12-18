/* Gemeinsamer Stand der CAN-Schritte -- nur fuer app/can_knoten und app/can_wechsel.
 *
 * Zweck:          der Zyklussender, die Verteilungen von L1 und RTT und die Helfer, die
 *                 beide Dateien brauchen. can_knoten.cpp haelt sie; can_wechsel.cpp kam in
 *                 Stufe 3 dazu, weil can_knoten.cpp sonst ueber 500 Zeilen kaeme (LNFA-10,
 *                 docs/entwurf/stufe-3.md, 3).
 * Besitzer-Task:  task_anwendung.
 * Schnittstelle:  kein oeffentlicher Header -- ausserhalb der beiden Dateien nicht einbinden.
 * Zeitverhalten:  wie in app/can_knoten.h.
 * Quellen:        docs/entwurf/stufe-2a.md, Abschnitte 4.3 und 5.
 */
#pragma once

#include <cstdint>

#include "../can/zyklus.h"
#include "../diag/latenz.h"
#include "zustand.h"

namespace can_intern {

extern Zyklus     zyklus;
extern Verteilung l1_verteilung;
extern Verteilung rtt_verteilung;

/* begin() gelungen */
bool bereit(const Zustand &z);

void ablegen(Zustand &z, const LogSatz &satz);
void log_satz(Zustand &z, uint32_t t_ms, LogTyp typ, uint32_t a, uint32_t b = 0, uint32_t c = 0, uint32_t d = 0);

/* melden: Wechsel des CAN-Zustands als Log-Satz */
void zustand_pruefen(Zustand &z, uint32_t jetzt_ms, bool melden);
void diagnose(Zustand &z, uint32_t jetzt_ms, bool melden);

void flut_partner_melden(Zustand &z, uint8_t meldung, uint32_t jetzt_ms);
void misch_melden(Zustand &z, MischUebergang uebergang, uint32_t jetzt_ms);

} // namespace can_intern
