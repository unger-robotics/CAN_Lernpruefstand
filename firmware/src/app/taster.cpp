/* Taster-Automat -- Schnittstelle und Automat: taster.h. */
#include "taster.h"

static const uint32_t PUFFER = static_cast<uint32_t>(EREIGNIS_ANZAHL);

/* Ringpuffer fuer die Prell-Historie im Dashboard; nr zaehlt fortlaufend, damit
 * die Seite erkennt, was neu ist und was ihr entgangen ist. */
static void ereignis_merken(Taster &taster, uint32_t jetzt_ms, bool gedrueckt_neu,
                            uint32_t geprellt, uint32_t dauer_ms)
{
    const uint32_t  nr = ++taster.ereignis_nr;
    TasterEreignis &e  = taster.ereignisse[(nr - 1) % PUFFER];
    e.nr               = nr;
    e.t_ms             = jetzt_ms;
    e.gedrueckt        = gedrueckt_neu;
    e.rohflanken       = geprellt;
    e.dauer_ms         = dauer_ms;
}

Flanke taster_tick(Taster &taster, bool roh_gedrueckt, uint32_t jetzt_ms, uint32_t rohflanken)
{
    if (roh_gedrueckt != taster.roh_gedrueckt) {
        taster.roh_gedrueckt = roh_gedrueckt;
        taster.roh_seit_ms   = jetzt_ms;
        return Flanke::keine;
    }
    if (roh_gedrueckt == taster.gedrueckt || jetzt_ms - taster.roh_seit_ms < ENTPRELL_MS) {
        return Flanke::keine;
    }

    taster.gedrueckt        = roh_gedrueckt;
    const uint32_t geprellt = rohflanken - taster.flanken_bisher;
    taster.flanken_bisher   = rohflanken;

    if (taster.gedrueckt) {
        ++taster.betaetigungen;
        taster.gedrueckt_seit_ms = jetzt_ms;
        ereignis_merken(taster, jetzt_ms, true, geprellt, 0);
        return Flanke::gedrueckt;
    }
    ereignis_merken(taster, jetzt_ms, false, geprellt, jetzt_ms - taster.gedrueckt_seit_ms);
    return Flanke::losgelassen;
}

bool entprellung_offen(const Taster &taster, uint32_t jetzt_ms)
{
    return taster.roh_gedrueckt != taster.gedrueckt || jetzt_ms - taster.roh_seit_ms < ENTPRELL_MS;
}

const TasterEreignis &taster_letztes(const Taster &taster)
{
    const uint32_t nr = taster.ereignis_nr;
    return taster.ereignisse[nr == 0 ? 0 : (nr - 1) % PUFFER];
}

uint32_t taster_ereignis_anzahl(const Taster &taster)
{
    return taster.ereignis_nr < PUFFER ? taster.ereignis_nr : PUFFER;
}

const TasterEreignis &taster_ereignis(const Taster &taster, uint32_t k)
{
    const uint32_t anzahl = taster_ereignis_anzahl(taster);
    const uint32_t nr     = taster.ereignis_nr - anzahl + 1 + k;
    return taster.ereignisse[(nr - 1) % PUFFER];
}
