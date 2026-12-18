/* CAN-Schritte von task_anwendung -- Empfang, Kreuz, Zyklus, Flut, Diagnose, Moduswechsel.
 *
 * Zweck:          verbindet die hostfaehigen Kerne (can/signale, can/zyklus, can/betrieb,
 *                 app/kreuz, diag/latenz) mit dem Adapter hal/can_mcp2518fd und dem
 *                 Zustand. Ablauf je Tick, Rangfolge der Sendungen und Automaten:
 *                 docs/entwurf/stufe-2a.md, Abschnitte 4, 4.3 und 5.
 * Besitzer-Task:  task_anwendung; can_knoten_starten() in setup(). Nur in CAN-Builds --
 *                 app/anwendung.cpp ruft hierher unter #if CAN_AKTIV.
 * Schnittstelle:  schreibt z.can, z.kreuz und z.latenz, legt Log-Saetze ab, sendet ueber
 *                 den Adapter und meldet die Rahmen des Ticks an diag/laufzeit. Die
 *                 Verteilungen fuer p50/p95 haelt die Datei selbst, ausserhalb des Snapshots.
 * Zeitverhalten:  can_knoten_empfangen() und can_knoten_verwalten() zusammen typisch
 *                 0,2 bis 0,4 ms je Tick [abgeleitet, Entwurf 4]. Der Empfangstick eines
 *                 Drucks mass ohne Rangfolge 693-892 us (T-L09a F2); mit ihr erwartet rund
 *                 500-550 us [abgeleitet, Entwurf 4.3]. Gemessen als can.max_us.
 * Quellen:        Auftrag 3, 5.1, 7.3 und 7.4; Grenzen in konfig/parameter.h.
 */
#pragma once

#include <cstdint>

#include "zustand.h"

/* setup(): Adapter starten, CAN-Block fuellen; liefert den Code von begin(). */
uint32_t can_knoten_starten(Zustand &start, uint32_t jetzt_ms);

/* Schritt 1: den Tick des Zyklussenders beginnen; empfangen, einordnen, Befehl anwenden und
 * quittieren, Ping beantworten (Rang 1). */
void can_knoten_empfangen(Zustand &z, uint32_t jetzt_ms);

/* Befehle can_modus, can_format und flut. true: sofort erledigt, ergebnis gesetzt; false: die
 * Quittung folgt aus can_knoten_verwalten(). */
bool can_knoten_befehl(Zustand &z, const Befehl &befehl, uint32_t jetzt_ms, Ergebnis &ergebnis);

/* Entprellte Druckflanke: Befehl an den Partner statt Umschalten (LFA-03), sofort (Rang 2).
 * Setzt typ, c (Soll) und d (Zaehler) des Log-Satzes. */
void can_knoten_druck(Zustand &z, uint32_t jetzt_ms, LogSatz &satz);

/* Schritt 5: Partner-Tick, Aenderungen melden, Zyklussender samt Diagnose in Rangfolge, Flut
 * mit dem Rest des Deckels; im Moduswechsel dessen Automat. Misst die CAN-Arbeit des Ticks.
 * true: eine Quittung ist faellig. */
bool can_knoten_verwalten(Zustand &z, uint32_t jetzt_ms, uint32_t &nr, Ergebnis &ergebnis);
