/* HTTP-API -- Schnittstelle: http_api.h. Nur Target. */
#include "http_api.h"

#include <Arduino.h>
#include <WebServer.h>
#include <WiFi.h>

#include <cinttypes>
#include <cstdio>

#include "../app/anwendung.h"
#include "../diag/pegelprobe.h"
#include "../konfig/knoten.h"
#include "../konfig/parameter.h"
#include "../log/log.h"
#include "json.h"
#include "sse.h"
#include "wlan.h"
#include "zustand_json.h"

#include "../konfig/bau.h"

#if CAN_AKTIV
#include "../hal/can_mcp2518fd.h"
#endif

/* src/dashboard.html, von PlatformIO als Rohbytes gelinkt (platformio.ini,
 * board_build.embed_files). Kein Nullbyte am Ende: Laenge = end - start. */
extern const char dashboard_html_start[] asm("_binary_src_dashboard_html_start");
extern const char dashboard_html_end[] asm("_binary_src_dashboard_html_end");

static WebServer server(80);
static bool      server_laeuft      = false;
static bool      je_abgefragt       = false;
static uint32_t  letzte_anfrage_ms  = 0;
static uint32_t  http_anfragen      = 0;
static uint32_t  http_max_us        = 0;  /* laengster server.handleClient() */
static bool      dashboard_gemeldet = false;

static char       json_daten[JSON_PUFFER_BYTE];
static JsonPuffer json = {json_daten, sizeof(json_daten), 0, false};
static Zustand    kopie; /* Snapshot fuer die laufende Anfrage */

const char *http_zustand_json(const Zustand &zustand)
{
    JsonQuellen q;
    q.zustand  = &zustand;
    q.jetzt_ms = millis();

    q.knoten.id              = KNOTEN_NR;
    q.knoten.rolle           = KNOTEN_ROLLE;
    q.knoten.stufe           = KNOTEN_STUFE;
    q.knoten.fd              = KNOTEN_FD;
    q.knoten.bau             = __DATE__ " " __TIME__;
    q.knoten.kennung         = bau_kennung();
    q.knoten.flash_gebaut_mb = KNOTEN_FLASH_GEBAUT_MB;

    const uint64_t mac = ESP.getEfuseMac();
    q.board.chip       = ESP.getChipModel();
    q.board.rev        = ESP.getChipRevision();
    q.board.kerne      = ESP.getChipCores();
    q.board.mhz        = ESP.getCpuFreqMHz();
    q.board.flash_mb   = ESP.getFlashChipSize() / BYTE_JE_MB;
    q.board.psram_mb   = ESP.getPsramSize() / static_cast<double>(BYTE_JE_MB);
    snprintf(q.board.mac, sizeof(q.board.mac), "%02X:%02X:%02X:%02X:%02X:%02X",
             static_cast<unsigned>(mac & 0xFFU), static_cast<unsigned>((mac >> 8) & 0xFFU),
             static_cast<unsigned>((mac >> 16) & 0xFFU), static_cast<unsigned>((mac >> 24) & 0xFFU),
             static_cast<unsigned>((mac >> 32) & 0xFFU), static_cast<unsigned>((mac >> 40) & 0xFFU));
    q.board.idf        = ESP.getSdkVersion();
    q.board.kern_major = ESP_ARDUINO_VERSION_MAJOR;
    q.board.kern_minor = ESP_ARDUINO_VERSION_MINOR;
    q.board.kern_patch = ESP_ARDUINO_VERSION_PATCH;

    wlan_info(q.wlan);

    q.heap.frei       = ESP.getFreeHeap();
    q.heap.min_frei   = ESP.getMinFreeHeap();
    q.heap.psram_frei = ESP.getFreePsram();

    q.netz.http_anfragen     = http_anfragen;
    q.netz.http_max_us       = http_max_us;
    q.netz.live_offen        = sse_offen();
    q.netz.befehle_verworfen = befehle_verworfen();

    q.stack_frei.anwendung = anwendung_stack_frei();
    q.stack_frei.diag      = pegel_stack_frei();
    q.stack_frei.http      = uxTaskGetStackHighWaterMark(nullptr);
#if CAN_AKTIV
    q.stack_frei.can_handler = can_hal_handler_stack_frei();
#endif

    return zustand_json(json, q) ? json.daten : nullptr;
}

uint32_t http_laengste_us()
{
    return http_max_us;
}

void http_diag_post(uint32_t jetzt_ms)
{
    static uint32_t letzte_ms = 0;
    if (jetzt_ms - letzte_ms < 1000U) {
        return;
    }
    letzte_ms = jetzt_ms;
    DiagPost post;
    post.heap_frei   = ESP.getFreeHeap();
    post.heap_min    = ESP.getMinFreeHeap();
    post.http_max_us = http_max_us;
    diag_post_senden(post);
}

static void anfrage_zaehlen()
{
    ++http_anfragen;
    letzte_anfrage_ms = millis();
    je_abgefragt      = true;
}

static void fehler_senden(int code, const char *text)
{
    json_beginnen(json);
    json_anhaengen(json, "{\"fehler\":");
    json_text(json, text);
    json_anhaengen(json, "}");
    server.sendHeader("Cache-Control", "no-store");
    server.send(code, "application/json", json.voll ? "{\"fehler\":\"?\"}" : json.daten);
}

static void zustand_senden()
{
    snapshot_lesen(kopie);
    const char *text = http_zustand_json(kopie);
    if (text == nullptr) {
        log_zeile("HTTP FEHLER: JSON-Puffer (%u Byte) zu klein fuer den Zustand\n",
                  static_cast<unsigned>(JSON_PUFFER_BYTE));
        fehler_senden(500, "JSON-Puffer zu klein");
        return;
    }
    server.sendHeader("Cache-Control", "no-store");
    server.send(200, "application/json", text);
}

/* Nur die erlaubte Methode wirkt, sonst 405 mit Allow -- ein im Browser
 * geoeffnetes /api/led schaltet so nicht versehentlich. */
static bool methode_pruefen(HTTPMethod erlaubt, const char *allow)
{
    anfrage_zaehlen();
    if (server.method() == erlaubt) {
        return true;
    }
    server.sendHeader("Allow", allow);
    fehler_senden(405, "Methode nicht erlaubt");
    return false;
}

/* 1 bis 5 Ziffern, sonst false. String::toInt() laese "abc" als 0. */
static bool zahl_lesen(const char *name, uint32_t &wert)
{
    if (!server.hasArg(name)) {
        return false;
    }
    const String text = server.arg(name);
    if (text.length() == 0 || text.length() > 5) {
        return false;
    }
    uint32_t zahl = 0;
    for (unsigned i = 0; i < text.length(); ++i) {
        const char z = text[i];
        if (z < '0' || z > '9') {
            return false;
        }
        zahl = zahl * 10 + static_cast<uint32_t>(z - '0');
    }
    wert = zahl;
    return true;
}

/* Befehl an die Anwendung, Quittung abwarten. false: die Antwort (503) ist schon
 * gesendet -- die Queue war voll oder die Anwendung hat nicht quittiert. */
static bool ausfuehren(BefehlTyp typ, uint32_t wert, uint32_t warten_ms, Ergebnis &ergebnis)
{
    switch (befehl_zustellen(typ, Quelle::web, wert, warten_ms, ergebnis)) {
    case Zustellung::quittiert:
        return true;
    case Zustellung::voll:
        log_zeile("HTTP FEHLER: Befehls-Queue voll\n");
        fehler_senden(503, "Befehls-Queue voll");
        return false;
    case Zustellung::keine_antwort:
        log_zeile("HTTP FEHLER: keine Quittung der Anwendung binnen %" PRIu32 " ms\n", warten_ms);
        fehler_senden(503, "Anwendung antwortet nicht");
        return false;
    }
    return false;
}

static void web_seite()
{
    anfrage_zaehlen();
    server.sendHeader("Cache-Control", "no-cache");
    server.send_P(200, "text/html; charset=utf-8", dashboard_html_start,
                  static_cast<size_t>(dashboard_html_end - dashboard_html_start));
}

static void web_zustand()
{
    if (methode_pruefen(HTTP_GET, "GET")) {
        zustand_senden();
    }
}

static void web_live()
{
    if (methode_pruefen(HTTP_GET, "GET")) {
        sse_anmelden(server.client());
    }
}

static void web_led()
{
    Ergebnis ergebnis = Ergebnis::ok;
    if (!methode_pruefen(HTTP_POST, "POST")
        || !ausfuehren(BefehlTyp::led_umschalten, 0, QUITTUNG_MS, ergebnis)) {
        return;
    }
    snapshot_lesen(kopie);
    log_zeile("LED %s (Dashboard)\n", kopie.led.soll ? "an" : "aus");
    zustand_senden();
}

static void web_blinken()
{
    Ergebnis ergebnis = Ergebnis::ok;
    if (!methode_pruefen(HTTP_POST, "POST")
        || !ausfuehren(BefehlTyp::blinken, BLINK_ANZAHL, QUITTUNG_MS, ergebnis)) {
        return;
    }
    if (ergebnis == Ergebnis::laeuft_schon) {
        fehler_senden(409, "Blinktest laeuft schon");
        return;
    }
    log_zeile("LED dreimal blinken (Dashboard)\n");
    zustand_senden();
}

static void web_hell()
{
    if (!methode_pruefen(HTTP_POST, "POST")) {
        return;
    }
    uint32_t prozent = 0;
    if (!zahl_lesen("prozent", prozent) || prozent > 100) {
        fehler_senden(400, "prozent: ganze Zahl von 0 bis 100");
        return;
    }
    Ergebnis ergebnis = Ergebnis::ok;
    if (!ausfuehren(BefehlTyp::hell, prozent, QUITTUNG_MS, ergebnis)) {
        return;
    }
    snapshot_lesen(kopie);
    log_zeile("Leuchtanteil %" PRIu32 " %%, Tastgrad HIGH %" PRIu32 "/%" PRIu32 " (Dashboard)\n",
              kopie.led.hell_prozent, tastgrad(kopie.led.hell_prozent), PWM_PERIODE);
    zustand_senden();
}

static void web_pwm()
{
    if (!methode_pruefen(HTTP_POST, "POST")) {
        return;
    }
    uint32_t hz = 0;
    if (!zahl_lesen("hz", hz) || !frequenz_erlaubt(hz)) {
        fehler_senden(400, "hz: nur eine der Stufen aus pwm.stufen");
        return;
    }
    Ergebnis ergebnis = Ergebnis::ok;
    if (!ausfuehren(BefehlTyp::frequenz, hz, QUITTUNG_MS, ergebnis)) {
        return;
    }
    snapshot_lesen(kopie);
    if (ergebnis == Ergebnis::treiber) {
        log_zeile("PWM D0 FEHLER: ledcChangeFrequency(%" PRIu32 " Hz) lieferte 0 -- bleibt bei %"
                  PRIu32 " Hz (Dashboard)\n",
                  hz, kopie.led.pwm_hz);
        fehler_senden(500, "ledcChangeFrequency lieferte 0");
        return;
    }
    log_zeile("PWM D0 %" PRIu32 " Hz (Dashboard)\n", kopie.led.pwm_hz);
    zustand_senden();
}

static void web_pegel()
{
    Ergebnis ergebnis = Ergebnis::ok;
    if (!methode_pruefen(HTTP_POST, "POST")
        || !ausfuehren(BefehlTyp::pegel_messen, 0, PEGEL_QUITTUNG_MS, ergebnis)) {
        return;
    }
    if (ergebnis == Ergebnis::laeuft_schon) {
        fehler_senden(409, "keine Pegelprobe waehrend des Blinktests");
        return;
    }
    if (ergebnis == Ergebnis::zeit) {
        fehler_senden(503, "Pegelprobe ohne Ergebnis");
        return;
    }
    zustand_senden();
}

#if CAN_FD
/* Formatwechsel Classic <-> FD (Stufe 3, docs/entwurf/stufe-3.md 7.3). Die Quittung kommt erst nach dem
 * Wechsel; Erfolg und Zeitlimit loggt die Anwendung selbst. */
static void web_can_format()
{
    if (!methode_pruefen(HTTP_POST, "POST")) {
        return;
    }
    uint32_t fd = 0;
    if (!zahl_lesen("fd", fd) || fd > 1) {
        fehler_senden(400, "fd: 0 (Classic) oder 1 (FD)");
        return;
    }
    Ergebnis ergebnis = Ergebnis::ok;
    if (!ausfuehren(BefehlTyp::can_format, fd, MODUS_QUITTUNG_MS, ergebnis)) {
        return;
    }
    switch (ergebnis) {
    case Ergebnis::laeuft_schon: fehler_senden(409, "Moduswechsel oder Flut laeuft"); return;
    case Ergebnis::nicht_bereit: fehler_senden(503, "CAN nicht bereit"); return;
    case Ergebnis::zeit:         fehler_senden(503, "Controller antwortet nicht"); return;
    default:                     break;
    }
    zustand_senden();
}
#endif

static void web_unbekannt()
{
    anfrage_zaehlen();
    if (server.uri().startsWith("/api/")) {
        fehler_senden(404, "unbekannte Route");
        return;
    }
    server.send(404, "text/plain; charset=utf-8",
                "nicht gefunden -- das Dashboard liegt unter /\n");
}

/* Nur die Routen; gestartet wird der Server erst, wenn ein Netz steht. */
void http_einrichten()
{
    server.on("/", HTTP_GET, web_seite);
    server.on("/api/zustand", HTTP_ANY, web_zustand);
    server.on("/api/live", HTTP_ANY, web_live);
    server.on("/api/led", HTTP_ANY, web_led);
    server.on("/api/blinken", HTTP_ANY, web_blinken);
    server.on("/api/hell", HTTP_ANY, web_hell);
    server.on("/api/pwm", HTTP_ANY, web_pwm);
    server.on("/api/pegel", HTTP_ANY, web_pegel);
#if CAN_FD
    server.on("/api/can_format", HTTP_ANY, web_can_format);
#endif
    server.onNotFound(web_unbekannt);
}

/* enableDelay(false): ohne Client ruft handleClient() sonst selbst delay(1) auf.
 * Abgeben muss task_http deshalb selbst (vTaskDelay in main.cpp). */
void http_server_starten()
{
    if (server_laeuft) {
        return;
    }
    server.enableDelay(false);
    server.begin();
    server_laeuft = true;
}

void http_bearbeiten()
{
    if (!server_laeuft) {
        return;
    }
    const uint32_t start_us = micros();
    server.handleClient();
    const uint32_t dauer_us = micros() - start_us;
    if (dauer_us > http_max_us) {
        http_max_us = dauer_us;
    }

    /* Die Pegelprobe laeuft selbsttaetig nur bei offenem Dashboard: Live-Verbindung
     * offen oder letzte Anfrage juenger als DASHBOARD_AKTIV_MS. */
    const bool offen =
        sse_offen() > 0 || (je_abgefragt && millis() - letzte_anfrage_ms < DASHBOARD_AKTIV_MS);
    if (offen != dashboard_gemeldet && befehl_melden(BefehlTyp::dashboard_offen, offen ? 1 : 0)) {
        dashboard_gemeldet = offen;
    }
}
