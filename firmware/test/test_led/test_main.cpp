/* T-L02 und T-L03 -- LED-Automat und Tastgrad (app/led_automat), auf dem Host.
 *
 * T-L02: Quellenwechsel, Blinktest dreimal mit 200 ms, Abbruch stellt erst den
 *        Vorzustand her und schaltet dann, hell_setzen wirkt nur bei "an",
 *        Rueckfallregel der Frequenz.
 * T-L03: tastgrad() fuer aktiv LOW -- 0 % -> 255, 50 % -> 128, 100 % -> 0; die
 *        README (D6) nennt fuer 20 % den Wert 205.
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/app/led_automat.h"

void setUp() {}
void tearDown() {}

namespace {

void test_tastgrad(void)
{
    TEST_ASSERT_TRUE(LED_AKTIV_LOW);
    TEST_ASSERT_EQUAL_UINT32(255, tastgrad(0)); /* ledcWrite macht daraus 256 */
    TEST_ASSERT_EQUAL_UINT32(205, tastgrad(20));
    TEST_ASSERT_EQUAL_UINT32(128, tastgrad(50));
    TEST_ASSERT_EQUAL_UINT32(0, tastgrad(100));
}

void test_quellenwechsel(void)
{
    LedZustand led;
    led_setzen(led, true, Quelle::taster, 100);
    TEST_ASSERT_TRUE(led.soll);
    TEST_ASSERT_EQUAL_UINT32(100, led.seit_ms);
    TEST_ASSERT_EQUAL_UINT32(128, led.tastgrad);
    TEST_ASSERT_EQUAL_UINT32(1, led.generation);

    led_setzen(led, true, Quelle::web, 200); /* nur die Quelle wechselt */
    TEST_ASSERT_EQUAL_UINT32(200, led.seit_ms);

    led_setzen(led, true, Quelle::web, 300); /* nichts wechselt: seit bleibt, generation steigt */
    TEST_ASSERT_EQUAL_UINT32(200, led.seit_ms);
    TEST_ASSERT_EQUAL_UINT32(3, led.generation);

    led_umschalten(led, Quelle::befehl, 400);
    TEST_ASSERT_FALSE(led.soll);
    TEST_ASSERT_TRUE(led.quelle == Quelle::befehl);
    TEST_ASSERT_EQUAL_UINT32(255, led.tastgrad);
    TEST_ASSERT_EQUAL_UINT32(400, led.seit_ms);
}

void test_quelle_name(void)
{
    TEST_ASSERT_EQUAL_STRING("start", quelle_name(Quelle::start));
    TEST_ASSERT_EQUAL_STRING("taster", quelle_name(Quelle::taster));
    TEST_ASSERT_EQUAL_STRING("befehl", quelle_name(Quelle::befehl));
    TEST_ASSERT_EQUAL_STRING("dashboard", quelle_name(Quelle::web));
    TEST_ASSERT_EQUAL_STRING("blinktest", quelle_name(Quelle::blinken));
    TEST_ASSERT_EQUAL_STRING("can", quelle_name(Quelle::can));
    TEST_ASSERT_EQUAL_UINT8(5, static_cast<uint8_t>(Quelle::can)); /* Auftrag, Abschnitt 6 */
}

/* Dreimal blinken aus "aus, befehl": an, aus, an, aus, an, aus, dann Vorzustand. */
void test_blinktest(void)
{
    LedZustand led;
    led_setzen(led, false, Quelle::befehl, 0);
    TEST_ASSERT_TRUE(blinken_starten(led, 3, 1000));
    TEST_ASSERT_TRUE(blinkt(led));
    TEST_ASSERT_TRUE(led.soll);
    TEST_ASSERT_TRUE(led.quelle == Quelle::blinken);
    TEST_ASSERT_FALSE(blinken_starten(led, 3, 1000)); /* laeuft schon */

    blinken_bearbeiten(led, 1199);
    TEST_ASSERT_TRUE(led.soll); /* 200 ms noch nicht um */

    const bool erwartet[] = {false, true, false, true, false};
    uint32_t   t          = 1000;
    for (bool soll : erwartet) {
        t += 200;
        blinken_bearbeiten(led, t);
        TEST_ASSERT_TRUE(blinkt(led));
        TEST_ASSERT_TRUE(led.soll == soll);
        TEST_ASSERT_TRUE(led.quelle == Quelle::blinken);
    }
    blinken_bearbeiten(led, t + 200);
    TEST_ASSERT_FALSE(blinkt(led));
    TEST_ASSERT_FALSE(led.soll);
    TEST_ASSERT_TRUE(led.quelle == Quelle::befehl);
    TEST_ASSERT_EQUAL_UINT32(1 + 1 + 6, led.generation);

    LedZustand leer;
    TEST_ASSERT_FALSE(blinken_starten(leer, 0, 0));
}

/* Taster waehrend des Blinkens: erst gilt wieder "an, taster", dann schaltet
 * der Druck davon aus um -- also aus, Quelle dashboard. */
void test_abbruch(void)
{
    LedZustand led;
    led_setzen(led, true, Quelle::taster, 0);
    blinken_starten(led, 3, 1000);
    blinken_bearbeiten(led, 1200); /* gerade aus */
    TEST_ASSERT_FALSE(led.soll);
    const uint32_t vorher = led.generation;

    led_umschalten(led, Quelle::web, 1300);
    TEST_ASSERT_FALSE(blinkt(led));
    TEST_ASSERT_FALSE(led.soll);
    TEST_ASSERT_TRUE(led.quelle == Quelle::web);
    TEST_ASSERT_EQUAL_UINT32(vorher + 2, led.generation);

    blinken_abbrechen(led, 1400); /* ohne Blinktest wirkungslos */
    TEST_ASSERT_EQUAL_UINT32(vorher + 2, led.generation);
}

void test_hell_setzen(void)
{
    LedZustand led;
    led_setzen(led, false, Quelle::start, 0);
    const uint32_t g = led.generation;

    hell_setzen(led, 20, 10); /* aus: nur merken */
    TEST_ASSERT_EQUAL_UINT32(20, led.hell_prozent);
    TEST_ASSERT_EQUAL_UINT32(g, led.generation);
    TEST_ASSERT_EQUAL_UINT32(255, led.tastgrad);

    blinken_starten(led, 3, 100); /* an, Quelle blinktest */
    hell_setzen(led, 150, 110);   /* kappt bei 100, Quelle bleibt */
    TEST_ASSERT_EQUAL_UINT32(100, led.hell_prozent);
    TEST_ASSERT_EQUAL_UINT32(0, led.tastgrad);
    TEST_ASSERT_TRUE(led.quelle == Quelle::blinken);
    TEST_ASSERT_EQUAL_UINT32(g + 2, led.generation);
}

void test_frequenz(void)
{
    TEST_ASSERT_FALSE(frequenz_erlaubt(100)); /* seit 2026-09-12 keine Stufe mehr */
    TEST_ASSERT_TRUE(frequenz_erlaubt(1000));
    TEST_ASSERT_TRUE(frequenz_erlaubt(5000));
    TEST_ASSERT_FALSE(frequenz_erlaubt(0));
    TEST_ASSERT_FALSE(frequenz_erlaubt(2000));

    FrequenzWechsel w = frequenz_bewerten(1000, 5000);
    TEST_ASSERT_EQUAL_UINT32(5000, w.pwm_hz);
    TEST_ASSERT_FALSE(w.zurueckstellen);
    TEST_ASSERT_TRUE(w.ok);

    w = frequenz_bewerten(1000, 0); /* Treiber lehnt ab: alte zurueck */
    TEST_ASSERT_EQUAL_UINT32(1000, w.pwm_hz);
    TEST_ASSERT_TRUE(w.zurueckstellen);
    TEST_ASSERT_FALSE(w.ok);

    w = frequenz_bewerten(0, 0); /* nichts zum Zurueckschreiben */
    TEST_ASSERT_EQUAL_UINT32(0, w.pwm_hz);
    TEST_ASSERT_FALSE(w.zurueckstellen);
    TEST_ASSERT_FALSE(w.ok);
}

/* Stufe 2: ein Befehl ueber CAN setzt einen Soll. Waehrend des Blinktests gilt
 * erst wieder der Zustand von vorher, dann der Soll -- wie bei jeder
 * ausdruecklichen Schaltung. */
void test_schalten_can(void)
{
    LedZustand led;
    led_setzen(led, false, Quelle::taster, 0);
    blinken_starten(led, 3, 1000);
    const uint32_t vorher = led.generation;

    led_schalten(led, true, Quelle::can, 1100);
    TEST_ASSERT_FALSE(blinkt(led));
    TEST_ASSERT_TRUE(led.soll);
    TEST_ASSERT_TRUE(led.quelle == Quelle::can);
    TEST_ASSERT_EQUAL_UINT32(128, led.tastgrad);
    TEST_ASSERT_EQUAL_UINT32(vorher + 2, led.generation);
    TEST_ASSERT_EQUAL_UINT32(1100, led.seit_ms);

    led_schalten(led, true, Quelle::can, 1200); /* derselbe Soll: generation steigt, seit bleibt */
    TEST_ASSERT_EQUAL_UINT32(vorher + 3, led.generation);
    TEST_ASSERT_EQUAL_UINT32(1100, led.seit_ms);

    led_schalten(led, false, Quelle::can, 1300);
    TEST_ASSERT_FALSE(led.soll);
    TEST_ASSERT_EQUAL_UINT32(255, led.tastgrad);
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_tastgrad);
    RUN_TEST(test_quellenwechsel);
    RUN_TEST(test_quelle_name);
    RUN_TEST(test_blinktest);
    RUN_TEST(test_abbruch);
    RUN_TEST(test_hell_setzen);
    RUN_TEST(test_frequenz);
    RUN_TEST(test_schalten_can);
    return UNITY_END();
}
