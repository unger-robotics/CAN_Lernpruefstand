/* Kreuz -- Schnittstelle und Automaten: kreuz.h. */
#include "kreuz.h"

#include "../konfig/parameter.h"

SigLedBefehl kreuz_druck(Kreuz &k, uint32_t t0_us)
{
    k.befehl.soll    = k.partner.led_bekannt ? !k.partner.led.soll : true;
    k.befehl.zaehler = k.befehl.zaehler == UINT8_MAX ? 1 : static_cast<uint8_t>(k.befehl.zaehler + 1);
    k.befehl.t_us    = t0_us;
    k.befehl.offen   = true;
    return kreuz_befehl(k);
}

SigLedBefehl kreuz_befehl(const Kreuz &k)
{
    SigLedBefehl befehl;
    befehl.soll           = k.befehl.soll;
    befehl.zaehler        = k.befehl.zaehler;
    befehl.zeitstempel_us = k.befehl.t_us;
    return befehl;
}

bool kreuz_befehl_neu(Kreuz &k, const SigLedBefehl &befehl)
{
    if (befehl.zaehler == 0 || befehl.zaehler == k.quittiert) {
        return false;
    }
    k.quittiert = befehl.zaehler;
    return true;
}

SigQuittung kreuz_quittung(const SigLedBefehl &befehl, uint32_t intern_us)
{
    SigQuittung quittung;
    quittung.zaehler             = befehl.zaehler;
    quittung.echo_zeitstempel_us = befehl.zeitstempel_us;
    quittung.intern_us           = static_cast<uint16_t>(signale_saettigen(intern_us, UINT16_MAX));
    return quittung;
}

uint32_t kreuz_l1_us(uint32_t rtt_us, uint32_t intern_us)
{
    return intern_us >= rtt_us ? rtt_us : (rtt_us - intern_us) / 2 + intern_us;
}

bool kreuz_quittung_empfangen(Kreuz &k, const SigQuittung &q, uint32_t t3_us, uint32_t &rtt_us, uint32_t &l1_us)
{
    if (!k.befehl.offen || q.zaehler != k.befehl.zaehler || q.echo_zeitstempel_us != k.befehl.t_us) {
        ++k.quittung_fremd;
        return false;
    }
    k.befehl.offen = false;
    rtt_us         = t3_us - q.echo_zeitstempel_us;
    l1_us          = kreuz_l1_us(rtt_us, q.intern_us);
    k.l1_letzte_us = l1_us;
    if (l1_us > k.l1_max_us) {
        k.l1_max_us = l1_us;
    }
    ++k.l1_anzahl;
    if (l1_us > L1_DEADLINE_US) {
        ++k.deadline_verfehlt;
    }
    return true;
}

SigPing kreuz_ping(Kreuz &k, uint32_t t_us)
{
    ++k.ping_folge;
    ++k.pings;
    SigPing ping;
    ping.zeitstempel_us = t_us;
    ping.folge          = k.ping_folge;
    return ping;
}

SigPong kreuz_pong(const SigPing &ping, uint32_t intern_us)
{
    SigPong pong;
    pong.echo_zeitstempel_us = ping.zeitstempel_us;
    pong.folge               = ping.folge;
    pong.intern_us           = static_cast<uint16_t>(signale_saettigen(intern_us, UINT16_MAX));
    return pong;
}

bool kreuz_pong_empfangen(Kreuz &k, const SigPong &pong, uint32_t t3_us, uint32_t &rtt_us)
{
    const uint32_t alter   = static_cast<uint8_t>(k.ping_folge - pong.folge); /* 0 = letzter Ping */
    const uint32_t fenster = k.pings < PONG_FENSTER ? k.pings : PONG_FENSTER;
    if (alter >= fenster) {
        ++k.pong_fremd;
        return false;
    }
    rtt_us          = t3_us - pong.echo_zeitstempel_us;
    k.rtt_letzte_us = rtt_us;
    if (rtt_us > k.rtt_max_us) {
        k.rtt_max_us = rtt_us;
    }
    ++k.pongs;
    return true;
}

PartnerEreignis kreuz_heartbeat(Kreuz &k, const SigHeartbeat &heartbeat, uint32_t jetzt_ms)
{
    Partner   &p        = k.partner;
    const bool neustart = p.lage != PartnerLage::unbekannt && heartbeat.laufzeit_s < p.heartbeat.laufzeit_s;
    if (neustart) {
        /* Sein Zaehler beginnt von vorn: ohne Ruecksetzen ginge der erste Befehl
         * verloren, wenn er zufaellig den zuletzt quittierten Zaehler traegt. */
        ++p.neustarts;
        k.quittiert = 0;
    }
    if (p.lage == PartnerLage::lebt && !neustart && heartbeat.alive != p.heartbeat.alive) {
        p.verpasst += static_cast<uint8_t>(heartbeat.alive - p.heartbeat.alive - 1);
    }
    PartnerEreignis ereignis = PartnerEreignis::keins;
    if (p.lage != PartnerLage::lebt) {
        p.lage   = PartnerLage::lebt;
        ereignis = PartnerEreignis::lebt;
    }
    p.heartbeat     = heartbeat;
    p.letzter_hb_ms = jetzt_ms;
    ++p.alive_empfangen;
    return ereignis;
}

PartnerEreignis kreuz_partner_tick(Kreuz &k, uint32_t jetzt_ms)
{
    Partner &p = k.partner;
    if (p.lage == PartnerLage::unbekannt) {
        if (jetzt_ms - p.erwartet_ms < PARTNER_TIMEOUT_MS) {
            return PartnerEreignis::keins;
        }
        p.lage = PartnerLage::abwesend; /* ohne timeouts++ */
        return PartnerEreignis::ausgeblieben;
    }
    if (p.lage != PartnerLage::lebt || jetzt_ms - p.letzter_hb_ms < PARTNER_TIMEOUT_MS) {
        return PartnerEreignis::keins;
    }
    p.lage = PartnerLage::abwesend;
    ++p.timeouts;
    return PartnerEreignis::abwesend;
}

void kreuz_partner_erwarten(Kreuz &k, uint32_t jetzt_ms)
{
    k.partner.erwartet_ms = jetzt_ms;
}

bool kreuz_status(Kreuz &k, const SigLedStatus &status)
{
    Partner   &p         = k.partner;
    const bool geaendert = !p.led_bekannt || status.soll != p.led.soll || status.blinkt != p.led.blinkt
                           || status.hell_prozent != p.led.hell_prozent || status.hz_stufe != p.led.hz_stufe
                           || status.quelle != p.led.quelle;
    p.led         = status;
    p.led_bekannt = true;
    return geaendert;
}

bool kreuz_taster(Kreuz &k, const SigTaster &taster)
{
    Partner   &p         = k.partner;
    const bool geaendert = !p.taster_bekannt || taster.gedrueckt != p.taster.gedrueckt
                           || taster.betaetigungen != p.taster.betaetigungen;
    p.taster         = taster;
    p.taster_bekannt = true;
    return geaendert;
}

void kreuz_fehler(Kreuz &k, const SigFehler &fehler)
{
    k.partner.fehler = fehler;
}

void kreuz_diagnose(Kreuz &k, const SigDiagnose &diagnose, uint32_t jetzt_ms)
{
    k.partner.diagnose    = diagnose;
    k.partner.diagnose_ms = jetzt_ms;
    ++k.partner.diagnosen;
}

void kreuz_modus_neu(Kreuz &k)
{
    const FernBefehl befehl    = k.befehl;
    const uint8_t    quittiert = k.quittiert;
    const uint8_t    folge     = k.ping_folge;
    k                          = Kreuz{};
    k.befehl                   = befehl;
    k.befehl.offen             = false;
    k.quittiert                = quittiert;
    k.ping_folge               = folge;
}

const char *partner_lage_name(PartnerLage lage)
{
    switch (lage) {
    case PartnerLage::unbekannt: return "unbekannt";
    case PartnerLage::lebt:      return "lebt";
    case PartnerLage::abwesend:  return "abwesend";
    }
    return "?";
}
