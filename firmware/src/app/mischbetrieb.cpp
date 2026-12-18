/* Mischbetrieb Classic/FD -- Schnittstelle: mischbetrieb.h. */
#include "mischbetrieb.h"

#include "../konfig/parameter.h"

MischUebergang mischbetrieb_hinweis(Mischbetrieb &m, uint32_t jetzt_ms)
{
    m.zuletzt_ms = jetzt_ms;
    if (m.erkannt) {
        ++m.hinweise;
        return MischUebergang::keiner;
    }
    m.erkannt  = true;
    m.seit_ms  = jetzt_ms;
    m.hinweise = 1;
    ++m.anzahl;
    return MischUebergang::beginn;
}

MischUebergang mischbetrieb_tick(Mischbetrieb &m, uint32_t jetzt_ms)
{
    if (!m.erkannt || jetzt_ms - m.zuletzt_ms < PARTNER_TIMEOUT_MS) {
        return MischUebergang::keiner;
    }
    m.erkannt = false;
    return MischUebergang::ende;
}

void mischbetrieb_zuruecksetzen(Mischbetrieb &m)
{
    m = Mischbetrieb{};
}
