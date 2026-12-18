/* Signale des Knotens aus dem Zustand -- was X_LED_STATUS, X_TASTER, X_FEHLER,
 * X_HEARTBEAT und seit Stufe 3 X_DIAGNOSE tragen.
 *
 * Zweck:          fuellt die Signalstrukturen (can/signale.h) aus dem Zustand, gesaettigt
 *                 auf die Breiten des Katalogs (src/can/lab_can.dbc).
 * Besitzer-Task:  task_anwendung (app/can_knoten).
 * Schnittstelle:  reine Rechnung, Zeit als Parameter; Heartbeat mit FD und Stufe als
 *                 Parameter, damit der Host-Test ohne build_flags auskommt.
 * Zeitverhalten:  konstant.
 * Quellen:        Bitbreiten und Werte: docs/entwurf/stufe-2a.md, Abschnitt 6; Diagnose:
 *                 docs/entwurf/stufe-3.md, 5.1.
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstdint>

#include "zustand.h"

SigLedStatus knoten_led_status(const Zustand &z, uint32_t jetzt_ms);

/* Druckdauer: laufend, solange er gedrueckt ist, sonst die des letzten Drucks. */
SigTaster knoten_taster(const Zustand &z, uint32_t jetzt_ms);

SigFehler knoten_fehler(const Zustand &z);

/* zustand = OPMOD (3 Bit), laufzeit_s mit 24 Bit, stufe mit 2 Bit; flut, solange die eigene Flut laeuft. */
SigHeartbeat knoten_heartbeat(const Zustand &z, uint32_t jetzt_ms, uint8_t alive, bool fd, uint8_t stufe);

/* Heap und HTTP aus dem Postfach, Takt und RTT aus dem Zustand, RTT auf 16 Bit gesaettigt; kennung mit
 * SIG_KENNUNG_ZEICHEN Zeichen (konfig/bau.h). */
SigDiagnose knoten_diagnose(const Zustand &z, const DiagPost &post, const char *kennung);
