/* CAN-Rahmen ohne Treibertypen -- was zwischen Adapter und Signalen wandert.
 *
 * Zweck:          ein Datenrahmen mit 11-Bit-Kennung, Classic (bis 8 Byte) oder FD
 *                 mit Bitratenumschaltung (bis 64 Byte). Der Adapter
 *                 (hal/can_mcp2518fd) uebersetzt ihn in CANFDMessage und zurueck,
 *                 can/signale packt und entpackt ihn.
 * Besitzer-Task:  task_anwendung.
 * Schnittstelle:  reine Struktur -- deshalb hostfaehig, obwohl sie in hal/ liegt.
 *                 Rahmen mit 29-Bit-Kennung reicht der Adapter nicht weiter.
 * Zeitverhalten:  -
 * Quellen:        docs/entwurf/stufe-2a.md, Abschnitt 2.4; FD: docs/entwurf/stufe-3.md, 3.
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstdint>

inline constexpr uint8_t CAN_FRAME_CLASSIC_BYTE = 8;
inline constexpr uint8_t CAN_FRAME_MAX_BYTE     = 64;

struct CanFrame {
    uint32_t id                        = 0;
    uint8_t  laenge                    = 0;
    bool     fd                        = false;  /* FD mit Bitratenumschaltung, sonst Classic */
    uint8_t  daten[CAN_FRAME_MAX_BYTE] = {};
};

/* Zeitstempel eines Rahmens vom Controller, nur FD-faehige Builds (docs/entwurf/stufe-3.md, 2.6 und 18): Empfang aus
 * dem RX-Objekt, Senden aus der Transmit Event FIFO. CanFrame bleibt ohne Zeitfeld -- sonst wuechsen Empfangspuffer
 * und Kopien auch in den Classic-Builds. */
enum class CanFormat : uint8_t { classic, fd, fd_brs };
enum class CanRichtung : uint8_t { rx, tx };

struct CanStempel {
    uint32_t    t_us     = 0;  /* Time Base Counter am Abtastpunkt des SOF */
    uint32_t    id       = 0;  /* UINT32_MAX: 29-Bit-Kennung oder Remote-Rahmen */
    uint32_t    seq      = 0;  /* nur tx: SEQ aus der TEF */
    uint8_t     laenge   = 0;
    CanFormat   format   = CanFormat::classic;
    CanRichtung richtung = CanRichtung::rx;
};
