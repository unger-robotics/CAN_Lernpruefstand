/* Bau-Kennung -- Schnittstelle: bau.h. Nur diese Datei haengt an bau_kennung.h: aendert sich die
 * Minute, uebersetzt nur sie neu. */
#include "bau.h"

#if __has_include("bau_kennung.h")
#include "bau_kennung.h"
#endif

#ifndef BAU_KENNUNG
#define BAU_KENNUNG "unbekannt       "
#endif

static const char KENNUNG[] = BAU_KENNUNG;
static_assert(sizeof(KENNUNG) == BAU_KENNUNG_ZEICHEN + 1, "BAU_KENNUNG: genau 16 Zeichen");

const char *bau_kennung()
{
    return KENNUNG;
}
