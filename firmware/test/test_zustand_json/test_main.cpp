/* T-L05 (Fortsetzung) -- Gesamtzustand als JSON v2 (net/zustand_json), auf dem Host.
 *
 * Normalfall: Kopf, Blocke und Schluss wortgleich, Klammern ausgeglichen, kein
 * Block `schleife` mehr, `tastgrad_high` ist der zurueckgelesene Wert.
 * Ungueinstigster Fall: jede Zahl zehnstellig, jede Zeichenkette so lang wie
 * moeglich, die SSID aus 32 Steuerzeichen -- er muss in JSON_PUFFER_BYTE passen,
 * sonst antwortete das Board mit 500.
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include <cstdio>
#include <cstring>

#include "../../src/net/zustand_json.h"

void setUp() {}
void tearDown() {}

namespace {

JsonQuellen quellen(const Zustand &z)
{
    JsonQuellen q;
    q.zustand  = &z;
    q.jetzt_ms = 60000;

    q.knoten.rolle           = "solo";
    q.knoten.stufe           = 1;
    q.knoten.bau             = "Sep 11 2026 12:00:00";
    q.knoten.kennung         = "04f3e51+09112000";
    q.knoten.flash_gebaut_mb = 8;

    q.board.chip     = "ESP32-S3";
    q.board.kerne    = 2;
    q.board.mhz      = 240;
    q.board.flash_mb = 16;
    q.board.psram_mb = 8.0;
    snprintf(q.board.mac, sizeof(q.board.mac), "%s", "E0:72:A1:D8:63:F8");
    q.board.idf        = "v4.4.7-dirty";
    q.board.kern_major = 2;
    q.board.kern_patch = 17;

    q.wlan.modus = "access_point";
    q.wlan.ssid  = "AMR-ESP32S3";
    snprintf(q.wlan.ip, sizeof(q.wlan.ip), "%s", "192.168.4.1");
    q.wlan.verbunden = true;
    q.wlan.host      = "amr-esp32s3";
    q.wlan.ap_offen  = true;
    q.wlan.geraete   = 1;

    q.heap.frei       = 300000;
    q.heap.min_frei   = 250000;
    q.heap.psram_frei = 8000000;

    q.netz.http_anfragen = 42;
    q.netz.http_max_us   = 12300;
    q.netz.live_offen    = 1;

    q.stack_frei.anwendung = 2000;
    q.stack_frei.diag      = 900;
    q.stack_frei.http      = 5000;
    return q;
}

/* Geschweifte und eckige Klammern ausserhalb von Zeichenketten gehen auf. */
bool klammern_ausgeglichen(const char *text)
{
    int  geschweift = 0;
    int  eckig      = 0;
    bool in_text    = false;
    for (const char *c = text; *c != '\0'; ++c) {
        if (in_text) {
            if (*c == '\\' && c[1] != '\0') {
                ++c;
            } else if (*c == '"') {
                in_text = false;
            }
            continue;
        }
        switch (*c) {
        case '"': in_text = true; break;
        case '{': ++geschweift; break;
        case '}': --geschweift; break;
        case '[': ++eckig; break;
        case ']': --eckig; break;
        default: break;
        }
        if (geschweift < 0 || eckig < 0) {
            return false;
        }
    }
    return geschweift == 0 && eckig == 0 && !in_text;
}

void test_normalfall(void)
{
    Zustand z;
    z.led.pwm_hz = 1000;
    led_setzen(z.led, false, Quelle::start, 0);
    z.tastgrad_gelesen = 256;
    z.rohflanken       = 1;
    taster_tick(z.taster, true, 100, 1);
    taster_tick(z.taster, true, 120, 1); /* entprellt gedrueckt bei 120 ms */

    char       daten[JSON_PUFFER_BYTE];
    JsonPuffer json = {daten, sizeof(daten), 0, false};
    TEST_ASSERT_TRUE(zustand_json(json, quellen(z)));
    TEST_ASSERT_TRUE(klammern_ausgeglichen(daten));

    const char *kopf = "{\"v\":2,\"laufzeit_ms\":60000,\"knoten\":{\"id\":0,\"rolle\":\"solo\","
                       "\"stufe\":1,\"fd\":false,\"bau\":\"Sep 11 2026 12:00:00\",\"kennung\":\"04f3e51+09112000\"},"
                       "\"led\":";
    TEST_ASSERT_EQUAL_INT(0, strncmp(daten, kopf, strlen(kopf)));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"tastgrad_high\":256,\"periode\":256,\"quelle\":\"start\""));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"druck_ms\":59880,\"betaetigungen\":1,\"rohflanken\":1,"));
    TEST_ASSERT_NOT_NULL(
        strstr(daten, "\"ereignisse\":[{\"nr\":1,\"alter_ms\":59880,\"d\":1,\"roh\":1,\"ms\":0}]"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"mac\":\"E0:72:A1:D8:63:F8\""));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"rssi\":null"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"http_max_ms\":12.3,"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"http\":{\"anfragen\":42,\"live\":1},"));
    TEST_ASSERT_NULL(strstr(daten, "\"schleife\":{")); /* der Block von v1; can.schleife ist ein Wahrheitswert */
    TEST_ASSERT_NULL(strstr(daten, "toleranz_pp\":5.0,\"ok"));

    /* solo: die Bloecke der Stufe 2 stehen da, CAN ist aus */
    TEST_ASSERT_NOT_NULL(
        strstr(daten, "\"http\":{\"anfragen\":42,\"live\":1},\"can\":{\"aktiv\":false,\"modus\":\"normal\","));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"partner\":{\"id\":0,\"zustand\":\"unbekannt\",\"lebt\":false,\"alter_ms\":0,"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"latenz\":{\"l1_letzte_us\":0,"));

    const char *ende = "\"konst\":{\"ereignis_anzahl\":16,\"flash_gebaut_mb\":8,"
                       "\"toleranz_pp\":5.0,\"entprell_ms\":20,\"partner_timeout_ms\":500,"
                       "\"l1_deadline_us\":10000}}";
    TEST_ASSERT_EQUAL_STRING(ende, daten + json.laenge - strlen(ende));
}

/* Knoten A in der Schleife: CAN, Partner und Latenz mit Werten (Stufe 2). */
void test_knoten(void)
{
    Zustand z;
    z.led.pwm_hz  = 1000;
    z.can.aktiv   = true;
    z.can.bitrate = 500000;
    wechsel_starten(z.can.wechsel, CanModus::schleife_extern);
    z.can.opmod   = OPMOD_SCHLEIFE_EXTERN;
    z.can.zustand = CanZustand::normal;
    z.can.rx      = 123;
    z.can.tx      = 123;

    SigHeartbeat hb;
    hb.alive      = 7;
    hb.laufzeit_s = 59;
    hb.zustand    = OPMOD_SCHLEIFE_EXTERN;
    kreuz_heartbeat(z.kreuz, hb, 59960);
    SigLedStatus status;
    status.soll         = true;
    status.hell_prozent = 50;
    status.quelle       = static_cast<uint8_t>(Quelle::can);
    kreuz_status(z.kreuz, status);
    kreuz_druck(z.kreuz, 1000);
    SigQuittung quittung;
    quittung.zaehler             = 1;
    quittung.echo_zeitstempel_us = 1000;
    quittung.intern_us           = 300;
    uint32_t rtt                 = 0;
    uint32_t l1                  = 0;
    TEST_ASSERT_TRUE(kreuz_quittung_empfangen(z.kreuz, quittung, 3000, rtt, l1));
    z.latenz.l1_p95_us = 1200;

    JsonQuellen q  = quellen(z);
    q.knoten.id    = 1;
    q.knoten.rolle = "A";
    q.knoten.stufe = 2;

    char       daten[JSON_PUFFER_BYTE];
    JsonPuffer json = {daten, sizeof(daten), 0, false};
    TEST_ASSERT_TRUE(zustand_json(json, q));
    TEST_ASSERT_TRUE(klammern_ausgeglichen(daten));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"can\":{\"aktiv\":true,\"modus\":\"schleife_extern\",\"opmod\":5,"
                                       "\"wechsel\":false,\"schleife\":true,\"zustand\":\"normal\",\"bitrate\":500000,"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"rx\":123,\"tx\":123,"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"bitrate_daten\":0,"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"fd_faehig\":false,\"format\":\"classic\",\"format_wechsel\":0,\"rx_format\":0,"
                                       "\"mischbetrieb\":{\"erkannt\":false,\"anzahl\":0,\"hinweise\":0,\"seit_ms\":0},"
                                       "\"flut\":{"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"partner\":{\"id\":2,\"zustand\":\"lebt\",\"lebt\":true,\"alter_ms\":40,"
                                       "\"alive\":7,"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"betriebsart\":5,\"laufzeit_s\":59,\"fd\":false,"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"led\":{\"bekannt\":true,\"soll\":true,\"hell_prozent\":50,"
                                       "\"quelle\":\"can\",\"blinkt\":false},\"diagnose\":null},"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"latenz\":{\"l1_letzte_us\":1150,\"l1_direkt_us\":0,\"l1_max_us\":1150,"
                                       "\"l1_p95_us\":1200,\"l1_anzahl\":1,"));
    /* in der Schleife zaehlt der Sender den Empfang selbst */
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"flut\":{\"laeuft\":false,\"nachlauf\":false,\"schleife\":true,\"rest_ms\":0,"
                                       "\"gesendet\":0,\"empfangen\":0,\"luecken\":0,\"tx_voll\":0,\"nr\":0},"
                                       "\"flut_partner\":{\"laeuft\":false,"));
}

/* Zwei Knoten (Stufe 2b): in Normal zaehlt den Empfang der Partner; dieser Knoten empfaengt
 * gerade eine Flut. */
void test_knoten_normal(void)
{
    Zustand z;
    z.can.aktiv   = true;
    z.can.bitrate = 500000;
    wechsel_starten(z.can.wechsel, CanModus::normal);
    flut_starten(z, 1000);
    z.can.flut.gesendet = 5;

    SigHeartbeat hb;
    uint8_t      meldung = 0;
    for (uint8_t a = 1; a <= 3; ++a) {
        hb.alive = a;
        hb.flut  = a > 1;
        flut_partner_heartbeat(z, hb, 1000 + a, meldung);
    }
    z.can.rx_ueberlauf = 4;

    JsonQuellen q  = quellen(z);
    q.jetzt_ms     = 1010;
    q.knoten.id    = 2;
    q.knoten.rolle = "B";
    q.knoten.stufe = 2;

    char       daten[JSON_PUFFER_BYTE];
    JsonPuffer json = {daten, sizeof(daten), 0, false};
    TEST_ASSERT_TRUE(zustand_json(json, q));
    TEST_ASSERT_TRUE(klammern_ausgeglichen(daten));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"flut\":{\"laeuft\":true,\"nachlauf\":false,\"schleife\":false,"
                                       "\"rest_ms\":59990,\"gesendet\":5,\"empfangen\":null,\"luecken\":null,"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"flut_partner\":{\"laeuft\":true,\"empfangen\":2,\"luecken\":0,"
                                       "\"rx_ueberlauf\":4,\"verfehlt\":0,\"dauer_ms\":8,\"nr\":0,"
                                       "\"ende\":\"vollstaendig\",\"ab_anfang\":true}},\"partner\":{"));
}

/* FD-faehiger Knoten im Format FD (Stufe 3): Datenbitrate nur im Format FD, sonst 0. */
void test_knoten_fd(void)
{
    Zustand z;
    z.can.aktiv         = true;
    z.can.bitrate       = 500000;
    z.can.bitrate_daten = 2000000;
    wechsel_starten(z.can.wechsel, CanModus::normal, true);
    z.can.wechsel.format_wechsel = 3;

    JsonQuellen q  = quellen(z);
    q.knoten.id    = 2;
    q.knoten.rolle = "B";
    q.knoten.stufe = 3;
    q.knoten.fd    = true;

    char       daten[JSON_PUFFER_BYTE];
    JsonPuffer json = {daten, sizeof(daten), 0, false};
    TEST_ASSERT_TRUE(zustand_json(json, q));
    TEST_ASSERT_TRUE(klammern_ausgeglichen(daten));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"bitrate\":500000,\"bitrate_daten\":2000000,"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"fd_faehig\":true,\"format\":\"fd\",\"format_wechsel\":3,"));

    wechsel_starten(z.can.wechsel, CanModus::normal, false);
    json = {daten, sizeof(daten), 0, false};
    TEST_ASSERT_TRUE(zustand_json(json, q));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"bitrate\":500000,\"bitrate_daten\":0,"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"fd_faehig\":true,\"format\":\"classic\","));

    /* Mischbetrieb seit 400 ms, Diagnose des Partners mit Sonderzeichen in der Kennung */
    wechsel_starten(z.can.wechsel, CanModus::normal, true);
    z.can.rx_format = 7;
    mischbetrieb_hinweis(z.can.misch, 59600);
    SigDiagnose d;
    d.heap_frei   = 245000;
    d.heap_min    = 231000;
    d.tick_max_us = 1234;
    d.http_max_us = 12300;
    d.rtt_p50_us  = 1900;
    d.rtt_p95_us  = 2100;
    d.rtt_max_us  = 65535;
    memcpy(d.kennung, "0\"f3e51+0916\x01\xff\0" "1", SIG_KENNUNG_ZEICHEN);
    kreuz_diagnose(z.kreuz, d, 59000);
    json = {daten, sizeof(daten), 0, false};
    TEST_ASSERT_TRUE(zustand_json(json, q));
    TEST_ASSERT_TRUE(klammern_ausgeglichen(daten));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"rx_format\":7,\"mischbetrieb\":{\"erkannt\":true,\"anzahl\":1,\"hinweise\":1,"
                                       "\"seit_ms\":400},"));
    TEST_ASSERT_NOT_NULL(strstr(daten, "\"diagnose\":{\"alter_ms\":1000,\"anzahl\":1,\"heap_frei\":245000,"
                                       "\"heap_min\":231000,\"tick_max_us\":1234,\"http_max_us\":12300,\"rtt_p50_us\":1900,"
                                       "\"rtt_p95_us\":2100,\"rtt_max_us\":65535,\"kennung\":\"0\\\"f3e51+0916\\u0001??1\"}},"));
}

void test_unguenstigster_fall(void)
{
    const uint32_t groesst = 0xFFFFFFFFU;

    Zustand z;
    z.led.quelle       = Quelle::blinken;
    z.led.hell_prozent = 100;
    z.led.pwm_hz       = groesst;
    z.tastgrad_gelesen = groesst;
    z.rohflanken       = groesst;

    Taster &t           = z.taster;
    t.gedrueckt         = true;
    t.betaetigungen     = groesst;
    t.ereignis_nr       = groesst;
    for (TasterEreignis &e : t.ereignisse) {
        e.nr         = groesst;
        e.rohflanken = groesst;
        e.dauer_ms   = groesst;
    }

    Pegelprobe &p   = z.pegel;
    p.nr            = groesst;
    p.hz            = groesst;
    p.perioden      = groesst;
    p.fenster_us    = groesst;
    p.proben        = groesst;
    p.auf_an        = groesst;
    p.soll_prozent  = groesst;
    p.ist_prozent   = 100.0;
    p.luecke_max_us = groesst;

    Laufzeit &l            = z.lauf;
    l.tick_max_us          = groesst;
    l.tick_max_us_1s       = groesst;
    l.tick_verfehlt        = groesst;
    l.anwendung_max_us     = groesst;
    l.anwendung_max_us_1s  = groesst;
    l.diag_max_us          = groesst;
    z.log_verworfen             = groesst;
    z.pegel_verworfen           = groesst;
    z.pegel_zeitueberschreitung = groesst;

    /* Stufe 2: laengste Namen (schleife_extern, eingeschraenkt, abwesend, blinktest),
     * jede Zahl zehnstellig. Die Flut steht, damit ihre Bilanz statt der kurzen
     * Restzeit zaehlt. */
    CanBlock &c                     = z.can;
    c.aktiv                         = true;
    c.fehler_treiber                = groesst;
    c.bitrate                       = groesst;
    c.wechsel.modus                 = CanModus::schleife_extern;
    c.wechsel.phase                 = WechselPhase::ziel_warten;
    c.wechsel.zeitueberschreitungen = groesst;
    c.zustand                       = CanZustand::eingeschraenkt;
    c.opmod                         = 255;
    c.trec                          = groesst;
    c.rx = c.tx = c.tx_voll = c.rx_stau = c.rx_fremd = c.rx_ueberlauf = groesst;
    c.tx_puffer_max = c.rx_puffer_max = c.polls = c.max_us = c.max_us_1s = groesst;
    FlutStand &f = c.flut;
    f.gesendet = f.empfangen = f.luecken = f.tx_voll = f.nr = groesst;
    f.schleife = true; /* Zahlen statt null */
    FlutPartner &fp     = c.flut_partner;
    fp.nr               = groesst;
    fp.letzte.empfangen = fp.letzte.luecken = fp.letzte.rx_ueberlauf = fp.letzte.verfehlt = groesst;
    fp.letzte.dauer_ms  = groesst;
    fp.letzte.ende      = FlutEnde::vollstaendig;

    Kreuz   &k              = z.kreuz;
    Partner &pa             = k.partner;
    pa.lage                 = PartnerLage::abwesend;
    pa.letzter_hb_ms        = 1; /* Alter bei jetzt_ms = groesst: zehnstellig */
    pa.alive_empfangen = pa.verpasst = pa.timeouts = pa.neustarts = groesst;
    pa.heartbeat.alive      = 255;
    pa.heartbeat.zustand    = 255;
    pa.heartbeat.laufzeit_s = groesst;
    pa.taster.betaetigungen = 65535;
    pa.led.hell_prozent     = 255;
    pa.led.quelle           = static_cast<uint8_t>(Quelle::blinken);
    k.l1_letzte_us = k.l1_direkt_us = k.l1_max_us = k.l1_anzahl = k.deadline_verfehlt = groesst;
    k.quittung_fremd = k.rtt_letzte_us = k.rtt_max_us = k.pings = k.pongs = k.pong_fremd = groesst;
    /* Stufe 3: Format, Mischbetrieb und die Diagnose des Partners, die Kennungen nur aus Steuerzeichen */
    c.bitrate_daten = c.rx_format = c.wechsel.format_wechsel = groesst;
    c.wechsel.fd    = true;
    c.misch.erkannt = true;
    c.misch.anzahl = c.misch.hinweise = groesst;
    c.misch.seit_ms = 1;
    pa.diagnosen    = groesst;
    pa.diagnose_ms  = 1;
    pa.diagnose.heap_frei = pa.diagnose.heap_min = pa.diagnose.tick_max_us = pa.diagnose.http_max_us = groesst;
    pa.diagnose.rtt_p50_us = pa.diagnose.rtt_p95_us = pa.diagnose.rtt_max_us = 65535;
    memset(pa.diagnose.kennung, 0x01, SIG_KENNUNG_ZEICHEN);
    z.latenz.l1_p95_us = z.latenz.rtt_p50_us = z.latenz.rtt_p95_us = groesst;

    JsonQuellen q = quellen(z);
    q.jetzt_ms    = groesst;
    q.knoten.id    = 2;
    q.knoten.rolle = "solo";
    q.knoten.stufe = 3;
    q.knoten.flash_gebaut_mb = groesst;
    q.knoten.fd              = true;
    char kennung[SIG_KENNUNG_ZEICHEN + 1];
    memset(kennung, 0x01, SIG_KENNUNG_ZEICHEN);
    kennung[SIG_KENNUNG_ZEICHEN] = '\0';
    q.knoten.kennung             = kennung;
    q.board.chip       = "ESP32-S3-PICO-1-N8R8";
    q.board.rev        = 255;
    q.board.mhz        = groesst;
    q.board.flash_mb   = groesst;
    q.board.psram_mb   = 999.99;
    q.board.idf        = "v4.4.7-dirty-0123456789abcdef";
    q.board.kern_major = 255;
    q.board.kern_minor = 255;
    q.board.kern_patch = 255;

    char ssid[33];
    memset(ssid, 0x01, 32);
    ssid[32]            = '\0';
    q.wlan.ssid         = ssid;
    snprintf(q.wlan.ip, sizeof(q.wlan.ip), "%s", "255.255.255.255");
    q.wlan.rssi_gueltig = true;
    q.wlan.rssi         = -2147483647 - 1;
    q.wlan.host         = "amr-knoten-a";
    q.wlan.geraete      = groesst;
    q.heap.frei         = groesst;
    q.heap.min_frei     = groesst;
    q.heap.psram_frei   = groesst;
    q.netz.http_anfragen     = groesst;
    q.netz.http_max_us       = groesst;
    q.netz.live_offen        = groesst;
    q.netz.befehle_verworfen = groesst;
    q.stack_frei.anwendung   = groesst;
    q.stack_frei.diag        = groesst;
    q.stack_frei.http        = groesst;
    q.stack_frei.can_handler = groesst;

    /* Erst in einem doppelt so grossen Puffer messen, was noetig ist ... */
    char       gross[2 * JSON_PUFFER_BYTE];
    JsonPuffer messung = {gross, sizeof(gross), 0, false};
    TEST_ASSERT_TRUE(zustand_json(messung, q));
    TEST_ASSERT_TRUE(klammern_ausgeglichen(gross));
    char meldung[96];
    snprintf(meldung, sizeof(meldung), "unguenstigster Fall: %zu Byte, Puffer %zu Byte",
             messung.laenge, JSON_PUFFER_BYTE);
    TEST_MESSAGE(meldung);
    TEST_ASSERT_LESS_THAN_UINT32(static_cast<uint32_t>(JSON_PUFFER_BYTE),
                                 static_cast<uint32_t>(messung.laenge)); /* plus Nullbyte */

    /* ... dann im echten Puffer: gleiche Bytes. */
    char       daten[JSON_PUFFER_BYTE];
    JsonPuffer json = {daten, sizeof(daten), 0, false};
    TEST_ASSERT_TRUE(zustand_json(json, q));
    TEST_ASSERT_EQUAL_STRING(gross, daten);
}

void test_ohne_zustand(void)
{
    char       daten[64];
    JsonPuffer json = {daten, sizeof(daten), 0, false};
    JsonQuellen q;
    TEST_ASSERT_FALSE(zustand_json(json, q));
    TEST_ASSERT_TRUE(json.voll);
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_normalfall);
    RUN_TEST(test_knoten);
    RUN_TEST(test_knoten_normal);
    RUN_TEST(test_knoten_fd);
    RUN_TEST(test_unguenstigster_fall);
    RUN_TEST(test_ohne_zustand);
    return UNITY_END();
}
