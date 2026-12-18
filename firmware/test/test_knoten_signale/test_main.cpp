/* Signale des Knotens aus dem Zustand (app/knoten_signale), auf dem Host.
 *
 * Saettigung auf die Signalbreiten des Katalogs; Hz-Stufe und Quelle; Druckdauer
 * laufend und nach dem Loslassen; Fehlerzaehler aus CiTREC; Heartbeat mit OPMOD,
 * Laufzeit in Sekunden und Stufe (docs/entwurf/stufe-2a.md, 6); Diagnose mit Postfach, Kennung und
 * gesaettigter RTT (docs/entwurf/stufe-3.md, 5.1).
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/app/knoten_signale.h"

void setUp() {}
void tearDown() {}

namespace {

void test_led_status(void)
{
    Zustand z;
    z.led.pwm_hz = 5000;
    led_setzen(z.led, true, Quelle::can, 1000);
    SigLedStatus s = knoten_led_status(z, 1500);
    TEST_ASSERT_TRUE(s.soll);
    TEST_ASSERT_FALSE(s.blinkt);
    TEST_ASSERT_EQUAL_UINT8(50, s.hell_prozent);
    TEST_ASSERT_EQUAL_UINT8(2, s.hz_stufe);
    TEST_ASSERT_EQUAL_UINT8(5, s.quelle);
    TEST_ASSERT_EQUAL_UINT16(500, s.seit_ms);
    s = knoten_led_status(z, 71000);
    TEST_ASSERT_EQUAL_UINT16(65535, s.seit_ms); /* 70 s, gesaettigt */

    blinken_starten(z.led, 3, 2000);
    TEST_ASSERT_TRUE(knoten_led_status(z, 2000).blinkt);
    TEST_ASSERT_EQUAL_UINT8(4, knoten_led_status(z, 2000).quelle);
}

void test_taster(void)
{
    Zustand z;
    z.rohflanken = 70000;
    taster_tick(z.taster, true, 100, 1);
    taster_tick(z.taster, true, 120, 1); /* entprellt gedrueckt bei 120 ms */
    SigTaster s = knoten_taster(z, 400);
    TEST_ASSERT_TRUE(s.gedrueckt);
    TEST_ASSERT_EQUAL_UINT16(1, s.betaetigungen);
    TEST_ASSERT_EQUAL_UINT16(280, s.druckdauer_ms);
    TEST_ASSERT_EQUAL_UINT16(65535, s.rohflanken); /* gesaettigt */

    taster_tick(z.taster, false, 500, 2);
    taster_tick(z.taster, false, 530, 2); /* losgelassen */
    s = knoten_taster(z, 1000);
    TEST_ASSERT_FALSE(s.gedrueckt);
    TEST_ASSERT_EQUAL_UINT16(taster_letztes(z.taster).dauer_ms, s.druckdauer_ms);
    TEST_ASSERT_TRUE(s.druckdauer_ms > 0);
}

void test_fehler(void)
{
    Zustand z;
    z.can.trec                = TREC_BUS_OFF | 0x8003U;
    z.can.rx_ueberlauf        = 300;
    z.kreuz.deadline_verfehlt = 70000;
    z.kreuz.partner.timeouts  = 256;
    const SigFehler s         = knoten_fehler(z);
    TEST_ASSERT_EQUAL_UINT8(128, s.tec);
    TEST_ASSERT_EQUAL_UINT8(3, s.rec);
    TEST_ASSERT_TRUE(s.bus_off);
    TEST_ASSERT_EQUAL_UINT8(255, s.rx_ueberlauf);
    TEST_ASSERT_EQUAL_UINT16(65535, s.deadline_verfehlt);
    TEST_ASSERT_EQUAL_UINT8(255, s.partner_timeout);
}

void test_heartbeat(void)
{
    Zustand z;
    z.can.opmod    = OPMOD_SCHLEIFE_EXTERN;
    SigHeartbeat s = knoten_heartbeat(z, 59999, 7, false, 2);
    TEST_ASSERT_EQUAL_UINT8(7, s.alive);
    TEST_ASSERT_EQUAL_UINT32(59, s.laufzeit_s);
    TEST_ASSERT_EQUAL_UINT8(5, s.zustand);
    TEST_ASSERT_FALSE(s.fd);
    TEST_ASSERT_EQUAL_UINT8(2, s.stufe);
    TEST_ASSERT_FALSE(s.flut);

    z.can.opmod = 0xFF;
    s           = knoten_heartbeat(z, 0xFFFFFFFFU, 0, true, 7);
    TEST_ASSERT_EQUAL_UINT32(4294967U, s.laufzeit_s); /* passt in 24 Bit */
    TEST_ASSERT_EQUAL_UINT8(7, s.zustand);            /* 3 Bit */
    TEST_ASSERT_TRUE(s.fd);
    TEST_ASSERT_EQUAL_UINT8(3, s.stufe);              /* 2 Bit */

    z.can.flut.laeuft = true; /* Flag, solange die eigene Flut laeuft (Stufe 2b) */
    TEST_ASSERT_TRUE(knoten_heartbeat(z, 0, 1, false, 2).flut);
}

void test_diagnose(void)
{
    Zustand z;
    z.lauf.tick_max_us   = 1234;
    z.latenz.rtt_p50_us  = 2200;
    z.latenz.rtt_p95_us  = 70000; /* ueber 16 Bit */
    z.kreuz.rtt_max_us   = 0xFFFFFFFFU;
    DiagPost post;
    post.heap_frei   = 245000;
    post.heap_min    = 231000;
    post.http_max_us = 12300;
    const char kennung[] = "04f3e51+09162211";
    const SigDiagnose s  = knoten_diagnose(z, post, kennung);
    TEST_ASSERT_EQUAL_UINT32(245000, s.heap_frei);
    TEST_ASSERT_EQUAL_UINT32(231000, s.heap_min);
    TEST_ASSERT_EQUAL_UINT32(1234, s.tick_max_us);
    TEST_ASSERT_EQUAL_UINT32(12300, s.http_max_us);
    TEST_ASSERT_EQUAL_UINT16(2200, s.rtt_p50_us);
    TEST_ASSERT_EQUAL_UINT16(65535, s.rtt_p95_us);
    TEST_ASSERT_EQUAL_UINT16(65535, s.rtt_max_us);
    TEST_ASSERT_EQUAL_MEMORY(kennung, s.kennung, SIG_KENNUNG_ZEICHEN);
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_led_status);
    RUN_TEST(test_taster);
    RUN_TEST(test_fehler);
    RUN_TEST(test_heartbeat);
    RUN_TEST(test_diagnose);
    return UNITY_END();
}
