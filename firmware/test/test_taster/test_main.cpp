/* T-L01 -- Entprellung des Tasters (app/taster), auf dem Host.
 *
 * Abgetastet wird wie in der Anwendung im Millisekundentakt. Die Prellfolgen
 * stammen aus der README ("Gemessene Ausgabe"): der Taster schliesst sauber
 * (1 Rohflanke) und prellt beim Oeffnen mit 2, 3 bis 11 Rohflanken; der
 * kuerzeste gemessene Druck dauerte 44 ms. Jede Folge muss genau eine
 * entprellte Flanke je Richtung ergeben.
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/app/taster.h"

void setUp() {}
void tearDown() {}

namespace {

struct Lauf {
    Taster   taster;
    uint32_t jetzt_ms    = 1000;
    uint32_t zaehler     = 0;      /* Stand der ISR */
    bool     pegel       = false;  /* true = gedrueckt */
    uint32_t gedrueckt   = 0;      /* entprellte Flanken */
    uint32_t losgelassen = 0;
};

void tick(Lauf &l)
{
    const Flanke f = taster_tick(l.taster, l.pegel, l.jetzt_ms, l.zaehler);
    if (f == Flanke::gedrueckt) {
        ++l.gedrueckt;
    } else if (f == Flanke::losgelassen) {
        ++l.losgelassen;
    }
    ++l.jetzt_ms;
}

void warten(Lauf &l, uint32_t ms)
{
    for (uint32_t i = 0; i < ms; ++i) {
        tick(l);
    }
}

/* Der Pegel wechselt jede Millisekunde, bis er auf `ziel` steht. Die ISR zaehlt
 * `rohflanken` davon. Eine gerade Zahl kann nicht zum Wechsel fuehren -- dort
 * hat die ISR eine Flanke verpasst, der Pegel wechselt einmal oefter. */
void prellen(Lauf &l, bool ziel, uint32_t rohflanken)
{
    const uint32_t wechsel = rohflanken % 2 == 1 ? rohflanken : rohflanken + 1;
    for (uint32_t k = 0; k < wechsel; ++k) {
        l.pegel = !l.pegel;
        if (k < rohflanken) {
            ++l.zaehler;
        }
        tick(l);
    }
    TEST_ASSERT_TRUE(l.pegel == ziel);
}

void druck(Lauf &l, uint32_t prellen_zu, uint32_t druck_ms, uint32_t prellen_auf)
{
    const uint32_t start = l.jetzt_ms;
    prellen(l, true, prellen_zu);
    warten(l, druck_ms - (l.jetzt_ms - start));
    prellen(l, false, prellen_auf);
    warten(l, 60);
}

void test_sauber_44ms(void)
{
    Lauf l;
    warten(l, 100);
    druck(l, 1, 44, 1);

    TEST_ASSERT_EQUAL_UINT32(1, l.gedrueckt);
    TEST_ASSERT_EQUAL_UINT32(1, l.losgelassen);
    TEST_ASSERT_EQUAL_UINT32(1, l.taster.betaetigungen);
    TEST_ASSERT_EQUAL_UINT32(2, l.taster.ereignis_nr);

    const TasterEreignis &zu = taster_ereignis(l.taster, 0);
    TEST_ASSERT_TRUE(zu.gedrueckt);
    TEST_ASSERT_EQUAL_UINT32(1, zu.rohflanken);
    TEST_ASSERT_EQUAL_UINT32(1120, zu.t_ms); /* Druck bei 1100, 20 ms stabil */

    const TasterEreignis &auf = taster_letztes(l.taster);
    TEST_ASSERT_FALSE(auf.gedrueckt);
    TEST_ASSERT_EQUAL_UINT32(1, auf.rohflanken);
    TEST_ASSERT_EQUAL_UINT32(44, auf.dauer_ms);
}

void pruefe_prellen_beim_oeffnen(uint32_t rohflanken)
{
    Lauf l;
    warten(l, 100);
    druck(l, 1, 150, rohflanken);

    TEST_ASSERT_EQUAL_UINT32(1, l.gedrueckt);
    TEST_ASSERT_EQUAL_UINT32(1, l.losgelassen);
    TEST_ASSERT_EQUAL_UINT32(1, taster_ereignis(l.taster, 0).rohflanken);
    TEST_ASSERT_EQUAL_UINT32(rohflanken, taster_letztes(l.taster).rohflanken);
    TEST_ASSERT_FALSE(entprellung_offen(l.taster, l.jetzt_ms));
}

void test_prellen_2(void)  { pruefe_prellen_beim_oeffnen(2); }
void test_prellen_3(void)  { pruefe_prellen_beim_oeffnen(3); }
void test_prellen_11(void) { pruefe_prellen_beim_oeffnen(11); }

/* 19 ms stabil reichen nicht, 20 ms schon. */
void test_20ms_stabil(void)
{
    Lauf l;
    warten(l, 100);
    l.pegel = true;
    ++l.zaehler;
    warten(l, 20); /* Ticks bei +0 .. +19 */
    TEST_ASSERT_EQUAL_UINT32(0, l.gedrueckt);
    TEST_ASSERT_TRUE(entprellung_offen(l.taster, l.jetzt_ms - 1));
    tick(l); /* +20 */
    TEST_ASSERT_EQUAL_UINT32(1, l.gedrueckt);
    TEST_ASSERT_FALSE(entprellung_offen(l.taster, l.jetzt_ms));
}

/* Ein Stoerimpuls unter 20 ms ergibt keine Flanke; seine Rohflanken zaehlen
 * zur naechsten entprellten Flanke -- wie in der Firmware seit 2026-09-10. */
void test_stoerimpuls(void)
{
    Lauf l;
    warten(l, 100);
    l.pegel = true;
    ++l.zaehler;
    warten(l, 10);
    l.pegel = false;
    ++l.zaehler;
    warten(l, 50);
    TEST_ASSERT_EQUAL_UINT32(0, l.gedrueckt + l.losgelassen);
    TEST_ASSERT_EQUAL_UINT32(0, l.taster.ereignis_nr);

    druck(l, 1, 80, 1);
    TEST_ASSERT_EQUAL_UINT32(3, taster_ereignis(l.taster, 0).rohflanken);
}

/* Der Ringpuffer haelt die letzten 16 Flanken, aeltestes zuerst. */
void test_ringpuffer(void)
{
    Lauf l;
    warten(l, 100);
    for (int i = 0; i < 20; ++i) {
        druck(l, 1, 50, 1);
    }
    TEST_ASSERT_EQUAL_UINT32(20, l.taster.betaetigungen);
    TEST_ASSERT_EQUAL_UINT32(40, l.taster.ereignis_nr);
    TEST_ASSERT_EQUAL_UINT32(16, taster_ereignis_anzahl(l.taster));
    TEST_ASSERT_EQUAL_UINT32(25, taster_ereignis(l.taster, 0).nr);
    TEST_ASSERT_EQUAL_UINT32(40, taster_ereignis(l.taster, 15).nr);
    TEST_ASSERT_EQUAL_UINT32(40, taster_letztes(l.taster).nr);
    TEST_ASSERT_TRUE(taster_ereignis(l.taster, 0).gedrueckt);
    TEST_ASSERT_FALSE(taster_ereignis(l.taster, 15).gedrueckt);
}

void test_vor_der_ersten_flanke(void)
{
    const Taster t;
    TEST_ASSERT_EQUAL_UINT32(0, taster_ereignis_anzahl(t));
    TEST_ASSERT_EQUAL_UINT32(0, taster_letztes(t).nr);
    TEST_ASSERT_FALSE(entprellung_offen(t, 1000));
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_sauber_44ms);
    RUN_TEST(test_prellen_2);
    RUN_TEST(test_prellen_3);
    RUN_TEST(test_prellen_11);
    RUN_TEST(test_20ms_stabil);
    RUN_TEST(test_stoerimpuls);
    RUN_TEST(test_ringpuffer);
    RUN_TEST(test_vor_der_ersten_flanke);
    return UNITY_END();
}
