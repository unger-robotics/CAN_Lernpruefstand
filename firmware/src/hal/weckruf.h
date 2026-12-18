/* Weckruf -- ein Hardware-Timer weckt task_anwendung im Takt.
 *
 * Zweck:          der Takt von task_anwendung unabhaengig von den Systicks. Mit
 *                 xTaskDelayUntil startete die Task 500 us nach dem Systick von Core 0
 *                 und wartete nach mehr als 500 us Arbeit nicht mehr (docs/entwurf/
 *                 stufe-2a.md, 4.1). Der Alarm des Timers kommt alle TICK_MS; als Frist
 *                 der Arbeit gilt so die volle Periode (4.2).
 * Besitzer-Task:  setup() richtet ein, task_anwendung startet und wartet.
 *                 weckruf_einrichten() in setup(): Timer und Interrupt legen Speicher an,
 *                 nach setup() darf das nicht mehr sein (LNFA-08). setup() laeuft in
 *                 loopTask auf Core 1, der Interrupt liegt damit auf dem Kern von
 *                 task_anwendung. weckruf_starten() aus task_anwendung: merkt die Task
 *                 fuer die ISR und gibt den Alarm frei -- nur Register, kein Heap.
 * Schnittstelle:  ohne Arduino- und FreeRTOS-Typen. weckruf_einrichten() einmal vor dem
 *                 Anlegen von task_anwendung, weckruf_starten() einmal vor ihrem ersten
 *                 Tick, danach weckruf_warten() am Anfang jedes Ticks.
 * Zeitverhalten:  ISR konstant und im IRAM -- ein Flash-Zugriff haelt sie nicht auf;
 *                 weckruf_warten() blockiert bis zum naechsten Alarm, hoechstens
 *                 WECKRUF_ZEITLIMIT_MS.
 * Quellen:        cores/esp32/esp32-hal-timer.c (timerBegin, timerAttachInterruptFlag,
 *                 timerFnWrapper), esp32-hal-cpu.c:93 (malloc je APB-Rueckruf),
 *                 main.cpp:71 (loopTask auf ARDUINO_RUNNING_CORE, im Board 1);
 *                 ESP-IDF v4.4.7 components/driver/timer.c (timer_init :280
 *                 heap_caps_calloc, timer_isr_default), esp_intr_alloc.h:129,
 *                 intr_alloc.c:480 (heap_caps_malloc), freertos/tasks.c
 *                 (ulTaskGenericNotifyTake, ulTaskGenericNotifyValueClear).
 */
#pragma once

/* Wie ein Tick begann. */
struct Weckruf {
    bool gewartet  = true;   /* beim Eintritt stand noch kein Weckruf an */
    bool zeitlimit = false;  /* geweckt hat das Zeitlimit, nicht der Timer */
};

void    weckruf_einrichten();
void    weckruf_starten();
Weckruf weckruf_warten();
