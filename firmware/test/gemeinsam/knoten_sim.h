/* Bausteine der Host-Simulation des Zyklussenders -- geteilt von test_zyklus (ein Knoten in der
 * Schleife, docs/entwurf/stufe-2a.md, 4.3) und test_zwei_knoten (zwei Knoten am Bus,
 * docs/entwurf/stufe-2b.md, 9.3).
 *
 * Kein Test: das Verzeichnis beginnt nicht mit test_, PlatformIO baut es nicht als Suite. Nur
 * Header, alles inline.
 *
 * Rahmen:  was ein Knoten sendet. befehl_neu ist der Befehl bei Druck (Rang 2) -- der Empfaenger
 *          schaltet und quittiert; befehl ist die zyklische Wiederholung und bleibt ohne Antwort.
 * Offen:   welche Aenderung gemeldet und noch nicht gesendet ist, seit wann -- damit die Tests
 *          pruefen, wie lange eine Sendung wartet.
 */
#pragma once

#include <cstddef>
#include <cstdint>

#include "../../src/can/zyklus.h"

namespace sim {

inline constexpr size_t SLOTS = static_cast<size_t>(Slot::anzahl);

enum class Rahmen : uint8_t { befehl_neu, befehl, quittung, ping, pong, taster, led_status, heartbeat, fehler, diagnose };

inline Rahmen rahmen_von(Slot slot)
{
    switch (slot) {
    case Slot::ping:       return Rahmen::ping;
    case Slot::led_befehl: return Rahmen::befehl;
    case Slot::taster:     return Rahmen::taster;
    case Slot::led_status: return Rahmen::led_status;
    case Slot::heartbeat:   return Rahmen::heartbeat;
    case Slot::diagnose_fd: return Rahmen::diagnose;
    default:                return Rahmen::fehler; /* Slot::diagnose sendet keinen Rahmen */
    }
}

struct Offen {
    bool     offen[SLOTS] = {}; /* Aenderung gemeldet, noch nicht gesendet */
    uint32_t ab_ms[SLOTS] = {};
};

/* Wie app/can_knoten melden und fuer die Pruefung merken, ab wann die Aenderung wartet. */
inline void aendern(Offen &o, Zyklus &z, Slot slot, uint32_t t)
{
    const size_t i = static_cast<size_t>(slot);
    if (!o.offen[i]) {
        o.offen[i] = true;
        o.ab_ms[i] = t + 1;
    }
    zyklus_aendern(z, slot, t);
}

/* Wie lange Slot i im Tick t schon wartet: im Raster ab seinem Takt, als Aenderung ab dem Tick
 * nach dem Ausloeser; 0, wenn nichts ansteht -- auch fuer den Heartbeat in der Flut, dort ist er aus,
 * und fuer X_DIAGNOSE im Format Classic (Stufe 3). */
inline uint32_t wartet_ms(const Offen &o, const Zyklus &z, size_t i, uint32_t t)
{
    if ((static_cast<Slot>(i) == Slot::heartbeat && z.heartbeat_aus) || (static_cast<Slot>(i) == Slot::diagnose_fd && !z.fd)) {
        return 0;
    }
    int32_t       warten = 0;
    const int32_t raster = static_cast<int32_t>(t - z.slot[i].naechst_ms);
    if (zyklus_plan(static_cast<Slot>(i)).periode_ms != 0 && raster > warten) {
        warten = raster;
    }
    const int32_t aenderung = static_cast<int32_t>(t - o.ab_ms[i]);
    if (o.offen[i] && aenderung > warten) {
        warten = aenderung;
    }
    return static_cast<uint32_t>(warten);
}

} // namespace sim
