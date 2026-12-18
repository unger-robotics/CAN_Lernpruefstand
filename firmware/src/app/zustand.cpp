/* Zustand und Kanaele -- Schnittstelle: zustand.h. Nur Target. */
#include "zustand.h"

#include <freertos/FreeRTOS.h>
#include <freertos/queue.h>
#include <freertos/task.h>

static QueueHandle_t befehle          = nullptr;
static QueueHandle_t pegel_auftraege  = nullptr;
static QueueHandle_t pegel_ergebnisse = nullptr;
static QueueHandle_t log_saetze       = nullptr;
static QueueHandle_t diag_posten      = nullptr;

/* Spinlock statt Mutex: der Leser task_http laeuft auf Core 0 und wird dort von
 * WLAN-Treiber und lwIP verdraengt. Haelt er einen Mutex, wartete der Tick so
 * lange; unter dem Spinlock wartet er hoechstens eine Kopie. */
static portMUX_TYPE snapshot_sperre = portMUX_INITIALIZER_UNLOCKED;
static Zustand      snapshot;

static TaskHandle_t empfaenger = nullptr;  /* wartet auf Quittungen -- task_http */
static uint32_t     befehl_nr  = 0;        /* schreibt nur task_http */
static uint32_t     verworfen  = 0;        /* schreibt nur task_http */

bool kanaele_anlegen()
{
    befehle          = xQueueCreate(BEFEHLE_ANZAHL, sizeof(Befehl));
    pegel_auftraege  = xQueueCreate(1, sizeof(PegelAuftrag));
    pegel_ergebnisse = xQueueCreate(1, sizeof(Pegelprobe));
    log_saetze       = xQueueCreate(LOG_ANZAHL, sizeof(LogSatz));
    diag_posten      = xQueueCreate(1, sizeof(DiagPost));
    return befehle != nullptr && pegel_auftraege != nullptr && pegel_ergebnisse != nullptr
           && log_saetze != nullptr && diag_posten != nullptr;
}

/* Die Quittung traegt (nr << 8) | ergebnis; nr hat deshalb 24 Bit und ist nie 0.
 * Eine Benachrichtigung mit fremder nr stammt von einem Befehl, dessen Wartezeit
 * schon abgelaufen war -- sie wird verworfen. */
Zustellung befehl_zustellen(BefehlTyp typ, Quelle quelle, uint32_t wert, uint32_t warten_ms,
                            Ergebnis &ergebnis)
{
    befehl_nr = (befehl_nr + 1) & 0xFFFFFFU;
    if (befehl_nr == 0) {
        befehl_nr = 1;
    }
    Befehl befehl;
    befehl.nr     = befehl_nr;
    befehl.typ    = typ;
    befehl.quelle = quelle;
    befehl.wert   = wert;

    empfaenger = xTaskGetCurrentTaskHandle();
    xTaskNotifyStateClear(nullptr);
    if (befehle == nullptr || xQueueSend(befehle, &befehl, 0) != pdTRUE) {
        ++verworfen;
        return Zustellung::voll;
    }

    const TickType_t start = xTaskGetTickCount();
    const TickType_t frist = pdMS_TO_TICKS(warten_ms);
    for (;;) {
        const TickType_t vergangen = xTaskGetTickCount() - start;
        if (vergangen >= frist) {
            return Zustellung::keine_antwort;
        }
        uint32_t quittung = 0;
        if (xTaskNotifyWait(0, 0xFFFFFFFFU, &quittung, frist - vergangen) != pdTRUE) {
            return Zustellung::keine_antwort;
        }
        if (quittung >> 8 == befehl.nr) {
            ergebnis = static_cast<Ergebnis>(quittung & 0xFFU);
            return Zustellung::quittiert;
        }
    }
}

bool befehl_melden(BefehlTyp typ, uint32_t wert)
{
    Befehl befehl;
    befehl.typ  = typ;
    befehl.wert = wert;
    if (befehle == nullptr || xQueueSend(befehle, &befehl, 0) != pdTRUE) {
        ++verworfen;
        return false;
    }
    return true;
}

uint32_t befehle_verworfen()
{
    return verworfen;
}

bool befehl_holen(Befehl &befehl)
{
    return befehle != nullptr && xQueueReceive(befehle, &befehl, 0) == pdTRUE;
}

void quittung_senden(uint32_t nr, Ergebnis ergebnis)
{
    const TaskHandle_t ziel = empfaenger;
    if (nr == 0 || ziel == nullptr) {
        return;
    }
    xTaskNotify(ziel, nr << 8 | static_cast<uint32_t>(ergebnis), eSetValueWithOverwrite);
}

void snapshot_schreiben(const Zustand &zustand)
{
    portENTER_CRITICAL(&snapshot_sperre);
    snapshot = zustand;
    portEXIT_CRITICAL(&snapshot_sperre);
}

void snapshot_lesen(Zustand &zustand)
{
    portENTER_CRITICAL(&snapshot_sperre);
    zustand = snapshot;
    portEXIT_CRITICAL(&snapshot_sperre);
}

uint32_t snapshot_aenderung_nr()
{
    portENTER_CRITICAL(&snapshot_sperre);
    const uint32_t nr = snapshot.aenderung_nr;
    portEXIT_CRITICAL(&snapshot_sperre);
    return nr;
}

void pegel_auftrag_senden(const PegelAuftrag &auftrag)
{
    xQueueOverwrite(pegel_auftraege, &auftrag);
}

void pegel_auftrag_warten(PegelAuftrag &auftrag)
{
    xQueueReceive(pegel_auftraege, &auftrag, portMAX_DELAY);
}

void pegel_ergebnis_senden(const Pegelprobe &probe)
{
    xQueueOverwrite(pegel_ergebnisse, &probe);
}

bool pegel_ergebnis_holen(Pegelprobe &probe)
{
    return pegel_ergebnisse != nullptr && xQueueReceive(pegel_ergebnisse, &probe, 0) == pdTRUE;
}

void diag_post_senden(const DiagPost &post)
{
    if (diag_posten != nullptr) {
        xQueueOverwrite(diag_posten, &post);
    }
}

bool diag_post_holen(DiagPost &post)
{
    return diag_posten != nullptr && xQueueReceive(diag_posten, &post, 0) == pdTRUE;
}

bool log_ablegen(const LogSatz &satz)
{
    return log_saetze != nullptr && xQueueSend(log_saetze, &satz, 0) == pdTRUE;
}

bool log_holen(LogSatz &satz)
{
    return log_saetze != nullptr && xQueueReceive(log_saetze, &satz, 0) == pdTRUE;
}
