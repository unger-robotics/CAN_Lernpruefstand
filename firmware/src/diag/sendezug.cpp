/* Sende-Zug -- Schnittstelle: sendezug.h. */
#include "sendezug.h"

namespace {

constexpr uint16_t CRC15_POLYNOM = 0x4599;
constexpr uint32_t STOPF_GRENZE  = 5;         /* nach 5 gleichen Bits ein Stopfbit mit dem Gegenwert */
constexpr uint32_t SEQ_MASKE     = 0x7FFFFF;  /* SEQ[22:0] der TEF (DS20006027B, S. 68) */

/* Das Stopfbit beginnt selbst einen neuen Lauf. */
struct Stopfer {
    uint8_t  letzt = 2;  /* 2: noch kein Bit */
    uint32_t lauf  = 0;
    uint32_t bits  = 0;  /* eingefuegte Stopfbits */

    void bit(uint8_t b)
    {
        if (b == letzt) {
            ++lauf;
        } else {
            letzt = b;
            lauf  = 1;
        }
        if (lauf == STOPF_GRENZE) {
            ++bits;
            letzt = static_cast<uint8_t>(1U - b);
            lauf  = 1;
        }
    }
};

struct Crc15 {
    uint16_t wert = 0;

    void bit(uint8_t b)
    {
        const uint32_t w   = wert;
        const bool     neu = (b ^ ((w >> 14) & 1U)) != 0;
        wert               = static_cast<uint16_t>((w << 1) & 0x7FFFU);
        if (neu) {
            wert = static_cast<uint16_t>(wert ^ CRC15_POLYNOM);
        }
    }
};

/* n Bits von wert, MSB zuerst. */
template <typename F>
void bits_von(uint32_t wert, uint32_t n, F &&f)
{
    for (uint32_t i = n; i > 0; --i) {
        f(static_cast<uint8_t>((wert >> (i - 1)) & 1U));
    }
}

uint8_t dlc(uint8_t laenge)
{
    switch (laenge) {
    case 12: return 9;
    case 16: return 10;
    case 20: return 11;
    case 24: return 12;
    case 32: return 13;
    case 48: return 14;
    case 64: return 15;
    default: return laenge <= 8 ? laenge : 15;
    }
}

} // namespace

uint32_t sendezug_id(uint8_t knoten_nr)
{
    return knoten_nr == 1 ? SENDEZUG_ID_A : SENDEZUG_ID_B;
}

bool sendezug_kennung(uint32_t id)
{
    return id == SENDEZUG_ID_A || id == SENDEZUG_ID_B;
}

CanFrame sendezug_frame(uint32_t id, bool fd, uint8_t laenge)
{
    CanFrame      f;
    const uint8_t hoechst = fd ? CAN_FRAME_MAX_BYTE : CAN_FRAME_CLASSIC_BYTE;
    f.id                  = id;
    f.fd                  = fd;
    f.laenge              = laenge > hoechst ? hoechst : laenge;
    for (uint8_t i = 0; i < f.laenge; ++i) {
        f.daten[i] = SENDEZUG_MUSTER;
    }
    return f;
}

uint16_t sendezug_crc15(const uint8_t daten[], uint32_t n)
{
    Crc15 crc;
    for (uint32_t i = 0; i < n; ++i) {
        bits_von(daten[i], 8, [&](uint8_t b) { crc.bit(b); });
    }
    return crc.wert;
}

/* Feldfolge Classic: SOF, Kennung 11, RTR, IDE, r0, DLC 4, Daten, CRC 15 -- bis hier gestopft --, dann
 * CRC-Begrenzer, ACK, ACK-Begrenzer, EOF 7, Pause 3. FD: SOF, Kennung 11, RRS, IDE, FDF, res, BRS, ESI,
 * DLC 4, Daten -- bis hier gestopft --, Stuff-Count 4, CRC 17/21 mit festen Stopfbits, CRC-Begrenzer, dann
 * nominal ACK, ACK-Begrenzer, EOF 7, Pause 3. Stopfbits, die ein Bit vor BRS ausloest, laufen nominal. */
SendezugBits sendezug_bits(bool fd, uint32_t id, const uint8_t daten[], uint8_t laenge)
{
    SendezugBits b;
    Stopfer      stopfer;
    if (!fd) {
        const uint8_t n = laenge <= 8 ? laenge : 8;
        Crc15         crc;
        const auto    roh = [&](uint8_t bit) {
            stopfer.bit(bit);
            crc.bit(bit);
        };
        roh(0);
        bits_von(id, 11, roh);
        roh(0);
        roh(0);
        roh(0);
        bits_von(n, 4, roh);
        for (uint8_t i = 0; i < n; ++i) {
            bits_von(daten[i], 8, roh);
        }
        bits_von(crc.wert, 15, [&](uint8_t bit) { stopfer.bit(bit); });
        b.nominal = 19 + 8U * n + 15 + stopfer.bits + 3 + 7 + 3;
        return b;
    }
    const auto bit = [&](uint8_t x) { stopfer.bit(x); };
    bit(0);
    bits_von(id, 11, bit);
    bit(0); /* RRS */
    bit(0); /* IDE */
    bit(1); /* FDF */
    bit(0); /* res */
    const uint32_t stopf_nominal = stopfer.bits;
    bit(1); /* BRS */
    bit(0); /* ESI */
    const uint8_t code = dlc(laenge);
    bits_von(code, 4, bit);
    static constexpr uint8_t LAENGE[16] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64};
    const uint8_t            n          = LAENGE[code];
    for (uint8_t i = 0; i < n; ++i) {
        bits_von(daten[i], 8, bit);
    }
    const uint32_t crc_bits  = n > 16 ? 21 : 17;
    const uint32_t fest_bits = n > 16 ? 7 : 6;
    b.nominal                = 16 + stopf_nominal + 1 + 2 + 7 + 3;
    b.daten                  = 1 + 4 + 8U * n + (stopfer.bits - stopf_nominal) + 4 + crc_bits + fest_bits + 1;
    return b;
}

uint32_t sendezug_dauer_ns(SendezugBits b, uint32_t t_nom_ns, uint32_t t_daten_ns)
{
    return b.nominal * t_nom_ns + b.daten * t_daten_ns;
}

SendezugErgebnis sendezug_auswerten(const MitschnittEintrag geordnet[], uint32_t n, uint32_t id, uint32_t t_auftrag_us)
{
    SendezugErgebnis e;
    bool             gesehen     = false;
    uint32_t         vorher_t    = 0;
    uint32_t         vorher_seq  = 0;
    uint32_t         offen_fremd = 0;
    uint32_t         k           = 0; /* laufende Kette */
    uint32_t         k_min       = 0;
    uint32_t         k_max       = 0;
    uint32_t         k_summe     = 0;
    const auto       abschliessen = [&]() {
        if (k > e.kette) {
            e.kette    = k;
            e.min_us   = k_min;
            e.max_us   = k_max;
            e.summe_us = k_summe;
        }
    };
    for (uint32_t i = 0; i < n; ++i) {
        const CanStempel &s = geordnet[i].s;
        if (mitschnitt_vor(s.t_us, t_auftrag_us)) {
            continue;
        }
        const bool kennung = s.id == id;
        if (!kennung || s.richtung != CanRichtung::tx) {
            if (gesehen && !kennung) {
                ++offen_fremd;
            }
            continue;
        }
        ++e.tef;
        if (!gesehen) {
            gesehen      = true;
            e.bis_sof_us = s.t_us - t_auftrag_us;
            k            = 1;
        } else {
            const uint32_t abstand = s.t_us - vorher_t;
            const bool     folge   = ((vorher_seq + 1U) & SEQ_MASKE) == (s.seq & SEQ_MASKE);
            if (!folge) {
                ++e.seq_luecken;
            }
            e.fremd += offen_fremd;
            if (folge && offen_fremd == 0) {
                k_min = k == 1 || abstand < k_min ? abstand : k_min;
                k_max = abstand > k_max ? abstand : k_max;
                k_summe += abstand;
                ++k;
            } else {
                abschliessen();
                k       = 1;
                k_min   = 0;
                k_max   = 0;
                k_summe = 0;
            }
        }
        offen_fremd = 0;
        vorher_t    = s.t_us;
        vorher_seq  = s.seq;
    }
    if (gesehen) {
        abschliessen();
    }
    e.mittel_ns = e.kette > 1 ? static_cast<uint32_t>(static_cast<uint64_t>(e.summe_us) * 1000U / (e.kette - 1)) : 0;
    return e;
}

SendezugTrennung sendezug_trennen(SendezugBits lang, uint32_t lang_ns, SendezugBits kurz, uint32_t kurz_ns)
{
    SendezugTrennung t;
    if (lang.nominal != kurz.nominal || kurz.nominal == 0 || lang.daten <= kurz.daten || lang_ns <= kurz_ns) {
        return t;
    }
    const uint64_t daten_ps = static_cast<uint64_t>(lang_ns - kurz_ns) * 1000U / (lang.daten - kurz.daten);
    const uint64_t kurz_ps  = static_cast<uint64_t>(kurz_ns) * 1000U;
    const uint64_t anteil   = daten_ps * kurz.daten;
    if (anteil >= kurz_ps) {
        return t;
    }
    t.gueltig    = true;
    t.t_daten_ps = static_cast<uint32_t>(daten_ps);
    t.t_nom_ps   = static_cast<uint32_t>((kurz_ps - anteil) / kurz.nominal);
    return t;
}
