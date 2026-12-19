/* WLAN -- Schnittstelle: wlan.h. Nur Target. */
#include "wlan.h"

#include <Arduino.h>
#include <ESPmDNS.h>
#include <WiFi.h>

#include <cinttypes>
#include <cstdio>

#include "../konfig/knoten.h"
#include "../konfig/parameter.h"
#include "../log/log.h"
#include "http_api.h"

/* src/zugang.h, gitignoriert, Vorlage konfig/zugang_vorlage.h. Der Pfad nennt
 * die Ebene ausdruecklich: "zugang.h" allein suchte __has_include in src/net/ und
 * in den Include-Pfaden -- ein Fehlschlag baute frueher still den offenen Access
 * Point, heute ein Board ohne WLAN. */
#if __has_include("../zugang.h")
#include "../zugang.h"
#endif

#ifdef AP_PASSWORT
static_assert(sizeof(AP_PASSWORT) - 1 >= 8 && sizeof(AP_PASSWORT) - 1 <= 63,
              "AP_PASSWORT: WPA2 verlangt 8 bis 63 Zeichen");

/* Der Platzhalter der Vorlage ist oeffentlich (Repository) -- damit waere der
 * Access Point so gut wie offen. */
static constexpr bool gleich(const char *a, const char *b)
{
    return *a == *b && (*a == '\0' || gleich(a + 1, b + 1));
}
static_assert(!gleich(AP_PASSWORT, "mindestens-acht-zeichen"),
              "AP_PASSWORT: Platzhalter aus der Vorlage ersetzen (src/zugang.h)");
#endif

/* Einen Access Point gibt es nur mit AP_PASSWORT (WPA2) oder, fuer einen
 * abgeschirmten Laboraufbau, ausdruecklich offen mit AP_OFFEN_ERLAUBT. Ohne
 * beides bleibt das WLAN aus bzw. versucht nur das Heimnetz (seit 2026-12-19;
 * vorher oeffnete das Board ohne src/zugang.h einen offenen Access Point). */
#if defined(AP_PASSWORT) || defined(AP_OFFEN_ERLAUBT)
#define AP_MOEGLICH 1
#else
#define AP_MOEGLICH 0
#endif

enum class Netz : uint8_t { verbinde, heimnetz, access_point, aus };

static Netz     netz               = Netz::verbinde;
static uint32_t netz_seit_ms       = 0;
static bool     heimnetz_verbunden = false;
[[maybe_unused]] static bool netz_steht = false;  /* mDNS und Webserver gestartet; ohne Netz unbenutzt */
static uint8_t  ap_geraete         = 0;
static uint32_t ap_geprueft_ms     = 0;

static const char *wlan_ssid()
{
#ifdef WLAN_SSID
    return WLAN_SSID;
#else
    return "";
#endif
}

static bool ap_offen()
{
#if defined(AP_PASSWORT) || !AP_MOEGLICH
    return false;
#else
    return true;
#endif
}

static const char *netz_name()
{
    switch (netz) {
    case Netz::verbinde:     return "verbinde";
    case Netz::heimnetz:     return "heimnetz";
    case Netz::access_point: return "access_point";
    case Netz::aus:          return "aus";
    }
    return "?";
}

/* Die Adresse kommt immer vom Kern, nie als Literal -- auch 192.168.4.1 ist nur
 * die Vorgabe des Access Points im Kern. */
static String netz_ip()
{
    if (netz == Netz::aus) {
        return String("-");
    }
    return netz == Netz::access_point ? WiFi.softAPIP().toString()
                                      : WiFi.localIP().toString();
}

#if defined(WLAN_SSID) || AP_MOEGLICH
/* Einmal, sobald ein Netz steht: mDNS, dann der Webserver. */
static void netz_bereit()
{
    if (netz_steht) {
        return;
    }
    if (MDNS.begin(HOSTNAME)) {
        MDNS.addService("http", "tcp", 80);
    } else {
        log_zeile("mDNS FEHLER: MDNS.begin() -- Dashboard nur ueber die IP erreichbar\n");
    }
    http_server_starten();
    netz_steht = true;
}
#endif

#if AP_MOEGLICH
static void ap_starten(uint32_t jetzt_ms)
{
    WiFi.mode(WIFI_AP);
#ifdef AP_PASSWORT
    const bool gestartet = WiFi.softAP(AP_SSID, AP_PASSWORT);
#else
    const bool gestartet = WiFi.softAP(AP_SSID);
#endif
    netz         = Netz::access_point;
    netz_seit_ms = jetzt_ms;
    if (!gestartet) {
        log_zeile("WLAN FEHLER: softAP(\"%s\") schlug fehl\n", AP_SSID);
        return;
    }
    netz_bereit();
    const String ip = netz_ip();
    log_zeile("WLAN Access Point \"%s\" %s, IP %s -- http://%s/\n", AP_SSID,
              ap_offen() ? "OFFEN (AP_OFFEN_ERLAUBT)" : "WPA2", ip.c_str(), ip.c_str());
}
#endif

#if !defined(WLAN_SSID) && !AP_MOEGLICH
static void wlan_aus(uint32_t jetzt_ms)
{
    WiFi.mode(WIFI_OFF);
    netz         = Netz::aus;
    netz_seit_ms = jetzt_ms;
    log_zeile("WLAN AUS: weder WLAN_SSID noch AP_PASSWORT -- Dashboard nicht erreichbar, "
              "Bedienung seriell (make zugang)\n");
}
#endif

#ifdef WLAN_SSID
static const char *wlan_status_text(int status)
{
    switch (status) {
    case WL_IDLE_STATUS:     return "wartet";
    case WL_NO_SSID_AVAIL:   return "SSID nicht gefunden";
    case WL_CONNECTED:       return "verbunden";
    case WL_CONNECT_FAILED:  return "Verbindung fehlgeschlagen";
    case WL_CONNECTION_LOST: return "Verbindung verloren";
    case WL_DISCONNECTED:    return "getrennt";
    default:                 return "unbekannt";
    }
}
#endif

/* Nicht blockierend: begin() stoesst die Verbindung nur an, wlan_bearbeiten()
 * wartet darauf. persistent(false) vor dem ersten mode(), sonst schreibt der
 * Kern die Zugangsdaten ins NVS; setHostname() vor mode(), dort uebernimmt er den
 * Namen; setSleep(false) erst nach mode(WIFI_STA). */
void wlan_starten(uint32_t jetzt_ms)
{
    WiFi.persistent(false);
    WiFi.setHostname(HOSTNAME);
    netz_seit_ms = jetzt_ms;
#ifdef WLAN_SSID
    WiFi.mode(WIFI_STA);
    WiFi.setSleep(false);  /* Modem-Sleep aus: kuerzere Antwortzeiten, mehr Strom */
    WiFi.setAutoReconnect(true);
#ifdef WLAN_PASSWORT
    WiFi.begin(WLAN_SSID, WLAN_PASSWORT);
#else
    WiFi.begin(WLAN_SSID);
#endif
    netz = Netz::verbinde;
#elif AP_MOEGLICH
    ap_starten(jetzt_ms);
#else
    wlan_aus(jetzt_ms);
#endif
}

/* Heimnetz: nach WLAN_TIMEOUT_MS ohne Verbindung einmalig Access Point, wenn
 * einer erlaubt ist; sonst neuer Versuch im selben Takt. Steht das Heimnetz
 * einmal, bleibt es dabei -- Verlust und Wiederkehr werden nur gemeldet. */
void wlan_bearbeiten(uint32_t jetzt_ms)
{
#ifdef WLAN_SSID
    if (netz == Netz::verbinde) {
        const int status = WiFi.status();
        if (status == WL_CONNECTED) {
            netz               = Netz::heimnetz;
            heimnetz_verbunden = true;
            netz_bereit();
            log_zeile("WLAN verbunden mit \"%s\" nach %.1f s, IP %s -- http://%s.local/\n",
                      WLAN_SSID, (jetzt_ms - netz_seit_ms) / 1000.0, netz_ip().c_str(), HOSTNAME);
            netz_seit_ms = jetzt_ms;
        } else if (jetzt_ms - netz_seit_ms >= WLAN_TIMEOUT_MS) {
#if AP_MOEGLICH
            log_zeile("WLAN \"%s\" nach %" PRIu32 " s nicht erreicht (Status %d, %s) -- "
                      "oeffne Access Point\n",
                      WLAN_SSID, WLAN_TIMEOUT_MS / 1000, status, wlan_status_text(status));
            WiFi.disconnect(true);
            ap_starten(jetzt_ms);
#else
            static bool gemeldet = false;
            if (!gemeldet) {
                log_zeile("WLAN \"%s\" nach %" PRIu32 " s nicht erreicht (Status %d, %s) -- "
                          "kein Access Point ohne AP_PASSWORT, versucht weiter\n",
                          WLAN_SSID, WLAN_TIMEOUT_MS / 1000, status, wlan_status_text(status));
                gemeldet = true;
            }
            WiFi.disconnect(false);
#ifdef WLAN_PASSWORT
            WiFi.begin(WLAN_SSID, WLAN_PASSWORT);
#else
            WiFi.begin(WLAN_SSID);
#endif
            netz_seit_ms = jetzt_ms;
#endif
        }
        return;
    }
    if (netz == Netz::heimnetz) {
        const int  status    = WiFi.status();
        const bool verbunden = status == WL_CONNECTED;
        if (verbunden != heimnetz_verbunden) {
            heimnetz_verbunden = verbunden;
            if (verbunden) {
                log_zeile("WLAN wieder verbunden, IP %s\n", netz_ip().c_str());
            } else {
                log_zeile("WLAN Verbindung verloren (Status %d, %s) -- verbindet neu\n", status,
                          wlan_status_text(status));
            }
        }
        return;
    }
#endif
    if (netz == Netz::access_point && jetzt_ms - ap_geprueft_ms >= 1000) {
        ap_geprueft_ms        = jetzt_ms;
        const uint8_t geraete = WiFi.softAPgetStationNum();
        if (geraete != ap_geraete) {
            ap_geraete = geraete;
            log_zeile("WLAN Access Point: %u Geraet(e) verbunden\n", static_cast<unsigned>(geraete));
        }
    }
}

void wlan_ausgeben()
{
    if (netz == Netz::aus) {
        Serial.printf("WLAN       aus -- weder WLAN_SSID noch AP_PASSWORT in src/zugang.h\n");
        return;
    }
    if (netz == Netz::access_point) {
        const String ip = netz_ip();
        Serial.printf("WLAN       Access Point \"%s\" %s, IP %s, %u Geraet(e) -- http://%s/\n",
                      AP_SSID, ap_offen() ? "OFFEN" : "WPA2", ip.c_str(),
                      static_cast<unsigned>(WiFi.softAPgetStationNum()), ip.c_str());
        return;
    }
#ifdef WLAN_SSID
    if (netz == Netz::verbinde) {
#if AP_MOEGLICH
        Serial.printf("WLAN       verbinde mit \"%s\" seit %.1f s, Access Point nach %" PRIu32
                      " s\n",
                      WLAN_SSID, (millis() - netz_seit_ms) / 1000.0, WLAN_TIMEOUT_MS / 1000);
#else
        Serial.printf("WLAN       verbinde mit \"%s\" seit %.1f s, ohne Access Point\n",
                      WLAN_SSID, (millis() - netz_seit_ms) / 1000.0);
#endif
        return;
    }
    if (WiFi.status() != WL_CONNECTED) {
        Serial.printf("WLAN       Heimnetz \"%s\" getrennt -- verbindet neu\n", WLAN_SSID);
        return;
    }
    Serial.printf("WLAN       Heimnetz \"%s\", IP %s, RSSI %d dBm -- http://%s.local/\n",
                  WLAN_SSID, netz_ip().c_str(), WiFi.RSSI(), HOSTNAME);
#endif
}

void wlan_info(WlanInfo &info)
{
    const bool heimnetz = netz == Netz::heimnetz;
    info.modus          = netz_name();
    info.ssid           = netz == Netz::access_point ? AP_SSID : wlan_ssid();
    snprintf(info.ip, sizeof(info.ip), "%s", netz_ip().c_str());
    info.rssi_gueltig = heimnetz && heimnetz_verbunden;
    info.rssi         = info.rssi_gueltig ? WiFi.RSSI() : 0;
    info.verbunden    = heimnetz ? heimnetz_verbunden : netz == Netz::access_point;
    /* ap_offen() meldet nur, ob ein Access Point ohne Passwort liefe; ohne
     * AP_MOEGLICH gibt es keinen, die Warnung im Dashboard bleibt aus. */
    info.host         = HOSTNAME;
    info.ap_offen     = ap_offen();
    info.geraete      = ap_geraete;
    info.modem_sleep  = WiFi.getSleep() != WIFI_PS_NONE;
}
