/* Moduswechsel x und Formatwechsel d -- Schnittstelle: can_wechsel.h. Nur Target, nur CAN-Builds. */
#include "can_wechsel.h"

#include "../hal/can_mcp2518fd.h"
#include "../konfig/knoten.h"
#include "can_intern.h"
#include "flut.h"
#if CAN_FD
#include "can_zug.h"
#endif

using namespace can_intern;

/* x behaelt das Format, d den Modus (can/betrieb). Ein Wechsel bricht die Bilanz einer Flut des Partners
 * ab und pausiert den Zyklussender bis fertig_ok oder fertig_zeit. */
bool can_wechsel_befehl(Zustand &z, const Befehl &befehl, uint32_t jetzt_ms, Ergebnis &ergebnis)
{
    CanBlock           &c       = z.can;
    const bool          flut    = c.flut.laeuft || c.flut.nachlauf;
    const bool          ziel_fd = befehl.wert == 2 ? !c.wechsel.fd : befehl.wert != 0; /* 2: umschalten */
    const WechselAktion aktion  = befehl.typ == BefehlTyp::can_modus
                                      ? wechsel_befehl(c.wechsel, befehl.nr, bereit(z), flut, jetzt_ms)
                                      : wechsel_format(c.wechsel, befehl.nr, bereit(z), KNOTEN_FD, flut, ziel_fd,
                                                       jetzt_ms);
    switch (aktion) {
    case WechselAktion::konfig_anfordern:
        if (flut_partner_abbrechen(z, FlutEnde::moduswechsel, jetzt_ms)) {
            flut_partner_melden(z, FLUT_MELDUNG_ENDE, jetzt_ms); /* vor dem Nullsetzen in fertig_ok */
        }
        zyklus.pausiert = true;
        can_hal_modus_anfordern(OPMOD_KONFIGURATION);
        zustand_pruefen(z, jetzt_ms, false);
        ++z.aenderung_nr;
        return false;
    case WechselAktion::fertig_ok: /* Format schon wie verlangt */
        ergebnis = Ergebnis::ok;
        return true;
    case WechselAktion::abgelehnt_nicht_bereit:
        ergebnis = Ergebnis::nicht_bereit;
        return true;
    default:
        ergebnis = Ergebnis::laeuft_schon;
        return true;
    }
}

/* fertig_ok setzt Partner, Latenz und Zaehler zurueck -- T-L08b vergleicht rx und tx je Modus, T-L12 je
 * Format. */
bool can_wechsel_bearbeiten(Zustand &z, uint32_t jetzt_ms, uint32_t &nr, Ergebnis &ergebnis)
{
    CanBlock      &c       = z.can;
    const CanModus ziel    = c.wechsel.ziel;
    const bool     ziel_fd = c.wechsel.ziel_fd;
    const bool     anlauf  = c.wechsel.anlauf;
    c.opmod                = can_hal_modus_lesen();
    switch (wechsel_tick(c.wechsel, c.opmod, jetzt_ms)) {
    case WechselAktion::ziel_anfordern:
        can_hal_modus_anfordern(betrieb_opmod(c.wechsel.ziel, c.wechsel.ziel_fd));
        return false;
    case WechselAktion::fertig_ok:
        /* Zaehler je Modus: T-L08b vergleicht rx und tx im neuen Modus. */
        kreuz_modus_neu(z.kreuz);
        kreuz_partner_erwarten(z.kreuz, jetzt_ms);
        verteilung_leeren(l1_verteilung);
        verteilung_leeren(rtt_verteilung);
        z.latenz       = LatenzBlock{};
        c.rx           = 0;
        c.tx           = 0;
        c.tx_voll      = 0;
        c.rx_stau      = 0;
        c.rx_fremd     = 0;
        c.rx_format    = 0;
        c.rx_ueberlauf = 0;
        mischbetrieb_zuruecksetzen(c.misch);
        can_hal_ueberlauf_zuruecksetzen();
#if CAN_FD
        can_zug_zuruecksetzen(); /* Configuration leert FIFOs und TEF */
#endif
        zyklus.fd = c.wechsel.fd;
        zyklus_starten(zyklus, jetzt_ms);
        log_satz(z, jetzt_ms, LogTyp::can_modus, static_cast<uint32_t>(c.wechsel.modus),
                 jetzt_ms - c.wechsel.start_ms, anlauf ? 1U : 0U, c.wechsel.fd ? 1U : 0U);
        diagnose(z, jetzt_ms, false);
        ++z.aenderung_nr;
        nr       = c.wechsel.befehl_nr;
        ergebnis = Ergebnis::ok;
        return true;
    case WechselAktion::fertig_zeit:
        can_hal_modus_anfordern(betrieb_opmod(c.wechsel.modus, c.wechsel.fd));
        zyklus_starten(zyklus, jetzt_ms);
        log_satz(z, jetzt_ms, LogTyp::can_modus_fehler, static_cast<uint32_t>(ziel), c.opmod, ziel_fd ? 1U : 0U);
        zustand_pruefen(z, jetzt_ms, false);
        ++z.aenderung_nr;
        nr       = c.wechsel.befehl_nr;
        ergebnis = Ergebnis::zeit;
        return true;
    default:
        return false;
    }
}
