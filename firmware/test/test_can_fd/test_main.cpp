/* Stufe 3 -- Diagnose mit 64 Byte und Format der Rahmen (can/signale), auf dem Host.
 *
 * Roundtrip von X_DIAGNOSE fuer Rolle A und B, ohne und mit Schleife, mit Minimum, Maximum und
 * 1000 Zufallswerten (fester Startwert); die Gegenprobe entpackt Rolle B mit den Funktionen von B.
 * Bau-Kennung: zwei 64-Bit-Signale, auf dem Bus die Zeichen in Textfolge ab Bit 176. Einordnung
 * nach Format: im Format FD gilt ein Classic-Rahmen nicht und umgekehrt, die Diagnose nie im
 * Format Classic (docs/entwurf/stufe-3.md, 2.1, 8 und 11).
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include <cstring>
#include <initializer_list>

#include "../../src/can/generiert/lab_can.h"
#include "../../src/can/signale.h"

void setUp() {}
void tearDown() {}

namespace {

constexpr int      ZUFALL_ANZAHL = 1000;
constexpr unsigned KENNUNG_BYTE  = 176 / 8; /* Startbit von bau_kennung_1 */

uint32_t zufall_stand = 20260916U;

uint32_t zufall()
{
    zufall_stand ^= zufall_stand << 13;
    zufall_stand ^= zufall_stand >> 17;
    zufall_stand ^= zufall_stand << 5;
    return zufall_stand;
}

void gleich(const SigDiagnose &s, const SigDiagnose &e)
{
    TEST_ASSERT_EQUAL_UINT32(s.heap_frei, e.heap_frei);
    TEST_ASSERT_EQUAL_UINT32(s.heap_min, e.heap_min);
    TEST_ASSERT_EQUAL_UINT32(s.tick_max_us, e.tick_max_us);
    TEST_ASSERT_EQUAL_UINT32(s.http_max_us, e.http_max_us);
    TEST_ASSERT_EQUAL_UINT16(s.rtt_p50_us, e.rtt_p50_us);
    TEST_ASSERT_EQUAL_UINT16(s.rtt_p95_us, e.rtt_p95_us);
    TEST_ASSERT_EQUAL_UINT16(s.rtt_max_us, e.rtt_max_us);
    TEST_ASSERT_EQUAL_MEMORY(s.kennung, e.kennung, SIG_KENNUNG_ZEICHEN);
}

void pruefen(const SigDiagnose &s)
{
    for (const Rolle absender : {Rolle::a, Rolle::b}) {
        const CanFrame frame = signale_frame(absender, s);
        TEST_ASSERT_EQUAL_HEX32(absender == Rolle::a ? 0x140U : 0x141U, frame.id);
        TEST_ASSERT_EQUAL_UINT8(CAN_FRAME_MAX_BYTE, frame.laenge);
        TEST_ASSERT_TRUE(frame.fd);
        TEST_ASSERT_EQUAL_MEMORY(s.kennung, frame.daten + KENNUNG_BYTE, SIG_KENNUNG_ZEICHEN);
        for (const bool schleife : {false, true}) {
            Eingang     aus;
            const Rolle leser = schleife ? absender : signale_partner(absender);
            TEST_ASSERT_TRUE(signale_einordnen(frame, leser, schleife, true, aus) == Einordnung::partner);
            TEST_ASSERT_TRUE(aus.art == Art::diagnose);
            gleich(s, aus.diagnose);
        }
        if (absender == Rolle::b) {
            lab_can_b_diagnose_t roh{};
            TEST_ASSERT_TRUE(lab_can_b_diagnose_unpack(&roh, frame.daten, frame.laenge) >= 0);
            TEST_ASSERT_EQUAL_UINT32(s.heap_frei, roh.heap_frei);
            TEST_ASSERT_EQUAL_UINT16(s.rtt_max_us, roh.rtt_max_us);
            uint64_t teil1 = 0;
            uint64_t teil2 = 0;
            signale_kennung_packen(s.kennung, teil1, teil2);
            TEST_ASSERT_TRUE(teil1 == roh.bau_kennung_1 && teil2 == roh.bau_kennung_2);
        }
    }
}

void test_diagnose(void)
{
    SigDiagnose min;
    pruefen(min);

    SigDiagnose max;
    max.heap_frei   = UINT32_MAX;
    max.heap_min    = UINT32_MAX;
    max.tick_max_us = UINT32_MAX;
    max.http_max_us = UINT32_MAX;
    max.rtt_p50_us  = UINT16_MAX;
    max.rtt_p95_us  = UINT16_MAX;
    max.rtt_max_us  = UINT16_MAX;
    memset(max.kennung, 0xFF, sizeof(max.kennung));
    pruefen(max);

    for (int i = 0; i < ZUFALL_ANZAHL; ++i) {
        SigDiagnose s;
        s.heap_frei   = zufall();
        s.heap_min    = zufall();
        s.tick_max_us = zufall();
        s.http_max_us = zufall();
        s.rtt_p50_us  = static_cast<uint16_t>(zufall());
        s.rtt_p95_us  = static_cast<uint16_t>(zufall());
        s.rtt_max_us  = static_cast<uint16_t>(zufall());
        for (char &z : s.kennung) {
            z = static_cast<char>(zufall());
        }
        pruefen(s);
    }
}

void test_kennung(void)
{
    const char text[SIG_KENNUNG_ZEICHEN + 1] = "04f3e51+09162211";
    uint64_t   teil1                         = 0;
    uint64_t   teil2                         = 0;
    signale_kennung_packen(text, teil1, teil2);
    /* "04f3e51+" und "09162211", das erste Zeichen im niedrigsten Byte */
    TEST_ASSERT_TRUE(teil1 == 0x2B31356533663430ULL);
    TEST_ASSERT_TRUE(teil2 == 0x3131323236313930ULL);
    char zurueck[SIG_KENNUNG_ZEICHEN] = {};
    signale_kennung_entpacken(teil1, teil2, zurueck);
    TEST_ASSERT_EQUAL_MEMORY(text, zurueck, SIG_KENNUNG_ZEICHEN);
}

void test_format(void)
{
    SigHeartbeat hb;
    hb.alive = 9;
    Eingang  aus;
    CanFrame classic = signale_frame(Rolle::a, hb); /* fd = false */
    CanFrame fd      = classic;
    fd.fd            = true;

    TEST_ASSERT_TRUE(signale_einordnen(fd, Rolle::b, false, true, aus) == Einordnung::partner);
    TEST_ASSERT_EQUAL_UINT8(9, aus.heartbeat.alive);
    TEST_ASSERT_TRUE(signale_einordnen(classic, Rolle::b, false, true, aus) == Einordnung::format);
    TEST_ASSERT_TRUE(signale_einordnen(fd, Rolle::b, false, false, aus) == Einordnung::format);
    TEST_ASSERT_TRUE(signale_einordnen(classic, Rolle::a, true, true, aus) == Einordnung::format);

    /* eigen und fremd gehen dem Format vor */
    TEST_ASSERT_TRUE(signale_einordnen(classic, Rolle::a, false, true, aus) == Einordnung::eigen);
    TEST_ASSERT_TRUE(signale_einordnen(classic, Rolle::b, true, true, aus) == Einordnung::fremd);

    const CanFrame diagnose = signale_frame(Rolle::a, SigDiagnose{});
    TEST_ASSERT_TRUE(signale_einordnen(diagnose, Rolle::b, false, false, aus) == Einordnung::format);
    CanFrame diagnose_classic = diagnose;
    diagnose_classic.fd       = false;
    diagnose_classic.laenge   = CAN_FRAME_CLASSIC_BYTE;
    TEST_ASSERT_TRUE(signale_einordnen(diagnose_classic, Rolle::b, false, false, aus) == Einordnung::format);

    /* Laenge nach Art: die Diagnose mit 8 Byte, ein Heartbeat mit 64 */
    CanFrame kurz = diagnose;
    kurz.laenge   = CAN_FRAME_CLASSIC_BYTE;
    TEST_ASSERT_TRUE(signale_einordnen(kurz, Rolle::b, false, true, aus) == Einordnung::laenge);
    CanFrame lang = fd;
    lang.laenge   = CAN_FRAME_MAX_BYTE;
    TEST_ASSERT_TRUE(signale_einordnen(lang, Rolle::b, false, true, aus) == Einordnung::laenge);
}

void test_kennungen_und_schleife(void)
{
    TEST_ASSERT_EQUAL_HEX32(LAB_CAN_A_DIAGNOSE_FRAME_ID, signale_id(Art::diagnose, Rolle::a));
    TEST_ASSERT_EQUAL_HEX32(LAB_CAN_B_DIAGNOSE_FRAME_ID, signale_id(Art::diagnose, Rolle::b));
    TEST_ASSERT_EQUAL_STRING("diagnose", signale_art_name(Art::diagnose));
    TEST_ASSERT_EQUAL_HEX32(0x141, signale_abbilden(0x140, Rolle::a, true));
    TEST_ASSERT_EQUAL_HEX32(0x140, signale_abbilden(0x141, Rolle::b, true));
    TEST_ASSERT_EQUAL_HEX32(0x140, signale_abbilden(0x140, Rolle::a, false));
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_diagnose);
    RUN_TEST(test_kennung);
    RUN_TEST(test_format);
    RUN_TEST(test_kennungen_und_schleife);
    return UNITY_END();
}
