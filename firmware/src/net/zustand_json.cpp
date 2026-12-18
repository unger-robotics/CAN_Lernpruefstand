/* Gesamtzustand als JSON -- Schnittstelle: zustand_json.h. */
#include "zustand_json.h"

#include <cinttypes>
#include <cstdio>

static void knoten_schreiben(JsonPuffer &json, const KnotenInfo &k)
{
    json_anhaengen(json, "\"knoten\":{\"id\":%" PRIu32 ",\"rolle\":", k.id);
    json_text(json, k.rolle);
    json_anhaengen(json, ",\"stufe\":%" PRIu32 ",\"fd\":%s,\"bau\":", k.stufe, json_wahr(k.fd));
    json_text(json, k.bau);
    json_anhaengen(json, ",\"kennung\":");
    json_text(json, k.kennung);
    json_anhaengen(json, "},");
}

static void led_pwm_schreiben(JsonPuffer &json, const Zustand &z, uint32_t jetzt)
{
    json_anhaengen(json,
                   "\"led\":{\"soll\":%s,\"hell_prozent\":%" PRIu32 ",\"tastgrad_high\":%" PRIu32
                   ",\"periode\":%" PRIu32 ",\"quelle\":\"%s\",\"seit_ms\":%" PRIu32
                   ",\"blinkt\":%s},",
                   json_wahr(z.led.soll), z.led.hell_prozent, z.tastgrad_gelesen, PWM_PERIODE,
                   quelle_name(z.led.quelle), jetzt - z.led.seit_ms, json_wahr(blinkt(z.led)));

    json_anhaengen(json, "\"pwm\":{\"hz\":%" PRIu32 ",\"stufen\":[", z.led.pwm_hz);
    const char *trenner = "";
    for (const uint32_t stufe : PWM_STUFEN_HZ) {
        json_anhaengen(json, "%s%" PRIu32, trenner, stufe);
        trenner = ",";
    }
    json_anhaengen(json, "],\"bits\":%u,\"kanal\":%u,\"periode\":%" PRIu32 "},",
                   static_cast<unsigned>(PWM_BITS), static_cast<unsigned>(PWM_KANAL), PWM_PERIODE);
}

static void pegel_schreiben(JsonPuffer &json, const Pegelprobe &p, uint32_t jetzt)
{
    json_anhaengen(json,
                   "\"pegel\":{\"nr\":%" PRIu32 ",\"alter_ms\":%" PRIu32 ",\"gueltig\":%s,"
                   "\"led_soll\":%s,\"hz\":%" PRIu32 ",\"perioden\":%" PRIu32
                   ",\"fenster_us\":%" PRIu32 ",\"proben\":%" PRIu32 ",\"auf_an\":%" PRIu32
                   ",\"soll_prozent\":%" PRIu32 ",\"ist_prozent\":%.1f,\"luecke_max_us\":%" PRIu32
                   ",\"ok\":%s},",
                   p.nr, p.nr == 0 ? 0U : jetzt - p.t_ms, json_wahr(p.gueltig),
                   json_wahr(p.led_soll), p.hz, p.perioden, p.fenster_us, p.proben, p.auf_an,
                   p.soll_prozent, p.ist_prozent, p.luecke_max_us, json_wahr(p.ok));
}

static void taster_schreiben(JsonPuffer &json, const Zustand &z, uint32_t jetzt)
{
    const Taster &t = z.taster;
    json_anhaengen(json,
                   "\"taster\":{\"pad_high\":%s,\"gedrueckt\":%s,\"druck_ms\":%" PRIu32
                   ",\"betaetigungen\":%" PRIu32 ",\"rohflanken\":%" PRIu32
                   ",\"ereignis_nr\":%" PRIu32 ",\"ereignisse\":[",
                   json_wahr(z.pad_high), json_wahr(t.gedrueckt),
                   t.gedrueckt ? jetzt - t.gedrueckt_seit_ms : 0U, t.betaetigungen, z.rohflanken,
                   t.ereignis_nr);
    /* Aelteste zuerst. */
    const uint32_t anzahl = taster_ereignis_anzahl(t);
    for (uint32_t k = 0; k < anzahl; ++k) {
        const TasterEreignis &e = taster_ereignis(t, k);
        json_anhaengen(json,
                       "%s{\"nr\":%" PRIu32 ",\"alter_ms\":%" PRIu32 ",\"d\":%d,\"roh\":%" PRIu32
                       ",\"ms\":%" PRIu32 "}",
                       k == 0 ? "" : ",", e.nr, jetzt - e.t_ms, e.gedrueckt ? 1 : 0,
                       e.rohflanken, e.dauer_ms);
    }
    json_anhaengen(json, "]},\"pullup\":{\"gehalten\":%s},", json_wahr(z.pullup_gehalten));
}

static void board_wlan_schreiben(JsonPuffer &json, const BoardInfo &b, const WlanInfo &w)
{
    json_anhaengen(json, "\"board\":{\"chip\":");
    json_text(json, b.chip);
    json_anhaengen(json,
                   ",\"rev\":%d,\"kerne\":%d,\"mhz\":%" PRIu32 ",\"flash_mb\":%" PRIu32
                   ",\"psram_mb\":%.2f,\"mac\":\"%s\",\"idf\":",
                   b.rev, b.kerne, b.mhz, b.flash_mb, b.psram_mb, b.mac);
    json_text(json, b.idf);
    json_anhaengen(json, ",\"kern\":\"%d.%d.%d\"},", b.kern_major, b.kern_minor, b.kern_patch);

    char rssi[12] = "null";
    if (w.rssi_gueltig) {
        snprintf(rssi, sizeof(rssi), "%d", w.rssi);
    }
    json_anhaengen(json, "\"wlan\":{\"modus\":\"%s\",\"ssid\":", w.modus);
    json_text(json, w.ssid);
    json_anhaengen(json,
                   ",\"ip\":\"%s\",\"rssi\":%s,\"verbunden\":%s,\"host\":\"%s.local\","
                   "\"ap_offen\":%s,\"geraete\":%" PRIu32 ",\"modem_sleep\":%s},",
                   w.ip, rssi, json_wahr(w.verbunden), w.host, json_wahr(w.ap_offen), w.geraete,
                   json_wahr(w.modem_sleep));
}

static void tasks_schreiben(JsonPuffer &json, const Zustand &z, const JsonQuellen &q)
{
    const Laufzeit &l = z.lauf;
    json_anhaengen(json,
                   "\"heap\":{\"frei\":%" PRIu32 ",\"min_frei\":%" PRIu32
                   ",\"psram_frei\":%" PRIu32 "},",
                   q.heap.frei, q.heap.min_frei, q.heap.psram_frei);
    json_anhaengen(json,
                   "\"tasks\":{\"tick_max_us\":%" PRIu32 ",\"tick_max_us_1s\":%" PRIu32
                   ",\"tick_verfehlt\":%" PRIu32 ",\"anwendung_max_us\":%" PRIu32
                   ",\"anwendung_max_us_1s\":%" PRIu32 ",\"diag_max_us\":%" PRIu32
                   ",\"http_max_ms\":%.1f,\"log_verworfen\":%" PRIu32
                   ",\"befehle_verworfen\":%" PRIu32 ",\"pegel_verworfen\":%" PRIu32
                   ",\"pegel_zeitueberschreitung\":%" PRIu32 ",\"stack_frei\":{\"anwendung\":%"
                   PRIu32 ",\"diag\":%" PRIu32 ",\"http\":%" PRIu32 "}},",
                   l.tick_max_us, l.tick_max_us_1s, l.tick_verfehlt, l.anwendung_max_us,
                   l.anwendung_max_us_1s, l.diag_max_us, q.netz.http_max_us / 1000.0,
                   z.log_verworfen, q.netz.befehle_verworfen, z.pegel_verworfen,
                   z.pegel_zeitueberschreitung, q.stack_frei.anwendung, q.stack_frei.diag,
                   q.stack_frei.http);
    json_anhaengen(json, "\"http\":{\"anfragen\":%" PRIu32 ",\"live\":%" PRIu32 "},",
                   q.netz.http_anfragen, q.netz.live_offen);
}

/* Stufe 2 (docs/entwurf/stufe-2a.md, 8). Waehrend einer Flut zaehlen empfangen und
 * Luecken live gegen die Basis vom Start, danach gilt die Bilanz. Ausser der Schleife zaehlt
 * den Empfang der Partner: dort stehen null, und flut_partner traegt die Bilanz dieses Knotens
 * als Empfaenger (docs/entwurf/stufe-2b.md, 8). */
static void can_schreiben(JsonPuffer &json, const Zustand &z, const JsonQuellen &q)
{
    const CanBlock     &c  = z.can;
    const Fehlerzaehler fz = betrieb_trec(c.trec);
    json_anhaengen(json,
                   "\"can\":{\"aktiv\":%s,\"modus\":\"%s\",\"opmod\":%u,\"wechsel\":%s,\"schleife\":%s,"
                   "\"zustand\":\"%s\",\"bitrate\":%" PRIu32 ",\"bitrate_daten\":%" PRIu32 ",\"tec\":%u,\"rec\":%u,"
                   "\"bus_off\":%s,\"rx\":%" PRIu32 ",\"tx\":%" PRIu32 ",\"rx_ueberlauf\":%" PRIu32
                   ",\"ueberlauf_gesaettigt\":%s,\"tx_voll\":%" PRIu32 ",\"rx_stau\":%" PRIu32
                   ",\"rx_fremd\":%" PRIu32 ",\"fehler_treiber\":%" PRIu32 ",\"tx_puffer_max\":%" PRIu32
                   ",\"rx_puffer_max\":%" PRIu32 ",\"polls\":%" PRIu32 ",\"max_us\":%" PRIu32
                   ",\"max_us_1s\":%" PRIu32 ",\"modus_zeit\":%" PRIu32 ",\"handler_stack_frei\":%" PRIu32
                   ",\"fd_faehig\":%s,\"format\":\"%s\",\"format_wechsel\":%" PRIu32 ",\"rx_format\":%" PRIu32 ",",
                   json_wahr(c.aktiv), betrieb_modus_name(c.wechsel.modus), static_cast<unsigned>(c.opmod),
                   json_wahr(wechsel_laeuft(c.wechsel)), json_wahr(betrieb_schleife(c.wechsel.modus)),
                   betrieb_zustand_name(c.zustand), c.bitrate, c.wechsel.fd ? c.bitrate_daten : 0U,
                   static_cast<unsigned>(fz.tec),
                   static_cast<unsigned>(fz.rec), json_wahr(fz.bus_off), c.rx, c.tx, c.rx_ueberlauf,
                   json_wahr(c.rx_ueberlauf >= 255U), c.tx_voll, c.rx_stau, c.rx_fremd, c.fehler_treiber,
                   c.tx_puffer_max, c.rx_puffer_max, c.polls, c.max_us, c.max_us_1s,
                   c.wechsel.zeitueberschreitungen, q.stack_frei.can_handler, json_wahr(q.knoten.fd),
                   c.wechsel.fd ? "fd" : "classic", c.wechsel.format_wechsel, c.rx_format);
    const Mischbetrieb &m = c.misch;
    json_anhaengen(json,
                   "\"mischbetrieb\":{\"erkannt\":%s,\"anzahl\":%" PRIu32 ",\"hinweise\":%" PRIu32
                   ",\"seit_ms\":%" PRIu32 "},",
                   json_wahr(m.erkannt), m.anzahl, m.hinweise, m.erkannt ? q.jetzt_ms - m.seit_ms : 0U);

    const FlutStand &f             = c.flut;
    const FlutSicht  sicht         = flut_sicht(z);
    const uint32_t   vergangen     = q.jetzt_ms - f.start_ms;
    char             empfangen[12] = "null";
    char             luecken[12]   = "null";
    if (sicht.zaehlt_hier) {
        snprintf(empfangen, sizeof(empfangen), "%" PRIu32, sicht.empfangen);
        snprintf(luecken, sizeof(luecken), "%" PRIu32, sicht.luecken);
    }
    json_anhaengen(json,
                   "\"flut\":{\"laeuft\":%s,\"nachlauf\":%s,\"schleife\":%s,\"rest_ms\":%" PRIu32
                   ",\"gesendet\":%" PRIu32 ",\"empfangen\":%s,\"luecken\":%s,\"tx_voll\":%" PRIu32 ",\"nr\":%" PRIu32
                   "},",
                   json_wahr(f.laeuft), json_wahr(f.nachlauf), json_wahr(sicht.zaehlt_hier),
                   f.laeuft && vergangen < FLUT_DAUER_MS ? FLUT_DAUER_MS - vergangen : 0U, f.gesendet, empfangen,
                   luecken, f.tx_voll, f.nr);

    const FlutPartner &e = c.flut_partner;
    const FlutBilanz   b = flut_partner_stand(z, q.jetzt_ms);
    json_anhaengen(json,
                   "\"flut_partner\":{\"laeuft\":%s,\"empfangen\":%" PRIu32 ",\"luecken\":%" PRIu32
                   ",\"rx_ueberlauf\":%" PRIu32 ",\"verfehlt\":%" PRIu32 ",\"dauer_ms\":%" PRIu32 ",\"nr\":%" PRIu32
                   ",\"ende\":\"%s\",\"ab_anfang\":%s}},",
                   json_wahr(e.laeuft), b.empfangen, b.luecken, b.rx_ueberlauf, b.verfehlt, b.dauer_ms, e.nr,
                   flut_ende_name(b.ende), json_wahr(b.ab_anfang));
}

/* Die Kennung des Partners kommt vom Bus: 16 Byte ohne Nullbyte. Was kein ASCII ist, wird "?";
 * Steuerzeichen maskiert json_text. */
static void kennung_schreiben(JsonPuffer &json, const char kennung[SIG_KENNUNG_ZEICHEN])
{
    char text[SIG_KENNUNG_ZEICHEN + 1];
    for (unsigned i = 0; i < SIG_KENNUNG_ZEICHEN; ++i) {
        const unsigned char zeichen = static_cast<unsigned char>(kennung[i]);
        text[i]                     = zeichen == 0 || zeichen >= 0x7F ? '?' : static_cast<char>(zeichen);
    }
    text[SIG_KENNUNG_ZEICHEN] = '\0';
    json_text(json, text);
}

/* null bis zur ersten Diagnose (nur im Format FD, Stufe 3). */
static void partner_diagnose_schreiben(JsonPuffer &json, const Partner &p, uint32_t jetzt_ms)
{
    if (p.diagnosen == 0) {
        json_anhaengen(json, "\"diagnose\":null");
        return;
    }
    const SigDiagnose &d = p.diagnose;
    json_anhaengen(json,
                   "\"diagnose\":{\"alter_ms\":%" PRIu32 ",\"anzahl\":%" PRIu32 ",\"heap_frei\":%" PRIu32
                   ",\"heap_min\":%" PRIu32 ",\"tick_max_us\":%" PRIu32 ",\"http_max_us\":%" PRIu32
                   ",\"rtt_p50_us\":%u,\"rtt_p95_us\":%u,\"rtt_max_us\":%u,\"kennung\":",
                   jetzt_ms - p.diagnose_ms, p.diagnosen, d.heap_frei, d.heap_min, d.tick_max_us, d.http_max_us,
                   static_cast<unsigned>(d.rtt_p50_us), static_cast<unsigned>(d.rtt_p95_us),
                   static_cast<unsigned>(d.rtt_max_us));
    kennung_schreiben(json, d.kennung);
    json_anhaengen(json, "}");
}

static void partner_schreiben(JsonPuffer &json, const Zustand &z, const JsonQuellen &q)
{
    const Partner &p  = z.kreuz.partner;
    const uint32_t id = q.knoten.id == 1 ? 2U : q.knoten.id == 2 ? 1U : 0U;
    json_anhaengen(json,
                   "\"partner\":{\"id\":%" PRIu32 ",\"zustand\":\"%s\",\"lebt\":%s,\"alter_ms\":%" PRIu32
                   ",\"alive\":%u,\"alive_empfangen\":%" PRIu32 ",\"verpasst\":%" PRIu32 ",\"timeouts\":%" PRIu32
                   ",\"neustarts\":%" PRIu32 ",\"betriebsart\":%u,\"laufzeit_s\":%" PRIu32 ",\"fd\":%s,",
                   id, partner_lage_name(p.lage), json_wahr(p.lage == PartnerLage::lebt),
                   p.alive_empfangen == 0 ? 0U : q.jetzt_ms - p.letzter_hb_ms,
                   static_cast<unsigned>(p.heartbeat.alive), p.alive_empfangen, p.verpasst, p.timeouts,
                   p.neustarts, static_cast<unsigned>(p.heartbeat.zustand), p.heartbeat.laufzeit_s,
                   json_wahr(p.heartbeat.fd));
    json_anhaengen(json,
                   "\"taster\":{\"gedrueckt\":%s,\"betaetigungen\":%u},\"led\":{\"bekannt\":%s,\"soll\":%s,"
                   "\"hell_prozent\":%u,\"quelle\":\"%s\",\"blinkt\":%s},",
                   json_wahr(p.taster.gedrueckt), static_cast<unsigned>(p.taster.betaetigungen),
                   json_wahr(p.led_bekannt), json_wahr(p.led.soll), static_cast<unsigned>(p.led.hell_prozent),
                   quelle_name(static_cast<Quelle>(p.led.quelle)), json_wahr(p.led.blinkt));
    partner_diagnose_schreiben(json, p, q.jetzt_ms);
    json_anhaengen(json, "},");
}

static void latenz_schreiben(JsonPuffer &json, const Zustand &z)
{
    const Kreuz &k = z.kreuz;
    json_anhaengen(json,
                   "\"latenz\":{\"l1_letzte_us\":%" PRIu32 ",\"l1_direkt_us\":%" PRIu32 ",\"l1_max_us\":%" PRIu32
                   ",\"l1_p95_us\":%" PRIu32 ",\"l1_anzahl\":%" PRIu32 ",\"deadline_verfehlt\":%" PRIu32
                   ",\"quittung_fremd\":%" PRIu32 ",\"rtt_letzte_us\":%" PRIu32 ",\"rtt_p50_us\":%" PRIu32
                   ",\"rtt_p95_us\":%" PRIu32 ",\"rtt_max_us\":%" PRIu32 ",\"pings\":%" PRIu32 ",\"pongs\":%" PRIu32
                   ",\"pong_fremd\":%" PRIu32 "},",
                   k.l1_letzte_us, k.l1_direkt_us, k.l1_max_us, z.latenz.l1_p95_us, k.l1_anzahl,
                   k.deadline_verfehlt, k.quittung_fremd, k.rtt_letzte_us, z.latenz.rtt_p50_us,
                   z.latenz.rtt_p95_us, k.rtt_max_us, k.pings, k.pongs, k.pong_fremd);
}

static void konst_schreiben(JsonPuffer &json, const JsonQuellen &q)
{
    json_anhaengen(json,
                   "\"konst\":{\"ereignis_anzahl\":%u,\"flash_gebaut_mb\":%" PRIu32
                   ",\"toleranz_pp\":%.1f,\"entprell_ms\":%" PRIu32 ",\"partner_timeout_ms\":%" PRIu32
                   ",\"l1_deadline_us\":%" PRIu32 "}}",
                   static_cast<unsigned>(EREIGNIS_ANZAHL), q.knoten.flash_gebaut_mb, TOLERANZ_PP,
                   ENTPRELL_MS, PARTNER_TIMEOUT_MS, L1_DEADLINE_US);
}

bool zustand_json(JsonPuffer &json, const JsonQuellen &q)
{
    json_beginnen(json);
    if (q.zustand == nullptr) {
        json.voll = true;
        return false;
    }
    const Zustand &z     = *q.zustand;
    const uint32_t jetzt = q.jetzt_ms;

    json_anhaengen(json, "{\"v\":%" PRIu32 ",\"laufzeit_ms\":%" PRIu32 ",", JSON_SCHEMA, jetzt);
    knoten_schreiben(json, q.knoten);
    led_pwm_schreiben(json, z, jetzt);
    pegel_schreiben(json, z.pegel, jetzt);
    taster_schreiben(json, z, jetzt);
    board_wlan_schreiben(json, q.board, q.wlan);
    tasks_schreiben(json, z, q);
    can_schreiben(json, z, q);
    partner_schreiben(json, z, q);
    latenz_schreiben(json, z);
    konst_schreiben(json, q);
    return !json.voll;
}
