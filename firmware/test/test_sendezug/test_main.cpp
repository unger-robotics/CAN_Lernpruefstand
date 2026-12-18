/* Sende-Zug (diag/sendezug), auf dem Host.
 *
 * CRC-15 gegen den Pruefwert; Bitzahl der Zug-Rahmen (docs/entwurf/stufe-3.md, 18.7) und kleiner Rahmen mit
 * vielen Stopfbits, die ein Python-Skript unabhaengig nachgerechnet hat; Rahmen und Kennungen; Auswertung
 * lueckenlos, mit fremdem Eintrag, SEQ-Luecke, fehlender TEF und eigenem Echo; Trennung der Bitzeiten.
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include <cstring>
#include <initializer_list>

#include "../../src/diag/sendezug.h"

void setUp() {}
void tearDown() {}

namespace {

uint8_t muster[64];
uint8_t null[64];

void fuellen()
{
    memset(muster, SENDEZUG_MUSTER, sizeof(muster));
    memset(null, 0, sizeof(null));
}

void test_crc15(void)
{
    const uint8_t pruef[] = {'1', '2', '3', '4', '5', '6', '7', '8', '9'};
    TEST_ASSERT_EQUAL_HEX16(0x059E, sendezug_crc15(pruef, sizeof(pruef))); /* CRC-15/CAN, Pruefwert */
}

void test_bits_zug(void)
{
    fuellen();
    for (const uint32_t id : {SENDEZUG_ID_A, SENDEZUG_ID_B}) {
        const SendezugBits c = sendezug_bits(false, id, muster, 8);
        TEST_ASSERT_EQUAL_UINT32(111, c.nominal); /* ohne Stopfbit */
        TEST_ASSERT_EQUAL_UINT32(0, c.daten);
        const SendezugBits lang = sendezug_bits(true, id, muster, 64);
        TEST_ASSERT_EQUAL_UINT32(29, lang.nominal);
        TEST_ASSERT_EQUAL_UINT32(550, lang.daten);
        const SendezugBits kurz = sendezug_bits(true, id, muster, 8);
        TEST_ASSERT_EQUAL_UINT32(29, kurz.nominal);
        TEST_ASSERT_EQUAL_UINT32(97, kurz.daten);
    }
    const SendezugBits c = sendezug_bits(false, SENDEZUG_ID_A, muster, 8);
    TEST_ASSERT_EQUAL_UINT32(111000, sendezug_dauer_ns(c, 1000, 200));
    TEST_ASSERT_EQUAL_UINT32(139000, sendezug_dauer_ns(sendezug_bits(true, SENDEZUG_ID_A, muster, 64), 1000, 200));
    TEST_ASSERT_EQUAL_UINT32(48400, sendezug_dauer_ns(sendezug_bits(true, SENDEZUG_ID_A, muster, 8), 1000, 200));
    TEST_ASSERT_EQUAL_UINT32(166500, sendezug_dauer_ns(sendezug_bits(true, SENDEZUG_ID_A, muster, 64), 1000, 250));
}

/* Nachgerechnet mit dem Skript aus Entwurf 18.7: Kennung 0 und Nullbytes stopfen viel. */
void test_bits_mit_stopfen(void)
{
    fuellen();
    TEST_ASSERT_EQUAL_UINT32(53, sendezug_bits(false, 0x000, null, 0).nominal);   /* 6 Stopfbits, CRC 0 */
    TEST_ASSERT_EQUAL_UINT32(127, sendezug_bits(false, 0x000, null, 8).nominal);  /* 16 Stopfbits */
    const SendezugBits eins = sendezug_bits(true, 0x000, muster, 1);
    TEST_ASSERT_EQUAL_UINT32(31, eins.nominal); /* 2 Stopfbits vor BRS */
    TEST_ASSERT_EQUAL_UINT32(41, eins.daten);
    const SendezugBits voll = sendezug_bits(true, 0x000, null, 64);
    TEST_ASSERT_EQUAL_UINT32(31, voll.nominal);
    TEST_ASSERT_EQUAL_UINT32(652, voll.daten);
}

void test_rahmen_und_kennung(void)
{
    TEST_ASSERT_EQUAL_HEX32(SENDEZUG_ID_A, sendezug_id(1));
    TEST_ASSERT_EQUAL_HEX32(SENDEZUG_ID_B, sendezug_id(2));
    TEST_ASSERT_TRUE(sendezug_kennung(0x7AA));
    TEST_ASSERT_TRUE(sendezug_kennung(0x7AB));
    TEST_ASSERT_FALSE(sendezug_kennung(0x140));
    const CanFrame fd = sendezug_frame(SENDEZUG_ID_A, true, 64);
    TEST_ASSERT_TRUE(fd.fd);
    TEST_ASSERT_EQUAL_UINT8(64, fd.laenge);
    TEST_ASSERT_EQUAL_UINT8(SENDEZUG_MUSTER, fd.daten[0]);
    TEST_ASSERT_EQUAL_UINT8(SENDEZUG_MUSTER, fd.daten[63]);
    const CanFrame classic = sendezug_frame(SENDEZUG_ID_B, false, 64);
    TEST_ASSERT_FALSE(classic.fd);
    TEST_ASSERT_EQUAL_UINT8(8, classic.laenge); /* Classic hoechstens 8 */
    TEST_ASSERT_EQUAL_UINT8(0, classic.daten[8]);
}

MitschnittEintrag g[16];
uint32_t          n_g = 0;

void eintrag(uint32_t t_us, uint32_t id, CanRichtung r, uint32_t seq)
{
    MitschnittEintrag &e = g[n_g];
    e                    = MitschnittEintrag{};
    e.s.t_us             = t_us;
    e.s.id               = id;
    e.s.richtung         = r;
    e.s.seq              = seq;
    e.nr                 = ++n_g;
}

/* Acht Zug-Eintraege ab t0, je abstand auseinander, SEQ ab seq0. */
void zug(uint32_t t0, uint32_t abstand, uint32_t seq0)
{
    for (uint32_t i = 0; i < 8; ++i) {
        eintrag(t0 + i * abstand, SENDEZUG_ID_A, CanRichtung::tx, seq0 + i);
    }
}

void test_auswerten_lueckenlos(void)
{
    n_g = 0;
    eintrag(900, 0x120, CanRichtung::tx, 40); /* vor dem Auftrag: zaehlt nicht */
    zug(1812, 139, 41);
    const SendezugErgebnis e = sendezug_auswerten(g, n_g, SENDEZUG_ID_A, 1000);
    TEST_ASSERT_EQUAL_UINT32(8, e.tef);
    TEST_ASSERT_EQUAL_UINT32(8, e.kette);
    TEST_ASSERT_EQUAL_UINT32(139, e.min_us);
    TEST_ASSERT_EQUAL_UINT32(139, e.max_us);
    TEST_ASSERT_EQUAL_UINT32(973, e.summe_us);
    TEST_ASSERT_EQUAL_UINT32(139000, e.mittel_ns);
    TEST_ASSERT_EQUAL_UINT32(0, e.seq_luecken);
    TEST_ASSERT_EQUAL_UINT32(0, e.fremd);
    TEST_ASSERT_EQUAL_UINT32(812, e.bis_sof_us);
}

/* Der Partner gewinnt die Arbitrierung zwischen Rahmen 3 und 4 (Entwurf 18.9, R12). */
void test_auswerten_fremd_dazwischen(void)
{
    n_g = 0;
    zug(0, 139, 0);
    for (uint32_t i = 3; i < 8; ++i) {
        g[i].s.t_us += 60; /* nach dem fremden Rahmen */
    }
    MitschnittEintrag fremd = g[7];
    for (uint32_t i = 7; i > 3; --i) {
        g[i] = g[i - 1];
    }
    fremd.s.t_us     = 3 * 139;
    fremd.s.id       = 0x121;
    fremd.s.richtung = CanRichtung::rx;
    g[3]             = fremd;
    eintrag(7 * 139 + 60, SENDEZUG_ID_A, CanRichtung::tx, 7); /* der achte */
    const SendezugErgebnis e = sendezug_auswerten(g, n_g, SENDEZUG_ID_A, 0);
    TEST_ASSERT_EQUAL_UINT32(8, e.tef);
    TEST_ASSERT_EQUAL_UINT32(5, e.kette); /* 3..7 */
    TEST_ASSERT_EQUAL_UINT32(1, e.fremd);
    TEST_ASSERT_EQUAL_UINT32(0, e.seq_luecken);
    TEST_ASSERT_EQUAL_UINT32(139000, e.mittel_ns);
}

void test_auswerten_luecke_und_echo(void)
{
    n_g = 0;
    zug(0, 48, 100);
    g[5].s.seq = 106; /* SEQ 105 fehlt: ein Rahmen ohne TEF-Eintrag */
    g[6].s.seq = 107;
    g[7].s.seq = 108;
    g[5].s.t_us += 48;
    g[6].s.t_us += 48;
    g[7].s.t_us += 48;
    eintrag(10, SENDEZUG_ID_A, CanRichtung::rx, 0); /* eigenes Echo in der Schleife: nicht fremd */
    MitschnittEintrag geordnet[16];
    Mitschnitt        m;
    for (uint32_t i = 0; i < n_g; ++i) {
        mitschnitt_eintragen(m, g[i].s);
    }
    const uint32_t         n = mitschnitt_ordnen(m, geordnet, 16);
    const SendezugErgebnis e = sendezug_auswerten(geordnet, n, SENDEZUG_ID_A, 0);
    TEST_ASSERT_EQUAL_UINT32(8, e.tef);
    TEST_ASSERT_EQUAL_UINT32(5, e.kette); /* 100..104 */
    TEST_ASSERT_EQUAL_UINT32(1, e.seq_luecken);
    TEST_ASSERT_EQUAL_UINT32(0, e.fremd);
    TEST_ASSERT_EQUAL_UINT32(48, e.min_us);
    TEST_ASSERT_EQUAL_UINT32(48000, e.mittel_ns);
    TEST_ASSERT_EQUAL_UINT32(0, sendezug_auswerten(geordnet, n, SENDEZUG_ID_B, 0).tef);
}

void test_trennen(void)
{
    fuellen();
    const SendezugBits     lang = sendezug_bits(true, SENDEZUG_ID_A, muster, 64);
    const SendezugBits     kurz = sendezug_bits(true, SENDEZUG_ID_A, muster, 8);
    const SendezugTrennung t    = sendezug_trennen(lang, 139000, kurz, 48400);
    TEST_ASSERT_TRUE(t.gueltig);
    TEST_ASSERT_EQUAL_UINT32(200000, t.t_daten_ps);
    TEST_ASSERT_EQUAL_UINT32(1000000, t.t_nom_ps);
    /* 48/49 im Wechsel: 7 Abstaende mit 339 us -> 48 428 ns */
    const SendezugTrennung r = sendezug_trennen(lang, 139000, kurz, 48428);
    TEST_ASSERT_TRUE(r.gueltig);
    TEST_ASSERT_UINT32_WITHIN(200, 200000, r.t_daten_ps);
    TEST_ASSERT_UINT32_WITHIN(2000, 1000000, r.t_nom_ps);
    TEST_ASSERT_FALSE(sendezug_trennen(kurz, 48400, lang, 139000).gueltig); /* vertauscht */
    TEST_ASSERT_FALSE(sendezug_trennen(lang, 139000, sendezug_bits(false, SENDEZUG_ID_A, muster, 8), 111000).gueltig);
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_crc15);
    RUN_TEST(test_bits_zug);
    RUN_TEST(test_bits_mit_stopfen);
    RUN_TEST(test_rahmen_und_kennung);
    RUN_TEST(test_auswerten_lueckenlos);
    RUN_TEST(test_auswerten_fremd_dazwischen);
    RUN_TEST(test_auswerten_luecke_und_echo);
    RUN_TEST(test_trennen);
    return UNITY_END();
}
