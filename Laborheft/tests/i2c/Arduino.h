#pragma once
// Kleine, rein lokale Testumgebung für I2C-Probe. Keine Hardwarezugriffe.
#include <cstddef>
#include <cstdint>
#include <cstdio>

constexpr int D0 = 1, D1 = 2, D4 = 5, D5 = 6;

struct Port {
    int k = -1;
    void begin(int) {}
    int read() {
        const int c = k;
        k = -1;
        return c;
    }
    void println(const char* x) { std::puts(x); }
    template<class... T>
    void printf(const char* fmt, T... t) { std::printf(fmt, t...); }
} Serial;

inline void delay(int) {}

