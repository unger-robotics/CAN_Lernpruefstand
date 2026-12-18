/* Mitschnitt (diag/mitschnitt), auf dem Host.
 *
 * Weniger Eintraege als Plaetze; Ueberlauf des Ringpuffers, die aeltesten fallen weg und nr laeuft
 * weiter; Empfang und TEF gemischt nach dem Stempel geordnet, auch ueber den Ueberlauf des Time Base
 * Counter; gleiche Stempel bleiben in Ankunftsreihenfolge (docs/entwurf/stufe-3.md, 18.5).
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/diag/mitschnitt.h"

void setUp() {}
void tearDown() {}

namespace {

CanStempel stempel(uint32_t t_us, uint32_t id, CanRichtung richtung = CanRichtung::rx)
{
    CanStempel s;
    s.t_us     = t_us;
    s.id       = id;
    s.laenge   = 8;
    s.format   = CanFormat::fd_brs;
    s.richtung = richtung;
    return s;
}

Mitschnitt        m;
MitschnittEintrag aus[CAN_MITSCHNITT_ANZAHL];

void test_leer_und_wenige(void)
{
    mitschnitt_leeren(m);
    TEST_ASSERT_EQUAL_UINT32(0, mitschnitt_ordnen(m, aus, CAN_MITSCHNITT_ANZAHL));
    mitschnitt_eintragen(m, stempel(300, 0x120));
    mitschnitt_eintragen(m, stempel(100, 0x080));
    mitschnitt_eintragen(m, stempel(200, 0x100, CanRichtung::tx));
    TEST_ASSERT_EQUAL_UINT32(3, mitschnitt_ordnen(m, aus, CAN_MITSCHNITT_ANZAHL));
    TEST_ASSERT_EQUAL_UINT32(100, aus[0].s.t_us);
    TEST_ASSERT_EQUAL_UINT32(2, aus[0].nr);
    TEST_ASSERT_EQUAL_UINT32(200, aus[1].s.t_us);
    TEST_ASSERT_TRUE(aus[1].s.richtung == CanRichtung::tx);
    TEST_ASSERT_EQUAL_UINT32(300, aus[2].s.t_us);
    TEST_ASSERT_EQUAL_UINT32(2, mitschnitt_ordnen(m, aus, 2)); /* die neuesten zwei */
    TEST_ASSERT_EQUAL_UINT32(100, aus[0].s.t_us);
    TEST_ASSERT_EQUAL_UINT32(200, aus[1].s.t_us);
}

void test_ueberlauf_des_puffers(void)
{
    mitschnitt_leeren(m);
    const uint32_t gesamt = CAN_MITSCHNITT_ANZAHL + 10;
    for (uint32_t i = 1; i <= gesamt; ++i) {
        mitschnitt_eintragen(m, stempel(i * 10, i));
    }
    TEST_ASSERT_EQUAL_UINT32(gesamt, m.geschrieben);
    TEST_ASSERT_EQUAL_UINT32(CAN_MITSCHNITT_ANZAHL, mitschnitt_ordnen(m, aus, CAN_MITSCHNITT_ANZAHL));
    TEST_ASSERT_EQUAL_UINT32(11, aus[0].nr); /* 1 bis 10 sind verdraengt */
    TEST_ASSERT_EQUAL_UINT32(110, aus[0].s.t_us);
    TEST_ASSERT_EQUAL_UINT32(gesamt, aus[CAN_MITSCHNITT_ANZAHL - 1].nr);
}

/* Je Tick erst die Empfaenge, dann die TEF -- das Ordnen mischt beide; der Stempel laeuft ueber. */
void test_gemischt_ueber_den_ueberlauf(void)
{
    mitschnitt_leeren(m);
    mitschnitt_eintragen(m, stempel(0xFFFFFF80U, 0x081));
    mitschnitt_eintragen(m, stempel(0x00000010U, 0x121));
    mitschnitt_eintragen(m, stempel(0xFFFFFFF0U, 0x080, CanRichtung::tx));
    mitschnitt_eintragen(m, stempel(0x00000020U, 0x120, CanRichtung::tx));
    TEST_ASSERT_EQUAL_UINT32(4, mitschnitt_ordnen(m, aus, CAN_MITSCHNITT_ANZAHL));
    TEST_ASSERT_EQUAL_HEX32(0xFFFFFF80U, aus[0].s.t_us);
    TEST_ASSERT_EQUAL_HEX32(0xFFFFFFF0U, aus[1].s.t_us);
    TEST_ASSERT_EQUAL_HEX32(0x00000010U, aus[2].s.t_us);
    TEST_ASSERT_EQUAL_HEX32(0x00000020U, aus[3].s.t_us);
    TEST_ASSERT_TRUE(mitschnitt_vor(0xFFFFFFF0U, 0x10U));
    TEST_ASSERT_FALSE(mitschnitt_vor(0x10U, 0xFFFFFFF0U));
}

/* Schleife: Empfang und TEF desselben Rahmens tragen denselben Stempel (SOF). */
void test_gleiche_stempel_stabil(void)
{
    mitschnitt_leeren(m);
    mitschnitt_eintragen(m, stempel(500, 0x7AA));
    mitschnitt_eintragen(m, stempel(639, 0x7AA));
    mitschnitt_eintragen(m, stempel(500, 0x7AA, CanRichtung::tx));
    mitschnitt_eintragen(m, stempel(639, 0x7AA, CanRichtung::tx));
    TEST_ASSERT_EQUAL_UINT32(4, mitschnitt_ordnen(m, aus, CAN_MITSCHNITT_ANZAHL));
    TEST_ASSERT_EQUAL_UINT32(1, aus[0].nr);
    TEST_ASSERT_EQUAL_UINT32(3, aus[1].nr);
    TEST_ASSERT_EQUAL_UINT32(2, aus[2].nr);
    TEST_ASSERT_EQUAL_UINT32(4, aus[3].nr);
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_leer_und_wenige);
    RUN_TEST(test_ueberlauf_des_puffers);
    RUN_TEST(test_gemischt_ueber_den_ueberlauf);
    RUN_TEST(test_gleiche_stempel_stabil);
    return UNITY_END();
}
