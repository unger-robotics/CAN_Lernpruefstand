/* Kreuz (app/kreuz), auf dem Host: Fern-LED, Quittung und L1, Ping und Pong,
 * Partner-Automat (docs/entwurf/stufe-2a.md, 5.1 bis 5.3).
 *
 * Soll bei bekanntem und unbekanntem Partner; Zaehler 255 -> 1, nie 0; Befehl neu
 * gegen Wiederholung; L1-Formel samt intern groesser als RTT; Quittung ueber den
 * Ueberlauf von micros, doppelt, mit altem Zaehler oder falschem Zeitstempel,
 * Deadline; Pong-Fenster; Partner unbekannt -> lebt -> abwesend -> lebt, unbekannt ohne
 * Heartbeat -> abwesend ohne Timeout (B5), Luecken,
 * Alive-Ueberlauf ohne Verlust, doppelter Alive, Neustart des Partners; Status und
 * Taster nur bei Aenderung; Ruecksetzen nach einem Moduswechsel.
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/app/kreuz.h"
#include "../../src/konfig/parameter.h"

void setUp() {}
void tearDown() {}

namespace {

SigHeartbeat hb(uint8_t alive, uint32_t laufzeit_s = 10)
{
    SigHeartbeat h;
    h.alive      = alive;
    h.laufzeit_s = laufzeit_s;
    return h;
}

void test_druck_soll_und_zaehler(void)
{
    Kreuz        k;
    SigLedBefehl b = kreuz_druck(k, 1000);
    TEST_ASSERT_TRUE(b.soll); /* Partner-LED unbekannt: an */
    TEST_ASSERT_EQUAL_UINT8(1, b.zaehler);
    TEST_ASSERT_EQUAL_UINT32(1000, b.zeitstempel_us);
    TEST_ASSERT_TRUE(k.befehl.offen);

    SigLedStatus an;
    an.soll = true;
    TEST_ASSERT_TRUE(kreuz_status(k, an));
    b = kreuz_druck(k, 2000);
    TEST_ASSERT_FALSE(b.soll); /* gegen den bekannten Soll */
    TEST_ASSERT_EQUAL_UINT8(2, b.zaehler);

    k.befehl.zaehler = 255;
    TEST_ASSERT_EQUAL_UINT8(1, kreuz_druck(k, 3000).zaehler); /* nach 255 folgt 1, nie 0 */

    const SigLedBefehl wiederholung = kreuz_befehl(k);
    TEST_ASSERT_EQUAL_UINT8(1, wiederholung.zaehler);
    TEST_ASSERT_EQUAL_UINT32(3000, wiederholung.zeitstempel_us);
    TEST_ASSERT_EQUAL_UINT8(0, kreuz_befehl(Kreuz{}).zaehler); /* vor dem ersten Druck */
}

void test_befehl_neu(void)
{
    Kreuz        k;
    SigLedBefehl b;
    TEST_ASSERT_FALSE(kreuz_befehl_neu(k, b)); /* Zaehler 0: kein Befehl */
    b.zaehler = 3;
    TEST_ASSERT_TRUE(kreuz_befehl_neu(k, b));
    TEST_ASSERT_FALSE(kreuz_befehl_neu(k, b)); /* Wiederholung */
    b.zaehler = 4;
    TEST_ASSERT_TRUE(kreuz_befehl_neu(k, b));
    TEST_ASSERT_EQUAL_UINT8(4, k.quittiert);

    b.zeitstempel_us    = 77;
    const SigQuittung q = kreuz_quittung(b, 70000);
    TEST_ASSERT_EQUAL_UINT8(4, q.zaehler);
    TEST_ASSERT_EQUAL_UINT32(77, q.echo_zeitstempel_us);
    TEST_ASSERT_EQUAL_UINT16(65535, q.intern_us); /* gesaettigt */
}

void test_l1(void)
{
    TEST_ASSERT_EQUAL_UINT32(1150, kreuz_l1_us(2000, 300));
    TEST_ASSERT_EQUAL_UINT32(1000, kreuz_l1_us(1000, 1000));
    TEST_ASSERT_EQUAL_UINT32(500, kreuz_l1_us(500, 800)); /* intern groesser als RTT: RTT */
}

void test_quittung(void)
{
    Kreuz          k;
    const uint32_t t0 = 0xFFFFFF00U;
    kreuz_druck(k, t0);
    SigQuittung q;
    q.zaehler             = 1;
    q.echo_zeitstempel_us = t0;
    q.intern_us           = 300;
    uint32_t rtt          = 0;
    uint32_t l1           = 0;
    TEST_ASSERT_TRUE(kreuz_quittung_empfangen(k, q, t0 + 2000, rtt, l1)); /* ueber den Ueberlauf von micros */
    TEST_ASSERT_EQUAL_UINT32(2000, rtt);
    TEST_ASSERT_EQUAL_UINT32(1150, l1);
    TEST_ASSERT_EQUAL_UINT32(1150, k.l1_letzte_us);
    TEST_ASSERT_EQUAL_UINT32(1, k.l1_anzahl);
    TEST_ASSERT_FALSE(k.befehl.offen);

    TEST_ASSERT_FALSE(kreuz_quittung_empfangen(k, q, t0 + 3000, rtt, l1)); /* doppelt */
    TEST_ASSERT_EQUAL_UINT32(1, k.quittung_fremd);

    kreuz_druck(k, 5000);
    q.echo_zeitstempel_us = 5000; /* alter Zaehler 1 */
    TEST_ASSERT_FALSE(kreuz_quittung_empfangen(k, q, 6000, rtt, l1));
    q.zaehler             = 2;
    q.echo_zeitstempel_us = 4999; /* falscher Zeitstempel */
    TEST_ASSERT_FALSE(kreuz_quittung_empfangen(k, q, 6000, rtt, l1));
    TEST_ASSERT_EQUAL_UINT32(3, k.quittung_fremd);

    q.echo_zeitstempel_us = 5000;
    q.intern_us           = 0;
    TEST_ASSERT_TRUE(kreuz_quittung_empfangen(k, q, 5000 + 2 * (L1_DEADLINE_US + 1), rtt, l1));
    TEST_ASSERT_EQUAL_UINT32(L1_DEADLINE_US + 1, l1);
    TEST_ASSERT_EQUAL_UINT32(1, k.deadline_verfehlt);
    TEST_ASSERT_EQUAL_UINT32(L1_DEADLINE_US + 1, k.l1_max_us);
    TEST_ASSERT_EQUAL_UINT32(2, k.l1_anzahl);
}

void test_ping_pong(void)
{
    Kreuz    k;
    uint32_t rtt = 0;
    SigPong  vorher;
    TEST_ASSERT_FALSE(kreuz_pong_empfangen(k, vorher, 100, rtt)); /* noch kein Ping */
    TEST_ASSERT_EQUAL_UINT32(1, k.pong_fremd);

    const SigPing p1 = kreuz_ping(k, 1000);
    TEST_ASSERT_EQUAL_UINT8(1, p1.folge);
    TEST_ASSERT_EQUAL_UINT32(1, k.pings);
    const SigPong antwort = kreuz_pong(p1, 250);
    TEST_ASSERT_EQUAL_UINT32(1000, antwort.echo_zeitstempel_us);
    TEST_ASSERT_EQUAL_UINT8(1, antwort.folge);
    TEST_ASSERT_EQUAL_UINT16(250, antwort.intern_us);
    TEST_ASSERT_TRUE(kreuz_pong_empfangen(k, antwort, 1900, rtt));
    TEST_ASSERT_EQUAL_UINT32(900, rtt);
    TEST_ASSERT_EQUAL_UINT32(1, k.pongs);
    TEST_ASSERT_EQUAL_UINT32(900, k.rtt_max_us);

    for (uint32_t i = 0; i < 9; ++i) {
        kreuz_ping(k, 2000 + i); /* Folge jetzt 10 */
    }
    SigPong alt = antwort;
    alt.folge   = 2; /* 8 zurueck: ausserhalb */
    TEST_ASSERT_FALSE(kreuz_pong_empfangen(k, alt, 3000, rtt));
    alt.folge = 3; /* 7 zurueck: im Fenster */
    TEST_ASSERT_TRUE(kreuz_pong_empfangen(k, alt, 3000, rtt));
    TEST_ASSERT_EQUAL_UINT32(2000, rtt);
    TEST_ASSERT_EQUAL_UINT16(65535, kreuz_pong(p1, 1000000).intern_us);
}

void test_partner(void)
{
    Kreuz k;
    TEST_ASSERT_TRUE(kreuz_partner_tick(k, PARTNER_TIMEOUT_MS - 1) == PartnerEreignis::keins); /* unbekannt bis zur Frist */
    TEST_ASSERT_TRUE(kreuz_heartbeat(k, hb(10), 1000) == PartnerEreignis::lebt);
    TEST_ASSERT_TRUE(k.partner.lage == PartnerLage::lebt);
    TEST_ASSERT_TRUE(kreuz_heartbeat(k, hb(11), 1100) == PartnerEreignis::keins);
    TEST_ASSERT_EQUAL_UINT32(0, k.partner.verpasst);
    kreuz_heartbeat(k, hb(13), 1300); /* 12 fehlt */
    kreuz_heartbeat(k, hb(18), 1800); /* 14 bis 17 fehlen */
    TEST_ASSERT_EQUAL_UINT32(5, k.partner.verpasst);
    kreuz_heartbeat(k, hb(254), 1900); /* 19 bis 253 fehlen */
    kreuz_heartbeat(k, hb(255), 2000);
    kreuz_heartbeat(k, hb(0), 2100); /* Ueberlauf ohne Verlust */
    TEST_ASSERT_EQUAL_UINT32(5 + 235, k.partner.verpasst);
    kreuz_heartbeat(k, hb(0), 2150); /* doppelt: keine Luecke */
    TEST_ASSERT_EQUAL_UINT32(5 + 235, k.partner.verpasst);
    TEST_ASSERT_EQUAL_UINT32(8, k.partner.alive_empfangen);

    TEST_ASSERT_TRUE(kreuz_partner_tick(k, 2150 + PARTNER_TIMEOUT_MS - 1) == PartnerEreignis::keins);
    TEST_ASSERT_TRUE(kreuz_partner_tick(k, 2150 + PARTNER_TIMEOUT_MS) == PartnerEreignis::abwesend);
    TEST_ASSERT_EQUAL_UINT32(1, k.partner.timeouts);
    TEST_ASSERT_TRUE(kreuz_partner_tick(k, 9000) == PartnerEreignis::keins);
    TEST_ASSERT_TRUE(kreuz_heartbeat(k, hb(40), 9100) == PartnerEreignis::lebt); /* die Pause zaehlt keine Luecke */
    TEST_ASSERT_EQUAL_UINT32(5 + 235, k.partner.verpasst);
    TEST_ASSERT_EQUAL_UINT32(1, k.partner.timeouts);
    TEST_ASSERT_EQUAL_STRING("lebt", partner_lage_name(k.partner.lage));
    TEST_ASSERT_EQUAL_STRING("abwesend", partner_lage_name(PartnerLage::abwesend));
}

void test_partner_neustart(void)
{
    Kreuz k;
    k.quittiert = 9;
    kreuz_heartbeat(k, hb(1, 100), 1000);
    kreuz_heartbeat(k, hb(2, 101), 2000);
    TEST_ASSERT_EQUAL_UINT8(9, k.quittiert);
    kreuz_heartbeat(k, hb(0, 0), 3000); /* Laufzeit sinkt: Neustart */
    TEST_ASSERT_EQUAL_UINT32(1, k.partner.neustarts);
    TEST_ASSERT_EQUAL_UINT8(0, k.quittiert);
    TEST_ASSERT_EQUAL_UINT32(0, k.partner.verpasst);
}

/* B5 aus T-L08a, Variante 3: nie gehoert heisst abwesend, aber kein Timeout. */
void test_partner_ausgeblieben(void)
{
    Kreuz k;
    kreuz_partner_erwarten(k, 1000);
    TEST_ASSERT_TRUE(kreuz_partner_tick(k, 1000 + PARTNER_TIMEOUT_MS - 1) == PartnerEreignis::keins);
    TEST_ASSERT_TRUE(k.partner.lage == PartnerLage::unbekannt);
    TEST_ASSERT_TRUE(kreuz_partner_tick(k, 1000 + PARTNER_TIMEOUT_MS) == PartnerEreignis::ausgeblieben);
    TEST_ASSERT_TRUE(k.partner.lage == PartnerLage::abwesend);
    TEST_ASSERT_EQUAL_UINT32(0, k.partner.timeouts);
    TEST_ASSERT_TRUE(kreuz_partner_tick(k, 9000) == PartnerEreignis::keins); /* meldet einmal */

    TEST_ASSERT_TRUE(kreuz_heartbeat(k, hb(7), 9100) == PartnerEreignis::lebt);
    TEST_ASSERT_EQUAL_UINT32(0, k.partner.verpasst);
    TEST_ASSERT_EQUAL_UINT32(0, k.partner.neustarts); /* keine Laufzeit zum Vergleich */
    TEST_ASSERT_EQUAL_UINT32(0, k.partner.timeouts);
}

void test_status_taster_fehler(void)
{
    Kreuz        k;
    SigLedStatus s;
    s.hell_prozent = 50;
    s.seit_ms      = 10;
    TEST_ASSERT_TRUE(kreuz_status(k, s)); /* erster Status */
    TEST_ASSERT_TRUE(k.partner.led_bekannt);
    s.seit_ms = 110;
    TEST_ASSERT_FALSE(kreuz_status(k, s)); /* nur das Alter */
    s.quelle = 5;
    TEST_ASSERT_TRUE(kreuz_status(k, s));

    SigTaster t;
    TEST_ASSERT_TRUE(kreuz_taster(k, t)); /* erster Stand */
    t.druckdauer_ms = 40;
    TEST_ASSERT_FALSE(kreuz_taster(k, t));
    t.gedrueckt     = true;
    t.betaetigungen = 1;
    TEST_ASSERT_TRUE(kreuz_taster(k, t));

    SigFehler f;
    f.tec = 8;
    kreuz_fehler(k, f);
    TEST_ASSERT_EQUAL_UINT8(8, k.partner.fehler.tec);
}

void test_modus_neu(void)
{
    Kreuz k;
    kreuz_druck(k, 100);
    SigLedBefehl b;
    b.zaehler = 6;
    kreuz_befehl_neu(k, b);
    kreuz_ping(k, 200);
    kreuz_heartbeat(k, hb(1), 300);
    k.l1_anzahl = 4;
    SigDiagnose d;
    d.heap_frei = 1234;
    kreuz_diagnose(k, d, 350); /* Stufe 3 */
    TEST_ASSERT_EQUAL_UINT32(1, k.partner.diagnosen);
    TEST_ASSERT_EQUAL_UINT32(350, k.partner.diagnose_ms);
    TEST_ASSERT_EQUAL_UINT32(1234, k.partner.diagnose.heap_frei);

    kreuz_modus_neu(k);
    TEST_ASSERT_EQUAL_UINT32(0, k.partner.diagnosen);
    TEST_ASSERT_EQUAL_UINT32(0, k.partner.diagnose.heap_frei);
    TEST_ASSERT_TRUE(k.partner.lage == PartnerLage::unbekannt);
    TEST_ASSERT_EQUAL_UINT32(0, k.pings);
    TEST_ASSERT_EQUAL_UINT32(0, k.l1_anzahl);
    TEST_ASSERT_EQUAL_UINT8(1, k.befehl.zaehler);
    TEST_ASSERT_FALSE(k.befehl.offen);
    TEST_ASSERT_EQUAL_UINT8(6, k.quittiert);
    TEST_ASSERT_EQUAL_UINT8(1, k.ping_folge);
    TEST_ASSERT_TRUE(kreuz_heartbeat(k, hb(9), 400) == PartnerEreignis::lebt);
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_druck_soll_und_zaehler);
    RUN_TEST(test_befehl_neu);
    RUN_TEST(test_l1);
    RUN_TEST(test_quittung);
    RUN_TEST(test_ping_pong);
    RUN_TEST(test_partner);
    RUN_TEST(test_partner_neustart);
    RUN_TEST(test_partner_ausgeblieben);
    RUN_TEST(test_status_taster_fehler);
    RUN_TEST(test_modus_neu);
    return UNITY_END();
}
