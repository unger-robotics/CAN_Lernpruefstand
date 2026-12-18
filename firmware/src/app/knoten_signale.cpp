/* Signale des Knotens aus dem Zustand -- Schnittstelle: knoten_signale.h. */
#include "knoten_signale.h"

#include <cstring>

namespace {

uint16_t bis16(uint32_t wert)
{
    return static_cast<uint16_t>(signale_saettigen(wert, UINT16_MAX));
}

uint8_t bis8(uint32_t wert)
{
    return static_cast<uint8_t>(signale_saettigen(wert, UINT8_MAX));
}

} // namespace

SigLedStatus knoten_led_status(const Zustand &z, uint32_t jetzt_ms)
{
    SigLedStatus s;
    s.soll         = z.led.soll;
    s.blinkt       = blinkt(z.led);
    s.hell_prozent = static_cast<uint8_t>(signale_saettigen(z.led.hell_prozent, 100));
    s.hz_stufe     = signale_hz_stufe(z.led.pwm_hz);
    s.quelle       = static_cast<uint8_t>(z.led.quelle);
    s.seit_ms      = bis16(jetzt_ms - z.led.seit_ms);
    return s;
}

SigTaster knoten_taster(const Zustand &z, uint32_t jetzt_ms)
{
    SigTaster s;
    s.gedrueckt     = z.taster.gedrueckt;
    s.betaetigungen = bis16(z.taster.betaetigungen);
    s.rohflanken    = bis16(z.rohflanken);
    s.druckdauer_ms = bis16(z.taster.gedrueckt ? jetzt_ms - z.taster.gedrueckt_seit_ms
                                               : taster_letztes(z.taster).dauer_ms);
    return s;
}

SigFehler knoten_fehler(const Zustand &z)
{
    const Fehlerzaehler f = betrieb_trec(z.can.trec);
    SigFehler           s;
    s.tec               = f.tec;
    s.rec               = f.rec;
    s.bus_off           = f.bus_off;
    s.rx_ueberlauf      = bis8(z.can.rx_ueberlauf);
    s.deadline_verfehlt = bis16(z.kreuz.deadline_verfehlt);
    s.partner_timeout   = bis8(z.kreuz.partner.timeouts);
    return s;
}

SigHeartbeat knoten_heartbeat(const Zustand &z, uint32_t jetzt_ms, uint8_t alive, bool fd, uint8_t stufe)
{
    SigHeartbeat s;
    s.alive      = alive;
    s.laufzeit_s = signale_saettigen(jetzt_ms / 1000U, 0xFFFFFFU);
    s.zustand    = static_cast<uint8_t>(z.can.opmod & 0x7U);
    s.fd         = fd;
    s.stufe      = static_cast<uint8_t>(stufe & 0x3U);
    s.flut       = z.can.flut.laeuft;
    return s;
}

SigDiagnose knoten_diagnose(const Zustand &z, const DiagPost &post, const char *kennung)
{
    SigDiagnose s;
    s.heap_frei   = post.heap_frei;
    s.heap_min    = post.heap_min;
    s.tick_max_us = z.lauf.tick_max_us;
    s.http_max_us = post.http_max_us;
    s.rtt_p50_us  = bis16(z.latenz.rtt_p50_us);
    s.rtt_p95_us  = bis16(z.latenz.rtt_p95_us);
    s.rtt_max_us  = bis16(z.kreuz.rtt_max_us);
    memcpy(s.kennung, kennung, SIG_KENNUNG_ZEICHEN);
    return s;
}
