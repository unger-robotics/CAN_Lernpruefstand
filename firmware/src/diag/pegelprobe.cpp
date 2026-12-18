/* Pegelprobe an D0 -- Schnittstelle: pegelprobe.h. Nur Target. */
#include "pegelprobe.h"

#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

#include <cmath>

#include "../konfig/pins.h"

static TaskHandle_t handle = nullptr;

uint32_t pegel_perioden(uint32_t hz)
{
    const uint32_t perioden = MESS_FENSTER_MS * hz / 1000;
    return perioden == 0 ? 1 : perioden;
}

/* D0 ist als Ausgang zugleich lesbar (hal/led_pwm). Unter der PWM sagt ein
 * einzelner Lesewert nichts: die Schleife tastet D0 ganze Perioden lang ab und
 * zaehlt, wie oft das Pad auf LED_AN liegt. Sie laeuft nicht im Takt der PWM,
 * die Proben verteilen sich so ueber die Periode. Weicht der Anteil vom Soll ab,
 * zieht aussen etwas gegen den Treiber -- ein Kurzschluss etwa. */
Pegelprobe pegel_messen(const PegelAuftrag &auftrag)
{
    Pegelprobe p;
    p.hz           = auftrag.hz;
    p.perioden     = pegel_perioden(p.hz);
    p.fenster_us   = static_cast<uint32_t>(1000000ULL * p.perioden / p.hz);
    p.led_soll     = auftrag.led_soll;
    p.soll_prozent = auftrag.soll_prozent;
    p.generation   = auftrag.generation;

    const uint32_t start  = micros();
    uint32_t       vorher = start;
    for (;;) {
        const uint32_t jetzt = micros();
        if (jetzt - start >= p.fenster_us) {
            break;
        }
        if (jetzt - vorher > p.luecke_max_us) {
            p.luecke_max_us = jetzt - vorher;
        }
        vorher = jetzt;
        ++p.proben;
        if (digitalRead(PIN_LED) == LED_AN) {
            ++p.auf_an;
        }
    }

    p.dauer_us    = micros() - start;
    p.t_ms        = millis();
    p.d1_high     = digitalRead(PIN_TASTER) == HIGH;
    p.gueltig     = p.proben > 0;
    p.ist_prozent = p.gueltig ? 100.0 * p.auf_an / p.proben : 0.0;
    p.ok          = p.gueltig && std::fabs(p.ist_prozent - p.soll_prozent) <= TOLERANZ_PP;
    return p;
}

static void task_diag(void *)
{
    for (;;) {
        PegelAuftrag auftrag;
        pegel_auftrag_warten(auftrag);
        pegel_ergebnis_senden(pegel_messen(auftrag));
    }
}

void pegel_task_starten()
{
    xTaskCreatePinnedToCore(task_diag, "diag", DIAG_STACK_BYTE, nullptr, DIAG_PRIO, &handle,
                            DIAG_CORE);
}

uint32_t pegel_stack_frei()
{
    return handle != nullptr ? uxTaskGetStackHighWaterMark(handle) : 0;
}
