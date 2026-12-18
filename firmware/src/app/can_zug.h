/* Mitschnitt und Sende-Zug am Knoten -- nur FD-faehige Builds (Stufe 3).
 *
 * Zweck:          traegt je Tick die Stempel der empfangenen Rahmen und die Eintraege der Transmit Event
 *                 FIFO in den Mitschnitt ein (diag/mitschnitt), fuehrt den Sende-Zug der Befehle z und k
 *                 (diag/sendezug) und zaehlt TEF, SEQ-Luecken und Zug-Rahmen. docs/entwurf/stufe-3.md, 18.5.
 * Besitzer-Task:  task_anwendung schreibt (can_zug_tef_holen, _empfangen, _befehl, _tick, _zuruecksetzen); task_http
 *                 liest nur Kopien unter einem Spinlock (can_zug_lesen, can_zug_mitschnitt) -- ohne SPI.
 * Schnittstelle:  Zug-Rahmen (0x7AA, 0x7AB) zaehlt app/can_knoten nicht in rx; hier heissen sie zug_rx.
 *                 Der Zug geht am Deckel CAN_TX_JE_TICK vorbei, ein Messbefehl wie die Flut.
 * Zeitverhalten:  je Tick ohne TEF-Eintrag ein digitalRead(); je TEF-Eintrag drei bis vier SPI-Transaktionen
 *                 [Einschaetzung]. Der Tick des Zugs schreibt 8 Objekte, rund 8 x 150 us [Einschaetzung nach
 *                 docs/entwurf/stufe-2a.md:410] -- tick_verfehlt +1 je Zug ist erwartet.
 * Quellen:        MCP2518FD DS20006027B: TEF S. 46, 48, 68; TBC S. 32-33.
 */
#pragma once

#include <cstdint>

#include "../diag/mitschnitt.h"
#include "../hal/can_frame.h"
#include "zustand.h"

struct ZugStand {
    uint32_t nr           = 0;      /* laufende Nummer; 0 = noch keiner */
    bool     wartet       = false;  /* angenommen, noch nicht eingereiht (Sende-FIFO nicht leer) */
    bool     laeuft       = false;  /* eingereiht, TEF-Eintraege stehen aus */
    bool     zeit         = false;  /* nach CAN_ZUG_ZEITLIMIT_MS abgebrochen */
    bool     fd           = false;  /* FD mit BRS, sonst Classic */
    uint8_t  laenge       = 0;
    uint32_t id           = 0;
    uint32_t start_ms     = 0;      /* Auftrag, ab dem Einreihen dessen Zeit */
    uint32_t t_auftrag_us = 0;      /* Time Base Counter unmittelbar vor dem Einreihen */
    uint32_t gesendet     = 0;      /* eingereiht */
    uint32_t tef          = 0;      /* TEF-Eintraege dieses Zugs */
};

struct StempelZaehler {
    uint32_t mitschnitt    = 0;  /* Eintraege seit dem letzten Leeren */
    uint32_t tef_gelesen   = 0;
    uint32_t tef_ueberlauf = 0;  /* TEFOVIF seit begin() */
    uint32_t seq_luecken   = 0;  /* SEQ der TEF nicht fortlaufend: ein Rahmen ohne Eintrag */
    uint32_t zug_tx        = 0;  /* Zug-Rahmen eingereiht */
    uint32_t zug_rx        = 0;  /* Zug-Rahmen empfangen -- vom Partner, in der Schleife auch die eigenen */
};

/* Schritt 1, vor can_hal_empfangen(): die TEF leeren und in den Mitschnitt. Davor, weil der Empfang Rahmen aus dem
 * Treiberpuffer ins Sende-FIFO nachschiebt -- kam er zuerst, lief die TEF nach einem Zug in der Schleife ueber
 * (T-L12 B2, docs/entwurf/stufe-3.md 19). */
void can_zug_tef_holen();

/* Schritt 1, nach can_hal_empfangen(): die Stempel der n Rahmen in den Mitschnitt. */
void can_zug_empfangen(const CanFrame rahmen[], uint32_t n);

/* Befehl can_zug: kurz = 8 Byte, sonst Classic 8 bzw. FD 64; fd = aktuelles Format. */
Ergebnis can_zug_befehl(bool kurz, bool fd, bool bereit, uint32_t jetzt_ms);

/* Schritt 5, vor dem Zyklussender: Zug einreihen, sobald das Sende-FIFO leer ist; Ende erkennen. */
void can_zug_tick(uint32_t jetzt_ms);

/* Nach jedem Modus- und Formatwechsel: Configuration leert die FIFOs und die TEF (FRESET, S. 46). */
void can_zug_zuruecksetzen();

/* task_http: Kopien. */
void     can_zug_lesen(ZugStand &zug, StempelZaehler &zaehler);
uint32_t can_zug_mitschnitt(MitschnittEintrag aus[], uint32_t max); /* geordnet, aelteste zuerst */
