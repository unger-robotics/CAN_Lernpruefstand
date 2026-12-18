/* Kreuz -- Fern-LED ueber CAN, Partner-Ueberwachung, Ping und Pong.
 *
 * Zweck:          Auftrag 7.3: die Druckflanke wird zum Befehl an den Partner (Soll
 *                 und Zaehler, "Zustand statt Ereignis"), ein neuer Zaehler des
 *                 Partners zur Schaltung mit Quittung, die Quittung zu RTT und L1.
 *                 Dazu der Partner-Automat (unbekannt, lebt, abwesend) und die RTT
 *                 ueber Ping und Pong, getrennt von L1 (Auftrag 12.3). Automaten:
 *                 docs/entwurf/stufe-2a.md, Abschnitte 5.1 bis 5.3.
 * Besitzer-Task:  task_anwendung.
 * Schnittstelle:  freie Funktionen auf Kreuz, Zeit als Parameter; Mikrosekunden als
 *                 uint32, Differenzen wrap-sicher. Die Verteilungen fuer p50 und p95
 *                 fuehrt der Aufrufer (diag/latenz) -- hier stehen letzter Wert,
 *                 Maximum, Anzahl und Deadline.
 * Zeitverhalten:  konstant.
 * Quellen:        L1 = (RTT - intern) / 2 + intern, unter der Annahme gleicher Hin- und
 *                 Rueckwege (Auftrag 7.3); Grenzen in konfig/parameter.h.
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstdint>

#include "../can/signale.h"

enum class PartnerLage : uint8_t { unbekannt, lebt, abwesend };
/* abwesend: Timeout aus lebt; ausgeblieben: kein Heartbeat seit Start oder Moduswechsel. */
enum class PartnerEreignis : uint8_t { keins, lebt, abwesend, ausgeblieben };

struct Partner {
    PartnerLage  lage            = PartnerLage::unbekannt;
    uint32_t     letzter_hb_ms   = 0;
    uint32_t     erwartet_ms     = 0;  /* ab hier laeuft die Frist fuer den ersten Heartbeat */
    uint32_t     alive_empfangen = 0;
    uint32_t     verpasst        = 0;  /* Luecken im Alive, solange er lebt */
    uint32_t     timeouts        = 0;
    uint32_t     neustarts       = 0;  /* seine Laufzeit sank */
    SigHeartbeat heartbeat;
    SigTaster    taster;
    SigLedStatus led;
    SigFehler    fehler;
    SigDiagnose  diagnose;             /* Stufe 3, nur im Format FD */
    uint32_t     diagnose_ms     = 0;  /* Empfang der letzten */
    uint32_t     diagnosen       = 0;  /* 0 = noch keine */
    bool         led_bekannt     = false;
    bool         taster_bekannt  = false;
};

struct FernBefehl {
    bool     soll    = false;
    uint8_t  zaehler = 0;      /* 0 = noch keiner */
    uint32_t t_us    = 0;      /* t0 der Druckflanke */
    bool     offen   = false;  /* Quittung steht aus */
};

struct Kreuz {
    FernBefehl befehl;
    uint8_t    quittiert         = 0;  /* zuletzt angewandter Zaehler des Partners */
    Partner    partner;
    uint8_t    ping_folge        = 0;  /* zuletzt gesendete Folge */
    uint32_t   pings             = 0;
    uint32_t   pongs             = 0;
    uint32_t   pong_fremd        = 0;
    uint32_t   rtt_letzte_us     = 0;
    uint32_t   rtt_max_us        = 0;
    uint32_t   quittung_fremd    = 0;
    uint32_t   l1_letzte_us      = 0;
    uint32_t   l1_direkt_us      = 0;  /* nur Schleife: Druck bis ledcWrite auf derselben Uhr */
    uint32_t   l1_max_us         = 0;
    uint32_t   l1_anzahl         = 0;
    uint32_t   deadline_verfehlt = 0;
};

/* Druckflanke: soll = nicht der bekannte Soll des Partners (unbekannt: an), Zaehler
 * weiter -- nach 255 folgt 1. Der Befehl bleibt offen bis zur Quittung. */
SigLedBefehl kreuz_druck(Kreuz &kreuz, uint32_t t0_us);

/* Der letzte Befehl fuer die zyklische Wiederholung; vor dem ersten Druck Zaehler 0. */
SigLedBefehl kreuz_befehl(const Kreuz &kreuz);

/* Befehl des Partners: true, wenn sein Zaehler neu ist -- dann schalten und quittieren. */
bool        kreuz_befehl_neu(Kreuz &kreuz, const SigLedBefehl &befehl);
SigQuittung kreuz_quittung(const SigLedBefehl &befehl, uint32_t intern_us);
uint32_t    kreuz_l1_us(uint32_t rtt_us, uint32_t intern_us);

/* true: Quittung zum offenen Befehl (Zaehler und Zeitstempel) -- rtt_us und l1_us sind gesetzt. */
bool kreuz_quittung_empfangen(Kreuz &kreuz, const SigQuittung &quittung, uint32_t t3_us, uint32_t &rtt_us,
                              uint32_t &l1_us);

SigPing kreuz_ping(Kreuz &kreuz, uint32_t t_us);
SigPong kreuz_pong(const SigPing &ping, uint32_t intern_us);

/* true: Pong zu einem der letzten PONG_FENSTER Pings -- rtt_us ist gesetzt. */
bool kreuz_pong_empfangen(Kreuz &kreuz, const SigPong &pong, uint32_t t3_us, uint32_t &rtt_us);

PartnerEreignis kreuz_heartbeat(Kreuz &kreuz, const SigHeartbeat &heartbeat, uint32_t jetzt_ms);

/* lebt: PARTNER_TIMEOUT_MS ohne Heartbeat -> abwesend, Timeout gezaehlt (LFA-07).
 * unbekannt: dieselbe Frist ab kreuz_partner_erwarten() -> abwesend, angezeigt, aber
 * nicht gezaehlt -- ausgefallen ist nichts, was nie gehoert wurde (Entwurf 5.3). */
PartnerEreignis kreuz_partner_tick(Kreuz &kreuz, uint32_t jetzt_ms);
void            kreuz_partner_erwarten(Kreuz &kreuz, uint32_t jetzt_ms);

/* true, wenn sich fuer die Anzeige etwas geaendert hat -- das Alter allein zaehlt nicht. */
bool kreuz_status(Kreuz &kreuz, const SigLedStatus &status);
bool kreuz_taster(Kreuz &kreuz, const SigTaster &taster);
void kreuz_fehler(Kreuz &kreuz, const SigFehler &fehler);
void kreuz_diagnose(Kreuz &kreuz, const SigDiagnose &diagnose, uint32_t jetzt_ms);

/* Nach einem Moduswechsel: Partner unbekannt, Statistik 0; Befehl und quittiert bleiben. */
void kreuz_modus_neu(Kreuz &kreuz);

const char *partner_lage_name(PartnerLage lage);
