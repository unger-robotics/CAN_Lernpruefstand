/* Zeitquelle -- Schnittstelle: zeit.h. */
#include "zeit.h"

#include <Arduino.h>

uint32_t zeit_ms()
{
    return millis();
}

uint32_t zeit_us()
{
    return micros();
}
