/* Serielle Befehle zu Mitschnitt und Sende-Zug -- nur FD-faehige Builds (Stufe 3).
 *
 * Zweck:          m gibt den Mitschnitt mit den Zeitstempeln des Controllers aus; z und k schicken einen
 *                 Sende-Zug und werten die Abstaende der TEF-Stempel gegen die Bitzahl aus, z und k im
 *                 Format FD zusammen trennen nominal- und Datenbitzeit. Dazu die Zeile Stempel in c und
 *                 die Hilfe. docs/entwurf/stufe-3.md, 2.7, 18.6 und 18.7.
 * Besitzer-Task:  task_http.
 * Schnittstelle:  cli/seriell_can.cpp ruft hierher unter #if CAN_FD. z und k gehen als Befehl can_zug an
 *                 die Anwendung; m und die Auswertung lesen Kopien aus app/can_zug.
 * Zeitverhalten:  z und k warten auf die Quittung (QUITTUNG_MS) und auf das Ende des Zugs, hoechstens
 *                 2 x CAN_ZUG_ZEITLIMIT_MS; m schreibt 64 Zeilen.
 * Quellen:        Sollwerte diag/sendezug; Bitraten aus hal/can_mcp2518fd.
 */
#pragma once

void cli_zug_hilfe_ausgeben();
void cli_zug_stempel_ausgeben(); /* die Zeile Stempel in c */

/* true: das Zeichen war m, z oder k und ist erledigt. */
bool cli_zug_bearbeiten(int zeichen);
