/* Testprogramm Seeed Studio XIAO ESP32S3 -- rote LED an D0, Taster an D1,
 * dazu ein Dashboard ueber WLAN.
 *
 * Beide sind massegeschaltet, also aktiv LOW:
 *
 *   3V3 --[3k9]--|>|-- D0            D0 = LOW   -> LED leuchtet
 *                LED                 D0 = HIGH  -> LED aus
 *
 *   3V3 --[10k]--+-- D1              offen      -> D1 = HIGH (externer Pull-up)
 *                `--o/ o-- GND       gedrueckt  -> D1 = LOW
 *                  Taster
 *
 * D0 laeuft als PWM (LEDC, 8 Bit). Startwerte 1 kHz und 50 %. Jeder Tastendruck
 * schaltet die LED um -- ebenso `l` und der Knopf im Dashboard. Leuchtanteil und
 * Frequenz stellt nur das Dashboard ein; jede Aenderung erreicht es sofort ueber
 * /api/live.
 *
 * Geprueft wird in dieser Reihenfolge, damit ein Fehler eindeutig bleibt:
 *   1. Chip     -- meldet sich das Board, stimmen Flash und PSRAM?
 *   2. Pull-up  -- haelt der externe Pull-up D1 gegen den internen Pull-down?
 *   3. Pegel    -- steht D1 in Ruhe auf HIGH, hat D0 seinen Soll-Tastgrad?
 *   4. LED      -- dreimal blinken, der Taster ist daran nicht beteiligt
 *   5. Taster   -- jeder Druck schaltet die LED um, Loslassen aendert nichts
 *   6. Prellen  -- Rohflanken (ISR) je entprellter Flanke
 *   7. WLAN     -- Heimnetz oder Access Point; das Dashboard liegt unter der
 *                  Adresse aus der Zeile "WLAN"
 *
 * Diese Datei ist nur der Start (docs/entwurf/architektur.md). setup() prueft und
 * meldet wie bisher der Reihe nach, dann entstehen drei Tasks:
 *
 *   task_anwendung  Core 1, Prio 4   1-ms-Takt vom Hardware-Timer: Befehle, Taster, LED, Snapshot (app/)
 *   task_diag       Core 1, Prio 1   Pegelprobe auf Auftrag (diag/)
 *   task_http       Core 0, Prio 2   WLAN, Webserver, Live-Push, CLI, Serial -- hier
 *
 * Zugang: src/zugang.h, gitignoriert, Vorlage src/konfig/zugang_vorlage.h
 * (make -C firmware zugang). Ohne die Datei bleibt das WLAN aus; einen
 * offenen Access Point gibt es nur mit AP_OFFEN_ERLAUBT.
 *
 * Bauen:   make -C firmware bauen
 * Flashen: make -C firmware flashen    (nie automatisch)
 */
#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

#include <cinttypes>

#include "app/anwendung.h"
#include "app/led_automat.h"
#include "app/zustand.h"
#include "cli/seriell.h"
#include "diag/pegelprobe.h"
#include "hal/led_pwm.h"
#include "hal/taster_gpio.h"
#include "hal/weckruf.h"
#include "konfig/knoten.h"
#include "konfig/parameter.h"
#include "log/log.h"
#include "net/http_api.h"
#include "net/sse.h"
#include "net/wlan.h"

#if CAN_AKTIV
#include "app/can_knoten.h"
#include "cli/seriell_can.h"
#endif

/* Alles, was blockieren darf. handleClient() kehrt ohne Client sofort zurueck und
 * mit wartendem Client nur mit yield() (WebServer.cpp:276-282, 316-341) -- das
 * gibt niedrigere Prioritaeten nicht frei. Ohne vTaskDelay verhungerte die
 * Idle-Task von CPU0, und der Task-Watchdog griffe nach 5 s. */
static void task_http(void *)
{
    for (;;) {
        wlan_bearbeiten(millis());
        cli_bearbeiten();
        http_bearbeiten();
        sse_bearbeiten(millis());
#if CAN_FD
        http_diag_post(millis()); /* X_DIAGNOSE (Stufe 3) */
#endif
        log_leeren();
        vTaskDelay(1);
    }
}

void setup()
{
    const bool kanaele = kanaele_anlegen();

    /* ledcAttachPin() uebernimmt den Tastgrad, den der Kanal gerade hat -- nach dem
     * Reset 0, also D0 LOW: die LED blitzt kurz auf, bis "aus" geschrieben ist. */
    Zustand start;
    start.led.pwm_hz = led_pwm_starten();
    led_setzen(start.led, false, Quelle::start, millis());
    anwendung_led_ausgeben(start, millis());

    /* Vor der ISR: sonst zaehlten die Flanken der Gegenprobe als Prellen. */
    start.pullup_gehalten = taster_pullup_pruefen();
    taster_isr_anmelden();
    http_einrichten();

    /* USB-CDC: ohne geoeffneten Monitor ginge der Kopf verloren. `s` holt ihn nach.
     * Das WLAN baut sich derweil schon auf. */
    Serial.begin(115200);
    wlan_starten(millis());
    const uint32_t beginn = millis();
    while (!Serial && millis() - beginn < USB_WARTEN_MS) {
        wlan_bearbeiten(millis());
        delay(10);
    }

    log_leeren();
    Serial.println();
#if CAN_FD
    Serial.printf("=== Knoten %s -- XIAO ESP32S3 mit MCP2518FD (CAN FD %" PRIu32 "/%" PRIu32 " kbit/s), LED an D0 (PWM), "
                  "Taster an D1, Dashboard ueber WLAN ===\n",
                  KNOTEN_ROLLE, CAN_FD_BITRATE / 1000, CAN_FD_BITRATE * CAN_FD_DATENFAKTOR / 1000);
#elif CAN_AKTIV
    Serial.printf("=== Knoten %s -- XIAO ESP32S3 mit MCP2518FD (CAN %" PRIu32 " kbit/s), LED an D0 (PWM), "
                  "Taster an D1, Dashboard ueber WLAN ===\n",
                  KNOTEN_ROLLE, CAN_BITRATE / 1000);
#else
    Serial.println("=== Testprogramm XIAO ESP32S3 -- LED an D0 (PWM), Taster an D1, aktiv LOW, "
                   "Dashboard ueber WLAN ===");
#endif
    cli_chip_ausgeben();
    wlan_ausgeben();
#if CAN_AKTIV
    /* begin() wartet einige 10 ms; die Zeile folgt direkt darauf. */
    can_knoten_starten(start, millis());
    cli_can_kopf_ausgeben(start.can.fehler_treiber, start.can.wechsel.modus, start.can.wechsel.fd);
#endif
    Serial.println();
    cli_pullup_ausgeben(start.pullup_gehalten);
    cli_pwm_ausgeben(start.led);

    Pegelprobe probe       = pegel_messen(pegel_auftrag_aus(start.led));
    probe.nr               = ++start.pegel_nr;
    start.pegel            = probe;
    start.pegel_faellig_ms = probe.t_ms + PEGEL_INTERVALL_MS;
    cli_pegel_ausgeben(probe);

    if (taster_roh_gedrueckt()) {
        Serial.println("WARNUNG: D1 steht beim Start auf LOW -- Taster gedrueckt oder D1 an GND?");
    }
    Serial.println();
    Serial.println("LED-Test: dreimal blinken ...");
    /* Wie vor dem Dashboard wartet setup() das Blinken ab; der Taster wird dabei
     * nicht ausgewertet, die ISR zaehlt weiter. */
    blinken_starten(start.led, BLINK_ANZAHL, millis());
    anwendung_led_ausgeben(start, millis());
    while (blinkt(start.led)) {
        const uint32_t jetzt = millis();
        blinken_bearbeiten(start.led, jetzt);
        anwendung_led_ausgeben(start, jetzt);
        wlan_bearbeiten(jetzt);
        delay(1);
    }
    Serial.println();
    cli_hilfe_ausgeben(start.led);
    Serial.println();
    if (!kanaele) {
        Serial.println("FEHLER: Queues nicht angelegt (Heap?) -- die Tasks starten nicht");
        return;
    }
    Serial.println("Bereit.");

    /* Erst jetzt: eine Task mit Prio 4 auf Core 1 verdraengte setup() sofort, und
     * zwei Schreiber auf Serial mischten ihre Zeilen. Der erste Snapshot steht vor
     * der ersten Task -- task_http liefe sonst auf Core 0 los und laese einen
     * leeren Zustand. */
    start.tastgrad_gelesen = led_pwm_lesen();
    snapshot_schreiben(start);
    xTaskCreatePinnedToCore(task_http, "http", HTTP_STACK_BYTE, nullptr, HTTP_PRIO, nullptr,
                            HTTP_CORE);
    pegel_task_starten();
    /* Timer und Interrupt legen Speicher an, nach setup() soll keiner mehr noetig sein
     * (LNFA-08). setup() laeuft in loopTask auf Core 1 -- der Interrupt landet so auf dem
     * Kern von task_anwendung (hal/weckruf.h). */
    weckruf_einrichten();
    anwendung_starten(start);
}

/* loopTask hat seine Arbeit mit setup() getan. vTaskDelete ist ohne Nebenwirkung:
 * ein serialEvent gibt es nicht, und loopTask ist beim Watchdog nicht angemeldet
 * (cores/esp32/main.cpp:40-53, :69). */
void loop()
{
    vTaskDelete(nullptr);
}
