/* Flut-Test f -- Sender und Empfaenger.
 *
 * Zweck:          der Sender schickt FLUT_HZ Heartbeats je Sekunde ueber FLUT_DAUER_MS
 *                 (LNFA-05, -12), jeden mit dem Flag flut, und zieht nach FLUT_NACHLAUF_MS
 *                 Bilanz: gesendet, voll, Stau, verfehlte Ticks, TEC max, Bus-Off. Empfangen
 *                 und Luecken zaehlt er nur in der Schleife selbst -- dort ist er sein eigener
 *                 Empfaenger. Mit zwei Knoten rechnet der Empfaenger ab: vom ersten Heartbeat
 *                 mit Flag bis zum ersten ohne (docs/entwurf/stufe-2b.md, 5). Automat des
 *                 Senders: docs/entwurf/stufe-2a.md, 5.6.
 * Besitzer-Task:  task_anwendung (app/can_knoten).
 * Schnittstelle:  freie Funktionen auf dem Zustand, Zeit als Parameter. Das Senden selbst und
 *                 Zyklus.heartbeat_aus bleiben in app/can_knoten: je Tick flut_offen()
 *                 Heartbeats senden, dann flut_tick(); liefert es true, stehen zwei Log-Saetze.
 *                 Jeder Heartbeat des Partners geht ueber flut_partner_heartbeat(), das
 *                 kreuz_heartbeat() einschliesst -- nur so sieht es die Zaehler vor und nach
 *                 dem Rahmen.
 * Zeitverhalten:  konstant.
 * Quellen:        Grenzen in konfig/parameter.h; flut_soll() in can/zyklus.
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstdint>

#include "kreuz.h"

struct Zustand;
struct LogSatz;

struct FlutStand {
    bool     laeuft          = false;
    bool     nachlauf        = false;
    uint32_t start_ms        = 0;
    uint32_t ende_ms         = 0;
    uint32_t gesendet        = 0;
    uint32_t tx_voll         = 0;
    uint32_t basis_empfangen = 0;  /* kreuz.partner.alive_empfangen beim Start */
    uint32_t basis_verpasst  = 0;
    uint32_t basis_ueberlauf = 0;
    uint32_t basis_stau      = 0;
    uint32_t basis_verfehlt  = 0;  /* lauf.tick_verfehlt beim Start */
    bool     schleife        = false;  /* beim Start: nur dann zaehlt der Sender den Empfang */
    uint8_t  tec_max         = 0;
    bool     bus_off         = false;
    uint32_t empfangen       = 0;  /* Bilanz der letzten Flut */
    uint32_t luecken         = 0;
    uint32_t nr              = 0;  /* abgeschlossene Fluten */
};

/* Was c und das JSON zeigen: waehrend der Flut und im Nachlauf live gegen die Basis vom
 * Start, danach die Bilanz. zaehlt_hier false: den Empfang zaehlt der Partner. */
struct FlutSicht {
    bool     zaehlt_hier = true;
    uint32_t empfangen   = 0;
    uint32_t luecken     = 0;
};

/* Wie eine Flut des Partners endete; nur vollstaendig ergibt eine ganze Bilanz. */
enum class FlutEnde : uint8_t { vollstaendig, abwesend, neustart, moduswechsel };

/* Bilanz beim Empfaenger -- laufend gegen die Basis oder die letzte. */
struct FlutBilanz {
    uint32_t empfangen    = 0;
    uint32_t luecken      = 0;
    uint32_t rx_ueberlauf = 0;
    uint32_t rx_stau      = 0;
    uint32_t verfehlt     = 0;
    uint32_t dauer_ms     = 0;
    FlutEnde ende         = FlutEnde::vollstaendig;
    bool     ab_anfang    = false;  /* der Partner lebte schon: auch eine Luecke vor dem ersten zaehlt */
};

struct FlutPartner {
    bool       laeuft          = false;
    bool       ab_anfang       = false;
    uint32_t   start_ms        = 0;
    uint32_t   basis_empfangen = 0;  /* kreuz.partner.alive_empfangen vor dem ersten Heartbeat mit Flag */
    uint32_t   basis_verpasst  = 0;
    uint32_t   basis_ueberlauf = 0;
    uint32_t   basis_stau      = 0;
    uint32_t   basis_verfehlt  = 0;
    FlutBilanz letzte;
    uint32_t   nr              = 0;  /* abgeschlossene Fluten des Partners */
};

/* flut_tick() legt so viele Saetze ab, flut_partner_saetze() hoechstens so viele. */
inline constexpr uint32_t FLUT_SAETZE         = 2;
inline constexpr uint32_t FLUT_PARTNER_SAETZE = 3;

/* Meldungen des Empfaengers als Bits: beim Neustart des Partners mitten in seiner Flut
 * kommen Ende und Beginn mit demselben Rahmen. */
inline constexpr uint8_t FLUT_MELDUNG_BEGINN = 1U;
inline constexpr uint8_t FLUT_MELDUNG_ENDE   = 2U;

/* Basis merken, laeuft; die Bilanz der letzten Flut weicht, nr bleibt. */
void flut_starten(Zustand &z, uint32_t jetzt_ms);
/* Ende nach FLUT_DAUER_MS oder durch f erneut: Nachlauf, dann die Bilanz. */
void flut_beenden(FlutStand &flut, uint32_t jetzt_ms);
/* So viele Heartbeats darf dieser Tick noch senden: der Rest des Deckels, hoechstens so
 * viele, wie flut_soll() noch verlangt; 0, wenn keine Flut laeuft. */
uint32_t flut_offen(const FlutStand &flut, uint32_t frei, uint32_t jetzt_ms);
/* Mit jeder Diagnose (CiTREC roh): TEC max und Bus-Off, solange die Flut laeuft. */
void flut_diagnose(FlutStand &flut, uint32_t trec);
/* Nach dem Senden: Ende nach FLUT_DAUER_MS; nach dem Nachlauf die Bilanz. true: saetze[0]
 * und saetze[1] sind gefuellt (flut_ende1, flut_ende2). */
bool      flut_tick(Zustand &z, uint32_t jetzt_ms, LogSatz *saetze);
FlutSicht flut_sicht(const Zustand &z);

/* Heartbeat des Partners: kreuz_heartbeat() und, ausser in der Schleife, der Automat des
 * Empfaengers. meldung: Bits FLUT_MELDUNG_*; jede Meldung zaehlt aenderung_nr. */
PartnerEreignis flut_partner_heartbeat(Zustand &z, const SigHeartbeat &heartbeat, uint32_t jetzt_ms,
                                       uint8_t &meldung);
/* Partner abwesend oder eigener Moduswechsel: laufende Bilanz abschliessen. true: sie lief. */
bool flut_partner_abbrechen(Zustand &z, FlutEnde grund, uint32_t jetzt_ms);
/* Log-Saetze zur Meldung: erst das Ende (flut_partner1, flut_partner2), dann der Beginn. */
uint32_t   flut_partner_saetze(const Zustand &z, uint8_t meldung, uint32_t jetzt_ms, LogSatz *saetze);
FlutBilanz flut_partner_stand(const Zustand &z, uint32_t jetzt_ms);

const char *flut_ende_name(FlutEnde ende);  /* JSON: vollstaendig, abwesend, neustart, moduswechsel */
const char *flut_ende_text(FlutEnde ende);  /* seriell */
