/* Live-Push -- Server-Sent Events an bis zu LIVE_ANZAHL Browser.
 *
 * Zweck:          jede Aenderung sofort (hoechstens alle LIVE_ABSTAND_MS), sonst im
 *                 LIVE_TAKT_MS; Automat: docs/entwurf/architektur.md, Abschnitt 6.6.
 * Besitzer-Task:  task_http.
 * Schnittstelle:  sse_anmelden() aus dem Handler von GET /api/live, sse_bearbeiten()
 *                 je Durchlauf, sse_offen() fuer JSON und "Dashboard offen".
 * Zeitverhalten:  sendet mit MSG_DONTWAIT und blockiert nie; wer nicht nachkommt,
 *                 wird getrennt -- EventSource im Browser verbindet selbst neu.
 * Quellen:        WiFiClient.cpp:392-425 (write bis 10 x 1 s, deshalb lwip_send);
 *                 WebServer.cpp:332-337 (_currentClient = WiFiClient() gibt nur frei).
 */
#pragma once

#include <WiFi.h>

#include <cstdint>

void     sse_anmelden(WiFiClient client);
void     sse_bearbeiten(uint32_t jetzt_ms);
uint32_t sse_offen();
