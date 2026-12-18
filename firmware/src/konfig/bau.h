/* Bau-Kennung -- welcher Stand auf dem Board laeuft, 16 Zeichen.
 *
 * Zweck:          Kurzhash des Commits, "+" bei nicht committeten Aenderungen unter Code/esp32s3,
 *                 Bauzeit MMTThhmm -- etwa "04f3e51+09162211". Geht in X_DIAGNOSE (64 Byte) an den
 *                 Partner und ins JSON (knoten.kennung); docs/entwurf/stufe-3.md, 2.4.
 * Besitzer-Task:  keiner, nur eine Konstante.
 * Schnittstelle:  tools/pio_vorbau.py schreibt src/konfig/bau_kennung.h (gitignoriert) vor jedem Bau;
 *                 fehlt die Datei, gilt "unbekannt".
 * Zeitverhalten:  -
 * Quellen:        -
 */
#pragma once

inline constexpr unsigned BAU_KENNUNG_ZEICHEN = 16;

/* Genau BAU_KENNUNG_ZEICHEN Zeichen, nullterminiert. */
const char *bau_kennung();
