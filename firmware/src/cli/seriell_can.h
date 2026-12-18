/* Serielle Zeilen und Befehle zu CAN -- nur in CAN-Builds (CAN_AKTIV).
 *
 * Zweck:          die CAN-Zeile im Kopf; die Befehle c (CAN), p (Ping, L1, Partner),
 *                 f (Flut-Test) und x (Moduswechsel), in FD-faehigen Builds dazu d
 *                 (Formatwechsel) und die Zeilen Format in c und Diagnose in p; die
 *                 CAN-Zeilen in Hilfe und t
 *                 (docs/entwurf/stufe-2a.md, Abschnitt 7; docs/entwurf/stufe-3.md, 7.3).
 * Besitzer-Task:  task_http; die Kopfzeile auch setup(), bevor die Tasks laufen.
 * Schnittstelle:  cli/seriell.cpp ruft hierher unter #if CAN_AKTIV. f und x gehen als
 *                 Befehl an die Anwendung (app/zustand.h), c und p lesen den Snapshot.
 * Zeitverhalten:  x und d warten bis MODUS_QUITTUNG_MS, f bis QUITTUNG_MS; sonst so lange,
 *                 wie Serial schreibt.
 * Quellen:        Namen der Fehlerbits aus hal/can_mcp2518fd (ACAN2517FD.h:43-63).
 */
#pragma once

#include <cstdint>

#include "../app/zustand.h"

/* Nach begin(): Code, Bitrate, Pins und Modus, in FD-faehigen Builds dazu Format, Datenbitrate
 * und RAM -- bei Fehler alle Bits mit Namen. */
void cli_can_kopf_ausgeben(uint32_t fehler, CanModus modus, bool fd);

/* Die Zeilen c p f x der Hilfe, in FD-faehigen Builds dazu d. */
void cli_can_hilfe_ausgeben();

/* Die Zeile CAN in t. */
void cli_can_tasks_ausgeben(const Zustand &kopie);

/* true: das Zeichen war c, p, f, x oder -- nur FD-faehig -- d und ist erledigt. */
bool cli_can_bearbeiten(int zeichen);
