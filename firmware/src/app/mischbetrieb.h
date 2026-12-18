/* Mischbetrieb Classic/FD -- Erkennung beim Knoten, der Rahmen im anderen Format sieht.
 *
 * Zweck:          LFA-10: ein Partner im anderen Format wird als Fehler gemeldet. Hinweise sind
 *                 ein Rahmen einer Partner-Kennung im falschen Format (Einordnung::format) und
 *                 ein Heartbeat, dessen Bit fd nicht zum eigenen Format passt. Der erste Hinweis
 *                 beginnt den Mischbetrieb, PARTNER_TIMEOUT_MS ohne Hinweis beenden ihn
 *                 (docs/entwurf/stufe-3.md, 8). Der Knoten im Format Classic sieht vom FD-Partner
 *                 nichts -- er bleibt ohne Hinweis und meldet nur "Partner abwesend".
 * Besitzer-Task:  task_anwendung (app/can_knoten).
 * Schnittstelle:  freie Funktionen, Zeit als Parameter; der Aufrufer legt je Uebergang einen
 *                 Log-Satz can_mischbetrieb ab und setzt beim Format- oder Moduswechsel zurueck.
 * Zeitverhalten:  konstant.
 * Quellen:        PARTNER_TIMEOUT_MS in konfig/parameter.h.
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstdint>

enum class MischUebergang : uint8_t { keiner, beginn, ende };

struct Mischbetrieb {
    bool     erkannt    = false;
    uint32_t seit_ms    = 0;  /* Beginn des laufenden oder letzten Mischbetriebs */
    uint32_t zuletzt_ms = 0;  /* letzter Hinweis */
    uint32_t hinweise   = 0;  /* seit dem Beginn */
    uint32_t anzahl     = 0;  /* erkannte Mischbetriebe seit dem letzten Zuruecksetzen */
};

/* Ein Hinweis: Rahmen im falschen Format oder Heartbeat mit anderem fd. beginn beim ersten. */
MischUebergang mischbetrieb_hinweis(Mischbetrieb &m, uint32_t jetzt_ms);

/* Je Tick: ende, wenn PARTNER_TIMEOUT_MS kein Hinweis kam. */
MischUebergang mischbetrieb_tick(Mischbetrieb &m, uint32_t jetzt_ms);

/* Nach einem Wechsel von Modus oder Format: alles von vorn, ohne Uebergang. */
void mischbetrieb_zuruecksetzen(Mischbetrieb &m);
