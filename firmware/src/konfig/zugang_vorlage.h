/* Vorlage fuer src/zugang.h -- Zugangsdaten des Dashboards.
 *
 * Anlegen:  make -C firmware zugang    (kopiert diese Datei, ueberschreibt nie)
 * Danach die Platzhalter ersetzen, bauen und flashen.
 *
 * src/zugang.h ist gitignoriert und gehoert nie ins Repository -- deshalb liegt
 * sie in src/, nicht neben dieser Vorlage in src/konfig/: die .gitignore des
 * Repos nennt genau diesen Pfad. Diese Vorlage bindet niemand ein: die Firmware
 * liest nur zugang.h, und nur, wenn es die Datei gibt (__has_include). Ohne
 * zugang.h baut das Programm trotzdem -- dann ganz ohne WLAN (Bedienung seriell).
 *
 * Jedes Makro wirkt fuer sich:
 *   WLAN_SSID         fehlt    -> kein Heimnetz, das Board oeffnet sofort den Access Point
 *                                 (nur mit AP_PASSWORT oder AP_OFFEN_ERLAUBT, sonst WLAN aus)
 *   WLAN_PASSWORT     fehlt    -> Heimnetz ohne Passwort
 *   AP_PASSWORT       gesetzt  -> Access Point mit WPA2; 8 bis 63 Zeichen, nicht der
 *                                 Platzhalter unten, sonst bricht der Bau ab
 *   AP_PASSWORT       fehlt    -> kein Access Point
 *   AP_OFFEN_ERLAUBT  gesetzt  -> nur ohne AP_PASSWORT: Access Point OFFEN, fuer einen
 *                                 abgeschirmten Laboraufbau; seriell und im Dashboard
 *                                 als Warnung gekennzeichnet
 *
 * Findet das Board das Heimnetz nicht binnen WLAN_TIMEOUT_MS (konfig/parameter.h), oeffnet
 * es den Access Point, wenn einer erlaubt ist, sonst versucht es das Heimnetz weiter.
 * Die Passwoerter gibt es nirgends aus.
 */
#pragma once

#define WLAN_SSID     "name-des-heimnetzes"
#define WLAN_PASSWORT "passwort-des-heimnetzes"
#define AP_PASSWORT   "mindestens-acht-zeichen"
/* #define AP_OFFEN_ERLAUBT 1 */
