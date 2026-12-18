/* Taster an D1 -- Schnittstelle: taster_gpio.h. */
#include "taster_gpio.h"

#include <Arduino.h>

#include "../konfig/pins.h"

static volatile uint32_t rohflanken = 0; /* schreibt nur die ISR */

static void IRAM_ATTR taster_isr()
{
    ++rohflanken;
}

/* Er ist schwach, der 10-kOhm-Widerstand haelt D1 dagegen auf HIGH; fehlt der
 * Widerstand, faellt D1 auf LOW. Endet mit INPUT, also ohne internen Widerstand. */
bool taster_pullup_pruefen()
{
    pinMode(PIN_TASTER, INPUT_PULLDOWN);
    delay(UMLADEN_MS);
    const bool gehalten = digitalRead(PIN_TASTER) == HIGH;
    pinMode(PIN_TASTER, INPUT);
    delay(UMLADEN_MS);
    return gehalten;
}

void taster_isr_anmelden()
{
    attachInterrupt(digitalPinToInterrupt(PIN_TASTER), taster_isr, CHANGE);
}

bool taster_pad_high()
{
    return digitalRead(PIN_TASTER) == HIGH;
}

bool taster_roh_gedrueckt()
{
    return digitalRead(PIN_TASTER) == TASTER_GEDRUECKT;
}

uint32_t taster_rohflanken()
{
    return rohflanken;
}
