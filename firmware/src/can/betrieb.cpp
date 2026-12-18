/* CAN-Betrieb -- Schnittstelle und Automaten: betrieb.h. */
#include "betrieb.h"

#include <cstddef>

#include "../konfig/parameter.h"
#include "generiert/lab_can.h"

static_assert(static_cast<unsigned>(OPMOD_NORMAL_FD) == LAB_CAN_A_HEARTBEAT_ZUSTAND_NORMAL_FD_CHOICE
                  && static_cast<unsigned>(OPMOD_SLEEP) == LAB_CAN_A_HEARTBEAT_ZUSTAND_SLEEP_CHOICE
                  && static_cast<unsigned>(OPMOD_SCHLEIFE_INTERN) == LAB_CAN_A_HEARTBEAT_ZUSTAND_SCHLEIFE_INTERN_CHOICE
                  && static_cast<unsigned>(OPMOD_NUR_HOEREN) == LAB_CAN_A_HEARTBEAT_ZUSTAND_NUR_HOEREN_CHOICE
                  && static_cast<unsigned>(OPMOD_KONFIGURATION) == LAB_CAN_A_HEARTBEAT_ZUSTAND_KONFIGURATION_CHOICE
                  && static_cast<unsigned>(OPMOD_SCHLEIFE_EXTERN) == LAB_CAN_A_HEARTBEAT_ZUSTAND_SCHLEIFE_EXTERN_CHOICE
                  && static_cast<unsigned>(OPMOD_NORMAL_CLASSIC) == LAB_CAN_A_HEARTBEAT_ZUSTAND_NORMAL_CLASSIC_CHOICE
                  && static_cast<unsigned>(OPMOD_EINGESCHRAENKT) == LAB_CAN_A_HEARTBEAT_ZUSTAND_EINGESCHRAENKT_CHOICE,
              "OPMOD wie die Wertetabelle zustand der DBC");

Fehlerzaehler betrieb_trec(uint32_t trec)
{
    Fehlerzaehler f;
    f.rec     = static_cast<uint8_t>(trec & 0xFFU);
    f.tec     = static_cast<uint8_t>((trec >> 8) & 0xFFU);
    f.ewarn   = (trec & TREC_EWARN) != 0;
    f.rxwarn  = (trec & TREC_RXWARN) != 0;
    f.txwarn  = (trec & TREC_TXWARN) != 0;
    f.rxbp    = (trec & TREC_RXBP) != 0;
    f.txbp    = (trec & TREC_TXBP) != 0;
    f.bus_off = (trec & TREC_BUS_OFF) != 0;
    return f;
}

uint8_t betrieb_opmod(CanModus modus, bool fd)
{
    switch (modus) {
    case CanModus::normal:          return fd ? OPMOD_NORMAL_FD : OPMOD_NORMAL_CLASSIC;
    case CanModus::schleife_extern: return OPMOD_SCHLEIFE_EXTERN;
    case CanModus::schleife_intern: return OPMOD_SCHLEIFE_INTERN;
    }
    return OPMOD_KONFIGURATION;
}

CanModus betrieb_naechster(CanModus modus)
{
    switch (modus) {
    case CanModus::normal:          return CanModus::schleife_extern;
    case CanModus::schleife_extern: return CanModus::schleife_intern;
    case CanModus::schleife_intern: return CanModus::normal;
    }
    return CanModus::normal;
}

bool betrieb_schleife(CanModus modus)
{
    return modus != CanModus::normal;
}

const char *betrieb_modus_name(CanModus modus)
{
    switch (modus) {
    case CanModus::normal:          return "normal";
    case CanModus::schleife_extern: return "schleife_extern";
    case CanModus::schleife_intern: return "schleife_intern";
    }
    return "?";
}

const char *betrieb_modus_text(CanModus modus)
{
    switch (modus) {
    case CanModus::normal:          return "Normal";
    case CanModus::schleife_extern: return "Schleife extern";
    case CanModus::schleife_intern: return "Schleife intern";
    }
    return "?";
}

const char *betrieb_zustand_name(CanZustand zustand)
{
    switch (zustand) {
    case CanZustand::konfig:         return "konfig";
    case CanZustand::normal:         return "normal";
    case CanZustand::eingeschraenkt: return "eingeschraenkt";
    case CanZustand::bus_off:        return "bus_off";
    }
    return "?";
}

const char *betrieb_opmod_name(uint8_t opmod)
{
    static const char *const NAMEN[] = {"normal_fd",       "sleep",         "schleife_intern",
                                        "nur_hoeren",      "konfiguration", "schleife_extern",
                                        "normal_classic",  "eingeschraenkt"};
    const size_t i = opmod;
    return i < sizeof(NAMEN) / sizeof(NAMEN[0]) ? NAMEN[i] : "?";
}

CanZustand betrieb_zustand(bool begin_ok, bool wechsel, uint8_t opmod, uint8_t soll_opmod, uint32_t trec)
{
    if (!begin_ok || wechsel || opmod == OPMOD_KONFIGURATION) {
        return CanZustand::konfig;
    }
    if ((trec & TREC_BUS_OFF) != 0) {
        return CanZustand::bus_off;
    }
    const uint32_t warnung = TREC_EWARN | TREC_RXWARN | TREC_TXWARN | TREC_RXBP | TREC_TXBP;
    if ((trec & warnung) != 0 || opmod == OPMOD_EINGESCHRAENKT || opmod != soll_opmod) {
        return CanZustand::eingeschraenkt;
    }
    return CanZustand::normal;
}

void wechsel_starten(ModusWechsel &w, CanModus start, bool fd)
{
    w         = ModusWechsel{};
    w.modus   = start;
    w.ziel    = start;
    w.fd      = fd;
    w.ziel_fd = fd;
}

bool wechsel_laeuft(const ModusWechsel &w)
{
    return w.phase != WechselPhase::stabil;
}

WechselAktion wechsel_befehl(ModusWechsel &w, uint32_t nr, bool bereit, bool flut, uint32_t jetzt_ms)
{
    if (wechsel_laeuft(w)) {
        return WechselAktion::abgelehnt_laeuft;
    }
    if (!bereit) {
        return WechselAktion::abgelehnt_nicht_bereit;
    }
    if (flut) {
        return WechselAktion::abgelehnt_laeuft;
    }
    w.phase     = WechselPhase::konfig_warten;
    w.ziel      = betrieb_naechster(w.modus);
    w.ziel_fd   = w.fd;
    w.start_ms  = jetzt_ms;
    w.phase_ms  = jetzt_ms;
    w.befehl_nr = nr;
    return WechselAktion::konfig_anfordern;
}

WechselAktion wechsel_format(ModusWechsel &w, uint32_t nr, bool bereit, bool faehig, bool flut, bool ziel_fd,
                             uint32_t jetzt_ms)
{
    if (wechsel_laeuft(w)) {
        return WechselAktion::abgelehnt_laeuft;
    }
    if (!bereit || !faehig) {
        return WechselAktion::abgelehnt_nicht_bereit;
    }
    if (flut) {
        return WechselAktion::abgelehnt_laeuft;
    }
    if (ziel_fd == w.fd) {
        return WechselAktion::fertig_ok;
    }
    w.phase     = WechselPhase::konfig_warten;
    w.ziel      = w.modus;
    w.ziel_fd   = ziel_fd;
    w.start_ms  = jetzt_ms;
    w.phase_ms  = jetzt_ms;
    w.befehl_nr = nr;
    return WechselAktion::konfig_anfordern;
}

WechselAktion wechsel_anlauf(ModusWechsel &w, bool bereit, uint32_t jetzt_ms)
{
    if (!bereit || wechsel_laeuft(w)) {
        return WechselAktion::keine;
    }
    w.phase     = WechselPhase::konfig_warten;
    w.ziel      = w.modus;
    w.ziel_fd   = w.fd;
    w.start_ms  = jetzt_ms;
    w.phase_ms  = jetzt_ms;
    w.befehl_nr = 0;
    w.anlauf    = true;
    return WechselAktion::konfig_anfordern;
}

WechselAktion wechsel_tick(ModusWechsel &w, uint8_t opmod, uint32_t jetzt_ms)
{
    switch (w.phase) {
    case WechselPhase::stabil:
        return WechselAktion::keine;
    case WechselPhase::konfig_warten:
        if (opmod == OPMOD_KONFIGURATION) {
            w.phase    = WechselPhase::ziel_warten;
            w.phase_ms = jetzt_ms;
            return WechselAktion::ziel_anfordern;
        }
        break;
    case WechselPhase::ziel_warten:
        if (opmod == betrieb_opmod(w.ziel, w.ziel_fd)) {
            if (!w.anlauf && w.ziel != w.modus) {
                ++w.wechsel;
            }
            if (!w.anlauf && w.ziel_fd != w.fd) {
                ++w.format_wechsel;
            }
            w.phase  = WechselPhase::stabil;
            w.modus  = w.ziel;
            w.fd     = w.ziel_fd;
            w.anlauf = false;
            return WechselAktion::fertig_ok;
        }
        break;
    }
    if (jetzt_ms - w.phase_ms >= MODUS_PHASE_MS) {
        w.phase   = WechselPhase::stabil;
        w.ziel    = w.modus;
        w.ziel_fd = w.fd;
        w.anlauf  = false;
        ++w.zeitueberschreitungen;
        return WechselAktion::fertig_zeit;
    }
    return WechselAktion::keine;
}
