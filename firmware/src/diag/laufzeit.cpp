/* Laufzeitmessung -- Schnittstelle: laufzeit.h. */
#include "laufzeit.h"

static void max_setzen(uint32_t &ziel, uint32_t wert)
{
    if (wert > ziel) {
        ziel = wert;
    }
}

static uint8_t saettigen(uint32_t wert)
{
    return wert > UINT8_MAX ? UINT8_MAX : static_cast<uint8_t>(wert);
}

void laufzeit_tick(Laufzeit &lauf, uint32_t tick_us, uint32_t jetzt_ms, bool gewartet, bool zeitlimit)
{
    ++lauf.ticks;
    lauf.tick_ms = jetzt_ms;
    lauf.tick_rx = 0;
    lauf.tick_tx = 0;
    if (!gewartet) {
        ++lauf.tick_ohne_warten;
        lauf.ohne_warten_ms = jetzt_ms;
    }
    if (zeitlimit) {
        ++lauf.tick_zeitlimit;
    }
    if (!lauf.gestartet) {
        lauf.gestartet       = true;
        lauf.letzter_tick_us = tick_us;
        lauf.sekunde_ms      = jetzt_ms;
        return;
    }
    const uint32_t abstand    = tick_us - lauf.letzter_tick_us;
    const uint32_t soll       = TICK_MS * 1000U;
    const uint32_t abweichung = abstand > soll ? abstand - soll : soll - abstand;
    lauf.letzter_tick_us      = tick_us;
    max_setzen(lauf.tick_max_us, abweichung);
    max_setzen(lauf.tick_lauf_us, abweichung);
    verteilung_eintragen(lauf.abstaende, abstand);

    if (abstand > TICK_VERFEHLT_US) {
        ++lauf.tick_verfehlt;
        lauf.rueckstand_us += abstand - soll;
    } else if (abstand >= TICK_FRUEH_US) {
        lauf.rueckstand_us = 0; /* im Takt: nichts mehr aufzuholen */
    } else if (lauf.rueckstand_us > 0) {
        ++lauf.tick_frueh_eigen; /* der Takt holt die Verspaetung auf */
        const uint32_t vorlauf = soll - abstand;
        lauf.rueckstand_us     = vorlauf < lauf.rueckstand_us ? lauf.rueckstand_us - vorlauf : 0;
    } else {
        ++lauf.tick_frueh_fremd; /* vor dem Takt gestartet -- der naechste Abstand wird lang */
    }

    if (jetzt_ms - lauf.sekunde_ms >= 1000) {
        lauf.tick_max_us_1s      = lauf.tick_lauf_us;
        lauf.anwendung_max_us_1s = lauf.anwendung_lauf_us;
        lauf.tick_lauf_us        = 0;
        lauf.anwendung_lauf_us   = 0;
        lauf.sekunde_ms          = jetzt_ms;
    }
}

TickLage laufzeit_lage(const Laufzeit &lauf, uint32_t t_us)
{
    TickLage lage;
    lage.tick = lauf.ticks;
    lage.us   = t_us - lauf.letzter_tick_us;
    return lage;
}

void laufzeit_rahmen(Laufzeit &lauf, uint32_t rx, uint32_t tx)
{
    lauf.tick_rx = saettigen(rx);
    lauf.tick_tx = saettigen(tx);
}

/* Bei gleicher Dauer bleibt der erste Tick stehen. */
void laufzeit_arbeit(Laufzeit &lauf, uint32_t dauer_us)
{
    if (dauer_us > lauf.anwendung_max_us) {
        lauf.anwendung_max_us = dauer_us;
        lauf.anwendung_max_ms = lauf.tick_ms;
        lauf.anwendung_max_rx = lauf.tick_rx;
        lauf.anwendung_max_tx = lauf.tick_tx;
    }
    max_setzen(lauf.anwendung_lauf_us, dauer_us);
}

void laufzeit_diag(Laufzeit &lauf, uint32_t dauer_us)
{
    max_setzen(lauf.diag_max_us, dauer_us);
}
