/* CAN-Signale -- Schnittstelle: signale.h. */
#include "signale.h"

#include <cstddef>

#include "../konfig/parameter.h"
#include "generiert/lab_can.h"

namespace {

struct Kennungen {
    uint32_t a;
    uint32_t b;
};

/* Reihenfolge wie Art. */
constexpr Kennungen KENNUNGEN[] = {
    {LAB_CAN_A_PING_FRAME_ID, LAB_CAN_B_PING_FRAME_ID},
    {LAB_CAN_A_PONG_FRAME_ID, LAB_CAN_B_PONG_FRAME_ID},
    {LAB_CAN_A_LED_BEFEHL_FRAME_ID, LAB_CAN_B_LED_BEFEHL_FRAME_ID},
    {LAB_CAN_A_TASTER_FRAME_ID, LAB_CAN_B_TASTER_FRAME_ID},
    {LAB_CAN_A_LED_STATUS_FRAME_ID, LAB_CAN_B_LED_STATUS_FRAME_ID},
    {LAB_CAN_A_QUITTUNG_FRAME_ID, LAB_CAN_B_QUITTUNG_FRAME_ID},
    {LAB_CAN_A_HEARTBEAT_FRAME_ID, LAB_CAN_B_HEARTBEAT_FRAME_ID},
    {LAB_CAN_A_FEHLER_FRAME_ID, LAB_CAN_B_FEHLER_FRAME_ID},
    {LAB_CAN_A_DIAGNOSE_FRAME_ID, LAB_CAN_B_DIAGNOSE_FRAME_ID},
};
constexpr size_t ARTEN = sizeof(KENNUNGEN) / sizeof(KENNUNGEN[0]);

static_assert(ARTEN == static_cast<size_t>(Art::anzahl), "KENNUNGEN wie Art");
static_assert(LAB_CAN_A_PING_LENGTH == CAN_FRAME_CLASSIC_BYTE, "Rahmen der Stufe 2 mit 8 Byte");
static_assert(LAB_CAN_A_DIAGNOSE_LENGTH == CAN_FRAME_MAX_BYTE, "Diagnose mit 64 Byte");
/* Code der Wertetabelle hz_stufe (DBC) je waehlbarer Stufe, Reihenfolge wie PWM_STUFEN_HZ. Code 0
 * (hz_100) bleibt in der DBC, kommt aber nicht mehr vor: 100 Hz ist seit 2026-09-12 keine Stufe mehr. */
struct HzCode {
    uint32_t hz;
    uint8_t  code;
};
constexpr HzCode HZ_CODES[] = {
    {1000, LAB_CAN_A_LED_STATUS_HZ_STUFE_HZ_1000_CHOICE},
    {5000, LAB_CAN_A_LED_STATUS_HZ_STUFE_HZ_5000_CHOICE},
};
constexpr size_t STUFEN = sizeof(PWM_STUFEN_HZ) / sizeof(PWM_STUFEN_HZ[0]);

constexpr bool codes_wie_stufen()
{
    if (sizeof(HZ_CODES) / sizeof(HZ_CODES[0]) != STUFEN) {
        return false;
    }
    for (size_t i = 0; i < STUFEN; ++i) {
        if (HZ_CODES[i].hz != PWM_STUFEN_HZ[i]) {
            return false;
        }
    }
    return true;
}

static_assert(codes_wie_stufen(), "HZ_CODES wie PWM_STUFEN_HZ");

bool suchen(uint32_t id, Art &art, Rolle &absender)
{
    for (size_t i = 0; i < ARTEN; ++i) {
        if (KENNUNGEN[i].a == id || KENNUNGEN[i].b == id) {
            art      = static_cast<Art>(i);
            absender = KENNUNGEN[i].a == id ? Rolle::a : Rolle::b;
            return true;
        }
    }
    return false;
}

/* Rueckgabe der Pack-Funktion: Laenge oder negativer Fehlercode. */
uint8_t gepackt(int laenge)
{
    return laenge > 0 && laenge <= CAN_FRAME_MAX_BYTE ? static_cast<uint8_t>(laenge) : 0;
}

uint8_t laenge_von(Art art)
{
    return art == Art::diagnose ? CAN_FRAME_MAX_BYTE : CAN_FRAME_CLASSIC_BYTE;
}

CanFrame rahmen(Art art, Rolle absender)
{
    CanFrame frame;
    frame.id = signale_id(art, absender);
    return frame;
}

bool entpacken(Art art, const CanFrame &f, Eingang &aus)
{
    const size_t n = f.laenge;
    switch (art) {
    case Art::ping: {
        lab_can_a_ping_t roh{};
        if (lab_can_a_ping_unpack(&roh, f.daten, n) < 0) {
            return false;
        }
        aus.ping.zeitstempel_us = roh.zeitstempel_us;
        aus.ping.folge          = roh.folge;
        return true;
    }
    case Art::pong: {
        lab_can_a_pong_t roh{};
        if (lab_can_a_pong_unpack(&roh, f.daten, n) < 0) {
            return false;
        }
        aus.pong.echo_zeitstempel_us = roh.echo_zeitstempel_us;
        aus.pong.folge               = roh.folge;
        aus.pong.intern_us           = roh.intern_us;
        return true;
    }
    case Art::led_befehl: {
        lab_can_a_led_befehl_t roh{};
        if (lab_can_a_led_befehl_unpack(&roh, f.daten, n) < 0) {
            return false;
        }
        aus.befehl.soll           = roh.soll != 0;
        aus.befehl.zaehler        = roh.zaehler;
        aus.befehl.zeitstempel_us = roh.zeitstempel_us;
        return true;
    }
    case Art::taster: {
        lab_can_a_taster_t roh{};
        if (lab_can_a_taster_unpack(&roh, f.daten, n) < 0) {
            return false;
        }
        aus.taster.gedrueckt     = roh.gedrueckt != 0;
        aus.taster.betaetigungen = roh.betaetigungen;
        aus.taster.rohflanken    = roh.rohflanken;
        aus.taster.druckdauer_ms = roh.druckdauer_ms;
        return true;
    }
    case Art::led_status: {
        lab_can_a_led_status_t roh{};
        if (lab_can_a_led_status_unpack(&roh, f.daten, n) < 0) {
            return false;
        }
        aus.status.soll         = roh.soll != 0;
        aus.status.blinkt       = roh.blinkt != 0;
        aus.status.hell_prozent = roh.hell_prozent;
        aus.status.hz_stufe     = roh.hz_stufe;
        aus.status.quelle       = roh.quelle;
        aus.status.seit_ms      = roh.seit_ms;
        return true;
    }
    case Art::quittung: {
        lab_can_a_quittung_t roh{};
        if (lab_can_a_quittung_unpack(&roh, f.daten, n) < 0) {
            return false;
        }
        aus.quittung.zaehler             = roh.zaehler;
        aus.quittung.echo_zeitstempel_us = roh.echo_zeitstempel_us;
        aus.quittung.intern_us           = roh.intern_us;
        return true;
    }
    case Art::heartbeat: {
        lab_can_a_heartbeat_t roh{};
        if (lab_can_a_heartbeat_unpack(&roh, f.daten, n) < 0) {
            return false;
        }
        aus.heartbeat.alive      = roh.alive;
        aus.heartbeat.laufzeit_s = roh.laufzeit_s;
        aus.heartbeat.zustand    = roh.zustand;
        aus.heartbeat.fd         = roh.fd != 0;
        aus.heartbeat.stufe      = roh.stufe;
        aus.heartbeat.flut       = roh.flut != 0;
        return true;
    }
    case Art::fehler: {
        lab_can_a_fehler_t roh{};
        if (lab_can_a_fehler_unpack(&roh, f.daten, n) < 0) {
            return false;
        }
        aus.fehler.tec               = roh.tec;
        aus.fehler.rec               = roh.rec;
        aus.fehler.bus_off           = roh.bus_off != 0;
        aus.fehler.rx_ueberlauf      = roh.rx_ueberlauf;
        aus.fehler.deadline_verfehlt = roh.deadline_verfehlt;
        aus.fehler.partner_timeout   = roh.partner_timeout;
        return true;
    }
    case Art::diagnose: {
        lab_can_a_diagnose_t roh{};
        if (lab_can_a_diagnose_unpack(&roh, f.daten, n) < 0) {
            return false;
        }
        aus.diagnose.heap_frei   = roh.heap_frei;
        aus.diagnose.heap_min    = roh.heap_min;
        aus.diagnose.tick_max_us = roh.tick_max_us;
        aus.diagnose.http_max_us = roh.http_max_us;
        aus.diagnose.rtt_p50_us  = roh.rtt_p50_us;
        aus.diagnose.rtt_p95_us  = roh.rtt_p95_us;
        aus.diagnose.rtt_max_us  = roh.rtt_max_us;
        signale_kennung_entpacken(roh.bau_kennung_1, roh.bau_kennung_2, aus.diagnose.kennung);
        return true;
    }
    case Art::anzahl:
        return false;
    }
    return false;
}

} // namespace

Rolle signale_partner(Rolle eigene)
{
    return eigene == Rolle::a ? Rolle::b : Rolle::a;
}

uint32_t signale_id(Art art, Rolle absender)
{
    const size_t i = static_cast<size_t>(art);
    if (i >= ARTEN) {
        return 0;
    }
    return absender == Rolle::a ? KENNUNGEN[i].a : KENNUNGEN[i].b;
}

const char *signale_art_name(Art art)
{
    switch (art) {
    case Art::ping:       return "ping";
    case Art::pong:       return "pong";
    case Art::led_befehl: return "led_befehl";
    case Art::taster:     return "taster";
    case Art::led_status: return "led_status";
    case Art::quittung:   return "quittung";
    case Art::heartbeat:  return "heartbeat";
    case Art::fehler:     return "fehler";
    case Art::diagnose:   return "diagnose";
    case Art::anzahl:     break;
    }
    return "?";
}

uint32_t signale_abbilden(uint32_t id, Rolle eigene, bool schleife)
{
    Art   art      = Art::anzahl;
    Rolle absender = Rolle::a;
    if (!schleife || !suchen(id, art, absender) || absender != eigene) {
        return id;
    }
    return signale_id(art, signale_partner(eigene));
}

Einordnung signale_einordnen(const CanFrame &frame, Rolle eigene, bool schleife, bool fd, Eingang &aus)
{
    Art   art      = Art::anzahl;
    Rolle absender = Rolle::a;
    if (!suchen(frame.id, art, absender)) {
        return Einordnung::unbekannt;
    }
    if (schleife && absender != eigene) {
        return Einordnung::fremd;
    }
    if (!schleife && absender == eigene) {
        return Einordnung::eigen;
    }
    if (frame.fd != fd || (art == Art::diagnose && !fd)) {
        return Einordnung::format;
    }
    if (frame.laenge != laenge_von(art) || !entpacken(art, frame, aus)) {
        return Einordnung::laenge;
    }
    aus.art = art;
    return Einordnung::partner;
}

CanFrame signale_frame(Rolle absender, const SigPing &s)
{
    lab_can_a_ping_t roh{};
    roh.zeitstempel_us = s.zeitstempel_us;
    roh.folge          = s.folge;
    CanFrame f         = rahmen(Art::ping, absender);
    f.laenge           = gepackt(lab_can_a_ping_pack(f.daten, &roh, sizeof(f.daten)));
    return f;
}

CanFrame signale_frame(Rolle absender, const SigPong &s)
{
    lab_can_a_pong_t roh{};
    roh.echo_zeitstempel_us = s.echo_zeitstempel_us;
    roh.folge               = s.folge;
    roh.intern_us           = s.intern_us;
    CanFrame f              = rahmen(Art::pong, absender);
    f.laenge                = gepackt(lab_can_a_pong_pack(f.daten, &roh, sizeof(f.daten)));
    return f;
}

CanFrame signale_frame(Rolle absender, const SigLedBefehl &s)
{
    lab_can_a_led_befehl_t roh{};
    roh.soll           = s.soll ? 1U : 0U;
    roh.zaehler        = s.zaehler;
    roh.zeitstempel_us = s.zeitstempel_us;
    CanFrame f         = rahmen(Art::led_befehl, absender);
    f.laenge           = gepackt(lab_can_a_led_befehl_pack(f.daten, &roh, sizeof(f.daten)));
    return f;
}

CanFrame signale_frame(Rolle absender, const SigTaster &s)
{
    lab_can_a_taster_t roh{};
    roh.gedrueckt     = s.gedrueckt ? 1U : 0U;
    roh.betaetigungen = s.betaetigungen;
    roh.rohflanken    = s.rohflanken;
    roh.druckdauer_ms = s.druckdauer_ms;
    CanFrame f        = rahmen(Art::taster, absender);
    f.laenge          = gepackt(lab_can_a_taster_pack(f.daten, &roh, sizeof(f.daten)));
    return f;
}

CanFrame signale_frame(Rolle absender, const SigLedStatus &s)
{
    lab_can_a_led_status_t roh{};
    roh.soll         = s.soll ? 1U : 0U;
    roh.blinkt       = s.blinkt ? 1U : 0U;
    roh.hell_prozent = s.hell_prozent;
    roh.hz_stufe     = s.hz_stufe;
    roh.quelle       = s.quelle;
    roh.seit_ms      = s.seit_ms;
    CanFrame f       = rahmen(Art::led_status, absender);
    f.laenge         = gepackt(lab_can_a_led_status_pack(f.daten, &roh, sizeof(f.daten)));
    return f;
}

CanFrame signale_frame(Rolle absender, const SigQuittung &s)
{
    lab_can_a_quittung_t roh{};
    roh.zaehler             = s.zaehler;
    roh.echo_zeitstempel_us = s.echo_zeitstempel_us;
    roh.intern_us           = s.intern_us;
    CanFrame f              = rahmen(Art::quittung, absender);
    f.laenge                = gepackt(lab_can_a_quittung_pack(f.daten, &roh, sizeof(f.daten)));
    return f;
}

CanFrame signale_frame(Rolle absender, const SigHeartbeat &s)
{
    lab_can_a_heartbeat_t roh{};
    roh.alive      = s.alive;
    roh.laufzeit_s = s.laufzeit_s;
    roh.zustand    = s.zustand;
    roh.fd         = s.fd ? 1U : 0U;
    roh.stufe      = s.stufe;
    roh.flut       = s.flut ? 1U : 0U;
    CanFrame f     = rahmen(Art::heartbeat, absender);
    f.laenge       = gepackt(lab_can_a_heartbeat_pack(f.daten, &roh, sizeof(f.daten)));
    return f;
}

CanFrame signale_frame(Rolle absender, const SigFehler &s)
{
    lab_can_a_fehler_t roh{};
    roh.tec               = s.tec;
    roh.rec               = s.rec;
    roh.bus_off           = s.bus_off ? 1U : 0U;
    roh.rx_ueberlauf      = s.rx_ueberlauf;
    roh.deadline_verfehlt = s.deadline_verfehlt;
    roh.partner_timeout   = s.partner_timeout;
    CanFrame f            = rahmen(Art::fehler, absender);
    f.laenge              = gepackt(lab_can_a_fehler_pack(f.daten, &roh, sizeof(f.daten)));
    return f;
}

CanFrame signale_frame(Rolle absender, const SigDiagnose &s)
{
    lab_can_a_diagnose_t roh{};
    roh.heap_frei   = s.heap_frei;
    roh.heap_min    = s.heap_min;
    roh.tick_max_us = s.tick_max_us;
    roh.http_max_us = s.http_max_us;
    roh.rtt_p50_us  = s.rtt_p50_us;
    roh.rtt_p95_us  = s.rtt_p95_us;
    roh.rtt_max_us  = s.rtt_max_us;
    signale_kennung_packen(s.kennung, roh.bau_kennung_1, roh.bau_kennung_2);
    CanFrame f = rahmen(Art::diagnose, absender);
    f.laenge   = gepackt(lab_can_a_diagnose_pack(f.daten, &roh, sizeof(f.daten)));
    f.fd       = true;
    return f;
}

void signale_kennung_packen(const char kennung[SIG_KENNUNG_ZEICHEN], uint64_t &teil1, uint64_t &teil2)
{
    uint64_t teile[2] = {0, 0};
    for (unsigned i = 0; i < SIG_KENNUNG_ZEICHEN; ++i) {
        teile[i / 8] |= static_cast<uint64_t>(static_cast<uint8_t>(kennung[i])) << (8U * (i % 8));
    }
    teil1 = teile[0];
    teil2 = teile[1];
}

void signale_kennung_entpacken(uint64_t teil1, uint64_t teil2, char kennung[SIG_KENNUNG_ZEICHEN])
{
    const uint64_t teile[2] = {teil1, teil2};
    for (unsigned i = 0; i < SIG_KENNUNG_ZEICHEN; ++i) {
        kennung[i] = static_cast<char>((teile[i / 8] >> (8U * (i % 8))) & 0xFFU);
    }
}

uint8_t signale_hz_stufe(uint32_t hz)
{
    size_t   beste   = 0;
    uint32_t abstand = UINT32_MAX;
    for (size_t i = 0; i < STUFEN; ++i) {
        const uint32_t d = hz > PWM_STUFEN_HZ[i] ? hz - PWM_STUFEN_HZ[i] : PWM_STUFEN_HZ[i] - hz;
        if (d < abstand) {
            abstand = d;
            beste   = i;
        }
    }
    return HZ_CODES[beste].code;
}
