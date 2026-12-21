#include <initializer_list>
#include "main.cpp"

int main() {
    setup();
    loop();
    for (int c : {'h', '1', 'i', '4', 'i'}) {
        Serial.k = c;
        loop();
    }
    assert(Wire.sent == 2 && Wire.freq == 400000);
    assert(Wire.reg == (PROBE_INA ? 0xFE : 1));
    Serial.k = 'v';
    loop();
    assert(Wire.sent == 2 + PROBE_INA);
    if (PROBE_INA) assert(Wire.reg == 2);

    // Wenn zwei Bytes fehlen, darf kein Messwert entstehen.
    Wire.error = 2;
    Serial.k = 'i';
    loop();
    assert(Wire.n == 0);

    // Nach einem Fehler beim Setzen des Zeigers entfällt der Lesezugriff.
    Wire.error = 1;
    Serial.k = 'i';
    loop();
    assert(Wire.sent == 3 + PROBE_INA);
}
