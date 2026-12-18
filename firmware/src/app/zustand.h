/* Zustand und Kanaele -- was task_anwendung besitzt und wie die Tasks reden.
 *
 * Zweck:          der Zustand der Anwendung als eine Struktur (der Snapshot), die
 *                 Befehle von aussen, die Pegelprobe als Auftrag und Ergebnis und
 *                 die Log-Saetze. Kanaele und Regel "ein Schreiber":
 *                 docs/entwurf/architektur.md, Abschnitte 4, 5 und 7.
 * Besitzer-Task:  Zustand schreibt nur task_anwendung (vor dem Start der Tasks
 *                 setup()); alle anderen lesen Kopien und senden Befehle.
 * Schnittstelle:  die Strukturen sind hostfaehig. Die Kanalfunktionen stehen nur
 *                 auf dem Target (zustand.cpp, FreeRTOS); jede nennt ihre Task.
 * Zeitverhalten:  Snapshot schreiben und lesen: eine Kopie unter Spinlock, unter
 *                 1 KB [abgeleitet], Grenze 50 us (Auftrag 5.3). Die Kanaele
 *                 blockieren nicht, ausser befehl_zustellen() und
 *                 pegel_auftrag_warten(), die ausdruecklich warten.
 * Quellen:        FreeRTOS 10.4 in ESP-IDF 4.4 (xQueueOverwrite, xTaskNotify,
 *                 portMUX_TYPE).
 */
#pragma once

#include <cstdint>

#include "../can/betrieb.h"
#include "../diag/laufzeit.h"
#include "../konfig/knoten.h"
#include "../konfig/parameter.h"
#include "flut.h"
#include "kreuz.h"
#include "led_automat.h"
#include "mischbetrieb.h"
#include "taster.h"

/* Eine Pegelprobe an D0 und D1. nr vergibt die Anwendung beim Uebernehmen. */
struct Pegelprobe {
    uint32_t nr            = 0;  /* 0 = noch keine Probe */
    uint32_t t_ms          = 0;
    uint32_t hz            = 0;
    uint32_t perioden      = 0;
    uint32_t fenster_us    = 0;
    uint32_t proben        = 0;
    uint32_t auf_an        = 0;
    uint32_t soll_prozent  = 0;
    double   ist_prozent   = 0.0;
    bool     led_soll      = false;
    bool     gueltig       = false;  /* false, wenn im Fenster keine Probe lag */
    bool     ok            = false;
    bool     d1_high       = true;
    uint32_t luecke_max_us = 0;      /* groesster Abstand zweier Proben -- offene Frage 5 */
    uint32_t dauer_us      = 0;      /* ganze Messung */
    uint32_t generation    = 0;      /* LED-generation, fuer die gemessen wurde */
};

/* Was task_diag messen soll: der Soll der LED im Moment des Auftrags. */
struct PegelAuftrag {
    uint32_t hz           = PWM_START_HZ;
    bool     led_soll     = false;
    uint32_t soll_prozent = 0;
    uint32_t generation   = 0;
};

inline PegelAuftrag pegel_auftrag_aus(const LedZustand &led)
{
    PegelAuftrag auftrag;
    auftrag.hz           = led.pwm_hz != 0 ? led.pwm_hz : PWM_START_HZ;
    auftrag.led_soll     = led.soll;
    auftrag.soll_prozent = led.soll ? led.hell_prozent : 0;
    auftrag.generation   = led.generation;
    return auftrag;
}

/* CAN des Knotens, Stufe 2 (Entwurf 5.4, 5.5, 8); in solo bleibt aktiv false. */
struct CanBlock {
    bool         aktiv          = false;
    uint32_t     fehler_treiber = 0;  /* Code von begin() */
    uint32_t     bitrate        = 0;
    uint32_t     bitrate_daten  = 0;  /* Datenphase laut Einstellungen; 0 in Classic-Builds (Stufe 3) */
    ModusWechsel wechsel;             /* aktueller Modus und Format, ein laufender Wechsel */
    CanZustand   zustand        = CanZustand::konfig;
    uint8_t      opmod          = OPMOD_KONFIGURATION;
    uint32_t     trec           = 0;  /* CiTREC roh, alle CAN_DIAGNOSE_MS */
    uint32_t     rx             = 0;
    uint32_t     tx             = 0;
    uint32_t     tx_voll        = 0;
    uint32_t     rx_stau        = 0;
    uint32_t     rx_fremd       = 0;  /* eigen, fremd, unbekannt oder falsche Laenge */
    uint32_t     rx_format      = 0;  /* Partner-Kennung im falschen Format (Stufe 3) */
    uint32_t     rx_ueberlauf   = 0;
    uint32_t     tx_puffer_max  = 0;
    uint32_t     rx_puffer_max  = 0;
    uint32_t     polls          = 0;
    uint32_t     max_us         = 0;  /* CAN-Arbeit eines Ticks, seit Start */
    uint32_t     max_us_1s      = 0;
    uint32_t     max_lauf_us    = 0;
    uint32_t     sekunde_ms     = 0;
    FlutStand    flut;            /* Flut-Test f, app/flut (Stufe 2a 5.6) */
    FlutPartner  flut_partner;    /* Flut des Partners, Bilanz beim Empfaenger (Stufe 2b 5.2) */
    Mischbetrieb misch;           /* Mischbetrieb Classic/FD (Stufe 3, app/mischbetrieb) */
};

/* Was nur task_http weiss und X_DIAGNOSE traegt -- je Sekunde ins Postfach (Stufe 3, Entwurf 5.2). */
struct DiagPost {
    uint32_t heap_frei   = 0;
    uint32_t heap_min    = 0;
    uint32_t http_max_us = 0;
};

/* Quantile aus den Verteilungen von app/can_knoten -- der Rest steht in Kreuz. */
struct LatenzBlock {
    uint32_t l1_p95_us  = 0;
    uint32_t rtt_p50_us = 0;
    uint32_t rtt_p95_us = 0;
};

struct Zustand {
    LedZustand led;
    uint32_t   led_geschrieben  = 0;  /* generation, die zuletzt an LEDC ging */
    uint32_t   tastgrad_gelesen = 0;  /* ledcRead() je Tick, laufender Tastgrad -- bei "aus" 256 */

    Taster   taster;
    bool     pad_high        = true;   /* Rohpegel D1 in diesem Tick */
    uint32_t rohflanken      = 0;      /* Zaehlerstand der ISR in diesem Tick */
    bool     pullup_gehalten = false;  /* Gegenprobe in setup() */

    Pegelprobe pegel;
    uint32_t   pegel_nr         = 0;
    uint32_t   pegel_faellig_ms = 0;
    bool       pegel_laeuft     = false;
    uint32_t   pegel_auftrag_ms = 0;
    uint32_t   pegel_befehl_nr  = 0;  /* wartender Befehl pegel_messen, 0 = keiner */
    bool       dashboard_offen  = false;

    Laufzeit lauf;
    uint32_t log_verworfen             = 0;
    uint32_t pegel_verworfen           = 0;
    uint32_t pegel_zeitueberschreitung = 0;

    CanBlock    can;  /* ab hier Stufe 2 */
    Kreuz       kreuz;
    LatenzBlock latenz;

    uint32_t aenderung_nr = 0;  /* steigt, wo frueher live_faellig gesetzt wurde */
    uint32_t t_ms         = 0;  /* Tick, der diesen Stand schrieb */
};

/* can_modus: naechster Modus (x). flut: startet den Flut-Test -- laeuft er, bricht er ab (f).
 * can_format: wert 0 Classic, 1 FD, 2 umschalten (d, /api/can_format; Stufe 3). */
enum class BefehlTyp : uint8_t {
    led_umschalten,
    blinken,
    hell,
    frequenz,
    pegel_messen,
    dashboard_offen,
    can_modus,
    flut,
    can_format,
#if CAN_FD
    can_zug, /* wert 0 = volle Laenge, 1 = kurz (docs/entwurf/stufe-3.md, 18.6) */
#endif
};

struct Befehl {
    uint32_t  nr     = 0;  /* 0 = ohne Quittung */
    BefehlTyp typ    = BefehlTyp::led_umschalten;
    Quelle    quelle = Quelle::befehl;
    uint32_t  wert   = 0;
};

/* Antwort der Anwendung; die HTTP-API bildet sie auf 200, 409, 500 und 503 ab. */
enum class Ergebnis : uint8_t { ok = 0, laeuft_schon = 1, treiber = 2, zeit = 3, nicht_bereit = 4 };

/* Wie ein Befehl ankam -- aus Sicht von task_http. */
enum class Zustellung : uint8_t { quittiert, voll, keine_antwort };

/* Die Felder a bis d je Typ nennt log/log.cpp; die CAN-Typen gibt es ab Stufe 2. */
enum class LogTyp : uint8_t {
    taster_gedrueckt,
    taster_losgelassen,
    taster_kreuz,
    led_can,
    quittung_l1,
    partner_lebt,
    partner_abwesend,
    can_modus,
    can_modus_fehler,
    can_zustand,
    flut_ende1,
    flut_ende2,
    stempel_l1,
    flut_partner_beginn,
    flut_partner1,
    flut_partner2,
    stempel_druck,
    stempel_befehl,
    can_mischbetrieb,
};

struct LogSatz {
    LogTyp   typ  = LogTyp::taster_gedrueckt;
    uint32_t t_ms = 0;
    uint32_t a    = 0;  /* gedrueckt: Betaetigung; losgelassen: Dauer in ms */
    uint32_t b    = 0;  /* Rohflanken */
    uint32_t c    = 0;  /* gedrueckt: LED danach an (1) oder aus (0) */
    uint32_t d    = 0;
};

/* ---- nur Target (zustand.cpp) ----------------------------------------- */

/* setup(), vor jeder Ausgabe ueber log/. false, wenn eine Queue fehlt. */
bool kanaele_anlegen();

/* task_http: Befehl ablegen und bis warten_ms auf die Quittung warten. */
Zustellung befehl_zustellen(BefehlTyp typ, Quelle quelle, uint32_t wert, uint32_t warten_ms,
                            Ergebnis &ergebnis);
/* task_http: Befehl ohne Quittung; false, wenn die Queue voll ist. */
bool     befehl_melden(BefehlTyp typ, uint32_t wert);
uint32_t befehle_verworfen();

/* task_anwendung */
bool befehl_holen(Befehl &befehl);
void quittung_senden(uint32_t nr, Ergebnis ergebnis);

/* Schreiben nur task_anwendung (und setup() vor den Tasks), lesen alle. */
void     snapshot_schreiben(const Zustand &zustand);
void     snapshot_lesen(Zustand &zustand);
uint32_t snapshot_aenderung_nr();

void pegel_auftrag_senden(const PegelAuftrag &auftrag); /* task_anwendung, ueberschreibt */
void pegel_auftrag_warten(PegelAuftrag &auftrag);       /* task_diag, blockiert */
void pegel_ergebnis_senden(const Pegelprobe &probe);    /* task_diag, ueberschreibt */
bool pegel_ergebnis_holen(Pegelprobe &probe);           /* task_anwendung */

void diag_post_senden(const DiagPost &post); /* task_http, ueberschreibt */
bool diag_post_holen(DiagPost &post);        /* task_anwendung; false, wenn nichts Neues kam */

bool log_ablegen(const LogSatz &satz); /* task_anwendung; false, wenn voll */
bool log_holen(LogSatz &satz);         /* task_http und setup() */
