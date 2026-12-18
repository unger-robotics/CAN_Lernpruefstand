/* Gesamtzustand als JSON, Schema v2 -- fuer GET /api/zustand, jede Aktion und /api/live.
 *
 * Zweck:          ein Dokument mit allem, was das Dashboard zeigt. Aenderungen
 *                 gegenueber v1: docs/entwurf/architektur.md, Abschnitt 9; die Bloecke
 *                 can, partner und latenz der Stufe 2: docs/entwurf/stufe-2a.md,
 *                 Abschnitt 8 -- sie stehen immer da, in solo mit can.aktiv false. Stufe 3
 *                 (docs/entwurf/stufe-3.md, 10): Kennung, Format, Mischbetrieb und die
 *                 Diagnose des Partners.
 * Besitzer-Task:  task_http.
 * Schnittstelle:  zustand_json() aus reinen Strukturen; was nur der Kern weiss
 *                 (Chip, WLAN, Heap, Stacks), sammelt net/http_api vorher ein.
 *                 Alter und Dauern rechnet sie aus jetzt_ms -- die Uhr des
 *                 Browsers wird nie verglichen.
 * Zeitverhalten:  linear in der Laenge, rund 2 KB [erwartet]; unter 1 ms
 *                 [erwartet, nicht gemessen].
 * Quellen:        der ungueinstigste Fall passt in JSON_PUFFER_BYTE --
 *                 test/test_zustand_json.
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstdint>

#include "../app/zustand.h"
#include "json.h"

inline constexpr uint32_t JSON_SCHEMA = 2;

struct KnotenInfo {
    uint32_t    id              = 0;
    const char *rolle           = "";
    uint32_t    stufe           = 0;
    bool        fd              = false;
    const char *bau             = "";
    const char *kennung         = "";  /* Bau-Kennung, 16 Zeichen (konfig/bau.h) */
    uint32_t    flash_gebaut_mb = 0;
};

struct BoardInfo {
    const char *chip       = "";
    int         rev        = 0;
    int         kerne      = 0;
    uint32_t    mhz        = 0;
    uint32_t    flash_mb   = 0;
    double      psram_mb   = 0.0;
    char        mac[18]    = "";
    const char *idf        = "";
    int         kern_major = 0;
    int         kern_minor = 0;
    int         kern_patch = 0;
};

struct WlanInfo {
    const char *modus        = "";
    const char *ssid         = "";
    char        ip[16]       = "";
    bool        rssi_gueltig = false;
    int         rssi         = 0;
    bool        verbunden    = false;
    const char *host         = "";
    bool        ap_offen     = false;
    uint32_t    geraete      = 0;
    bool        modem_sleep  = false;
};

struct HeapInfo {
    uint32_t frei       = 0;
    uint32_t min_frei   = 0;
    uint32_t psram_frei = 0;
};

struct NetzInfo {
    uint32_t http_anfragen     = 0;
    uint32_t http_max_us       = 0;
    uint32_t live_offen        = 0;
    uint32_t befehle_verworfen = 0;
};

struct StackInfo {
    uint32_t anwendung   = 0;
    uint32_t diag        = 0;
    uint32_t http        = 0;
    uint32_t can_handler = 0;  /* ACAN2517Handler, nur Knoten -- blockiert (docs/entwurf/stufe-2a.md, 3) */
};

struct JsonQuellen {
    const Zustand *zustand  = nullptr;
    uint32_t       jetzt_ms = 0;
    KnotenInfo     knoten;
    BoardInfo      board;
    WlanInfo       wlan;
    HeapInfo       heap;
    NetzInfo       netz;
    StackInfo      stack_frei;
};

/* false, wenn der Puffer nicht reicht -- dann antwortet die HTTP-API mit 500. */
bool zustand_json(JsonPuffer &json, const JsonQuellen &quellen);
