/* Vorlage fuer src/zugang.h -- Zugangsdaten des Dashboards.
 *
 * Anlegen:  make -C Code/esp32s3 zugang    (kopiert diese Datei, ueberschreibt nie)
 * Danach die Platzhalter ersetzen, bauen und flashen.
 *
 * src/zugang.h ist gitignoriert und gehoert nie ins Repository -- deshalb liegt
 * sie in src/, nicht neben dieser Vorlage in src/konfig/: die .gitignore des
 * Repos nennt genau diesen Pfad. Diese Vorlage bindet niemand ein: die Firmware
 * liest nur zugang.h, und nur, wenn es die Datei gibt (__has_include). Ohne
 * zugang.h baut das Programm trotzdem -- dann nur mit offenem Access Point.
 *
 * Jedes Makro wirkt fuer sich:
 *   WLAN_SSID      fehlt    -> kein Heimnetz, das Board oeffnet sofort den Access Point
 *   WLAN_PASSWORT  fehlt    -> Heimnetz ohne Passwort
 *   AP_PASSWORT    fehlt    -> Access Point "AMR-ESP32S3" OFFEN, seriell und im
 *                              Dashboard als Warnung gekennzeichnet
 *   AP_PASSWORT    gesetzt  -> WPA2; 8 bis 63 Zeichen, sonst bricht der Bau ab
 *
 * Findet das Board das Heimnetz nicht binnen WLAN_TIMEOUT_MS (konfig/parameter.h), oeffnet
 * es den Access Point. Die Passwoerter gibt es nirgends aus.
 */
#pragma once

#define WLAN_SSID     "name-des-heimnetzes"
#define WLAN_PASSWORT "passwort-des-heimnetzes"
#define AP_PASSWORT   "mindestens-acht-zeichen"
