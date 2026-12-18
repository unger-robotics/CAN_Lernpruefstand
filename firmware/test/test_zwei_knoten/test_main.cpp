/* Zwei gekoppelte Knoten auf dem Host: Zyklussender, Rangfolge und Deckel mit einem Partner am Bus
 * (docs/entwurf/stufe-2b.md, 4 und 9.3).
 *
 * Zwei Zyklen mit unabhaengigem Planstart. Je Index k rechnet erst A, dann B. Ein Rahmen, den ein
 * Knoten in Tick k sendet, kommt beim anderen in k + Verzug an -- getrennt fuer Schritt 1 bis 3
 * (Quittung, Pong, Befehl bei Druck) und fuer Schritt 5 (Raster, Aenderungen, Flut). Verzug (1,2)
 * ist die geteilte Lage: der andere liest die spaeten Rahmen eines Ticks zusammen mit den fruehen
 * des naechsten. Je Richtung (1,1), (1,2) und (2,2), also neun Kombinationen.
 *
 * Ein Druck auf A bei jedem Versatz 0-99 ms gegen den eigenen Plan, gegen jeden Planversatz von B
 * 0-99 ms; mit Flut von A, von B und von beiden ein kleineres Raster. Geprueft:
 * - der Deckel: je Tick hoechstens CAN_TX_JE_TICK Plaetze, Rang 1 und 2 darueber hinaus;
 * - keine Aenderung bleibt offen; ohne Flut wartet keine Sendung laenger als 4 ms, die Schranke
 *   greift also nie, und Empfangs- und Quittungstick senden nur Rang 1. Mit Flut wartet eine
 *   Sendung hoechstens einen Tick ueber die Schranke hinaus: dort darf sie, aber der Deckel kann
 *   schon voll sein -- mit der Schranke 4 ms hoechstens 5 ms (Entwurf 2b 16.1; mit 5 ms waren es 6);
 * - der Empfangstick von B (liest den Befehl): TX <= 2; RX <= 2 ohne geteilte Lage, sonst <= 3,
 *   mit Flut des Senders <= 4; ebenso der Quittungstick von A;
 * - die Flut hinkt je Tick hoechstens FLUT_RUECKSTAND_MAX hinter flut_soll().
 * Die Verteilungen der Rahmen je Tick gehen als Meldung aus (Entwurf 2b, "Gebaut").
 *
 * Format FD (Stufe 3): dazu X_DIAGNOSE je Sekunde als Rang 3 (docs/entwurf/stufe-3.md, 9 und 11). Damit
 * sie in die Fenster faellt, schwingen die Szenarien FD 1000 Ticks ein; es gelten dieselben Grenzen.
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include <cinttypes>
#include <cstdio>

#include "../../src/app/flut.h"
#include "../../src/can/zyklus.h"
#include "../../src/konfig/parameter.h"
#include "../gemeinsam/knoten_sim.h"

void setUp() {}
void tearDown() {}

namespace {

using sim::Rahmen;
using sim::SLOTS;

constexpr uint32_t START_MS        = 1000;
constexpr uint32_t EINSCHWINGEN    = 250;  /* Ticks vor dem ersten Druck: Plan und Flut laufen */
constexpr uint32_t EINSCHWINGEN_FD = 1000; /* Format FD: X_DIAGNOSE (Versatz 60 ms, 1 s) liegt dann in den Fenstern */
constexpr uint32_t FOLGE           = 60;   /* Ticks ab dem Druck */
constexpr size_t   UNTERWEGS_MAX   = 32;
constexpr size_t   RX_MAX          = 8;    /* Faecher der Verteilung */

/* Grenzen der Pruefung (Entwurf 2b, 9.3). */
constexpr uint32_t WARTEN_RUHIG_MS     = 4;                           /* ohne Flut, wie test_schleife */
constexpr uint32_t WARTEN_FLUT_MS      = 5; /* Schranke, dann ein voller Deckel; Vorgabe Jan 2026-09-16 (Entwurf 2b 16.1) */
constexpr uint32_t FLUT_RUECKSTAND_MAX = 2;

enum Flut : uint8_t { FLUT_KEINE = 0, FLUT_A = 1, FLUT_B = 2, FLUT_BEIDE = 3 };

struct Verzug {
    uint8_t frueh; /* Schritt 1 bis 3 */
    uint8_t spaet; /* Schritt 5 */
};

constexpr Verzug VERZUEGE[] = {{1, 1}, {1, 2}, {2, 2}};

struct Unterwegs {
    uint32_t ankunft = 0;
    Rahmen   rahmen  = Rahmen::fehler;
};

struct Knoten {
    Zyklus     z;
    sim::Offen offen;
    FlutStand  flut;
    Verzug     verzug;
    Unterwegs  aus[UNTERWEGS_MAX]; /* gesendet, beim anderen noch nicht gelesen */
    size_t     aus_n = 0;
};

struct Paar {
    Knoten k[2];
};

/* Was ein Tick gelesen und gesendet hat. */
struct TickZahl {
    uint32_t rx         = 0;
    uint32_t tx         = 0;
    uint32_t sofort     = 0; /* davon Rang 1 und 2 */
    uint32_t diagnosen  = 0; /* gelesene X_DIAGNOSE */
    bool     befehl_neu = false;
    bool     quittung   = false;
};

/* Ergebnis ueber alle Laeufe eines Szenarios. */
struct Statistik {
    uint32_t empfang[RX_MAX][3]  = {}; /* Empfangstick von B: [rx][tx] */
    uint32_t quittung[RX_MAX][3] = {}; /* Quittungstick von A */
    uint32_t warten_max_ms       = 0;
    uint32_t rueckstand_max      = 0;
    uint32_t laeufe              = 0;
    uint32_t diagnosen           = 0; /* in den Fenstern gelesen */
};

char ort[128];

void pruefen(bool bedingung, const char *was, uint32_t pv, uint8_t va, uint8_t vb, uint32_t dv, uint32_t t)
{
    if (bedingung) {
        return;
    }
    snprintf(ort, sizeof(ort), "%s -- Planversatz B %" PRIu32 ", Verzug A->B %u, B->A %u, Druck +%" PRIu32 ", Tick %" PRIu32,
             was, pv, static_cast<unsigned>(va), static_cast<unsigned>(vb), dv, t);
    TEST_FAIL_MESSAGE(ort);
}

void senden(Knoten &n, uint32_t t, Rahmen rahmen, bool frueh)
{
    TEST_ASSERT_TRUE(n.aus_n < UNTERWEGS_MAX);
    n.aus[n.aus_n].ankunft  = t + (frueh ? n.verzug.frueh : n.verzug.spaet);
    n.aus[n.aus_n++].rahmen = rahmen;
    zyklus_sendung(n.z);
}

/* Rahmen des anderen, die in Tick t ankommen, in Sendefolge. */
size_t abholen(Knoten &von, uint32_t t, Rahmen *ein)
{
    size_t n    = 0;
    size_t rest = 0;
    for (size_t i = 0; i < von.aus_n; ++i) {
        if (von.aus[i].ankunft == t) {
            ein[n++] = von.aus[i].rahmen;
        } else {
            von.aus[rest++] = von.aus[i];
        }
    }
    von.aus_n = rest;
    return n;
}

/* Ein Tick wie task_anwendung mit app/can_knoten, fuer Knoten i. Liefert die Rahmen des Ticks;
 * warten und rueckstand werden hoechstens groesser. */
TickZahl tick(Paar &p, size_t i, uint32_t t, bool druck, uint32_t &warten, uint32_t &rueckstand)
{
    Knoten  &n = p.k[i];
    TickZahl zahl;
    Rahmen   ein[UNTERWEGS_MAX];
    size_t   ein_n = abholen(p.k[1 - i], t, ein);

    zyklus_tick_beginnen(n.z);
    zyklus_empfangen(n.z, static_cast<uint32_t>(ein_n));
    bool     led_geschrieben = false;
    uint32_t sofort          = 0; /* Rang 1 und 2 */
    for (size_t k = 0; k < ein_n; ++k) {
        switch (ein[k]) {
        case Rahmen::befehl_neu:
            zahl.befehl_neu = true;
            led_geschrieben = true;
            senden(n, t, Rahmen::quittung, true);
            ++sofort;
            break;
        case Rahmen::ping:
            senden(n, t, Rahmen::pong, true);
            ++sofort;
            break;
        case Rahmen::quittung: zahl.quittung = true; break;
        case Rahmen::diagnose: ++zahl.diagnosen; break;
        default:               break;
        }
    }
    if (druck) {
        zyklus_aendern(n.z, Slot::led_befehl, t);
        senden(n, t, Rahmen::befehl_neu, true);
        zyklus_gesendet(n.z, Slot::led_befehl, t);
        ++sofort;
    }

    zyklus_runde(n.z);
    if (druck) {
        sim::aendern(n.offen, n.z, Slot::taster, t);
    }
    if (led_geschrieben) {
        sim::aendern(n.offen, n.z, Slot::led_status, t);
    }
    Slot slot = Slot::anzahl;
    for (size_t m = 0; m < SLOTS && zyklus_naechster(n.z, t, slot); ++m) {
        const size_t s = static_cast<size_t>(slot);
        if (sim::wartet_ms(n.offen, n.z, s, t) > warten) {
            warten = sim::wartet_ms(n.offen, n.z, s, t);
        }
        if (slot != Slot::diagnose) {
            senden(n, t, sim::rahmen_von(slot), false);
        }
        zyklus_gesendet(n.z, slot, t);
        n.offen.offen[s] = false;
    }
    for (size_t s = 0; s < SLOTS; ++s) {
        if (sim::wartet_ms(n.offen, n.z, s, t) > warten) {
            warten = sim::wartet_ms(n.offen, n.z, s, t); /* auch was noch wartet */
        }
    }
    if (n.flut.laeuft) { /* Rang 5, wie app/can_knoten mit app/flut */
        for (uint32_t m = flut_offen(n.flut, zyklus_frei(n.z), t); m > 0; --m) {
            senden(n, t, Rahmen::heartbeat, false);
            ++n.flut.gesendet;
        }
        const uint32_t soll = flut_soll(n.flut.start_ms, t);
        if (soll - n.flut.gesendet > rueckstand) {
            rueckstand = soll - n.flut.gesendet;
        }
    }
    const uint32_t deckel = sofort > CAN_TX_JE_TICK ? sofort : CAN_TX_JE_TICK;
    TEST_ASSERT_TRUE(n.z.tick.belegt <= deckel);
    zahl.rx     = n.z.tick.rx;
    zahl.tx     = n.z.tick.tx;
    zahl.sofort = sofort;
    return zahl;
}

void starten(Paar &p, uint32_t planversatz, uint8_t va, uint8_t vb, uint8_t flut, bool fd)
{
    p             = Paar{};
    p.k[0].verzug = VERZUEGE[va];
    p.k[1].verzug = VERZUEGE[vb];
    p.k[0].z.fd   = fd;
    p.k[1].z.fd   = fd;
    zyklus_starten(p.k[0].z, START_MS);
    zyklus_starten(p.k[1].z, START_MS + planversatz);
    for (size_t i = 0; i < 2; ++i) {
        if ((flut & (1U << i)) != 0) {
            p.k[i].flut.laeuft     = true;
            p.k[i].flut.start_ms   = START_MS;
            p.k[i].z.heartbeat_aus = true;
        }
    }
}

/* RX-Grenze des Ticks, der den Befehl oder die Quittung liest: v ist der Verzug des Senders,
 * flut_sender, ob dieser flutet. */
uint32_t rx_grenze(uint8_t v, bool flut_sender)
{
    if (flut_sender) {
        return 4;
    }
    return VERZUEGE[v].frueh != VERZUEGE[v].spaet ? 3 : 2;
}

void eintragen(uint32_t fach[RX_MAX][3], const TickZahl &zahl)
{
    fach[zahl.rx < RX_MAX ? zahl.rx : RX_MAX - 1][zahl.tx < 3 ? zahl.tx : 2] += 1;
}

void szenario(uint8_t flut, uint32_t planversaetze, Statistik &st, bool fd = false)
{
    const uint32_t einschwingen = fd ? EINSCHWINGEN_FD : EINSCHWINGEN;
    uint32_t warten     = 0;
    uint32_t rueckstand = 0;
    for (uint32_t pv = 0; pv < planversaetze; ++pv) {
        for (uint8_t va = 0; va < 3; ++va) {
            for (uint8_t vb = 0; vb < 3; ++vb) {
                Paar basis;
                starten(basis, pv, va, vb, flut, fd);
                uint32_t t = START_MS;
                for (; t < START_MS + einschwingen; ++t) {
                    tick(basis, 0, t, false, warten, rueckstand);
                    tick(basis, 1, t, false, warten, rueckstand);
                }
                for (uint32_t dv = 0; dv < 100; ++dv, ++t) {
                    Paar     p         = basis;
                    bool     empfangen = false;
                    bool     quittiert = false;
                    uint32_t w         = 0;
                    uint32_t r         = 0;
                    for (uint32_t u = t; u < t + FOLGE; ++u) {
                        const TickZahl a = tick(p, 0, u, u == t, w, r);
                        const TickZahl b = tick(p, 1, u, false, w, r);
                        st.diagnosen += a.diagnosen + b.diagnosen;
                        if (b.befehl_neu) {
                            empfangen = true;
                            eintragen(st.empfang, b);
                            pruefen(b.tx <= 2, "Empfangstick B: TX", pv, va, vb, dv, u);
                            pruefen(b.rx <= rx_grenze(va, (flut & FLUT_A) != 0), "Empfangstick B: RX", pv, va, vb, dv, u);
                            pruefen(flut != FLUT_KEINE || b.tx == b.sofort, "Empfangstick B: nur Rang 1", pv, va,
                                    vb, dv, u);
                        }
                        if (a.quittung) {
                            quittiert = true;
                            eintragen(st.quittung, a);
                            pruefen(a.tx <= 2, "Quittungstick A: TX", pv, va, vb, dv, u);
                            pruefen(a.rx <= rx_grenze(vb, (flut & FLUT_B) != 0), "Quittungstick A: RX",
                                    pv, va, vb, dv, u);
                            pruefen(flut != FLUT_KEINE || a.tx == a.sofort, "Quittungstick A: nur Rang 1", pv, va,
                                    vb, dv, u);
                        }
                    }
                    pruefen(empfangen && quittiert, "Befehl und Quittung", pv, va, vb, dv, t);
                    for (size_t i = 0; i < 2; ++i) {
                        for (size_t s = 0; s < SLOTS; ++s) {
                            pruefen(!p.k[i].offen.offen[s], "Aenderung offen", pv, va, vb, dv, t + FOLGE);
                        }
                    }
                    pruefen(w <= (flut == FLUT_KEINE ? WARTEN_RUHIG_MS : WARTEN_FLUT_MS), "Wartezeit", pv, va, vb, dv, t);
                    pruefen(r <= FLUT_RUECKSTAND_MAX, "Rueckstand der Flut", pv, va, vb, dv, t);
                    warten     = w > warten ? w : warten;
                    rueckstand = r > rueckstand ? r : rueckstand;
                    ++st.laeufe;
                    tick(basis, 0, t, false, warten, rueckstand);
                    tick(basis, 1, t, false, warten, rueckstand);
                }
            }
        }
    }
    st.warten_max_ms  = warten;
    st.rueckstand_max = rueckstand;
}

/* Eine Zeile je Tabelle: rx/tx und wie oft, nur besetzte Faecher. */
void tabelle_melden(const char *name, const uint32_t fach[RX_MAX][3])
{
    char zeile[256];
    int  n = snprintf(zeile, sizeof(zeile), "  %s rx/tx:", name);
    for (size_t rx = 0; rx < RX_MAX; ++rx) {
        for (size_t tx = 0; tx < 3; ++tx) {
            if (fach[rx][tx] != 0 && n > 0 && static_cast<size_t>(n) < sizeof(zeile)) {
                n += snprintf(zeile + n, sizeof(zeile) - static_cast<size_t>(n), " %zu/%zu %" PRIu32, rx, tx,
                              fach[rx][tx]);
            }
        }
    }
    TEST_MESSAGE(zeile);
}

void melden(const char *name, const Statistik &st)
{
    char zeile[160];
    snprintf(zeile, sizeof(zeile), "%s: %" PRIu32 " Laeufe, Wartezeit max %" PRIu32 " ms, Rueckstand der Flut max %" PRIu32 "%s",
             name, st.laeufe, st.warten_max_ms, st.rueckstand_max, st.diagnosen > 0 ? ", mit Diagnose" : "");
    TEST_MESSAGE(zeile);
    tabelle_melden("Empfangstick B", st.empfang);
    tabelle_melden("Quittungstick A", st.quittung);
}

void test_ohne_flut(void)
{
    Statistik st;
    szenario(FLUT_KEINE, 100, st);
    melden("ohne Flut", st);
}

void test_flut_a(void)
{
    Statistik st;
    szenario(FLUT_A, 20, st);
    melden("Flut von A", st);
}

void test_flut_b(void)
{
    Statistik st;
    szenario(FLUT_B, 20, st);
    melden("Flut von B", st);
}

void test_flut_beide(void)
{
    Statistik st;
    szenario(FLUT_BEIDE, 20, st);
    melden("Flut von beiden", st);
}

void test_fd_ohne_flut(void)
{
    Statistik st;
    szenario(FLUT_KEINE, 100, st, true);
    melden("FD ohne Flut", st);
    TEST_ASSERT_TRUE(st.diagnosen > 0);
}

void test_fd_flut_beide(void)
{
    Statistik st;
    szenario(FLUT_BEIDE, 20, st, true);
    melden("FD, Flut von beiden", st);
    TEST_ASSERT_TRUE(st.diagnosen > 0);
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_ohne_flut);
    RUN_TEST(test_flut_a);
    RUN_TEST(test_flut_b);
    RUN_TEST(test_flut_beide);
    RUN_TEST(test_fd_ohne_flut);
    RUN_TEST(test_fd_flut_beide);
    return UNITY_END();
}
