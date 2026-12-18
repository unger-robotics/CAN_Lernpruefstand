/* Laufzeitmessung -- Tick-Abweichung, verfehlte und fruehe Ticks, Dauer der Arbeit.
 *
 * Zweck:          die Zahlen zu LNFA-06 und LNFA-07: wie genau haelt task_anwendung
 *                 den 1-ms-Takt, wie lange arbeitet ein Tick, wie lange eine
 *                 Pegelprobe -- je seit Start und fuer die letzte volle Sekunde.
 *                 Dazu, woher ein verfehlter Tick kommt (docs/entwurf/stufe-2a.md,
 *                 4.1): die Abstaende als Verteilung, fruehe Ticks getrennt gezaehlt.
 *                 Und wann die Ausreisser fielen (4.3): Laufzeit des letzten Ticks
 *                 ohne Warten und des Ticks mit der laengsten Arbeit, samt dessen Rahmen.
 * Besitzer-Task:  task_anwendung (einziger Schreiber, im Zustand).
 * Schnittstelle:  reine Rechnung auf Laufzeit; Zeiten als Parameter. Die Abweichung
 *                 ist der Betrag |Abstand - 1000 us| -- ein spaeter Tick zieht einen
 *                 fruehen nach sich (der Takt holt auf), beide zaehlen gleich.
 *                 Frueh "eigen" heisst: die Verspaetung verfehlter Ticks ist noch nicht
 *                 aufgeholt, die Task holt sie nach. Frueh "fremd": nichts aufzuholen --
 *                 dann startete etwas anderes die Task vor ihrem Takt, und erst der
 *                 naechste Abstand wird zu lang. Ein Abstand im Takt loescht den Rueckstand.
 *                 "Ohne Warten" zaehlt Ticks, bei deren Eintritt der Weckruf schon
 *                 anstand: der Tick davor arbeitete ueber den naechsten Alarm des Timers
 *                 hinaus (4.2). "Zeitlimit" zaehlt Ticks, die das Zeitlimit statt des
 *                 Weckrufs startete -- der Timer schweigt oder kam zu spaet.
 *                 Die Rahmen eines Ticks meldet nur app/can_knoten; in solo bleiben sie 0.
 * Zeitverhalten:  konstant.
 * Quellen:        Auftrag 7.6; Grenzen LNFA-06 (Jitter <= 0,2 ms, max <= 1 ms).
 * Hostfaehig:     ja, Abhaengigkeiten nur konfig/parameter.h und diag/latenz.h.
 */
#pragma once

#include <cstdint>

#include "../konfig/parameter.h"
#include "latenz.h"

struct Laufzeit {
    uint32_t   tick_max_us         = 0;  /* groesste Abweichung vom Takt, seit Start */
    uint32_t   tick_max_us_1s      = 0;  /* dasselbe fuer die letzte volle Sekunde */
    uint32_t   tick_verfehlt       = 0;  /* Abstaende ueber TICK_VERFEHLT_US */
    uint32_t   tick_frueh_eigen    = 0;  /* Abstaende unter TICK_FRUEH_US, solange ein Rueckstand besteht */
    uint32_t   tick_frueh_fremd    = 0;  /* Abstaende unter TICK_FRUEH_US ohne Rueckstand */
    uint32_t   tick_ohne_warten    = 0;  /* Ticks, bei deren Eintritt der Weckruf schon anstand */
    uint32_t   tick_zeitlimit      = 0;  /* Ticks, die das Zeitlimit statt des Weckrufs startete */
    uint32_t   ticks               = 0;  /* Ticks seit Start; der erste hat die Nummer 1 */
    Verteilung abstaende;                /* Abstaende zweier Ticks, seit Start */
    uint32_t   ohne_warten_ms      = 0;  /* Laufzeit des letzten Ticks ohne Warten */
    uint32_t   anwendung_max_us    = 0;  /* laengste Arbeit eines Ticks, seit Start */
    uint32_t   anwendung_max_us_1s = 0;
    uint32_t   anwendung_max_ms    = 0;  /* Laufzeit des Ticks mit der laengsten Arbeit */
    uint8_t    anwendung_max_rx    = 0;  /* seine Rahmen, gesaettigt */
    uint8_t    anwendung_max_tx    = 0;
    uint32_t   diag_max_us         = 0;  /* laengste Pegelprobe */
    uint32_t   tick_lauf_us        = 0;
    uint32_t   anwendung_lauf_us   = 0;
    uint32_t   sekunde_ms          = 0;
    uint32_t   tick_ms             = 0;  /* Laufzeit des laufenden Ticks */
    uint8_t    tick_rx             = 0;  /* Rahmen des laufenden Ticks, gesaettigt */
    uint8_t    tick_tx             = 0;
    uint32_t   letzter_tick_us     = 0;  /* Beginn des laufenden Ticks */
    uint32_t   rueckstand_us       = 0;  /* Verspaetung verfehlter Ticks, noch nicht aufgeholt */
    bool       gestartet           = false;
};

/* Wo ein Zeitstempel im laufenden Tick liegt: dessen Nummer und der Abstand von
 * seinem Beginn -- in Stufe 2 fuer die Stempel von L1. */
struct TickLage {
    uint32_t tick = 0;
    uint32_t us   = 0;
};

/* Am Anfang jedes Ticks; gewartet und zeitlimit meldet hal/weckruf. */
void laufzeit_tick(Laufzeit &lauf, uint32_t tick_us, uint32_t jetzt_ms, bool gewartet = true,
                   bool zeitlimit = false);

/* Im Tick, mit einem Zeitstempel aus diesem Tick. */
TickLage laufzeit_lage(const Laufzeit &lauf, uint32_t t_us);

/* Im Tick vor laufzeit_arbeit(): so viele Rahmen hat er gelesen und gesendet (Stufe 2). */
void laufzeit_rahmen(Laufzeit &lauf, uint32_t rx, uint32_t tx);

/* Am Ende jedes Ticks, mit der Dauer seiner Arbeit. */
void laufzeit_arbeit(Laufzeit &lauf, uint32_t dauer_us);

/* Mit der Dauer jeder uebernommenen oder verworfenen Pegelprobe. */
void laufzeit_diag(Laufzeit &lauf, uint32_t dauer_us);
