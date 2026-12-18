/* CAN-Schritte von task_anwendung -- Schnittstelle und Ablauf: can_knoten.h.
 * Nur Target, nur CAN-Builds. */
#include "can_knoten.h"

#include <cstddef>

#include "../can/signale.h"
#include "../can/zyklus.h"
#include "../diag/latenz.h"
#include "../hal/can_mcp2518fd.h"
#include "../hal/zeit.h"
#include "../konfig/bau.h"
#include "../konfig/knoten.h"
#include "anwendung.h"
#include "can_intern.h"
#include "can_wechsel.h"
#include "flut.h"
#include "knoten_signale.h"
#include "stempel.h"
#if CAN_FD
#include "../diag/sendezug.h"
#include "can_zug.h"
#endif

namespace can_intern {

Zyklus     zyklus;
Verteilung l1_verteilung;
Verteilung rtt_verteilung;

bool bereit(const Zustand &z)
{
    return z.can.aktiv && z.can.fehler_treiber == 0;
}

void ablegen(Zustand &z, const LogSatz &satz)
{
    if (!log_ablegen(satz)) {
        ++z.log_verworfen;
    }
}

void log_satz(Zustand &z, uint32_t t_ms, LogTyp typ, uint32_t a, uint32_t b, uint32_t c, uint32_t d)
{
    LogSatz satz;
    satz.typ  = typ;
    satz.t_ms = t_ms;
    satz.a    = a;
    satz.b    = b;
    satz.c    = c;
    satz.d    = d;
    ablegen(z, satz);
}

/* melden: Wechsel ausserhalb des Moduswechsels loggen -- dessen eigene Uebergaenge
 * nach konfig und zurueck nennt schon die Zeile can_modus. */
void zustand_pruefen(Zustand &z, uint32_t jetzt_ms, bool melden)
{
    CanBlock        &c   = z.can;
    const CanZustand neu = betrieb_zustand(c.fehler_treiber == 0, wechsel_laeuft(c.wechsel), c.opmod,
                                           betrieb_opmod(c.wechsel.modus, c.wechsel.fd), c.trec);
    if (neu == c.zustand) {
        return;
    }
    if (melden) {
        const Fehlerzaehler f = betrieb_trec(c.trec);
        log_satz(z, jetzt_ms, LogTyp::can_zustand, static_cast<uint32_t>(c.zustand), static_cast<uint32_t>(neu),
                 f.tec, f.rec);
    }
    c.zustand = neu;
    ++z.aenderung_nr;
    zyklus_aendern(zyklus, Slot::fehler, jetzt_ms);
}

void diagnose(Zustand &z, uint32_t jetzt_ms, bool melden)
{
    CanBlock      &c = z.can;
    CanHalDiagnose d;
    can_hal_diagnose(d);
    c.trec          = d.trec;
    c.opmod         = can_hal_modus_lesen();
    c.rx_ueberlauf  = d.rx_ueberlauf;
    c.tx_puffer_max = d.tx_puffer_max;
    c.rx_puffer_max = d.rx_puffer_max;
    flut_diagnose(c.flut, d.trec);
    zustand_pruefen(z, jetzt_ms, melden);
}

/* Beginn und Ende einer Flut des Partners (Entwurf 2b, 5.2). */
void flut_partner_melden(Zustand &z, uint8_t meldung, uint32_t jetzt_ms)
{
    LogSatz        saetze[FLUT_PARTNER_SAETZE];
    const uint32_t n = flut_partner_saetze(z, meldung, jetzt_ms, saetze);
    for (uint32_t i = 0; i < n; ++i) {
        ablegen(z, saetze[i]);
    }
}

/* Mischbetrieb Classic/FD (Entwurf 3, 8): je Uebergang ein Log-Satz -- a 1 Beginn, 0 Ende; b rx_format; c Format. */
void misch_melden(Zustand &z, MischUebergang uebergang, uint32_t jetzt_ms)
{
    if (uebergang == MischUebergang::keiner) {
        return;
    }
    ++z.aenderung_nr;
    log_satz(z, jetzt_ms, LogTyp::can_mischbetrieb, uebergang == MischUebergang::beginn ? 1U : 0U, z.can.rx_format,
             z.can.wechsel.fd ? 1U : 0U);
}

} // namespace can_intern

using namespace can_intern;

namespace {

constexpr Rolle ROLLE = static_cast<Rolle>(KNOTEN_NR);

CanFrame   rahmen[CAN_RX_JE_TICK]; /* nicht auf dem Stack von task_anwendung */
bool       gestartet      = false;
bool       angelaufen     = false; /* Anlauf ueber Konfiguration begonnen (Entwurf 2b 16.2) */
uint32_t   led_generation = 0;
uint32_t   taster_nr      = 0;
uint32_t   empfang_us     = 0; /* CAN-Arbeit aus Schritt 1 dieses Ticks */
uint8_t    alive          = 0; /* zuletzt gesendeter Heartbeat */
Stempel    stempel;            /* Lagen hinter L1 (Entwurf 2a 4.1, 2b 6) */
DiagPost   post;               /* Heap und HTTP von task_http, fuer X_DIAGNOSE (Entwurf 3, 5.2) */

bool sendebereit(const Zustand &z)
{
    return bereit(z) && !wechsel_laeuft(z.can.wechsel);
}

/* Jede gelungene Sendung zaehlt im Deckel des Ticks, gleich welcher Rang (Entwurf 4.3). */
template <typename Sig>
bool senden(Zustand &z, const Sig &signal)
{
    if (!sendebereit(z)) {
        return false;
    }
    CanFrame frame = signale_frame(ROLLE, signal);
    frame.fd       = z.can.wechsel.fd; /* aktuelles Format, zur Laufzeit waehlbar (Entwurf 3, 7.2) */
    if (can_hal_senden(frame)) {
        ++z.can.tx;
        zyklus_sendung(zyklus);
        return true;
    }
    ++z.can.tx_voll;
    return false;
}

/* Alive zaehlt nur gesendete Heartbeats -- ein abgewiesener haette beim Empfaenger
 * sonst eine Luecke erzeugt. */
bool heartbeat_senden(Zustand &z, uint32_t jetzt_ms)
{
    const SigHeartbeat s = knoten_heartbeat(z, jetzt_ms, static_cast<uint8_t>(alive + 1), z.can.wechsel.fd, KNOTEN_STUFE);
    if (!senden(z, s)) {
        return false;
    }
    alive = s.alive;
    return true;
}

void verarbeiten(Zustand &z, const Eingang &e, uint32_t t_rx_us, uint32_t jetzt_ms)
{
    Kreuz &k = z.kreuz;
    switch (e.art) {
    case Art::led_befehl: {
        if (!kreuz_befehl_neu(k, e.befehl)) {
            return; /* Wiederholung: ueberschreibt keine lokale Schaltung */
        }
        led_schalten(z.led, e.befehl.soll, Quelle::can, jetzt_ms);
        anwendung_led_ausgeben(z, jetzt_ms);
        const uint32_t nach_us   = zeit_us();
        const uint32_t intern_us = nach_us - t_rx_us;
        senden(z, kreuz_quittung(e.befehl, intern_us));
        uint32_t   direkt_us = UINT32_MAX;
        const bool schleife  = betrieb_schleife(z.can.wechsel.modus);
        if (schleife) {
            direkt_us      = nach_us - e.befehl.zeitstempel_us; /* dieselbe Uhr (Entwurf 2.6) */
            k.l1_direkt_us = direkt_us;
        }
        stempel_befehl(stempel, e.befehl.zaehler, laufzeit_lage(z.lauf, t_rx_us), laufzeit_lage(z.lauf, nach_us),
                       schleife);
        log_satz(z, jetzt_ms, LogTyp::led_can, e.befehl.soll ? 1 : 0, e.befehl.zaehler, intern_us, direkt_us);
        return;
    }
    case Art::quittung: {
        const uint32_t t3_us  = zeit_us();
        uint32_t       rtt_us = 0;
        uint32_t       l1_us  = 0;
        if (kreuz_quittung_empfangen(k, e.quittung, t3_us, rtt_us, l1_us)) {
            verteilung_eintragen(l1_verteilung, l1_us);
            z.latenz.l1_p95_us = verteilung_quantil_us(l1_verteilung, 950);
            ++z.aenderung_nr;
            log_satz(z, jetzt_ms, LogTyp::quittung_l1, e.quittung.zaehler, l1_us, rtt_us, e.quittung.intern_us);
            LogSatz satz;
            if (stempel_quittung(stempel, e.quittung.zaehler, laufzeit_lage(z.lauf, t3_us),
                                 betrieb_schleife(z.can.wechsel.modus), jetzt_ms, satz)) {
                ablegen(z, satz); /* Schleife: sofort, wie bis 2a */
            }
        }
        return;
    }
    case Art::ping:
        senden(z, kreuz_pong(e.ping, zeit_us() - t_rx_us));
        return;
    case Art::pong: {
        uint32_t rtt_us = 0;
        if (kreuz_pong_empfangen(k, e.pong, zeit_us(), rtt_us)) {
            verteilung_eintragen(rtt_verteilung, rtt_us);
            z.latenz.rtt_p50_us = verteilung_quantil_us(rtt_verteilung, 500);
            z.latenz.rtt_p95_us = verteilung_quantil_us(rtt_verteilung, 950);
        }
        return;
    }
    case Art::heartbeat: {
        if (e.heartbeat.fd != z.can.wechsel.fd) {
            misch_melden(z, mischbetrieb_hinweis(z.can.misch, jetzt_ms), jetzt_ms);
        }
        uint8_t meldung = 0;
        if (flut_partner_heartbeat(z, e.heartbeat, jetzt_ms, meldung) == PartnerEreignis::lebt) {
            ++z.aenderung_nr;
            log_satz(z, jetzt_ms, LogTyp::partner_lebt, e.heartbeat.alive);
        }
        flut_partner_melden(z, meldung, jetzt_ms);
        return;
    }
    case Art::led_status:
        if (kreuz_status(k, e.status)) {
            ++z.aenderung_nr;
        }
        return;
    case Art::taster:
        if (kreuz_taster(k, e.taster)) {
            ++z.aenderung_nr;
        }
        return;
    case Art::fehler:
        kreuz_fehler(k, e.fehler);
        return;
    case Art::diagnose: /* Stufe 3 (Entwurf 3, 5.3) */
        kreuz_diagnose(k, e.diagnose, jetzt_ms);
        ++z.aenderung_nr;
        return;
    case Art::anzahl:
        return;
    }
}

/* Rang 5: so viele Heartbeats, wie der Deckel nach Rang 1 bis 4 uebrig laesst (Entwurf 4.3);
 * Takt und Bilanz rechnet app/flut. */
void flut_bearbeiten(Zustand &z, uint32_t jetzt_ms)
{
    FlutStand &f = z.can.flut;
    for (uint32_t n = flut_offen(f, zyklus_frei(zyklus), jetzt_ms); n > 0; --n) {
        if (!heartbeat_senden(z, jetzt_ms)) {
            ++f.tx_voll;
            break;
        }
        ++f.gesendet;
    }
    LogSatz saetze[FLUT_SAETZE];
    if (flut_tick(z, jetzt_ms, saetze)) {
        zyklus.heartbeat_aus = false;
        for (const LogSatz &satz : saetze) {
            ablegen(z, satz);
        }
    }
}

/* Rang 3 und 4 in Rangfolge, solange der Deckel Platz hat (Entwurf 4.3). Nach jedem Slot ist
 * er nicht mehr faellig; mehr Durchlaeufe als Slots gibt es deshalb nicht. */
void zyklus_senden(Zustand &z, uint32_t jetzt_ms)
{
    Slot slot = Slot::anzahl;
    for (size_t n = 0; n < static_cast<size_t>(Slot::anzahl) && zyklus_naechster(zyklus, jetzt_ms, slot); ++n) {
        switch (slot) {
        case Slot::ping:       senden(z, kreuz_ping(z.kreuz, zeit_us())); break;
        case Slot::led_befehl: senden(z, kreuz_befehl(z.kreuz)); break;
        case Slot::taster:     senden(z, knoten_taster(z, jetzt_ms)); break;
        case Slot::led_status: senden(z, knoten_led_status(z, jetzt_ms)); break;
        case Slot::heartbeat:  heartbeat_senden(z, jetzt_ms); break;
        case Slot::fehler:     senden(z, knoten_fehler(z)); break;
        case Slot::diagnose:   diagnose(z, jetzt_ms, true); break;
        case Slot::diagnose_fd:
            diag_post_holen(post); /* ohne Neues bleibt der letzte Stand */
            senden(z, knoten_diagnose(z, post, bau_kennung()));
            break;
        case Slot::anzahl:     break;
        }
        /* auch ohne Erfolg: der naechste Takt traegt denselben Zustand */
        zyklus_gesendet(zyklus, slot, jetzt_ms);
    }
}

void laufzeit_messen(CanBlock &c, uint32_t jetzt_ms, uint32_t arbeit_us)
{
    if (arbeit_us > c.max_us) {
        c.max_us = arbeit_us;
    }
    if (arbeit_us > c.max_lauf_us) {
        c.max_lauf_us = arbeit_us;
    }
    if (jetzt_ms - c.sekunde_ms >= 1000U) {
        c.max_us_1s   = c.max_lauf_us;
        c.max_lauf_us = 0;
        c.sekunde_ms  = jetzt_ms;
    }
}

} // namespace

uint32_t can_knoten_starten(Zustand &start, uint32_t jetzt_ms)
{
    CanBlock &c = start.can;
    c.aktiv     = true;
    wechsel_starten(c.wechsel, static_cast<CanModus>(KNOTEN_START_SCHLEIFE), KNOTEN_START_FD);
    zyklus.fd        = c.wechsel.fd;
    c.fehler_treiber = can_hal_starten(betrieb_opmod(c.wechsel.modus, c.wechsel.fd));
    c.bitrate        = can_hal_bitrate();
    c.bitrate_daten  = can_hal_datenbitrate();
    c.sekunde_ms     = jetzt_ms;
    if (c.fehler_treiber == 0) {
        /* ohne Log-Satz: der Kopf nennt den Stand ohnehin */
        CanHalDiagnose d;
        can_hal_diagnose(d);
        c.trec  = d.trec;
        c.opmod = can_hal_modus_lesen();
    }
    c.zustand      = betrieb_zustand(c.fehler_treiber == 0, false, c.opmod,
                                     betrieb_opmod(c.wechsel.modus, c.wechsel.fd), c.trec);
    led_generation = start.led.generation;
    taster_nr      = start.taster.ereignis_nr;
    return c.fehler_treiber;
}

void can_knoten_empfangen(Zustand &z, uint32_t jetzt_ms)
{
    empfang_us = 0;
    zyklus_tick_beginnen(zyklus); /* auch ohne Poll: der Tick zaehlt fuer "ruhig" (Entwurf 4.3) */
    if (!angelaufen) {
        /* Vor dem ersten Poll: was seit begin() in setup() im FIFO liegt, ist bis zu 1,5 s alt. */
        angelaufen = true;
        if (wechsel_anlauf(z.can.wechsel, bereit(z), jetzt_ms) == WechselAktion::konfig_anfordern) {
            zyklus.pausiert = true;
            can_hal_modus_anfordern(OPMOD_KONFIGURATION);
            zustand_pruefen(z, jetzt_ms, false);
        }
    }
    if (!sendebereit(z)) {
        return; /* ohne begin() und waehrend des Moduswechsels kein Poll */
    }
    const uint32_t start_us = zeit_us();
#if CAN_FD
    can_zug_tef_holen(); /* vor dem Empfang, der Rahmen ins Sende-FIFO nachschiebt (T-L12 B2) */
#endif
    CanHalEmpfang  info;
    const uint32_t n = can_hal_empfangen(rahmen, CAN_RX_JE_TICK, info);
    z.can.polls += info.polls;
    zyklus_empfangen(zyklus, n);
    if (info.stau) {
        ++z.can.rx_stau;
    }
#if CAN_FD
    can_zug_empfangen(rahmen, n); /* Stempel des Controllers in den Mitschnitt (Entwurf 3, 18.5) */
#endif
    const bool schleife = betrieb_schleife(z.can.wechsel.modus);
    for (uint32_t i = 0; i < n; ++i) {
        const uint32_t t_rx_us = zeit_us();
        Eingang        eingang;
#if CAN_FD
        if (sendezug_kennung(rahmen[i].id)) {
            continue; /* Zug-Rahmen zaehlt can_zug, nicht rx -- sonst stimmte rx(A) = tx(B) nicht mehr */
        }
#endif
        ++z.can.rx;
        const Einordnung einordnung = signale_einordnen(rahmen[i], ROLLE, schleife, z.can.wechsel.fd, eingang);
        if (einordnung == Einordnung::partner) {
            verarbeiten(z, eingang, t_rx_us, jetzt_ms);
        } else if (einordnung == Einordnung::format) {
            ++z.can.rx_format;
            misch_melden(z, mischbetrieb_hinweis(z.can.misch, jetzt_ms), jetzt_ms);
        } else {
            ++z.can.rx_fremd;
        }
    }
    empfang_us = zeit_us() - start_us;
}

bool can_knoten_befehl(Zustand &z, const Befehl &befehl, uint32_t jetzt_ms, Ergebnis &ergebnis)
{
    CanBlock &c = z.can;
    if (befehl.typ == BefehlTyp::can_modus || befehl.typ == BefehlTyp::can_format) {
        return can_wechsel_befehl(z, befehl, jetzt_ms, ergebnis); /* app/can_wechsel */
    }
#if CAN_FD
    if (befehl.typ == BefehlTyp::can_zug) {
        ergebnis = can_zug_befehl(befehl.wert != 0, c.wechsel.fd, sendebereit(z), jetzt_ms);
        return true;
    }
#endif
    ergebnis = Ergebnis::ok;
    if (c.flut.laeuft) {
        flut_beenden(c.flut, jetzt_ms); /* f erneut: abbrechen, die Bilanz folgt nach dem Nachlauf */
        return true;
    }
    if (!sendebereit(z) || c.flut.nachlauf) {
        ergebnis = Ergebnis::nicht_bereit;
        return true;
    }
    flut_starten(z, jetzt_ms);
    zyklus.heartbeat_aus = true; /* bis zur Bilanz: die Heartbeats sendet die Flut */
    return true;
}

/* Rang 2: der Befehl geht sofort. Misslingt er, bleibt die Aenderung offen und folgt als Rang 4. */
void can_knoten_druck(Zustand &z, uint32_t jetzt_ms, LogSatz &satz)
{
    const uint32_t     t0_us  = zeit_us();
    const SigLedBefehl befehl = kreuz_druck(z.kreuz, t0_us);
    stempel_druck(stempel, befehl.zaehler, laufzeit_lage(z.lauf, t0_us));
    zyklus_aendern(zyklus, Slot::led_befehl, jetzt_ms);
    if (senden(z, befehl)) {
        zyklus_gesendet(zyklus, Slot::led_befehl, jetzt_ms);
    }
    satz.typ = LogTyp::taster_kreuz;
    satz.c   = befehl.soll ? 1 : 0;
    satz.d   = befehl.zaehler;
}

bool can_knoten_verwalten(Zustand &z, uint32_t jetzt_ms, uint32_t &nr, Ergebnis &ergebnis)
{
    const uint32_t start_us = zeit_us();
    bool           quittung = false;
    zyklus_runde(zyklus); /* ruhig: bis hier nichts empfangen und nichts gesendet (Entwurf 4.3) */
    if (!gestartet) {
        zyklus_starten(zyklus, jetzt_ms); /* erst im ersten Tick: setup() wartet den Blinktest ab */
        kreuz_partner_erwarten(z.kreuz, jetzt_ms); /* ebenso die Frist fuer den ersten Heartbeat */
        gestartet = true;
    }
    if (wechsel_laeuft(z.can.wechsel)) {
        quittung = can_wechsel_bearbeiten(z, jetzt_ms, nr, ergebnis);
    } else if (bereit(z)) {
        misch_melden(z, mischbetrieb_tick(z.can.misch, jetzt_ms), jetzt_ms);
        const PartnerEreignis partner = kreuz_partner_tick(z.kreuz, jetzt_ms);
        if (partner == PartnerEreignis::abwesend || partner == PartnerEreignis::ausgeblieben) {
            ++z.aenderung_nr;
            zyklus_aendern(zyklus, Slot::fehler, jetzt_ms);
            log_satz(z, jetzt_ms, LogTyp::partner_abwesend, z.kreuz.partner.timeouts,
                     partner == PartnerEreignis::ausgeblieben ? 1U : 0U);
            if (flut_partner_abbrechen(z, FlutEnde::abwesend, jetzt_ms)) {
                flut_partner_melden(z, FLUT_MELDUNG_ENDE, jetzt_ms);
            }
        }
        if (z.led.generation != led_generation) {
            led_generation = z.led.generation;
            zyklus_aendern(zyklus, Slot::led_status, jetzt_ms);
        }
        if (z.taster.ereignis_nr != taster_nr) {
            taster_nr = z.taster.ereignis_nr;
            zyklus_aendern(zyklus, Slot::taster, jetzt_ms);
        }
#if CAN_FD
        can_zug_tick(jetzt_ms); /* Messbefehl wie die Flut, am Deckel vorbei (Entwurf 3, 18.5) */
#endif
        zyklus_senden(z, jetzt_ms);   /* Rang 3 und 4, darin die Diagnose */
        flut_bearbeiten(z, jetzt_ms); /* Rang 5 */
    }
    LogSatz        saetze[STEMPEL_SAETZE]; /* zwei Knoten: die Haelften von L1 (Entwurf 2b, 6) */
    const uint32_t stempel_n = stempel_tickende(stempel, zyklus.tick.rx, zyklus.tick.tx,
                                                laufzeit_lage(z.lauf, zeit_us()).us, jetzt_ms, saetze);
    for (uint32_t i = 0; i < stempel_n; ++i) {
        ablegen(z, saetze[i]);
    }
    laufzeit_rahmen(z.lauf, zyklus.tick.rx, zyklus.tick.tx);
    laufzeit_messen(z.can, jetzt_ms, empfang_us + (zeit_us() - start_us));
    return quittung;
}
