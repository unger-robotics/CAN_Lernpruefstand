/* Zyklussender -- Raster mit festem Versatz, Aenderungen, Rangfolge und Deckel je Tick.
 *
 * Zweck:          entscheidet je Tick, welche zyklische Nachricht faellig ist und ob sie in
 *                 diesem Tick hinaus darf (docs/entwurf/stufe-2a.md, 4.3 und 5.7):
 *                 - Raster (Rang 3): Versatz + n * Periode. Ein Slot, der weicht, kommt
 *                   beim naechsten Mal wieder am alten Versatz.
 *                 - Aenderung (Rang 4): fruehestens im Tick nach dem Ausloeser; zwischen
 *                   zwei Aenderungssendungen mindestens ZYKLUS_ABSTAND_MS (GenMsgDelayTime).
 *                   Eine zyklische Wiederholung kurz vorher verzoegert sie nicht.
 *                 - Beide nur in einem ruhigen Tick, der bis Schritt 5 nichts empfangen und
 *                   nichts gesendet hat; nach ZYKLUS_WEICHEN_MAX_MS Weichen auch sonst. Immer
 *                   nur, solange der Deckel CAN_TX_JE_TICK Platz hat, Raster vor Aenderung.
 *                 - Die Diagnose ist ein Slot ohne Rahmen und belegt einen Platz im Deckel.
 *                 - X_DIAGNOSE (64 Byte) ist Rang 3, aber nur im Format FD faellig
 *                   (docs/entwurf/stufe-3.md, 9).
 *                 Dazu der Takt der Flut (Rang 5, der Rest des Deckels).
 * Besitzer-Task:  task_anwendung.
 * Schnittstelle:  je Tick zyklus_tick_beginnen() in Schritt 1; zyklus_empfangen() und
 *                 zyklus_sendung() fuer jeden gelesenen und gesendeten Rahmen, auch fuer
 *                 Quittung, Pong und Befehl bei Druck -- Rang 1 und 2 stehen nicht im Plan
 *                 und gehen immer. zyklus_runde() am Anfang von Schritt 5, dann
 *                 zyklus_naechster() und nach jedem Slot zyklus_gesendet(), zuletzt
 *                 zyklus_frei() fuer die Flut. Zeit als Parameter, Vergleiche wrap-sicher.
 *                 Liegt ein Slot weit hinter seinem Raster (Pause, Flut), setzt die naechste
 *                 Sendung ihn neu auf -- verpasste Takte werden nicht nachgeholt.
 * Zeitverhalten:  konstant, je Aufruf von zyklus_naechster() hoechstens zwei Durchlaeufe
 *                 ueber die Slots.
 * Quellen:        Perioden aus LAB_CAN_*_CYCLE_TIME_MS (generiert); Versatz und Abstand wie
 *                 GenMsgStartDelayTime und GenMsgDelayTime der DBC -- tools/can_dbc_check.py
 *                 prueft dieselben Werte. Die Diagnose steht nicht in der DBC:
 *                 CAN_DIAGNOSE_MS und CAN_DIAGNOSE_VERSATZ_MS in konfig/parameter.h. Der
 *                 Versatz von X_DIAGNOSE steht nur in der DBC (60 ms), wie die der anderen.
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstddef>
#include <cstdint>

/* diagnose: CiTREC und OPMOD lesen -- kein Rahmen. diagnose_fd: X_DIAGNOSE, nur im Format FD. */
enum class Slot : uint8_t { ping, led_befehl, taster, led_status, heartbeat, fehler, diagnose, diagnose_fd, anzahl };

/* Ob und als was ein Slot in diesem Tick hinaus darf; raster (Rang 3) geht vor aenderung (Rang 4). */
enum class Faellig : uint8_t { nein, raster, aenderung };

struct SlotPlan {
    uint32_t periode_ms;
    uint32_t versatz_ms;
    uint32_t abstand_ms;  /* 0 = die Nachricht kennt keine Aenderungssendung */
};

struct SlotStand {
    uint32_t naechst_ms          = 0;  /* naechste zyklische Sendung */
    uint32_t aenderung_ab_ms     = 0;  /* Tick nach dem Ausloeser der offenen Aenderung */
    uint32_t letzte_aenderung_ms = 0;
    bool     aenderung           = false;
    bool     je_geaendert        = false;
};

/* Was der laufende Tick bisher gelesen und gesendet hat. */
struct ZyklusTick {
    uint32_t rx     = 0;      /* gelesene Rahmen */
    uint32_t tx     = 0;      /* gesendete Rahmen, alle Raenge */
    uint32_t belegt = 0;      /* Plaetze im Deckel: tx samt Diagnose */
    bool     ruhig  = false;  /* erst zyklus_runde() setzt es */
};

struct Zyklus {
    SlotStand  slot[static_cast<size_t>(Slot::anzahl)];
    ZyklusTick tick;
    bool       pausiert      = false;  /* Moduswechsel */
    bool       heartbeat_aus = false;  /* Flut: die Heartbeats sendet sie selbst */
    bool       fd            = false;  /* Format FD: diagnose_fd darf; zyklus_starten() laesst es stehen */
};

const SlotPlan &zyklus_plan(Slot slot);

/* Plan ab jetzt_ms neu; eine offene Aenderung bleibt stehen und darf ab jetzt_ms. */
void zyklus_starten(Zyklus &zyklus, uint32_t jetzt_ms);

/* Schritt 1, auch wenn der Empfang ausfaellt. */
void zyklus_tick_beginnen(Zyklus &zyklus);
void zyklus_empfangen(Zyklus &zyklus, uint32_t rahmen);
/* Je gelungene Sendung eines Rahmens, gleich welcher Rang. */
void zyklus_sendung(Zyklus &zyklus);
/* Anfang von Schritt 5: ruhig, wenn bis hier nichts gelesen und nichts gesendet wurde. */
void zyklus_runde(Zyklus &zyklus);

/* Aenderung melden; sie darf fruehestens ab jetzt_ms + 1. Eine offene bleibt, wie sie ist --
 * die Schranke zaehlt ab der ersten. */
void zyklus_aendern(Zyklus &zyklus, Slot slot, uint32_t jetzt_ms);

Faellig zyklus_faellig(const Zyklus &zyklus, Slot slot, uint32_t jetzt_ms);

/* Der naechste Slot, der hinaus darf: erst alle Raster, dann die Aenderungen, je in der
 * Folge von Slot. false, wenn keiner darf. */
bool zyklus_naechster(const Zyklus &zyklus, uint32_t jetzt_ms, Slot &slot);

/* Nach dem Slot, auch ohne Erfolg: der naechste Takt traegt denselben Zustand. Die Diagnose
 * belegt dabei ihren Platz im Deckel; Rahmen zaehlt zyklus_sendung(). */
void zyklus_gesendet(Zyklus &zyklus, Slot slot, uint32_t jetzt_ms);

/* So viele Plaetze laesst der Deckel in diesem Tick noch -- fuer die Flut. */
uint32_t zyklus_frei(const Zyklus &zyklus);

/* So viele Flut-Rahmen sollten seit start_ms gesendet sein: FLUT_HZ je Sekunde,
 * hoechstens FLUT_DAUER_MS lang. */
uint32_t flut_soll(uint32_t start_ms, uint32_t jetzt_ms);
