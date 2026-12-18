/* Latenzverteilung (diag/latenz), auf dem Host.
 *
 * Quantil als Obergrenze eines Fachs, hoechstens das Maximum; Rang mindestens 1;
 * eine bekannte Folge mit einem Wert je Fach; Werte im Ueberlauffach; ein Fach, das
 * bei 65 535 saettigt (docs/entwurf/stufe-2a.md, 2.5).
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/diag/latenz.h"

void setUp() {}
void tearDown() {}

namespace {

void test_leer_und_ein_wert(void)
{
    Verteilung v;
    TEST_ASSERT_EQUAL_UINT32(0, verteilung_quantil_us(v, 500));
    verteilung_eintragen(v, 250);
    TEST_ASSERT_EQUAL_UINT32(1, v.anzahl);
    TEST_ASSERT_EQUAL_UINT32(250, v.max_us);
    TEST_ASSERT_EQUAL_UINT32(250, verteilung_quantil_us(v, 500)); /* Fachgrenze 300, Maximum 250 */
    TEST_ASSERT_EQUAL_UINT32(250, verteilung_quantil_us(v, 950));
    TEST_ASSERT_EQUAL_UINT32(250, verteilung_quantil_us(v, 0));   /* Rang mindestens 1 */
}

void test_bekannte_folge(void)
{
    Verteilung v;
    for (uint32_t i = 1; i <= 100; ++i) {
        verteilung_eintragen(v, i * 100 - 50); /* 50, 150, ..., 9950 us: ein Wert je Fach */
    }
    TEST_ASSERT_EQUAL_UINT32(100, v.anzahl);
    TEST_ASSERT_EQUAL_UINT32(9950, v.max_us);
    TEST_ASSERT_EQUAL_UINT32(5000, verteilung_quantil_us(v, 500));
    TEST_ASSERT_EQUAL_UINT32(9500, verteilung_quantil_us(v, 950));
    TEST_ASSERT_EQUAL_UINT32(9950, verteilung_quantil_us(v, 1000));
    TEST_ASSERT_EQUAL_UINT32(9950, verteilung_quantil_us(v, 2000)); /* gedeckelt */
}

void test_ueberlauf_und_saettigung(void)
{
    Verteilung v;
    for (int i = 0; i < 90; ++i) {
        verteilung_eintragen(v, 1000); /* Fach 10 */
    }
    for (int i = 0; i < 10; ++i) {
        verteilung_eintragen(v, 20000); /* ueber 128 * 100 us */
    }
    TEST_ASSERT_EQUAL_UINT32(10, v.ueberlauf);
    TEST_ASSERT_EQUAL_UINT32(1100, verteilung_quantil_us(v, 900));
    TEST_ASSERT_EQUAL_UINT32(20000, verteilung_quantil_us(v, 950)); /* liegt im Ueberlauf */

    verteilung_leeren(v);
    TEST_ASSERT_EQUAL_UINT32(0, v.anzahl);
    for (uint32_t i = 0; i < 70000; ++i) {
        verteilung_eintragen(v, 10);
    }
    TEST_ASSERT_EQUAL_UINT16(65535, v.fach[0]);
    TEST_ASSERT_EQUAL_UINT32(70000, v.anzahl);
    TEST_ASSERT_EQUAL_UINT32(10, verteilung_quantil_us(v, 500));
    TEST_ASSERT_EQUAL_UINT32(10, verteilung_quantil_us(v, 950)); /* Rang 66 500 > 65 535: Maximum */
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_leer_und_ein_wert);
    RUN_TEST(test_bekannte_folge);
    RUN_TEST(test_ueberlauf_und_saettigung);
    return UNITY_END();
}
