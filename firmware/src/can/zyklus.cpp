/* Zyklussender -- Schnittstelle und Automat: zyklus.h. */
#include "zyklus.h"

#include "../konfig/parameter.h"
#include "generiert/lab_can.h"

namespace {

/* Reihenfolge wie Slot. Versatz = GenMsgStartDelayTime, Abstand = GenMsgDelayTime
 * der DBC; die Diagnose steht nicht in der DBC. */
constexpr SlotPlan PLAN[] = {
    {LAB_CAN_A_PING_CYCLE_TIME_MS, 0, 0},
    {LAB_CAN_A_LED_BEFEHL_CYCLE_TIME_MS, 10, ZYKLUS_ABSTAND_MS},
    {LAB_CAN_A_TASTER_CYCLE_TIME_MS, 20, ZYKLUS_ABSTAND_MS},
    {LAB_CAN_A_LED_STATUS_CYCLE_TIME_MS, 30, ZYKLUS_ABSTAND_MS},
    {LAB_CAN_A_HEARTBEAT_CYCLE_TIME_MS, 40, 0},
    {LAB_CAN_A_FEHLER_CYCLE_TIME_MS, 50, ZYKLUS_ABSTAND_MS},
    {CAN_DIAGNOSE_MS, CAN_DIAGNOSE_VERSATZ_MS, 0},
    {LAB_CAN_A_DIAGNOSE_CYCLE_TIME_MS, 60, 0},
};
constexpr size_t SLOTS = static_cast<size_t>(Slot::anzahl);

/* Rang 3 vor Rang 4 (docs/entwurf/stufe-2a.md, 4.3). */
constexpr Faellig RANGFOLGE[] = {Faellig::raster, Faellig::aenderung};

static_assert(sizeof(PLAN) / sizeof(PLAN[0]) == SLOTS, "PLAN wie Slot");

size_t index(Slot slot)
{
    const size_t i = static_cast<size_t>(slot);
    return i < SLOTS ? i : 0;
}

bool erreicht(uint32_t jetzt_ms, uint32_t ziel_ms)
{
    return static_cast<int32_t>(jetzt_ms - ziel_ms) >= 0;
}

/* Wie lange eine faellige Aenderung schon wartet: ab dem Tick nach dem Ausloeser, aber
 * nicht, bevor der Mindestabstand zur letzten Aenderungssendung um ist. */
uint32_t aenderung_wartet_ms(const SlotStand &s, const SlotPlan &p, uint32_t jetzt_ms)
{
    const uint32_t seit_ab = jetzt_ms - s.aenderung_ab_ms;
    if (!s.je_geaendert) {
        return seit_ab;
    }
    const uint32_t seit_abstand = jetzt_ms - s.letzte_aenderung_ms - p.abstand_ms;
    return seit_abstand < seit_ab ? seit_abstand : seit_ab;
}

} // namespace

const SlotPlan &zyklus_plan(Slot slot)
{
    return PLAN[index(slot)];
}

void zyklus_starten(Zyklus &z, uint32_t jetzt_ms)
{
    for (size_t i = 0; i < SLOTS; ++i) {
        const bool offen          = z.slot[i].aenderung;
        z.slot[i]                 = SlotStand{};
        z.slot[i].naechst_ms      = jetzt_ms + PLAN[i].versatz_ms;
        z.slot[i].aenderung       = offen;
        z.slot[i].aenderung_ab_ms = jetzt_ms;
    }
    z.pausiert      = false;
    z.heartbeat_aus = false;
}

void zyklus_tick_beginnen(Zyklus &z)
{
    z.tick = ZyklusTick{};
}

void zyklus_empfangen(Zyklus &z, uint32_t rahmen)
{
    z.tick.rx += rahmen;
}

void zyklus_sendung(Zyklus &z)
{
    ++z.tick.tx;
    ++z.tick.belegt;
}

void zyklus_runde(Zyklus &z)
{
    z.tick.ruhig = z.tick.rx == 0 && z.tick.tx == 0;
}

void zyklus_aendern(Zyklus &z, Slot slot, uint32_t jetzt_ms)
{
    SlotStand &s = z.slot[index(slot)];
    if (s.aenderung) {
        return; /* schon offen: die Schranke zaehlt ab der ersten */
    }
    s.aenderung       = true;
    s.aenderung_ab_ms = jetzt_ms + 1; /* nicht im Tick des Ausloesers */
}

Faellig zyklus_faellig(const Zyklus &z, Slot slot, uint32_t jetzt_ms)
{
    if (z.pausiert || (slot == Slot::heartbeat && z.heartbeat_aus) || (slot == Slot::diagnose_fd && !z.fd)
        || z.tick.belegt >= CAN_TX_JE_TICK) {
        return Faellig::nein;
    }
    const size_t     i         = index(slot);
    const SlotStand &s         = z.slot[i];
    const SlotPlan  &p         = PLAN[i];
    const bool       raster    = p.periode_ms != 0 && erreicht(jetzt_ms, s.naechst_ms);
    const bool       aenderung = s.aenderung && erreicht(jetzt_ms, s.aenderung_ab_ms)
                           && (!s.je_geaendert || jetzt_ms - s.letzte_aenderung_ms >= p.abstand_ms);
    /* Schranke: wer ZYKLUS_WEICHEN_MAX_MS gewichen ist, braucht keinen ruhigen Tick mehr. */
    const bool darf = z.tick.ruhig || (raster && jetzt_ms - s.naechst_ms >= ZYKLUS_WEICHEN_MAX_MS)
                      || (aenderung && aenderung_wartet_ms(s, p, jetzt_ms) >= ZYKLUS_WEICHEN_MAX_MS);
    if (!darf) {
        return Faellig::nein;
    }
    if (raster) {
        return Faellig::raster;
    }
    return aenderung ? Faellig::aenderung : Faellig::nein;
}

bool zyklus_naechster(const Zyklus &z, uint32_t jetzt_ms, Slot &slot)
{
    for (const Faellig rang : RANGFOLGE) {
        for (size_t i = 0; i < SLOTS; ++i) {
            if (zyklus_faellig(z, static_cast<Slot>(i), jetzt_ms) == rang) {
                slot = static_cast<Slot>(i);
                return true;
            }
        }
    }
    return false;
}

void zyklus_gesendet(Zyklus &z, Slot slot, uint32_t jetzt_ms)
{
    const size_t i = index(slot);
    SlotStand   &s = z.slot[i];
    if (s.aenderung) {
        s.aenderung           = false; /* auch aus dem Raster: der Rahmen traegt den neuen Zustand */
        s.je_geaendert        = true;
        s.letzte_aenderung_ms = jetzt_ms;
    }
    if (PLAN[i].periode_ms != 0 && erreicht(jetzt_ms, s.naechst_ms)) {
        s.naechst_ms += PLAN[i].periode_ms;
        if (erreicht(jetzt_ms, s.naechst_ms)) {
            s.naechst_ms = jetzt_ms + PLAN[i].periode_ms; /* weit zurueck: neu aufsetzen */
        }
    }
    if (slot == Slot::diagnose) {
        ++z.tick.belegt; /* kein Rahmen, aber SPI wie ein Sendeauftrag (Entwurf 4.3) */
    }
}

uint32_t zyklus_frei(const Zyklus &z)
{
    return z.tick.belegt < CAN_TX_JE_TICK ? CAN_TX_JE_TICK - z.tick.belegt : 0;
}

uint32_t flut_soll(uint32_t start_ms, uint32_t jetzt_ms)
{
    const uint32_t vergangen = jetzt_ms - start_ms;
    const uint32_t gedeckelt = vergangen > FLUT_DAUER_MS ? FLUT_DAUER_MS : vergangen;
    return gedeckelt * FLUT_HZ / 1000U;
}
