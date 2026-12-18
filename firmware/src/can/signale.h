/* CAN-Signale -- Kennungen je Rolle, ID-Abbildung der Schleife, Packen und Entpacken.
 *
 * Zweck:          Wrapper um den generierten Signalkatalog (can/generiert/lab_can.h,
 *                 nicht editieren). Er fuehrt die Nachrichten der Stufe 2 als eigene
 *                 Strukturen und entscheidet, als wessen Nachricht ein Rahmen gilt:
 *                 in der Schleife liest ein Knoten seine eigene Kennung als die des
 *                 Partners (Auftrag 3 und 7.4; docs/entwurf/stufe-2a.md, 6.1). Seit Stufe 3
 *                 dazu die Diagnose mit 64 Byte und das Format: im Format FD gehen alle
 *                 Rahmen als FD, ein Rahmen im anderen Format gilt nicht
 *                 (docs/entwurf/stufe-3.md, 2.1 und 8).
 * Besitzer-Task:  task_anwendung.
 * Schnittstelle:  Rolle, Schleife und Format sind Parameter, nicht build_flags -- so
 *                 prueft der Host-Test beide Rollen und beide Formate. signale_frame()
 *                 setzt fd nur fuer die Diagnose; fuer die uebrigen setzt es der Aufrufer. Die Layouts von A und B sind gleich
 *                 (tools/can_dbc_check.py, Schritt 6): gepackt und entpackt wird mit
 *                 den Funktionen von A, die Rolle bestimmt nur die Kennung. Werte
 *                 ueber der Signalbreite saettigt der Aufrufer (signale_saettigen).
 * Zeitverhalten:  konstant, ein Rahmen je Aufruf [erwartet: unter 20 us].
 * Quellen:        src/can/lab_can.dbc, docs/entwurf/signalkatalog.md.
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstdint>

#include "../hal/can_frame.h"

/* Wert wie KNOTEN_ID (konfig/knoten.h). */
enum class Rolle : uint8_t { a = 1, b = 2 };

/* Die Nachrichten der Stufe 2 und die Diagnose der Stufe 3 (nur im Format FD, 64 Byte). */
enum class Art : uint8_t { ping, pong, led_befehl, taster, led_status, quittung, heartbeat, fehler, diagnose, anzahl };

inline constexpr unsigned SIG_KENNUNG_ZEICHEN = 16; /* Bau-Kennung, ohne Nullbyte (Entwurf 3, 2.4) */

struct SigPing {
    uint32_t zeitstempel_us = 0;
    uint8_t  folge          = 0;
};

struct SigPong {
    uint32_t echo_zeitstempel_us = 0;
    uint8_t  folge               = 0;
    uint16_t intern_us           = 0;
};

struct SigLedBefehl {
    bool     soll           = false;
    uint8_t  zaehler        = 0;  /* 1..255, 0 = noch kein Befehl */
    uint32_t zeitstempel_us = 0;  /* t0 der Druckflanke */
};

struct SigTaster {
    bool     gedrueckt     = false;
    uint16_t betaetigungen = 0;
    uint16_t rohflanken    = 0;
    uint16_t druckdauer_ms = 0;
};

struct SigLedStatus {
    bool     soll         = false;
    bool     blinkt       = false;
    uint8_t  hell_prozent = 0;  /* 0..100 */
    uint8_t  hz_stufe     = 0;  /* Code der DBC: 1 = 1 kHz, 2 = 5 kHz; 0 = 100 Hz kommt nicht mehr vor */
    uint8_t  quelle       = 0;  /* Wert von Quelle */
    uint16_t seit_ms      = 0;
};

struct SigQuittung {
    uint8_t  zaehler             = 0;
    uint32_t echo_zeitstempel_us = 0;
    uint16_t intern_us           = 0;
};

struct SigHeartbeat {
    uint8_t  alive      = 0;
    uint32_t laufzeit_s = 0;  /* 24 Bit */
    uint8_t  zustand    = 0;  /* OPMOD des MCP2518FD, 0..7 */
    bool     fd         = false;
    uint8_t  stufe      = 0;  /* 0..3 */
    bool     flut       = false;  /* die Flut des Senders laeuft (Stufe 2b) */
};

struct SigFehler {
    uint8_t  tec               = 0;
    uint8_t  rec               = 0;
    bool     bus_off           = false;
    uint8_t  rx_ueberlauf      = 0;
    uint16_t deadline_verfehlt = 0;
    uint8_t  partner_timeout   = 0;
};

struct SigDiagnose {
    uint32_t heap_frei                    = 0;
    uint32_t heap_min                     = 0;
    uint32_t tick_max_us                  = 0;
    uint32_t http_max_us                  = 0;
    uint16_t rtt_p50_us                   = 0;
    uint16_t rtt_p95_us                   = 0;
    uint16_t rtt_max_us                   = 0;
    char     kennung[SIG_KENNUNG_ZEICHEN] = {};  /* ASCII, ohne Nullbyte; auf dem Bus je 8 Zeichen, little endian */
};

/* Ein eingeordneter Rahmen: art sagt, welches Feld gilt. */
struct Eingang {
    Art          art = Art::anzahl;
    SigPing      ping;
    SigPong      pong;
    SigLedBefehl befehl;
    SigTaster    taster;
    SigLedStatus status;
    SigQuittung  quittung;
    SigHeartbeat heartbeat;
    SigFehler    fehler;
    SigDiagnose  diagnose;
};

enum class Einordnung : uint8_t {
    partner,    /* gilt als Nachricht des Partners; Eingang ist gefuellt */
    eigen,      /* ohne Schleife: eine eigene Kennung kam an */
    fremd,      /* in der Schleife: eine Kennung des echten Partners */
    unbekannt,  /* keine bekannte Kennung */
    format,     /* Partner-Kennung im falschen Format -- auch die Diagnose im Format Classic (Mischbetrieb) */
    laenge,     /* bekannte Kennung, aber nicht 8 Byte bzw. 64 bei der Diagnose */
};

Rolle       signale_partner(Rolle eigene);
uint32_t    signale_id(Art art, Rolle absender);
const char *signale_art_name(Art art);

/* In der Schleife wird die eigene Kennung zur Kennung des Partners derselben Art;
 * sonst bleibt jede Kennung, wie sie ist. */
uint32_t signale_abbilden(uint32_t id, Rolle eigene, bool schleife);

/* fd: das aktuelle Format des Knotens. Folge der Pruefungen: unbekannt, fremd bzw. eigen,
 * format, laenge -- erst danach wird entpackt. */
Einordnung signale_einordnen(const CanFrame &frame, Rolle eigene, bool schleife, bool fd, Eingang &aus);

CanFrame signale_frame(Rolle absender, const SigPing &signal);
CanFrame signale_frame(Rolle absender, const SigPong &signal);
CanFrame signale_frame(Rolle absender, const SigLedBefehl &signal);
CanFrame signale_frame(Rolle absender, const SigTaster &signal);
CanFrame signale_frame(Rolle absender, const SigLedStatus &signal);
CanFrame signale_frame(Rolle absender, const SigQuittung &signal);
CanFrame signale_frame(Rolle absender, const SigHeartbeat &signal);
CanFrame signale_frame(Rolle absender, const SigFehler &signal);
CanFrame signale_frame(Rolle absender, const SigDiagnose &signal); /* 64 Byte, fd */

/* Bau-Kennung <-> die zwei 64-Bit-Signale: Zeichen 1-8 und 9-16, das erste Zeichen im niedrigsten Byte. */
void signale_kennung_packen(const char kennung[SIG_KENNUNG_ZEICHEN], uint64_t &teil1, uint64_t &teil2);
void signale_kennung_entpacken(uint64_t teil1, uint64_t teil2, char kennung[SIG_KENNUNG_ZEICHEN]);

/* Code der Wertetabelle hz_stufe fuer die naechstgelegene Stufe aus PWM_STUFEN_HZ -- auch
 * fuer eine Frequenz ausserhalb der Stufen (LEDC lieferte 0). */
uint8_t signale_hz_stufe(uint32_t hz);

inline uint32_t signale_saettigen(uint32_t wert, uint32_t hoechst)
{
    return wert > hoechst ? hoechst : wert;
}
