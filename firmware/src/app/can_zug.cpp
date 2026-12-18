/* Mitschnitt und Sende-Zug am Knoten -- Schnittstelle: can_zug.h. Nur Target, nur FD-faehige Builds. */
#include "../konfig/knoten.h"

#if CAN_FD

#include "can_zug.h"

#include <freertos/FreeRTOS.h>

#include "../diag/sendezug.h"
#include "../hal/can_mcp2518fd.h"
#include "../konfig/parameter.h"

namespace {

constexpr uint32_t SEQ_MASKE = 0x7FFFFF; /* SEQ[22:0] (DS20006027B, S. 68) */

portMUX_TYPE   sperre = portMUX_INITIALIZER_UNLOCKED; /* wie der Snapshot, app/zustand.cpp */
Mitschnitt     mitschnitt;                            /* task_anwendung, unter der Sperre */
ZugStand       zug;
StempelZaehler zaehler;
uint32_t       seq_letzte  = 0;
bool           seq_gueltig = false;
Mitschnitt     kopie; /* task_http */

void tef_eintragen(const CanStempel &s)
{
    if (seq_gueltig && ((seq_letzte + 1U) & SEQ_MASKE) != (s.seq & SEQ_MASKE)) {
        ++zaehler.seq_luecken;
    }
    seq_letzte  = s.seq;
    seq_gueltig = true;
    if (zug.laeuft && s.id == zug.id) {
        ++zug.tef;
    }
}

} // namespace

void can_zug_tef_holen()
{
    CanStempel     tef[CAN_TEF_JE_TICK];
    const uint32_t n_tef     = can_hal_tef_holen(tef, CAN_TEF_JE_TICK);
    const uint32_t ueberlauf = can_hal_tef_ueberlauf();
    portENTER_CRITICAL(&sperre);
    for (uint32_t i = 0; i < n_tef; ++i) {
        mitschnitt_eintragen(mitschnitt, tef[i]);
        tef_eintragen(tef[i]);
    }
    zaehler.tef_gelesen += n_tef;
    zaehler.tef_ueberlauf = ueberlauf;
    zaehler.mitschnitt    = mitschnitt.geschrieben;
    portEXIT_CRITICAL(&sperre);
}

void can_zug_empfangen(const CanFrame rahmen[], uint32_t n)
{
    const CanStempel *rx = can_hal_rx_stempel();
    portENTER_CRITICAL(&sperre);
    for (uint32_t i = 0; i < n; ++i) {
        mitschnitt_eintragen(mitschnitt, rx[i]);
        if (sendezug_kennung(rahmen[i].id)) {
            ++zaehler.zug_rx;
        }
    }
    zaehler.mitschnitt = mitschnitt.geschrieben;
    portEXIT_CRITICAL(&sperre);
}

Ergebnis can_zug_befehl(bool kurz, bool fd, bool bereit, uint32_t jetzt_ms)
{
    if (!bereit) {
        return Ergebnis::nicht_bereit;
    }
    Ergebnis ergebnis = Ergebnis::ok;
    portENTER_CRITICAL(&sperre);
    if (zug.wartet || zug.laeuft) {
        ergebnis = Ergebnis::laeuft_schon;
    } else {
        const uint32_t nr = zug.nr + 1;
        zug               = ZugStand{};
        zug.nr            = nr;
        zug.wartet        = true;
        zug.fd            = fd;
        zug.laenge        = kurz || !fd ? CAN_FRAME_CLASSIC_BYTE : CAN_FRAME_MAX_BYTE;
        zug.id            = sendezug_id(KNOTEN_NR);
        zug.start_ms      = jetzt_ms;
    }
    portEXIT_CRITICAL(&sperre);
    return ergebnis;
}

/* Den TBC vor dem Einreihen lesen: der erste SOF liegt danach, die Auswertung beginnt dort. */
void can_zug_tick(uint32_t jetzt_ms)
{
    if (zug.wartet) {
        if (jetzt_ms - zug.start_ms > CAN_ZUG_ZEITLIMIT_MS) {
            portENTER_CRITICAL(&sperre);
            zug.wartet = false;
            zug.zeit   = true;
            portEXIT_CRITICAL(&sperre);
            return;
        }
        const uint32_t t_us = can_hal_zeit();
        const uint32_t n    = can_hal_zug_senden(sendezug_frame(zug.id, zug.fd, zug.laenge), CAN_ZUG_RAHMEN);
        if (n == 0) {
            return; /* Sende-FIFO nicht leer: im naechsten Tick wieder */
        }
        portENTER_CRITICAL(&sperre);
        zug.wartet       = false;
        zug.laeuft       = true;
        zug.gesendet     = n;
        zug.t_auftrag_us = t_us;
        zug.start_ms     = jetzt_ms;
        zaehler.zug_tx += n;
        portEXIT_CRITICAL(&sperre);
        return;
    }
    if (zug.laeuft && (zug.tef >= zug.gesendet || jetzt_ms - zug.start_ms > CAN_ZUG_ZEITLIMIT_MS)) {
        portENTER_CRITICAL(&sperre);
        zug.zeit   = zug.tef < zug.gesendet;
        zug.laeuft = false;
        portEXIT_CRITICAL(&sperre);
    }
}

void can_zug_zuruecksetzen()
{
    portENTER_CRITICAL(&sperre);
    mitschnitt_leeren(mitschnitt);
    zaehler.mitschnitt = 0;
    seq_gueltig        = false;
    if (zug.wartet || zug.laeuft) {
        zug.wartet = false;
        zug.laeuft = false;
        zug.zeit   = true;
    }
    portEXIT_CRITICAL(&sperre);
}

void can_zug_lesen(ZugStand &z, StempelZaehler &zz)
{
    portENTER_CRITICAL(&sperre);
    z  = zug;
    zz = zaehler;
    portEXIT_CRITICAL(&sperre);
}

uint32_t can_zug_mitschnitt(MitschnittEintrag aus[], uint32_t max)
{
    portENTER_CRITICAL(&sperre);
    kopie = mitschnitt;
    portEXIT_CRITICAL(&sperre);
    return mitschnitt_ordnen(kopie, aus, max);
}

#endif
