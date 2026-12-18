/* Flut (app/flut), auf dem Host: Sender und Empfaenger
 * (docs/entwurf/stufe-2a.md, 5.6; docs/entwurf/stufe-2b.md, 5).
 *
 * Sender: Start merkt die Basis und laesst nr stehen; offene Sendungen nach flut_soll() und
 * dem Rest des Deckels; Ende genau nach FLUT_DAUER_MS; Bilanz genau nach dem Nachlauf, in der
 * Schleife Saetze wie in Stufe 2a, in Normal ohne empfangen und Luecken; TEC max und Bus-Off
 * nur waehrend der Flut; Sicht live und danach.
 * Empfaenger mit dem echten kreuz_heartbeat(): vollstaendig; erster und letzter Flut-Rahmen
 * verloren (empfangen + Luecken = gesendet); Beginn ohne Anfang; Abbruch durch Abwesenheit,
 * Neustart (mit und ohne Flag) und Moduswechsel; die Schleife laesst ihn aus; beide fluten.
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include "../../src/app/flut.h"
#include "../../src/app/zustand.h"
#include "../../src/konfig/parameter.h"

void setUp() {}
void tearDown() {}

namespace {

constexpr uint32_t START_MS = 1000;

/* Ein Zustand in der Schleife mit Zaehlern ungleich 0, damit die Basis sichtbar wird. */
Zustand zustand_mit_zaehlern()
{
    Zustand z;
    z.can.wechsel.modus             = CanModus::schleife_extern;
    z.kreuz.partner.alive_empfangen = 100;
    z.kreuz.partner.verpasst        = 2;
    z.can.rx_ueberlauf              = 3;
    z.can.rx_stau                   = 4;
    z.lauf.tick_verfehlt            = 5;
    return z;
}

void test_starten(void)
{
    Zustand z          = zustand_mit_zaehlern();
    z.can.flut.nr      = 7;
    z.can.flut.luecken = 9; /* Bilanz der letzten Flut */
    const uint32_t nr  = z.aenderung_nr;
    flut_starten(z, START_MS);
    const FlutStand &f = z.can.flut;
    TEST_ASSERT_TRUE(f.laeuft);
    TEST_ASSERT_FALSE(f.nachlauf);
    TEST_ASSERT_EQUAL_UINT32(START_MS, f.start_ms);
    TEST_ASSERT_EQUAL_UINT32(7, f.nr);
    TEST_ASSERT_EQUAL_UINT32(0, f.luecken);
    TEST_ASSERT_EQUAL_UINT32(100, f.basis_empfangen);
    TEST_ASSERT_EQUAL_UINT32(2, f.basis_verpasst);
    TEST_ASSERT_EQUAL_UINT32(3, f.basis_ueberlauf);
    TEST_ASSERT_EQUAL_UINT32(4, f.basis_stau);
    TEST_ASSERT_EQUAL_UINT32(5, f.basis_verfehlt);
    TEST_ASSERT_EQUAL_UINT32(nr + 1, z.aenderung_nr);
}

void test_offen(void)
{
    FlutStand f;
    TEST_ASSERT_EQUAL_UINT32(0, flut_offen(f, 2, START_MS + 100)); /* keine Flut */
    f.laeuft   = true;
    f.start_ms = START_MS;
    TEST_ASSERT_EQUAL_UINT32(0, flut_offen(f, 2, START_MS));
    TEST_ASSERT_EQUAL_UINT32(1, flut_offen(f, 2, START_MS + 2));   /* 500/s: einer je 2 ms */
    TEST_ASSERT_EQUAL_UINT32(2, flut_offen(f, 2, START_MS + 10));  /* 5 faellig, Deckel 2 */
    TEST_ASSERT_EQUAL_UINT32(1, flut_offen(f, 1, START_MS + 10));
    TEST_ASSERT_EQUAL_UINT32(0, flut_offen(f, 0, START_MS + 10));
    f.gesendet = 4;
    TEST_ASSERT_EQUAL_UINT32(1, flut_offen(f, 2, START_MS + 10));
    f.gesendet = 6; /* voraus: nichts */
    TEST_ASSERT_EQUAL_UINT32(0, flut_offen(f, 2, START_MS + 10));
    f.gesendet = 29999;
    TEST_ASSERT_EQUAL_UINT32(1, flut_offen(f, 2, START_MS + 70000)); /* Deckel 30 000 */
}

void test_ende_und_bilanz(void)
{
    Zustand z = zustand_mit_zaehlern();
    flut_starten(z, START_MS);
    FlutStand &f = z.can.flut;
    f.gesendet   = 30000;
    f.tx_voll    = 1;
    f.tec_max    = 12;
    f.bus_off    = true;
    LogSatz saetze[FLUT_SAETZE];

    TEST_ASSERT_FALSE(flut_tick(z, START_MS + FLUT_DAUER_MS - 1, saetze));
    TEST_ASSERT_TRUE(f.laeuft);
    TEST_ASSERT_FALSE(flut_tick(z, START_MS + FLUT_DAUER_MS, saetze)); /* genau nach der Dauer */
    TEST_ASSERT_FALSE(f.laeuft);
    TEST_ASSERT_TRUE(f.nachlauf);

    /* Empfang waehrend der Flut: 29 998 Heartbeats, eine Luecke von 2 */
    z.kreuz.partner.alive_empfangen += 29998;
    z.kreuz.partner.verpasst += 2;
    z.can.rx_ueberlauf += 1;
    z.can.rx_stau += 2;
    z.lauf.tick_verfehlt += 3;

    const uint32_t ende = START_MS + FLUT_DAUER_MS;
    TEST_ASSERT_FALSE(flut_tick(z, ende + FLUT_NACHLAUF_MS - 1, saetze));
    const uint32_t nr = z.aenderung_nr;
    TEST_ASSERT_TRUE(flut_tick(z, ende + FLUT_NACHLAUF_MS, saetze));
    TEST_ASSERT_FALSE(f.nachlauf);
    TEST_ASSERT_EQUAL_UINT32(1, f.nr);
    TEST_ASSERT_EQUAL_UINT32(29998, f.empfangen);
    TEST_ASSERT_EQUAL_UINT32(2, f.luecken);
    TEST_ASSERT_EQUAL_UINT32(nr + 1, z.aenderung_nr);

    TEST_ASSERT_EQUAL(LogTyp::flut_ende1, saetze[0].typ);
    TEST_ASSERT_EQUAL_UINT32(ende + FLUT_NACHLAUF_MS, saetze[0].t_ms);
    TEST_ASSERT_EQUAL_UINT32(30000, saetze[0].a);
    TEST_ASSERT_EQUAL_UINT32(29998, saetze[0].b);
    TEST_ASSERT_EQUAL_UINT32(2, saetze[0].c);
    TEST_ASSERT_EQUAL_UINT32(1, saetze[0].d);
    TEST_ASSERT_EQUAL(LogTyp::flut_ende2, saetze[1].typ);
    TEST_ASSERT_EQUAL_UINT32(1, saetze[1].a);
    TEST_ASSERT_EQUAL_UINT32(2, saetze[1].b);
    TEST_ASSERT_EQUAL_UINT32(3, saetze[1].c);
    TEST_ASSERT_EQUAL_UINT32(12U | 0x100U, saetze[1].d);

    TEST_ASSERT_FALSE(flut_tick(z, ende + 2 * FLUT_NACHLAUF_MS, saetze)); /* nur einmal */
}

void test_abbruch(void)
{
    Zustand z;
    flut_starten(z, START_MS);
    flut_beenden(z.can.flut, START_MS + 500); /* f erneut */
    LogSatz saetze[FLUT_SAETZE];
    TEST_ASSERT_FALSE(flut_tick(z, START_MS + 500 + FLUT_NACHLAUF_MS - 1, saetze));
    TEST_ASSERT_TRUE(flut_tick(z, START_MS + 500 + FLUT_NACHLAUF_MS, saetze));
}

void test_diagnose(void)
{
    FlutStand      f;
    const uint32_t tec_20       = 20U << 8;
    const uint32_t tec_9_busoff = (9U << 8) | (1U << 21);
    flut_diagnose(f, tec_20); /* keine Flut: nichts */
    TEST_ASSERT_EQUAL_UINT8(0, f.tec_max);
    f.laeuft = true;
    flut_diagnose(f, tec_20);
    flut_diagnose(f, tec_9_busoff);
    TEST_ASSERT_EQUAL_UINT8(20, f.tec_max);
    TEST_ASSERT_TRUE(f.bus_off);
    flut_diagnose(f, 0);
    TEST_ASSERT_TRUE(f.bus_off); /* bleibt bis zum naechsten Start */
}

void test_sicht(void)
{
    Zustand z = zustand_mit_zaehlern();
    flut_starten(z, START_MS);
    z.kreuz.partner.alive_empfangen += 40;
    z.kreuz.partner.verpasst += 1;
    FlutSicht s = flut_sicht(z);
    TEST_ASSERT_TRUE(s.zaehlt_hier);
    TEST_ASSERT_EQUAL_UINT32(40, s.empfangen);
    TEST_ASSERT_EQUAL_UINT32(1, s.luecken);

    z.can.flut.laeuft    = false;
    z.can.flut.empfangen = 7;
    z.can.flut.luecken   = 8;
    s                    = flut_sicht(z);
    TEST_ASSERT_EQUAL_UINT32(7, s.empfangen);
    TEST_ASSERT_EQUAL_UINT32(8, s.luecken);
}

void test_sender_normal(void)
{
    Zustand z; /* Normal: den Empfang zaehlt der Partner */
    TEST_ASSERT_FALSE(flut_sicht(z).zaehlt_hier);
    flut_starten(z, START_MS);
    TEST_ASSERT_FALSE(z.can.flut.schleife);
    z.kreuz.partner.alive_empfangen = 600; /* Heartbeats des Partners -- gehoeren nicht zur Flut */
    flut_beenden(z.can.flut, START_MS + 100);
    LogSatz saetze[FLUT_SAETZE];
    TEST_ASSERT_TRUE(flut_tick(z, START_MS + 100 + FLUT_NACHLAUF_MS, saetze));
    TEST_ASSERT_EQUAL_UINT32(UINT32_MAX, saetze[0].b);
    TEST_ASSERT_EQUAL_UINT32(UINT32_MAX, saetze[0].c);
    TEST_ASSERT_EQUAL_UINT32(0, z.can.flut.empfangen);
    const FlutSicht s = flut_sicht(z);
    TEST_ASSERT_FALSE(s.zaehlt_hier);
    TEST_ASSERT_EQUAL_UINT32(0, s.empfangen);

    z.can.wechsel.modus = CanModus::schleife_extern; /* die letzte Flut lief in Normal */
    TEST_ASSERT_FALSE(flut_sicht(z).zaehlt_hier);
}

/* ---- Empfaenger ---------------------------------------------------------------------------- */

uint32_t t_ms = START_MS;

/* Ein Heartbeat des Partners, 2 ms nach dem letzten; liefert die Meldung. */
uint8_t hb(Zustand &z, uint8_t alive, bool flut, uint32_t laufzeit_s = 100)
{
    SigHeartbeat h;
    h.alive      = alive;
    h.laufzeit_s = laufzeit_s;
    h.flut       = flut;
    t_ms += 2;
    uint8_t meldung = 0xFF;
    flut_partner_heartbeat(z, h, t_ms, meldung);
    return meldung;
}

/* Der Partner lebt mit den Heartbeats 1 bis 5. */
Zustand partner_lebt()
{
    Zustand z;
    t_ms = START_MS;
    for (uint8_t a = 1; a <= 5; ++a) {
        TEST_ASSERT_EQUAL_UINT8(0, hb(z, a, false));
    }
    TEST_ASSERT_EQUAL(PartnerLage::lebt, z.kreuz.partner.lage);
    return z;
}

void test_partner_vollstaendig(void)
{
    Zustand        z  = partner_lebt();
    const uint32_t nr = z.aenderung_nr;
    TEST_ASSERT_EQUAL_UINT8(FLUT_MELDUNG_BEGINN, hb(z, 6, true));
    TEST_ASSERT_TRUE(z.can.flut_partner.laeuft);
    TEST_ASSERT_TRUE(z.can.flut_partner.ab_anfang);
    for (uint32_t a = 7; a <= 105; ++a) {
        TEST_ASSERT_EQUAL_UINT8(0, hb(z, static_cast<uint8_t>(a), true));
    }
    z.can.rx_ueberlauf += 2;
    z.lauf.tick_verfehlt += 1;
    TEST_ASSERT_EQUAL_UINT32(100, flut_partner_stand(z, t_ms).empfangen); /* live */
    TEST_ASSERT_EQUAL_UINT8(FLUT_MELDUNG_ENDE, hb(z, 106, false));
    const FlutPartner &e = z.can.flut_partner;
    TEST_ASSERT_FALSE(e.laeuft);
    TEST_ASSERT_EQUAL_UINT32(1, e.nr);
    TEST_ASSERT_EQUAL_UINT32(100, e.letzte.empfangen);
    TEST_ASSERT_EQUAL_UINT32(0, e.letzte.luecken);
    TEST_ASSERT_EQUAL_UINT32(2, e.letzte.rx_ueberlauf);
    TEST_ASSERT_EQUAL_UINT32(1, e.letzte.verfehlt);
    TEST_ASSERT_EQUAL_UINT32(200, e.letzte.dauer_ms); /* 100 Abstaende zu 2 ms */
    TEST_ASSERT_EQUAL(FlutEnde::vollstaendig, e.letzte.ende);
    TEST_ASSERT_TRUE(e.letzte.ab_anfang);
    TEST_ASSERT_EQUAL_UINT32(nr + 2, z.aenderung_nr);

    LogSatz        saetze[FLUT_PARTNER_SAETZE];
    const uint32_t n = flut_partner_saetze(z, FLUT_MELDUNG_ENDE, t_ms, saetze);
    TEST_ASSERT_EQUAL_UINT32(2, n);
    TEST_ASSERT_EQUAL(LogTyp::flut_partner1, saetze[0].typ);
    TEST_ASSERT_EQUAL_UINT32(100, saetze[0].a);
    TEST_ASSERT_EQUAL_UINT32(0, saetze[0].b);
    TEST_ASSERT_EQUAL_UINT32(2, saetze[0].c);
    TEST_ASSERT_EQUAL_UINT32(200, saetze[0].d);
    TEST_ASSERT_EQUAL(LogTyp::flut_partner2, saetze[1].typ);
    TEST_ASSERT_EQUAL_UINT32(1, saetze[1].b);
    TEST_ASSERT_EQUAL_UINT32(1, saetze[1].c);
    TEST_ASSERT_EQUAL_UINT32(0x100U | static_cast<uint32_t>(FlutEnde::vollstaendig), saetze[1].d);
    TEST_ASSERT_EQUAL_UINT8(0, hb(z, 107, false)); /* danach nichts mehr */
}

/* Gesendet 6 bis 105, also 100; verloren 6 (der erste) und 105 (der letzte). */
void test_partner_verloren(void)
{
    Zustand z = partner_lebt();
    TEST_ASSERT_EQUAL_UINT8(FLUT_MELDUNG_BEGINN, hb(z, 7, true));
    for (uint32_t a = 8; a <= 104; ++a) {
        hb(z, static_cast<uint8_t>(a), true);
    }
    TEST_ASSERT_EQUAL_UINT8(FLUT_MELDUNG_ENDE, hb(z, 106, false));
    const FlutBilanz &b = z.can.flut_partner.letzte;
    TEST_ASSERT_EQUAL_UINT32(98, b.empfangen);
    TEST_ASSERT_EQUAL_UINT32(2, b.luecken);
    TEST_ASSERT_EQUAL_UINT32(100, b.empfangen + b.luecken);
}

void test_partner_ohne_anfang(void)
{
    Zustand z; /* Partner unbekannt */
    t_ms = START_MS;
    TEST_ASSERT_EQUAL_UINT8(FLUT_MELDUNG_BEGINN, hb(z, 50, true));
    TEST_ASSERT_FALSE(z.can.flut_partner.ab_anfang);
    LogSatz saetze[FLUT_PARTNER_SAETZE];
    TEST_ASSERT_EQUAL_UINT32(1, flut_partner_saetze(z, FLUT_MELDUNG_BEGINN, t_ms, saetze));
    TEST_ASSERT_EQUAL(LogTyp::flut_partner_beginn, saetze[0].typ);
    TEST_ASSERT_EQUAL_UINT32(50, saetze[0].a);
    TEST_ASSERT_EQUAL_UINT32(0, saetze[0].b);
    hb(z, 51, true);
    TEST_ASSERT_EQUAL_UINT8(FLUT_MELDUNG_ENDE, hb(z, 52, false));
    TEST_ASSERT_EQUAL_UINT32(2, z.can.flut_partner.letzte.empfangen);
    TEST_ASSERT_FALSE(z.can.flut_partner.letzte.ab_anfang);
}

void test_partner_abbruch(void)
{
    Zustand z = partner_lebt();
    TEST_ASSERT_FALSE(flut_partner_abbrechen(z, FlutEnde::abwesend, t_ms)); /* keine Flut */
    hb(z, 6, true);
    hb(z, 7, true);
    const uint32_t nr = z.aenderung_nr;
    TEST_ASSERT_TRUE(flut_partner_abbrechen(z, FlutEnde::abwesend, t_ms + 500));
    TEST_ASSERT_EQUAL_UINT32(nr + 1, z.aenderung_nr);
    TEST_ASSERT_FALSE(z.can.flut_partner.laeuft);
    TEST_ASSERT_EQUAL(FlutEnde::abwesend, z.can.flut_partner.letzte.ende);
    TEST_ASSERT_EQUAL_UINT32(2, z.can.flut_partner.letzte.empfangen);
    TEST_ASSERT_FALSE(flut_partner_abbrechen(z, FlutEnde::abwesend, t_ms + 600));

    hb(z, 8, true); /* wieder da, mitten in der Flut */
    TEST_ASSERT_TRUE(flut_partner_abbrechen(z, FlutEnde::moduswechsel, t_ms));
    TEST_ASSERT_EQUAL(FlutEnde::moduswechsel, z.can.flut_partner.letzte.ende);
    TEST_ASSERT_EQUAL_UINT32(2, z.can.flut_partner.nr);
}

void test_partner_neustart(void)
{
    Zustand z = partner_lebt();
    hb(z, 6, true);
    hb(z, 7, true);
    hb(z, 8, true);
    /* Neustart mit Flag: Ende der alten, Beginn einer neuen Flut ohne Anfang */
    TEST_ASSERT_EQUAL_UINT8(FLUT_MELDUNG_ENDE | FLUT_MELDUNG_BEGINN, hb(z, 1, true, 0));
    const FlutPartner &e = z.can.flut_partner;
    TEST_ASSERT_EQUAL(FlutEnde::neustart, e.letzte.ende);
    TEST_ASSERT_EQUAL_UINT32(3, e.letzte.empfangen); /* ohne den Rahmen des Neustarts */
    TEST_ASSERT_TRUE(e.letzte.ab_anfang);
    TEST_ASSERT_TRUE(e.laeuft);
    TEST_ASSERT_FALSE(e.ab_anfang);
    TEST_ASSERT_EQUAL_UINT32(1, flut_partner_stand(z, t_ms).empfangen); /* er zaehlt zur neuen */

    LogSatz saetze[FLUT_PARTNER_SAETZE];
    TEST_ASSERT_EQUAL_UINT32(3, flut_partner_saetze(z, FLUT_MELDUNG_ENDE | FLUT_MELDUNG_BEGINN, t_ms, saetze));
    TEST_ASSERT_EQUAL(LogTyp::flut_partner1, saetze[0].typ);
    TEST_ASSERT_EQUAL_UINT32(3, saetze[0].a);
    TEST_ASSERT_EQUAL(LogTyp::flut_partner2, saetze[1].typ);
    TEST_ASSERT_EQUAL_UINT32(0x100U | static_cast<uint32_t>(FlutEnde::neustart), saetze[1].d);
    TEST_ASSERT_EQUAL(LogTyp::flut_partner_beginn, saetze[2].typ);

    /* noch ein Neustart, diesmal ohne Flag: nur das Ende */
    hb(z, 2, true, 5);
    TEST_ASSERT_EQUAL_UINT8(FLUT_MELDUNG_ENDE, hb(z, 1, false, 1));
    TEST_ASSERT_EQUAL(FlutEnde::neustart, z.can.flut_partner.letzte.ende);
    TEST_ASSERT_EQUAL_UINT32(2, z.can.flut_partner.letzte.empfangen);
    TEST_ASSERT_FALSE(z.can.flut_partner.laeuft);
}

void test_partner_schleife(void)
{
    Zustand z;
    z.can.wechsel.modus = CanModus::schleife_extern; /* eigene Flut-Heartbeats kommen zurueck */
    t_ms                = START_MS;
    flut_starten(z, t_ms);
    for (uint8_t a = 1; a <= 10; ++a) {
        TEST_ASSERT_EQUAL_UINT8(0, hb(z, a, true));
    }
    TEST_ASSERT_FALSE(z.can.flut_partner.laeuft);
    TEST_ASSERT_EQUAL_UINT32(10, z.kreuz.partner.alive_empfangen); /* kreuz_heartbeat zaehlt trotzdem */
    TEST_ASSERT_EQUAL_UINT32(10, flut_sicht(z).empfangen);
}

void test_beide_fluten(void)
{
    Zustand z = partner_lebt();
    flut_starten(z, t_ms); /* eigene Flut in Normal */
    TEST_ASSERT_EQUAL_UINT8(FLUT_MELDUNG_BEGINN, hb(z, 6, true));
    for (uint32_t a = 7; a <= 30; ++a) {
        hb(z, static_cast<uint8_t>(a), true);
    }
    TEST_ASSERT_EQUAL_UINT8(FLUT_MELDUNG_ENDE, hb(z, 31, false));
    TEST_ASSERT_EQUAL_UINT32(25, z.can.flut_partner.letzte.empfangen);
    TEST_ASSERT_TRUE(z.can.flut.laeuft); /* die eigene laeuft unberuehrt weiter */
    TEST_ASSERT_EQUAL_UINT32(0, z.can.flut.nr);
}

void test_namen(void)
{
    TEST_ASSERT_EQUAL_STRING("vollstaendig", flut_ende_name(FlutEnde::vollstaendig));
    TEST_ASSERT_EQUAL_STRING("moduswechsel", flut_ende_name(FlutEnde::moduswechsel));
    TEST_ASSERT_EQUAL_STRING("abgebrochen: Neustart des Partners", flut_ende_text(FlutEnde::neustart));
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_starten);
    RUN_TEST(test_offen);
    RUN_TEST(test_ende_und_bilanz);
    RUN_TEST(test_abbruch);
    RUN_TEST(test_diagnose);
    RUN_TEST(test_sicht);
    RUN_TEST(test_sender_normal);
    RUN_TEST(test_partner_vollstaendig);
    RUN_TEST(test_partner_verloren);
    RUN_TEST(test_partner_ohne_anfang);
    RUN_TEST(test_partner_abbruch);
    RUN_TEST(test_partner_neustart);
    RUN_TEST(test_partner_schleife);
    RUN_TEST(test_beide_fluten);
    RUN_TEST(test_namen);
    return UNITY_END();
}
