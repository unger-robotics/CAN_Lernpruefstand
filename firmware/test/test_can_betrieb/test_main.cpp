/* CAN-Betrieb (can/betrieb), auf dem Host: CiTREC, CAN-Zustand, Moduswechsel.
 *
 * Fehlerzaehler und Bits aus CiTREC; OPMOD je Modus gleich der Wertetabelle
 * zustand der DBC und gleich ACAN2517FDSettings::OperationMode; die
 * Zustandstabelle (docs/entwurf/stufe-2a.md, 5.5) samt Bus-Off im
 * Konfigurationsmodus und OPMOD ungleich Soll; der Moduswechsel mit Erfolg, mit
 * Zeitlimit in beiden Phasen, abgelehnt waehrend eines Wechsels, ohne begin() und
 * waehrend der Flut (5.4), auch ueber den Ueberlauf von millis. Seit Stufe 3 der Wechsel des
 * Formats (docs/entwurf/stufe-3.md, 7.1).
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/can/betrieb.h"
#include "../../src/can/generiert/lab_can.h"
#include "../../src/konfig/parameter.h"

void setUp() {}
void tearDown() {}

namespace {

void test_trec(void)
{
    Fehlerzaehler f = betrieb_trec(0x00008003U);
    TEST_ASSERT_EQUAL_UINT8(128, f.tec);
    TEST_ASSERT_EQUAL_UINT8(3, f.rec);
    TEST_ASSERT_FALSE(f.ewarn || f.rxwarn || f.txwarn || f.rxbp || f.txbp || f.bus_off);

    f = betrieb_trec(TREC_EWARN | TREC_TXBP);
    TEST_ASSERT_TRUE(f.ewarn);
    TEST_ASSERT_TRUE(f.txbp);
    TEST_ASSERT_FALSE(f.rxwarn || f.txwarn || f.rxbp || f.bus_off);

    f = betrieb_trec(TREC_BUS_OFF | 0xFF00U);
    TEST_ASSERT_TRUE(f.bus_off);
    TEST_ASSERT_EQUAL_UINT8(255, f.tec);
    TEST_ASSERT_EQUAL_HEX32(0x00200000U, TREC_BUS_OFF);
    TEST_ASSERT_TRUE(betrieb_trec(TREC_RXWARN).rxwarn);
    TEST_ASSERT_TRUE(betrieb_trec(TREC_TXWARN).txwarn);
    TEST_ASSERT_TRUE(betrieb_trec(TREC_RXBP).rxbp);
}

void test_opmod_und_folge(void)
{
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_HEARTBEAT_ZUSTAND_NORMAL_CLASSIC_CHOICE, betrieb_opmod(CanModus::normal, false));
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_HEARTBEAT_ZUSTAND_NORMAL_FD_CHOICE, betrieb_opmod(CanModus::normal, true));
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_HEARTBEAT_ZUSTAND_SCHLEIFE_EXTERN_CHOICE,
                            betrieb_opmod(CanModus::schleife_extern, false));
    TEST_ASSERT_EQUAL_UINT8(LAB_CAN_A_HEARTBEAT_ZUSTAND_SCHLEIFE_INTERN_CHOICE,
                            betrieb_opmod(CanModus::schleife_intern, true));
    /* ACAN2517FDSettings::OperationMode: Normal20B 6, ExternalLoopBack 5, InternalLoopBack 2 */
    TEST_ASSERT_EQUAL_UINT8(6, betrieb_opmod(CanModus::normal, false));
    TEST_ASSERT_EQUAL_UINT8(5, betrieb_opmod(CanModus::schleife_extern, false));
    TEST_ASSERT_EQUAL_UINT8(2, betrieb_opmod(CanModus::schleife_intern, false));

    TEST_ASSERT_TRUE(betrieb_naechster(CanModus::normal) == CanModus::schleife_extern);
    TEST_ASSERT_TRUE(betrieb_naechster(CanModus::schleife_extern) == CanModus::schleife_intern);
    TEST_ASSERT_TRUE(betrieb_naechster(CanModus::schleife_intern) == CanModus::normal);
    TEST_ASSERT_FALSE(betrieb_schleife(CanModus::normal));
    TEST_ASSERT_TRUE(betrieb_schleife(CanModus::schleife_intern));
    TEST_ASSERT_EQUAL_UINT8(1, static_cast<uint8_t>(CanModus::schleife_extern)); /* = CAN_START_SCHLEIFE */

    TEST_ASSERT_EQUAL_STRING("schleife_extern", betrieb_modus_name(CanModus::schleife_extern));
    TEST_ASSERT_EQUAL_STRING("Schleife intern", betrieb_modus_text(CanModus::schleife_intern));
    TEST_ASSERT_EQUAL_STRING("normal_classic", betrieb_opmod_name(6));
    TEST_ASSERT_EQUAL_STRING("?", betrieb_opmod_name(8));
    TEST_ASSERT_EQUAL_STRING("bus_off", betrieb_zustand_name(CanZustand::bus_off));
}

void test_zustand(void)
{
    const uint8_t soll = OPMOD_SCHLEIFE_EXTERN;
    TEST_ASSERT_TRUE(betrieb_zustand(false, false, soll, soll, 0) == CanZustand::konfig);
    TEST_ASSERT_TRUE(betrieb_zustand(true, true, soll, soll, 0) == CanZustand::konfig);
    TEST_ASSERT_TRUE(betrieb_zustand(true, false, OPMOD_KONFIGURATION, soll, TREC_BUS_OFF) == CanZustand::konfig);
    TEST_ASSERT_TRUE(betrieb_zustand(true, false, soll, soll, TREC_BUS_OFF | TREC_TXBP) == CanZustand::bus_off);
    TEST_ASSERT_TRUE(betrieb_zustand(true, false, soll, soll, TREC_TXBP) == CanZustand::eingeschraenkt);
    TEST_ASSERT_TRUE(betrieb_zustand(true, false, soll, soll, TREC_EWARN) == CanZustand::eingeschraenkt);
    TEST_ASSERT_TRUE(betrieb_zustand(true, false, OPMOD_EINGESCHRAENKT, OPMOD_EINGESCHRAENKT, 0)
                     == CanZustand::eingeschraenkt);
    TEST_ASSERT_TRUE(betrieb_zustand(true, false, OPMOD_NORMAL_CLASSIC, soll, 0) == CanZustand::eingeschraenkt);
    TEST_ASSERT_TRUE(betrieb_zustand(true, false, soll, soll, 0x0000FFFFU) == CanZustand::normal); /* Zaehler allein */
}

void test_wechsel_ok(void)
{
    ModusWechsel w;
    wechsel_starten(w, CanModus::schleife_extern);
    TEST_ASSERT_FALSE(wechsel_laeuft(w));
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_SCHLEIFE_EXTERN, 900) == WechselAktion::keine);

    TEST_ASSERT_TRUE(wechsel_befehl(w, 7, true, false, 1000) == WechselAktion::konfig_anfordern);
    TEST_ASSERT_TRUE(wechsel_laeuft(w));
    TEST_ASSERT_TRUE(w.ziel == CanModus::schleife_intern);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_SCHLEIFE_EXTERN, 1001) == WechselAktion::keine);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_KONFIGURATION, 1002) == WechselAktion::ziel_anfordern);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_KONFIGURATION, 1003) == WechselAktion::keine);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_SCHLEIFE_INTERN, 1004) == WechselAktion::fertig_ok);
    TEST_ASSERT_FALSE(wechsel_laeuft(w));
    TEST_ASSERT_TRUE(w.modus == CanModus::schleife_intern);
    TEST_ASSERT_EQUAL_UINT32(7, w.befehl_nr);
    TEST_ASSERT_EQUAL_UINT32(1000, w.start_ms);
    TEST_ASSERT_EQUAL_UINT32(1, w.wechsel);

    /* weiter nach normal -- im Format FD verlangt normal OPMOD 0, nicht 6 */
    ModusWechsel f;
    wechsel_starten(f, CanModus::schleife_intern, true);
    TEST_ASSERT_TRUE(wechsel_befehl(f, 8, true, false, 2000) == WechselAktion::konfig_anfordern);
    TEST_ASSERT_TRUE(f.ziel_fd);
    TEST_ASSERT_TRUE(wechsel_tick(f, OPMOD_KONFIGURATION, 2001) == WechselAktion::ziel_anfordern);
    TEST_ASSERT_TRUE(wechsel_tick(f, OPMOD_NORMAL_CLASSIC, 2002) == WechselAktion::keine);
    TEST_ASSERT_TRUE(wechsel_tick(f, OPMOD_NORMAL_FD, 2003) == WechselAktion::fertig_ok);
    TEST_ASSERT_TRUE(f.modus == CanModus::normal);
    TEST_ASSERT_TRUE(f.fd);
    TEST_ASSERT_EQUAL_UINT32(1, f.wechsel);
    TEST_ASSERT_EQUAL_UINT32(0, f.format_wechsel);
}

/* Formatwechsel (Stufe 3, docs/entwurf/stufe-3.md 7.1): Modus bleibt, OPMOD 6 <-> 0 ueber Konfiguration;
 * in der Schleife dasselbe OPMOD; Zeitlimit stellt Modus und Format zurueck; x und Anlauf behalten es. */
void test_format(void)
{
    ModusWechsel w;
    wechsel_starten(w, CanModus::normal, true);
    TEST_ASSERT_TRUE(wechsel_format(w, 3, true, true, false, true, 900) == WechselAktion::fertig_ok); /* schon FD */
    TEST_ASSERT_FALSE(wechsel_laeuft(w));

    TEST_ASSERT_TRUE(wechsel_format(w, 4, true, true, false, false, 1000) == WechselAktion::konfig_anfordern);
    TEST_ASSERT_TRUE(w.ziel == CanModus::normal);
    TEST_ASSERT_FALSE(w.ziel_fd);
    TEST_ASSERT_TRUE(wechsel_format(w, 5, true, true, false, true, 1000) == WechselAktion::abgelehnt_laeuft);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_KONFIGURATION, 1001) == WechselAktion::ziel_anfordern);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_NORMAL_FD, 1002) == WechselAktion::keine);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_NORMAL_CLASSIC, 1003) == WechselAktion::fertig_ok);
    TEST_ASSERT_FALSE(w.fd);
    TEST_ASSERT_TRUE(w.modus == CanModus::normal);
    TEST_ASSERT_EQUAL_UINT32(1, w.format_wechsel);
    TEST_ASSERT_EQUAL_UINT32(0, w.wechsel);
    TEST_ASSERT_EQUAL_UINT32(4, w.befehl_nr);

    /* x behaelt das Format: Classic in die Schleife und zurueck nach normal mit OPMOD 6 */
    TEST_ASSERT_TRUE(wechsel_befehl(w, 6, true, false, 2000) == WechselAktion::konfig_anfordern);
    TEST_ASSERT_FALSE(w.ziel_fd);
    wechsel_tick(w, OPMOD_KONFIGURATION, 2001);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_SCHLEIFE_EXTERN, 2002) == WechselAktion::fertig_ok);
    TEST_ASSERT_FALSE(w.fd);

    /* in der Schleife: nach FD mit demselben OPMOD 5 */
    TEST_ASSERT_TRUE(wechsel_format(w, 7, true, true, false, true, 3000) == WechselAktion::konfig_anfordern);
    TEST_ASSERT_TRUE(w.ziel == CanModus::schleife_extern);
    wechsel_tick(w, OPMOD_KONFIGURATION, 3001);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_SCHLEIFE_EXTERN, 3002) == WechselAktion::fertig_ok);
    TEST_ASSERT_TRUE(w.fd);
    TEST_ASSERT_EQUAL_UINT32(2, w.format_wechsel);
    TEST_ASSERT_EQUAL_UINT32(1, w.wechsel);

    /* Zeitlimit: Modus und Format bleiben die alten */
    TEST_ASSERT_TRUE(wechsel_format(w, 8, true, true, false, false, 4000) == WechselAktion::konfig_anfordern);
    wechsel_tick(w, OPMOD_KONFIGURATION, 4001);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_KONFIGURATION, 4001 + MODUS_PHASE_MS) == WechselAktion::fertig_zeit);
    TEST_ASSERT_TRUE(w.fd);
    TEST_ASSERT_TRUE(w.ziel_fd);
    TEST_ASSERT_TRUE(w.ziel == CanModus::schleife_extern);
    TEST_ASSERT_EQUAL_UINT32(2, w.format_wechsel);

    /* Anlauf behaelt das Format und zaehlt nicht */
    TEST_ASSERT_TRUE(wechsel_anlauf(w, true, 5000) == WechselAktion::konfig_anfordern);
    TEST_ASSERT_TRUE(w.ziel_fd);
    wechsel_tick(w, OPMOD_KONFIGURATION, 5001);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_SCHLEIFE_EXTERN, 5002) == WechselAktion::fertig_ok);
    TEST_ASSERT_TRUE(w.fd);
    TEST_ASSERT_EQUAL_UINT32(2, w.format_wechsel);
}

void test_format_abgelehnt(void)
{
    ModusWechsel w;
    wechsel_starten(w, CanModus::normal, false);
    TEST_ASSERT_TRUE(wechsel_format(w, 1, true, false, false, true, 0) == WechselAktion::abgelehnt_nicht_bereit);
    TEST_ASSERT_TRUE(wechsel_format(w, 2, false, true, false, true, 0) == WechselAktion::abgelehnt_nicht_bereit);
    TEST_ASSERT_TRUE(wechsel_format(w, 3, true, true, true, true, 0) == WechselAktion::abgelehnt_laeuft);
    TEST_ASSERT_FALSE(wechsel_laeuft(w));
    TEST_ASSERT_TRUE(wechsel_befehl(w, 4, true, false, 0) == WechselAktion::konfig_anfordern);
    TEST_ASSERT_TRUE(wechsel_format(w, 5, true, true, false, true, 1) == WechselAktion::abgelehnt_laeuft);
    TEST_ASSERT_FALSE(w.ziel_fd);
}

void test_wechsel_zeitlimit(void)
{
    ModusWechsel w;
    wechsel_starten(w, CanModus::normal);
    wechsel_befehl(w, 1, true, false, 1000);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_NORMAL_CLASSIC, 1000 + MODUS_PHASE_MS - 1) == WechselAktion::keine);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_NORMAL_CLASSIC, 1000 + MODUS_PHASE_MS) == WechselAktion::fertig_zeit);
    TEST_ASSERT_FALSE(wechsel_laeuft(w));
    TEST_ASSERT_TRUE(w.modus == CanModus::normal);
    TEST_ASSERT_EQUAL_UINT32(1, w.zeitueberschreitungen);

    wechsel_befehl(w, 2, true, false, 5000);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_KONFIGURATION, 5010) == WechselAktion::ziel_anfordern);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_KONFIGURATION, 5010 + MODUS_PHASE_MS - 1) == WechselAktion::keine);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_KONFIGURATION, 5010 + MODUS_PHASE_MS) == WechselAktion::fertig_zeit);
    TEST_ASSERT_TRUE(w.modus == CanModus::normal);
    TEST_ASSERT_EQUAL_UINT32(2, w.zeitueberschreitungen);
    TEST_ASSERT_EQUAL_UINT32(0, w.wechsel);
}

void test_wechsel_abgelehnt(void)
{
    ModusWechsel w;
    wechsel_starten(w, CanModus::schleife_extern);
    TEST_ASSERT_TRUE(wechsel_befehl(w, 1, false, false, 0) == WechselAktion::abgelehnt_nicht_bereit);
    TEST_ASSERT_TRUE(wechsel_befehl(w, 2, true, true, 0) == WechselAktion::abgelehnt_laeuft);
    TEST_ASSERT_FALSE(wechsel_laeuft(w));
    TEST_ASSERT_TRUE(wechsel_befehl(w, 3, true, false, 0) == WechselAktion::konfig_anfordern);
    TEST_ASSERT_TRUE(wechsel_befehl(w, 4, true, false, 1) == WechselAktion::abgelehnt_laeuft);
    TEST_ASSERT_EQUAL_UINT32(3, w.befehl_nr);
}

/* Anlauf im ersten Tick (Entwurf 2b 16.2): ueber Konfiguration zurueck in denselben Modus, ohne Befehl
 * und ohne als Wechsel zu zaehlen; ein spaeteres x zaehlt wieder. */
void test_anlauf(void)
{
    ModusWechsel w;
    wechsel_starten(w, CanModus::normal);
    TEST_ASSERT_TRUE(wechsel_anlauf(w, false, 900) == WechselAktion::keine); /* begin() gescheitert */
    TEST_ASSERT_FALSE(wechsel_laeuft(w));

    TEST_ASSERT_TRUE(wechsel_anlauf(w, true, 1000) == WechselAktion::konfig_anfordern);
    TEST_ASSERT_TRUE(wechsel_laeuft(w));
    TEST_ASSERT_TRUE(w.anlauf);
    TEST_ASSERT_TRUE(w.ziel == CanModus::normal);
    TEST_ASSERT_EQUAL_UINT32(0, w.befehl_nr);
    TEST_ASSERT_TRUE(wechsel_anlauf(w, true, 1000) == WechselAktion::keine); /* laeuft schon */
    TEST_ASSERT_TRUE(wechsel_befehl(w, 5, true, false, 1000) == WechselAktion::abgelehnt_laeuft);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_KONFIGURATION, 1001) == WechselAktion::ziel_anfordern);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_NORMAL_CLASSIC, 1002) == WechselAktion::fertig_ok);
    TEST_ASSERT_TRUE(w.modus == CanModus::normal);
    TEST_ASSERT_FALSE(w.anlauf);
    TEST_ASSERT_EQUAL_UINT32(0, w.wechsel);

    TEST_ASSERT_TRUE(wechsel_befehl(w, 6, true, false, 2000) == WechselAktion::konfig_anfordern);
    TEST_ASSERT_FALSE(w.anlauf);
    wechsel_tick(w, OPMOD_KONFIGURATION, 2001);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_SCHLEIFE_EXTERN, 2002) == WechselAktion::fertig_ok);
    TEST_ASSERT_EQUAL_UINT32(1, w.wechsel);

    ModusWechsel s; /* Start in der Schleife: der Anlauf fuehrt dorthin zurueck; Zeitlimit wie jeder Wechsel */
    wechsel_starten(s, CanModus::schleife_extern);
    wechsel_anlauf(s, true, 3000);
    TEST_ASSERT_TRUE(s.ziel == CanModus::schleife_extern);
    TEST_ASSERT_TRUE(wechsel_tick(s, OPMOD_SCHLEIFE_EXTERN, 3000 + MODUS_PHASE_MS) == WechselAktion::fertig_zeit);
    TEST_ASSERT_FALSE(s.anlauf);
    TEST_ASSERT_EQUAL_UINT32(1, s.zeitueberschreitungen);
}

void test_ueberlauf(void)
{
    ModusWechsel w;
    wechsel_starten(w, CanModus::schleife_extern);
    const uint32_t start = 0xFFFFFFF0U;
    wechsel_befehl(w, 1, true, false, start);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_SCHLEIFE_EXTERN, start + 20) == WechselAktion::keine);
    TEST_ASSERT_TRUE(wechsel_tick(w, OPMOD_SCHLEIFE_EXTERN, start + MODUS_PHASE_MS)
                     == WechselAktion::fertig_zeit);
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_trec);
    RUN_TEST(test_opmod_und_folge);
    RUN_TEST(test_zustand);
    RUN_TEST(test_wechsel_ok);
    RUN_TEST(test_wechsel_zeitlimit);
    RUN_TEST(test_wechsel_abgelehnt);
    RUN_TEST(test_format);
    RUN_TEST(test_format_abgelehnt);
    RUN_TEST(test_anlauf);
    RUN_TEST(test_ueberlauf);
    return UNITY_END();
}
