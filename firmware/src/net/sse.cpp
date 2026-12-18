/* Live-Push -- Schnittstelle: sse.h. Nur Target. */
#include "sse.h"

#include <Arduino.h>
#include <lwip/sockets.h>

#include <cinttypes>
#include <cstdio>

#include "../app/zustand.h"
#include "../konfig/parameter.h"
#include "../log/log.h"
#include "http_api.h"

static WiFiClient clients[LIVE_ANZAHL];
static uint32_t   offen       = 0;
static uint32_t   gesendet_ms = 0;
static uint32_t   gesendet_nr = 0;  /* aenderung_nr im zuletzt gesendeten Zustand */
static char       puffer[JSON_PUFFER_BYTE + 16];  /* "data: " + JSON + Leerzeile */
static Zustand    kopie;

static bool senden(WiFiClient &client, const char *daten, size_t laenge)
{
    const ssize_t n = lwip_send(client.fd(), daten, laenge, MSG_DONTWAIT);
    return n == static_cast<ssize_t>(laenge);
}

/* Legt den aktuellen Zustand als ein SSE-Ereignis in puffer; Laenge, 0 bei Fehler. */
static size_t ereignis()
{
    snapshot_lesen(kopie);
    const char *text = http_zustand_json(kopie);
    if (text == nullptr) {
        return 0;
    }
    const int n = snprintf(puffer, sizeof(puffer), "data: %s\n\n", text);
    return n > 0 && static_cast<size_t>(n) < sizeof(puffer) ? static_cast<size_t>(n) : 0;
}

/* Der Handler schreibt Kopf und ersten Zustand selbst und behaelt eine Kopie des
 * Clients. WebServer gibt seine Kopie danach nur frei, statt den Socket zu
 * schliessen; er bleibt offen, solange clients[] ihn haelt. */
void sse_anmelden(WiFiClient client)
{
    client.setNoDelay(true); /* sonst haelt Nagle kleine Ereignisse zurueck */

    static const char kopf[] = "HTTP/1.1 200 OK\r\n"
                               "Content-Type: text/event-stream\r\n"
                               "Cache-Control: no-store\r\n"
                               "Connection: keep-alive\r\n\r\n"
                               "retry: 1000\n\n";
    const size_t laenge = ereignis();
    if (laenge == 0 || !senden(client, kopf, sizeof(kopf) - 1) || !senden(client, puffer, laenge)) {
        client.stop();
        return;
    }

    /* Freien Platz nehmen; sind alle belegt, weicht der erste. */
    size_t platz = 0;
    for (size_t i = 0; i < LIVE_ANZAHL; ++i) {
        if (!clients[i].connected()) {
            platz = i;
            break;
        }
    }
    clients[platz].stop();
    clients[platz] = client;

    offen = 0;
    for (WiFiClient &c : clients) {
        offen += c.connected() ? 1 : 0;
    }
    log_zeile("HTTP Live-Verbindung von %s, jetzt %" PRIu32 " offen\n",
              client.remoteIP().toString().c_str(), offen);
}

void sse_bearbeiten(uint32_t jetzt_ms)
{
    const uint32_t nr = snapshot_aenderung_nr();
    if (offen == 0) {
        gesendet_nr = nr;
        return;
    }
    const uint32_t seit    = jetzt_ms - gesendet_ms;
    const bool     faellig = nr != gesendet_nr;
    if (seit < LIVE_TAKT_MS && !(faellig && seit >= LIVE_ABSTAND_MS)) {
        return;
    }
    gesendet_ms         = jetzt_ms;
    const size_t laenge = ereignis();
    gesendet_nr         = kopie.aenderung_nr;
    if (laenge == 0) {
        return;
    }
    uint32_t noch_offen = 0;
    for (WiFiClient &c : clients) {
        if (!c.connected()) {
            continue;
        }
        if (!senden(c, puffer, laenge)) {
            c.stop();
            log_zeile("HTTP Live-Verbindung getrennt\n");
            continue;
        }
        ++noch_offen;
    }
    offen = noch_offen;
}

uint32_t sse_offen()
{
    return offen;
}
