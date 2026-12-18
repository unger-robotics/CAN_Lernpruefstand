/* LED-Automat -- Schnittstelle und Automat: led_automat.h. */
#include "led_automat.h"

const char *quelle_name(Quelle quelle)
{
    switch (quelle) {
    case Quelle::start:   return "start";
    case Quelle::taster:  return "taster";
    case Quelle::befehl:  return "befehl";
    case Quelle::web:     return "dashboard";
    case Quelle::blinken: return "blinktest";
    case Quelle::can:     return "can";
    }
    return "?";
}

uint32_t tastgrad(uint32_t hell_prozent)
{
    const uint32_t leuchtet = PWM_PERIODE * hell_prozent / 100;
    const uint32_t high     = LED_AKTIV_LOW ? PWM_PERIODE - leuchtet : leuchtet;
    return high >= PWM_PERIODE ? PWM_PERIODE - 1 : high;
}

void led_setzen(LedZustand &led, bool an, Quelle quelle, uint32_t jetzt_ms)
{
    if (an != led.soll || quelle != led.quelle) {
        led.seit_ms = jetzt_ms;
    }
    led.soll     = an;
    led.quelle   = quelle;
    led.tastgrad = tastgrad(an ? led.hell_prozent : 0);
    ++led.generation;
}

void led_umschalten(LedZustand &led, Quelle quelle, uint32_t jetzt_ms)
{
    blinken_abbrechen(led, jetzt_ms);
    led_setzen(led, !led.soll, quelle, jetzt_ms);
}

void led_schalten(LedZustand &led, bool an, Quelle quelle, uint32_t jetzt_ms)
{
    blinken_abbrechen(led, jetzt_ms);
    led_setzen(led, an, quelle, jetzt_ms);
}

void hell_setzen(LedZustand &led, uint32_t prozent, uint32_t jetzt_ms)
{
    led.hell_prozent = prozent > 100 ? 100 : prozent;
    if (led.soll) {
        led_setzen(led, true, led.quelle, jetzt_ms);
    }
}

bool frequenz_erlaubt(uint32_t hz)
{
    for (const uint32_t stufe : PWM_STUFEN_HZ) {
        if (stufe == hz) {
            return true;
        }
    }
    return false;
}

FrequenzWechsel frequenz_bewerten(uint32_t alt_hz, uint32_t neu_hz)
{
    if (neu_hz != 0) {
        return {neu_hz, false, true};
    }
    return {alt_hz, alt_hz != 0, false};
}

bool blinkt(const LedZustand &led)
{
    return led.blink_rest > 0;
}

bool blinken_starten(LedZustand &led, uint32_t anzahl, uint32_t jetzt_ms)
{
    if (blinkt(led) || anzahl == 0) {
        return false;
    }
    led.blink_vorher        = led.soll;
    led.blink_vorher_quelle = led.quelle;
    led.blink_rest          = 2 * anzahl;
    led_setzen(led, true, Quelle::blinken, jetzt_ms);
    led.blink_schritt_ms = jetzt_ms;
    return true;
}

void blinken_bearbeiten(LedZustand &led, uint32_t jetzt_ms)
{
    if (!blinkt(led) || jetzt_ms - led.blink_schritt_ms < BLINK_MS) {
        return;
    }
    led.blink_schritt_ms = jetzt_ms;
    --led.blink_rest;
    if (led.blink_rest == 0) {
        led_setzen(led, led.blink_vorher, led.blink_vorher_quelle, jetzt_ms);
    } else {
        led_setzen(led, led.blink_rest % 2 == 0, Quelle::blinken, jetzt_ms);
    }
}

void blinken_abbrechen(LedZustand &led, uint32_t jetzt_ms)
{
    if (!blinkt(led)) {
        return;
    }
    led.blink_rest = 0;
    led_setzen(led, led.blink_vorher, led.blink_vorher_quelle, jetzt_ms);
}
