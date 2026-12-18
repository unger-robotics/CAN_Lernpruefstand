/* T-L04 -- CAN-Signale (can/signale) gegen das Generat, auf dem Host.
 *
 * Roundtrip jeder Nachricht fuer Rolle A und B, ohne und mit Schleife, mit Minimum,
 * Maximum und 1000 Zufallswerten (fester Startwert); gepackt wird mit den
 * Funktionen von A, die Gegenprobe entpackt Rolle B mit denen von B. Kennungen wie
 * Auftrag Abschnitt 6; die ID-Abbildung der Schleife fuer beide Rollen (Auftrag 3,
 * docs/entwurf/stufe-2a.md 6.1); Einordnung eigener, fremder, unbekannter und zu
 * kurzer Rahmen; Saettigung, Hz-Stufe und Quelle gegen die Wertetabellen der DBC.
 * Alles im Format Classic -- Diagnose und Format prueft test_can_fd (Stufe 3).
 * Den Katalog selbst prueft tools/can_dbc_check.py (make can-pruefen).
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include <initializer_list>

#include "../../src/app/led_automat.h"
#include "../../src/can/generiert/lab_can.h"
#include "../../src/can/signale.h"

void setUp() {}
void tearDown() {}

namespace {

constexpr int ZUFALL_ANZAHL = 1000;

uint32_t zufall_stand = 20260912U;

uint32_t zufall()
{
    zufall_stand ^= zufall_stand << 13;
    zufall_stand ^= zufall_stand >> 17;
    zufall_stand ^= zufall_stand << 5;
    return zufall_stand;
}

/* Packt fuer A und B und liest zurueck: ohne Schleife beim Partner, mit Schleife
 * beim Absender selbst. */
template <typename Sig>
void pruefen(const Sig &signal, Art art, void (*gleich)(const Sig &, const Eingang &),
             void (*gegenprobe_b)(const CanFrame &, const Sig &))
{
    for (const Rolle absender : {Rolle::a, Rolle::b}) {
        const CanFrame frame = signale_frame(absender, signal);
        TEST_ASSERT_EQUAL_HEX32(signale_id(art, absender), frame.id);
        TEST_ASSERT_EQUAL_UINT8(CAN_FRAME_CLASSIC_BYTE, frame.laenge);
        for (const bool schleife : {false, true}) {
            Eingang     aus;
            const Rolle leser = schleife ? absender : signale_partner(absender);
            TEST_ASSERT_TRUE(signale_einordnen(frame, leser, schleife, false, aus) == Einordnung::partner);
            TEST_ASSERT_TRUE(aus.art == art);
            gleich(signal, aus);
        }
        if (absender == Rolle::b) {
            gegenprobe_b(frame, signal);
        }
    }
}

void ping_gleich(const SigPing &s, const Eingang &e)
{
    TEST_ASSERT_EQUAL_UINT32(s.zeitstempel_us, e.ping.zeitstempel_us);
    TEST_ASSERT_EQUAL_UINT8(s.folge, e.ping.folge);
}

void ping_b(const CanFrame &f, const SigPing &s)
{
    lab_can_b_ping_t roh{};
    TEST_ASSERT_TRUE(lab_can_b_ping_unpack(&roh, f.daten, f.laenge) >= 0);
    TEST_ASSERT_EQUAL_UINT32(s.zeitstempel_us, roh.zeitstempel_us);
    TEST_ASSERT_EQUAL_UINT8(s.folge, roh.folge);
}

void test_ping(void)
{
    SigPing hoch;
    hoch.zeitstempel_us = UINT32_MAX;
    hoch.folge          = UINT8_MAX;
    pruefen(SigPing{}, Art::ping, ping_gleich, ping_b);
    pruefen(hoch, Art::ping, ping_gleich, ping_b);
    for (int i = 0; i < ZUFALL_ANZAHL; ++i) {
        SigPing s;
        s.zeitstempel_us = zufall();
        s.folge          = static_cast<uint8_t>(zufall());
        pruefen(s, Art::ping, ping_gleich, ping_b);
    }
}

void pong_gleich(const SigPong &s, const Eingang &e)
{
    TEST_ASSERT_EQUAL_UINT32(s.echo_zeitstempel_us, e.pong.echo_zeitstempel_us);
    TEST_ASSERT_EQUAL_UINT8(s.folge, e.pong.folge);
    TEST_ASSERT_EQUAL_UINT16(s.intern_us, e.pong.intern_us);
}

void pong_b(const CanFrame &f, const SigPong &s)
{
    lab_can_b_pong_t roh{};
    TEST_ASSERT_TRUE(lab_can_b_pong_unpack(&roh, f.daten, f.laenge) >= 0);
    TEST_ASSERT_EQUAL_UINT32(s.echo_zeitstempel_us, roh.echo_zeitstempel_us);
    TEST_ASSERT_EQUAL_UINT8(s.folge, roh.folge);
    TEST_ASSERT_EQUAL_UINT16(s.intern_us, roh.intern_us);
}

void test_pong(void)
{
    SigPong hoch;
    hoch.echo_zeitstempel_us = UINT32_MAX;
    hoch.folge               = UINT8_MAX;
    hoch.intern_us           = UINT16_MAX;
    pruefen(SigPong{}, Art::pong, pong_gleich, pong_b);
    pruefen(hoch, Art::pong, pong_gleich, pong_b);
    for (int i = 0; i < ZUFALL_ANZAHL; ++i) {
        SigPong s;
        s.echo_zeitstempel_us = zufall();
        s.folge               = static_cast<uint8_t>(zufall());
        s.intern_us           = static_cast<uint16_t>(zufall());
        pruefen(s, Art::pong, pong_gleich, pong_b);
    }
}

void befehl_gleich(const SigLedBefehl &s, const Eingang &e)
{
    TEST_ASSERT_TRUE(s.soll == e.befehl.soll);
    TEST_ASSERT_EQUAL_UINT8(s.zaehler, e.befehl.zaehler);
    TEST_ASSERT_EQUAL_UINT32(s.zeitstempel_us, e.befehl.zeitstempel_us);
}

void befehl_b(const CanFrame &f, const SigLedBefehl &s)
{
    lab_can_b_led_befehl_t roh{};
    TEST_ASSERT_TRUE(lab_can_b_led_befehl_unpack(&roh, f.daten, f.laenge) >= 0);
    TEST_ASSERT_EQUAL_UINT8(s.soll ? 1 : 0, roh.soll);
    TEST_ASSERT_EQUAL_UINT8(s.zaehler, roh.zaehler);
    TEST_ASSERT_EQUAL_UINT32(s.zeitstempel_us, roh.zeitstempel_us);
}

void test_led_befehl(void)
{
    SigLedBefehl hoch;
    hoch.soll           = true;
    hoch.zaehler        = UINT8_MAX;
    hoch.zeitstempel_us = UINT32_MAX;
    pruefen(SigLedBefehl{}, Art::led_befehl, befehl_gleich, befehl_b);
    pruefen(hoch, Art::led_befehl, befehl_gleich, befehl_b);
    for (int i = 0; i < ZUFALL_ANZAHL; ++i) {
        SigLedBefehl s;
        s.soll           = (zufall() & 1U) != 0;
        s.zaehler        = static_cast<uint8_t>(zufall());
        s.zeitstempel_us = zufall();
        pruefen(s, Art::led_befehl, befehl_gleich, befehl_b);
    }
}

void taster_gleich(const SigTaster &s, const Eingang &e)
{
    TEST_ASSERT_TRUE(s.gedrueckt == e.taster.gedrueckt);
    TEST_ASSERT_EQUAL_UINT16(s.betaetigungen, e.taster.betaetigungen);
    TEST_ASSERT_EQUAL_UINT16(s.rohflanken, e.taster.rohflanken);
    TEST_ASSERT_EQUAL_UINT16(s.druckdauer_ms, e.taster.druckdauer_ms);
}

void taster_b(const CanFrame &f, const SigTaster &s)
{
    lab_can_b_taster_t roh{};
    TEST_ASSERT_TRUE(lab_can_b_taster_unpack(&roh, f.daten, f.laenge) >= 0);
    TEST_ASSERT_EQUAL_UINT8(s.gedrueckt ? 1 : 0, roh.gedrueckt);
    TEST_ASSERT_EQUAL_UINT16(s.betaetigungen, roh.betaetigungen);
    TEST_ASSERT_EQUAL_UINT16(s.rohflanken, roh.rohflanken);
    TEST_ASSERT_EQUAL_UINT16(s.druckdauer_ms, roh.druckdauer_ms);
}

void test_taster(void)
{
    SigTaster hoch;
    hoch.gedrueckt     = true;
    hoch.betaetigungen = UINT16_MAX;
    hoch.rohflanken    = UINT16_MAX;
    hoch.druckdauer_ms = UINT16_MAX;
    pruefen(SigTaster{}, Art::taster, taster_gleich, taster_b);
    pruefen(hoch, Art::taster, taster_gleich, taster_b);
    for (int i = 0; i < ZUFALL_ANZAHL; ++i) {
        SigTaster s;
        s.gedrueckt     = (zufall() & 1U) != 0;
        s.betaetigungen = static_cast<uint16_t>(zufall());
        s.rohflanken    = static_cast<uint16_t>(zufall());
        s.druckdauer_ms = static_cast<uint16_t>(zufall());
        pruefen(s, Art::taster, taster_gleich, taster_b);
    }
}

void status_gleich(const SigLedStatus &s, const Eingang &e)
{
    TEST_ASSERT_TRUE(s.soll == e.status.soll);
    TEST_ASSERT_TRUE(s.blinkt == e.status.blinkt);
    TEST_ASSERT_EQUAL_UINT8(s.hell_prozent, e.status.hell_prozent);
    TEST_ASSERT_EQUAL_UINT8(s.hz_stufe, e.status.hz_stufe);
    TEST_ASSERT_EQUAL_UINT8(s.quelle, e.status.quelle);
    TEST_ASSERT_EQUAL_UINT16(s.seit_ms, e.status.seit_ms);
}

void status_b(const CanFrame &f, const SigLedStatus &s)
{
    lab_can_b_led_status_t roh{};
    TEST_ASSERT_TRUE(lab_can_b_led_status_unpack(&roh, f.daten, f.laenge) >= 0);
    TEST_ASSERT_EQUAL_UINT8(s.soll ? 1 : 0, roh.soll);
    TEST_ASSERT_EQUAL_UINT8(s.blinkt ? 1 : 0, roh.blinkt);
    TEST_ASSERT_EQUAL_UINT8(s.hell_prozent, roh.hell_prozent);
    TEST_ASSERT_EQUAL_UINT8(s.hz_stufe, roh.hz_stufe);
    TEST_ASSERT_EQUAL_UINT8(s.quelle, roh.quelle);
    TEST_ASSERT_EQUAL_UINT16(s.seit_ms, roh.seit_ms);
    TEST_ASSERT_TRUE(lab_can_b_led_status_hell_prozent_is_in_range(roh.hell_prozent));
    TEST_ASSERT_TRUE(lab_can_b_led_status_quelle_is_in_range(roh.quelle));
}

void test_led_status(void)
{
    SigLedStatus hoch;
    hoch.soll         = true;
    hoch.blinkt       = true;
    hoch.hell_prozent = 100;
    hoch.hz_stufe     = 2;
    hoch.quelle       = 5;
    hoch.seit_ms      = UINT16_MAX;
    pruefen(SigLedStatus{}, Art::led_status, status_gleich, status_b);
    pruefen(hoch, Art::led_status, status_gleich, status_b);
    for (int i = 0; i < ZUFALL_ANZAHL; ++i) {
        SigLedStatus s;
        s.soll         = (zufall() & 1U) != 0;
        s.blinkt       = (zufall() & 1U) != 0;
        s.hell_prozent = static_cast<uint8_t>(zufall() % 101U);
        s.hz_stufe     = static_cast<uint8_t>(zufall() % 3U);
        s.quelle       = static_cast<uint8_t>(zufall() % 6U);
        s.seit_ms      = static_cast<uint16_t>(zufall());
        pruefen(s, Art::led_status, status_gleich, status_b);
    }
}

void quittung_gleich(const SigQuittung &s, const Eingang &e)
{
    TEST_ASSERT_EQUAL_UINT8(s.zaehler, e.quittung.zaehler);
    TEST_ASSERT_EQUAL_UINT32(s.echo_zeitstempel_us, e.quittung.echo_zeitstempel_us);
    TEST_ASSERT_EQUAL_UINT16(s.intern_us, e.quittung.intern_us);
}

void quittung_b(const CanFrame &f, const SigQuittung &s)
{
    lab_can_b_quittung_t roh{};
    TEST_ASSERT_TRUE(lab_can_b_quittung_unpack(&roh, f.daten, f.laenge) >= 0);
    TEST_ASSERT_EQUAL_UINT8(s.zaehler, roh.zaehler);
    TEST_ASSERT_EQUAL_UINT32(s.echo_zeitstempel_us, roh.echo_zeitstempel_us);
    TEST_ASSERT_EQUAL_UINT16(s.intern_us, roh.intern_us);
}

void test_quittung(void)
{
    SigQuittung hoch;
    hoch.zaehler             = UINT8_MAX;
    hoch.echo_zeitstempel_us = UINT32_MAX;
    hoch.intern_us           = UINT16_MAX;
    pruefen(SigQuittung{}, Art::quittung, quittung_gleich, quittung_b);
    pruefen(hoch, Art::quittung, quittung_gleich, quittung_b);
    for (int i = 0; i < ZUFALL_ANZAHL; ++i) {
        SigQuittung s;
        s.zaehler             = static_cast<uint8_t>(zufall());
        s.echo_zeitstempel_us = zufall();
        s.intern_us           = static_cast<uint16_t>(zufall());
        pruefen(s, Art::quittung, quittung_gleich, quittung_b);
    }
}

void heartbeat_gleich(const SigHeartbeat &s, const Eingang &e)
{
    TEST_ASSERT_EQUAL_UINT8(s.alive, e.heartbeat.alive);
    TEST_ASSERT_EQUAL_UINT32(s.laufzeit_s, e.heartbeat.laufzeit_s);
    TEST_ASSERT_EQUAL_UINT8(s.zustand, e.heartbeat.zustand);
    TEST_ASSERT_TRUE(s.fd == e.heartbeat.fd);
    TEST_ASSERT_EQUAL_UINT8(s.stufe, e.heartbeat.stufe);
    TEST_ASSERT_TRUE(s.flut == e.heartbeat.flut);
}

void heartbeat_b(const CanFrame &f, const SigHeartbeat &s)
{
    lab_can_b_heartbeat_t roh{};
    TEST_ASSERT_TRUE(lab_can_b_heartbeat_unpack(&roh, f.daten, f.laenge) >= 0);
    TEST_ASSERT_EQUAL_UINT8(s.alive, roh.alive);
    TEST_ASSERT_EQUAL_UINT32(s.laufzeit_s, roh.laufzeit_s);
    TEST_ASSERT_EQUAL_UINT8(s.zustand, roh.zustand);
    TEST_ASSERT_EQUAL_UINT8(s.fd ? 1 : 0, roh.fd);
    TEST_ASSERT_EQUAL_UINT8(s.stufe, roh.stufe);
    TEST_ASSERT_EQUAL_UINT8(s.flut ? 1 : 0, roh.flut);
}

void test_heartbeat(void)
{
    SigHeartbeat hoch;
    hoch.alive      = UINT8_MAX;
    hoch.laufzeit_s = 0xFFFFFFU; /* 24 Bit */
    hoch.zustand    = 7;
    hoch.fd         = true;
    hoch.stufe      = 3;
    hoch.flut       = true;
    pruefen(SigHeartbeat{}, Art::heartbeat, heartbeat_gleich, heartbeat_b);
    pruefen(hoch, Art::heartbeat, heartbeat_gleich, heartbeat_b);
    for (int i = 0; i < ZUFALL_ANZAHL; ++i) {
        SigHeartbeat s;
        s.alive      = static_cast<uint8_t>(zufall());
        s.laufzeit_s = zufall() & 0xFFFFFFU;
        s.zustand    = static_cast<uint8_t>(zufall() % 8U);
        s.fd         = (zufall() & 1U) != 0;
        s.stufe      = static_cast<uint8_t>(zufall() % 4U);
        s.flut       = (zufall() & 1U) != 0;
        pruefen(s, Art::heartbeat, heartbeat_gleich, heartbeat_b);
    }
}

void fehler_gleich(const SigFehler &s, const Eingang &e)
{
    TEST_ASSERT_EQUAL_UINT8(s.tec, e.fehler.tec);
    TEST_ASSERT_EQUAL_UINT8(s.rec, e.fehler.rec);
    TEST_ASSERT_TRUE(s.bus_off == e.fehler.bus_off);
    TEST_ASSERT_EQUAL_UINT8(s.rx_ueberlauf, e.fehler.rx_ueberlauf);
    TEST_ASSERT_EQUAL_UINT16(s.deadline_verfehlt, e.fehler.deadline_verfehlt);
    TEST_ASSERT_EQUAL_UINT8(s.partner_timeout, e.fehler.partner_timeout);
}

void fehler_b(const CanFrame &f, const SigFehler &s)
{
    lab_can_b_fehler_t roh{};
    TEST_ASSERT_TRUE(lab_can_b_fehler_unpack(&roh, f.daten, f.laenge) >= 0);
    TEST_ASSERT_EQUAL_UINT8(s.tec, roh.tec);
    TEST_ASSERT_EQUAL_UINT8(s.rec, roh.rec);
    TEST_ASSERT_EQUAL_UINT8(s.bus_off ? 1 : 0, roh.bus_off);
    TEST_ASSERT_EQUAL_UINT8(s.rx_ueberlauf, roh.rx_ueberlauf);
    TEST_ASSERT_EQUAL_UINT16(s.deadline_verfehlt, roh.deadline_verfehlt);
    TEST_ASSERT_EQUAL_UINT8(s.partner_timeout, roh.partner_timeout);
}

void test_fehler(void)
{
    SigFehler hoch;
    hoch.tec               = UINT8_MAX;
    hoch.rec               = UINT8_MAX;
    hoch.bus_off           = true;
    hoch.rx_ueberlauf      = UINT8_MAX;
    hoch.deadline_verfehlt = UINT16_MAX;
    hoch.partner_timeout   = UINT8_MAX;
    pruefen(SigFehler{}, Art::fehler, fehler_gleich, fehler_b);
    pruefen(hoch, Art::fehler, fehler_gleich, fehler_b);
    for (int i = 0; i < ZUFALL_ANZAHL; ++i) {
        SigFehler s;
        s.tec               = static_cast<uint8_t>(zufall());
        s.rec               = static_cast<uint8_t>(zufall());
        s.bus_off           = (zufall() & 1U) != 0;
        s.rx_ueberlauf      = static_cast<uint8_t>(zufall());
        s.deadline_verfehlt = static_cast<uint16_t>(zufall());
        s.partner_timeout   = static_cast<uint8_t>(zufall());
        pruefen(s, Art::fehler, fehler_gleich, fehler_b);
    }
}

void test_kennungen(void)
{
    const struct {
        Art      art;
        uint32_t a;
        uint32_t b;
    } soll[] = {
        {Art::ping, 0x080, 0x082},       {Art::pong, 0x083, 0x081},     {Art::led_befehl, 0x100, 0x110},
        {Art::taster, 0x101, 0x111},     {Art::led_status, 0x102, 0x112}, {Art::quittung, 0x103, 0x113},
        {Art::heartbeat, 0x120, 0x121},  {Art::fehler, 0x130, 0x131},
    };
    for (const auto &k : soll) {
        TEST_ASSERT_EQUAL_HEX32(k.a, signale_id(k.art, Rolle::a));
        TEST_ASSERT_EQUAL_HEX32(k.b, signale_id(k.art, Rolle::b));
    }
    TEST_ASSERT_EQUAL_HEX32(LAB_CAN_A_PING_FRAME_ID, signale_id(Art::ping, Rolle::a));
    TEST_ASSERT_EQUAL_HEX32(LAB_CAN_B_QUITTUNG_FRAME_ID, signale_id(Art::quittung, Rolle::b));
    TEST_ASSERT_EQUAL_HEX32(0, signale_id(Art::anzahl, Rolle::a));
    TEST_ASSERT_TRUE(signale_partner(Rolle::a) == Rolle::b);
    TEST_ASSERT_TRUE(signale_partner(Rolle::b) == Rolle::a);
    TEST_ASSERT_EQUAL_STRING("led_status", signale_art_name(Art::led_status));
}

void test_abbildung_schleife(void)
{
    /* Rolle A liest in der Schleife ihre Kennungen als die von B (Auftrag 3), B umgekehrt. */
    const uint32_t paare[][2] = {{0x080, 0x082}, {0x083, 0x081}, {0x100, 0x110}, {0x101, 0x111},
                                 {0x102, 0x112}, {0x103, 0x113}, {0x120, 0x121}, {0x130, 0x131},
                                 {0x140, 0x141}};
    for (const auto &paar : paare) {
        TEST_ASSERT_EQUAL_HEX32(paar[1], signale_abbilden(paar[0], Rolle::a, true));
        TEST_ASSERT_EQUAL_HEX32(paar[0], signale_abbilden(paar[1], Rolle::b, true));
        TEST_ASSERT_EQUAL_HEX32(paar[1], signale_abbilden(paar[1], Rolle::a, true)); /* Partner-Kennung bleibt */
        TEST_ASSERT_EQUAL_HEX32(paar[0], signale_abbilden(paar[0], Rolle::a, false)); /* ohne Schleife keine */
    }
    TEST_ASSERT_EQUAL_HEX32(0x7FF, signale_abbilden(0x7FF, Rolle::a, true));
}

void test_einordnung(void)
{
    SigHeartbeat hb;
    hb.alive = 7;
    Eingang        aus;
    const CanFrame von_a = signale_frame(Rolle::a, hb);
    TEST_ASSERT_TRUE(signale_einordnen(von_a, Rolle::a, true, false, aus) == Einordnung::partner);
    TEST_ASSERT_EQUAL_UINT8(7, aus.heartbeat.alive);
    TEST_ASSERT_TRUE(signale_einordnen(von_a, Rolle::a, false, false, aus) == Einordnung::eigen);
    TEST_ASSERT_TRUE(signale_einordnen(von_a, Rolle::b, false, false, aus) == Einordnung::partner);
    TEST_ASSERT_TRUE(signale_einordnen(von_a, Rolle::b, true, false, aus) == Einordnung::fremd);

    CanFrame kurz = von_a;
    kurz.laenge   = 7;
    TEST_ASSERT_TRUE(signale_einordnen(kurz, Rolle::b, false, false, aus) == Einordnung::laenge);

    CanFrame f;
    f.laenge = 8;
    for (const uint32_t id : {0x7FFU, 0x000U, 0x142U, 0x084U}) {
        f.id = id;
        TEST_ASSERT_TRUE(signale_einordnen(f, Rolle::a, true, false, aus) == Einordnung::unbekannt);
        TEST_ASSERT_TRUE(signale_einordnen(f, Rolle::b, false, true, aus) == Einordnung::unbekannt);
    }
}

void test_saettigung_und_werte(void)
{
    TEST_ASSERT_EQUAL_UINT32(65535, signale_saettigen(70000, 0xFFFFU));
    TEST_ASSERT_EQUAL_UINT32(123, signale_saettigen(123, 0xFFFFU));
    TEST_ASSERT_EQUAL_UINT32(0xFFFFFFU, signale_saettigen(0xFFFFFFFFU, 0xFFFFFFU));

    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_LED_STATUS_HZ_STUFE_HZ_1000_CHOICE, signale_hz_stufe(1000));
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_LED_STATUS_HZ_STUFE_HZ_5000_CHOICE, signale_hz_stufe(5000));
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_LED_STATUS_HZ_STUFE_HZ_1000_CHOICE, signale_hz_stufe(0)); /* LEDC lieferte 0: naechste Stufe */
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_LED_STATUS_HZ_STUFE_HZ_1000_CHOICE, signale_hz_stufe(100)); /* keine Stufe mehr, Code 0 kommt nicht vor */
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_LED_STATUS_HZ_STUFE_HZ_5000_CHOICE, signale_hz_stufe(4000));

    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_LED_STATUS_QUELLE_START_CHOICE, static_cast<uint8_t>(Quelle::start));
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_LED_STATUS_QUELLE_TASTER_CHOICE, static_cast<uint8_t>(Quelle::taster));
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_LED_STATUS_QUELLE_BEFEHL_CHOICE, static_cast<uint8_t>(Quelle::befehl));
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_LED_STATUS_QUELLE_DASHBOARD_CHOICE, static_cast<uint8_t>(Quelle::web));
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_LED_STATUS_QUELLE_BLINKTEST_CHOICE, static_cast<uint8_t>(Quelle::blinken));
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_LED_STATUS_QUELLE_CAN_CHOICE, static_cast<uint8_t>(Quelle::can));
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_kennungen);
    RUN_TEST(test_abbildung_schleife);
    RUN_TEST(test_einordnung);
    RUN_TEST(test_saettigung_und_werte);
    RUN_TEST(test_ping);
    RUN_TEST(test_pong);
    RUN_TEST(test_led_befehl);
    RUN_TEST(test_taster);
    RUN_TEST(test_led_status);
    RUN_TEST(test_quittung);
    RUN_TEST(test_heartbeat);
    RUN_TEST(test_fehler);
    return UNITY_END();
}
