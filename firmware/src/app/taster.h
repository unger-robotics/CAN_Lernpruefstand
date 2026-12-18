/* Taster-Automat -- zeitbasierte Entprellung und Prell-Historie des Tasters an D1.
 *
 * Zweck:          aus dem Rohpegel je Tick und dem Flankenzaehler der ISR die
 *                 entprellten Flanken, Betaetigungen, Druckdauer und den
 *                 Ringpuffer der letzten Flanken bilden. Automat:
 *                 docs/entwurf/architektur.md, Abschnitt 6.1.
 * Besitzer-Task:  task_anwendung (Stufe 1 bis C5: loop()) -- einziger Schreiber.
 * Schnittstelle:  taster_tick() je Tick; Zeit, Rohpegel und Zaehlerstand der ISR
 *                 kommen als Parameter. Kein millis(), kein digitalRead().
 * Zeitverhalten:  konstant [erwartet: wenige Mikrosekunden].
 * Quellen:        Entprellung und Rohflanken wie README.md, Abschnitt "Rohflanken".
 * Hostfaehig:     ja, kein Arduino.h.
 */
#pragma once

#include <cstdint>

#include "../konfig/parameter.h"

enum class Flanke : uint8_t { keine, gedrueckt, losgelassen };

struct TasterEreignis {
    uint32_t nr         = 0;
    uint32_t t_ms       = 0;
    bool     gedrueckt  = false;
    uint32_t rohflanken = 0;
    uint32_t dauer_ms   = 0;  /* nur beim Loslassen */
};

struct Taster {
    bool           roh_gedrueckt     = false;
    uint32_t       roh_seit_ms       = 0;
    bool           gedrueckt         = false;  /* entprellt */
    uint32_t       gedrueckt_seit_ms = 0;
    uint32_t       betaetigungen     = 0;
    uint32_t       flanken_bisher    = 0;
    TasterEreignis ereignisse[EREIGNIS_ANZAHL];
    uint32_t       ereignis_nr       = 0;  /* fortlaufend ab 1 */
};

/* Ein neuer Zustand gilt erst, wenn der Rohpegel ENTPRELL_MS lang unveraendert
 * stand. rohflanken ist der Zaehlerstand der ISR; seine Differenz zwischen zwei
 * entprellten Flanken zeigt, wie stark der Taster prellt. Jede Flanke landet
 * mit fortlaufender nr im Ringpuffer. */
Flanke taster_tick(Taster &taster, bool roh_gedrueckt, uint32_t jetzt_ms, uint32_t rohflanken);

/* Rohpegel weicht vom entprellten Zustand ab, oder er steht noch keine
 * ENTPRELL_MS -- dann laeuft keine Pegelprobe. */
bool entprellung_offen(const Taster &taster, uint32_t jetzt_ms);

/* Das zuletzt abgelegte Ereignis; vor der ersten Flanke ein leeres. */
const TasterEreignis &taster_letztes(const Taster &taster);

/* Wie viele Ereignisse der Ringpuffer haelt, und das k-te davon, aeltestes zuerst. */
uint32_t              taster_ereignis_anzahl(const Taster &taster);
const TasterEreignis &taster_ereignis(const Taster &taster, uint32_t k);
