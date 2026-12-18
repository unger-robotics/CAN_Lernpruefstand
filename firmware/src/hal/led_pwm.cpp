/* LED an D0 ueber LEDC -- Schnittstelle: led_pwm.h. */
#include "led_pwm.h"

#include <Arduino.h>
#include <driver/rtc_io.h>
#include <soc/gpio_periph.h>

#include "../konfig/pins.h"

/* ledc_channel_config() stellt D0 auf reinen Ausgang; digitalRead() laese dann
 * nicht mehr das Pad. PIN_INPUT_ENABLE schaltet nur dessen Eingang zu und laesst
 * die PWM-Leitung in der GPIO-Matrix stehen. pinMode() taete das nicht: es
 * konfiguriert D0 ueber gpio_config() neu.
 *
 * Ein ADC-Zugriff einer vorher geflashten Firmware laesst D0 im RTC-IO-Mux; das
 * uebersteht den Reset ueber USB, und ledcAttachPin() setzt es nicht zurueck
 * (docs/entwurf/plus-optimierung.md, 3.1). rtc_gpio_deinit() holt das Pad an den
 * Digital-Mux zurueck -- einmal in setup(), ohne gpio_config(). */
uint32_t led_pwm_starten()
{
    const uint32_t hz = ledcSetup(PWM_KANAL, PWM_START_HZ, PWM_BITS);
    rtc_gpio_deinit(static_cast<gpio_num_t>(PIN_LED));
    ledcAttachPin(PIN_LED, PWM_KANAL);
    PIN_INPUT_ENABLE(GPIO_PIN_MUX_REG[PIN_LED]);
    return hz;
}

void led_pwm_schreiben(uint32_t tastgrad)
{
    ledcWrite(PWM_KANAL, tastgrad);
}

uint32_t led_pwm_lesen()
{
    return ledcRead(PWM_KANAL);
}

/* ledcChangeFrequency() stellt nur den Timer neu (esp32-hal-ledc.c); Pin-Matrix
 * und der Eingang von D0 bleiben. */
uint32_t led_pwm_frequenz(uint32_t hz)
{
    return ledcChangeFrequency(PWM_KANAL, hz, PWM_BITS);
}
