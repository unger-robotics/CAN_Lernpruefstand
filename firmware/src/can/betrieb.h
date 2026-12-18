/* CAN-Betrieb -- Fehlerzaehler, CAN-Zustand und Moduswechsel des MCP2518FD.
 *
 * Zweck:          dekodiert CiTREC, bestimmt den CAN-Zustand (konfig, normal,
 *                 eingeschraenkt, bus_off) und fuehrt den Moduswechsel `x` als
 *                 Automaten ueber mehrere Ticks: erst Konfiguration, dann Zielmodus,
 *                 jede Phase mit Zeitlimit. Automaten: docs/entwurf/stufe-2a.md,
 *                 Abschnitte 5.4 und 5.5. Seit Stufe 3 traegt der Wechsel auch das Format
 *                 (Classic oder FD): derselbe Weg ueber Konfiguration, nur mit anderem
 *                 Ziel-OPMOD (docs/entwurf/stufe-3.md, 7.1).
 * Besitzer-Task:  task_anwendung.
 * Schnittstelle:  reine Rechnung. Den Treiber bedient der Aufrufer: er fordert an,
 *                 was eine WechselAktion verlangt, und reicht je Tick das gelesene
 *                 OPMOD herein. Bei fertig_zeit fordert er den bisherigen Modus im bisherigen
 *                 Format erneut an.
 * Zeitverhalten:  konstant.
 * Quellen:        OPMOD-Werte wie ACAN2517FDSettings::OperationMode (Tag 2.1.16,
 *                 src/ACAN2517FDSettings.h) und die Wertetabelle zustand der DBC;
 *                 CiTREC-Bits nach Datenblatt DS20005688B, Register 3-19.
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstdint>

/* Wert wie CAN_START_SCHLEIFE; Folge von `x`: normal -> extern -> intern -> normal. */
enum class CanModus : uint8_t { normal = 0, schleife_extern = 1, schleife_intern = 2 };

enum class CanZustand : uint8_t { konfig, normal, eingeschraenkt, bus_off };

inline constexpr uint8_t OPMOD_NORMAL_FD       = 0;
inline constexpr uint8_t OPMOD_SLEEP           = 1;
inline constexpr uint8_t OPMOD_SCHLEIFE_INTERN = 2;
inline constexpr uint8_t OPMOD_NUR_HOEREN      = 3;
inline constexpr uint8_t OPMOD_KONFIGURATION   = 4;
inline constexpr uint8_t OPMOD_SCHLEIFE_EXTERN = 5;
inline constexpr uint8_t OPMOD_NORMAL_CLASSIC  = 6;
inline constexpr uint8_t OPMOD_EINGESCHRAENKT  = 7;

inline constexpr uint32_t TREC_EWARN   = 1UL << 16;
inline constexpr uint32_t TREC_RXWARN  = 1UL << 17;
inline constexpr uint32_t TREC_TXWARN  = 1UL << 18;
inline constexpr uint32_t TREC_RXBP    = 1UL << 19;
inline constexpr uint32_t TREC_TXBP    = 1UL << 20;
inline constexpr uint32_t TREC_BUS_OFF = 1UL << 21;

struct Fehlerzaehler {
    uint8_t tec     = 0;
    uint8_t rec     = 0;
    bool    ewarn   = false;
    bool    rxwarn  = false;
    bool    txwarn  = false;
    bool    rxbp    = false;
    bool    txbp    = false;
    bool    bus_off = false;
};

Fehlerzaehler betrieb_trec(uint32_t trec);

/* OPMOD, das ein Modus verlangt: normal ist Classic (6), im Format FD 0; die Schleifen haben fuer
 * beide Formate dasselbe. */
uint8_t     betrieb_opmod(CanModus modus, bool fd);
CanModus    betrieb_naechster(CanModus modus);
bool        betrieb_schleife(CanModus modus);
const char *betrieb_modus_name(CanModus modus);  /* JSON: normal, schleife_extern, schleife_intern */
const char *betrieb_modus_text(CanModus modus);  /* Kopf und CLI: Normal, Schleife extern, ... */
const char *betrieb_zustand_name(CanZustand zustand);
const char *betrieb_opmod_name(uint8_t opmod);   /* Wertetabelle zustand der DBC */

/* Erste zutreffende Regel: begin() gescheitert, Wechsel oder OPMOD 4 -> konfig;
 * Bus-Off -> bus_off; Warn- oder Passivbit, OPMOD 7 oder OPMOD ungleich Soll ->
 * eingeschraenkt; sonst normal. */
CanZustand betrieb_zustand(bool begin_ok, bool wechsel, uint8_t opmod, uint8_t soll_opmod, uint32_t trec);

enum class WechselPhase : uint8_t { stabil, konfig_warten, ziel_warten };

enum class WechselAktion : uint8_t {
    keine,
    konfig_anfordern,        /* OPMOD 4 anfordern, Senden und Polls aus */
    ziel_anfordern,          /* betrieb_opmod(ziel, ziel_fd) anfordern */
    fertig_ok,               /* modus = ziel, fd = ziel_fd; Senden und Polls an, Quittung ok */
    fertig_zeit,             /* bisherigen Modus im bisherigen Format erneut anfordern, Quittung zeit */
    abgelehnt_laeuft,        /* Quittung laeuft_schon */
    abgelehnt_nicht_bereit,  /* Quittung nicht_bereit */
};

struct ModusWechsel {
    WechselPhase phase                 = WechselPhase::stabil;
    CanModus     modus                 = CanModus::normal;
    CanModus     ziel                  = CanModus::normal;
    uint32_t     start_ms              = 0;
    uint32_t     phase_ms              = 0;
    uint32_t     befehl_nr             = 0;
    uint32_t     wechsel               = 0;  /* gelungene Wechsel des Modus, ohne den Anlauf */
    uint32_t     zeitueberschreitungen = 0;
    bool         anlauf                = false;  /* der laufende Wechsel ist der Anlauf im ersten Tick */
    bool         fd                    = false;  /* aktuelles Format (Stufe 3) */
    bool         ziel_fd               = false;
    uint32_t     format_wechsel        = 0;      /* gelungene Wechsel des Formats */
};

void wechsel_starten(ModusWechsel &wechsel, CanModus start, bool fd = false);
bool wechsel_laeuft(const ModusWechsel &wechsel);

/* Befehl can_modus: bereit = begin() gelungen; flut = Flut oder Nachlauf laeuft. Das Format bleibt. */
WechselAktion wechsel_befehl(ModusWechsel &wechsel, uint32_t nr, bool bereit, bool flut, uint32_t jetzt_ms);

/* Befehl can_format (Stufe 3): Modus bleibt, Format wird ziel_fd. faehig = FD-faehiger Build. Ist ziel_fd
 * schon das Format: fertig_ok ohne Wechsel -- der Aufrufer quittiert sofort. */
WechselAktion wechsel_format(ModusWechsel &wechsel, uint32_t nr, bool bereit, bool faehig, bool flut, bool ziel_fd,
                             uint32_t jetzt_ms);

/* Anlauf im ersten Tick: ueber Konfiguration zurueck in den aktuellen Modus -- leert die FIFOs, die sich
 * seit begin() in setup() gefuellt haben (docs/entwurf/stufe-2b.md, 16.2). Kein Befehl, keine
 * Quittung, zaehlt nicht als Wechsel. keine, wenn begin() scheiterte oder ein Wechsel laeuft. */
WechselAktion wechsel_anlauf(ModusWechsel &wechsel, bool bereit, uint32_t jetzt_ms);

/* Je Tick, solange der Wechsel laeuft, mit dem gelesenen OPMOD. */
WechselAktion wechsel_tick(ModusWechsel &wechsel, uint8_t opmod, uint32_t jetzt_ms);
