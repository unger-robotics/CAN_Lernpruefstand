/* task_anwendung -- Schnittstelle: anwendung.h. Nur Target. */
#include "anwendung.h"

#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

#include "../hal/led_pwm.h"
#include "../hal/taster_gpio.h"
#include "../hal/weckruf.h"
#include "../hal/zeit.h"
#include "../konfig/knoten.h"

#if CAN_AKTIV
#include "can_knoten.h"
#endif

static Zustand      z;                /* gehoert task_anwendung */
static TaskHandle_t handle = nullptr;

/* Quittungen dieses Ticks; gesendet werden sie erst nach dem Snapshot, damit
 * task_http danach schon die Wirkung liest. */
struct OffeneQuittung {
    uint32_t nr;
    Ergebnis ergebnis;
};
static OffeneQuittung offen[BEFEHLE_ANZAHL + 1];
static uint32_t       offen_anzahl = 0;

static void quittung_merken(uint32_t nr, Ergebnis ergebnis)
{
    if (nr == 0 || offen_anzahl >= sizeof(offen) / sizeof(offen[0])) {
        return;
    }
    offen[offen_anzahl++] = {nr, ergebnis};
}

void anwendung_led_ausgeben(Zustand &zustand, uint32_t jetzt_ms)
{
    if (zustand.led.generation == zustand.led_geschrieben) {
        return;
    }
    zustand.led_geschrieben = zustand.led.generation;
    led_pwm_schreiben(zustand.led.tastgrad);
    zustand.pegel_faellig_ms = jetzt_ms + PEGEL_NACHLAUF_MS;
    ++zustand.aenderung_nr;
}

/* ledcRead() meldet den laufenden Tastgrad, und der wechselt erst mit der
 * naechsten PWM-Periode nach dem Schreiben (hal/led_pwm.h) -- bei 1 kHz bis zu
 * 1 ms spaeter. Deshalb je Tick lesen und den Live-Push anstossen, sobald er
 * wechselt: hoechstens einmal je Schaltung. */
static void tastgrad_lesen()
{
    const uint32_t gelesen = led_pwm_lesen();
    if (gelesen != z.tastgrad_gelesen) {
        z.tastgrad_gelesen = gelesen;
        ++z.aenderung_nr;
    }
}

static void pegel_anfordern(uint32_t jetzt_ms)
{
    pegel_auftrag_senden(pegel_auftrag_aus(z.led));
    z.pegel_laeuft     = true;
    z.pegel_auftrag_ms = jetzt_ms;
}

static void pegel_quittieren(Ergebnis ergebnis)
{
    quittung_merken(z.pegel_befehl_nr, ergebnis);
    z.pegel_befehl_nr = 0;
}

static void befehl_ausfuehren(const Befehl &befehl, uint32_t jetzt_ms)
{
    switch (befehl.typ) {
    case BefehlTyp::led_umschalten:
        led_umschalten(z.led, befehl.quelle, jetzt_ms);
        anwendung_led_ausgeben(z, jetzt_ms);
        quittung_merken(befehl.nr, Ergebnis::ok);
        return;
    case BefehlTyp::blinken:
        if (!blinken_starten(z.led, befehl.wert, jetzt_ms)) {
            quittung_merken(befehl.nr, Ergebnis::laeuft_schon);
            return;
        }
        anwendung_led_ausgeben(z, jetzt_ms);
        quittung_merken(befehl.nr, Ergebnis::ok);
        return;
    case BefehlTyp::hell:
        hell_setzen(z.led, befehl.wert, jetzt_ms);
        anwendung_led_ausgeben(z, jetzt_ms);
        quittung_merken(befehl.nr, Ergebnis::ok);
        return;
    case BefehlTyp::frequenz: {
        /* Liefert der Treiber 0, gilt die alte Frequenz; den Tastgrad schreibt
         * led_setzen() in beiden Faellen neu, statt sich aufs Register zu verlassen. */
        const uint32_t        alt    = z.led.pwm_hz;
        const FrequenzWechsel wechsel = frequenz_bewerten(alt, led_pwm_frequenz(befehl.wert));
        if (wechsel.zurueckstellen) {
            led_pwm_frequenz(alt);
        }
        z.led.pwm_hz = wechsel.pwm_hz;
        led_setzen(z.led, z.led.soll, z.led.quelle, jetzt_ms);
        anwendung_led_ausgeben(z, jetzt_ms);
        quittung_merken(befehl.nr, wechsel.ok ? Ergebnis::ok : Ergebnis::treiber);
        return;
    }
    case BefehlTyp::pegel_messen:
        /* Wie frueher `s` und /api/pegel: nur der Blinktest verhindert die Probe. */
        if (blinkt(z.led)) {
            quittung_merken(befehl.nr, Ergebnis::laeuft_schon);
            return;
        }
        if (z.pegel_befehl_nr != 0) {
            pegel_quittieren(Ergebnis::zeit); /* der aeltere wartet nicht mehr */
        }
        z.pegel_befehl_nr = befehl.nr;
        if (!z.pegel_laeuft) {
            pegel_anfordern(jetzt_ms);
        }
        return;
    case BefehlTyp::dashboard_offen:
        z.dashboard_offen = befehl.wert != 0;
        return;
    case BefehlTyp::can_modus:
    case BefehlTyp::can_format:
#if CAN_FD
    case BefehlTyp::can_zug:
#endif
    case BefehlTyp::flut: {
#if CAN_AKTIV
        Ergebnis ergebnis = Ergebnis::ok;
        if (can_knoten_befehl(z, befehl, jetzt_ms, ergebnis)) {
            quittung_merken(befehl.nr, ergebnis);
        }
#else
        quittung_merken(befehl.nr, Ergebnis::nicht_bereit); /* solo kennt kein CAN */
#endif
        return;
    }
    }
}

/* Automat 6.3: Ergebnis uebernehmen oder verwerfen, Zeitlimit, dann die
 * selbsttaetige Probe -- mit denselben Bedingungen wie frueher pegel_bearbeiten(). */
static void pegel_bearbeiten(uint32_t jetzt_ms)
{
    Pegelprobe probe;
    if (pegel_ergebnis_holen(probe)) {
        if (!z.pegel_laeuft) {
            ++z.pegel_verworfen; /* kam nach dem Zeitlimit */
        } else if (probe.generation == z.led.generation) {
            z.pegel_laeuft = false;
            laufzeit_diag(z.lauf, probe.dauer_us);
            probe.nr           = ++z.pegel_nr;
            z.pegel            = probe;
            z.pegel_faellig_ms = probe.t_ms + PEGEL_INTERVALL_MS;
            pegel_quittieren(Ergebnis::ok);
        } else {
            z.pegel_laeuft = false; /* D0 hat sich im Fenster geaendert */
            laufzeit_diag(z.lauf, probe.dauer_us);
            ++z.pegel_verworfen;
            if (z.pegel_befehl_nr != 0) {
                if (blinkt(z.led)) {
                    pegel_quittieren(Ergebnis::laeuft_schon);
                } else {
                    pegel_anfordern(jetzt_ms);
                }
            }
        }
    } else if (z.pegel_laeuft && jetzt_ms - z.pegel_auftrag_ms >= PEGEL_ZEITLIMIT_MS) {
        z.pegel_laeuft = false;
        ++z.pegel_zeitueberschreitung;
        pegel_quittieren(Ergebnis::zeit);
    }

    if (z.pegel_laeuft || !z.dashboard_offen || blinkt(z.led) || entprellung_offen(z.taster, jetzt_ms)) {
        return;
    }
    if (static_cast<int32_t>(jetzt_ms - z.pegel_faellig_ms) < 0) {
        return;
    }
    pegel_anfordern(jetzt_ms);
}

static void taster_bearbeiten(uint32_t jetzt_ms)
{
    z.pad_high          = taster_pad_high();
    z.rohflanken        = taster_rohflanken();
    const bool   roh    = TASTER_AKTIV_LOW ? !z.pad_high : z.pad_high;
    const Flanke flanke = taster_tick(z.taster, roh, jetzt_ms, z.rohflanken);
    if (flanke == Flanke::keine) {
        return;
    }
    ++z.aenderung_nr; /* neues Ereignis in der Prell-Historie */

    const TasterEreignis &ereignis = taster_letztes(z.taster);
    LogSatz               satz;
    satz.t_ms = ereignis.t_ms;
    satz.b    = ereignis.rohflanken;
    if (flanke == Flanke::gedrueckt) {
#if CAN_AKTIV
        /* Stufe 2 (LFA-03): der Druck schaltet die LED des Partners, nicht die eigene --
         * in der Schleife kommt er ueber CAN doch bei der eigenen an, Quelle can. */
        can_knoten_druck(z, jetzt_ms, satz);
        satz.a = z.taster.betaetigungen;
#else
        /* Jeder Druck schaltet um -- dieselbe Wirkung wie `l` und der Knopf im
         * Dashboard. Ein laufender Blinktest endet vorher. */
        led_umschalten(z.led, Quelle::taster, jetzt_ms);
        anwendung_led_ausgeben(z, jetzt_ms);
        satz.typ = LogTyp::taster_gedrueckt;
        satz.a   = z.taster.betaetigungen;
        satz.c   = z.led.soll ? 1 : 0;
#endif
    } else {
        satz.typ = LogTyp::taster_losgelassen;
        satz.a   = ereignis.dauer_ms;
    }
    if (!log_ablegen(satz)) {
        ++z.log_verworfen;
    }
}

static void task_anwendung(void *)
{
    weckruf_starten(); /* eingerichtet hat setup(); hier nur die Task merken und den Alarm freigeben */
    for (;;) {
        const Weckruf  weckruf  = weckruf_warten();
        const uint32_t start_us = zeit_us();
        const uint32_t jetzt_ms = zeit_ms();
        laufzeit_tick(z.lauf, start_us, jetzt_ms, weckruf.gewartet, weckruf.zeitlimit);
#if CAN_AKTIV
        can_knoten_empfangen(z, jetzt_ms); /* Schritt 1 (Auftrag 5.3) */
#endif

        Befehl befehl;
        for (size_t i = 0; i < BEFEHLE_ANZAHL && befehl_holen(befehl); ++i) {
            befehl_ausfuehren(befehl, jetzt_ms);
        }
        taster_bearbeiten(jetzt_ms);
        blinken_bearbeiten(z.led, jetzt_ms);
        anwendung_led_ausgeben(z, jetzt_ms);
        pegel_bearbeiten(jetzt_ms);
#if CAN_AKTIV
        uint32_t can_nr       = 0;
        Ergebnis can_ergebnis = Ergebnis::ok;
        if (can_knoten_verwalten(z, jetzt_ms, can_nr, can_ergebnis)) {
            quittung_merken(can_nr, can_ergebnis);
        }
#endif
        tastgrad_lesen();

        z.t_ms = jetzt_ms;
        laufzeit_arbeit(z.lauf, zeit_us() - start_us);
        snapshot_schreiben(z);
        for (uint32_t i = 0; i < offen_anzahl; ++i) {
            quittung_senden(offen[i].nr, offen[i].ergebnis);
        }
        offen_anzahl = 0;
    }
}

void anwendung_starten(const Zustand &start)
{
    z = start;
    snapshot_schreiben(z);
    xTaskCreatePinnedToCore(task_anwendung, "anwendung", ANWENDUNG_STACK_BYTE, nullptr,
                            ANWENDUNG_PRIO, &handle, ANWENDUNG_CORE);
}

uint32_t anwendung_stack_frei()
{
    return handle != nullptr ? uxTaskGetStackHighWaterMark(handle) : 0;
}
