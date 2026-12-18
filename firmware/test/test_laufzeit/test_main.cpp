/* Laufzeitmessung (diag/laufzeit), auf dem Host -- die Zahlen hinter LNFA-06.
 *
 * Abweichung als Betrag vom 1-ms-Abstand, verfehlt ab TICK_VERFEHLT_US, Werte
 * je Sekunde und seit Start, Ueberlauf von micros() nach 71,6 min; fruehe Ticks
 * eigen und fremd samt Aufholen ueber mehrere Ticks, ohne Warten mit
 * xTaskDelayUntil und mit dem Weckruf, Zeitlimit, Verteilung der Abstaende,
 * Lage im Tick.
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/diag/laufzeit.h"

void setUp() {}
void tearDown() {}

namespace {

void test_takt(void)
{
    Laufzeit l;
    laufzeit_tick(l, 1000000, 1000); /* erster Tick: nur merken */
    TEST_ASSERT_EQUAL_UINT32(0, l.tick_max_us);

    laufzeit_tick(l, 1001000, 1001); /* genau 1000 us */
    TEST_ASSERT_EQUAL_UINT32(0, l.tick_max_us);
    TEST_ASSERT_EQUAL_UINT32(0, l.tick_verfehlt);

    laufzeit_tick(l, 1002250, 1002); /* 1250 us: 250 zu spaet, verfehlt */
    TEST_ASSERT_EQUAL_UINT32(250, l.tick_max_us);
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_verfehlt);

    laufzeit_tick(l, 1003000, 1003); /* 750 us: holt auf, zaehlt als Abweichung, nicht verfehlt */
    TEST_ASSERT_EQUAL_UINT32(250, l.tick_max_us);
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_verfehlt);

    laufzeit_tick(l, 1004100, 1004); /* 1100 us: genau an der Grenze, nicht verfehlt */
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_verfehlt);
}

void test_sekunde(void)
{
    Laufzeit l;
    laufzeit_tick(l, 0, 1000);
    laufzeit_tick(l, 1300, 1001); /* 300 us Abweichung */
    laufzeit_arbeit(l, 80);
    laufzeit_arbeit(l, 40);
    TEST_ASSERT_EQUAL_UINT32(80, l.anwendung_max_us);

    laufzeit_tick(l, 2300, 2000); /* volle Sekunde um: Werte der letzten Sekunde stehen */
    TEST_ASSERT_EQUAL_UINT32(300, l.tick_max_us_1s);
    TEST_ASSERT_EQUAL_UINT32(80, l.anwendung_max_us_1s);

    laufzeit_arbeit(l, 20);
    laufzeit_tick(l, 3300, 3000); /* ruhige Sekunde */
    TEST_ASSERT_EQUAL_UINT32(0, l.tick_max_us_1s);
    TEST_ASSERT_EQUAL_UINT32(20, l.anwendung_max_us_1s);
    TEST_ASSERT_EQUAL_UINT32(300, l.tick_max_us); /* seit Start bleibt */
    TEST_ASSERT_EQUAL_UINT32(80, l.anwendung_max_us);
}

void test_ueberlauf(void)
{
    Laufzeit l;
    laufzeit_tick(l, 0xFFFFFE00U, 0);
    laufzeit_tick(l, 0x000001E8U, 1); /* 0x200 + 0x1E8 = 1000 us ueber den Ueberlauf */
    TEST_ASSERT_EQUAL_UINT32(0, l.tick_max_us);
    TEST_ASSERT_EQUAL_UINT32(0, l.tick_verfehlt);
}

void test_diag(void)
{
    Laufzeit l;
    laufzeit_diag(l, 20100);
    laufzeit_diag(l, 19900);
    TEST_ASSERT_EQUAL_UINT32(20100, l.diag_max_us);
}

/* Die Reihenfolge trennt die Deutungen von T-L10a D1: frueh vor verfehlt (fremd)
 * gegen verfehlt vor frueh (eigen, der Takt holt auf). */
void test_aufholen(void)
{
    Laufzeit l;
    laufzeit_tick(l, 0, 0);
    laufzeit_tick(l, 3000, 3); /* 3000 us: verfehlt, 2000 us Rueckstand */
    laufzeit_tick(l, 3040, 3); /* holt nach: eigen, 1040 us Rueckstand */
    laufzeit_tick(l, 3080, 3); /* noch 80 us: eigen */
    laufzeit_tick(l, 4000, 4); /* 920 us: im Takt, Rueckstand geloescht */
    laufzeit_tick(l, 4500, 4); /* 500 us ohne Rueckstand: fremd */
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_verfehlt);
    TEST_ASSERT_EQUAL_UINT32(2, l.tick_frueh_eigen);
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_frueh_fremd);
    TEST_ASSERT_EQUAL_UINT32(0, l.rueckstand_us);
}

void test_frueh(void)
{
    Laufzeit l;
    laufzeit_tick(l, 0, 0);
    laufzeit_tick(l, 1000, 1);
    laufzeit_tick(l, 1500, 1); /* 500 us, davor nichts verfehlt: fremd */
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_frueh_fremd);
    TEST_ASSERT_EQUAL_UINT32(0, l.tick_frueh_eigen);
    TEST_ASSERT_EQUAL_UINT32(0, l.tick_verfehlt);

    laufzeit_tick(l, 3000, 3); /* 1500 us: verfehlt, nicht frueh */
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_verfehlt);
    laufzeit_tick(l, 3500, 3); /* 500 us direkt danach: eigen */
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_frueh_eigen);
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_frueh_fremd);

    laufzeit_tick(l, 4400, 4); /* 900 us: an der Grenze, nicht frueh */
    laufzeit_tick(l, 5299, 5); /* 899 us, der Abstand davor war nicht verfehlt: fremd */
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_frueh_eigen);
    TEST_ASSERT_EQUAL_UINT32(2, l.tick_frueh_fremd);
    TEST_ASSERT_EQUAL_UINT32(7, l.ticks);
}

/* Ueberlauf der halben Periode mit xTaskDelayUntil (Entwurf 2a, 4.1): der Tick ab
 * 1500 us arbeitet 526 us, Core 0 hat den naechsten Tick schon gezaehlt --
 * xTaskDelayUntil wartet nicht, der naechste startet frueh, der uebernaechste wieder
 * im Takt. */
void test_ohne_warten(void)
{
    Laufzeit l;
    laufzeit_tick(l, 500, 0);
    laufzeit_tick(l, 1500, 1);
    laufzeit_tick(l, 2026, 2, false); /* 526 us ohne Warten: frueh, nichts aufzuholen */
    laufzeit_tick(l, 3500, 3);        /* 1474 us: verfehlt */
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_ohne_warten);
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_frueh_fremd);
    TEST_ASSERT_EQUAL_UINT32(0, l.tick_frueh_eigen);
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_verfehlt);
    TEST_ASSERT_EQUAL_UINT32(474, l.tick_max_us);
}

/* Ueberlauf mit dem Weckruf (4.2): der Tick ab 2000 us arbeitet 1300 us, der Alarm bei
 * 3000 us stand beim Eintritt schon an. Der Tick danach kommt spaet, der naechste am
 * Alarm bei 4000 us -- anders als mit xTaskDelayUntil folgt der fruehe dem verfehlten
 * und zaehlt als eigen. */
void test_ohne_warten_weckruf(void)
{
    Laufzeit l;
    laufzeit_tick(l, 1000, 1);
    laufzeit_tick(l, 2000, 2);
    laufzeit_tick(l, 3300, 3, false); /* 1300 us ohne Warten: verfehlt, 300 us Rueckstand */
    laufzeit_tick(l, 4000, 4);        /* 700 us: frueh, holt den Rueckstand auf */
    laufzeit_tick(l, 5000, 5);        /* im Takt */
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_ohne_warten);
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_verfehlt);
    TEST_ASSERT_EQUAL_UINT32(1, l.tick_frueh_eigen);
    TEST_ASSERT_EQUAL_UINT32(0, l.tick_frueh_fremd);
    TEST_ASSERT_EQUAL_UINT32(0, l.rueckstand_us);
    TEST_ASSERT_EQUAL_UINT32(300, l.tick_max_us);
}

/* Schweigt der Timer, weckt das Zeitlimit: jeder solche Tick zaehlt, gewartet hat die
 * Task trotzdem. */
void test_zeitlimit(void)
{
    Laufzeit l;
    laufzeit_tick(l, 0, 0);
    laufzeit_tick(l, 1600, 1, true, true); /* 1600 us: verfehlt, vom Zeitlimit geweckt */
    laufzeit_tick(l, 3200, 3, true, true);
    TEST_ASSERT_EQUAL_UINT32(2, l.tick_zeitlimit);
    TEST_ASSERT_EQUAL_UINT32(0, l.tick_ohne_warten);
    TEST_ASSERT_EQUAL_UINT32(2, l.tick_verfehlt);
    TEST_ASSERT_EQUAL_UINT32(3, l.ticks);
}

void test_abstaende(void)
{
    Laufzeit l;
    laufzeit_tick(l, 0, 0); /* erster Tick: kein Abstand */
    TEST_ASSERT_EQUAL_UINT32(0, l.abstaende.anzahl);
    laufzeit_tick(l, 1000, 1); /* Fach 10: 1000 bis 1099 us */
    laufzeit_tick(l, 1500, 1); /* Fach 5 */
    laufzeit_tick(l, 3000, 3); /* Fach 15 */
    TEST_ASSERT_EQUAL_UINT32(3, l.abstaende.anzahl);
    TEST_ASSERT_EQUAL_UINT16(1, l.abstaende.fach[10]);
    TEST_ASSERT_EQUAL_UINT16(1, l.abstaende.fach[5]);
    TEST_ASSERT_EQUAL_UINT16(1, l.abstaende.fach[15]);
    TEST_ASSERT_EQUAL_UINT32(1500, l.abstaende.max_us);
}

void test_lage(void)
{
    Laufzeit l;
    laufzeit_tick(l, 5000, 5);
    laufzeit_tick(l, 6000, 6);
    const TickLage lage = laufzeit_lage(l, 6320);
    TEST_ASSERT_EQUAL_UINT32(2, lage.tick);
    TEST_ASSERT_EQUAL_UINT32(320, lage.us);

    Laufzeit u;
    laufzeit_tick(u, 0xFFFFFF00U, 0);
    TEST_ASSERT_EQUAL_UINT32(0x164, laufzeit_lage(u, 0x00000064U).us); /* ueber den Ueberlauf von micros */
}

/* Stempel zu T-L09a H4 (Entwurf 2a, 4.3): wann der letzte Tick ohne Warten begann und wann der
 * mit der laengsten Arbeit lief, samt dessen Rahmen. */
void test_zuletzt(void)
{
    Laufzeit l;
    laufzeit_tick(l, 0, 7, false); /* schon der erste Tick kann ohne Warten beginnen */
    TEST_ASSERT_EQUAL_UINT32(7, l.ohne_warten_ms);
    laufzeit_arbeit(l, 300);
    TEST_ASSERT_EQUAL_UINT32(7, l.anwendung_max_ms);
    TEST_ASSERT_EQUAL_UINT8(0, l.anwendung_max_rx); /* solo meldet keine Rahmen */

    laufzeit_tick(l, 1000, 8);
    laufzeit_rahmen(l, 2, 1);
    laufzeit_arbeit(l, 900); /* neues Maximum */
    laufzeit_tick(l, 2100, 9, false);
    laufzeit_rahmen(l, 1, 0);
    laufzeit_arbeit(l, 900); /* gleich lang: der erste bleibt */
    laufzeit_tick(l, 3000, 10);
    laufzeit_rahmen(l, 300, 2);
    TEST_ASSERT_EQUAL_UINT8(255, l.tick_rx); /* gesaettigt */
    laufzeit_arbeit(l, 100);
    TEST_ASSERT_EQUAL_UINT32(900, l.anwendung_max_us);
    TEST_ASSERT_EQUAL_UINT32(8, l.anwendung_max_ms);
    TEST_ASSERT_EQUAL_UINT8(2, l.anwendung_max_rx);
    TEST_ASSERT_EQUAL_UINT8(1, l.anwendung_max_tx);
    TEST_ASSERT_EQUAL_UINT32(9, l.ohne_warten_ms);
    TEST_ASSERT_EQUAL_UINT32(2, l.tick_ohne_warten);

    laufzeit_tick(l, 4000, 11); /* neuer Tick: seine Rahmen beginnen bei 0 */
    TEST_ASSERT_EQUAL_UINT8(0, l.tick_rx);
    laufzeit_arbeit(l, 1200);
    TEST_ASSERT_EQUAL_UINT32(11, l.anwendung_max_ms);
    TEST_ASSERT_EQUAL_UINT8(0, l.anwendung_max_rx);
    TEST_ASSERT_EQUAL_UINT8(0, l.anwendung_max_tx);
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_takt);
    RUN_TEST(test_sekunde);
    RUN_TEST(test_ueberlauf);
    RUN_TEST(test_diag);
    RUN_TEST(test_frueh);
    RUN_TEST(test_aufholen);
    RUN_TEST(test_ohne_warten);
    RUN_TEST(test_ohne_warten_weckruf);
    RUN_TEST(test_zeitlimit);
    RUN_TEST(test_abstaende);
    RUN_TEST(test_lage);
    RUN_TEST(test_zuletzt);
    return UNITY_END();
}
