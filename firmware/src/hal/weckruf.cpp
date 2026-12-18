/* Weckruf -- Schnittstelle: weckruf.h. */
#include "weckruf.h"

#include <Arduino.h>
#include <esp_intr_alloc.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

#include "../konfig/parameter.h"

static TaskHandle_t geweckt = nullptr; /* setzt weckruf_starten() vor dem ersten Alarm */
static hw_timer_t  *timer   = nullptr; /* legt weckruf_einrichten() an */

/* Der Wrapper des Kerns gibt false zurueck und fordert keinen Taskwechsel an
 * (esp32-hal-timer.c:216-221); ohne portYIELD_FROM_ISR liefe task_anwendung erst los,
 * wenn Core 1 von sich aus den Scheduler ruft. Das Makro setzt nur eine Marke,
 * gewechselt wird beim Verlassen des Interrupts. */
static void IRAM_ATTR weckruf_isr()
{
    BaseType_t hoeher = pdFALSE;
    vTaskNotifyGiveFromISR(geweckt, &hoeher);
    portYIELD_FROM_ISR(hoeher);
}

/* Legt Speicher an: timer_init (timer.c:280), esp_intr_alloc (intr_alloc.c:480) und der
 * APB-Rueckruf des Kerns -- deshalb in setup(). Der Alarm bleibt aus (esp32-hal-timer.c:200),
 * die ISR laeuft also noch nicht. */
void weckruf_einrichten()
{
    /* 1 us je Zaehlschritt; die Timergruppe zaehlt im APB-Takt. timerBegin() startet
     * den Zaehler sofort, meldet aber keinen Fehler -- ohne Timer weckt das Zeitlimit
     * jeden Tick, und laufzeit zaehlt ihn. */
    const uint16_t teiler = static_cast<uint16_t>(getApbFrequency() / 1000000U);
    timer                 = timerBegin(WECKRUF_TIMER, teiler, true);
    if (timer == nullptr) {
        return;
    }
    /* ESP_INTR_FLAG_IRAM: sonst sperrt jeder Flash-Zugriff den Interrupt
     * (esp_intr_noniram_disable), und der Weckruf kaeme erst danach. */
    timerAttachInterruptFlag(timer, weckruf_isr, false, ESP_INTR_FLAG_IRAM);
}

/* Nur Register unter der Sperre der Timergruppe, kein Heap. geweckt steht, bevor der
 * erste Alarm die ISR ruft. */
void weckruf_starten()
{
    geweckt = xTaskGetCurrentTaskHandle();
    if (timer == nullptr) {
        return;
    }
    timerAlarmWrite(timer, TICK_MS * 1000U, true);
    timerWrite(timer, 0); /* der erste Alarm eine volle Periode nach jetzt */
    timerAlarmEnable(timer);
}

/* ulTaskNotifyValueClear() mit der Maske 0 liest den Zaehler, ohne zu loeschen -- ein
 * kritischer Abschnitt; ulTaskNotifyTake() ohne Wartezeit braeuchte zwei. pdTRUE
 * loescht beim Nehmen alle angesammelten Weckrufe: nach einem Ueberlauf folgt ein
 * Tick, keine Serie. */
Weckruf weckruf_warten()
{
    Weckruf weckruf;
    weckruf.gewartet  = ulTaskNotifyValueClear(nullptr, 0) == 0;
    weckruf.zeitlimit = ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(WECKRUF_ZEITLIMIT_MS)) == 0;
    return weckruf;
}
