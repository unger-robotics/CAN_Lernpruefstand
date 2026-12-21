// Isolierter I2C-Leseversuch. Nur EIN 3V3-Modul am stromlos vorbereiteten Aufbau.
// Keine CAN-Firmware. Kein Akku, keine Zusatzplatine, kein Lastzweig.
// Schreibt nur den Registerzeiger. Kein Scan, keine Konfigurationsaenderung.
#include <Arduino.h>
#include <Wire.h>

#if !defined(PROBE_INA) || ((PROBE_INA != 0) && (PROBE_INA != 1))
#error "PlatformIO-Umgebung auswaehlen"
#endif

namespace {
constexpr int pinSda = PROBE_INA ? D0 : D4;
constexpr int pinScl = PROBE_INA ? D1 : D5;
constexpr uint8_t addr = PROBE_INA ? 0x40 : 0x48;
constexpr uint8_t regTest = PROBE_INA ? 0xFE : 0x01;
constexpr uint16_t referenz = PROBE_INA ? 0x5449 : 0x8583;
bool bereit = false;
uint32_t sollHz = 100000;

void lesen(uint8_t reg) {
    if (!bereit) {
        Serial.println("I2C inaktiv. Pins und Aufbau pruefen, dann neu starten.");
        return;
    }
    Wire.beginTransmission(addr);
    const auto geschrieben = Wire.write(reg);
    const uint8_t error = Wire.endTransmission(false);
    if (geschrieben != 1 || error != 0) {
        Serial.printf("Zeiger nicht bereit, Status %u\n", unsigned(error));
        return;
    }
    // Im Arduino-ESP32-Kern 2.0.17 findet der kombinierte Zugriff hier statt.
    const size_t n = Wire.requestFrom(addr, size_t(2), true);
    if (n != 2 || Wire.available() < 2) {
        Serial.printf("Lesefehler, %u/2 Byte. ACK und Pins pruefen.\n", unsigned(n));
        return;
    }
    const int hi = Wire.read();
    const int lo = Wire.read();
    if (hi < 0 || lo < 0) {
        Serial.println("Lesefehler im Puffer.");
        return;
    }
    const unsigned raw = (unsigned(hi) << 8) | unsigned(lo);
    Serial.printf("Soll %lu Hz  Adresse 0x%02X  Register 0x%02X  Bytes %02X %02X  Rohwert %u",
                  (unsigned long)sollHz, unsigned(addr), unsigned(reg), unsigned(hi), unsigned(lo), raw);
    if (PROBE_INA && reg == 0x02) {
        Serial.printf("  VBUS %.5f V\n", raw * 0.00125);
    } else {
        Serial.printf("  Referenz %04X  %s\n", unsigned(referenz),
                      raw == referenz ? "passt" : "abweichend, Registerzustand pruefen");
    }
}
} // namespace

void setup() {
    Serial.begin(115200);
    bereit = Wire.begin(pinSda, pinScl, sollHz);
    if (bereit) Wire.setTimeOut(50);
    Serial.println(bereit ? "I2C bereit: h fuer Hilfe" : "I2C-Start fehlgeschlagen");
}

void loop() {
    const int k = Serial.read();
    if (k == '1' || k == '4') {
        const uint32_t hz = k == '1' ? 100000UL : 400000UL;
        if (bereit && Wire.setClock(hz)) {
            sollHz = hz;
            Serial.printf("SCL Soll %lu Hz\n", (unsigned long)sollHz);
        } else {
            Serial.println("Taktwechsel fehlgeschlagen.");
        }
    } else if (k == 'i') {
        lesen(regTest);
    } else if (k == 'v' && PROBE_INA) {
        lesen(0x02);
    } else if (k == 'h') {
        Serial.printf("%s   SDA GPIO%d   SCL GPIO%d   0x%02X\n",
                      PROBE_INA ? "INA226" : "ADS1115", pinSda, pinScl, unsigned(addr));
        Serial.println("1 = 100 kHz, 4 = 400 kHz, i = einmal Referenzregister lesen");
        if (PROBE_INA) Serial.println("v = einmal VBUS lesen (Register 02)");
    }
    delay(2);
}
