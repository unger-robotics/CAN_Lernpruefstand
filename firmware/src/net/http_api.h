/* HTTP-API -- Routen, Methodenpruefung, Befehle an die Anwendung, Antworten.
 *
 * Zweck:          Routen, Parameter und Codes wie README "HTTP-API"; neu ist nur 503
 *                 (docs/entwurf/architektur.md, Abschnitt 5). Liefert die Seite aus
 *                 und schreibt den Gesamtzustand -- auch fuer den Live-Push.
 * Besitzer-Task:  task_http.
 * Schnittstelle:  http_einrichten() in setup(); http_server_starten() ruft net/wlan,
 *                 sobald ein Netz steht; http_bearbeiten() je Durchlauf.
 * Zeitverhalten:  handleClient() kehrt ohne Daten sofort zurueck, blockiert aber beim
 *                 Lesen einer Anfrage und beim Senden (WebServer.cpp:275-342;
 *                 WiFiClient.cpp:392-425, bis 10 x 1 s). Aktionen warten bis
 *                 QUITTUNG_MS bzw. PEGEL_QUITTUNG_MS auf die Anwendung.
 * Quellen:        libraries/WebServer/src/ des Arduino-Kerns 2.0.17.
 */
#pragma once

#include <cstdint>

#include "../app/zustand.h"

void http_einrichten();
void http_server_starten();
void http_bearbeiten();

/* Gesamtzustand in den JSON-Puffer der HTTP-API; nullptr, wenn er nicht passt. */
const char *http_zustand_json(const Zustand &zustand);

/* Laengster handleClient() seit dem Start, in Mikrosekunden. */
uint32_t http_laengste_us();

/* Je Sekunde Heap und laengsten handleClient() ins Postfach fuer X_DIAGNOSE (Stufe 3). */
void http_diag_post(uint32_t jetzt_ms);
