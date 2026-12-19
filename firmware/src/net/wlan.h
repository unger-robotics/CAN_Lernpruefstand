/* WLAN -- Heimnetz oder Access Point, Adresse und Statuszeilen.
 *
 * Zweck:          Verhalten laut README "Zugang" (seit 2026-12-19 ohne offenen
 *                 Access Point, ausser mit AP_OFFEN_ERLAUBT); Automat:
 *                 docs/entwurf/architektur.md, Abschnitt 6.7. Startet mDNS und
 *                 ueber http_server_starten() den Webserver, sobald ein Netz steht.
 * Besitzer-Task:  task_http; vor dem Start der Tasks setup().
 * Schnittstelle:  wlan_starten() einmal, wlan_bearbeiten() je Durchlauf,
 *                 wlan_ausgeben() fuer Kopf und `s`, wlan_info() fuers JSON.
 * Zeitverhalten:  nicht blockierend -- WiFi.begin() stoesst die Verbindung nur an.
 * Quellen:        libraries/WiFi/src/ des Arduino-Kerns (WiFiGeneric.cpp, WiFiSTA.cpp,
 *                 WiFiAP.cpp); Zugangsdaten src/zugang.h, Vorlage konfig/zugang_vorlage.h.
 */
#pragma once

#include <cstdint>

#include "zustand_json.h"

void wlan_starten(uint32_t jetzt_ms);
void wlan_bearbeiten(uint32_t jetzt_ms);
void wlan_ausgeben();
void wlan_info(WlanInfo &info);
