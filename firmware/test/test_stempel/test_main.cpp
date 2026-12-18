/* Stempel von L1 (app/stempel), auf dem Host (docs/entwurf/stufe-2a.md, 4.1;
 * docs/entwurf/stufe-2b.md, 6).
 *
 * Schleife: stempel_l1 sofort mit der Quittung, Bitlage wie bis Stufe 2a, Saettigung der
 * Tick-Abstaende und Lagen; fremder Zaehler ohne Satz; am Tickende nichts. Zwei Knoten: der
 * Druecker stempelt Druck und Quittung, der Empfaenger Empfang und ledcWrite, beide erst am
 * Tickende mit den Rahmen des Ticks; beide im selben Tick; eine Quittung zu einem anderen
 * Zaehler; jeder Satz nur einmal.
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/app/stempel.h"
#include "../../src/app/zustand.h"

void setUp() {}
void tearDown() {}

namespace {

TickLage lage(uint32_t tick, uint32_t us)
{
    TickLage l;
    l.tick = tick;
    l.us   = us;
    return l;
}

void test_schleife(void)
{
    Stempel s;
    LogSatz satz;
    stempel_druck(s, 5, lage(10, 300));
    stempel_befehl(s, 5, lage(11, 150), lage(11, 400), true);
    TEST_ASSERT_TRUE(stempel_quittung(s, 5, lage(12, 250), true, 777, satz));
    TEST_ASSERT_EQUAL(LogTyp::stempel_l1, satz.typ);
    TEST_ASSERT_EQUAL_UINT32(777, satz.t_ms);
    TEST_ASSERT_EQUAL_UINT32(5U | 1U << 8 | 1U << 16, satz.a);
    TEST_ASSERT_EQUAL_UINT32(300, satz.b);
    TEST_ASSERT_EQUAL_UINT32(150U | 400U << 16, satz.c);
    TEST_ASSERT_EQUAL_UINT32(250, satz.d);

    LogSatz saetze[STEMPEL_SAETZE];
    TEST_ASSERT_EQUAL_UINT32(0, stempel_tickende(s, 2, 1, 500, 777, saetze));

    TEST_ASSERT_FALSE(stempel_quittung(s, 6, lage(12, 250), true, 777, satz)); /* anderer Zaehler */
}

void test_schleife_saettigung(void)
{
    Stempel s;
    LogSatz satz;
    stempel_druck(s, 9, lage(0, 1));
    stempel_befehl(s, 9, lage(300, 70000), lage(300, 80000), true);
    TEST_ASSERT_TRUE(stempel_quittung(s, 9, lage(1000, 2), true, 0, satz));
    TEST_ASSERT_EQUAL_UINT32(9U | 255U << 8 | 255U << 16, satz.a);
    TEST_ASSERT_EQUAL_UINT32(65535U | 65535U << 16, satz.c);
}

void test_druecker(void)
{
    Stempel s;
    LogSatz satz;
    LogSatz saetze[STEMPEL_SAETZE];
    stempel_druck(s, 7, lage(100, 200));
    TEST_ASSERT_EQUAL_UINT32(0, stempel_tickende(s, 0, 1, 450, 1, saetze)); /* Drucktakt: noch nichts */
    TEST_ASSERT_FALSE(stempel_quittung(s, 8, lage(102, 180), false, 2, satz)); /* anderer Zaehler */
    TEST_ASSERT_EQUAL_UINT32(0, stempel_tickende(s, 1, 0, 450, 2, saetze));
    TEST_ASSERT_FALSE(stempel_quittung(s, 7, lage(102, 180), false, 2, satz));
    TEST_ASSERT_EQUAL_UINT32(1, stempel_tickende(s, 1, 0, 520, 2, saetze));
    TEST_ASSERT_EQUAL(LogTyp::stempel_druck, saetze[0].typ);
    TEST_ASSERT_EQUAL_UINT32(2, saetze[0].t_ms);
    TEST_ASSERT_EQUAL_UINT32(7U | 2U << 8 | 1U << 16 | 0U << 24, saetze[0].a);
    TEST_ASSERT_EQUAL_UINT32(200, saetze[0].b);
    TEST_ASSERT_EQUAL_UINT32(180, saetze[0].c);
    TEST_ASSERT_EQUAL_UINT32(520, saetze[0].d);
    TEST_ASSERT_EQUAL_UINT32(0, stempel_tickende(s, 1, 0, 520, 3, saetze)); /* nur einmal */
}

void test_empfaenger(void)
{
    Stempel s;
    LogSatz saetze[STEMPEL_SAETZE];
    stempel_befehl(s, 9, lage(50, 120), lage(50, 330), false);
    TEST_ASSERT_EQUAL_UINT32(1, stempel_tickende(s, 3, 2, 610, 4, saetze));
    TEST_ASSERT_EQUAL(LogTyp::stempel_befehl, saetze[0].typ);
    TEST_ASSERT_EQUAL_UINT32(9U | 3U << 16 | 2U << 24, saetze[0].a);
    TEST_ASSERT_EQUAL_UINT32(120, saetze[0].b);
    TEST_ASSERT_EQUAL_UINT32(330, saetze[0].c);
    TEST_ASSERT_EQUAL_UINT32(610, saetze[0].d);
    TEST_ASSERT_EQUAL_UINT32(0, stempel_tickende(s, 3, 2, 610, 5, saetze));
}

void test_beide_im_selben_tick(void)
{
    Stempel s;
    LogSatz satz;
    LogSatz saetze[STEMPEL_SAETZE];
    stempel_druck(s, 1, lage(10, 100));
    stempel_quittung(s, 1, lage(12, 90), false, 12, satz);
    stempel_befehl(s, 4, lage(12, 200), lage(12, 380), false);
    TEST_ASSERT_EQUAL_UINT32(2, stempel_tickende(s, 300, 1000, 700, 12, saetze));
    TEST_ASSERT_EQUAL(LogTyp::stempel_druck, saetze[0].typ);
    TEST_ASSERT_EQUAL(LogTyp::stempel_befehl, saetze[1].typ);
    TEST_ASSERT_EQUAL_UINT32(255U << 16 | 255U << 24, saetze[1].a & 0xFFFF0000U); /* rx und tx gesaettigt */
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_schleife);
    RUN_TEST(test_schleife_saettigung);
    RUN_TEST(test_druecker);
    RUN_TEST(test_empfaenger);
    RUN_TEST(test_beide_im_selben_tick);
    return UNITY_END();
}
