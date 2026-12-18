/* Mischbetrieb Classic/FD (app/mischbetrieb), auf dem Host.
 *
 * Beginn beim ersten Hinweis, kein zweiter Beginn, solange Hinweise kommen; Ende nach
 * PARTNER_TIMEOUT_MS ohne Hinweis, auch ueber den Ueberlauf von millis; ein neuer Beginn danach;
 * Zuruecksetzen ohne Uebergang (docs/entwurf/stufe-3.md, 8 und 11).
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/app/mischbetrieb.h"
#include "../../src/konfig/parameter.h"

void setUp() {}
void tearDown() {}

namespace {

void test_beginn_und_ende(void)
{
    Mischbetrieb m;
    TEST_ASSERT_TRUE(mischbetrieb_tick(m, 1000) == MischUebergang::keiner);
    TEST_ASSERT_TRUE(mischbetrieb_hinweis(m, 1000) == MischUebergang::beginn);
    TEST_ASSERT_TRUE(m.erkannt);
    TEST_ASSERT_TRUE(mischbetrieb_hinweis(m, 1100) == MischUebergang::keiner);
    TEST_ASSERT_TRUE(mischbetrieb_hinweis(m, 1200) == MischUebergang::keiner);
    TEST_ASSERT_EQUAL_UINT32(3, m.hinweise);
    TEST_ASSERT_EQUAL_UINT32(1000, m.seit_ms);
    TEST_ASSERT_TRUE(mischbetrieb_tick(m, 1200 + PARTNER_TIMEOUT_MS - 1) == MischUebergang::keiner);
    TEST_ASSERT_TRUE(mischbetrieb_tick(m, 1200 + PARTNER_TIMEOUT_MS) == MischUebergang::ende);
    TEST_ASSERT_FALSE(m.erkannt);
    TEST_ASSERT_TRUE(mischbetrieb_tick(m, 1200 + PARTNER_TIMEOUT_MS + 1) == MischUebergang::keiner);

    TEST_ASSERT_TRUE(mischbetrieb_hinweis(m, 5000) == MischUebergang::beginn);
    TEST_ASSERT_EQUAL_UINT32(2, m.anzahl);
    TEST_ASSERT_EQUAL_UINT32(1, m.hinweise);
}

void test_ueberlauf_und_zuruecksetzen(void)
{
    Mischbetrieb m;
    const uint32_t start = 0xFFFFFF00U;
    TEST_ASSERT_TRUE(mischbetrieb_hinweis(m, start) == MischUebergang::beginn);
    TEST_ASSERT_TRUE(mischbetrieb_tick(m, start + 100) == MischUebergang::keiner); /* ueber 0 hinweg */
    TEST_ASSERT_TRUE(mischbetrieb_tick(m, start + PARTNER_TIMEOUT_MS) == MischUebergang::ende);

    mischbetrieb_hinweis(m, 10);
    mischbetrieb_zuruecksetzen(m);
    TEST_ASSERT_FALSE(m.erkannt);
    TEST_ASSERT_EQUAL_UINT32(0, m.anzahl);
    TEST_ASSERT_TRUE(mischbetrieb_tick(m, 10000) == MischUebergang::keiner);
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_beginn_und_ende);
    RUN_TEST(test_ueberlauf_und_zuruecksetzen);
    return UNITY_END();
}
