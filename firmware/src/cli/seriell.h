/* Serielle Befehle s l b h t -- und die Zeilen, die Kopf und `s` gemeinsam haben.
 *
 * Zweck:          Wortlaut wie bis 2026-09-10 (die README-Pruefschritte 1-11
 *                 zitieren ihn); neu ist `t` mit den Zahlen zu LNFA-06 und -07.
 * Besitzer-Task:  task_http; die Ausgabefunktionen auch setup(), bevor die Tasks laufen.
 * Schnittstelle:  cli_bearbeiten() je Durchlauf liest hoechstens ein Zeichen.
 *                 Schaltungen gehen als Befehl an die Anwendung (app/zustand.h).
 * Zeitverhalten:  `s` wartet bis PEGEL_QUITTUNG_MS auf die Pegelprobe, `l` und `b`
 *                 bis QUITTUNG_MS; sonst so lange, wie Serial schreibt.
 * Quellen:        README "Pruefschritte" und "Gemessene Ausgabe".
 */
#pragma once

#include "../app/zustand.h"

void cli_chip_ausgeben();
void cli_pullup_ausgeben(bool gehalten);
void cli_pwm_ausgeben(const LedZustand &led);

/* Wortlaut wie vor dem Dashboard -- die Pruefschritte der README zitieren ihn. */
void cli_pegel_ausgeben(const Pegelprobe &probe);

void cli_hilfe_ausgeben(const LedZustand &led);
void cli_bearbeiten();
