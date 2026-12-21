/* Mitschnitt -- Schnittstelle: mitschnitt.h. */
#include "mitschnitt.h"

void mitschnitt_leeren(Mitschnitt &m)
{
    m = Mitschnitt{};
}

void mitschnitt_eintragen(Mitschnitt &m, const CanStempel &s)
{
    MitschnittEintrag &e = m.e[m.geschrieben % CAN_MITSCHNITT_ANZAHL];
    ++m.geschrieben;
    e.s  = s;
    e.nr = m.geschrieben;
}

bool mitschnitt_vor(uint32_t a_us, uint32_t b_us)
{
    return static_cast<int32_t>(a_us - b_us) < 0;
}

static bool frueher(const MitschnittEintrag &a, const MitschnittEintrag &b)
{
    if (a.s.t_us != b.s.t_us) {
        return mitschnitt_vor(a.s.t_us, b.s.t_us);
    }
    return a.nr < b.nr;
}

/* Erst in Ankunftsreihenfolge kopieren, dann Einfuegesortierung: die Eintraege sind fast geordnet. */
uint32_t mitschnitt_ordnen(const Mitschnitt &m, MitschnittEintrag aus[], uint32_t max)
{
    const uint32_t vorhanden = m.geschrieben < CAN_MITSCHNITT_ANZAHL ? m.geschrieben
                                                                     : static_cast<uint32_t>(CAN_MITSCHNITT_ANZAHL);
    const uint32_t n         = vorhanden < max ? vorhanden : max;
    const uint32_t erster    = m.geschrieben - vorhanden; /* nr - 1 des aeltesten Eintrags */
    for (uint32_t i = 0; i < n; ++i) {
        const uint32_t nr = erster + (vorhanden - n) + i;
        aus[i]            = m.e[nr % CAN_MITSCHNITT_ANZAHL];
    }
    for (uint32_t i = 1; i < n; ++i) {
        const MitschnittEintrag x = aus[i];
        uint32_t                j = i;
        while (j > 0 && frueher(x, aus[j - 1])) {
            aus[j] = aus[j - 1];
            --j;
        }
        aus[j] = x;
    }
    return n;
}
