/* Stempel von L1 -- wo Druck, Empfang, ledcWrite und Quittung in ihrem Tick lagen.
 *
 * Zweck:          zerlegt die Kette hinter L1 in Tick-Abstaende und Lagen im Tick.
 *                 - Schleife (docs/entwurf/stufe-2a.md, 4.1): ein Knoten, eine Uhr; der Satz
 *                   stempel_l1 folgt sofort auf die Quittung.
 *                 - Zwei Knoten (docs/entwurf/stufe-2b.md, 6): jeder stempelt seine Haelfte --
 *                   der Druecker Druck und Quittung, der Empfaenger Empfang und ledcWrite. Der Satz
 *                   folgt am Ende von Schritt 5, dann stehen die Rahmen des Ticks fest.
 * Besitzer-Task:  task_anwendung (app/can_knoten).
 * Schnittstelle:  die Lagen liefert diag/laufzeit (laufzeit_lage); hier nur merken und in
 *                 Log-Saetze packen. Tick-Abstand, rx und tx saettigen bei 255, Lagen in der
 *                 Schleife bei 65 535 us.
 * Zeitverhalten:  konstant.
 * Quellen:        Bitlage der Saetze: log/log.cpp.
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstdint>

#include "../diag/laufzeit.h"

struct LogSatz;

struct Stempel {
    TickLage druck;
    TickLage empfang;
    TickLage geschrieben;
    TickLage quittung;
    uint8_t  druck_zaehler  = 0;      /* eigener Befehl, zu dem druck gehoert */
    uint8_t  befehl_zaehler = 0;      /* Befehl, zu dem empfang und geschrieben gehoeren */
    bool     quittung_offen = false;  /* zwei Knoten: stempel_druck am Tickende */
    bool     befehl_offen   = false;  /* zwei Knoten: stempel_befehl am Tickende */
};

/* stempel_tickende() legt hoechstens so viele Saetze ab -- wenn beide Knoten druecken. */
inline constexpr uint32_t STEMPEL_SAETZE = 2;

/* Schritt 3: die Druckflanke des eigenen Befehls. */
void stempel_druck(Stempel &stempel, uint8_t zaehler, const TickLage &druck);
/* Schritt 1: ein neuer Befehl des Partners -- Empfang und ledcWrite. */
void stempel_befehl(Stempel &stempel, uint8_t zaehler, const TickLage &empfang, const TickLage &geschrieben,
                    bool schleife);
/* Schritt 1: die Quittung zum offenen Befehl. true nur in der Schleife: satz ist stempel_l1. */
bool stempel_quittung(Stempel &stempel, uint8_t zaehler, const TickLage &quittung, bool schleife, uint32_t t_ms,
                      LogSatz &satz);
/* Ende von Schritt 5, mit den Rahmen des Ticks und der Lage des Endes. Liefert die Zahl der Saetze. */
uint32_t stempel_tickende(Stempel &stempel, uint32_t rx, uint32_t tx, uint32_t ende_us, uint32_t t_ms,
                          LogSatz *saetze);
