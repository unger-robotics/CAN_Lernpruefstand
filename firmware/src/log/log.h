/* Log -- die einzige Ausgabestelle fuer Serial nach dem Start.
 *
 * Zweck:          Log-Saetze der Anwendung (app/zustand.h, LogSatz) als Zeilen
 *                 ausgeben und direkte Zeilen von task_http mit demselben Praefix
 *                 "[%9.3f s] " schreiben (docs/entwurf/architektur.md, Abschnitt 8).
 * Besitzer-Task:  task_http; setup() ruft log_leeren(), bevor die Tasks laufen.
 *                 task_anwendung ruft kein printf, es legt nur Saetze ab.
 * Schnittstelle:  log_zeile() wie printf, der Aufrufer gibt das '\n' mit.
 *                 log_leeren() holt alle wartenden Saetze und gibt sie aus.
 * Zeitverhalten:  blockiert nur, solange Serial schreibt. log_zeile() leert vorher
 *                 die Log-Queue, damit die Zeitstempel nie rueckwaerts laufen.
 * Quellen:        Wortlaut der Zeilen: architektur.md 8, stufe-2a.md 7, stufe-2b.md 5,
 *                 stufe-3.md 8 und 10, Mitschriften docs/messungen/T-L07 bis T-L12.
 *                 Nachgebaut am 2026-11-15, das Original von src/log/ ist verloren.
 */
#pragma once

/* Eine Zeile bis LOG_ZEILE_BYTE (konfig/parameter.h), Zeitstempel millis(). */
void log_zeile(const char *format, ...) __attribute__((format(printf, 1, 2)));

/* Alle Saetze aus der Log-Queue ausgeben (log_holen, app/zustand.h). */
void log_leeren();
