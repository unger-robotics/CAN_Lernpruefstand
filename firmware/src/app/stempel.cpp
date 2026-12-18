/* Stempel von L1 -- Schnittstelle: stempel.h. */
#include "stempel.h"

#include "../can/signale.h"
#include "zustand.h"

namespace {

uint32_t bis8(uint32_t wert)
{
    return signale_saettigen(wert, UINT8_MAX);
}

LogSatz satz(LogTyp typ, uint32_t t_ms, uint32_t a, uint32_t b, uint32_t c, uint32_t d)
{
    LogSatz s;
    s.typ  = typ;
    s.t_ms = t_ms;
    s.a    = a;
    s.b    = b;
    s.c    = c;
    s.d    = d;
    return s;
}

} // namespace

void stempel_druck(Stempel &s, uint8_t zaehler, const TickLage &druck)
{
    s.druck          = druck;
    s.druck_zaehler  = zaehler;
    s.quittung_offen = false;
}

void stempel_befehl(Stempel &s, uint8_t zaehler, const TickLage &empfang, const TickLage &geschrieben, bool schleife)
{
    s.empfang        = empfang;
    s.geschrieben    = geschrieben;
    s.befehl_zaehler = zaehler;
    s.befehl_offen   = !schleife;
}

/* Schleife: a Zaehler | Ticks bis Empfang << 8 | Ticks bis Quittung << 16, b Druck,
 * c Empfang | ledcWrite << 16 (je gesaettigt auf 65 535 us), d Quittung -- wie bis Stufe 2a. */
bool stempel_quittung(Stempel &s, uint8_t zaehler, const TickLage &quittung, bool schleife, uint32_t t_ms,
                      LogSatz &aus)
{
    if (schleife) {
        if (zaehler != s.befehl_zaehler) {
            return false;
        }
        const uint32_t bis_empfang  = bis8(s.empfang.tick - s.druck.tick);
        const uint32_t bis_quittung = bis8(quittung.tick - s.empfang.tick);
        aus = satz(LogTyp::stempel_l1, t_ms, zaehler | bis_empfang << 8 | bis_quittung << 16, s.druck.us,
                   signale_saettigen(s.empfang.us, UINT16_MAX) | signale_saettigen(s.geschrieben.us, UINT16_MAX) << 16,
                   quittung.us);
        return true;
    }
    if (zaehler == s.druck_zaehler) {
        s.quittung       = quittung;
        s.quittung_offen = true;
    }
    return false;
}

uint32_t stempel_tickende(Stempel &s, uint32_t rx, uint32_t tx, uint32_t ende_us, uint32_t t_ms, LogSatz *saetze)
{
    const uint32_t rahmen = bis8(rx) << 16 | bis8(tx) << 24;
    uint32_t       n      = 0;
    if (s.quittung_offen) {
        saetze[n++] = satz(LogTyp::stempel_druck, t_ms, s.druck_zaehler | bis8(s.quittung.tick - s.druck.tick) << 8 | rahmen,
                           s.druck.us, s.quittung.us, ende_us);
        s.quittung_offen = false;
    }
    if (s.befehl_offen) {
        saetze[n++] = satz(LogTyp::stempel_befehl, t_ms, s.befehl_zaehler | rahmen, s.empfang.us, s.geschrieben.us,
                           ende_us);
        s.befehl_offen = false;
    }
    return n;
}
