/* Latenzverteilung -- Schnittstelle: latenz.h. */
#include "latenz.h"

#include <cstddef>

void verteilung_leeren(Verteilung &v)
{
    v = Verteilung{};
}

void verteilung_eintragen(Verteilung &v, uint32_t us)
{
    ++v.anzahl;
    if (us > v.max_us) {
        v.max_us = us;
    }
    const uint32_t i = us / LATENZ_FACH_US;
    if (i >= LATENZ_FAECHER) {
        ++v.ueberlauf;
        return;
    }
    if (v.fach[i] < UINT16_MAX) {
        ++v.fach[i];
    }
}

uint32_t verteilung_quantil_us(const Verteilung &v, uint32_t promille)
{
    if (v.anzahl == 0) {
        return 0;
    }
    const uint64_t teil = promille > 1000U ? 1000U : promille;
    uint64_t       rang = (static_cast<uint64_t>(v.anzahl) * teil + 999U) / 1000U;
    if (rang == 0) {
        rang = 1;
    }
    uint64_t summe = 0;
    for (size_t i = 0; i < LATENZ_FAECHER; ++i) {
        summe += v.fach[i];
        if (summe >= rang) {
            const uint32_t obergrenze = static_cast<uint32_t>((i + 1) * LATENZ_FACH_US);
            return obergrenze < v.max_us ? obergrenze : v.max_us;
        }
    }
    return v.max_us;
}
