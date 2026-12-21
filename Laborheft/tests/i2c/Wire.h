#pragma once
#include <cassert>

struct Bus {
    int n = 0, reg = -1, sent = 0, error = 0;
    uint32_t freq = 100000;
    bool begin(int sda, int scl, uint32_t hz) {
        assert(sda == (PROBE_INA ? 1 : 5));
        assert(scl == (PROBE_INA ? 2 : 6));
        assert(hz == 100000);
        return true;
    }
    bool setClock(uint32_t f) { freq = f; return true; }
    void setTimeOut(uint16_t t) { assert(t == 50); }
    void beginTransmission(uint8_t a) { assert(a == (PROBE_INA ? 0x40 : 0x48)); }
    size_t write(uint8_t r) { reg = r; return 1; }
    uint8_t endTransmission(bool stop) { assert(!stop); return error == 1; }
    size_t requestFrom(uint8_t address, size_t count, bool stop) {
        assert(address == (PROBE_INA ? 0x40 : 0x48) && count == 2 && stop);
        ++sent;
        n = 0;
        return error == 2 ? 0 : 2;
    }
    int available() { return 2; }
    int read() {
        const int value = reg == 2 ? 0x2580 : (PROBE_INA ? 0x5449 : 0x8583);
        return n++ ? (value & 255) : (value >> 8);
    }
} Wire;

