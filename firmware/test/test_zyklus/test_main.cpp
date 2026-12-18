/* Zyklussender (can/zyklus), auf dem Host.
 *
 * Plan aus dem Generat samt Diagnose; Versatz je Slot; Raster statt Nachlauf; Aenderung im
 * naechsten ruhigen Tick, zweite Aenderung erst nach dem Mindestabstand, eine Wiederholung kurz
 * vorher verzoegert sie nicht; Pause und Heartbeat aus (Flut); weit hinter dem Raster neu
 * aufsetzen; Ueberlauf von millis; Takt der Flut (docs/entwurf/stufe-2a.md, 5.7). Dazu aus 4.3:
 * ruhiger Tick, Rangfolge und Deckel, Schranke auch nach dem Mindestabstand, das Raster nach dem
 * Weichen und die Schleife auf dem Host mit einem Druck bei jedem Versatz gegen den Plan.
 *
 * Lauf: make -C Code/esp32s3 test   (pio test -e native)
 */
#include <unity.h>

#include <cinttypes>
#include <cstdio>

#include "../../src/can/generiert/lab_can.h"
#include "../../src/can/zyklus.h"
#include "../../src/konfig/parameter.h"
#include "../gemeinsam/knoten_sim.h"

void setUp() {}
void tearDown() {}

namespace {

using sim::Rahmen;
using sim::SLOTS;

/* Ein Tick, der bis Schritt 5 nichts gelesen und nichts gesendet hat. */
void ruhig(Zyklus &z)
{
    zyklus_tick_beginnen(z);
    zyklus_runde(z);
}

/* Ein Tick, der in Schritt 1 einen Rahmen gelesen hat -- etwa in einer Flut. */
void unruhig(Zyklus &z)
{
    zyklus_tick_beginnen(z);
    zyklus_empfangen(z, 1);
    zyklus_runde(z);
}

/* Was ein Slot in einem neuen ruhigen Tick darf. */
Faellig rang(Zyklus &z, Slot slot, uint32_t jetzt_ms)
{
    ruhig(z);
    return zyklus_faellig(z, slot, jetzt_ms);
}

bool faellig(Zyklus &z, Slot slot, uint32_t jetzt_ms)
{
    return rang(z, slot, jetzt_ms) != Faellig::nein;
}

void test_plan(void)
{
    TEST_ASSERT_EQUAL_UINT32(LAB_CAN_A_PING_CYCLE_TIME_MS, zyklus_plan(Slot::ping).periode_ms);
    TEST_ASSERT_EQUAL_UINT32(100, zyklus_plan(Slot::heartbeat).periode_ms);
    TEST_ASSERT_EQUAL_UINT32(1000, zyklus_plan(Slot::fehler).periode_ms);
    TEST_ASSERT_EQUAL_UINT32(10, zyklus_plan(Slot::led_befehl).abstand_ms);
    TEST_ASSERT_EQUAL_UINT32(0, zyklus_plan(Slot::heartbeat).abstand_ms);
    TEST_ASSERT_EQUAL_UINT32(CAN_DIAGNOSE_MS, zyklus_plan(Slot::diagnose).periode_ms);
    TEST_ASSERT_EQUAL_UINT32(5, zyklus_plan(Slot::diagnose).versatz_ms);
    TEST_ASSERT_EQUAL_UINT32(0, zyklus_plan(Slot::diagnose).abstand_ms);
    TEST_ASSERT_EQUAL_UINT32(LAB_CAN_A_DIAGNOSE_CYCLE_TIME_MS, zyklus_plan(Slot::diagnose_fd).periode_ms);
    TEST_ASSERT_EQUAL_UINT32(60, zyklus_plan(Slot::diagnose_fd).versatz_ms);
    TEST_ASSERT_EQUAL_UINT32(0, zyklus_plan(Slot::diagnose_fd).abstand_ms);
}

/* X_DIAGNOSE (Stufe 3): nur im Format FD, Rang 3, belegt den Deckel wie jeder Rahmen; fd uebersteht
 * zyklus_starten() (docs/entwurf/stufe-3.md, 9). */
void test_diagnose_fd(void)
{
    Zyklus z;
    zyklus_starten(z, 1000);
    TEST_ASSERT_FALSE(faellig(z, Slot::diagnose_fd, 1060));
    TEST_ASSERT_FALSE(faellig(z, Slot::diagnose_fd, 1100)); /* auch nach der Schranke nicht */
    Slot slot = Slot::anzahl;
    ruhig(z);
    for (size_t n = 0; n < SLOTS && zyklus_naechster(z, 1060, slot); ++n) {
        TEST_ASSERT_TRUE(slot != Slot::diagnose_fd);
        zyklus_gesendet(z, slot, 1060);
    }

    z.fd = true;
    zyklus_starten(z, 2000);
    TEST_ASSERT_TRUE(z.fd);
    TEST_ASSERT_FALSE(faellig(z, Slot::diagnose_fd, 2059));
    TEST_ASSERT_TRUE(rang(z, Slot::diagnose_fd, 2060) == Faellig::raster);
    zyklus_gesendet(z, Slot::diagnose_fd, 2060);
    TEST_ASSERT_FALSE(faellig(z, Slot::diagnose_fd, 3059));
    TEST_ASSERT_TRUE(faellig(z, Slot::diagnose_fd, 3060));

    /* belegt den Deckel: nach zwei Rahmen darf sie nicht mehr */
    ruhig(z);
    zyklus_sendung(z);
    zyklus_sendung(z);
    TEST_ASSERT_TRUE(zyklus_faellig(z, Slot::diagnose_fd, 3061) == Faellig::nein);
}

void test_versatz(void)
{
    Zyklus z;
    zyklus_starten(z, 1000);
    TEST_ASSERT_TRUE(rang(z, Slot::ping, 1000) == Faellig::raster);
    const struct {
        Slot     slot;
        uint32_t versatz;
    } erwartet[] = {{Slot::diagnose, 5},    {Slot::led_befehl, 10}, {Slot::taster, 20},
                    {Slot::led_status, 30}, {Slot::heartbeat, 40},  {Slot::fehler, 50}};
    for (const auto &e : erwartet) {
        TEST_ASSERT_FALSE(faellig(z, e.slot, 1000 + e.versatz - 1));
        TEST_ASSERT_TRUE(rang(z, e.slot, 1000 + e.versatz) == Faellig::raster);
    }
}

void test_periode(void)
{
    Zyklus z;
    zyklus_starten(z, 1000);
    zyklus_gesendet(z, Slot::ping, 1000);
    TEST_ASSERT_FALSE(faellig(z, Slot::ping, 1099));
    TEST_ASSERT_TRUE(faellig(z, Slot::ping, 1100));
    zyklus_gesendet(z, Slot::ping, 1101); /* einen Tick spaeter: das Raster bleibt */
    TEST_ASSERT_FALSE(faellig(z, Slot::ping, 1199));
    TEST_ASSERT_TRUE(faellig(z, Slot::ping, 1200));
}

/* Eine Aenderung darf erst im Tick nach ihrem Ausloeser, die zweite erst nach dem Mindestabstand
 * zur ersten. */
void test_aenderung_und_abstand(void)
{
    Zyklus z;
    zyklus_starten(z, 1000);
    zyklus_aendern(z, Slot::led_befehl, 1003);
    TEST_ASSERT_FALSE(faellig(z, Slot::led_befehl, 1003));                   /* nicht im Tick des Ausloesers */
    TEST_ASSERT_TRUE(rang(z, Slot::led_befehl, 1004) == Faellig::aenderung); /* vor dem Versatz */
    zyklus_gesendet(z, Slot::led_befehl, 1004);
    TEST_ASSERT_FALSE(faellig(z, Slot::led_befehl, 1009));
    TEST_ASSERT_TRUE(rang(z, Slot::led_befehl, 1010) == Faellig::raster);
    zyklus_gesendet(z, Slot::led_befehl, 1010);

    zyklus_aendern(z, Slot::led_befehl, 1012); /* zweite Aenderung, 8 ms nach der ersten */
    TEST_ASSERT_FALSE(faellig(z, Slot::led_befehl, 1013));
    TEST_ASSERT_TRUE(rang(z, Slot::led_befehl, 1014) == Faellig::aenderung); /* 10 ms nach der ersten */
    zyklus_gesendet(z, Slot::led_befehl, 1014);
    TEST_ASSERT_FALSE(faellig(z, Slot::led_befehl, 1109));
    TEST_ASSERT_TRUE(faellig(z, Slot::led_befehl, 1110));
}

void test_wiederholung_verzoegert_nicht(void)
{
    Zyklus z;
    zyklus_starten(z, 1000);
    zyklus_gesendet(z, Slot::taster, 1020); /* zyklisch */
    zyklus_aendern(z, Slot::taster, 1022);
    TEST_ASSERT_TRUE(rang(z, Slot::taster, 1023) == Faellig::aenderung); /* 3 ms nach der Wiederholung */
}

void test_pause_und_heartbeat_aus(void)
{
    Zyklus z;
    zyklus_starten(z, 1000);
    z.pausiert = true;
    zyklus_aendern(z, Slot::led_status, 1000);
    TEST_ASSERT_FALSE(faellig(z, Slot::ping, 1000));
    TEST_ASSERT_FALSE(faellig(z, Slot::led_status, 1001));
    TEST_ASSERT_FALSE(faellig(z, Slot::diagnose, 1005));

    zyklus_starten(z, 2000); /* nach dem Moduswechsel: Plan neu, die Aenderung bleibt und darf sofort */
    TEST_ASSERT_FALSE(z.pausiert);
    TEST_ASSERT_TRUE(rang(z, Slot::led_status, 2000) == Faellig::aenderung);
    TEST_ASSERT_FALSE(faellig(z, Slot::heartbeat, 2039));

    z.heartbeat_aus = true;
    TEST_ASSERT_FALSE(faellig(z, Slot::heartbeat, 2040));
    TEST_ASSERT_TRUE(faellig(z, Slot::ping, 2040));
    z.heartbeat_aus = false;
    TEST_ASSERT_TRUE(faellig(z, Slot::heartbeat, 2500));
    zyklus_gesendet(z, Slot::heartbeat, 2500); /* weit hinter dem Raster: neu aufsetzen, nicht nachholen */
    TEST_ASSERT_FALSE(faellig(z, Slot::heartbeat, 2599));
    TEST_ASSERT_TRUE(faellig(z, Slot::heartbeat, 2600));
}

void test_ueberlauf(void)
{
    Zyklus         z;
    const uint32_t start = 0xFFFFFFF0U;
    zyklus_starten(z, start);
    TEST_ASSERT_FALSE(faellig(z, Slot::taster, start + 19));
    TEST_ASSERT_TRUE(faellig(z, Slot::taster, start + 20));
    zyklus_gesendet(z, Slot::taster, start + 20);
    TEST_ASSERT_FALSE(faellig(z, Slot::taster, start + 119));
    TEST_ASSERT_TRUE(faellig(z, Slot::taster, start + 120));
}

void test_flut_soll(void)
{
    TEST_ASSERT_EQUAL_UINT32(0, flut_soll(1000, 1000));
    TEST_ASSERT_EQUAL_UINT32(0, flut_soll(1000, 1001));
    TEST_ASSERT_EQUAL_UINT32(1, flut_soll(1000, 1002));
    TEST_ASSERT_EQUAL_UINT32(500, flut_soll(1000, 2000));
    TEST_ASSERT_EQUAL_UINT32(30000, flut_soll(1000, 61000));
    TEST_ASSERT_EQUAL_UINT32(30000, flut_soll(1000, 90000));
    TEST_ASSERT_EQUAL_UINT32(5, flut_soll(0xFFFFFFFCU, 6)); /* 10 ms ueber den Ueberlauf */
}

/* Rang 3 und 4 nur in einem ruhigen Tick: bis Schritt 5 nichts gelesen, nichts gesendet. */
void test_ruhig(void)
{
    Zyklus z;
    zyklus_starten(z, 1000);
    zyklus_aendern(z, Slot::taster, 1000);

    unruhig(z); /* Tick 1001 hat einen Rahmen gelesen */
    TEST_ASSERT_FALSE(z.tick.ruhig);
    TEST_ASSERT_TRUE(zyklus_faellig(z, Slot::ping, 1001) == Faellig::nein);
    TEST_ASSERT_TRUE(zyklus_faellig(z, Slot::taster, 1001) == Faellig::nein);

    zyklus_tick_beginnen(z); /* Tick 1002 hat vor Schritt 5 eine Quittung gesendet (Rang 1) */
    zyklus_sendung(z);
    zyklus_runde(z);
    TEST_ASSERT_FALSE(z.tick.ruhig);
    TEST_ASSERT_TRUE(zyklus_faellig(z, Slot::ping, 1002) == Faellig::nein);

    zyklus_tick_beginnen(z); /* Tick 1003: gepollt, aber nichts gelesen */
    zyklus_empfangen(z, 0);
    zyklus_runde(z);
    TEST_ASSERT_TRUE(z.tick.ruhig);
    TEST_ASSERT_TRUE(zyklus_faellig(z, Slot::ping, 1003) == Faellig::raster);
    TEST_ASSERT_TRUE(zyklus_faellig(z, Slot::taster, 1003) == Faellig::aenderung);

    zyklus_tick_beginnen(z); /* vor zyklus_runde() ist kein Tick ruhig -- und die Schranke ist noch fern */
    TEST_ASSERT_TRUE(zyklus_faellig(z, Slot::ping, 1000 + ZYKLUS_WEICHEN_MAX_MS - 1) == Faellig::nein);
}

/* Deckel 2 ueber alle Raenge: erst die Raster, dann die Aenderungen, je in der Folge von Slot.
 * Rang 1 und 2 gehen darueber hinaus; die Diagnose belegt einen Platz ohne Rahmen. */
void test_rangfolge_und_deckel(void)
{
    Zyklus z;
    zyklus_starten(z, 1000);
    zyklus_gesendet(z, Slot::ping, 1000);
    zyklus_gesendet(z, Slot::diagnose, 1005);
    zyklus_aendern(z, Slot::fehler, 1009);
    zyklus_aendern(z, Slot::taster, 1009);

    ruhig(z);
    Slot slot = Slot::anzahl;
    TEST_ASSERT_TRUE(zyklus_naechster(z, 1010, slot));
    TEST_ASSERT_TRUE(slot == Slot::led_befehl); /* das Raster vor der Aenderung am frueheren Slot */
    zyklus_sendung(z);
    zyklus_gesendet(z, slot, 1010);
    TEST_ASSERT_TRUE(zyklus_naechster(z, 1010, slot));
    TEST_ASSERT_TRUE(slot == Slot::taster);
    zyklus_sendung(z);
    zyklus_gesendet(z, slot, 1010);
    TEST_ASSERT_EQUAL_UINT32(0, zyklus_frei(z));
    TEST_ASSERT_FALSE(zyklus_naechster(z, 1010, slot)); /* fehler wartet */
    zyklus_sendung(z);                                  /* eine Quittung geht trotzdem */
    TEST_ASSERT_EQUAL_UINT32(3, z.tick.tx);
    TEST_ASSERT_EQUAL_UINT32(0, zyklus_frei(z));

    ruhig(z);
    TEST_ASSERT_EQUAL_UINT32(2, zyklus_frei(z));
    TEST_ASSERT_TRUE(zyklus_naechster(z, 1011, slot));
    TEST_ASSERT_TRUE(slot == Slot::fehler);
    zyklus_sendung(z);
    zyklus_gesendet(z, slot, 1011);
    TEST_ASSERT_FALSE(zyklus_naechster(z, 1011, slot));
    TEST_ASSERT_EQUAL_UINT32(1, zyklus_frei(z)); /* bleibt fuer die Flut */

    ruhig(z);
    zyklus_gesendet(z, Slot::diagnose, 1105);
    TEST_ASSERT_EQUAL_UINT32(0, z.tick.tx);
    TEST_ASSERT_EQUAL_UINT32(1, z.tick.belegt);
    TEST_ASSERT_EQUAL_UINT32(1, zyklus_frei(z));
}

/* Schranke: bei dauerndem Empfang wie in einer Flut gehen Raster und Aenderung nach
 * ZYKLUS_WEICHEN_MAX_MS Weichen trotzdem -- aber nur, solange der Deckel Platz hat. */
void test_schranke(void)
{
    Zyklus z;
    zyklus_starten(z, 1000);
    zyklus_gesendet(z, Slot::ping, 1000);
    zyklus_gesendet(z, Slot::diagnose, 1005);
    zyklus_aendern(z, Slot::taster, 1007); /* darf ab 1008 */
    for (uint32_t t = 1008; t <= 1015; ++t) {
        if (t == 1011) {
            zyklus_aendern(z, Slot::taster, t); /* schon offen: die Schranke zaehlt weiter ab 1008 */
        }
        unruhig(z);
        TEST_ASSERT_EQUAL(t >= 1008 + ZYKLUS_WEICHEN_MAX_MS, zyklus_faellig(z, Slot::taster, t) == Faellig::aenderung);
        TEST_ASSERT_EQUAL(t >= 1010 + ZYKLUS_WEICHEN_MAX_MS, zyklus_faellig(z, Slot::led_befehl, t) == Faellig::raster);
    }

    zyklus_tick_beginnen(z); /* Rang 1 fuellt den Deckel */
    zyklus_empfangen(z, 2);
    zyklus_sendung(z);
    zyklus_sendung(z);
    zyklus_runde(z);
    TEST_ASSERT_TRUE(zyklus_faellig(z, Slot::led_befehl, 1016) == Faellig::nein);
    TEST_ASSERT_TRUE(zyklus_faellig(z, Slot::taster, 1016) == Faellig::nein);
}

/* Die Schranke zaehlt ab der Faelligkeit: wartet eine Aenderung auf den Mindestabstand, dann erst
 * ab dessen Ende. */
void test_schranke_nach_abstand(void)
{
    Zyklus z;
    zyklus_starten(z, 1000);
    zyklus_aendern(z, Slot::fehler, 1012);
    zyklus_gesendet(z, Slot::fehler, 1013); /* erste Aenderungssendung */
    zyklus_aendern(z, Slot::fehler, 1014);  /* darf ab 1015, wegen des Abstands erst ab 1023 */
    for (uint32_t t = 1015; t <= 1028; ++t) {
        unruhig(z);
        TEST_ASSERT_EQUAL(t >= 1023 + ZYKLUS_WEICHEN_MAX_MS, zyklus_faellig(z, Slot::fehler, t) == Faellig::aenderung);
    }
}

/* Ein Slot, der weicht, kommt beim naechsten Mal wieder am alten Versatz. */
void test_raster_bleibt(void)
{
    Zyklus z;
    zyklus_starten(z, 1000);
    zyklus_gesendet(z, Slot::ping, 1000);
    unruhig(z);
    TEST_ASSERT_TRUE(zyklus_faellig(z, Slot::ping, 1100) == Faellig::nein);
    TEST_ASSERT_TRUE(rang(z, Slot::ping, 1103) == Faellig::raster);
    zyklus_gesendet(z, Slot::ping, 1103);
    TEST_ASSERT_FALSE(faellig(z, Slot::ping, 1199));
    TEST_ASSERT_TRUE(faellig(z, Slot::ping, 1200));
}

/* ---- Schleife auf dem Host (Entwurf 4.3) ----------------------------------------------------
 * Ein Rahmen aus Tick t kommt in t + 1 an; ein neuer Befehl wird zur Quittung samt LED-Aenderung,
 * ein Ping zum Pong. Befehl ist die zyklische Wiederholung und bleibt ohne Antwort. Rahmen und die
 * Buchfuehrung offener Aenderungen stehen in test/gemeinsam/knoten_sim.h. */

constexpr size_t RAHMEN_JE_TICK = 8;
constexpr size_t FOLGE          = 7; /* Drucktakt P bis R + 5 */

struct RxTx {
    uint32_t rx = 0;
    uint32_t tx = 0;
};

/* Ablauf in der Schleife laut Entwurf 4.3, Rahmen je Tick von P bis R + 5. */
constexpr RxTx OHNE_PLANRAHMEN[FOLGE] = {{0, 1}, {1, 1}, {1, 0}, {0, 2}, {2, 0}, {0, 0}, {0, 0}};
constexpr RxTx BEI_PING[FOLGE]        = {{0, 1}, {1, 1}, {1, 0}, {0, 2}, {2, 1}, {1, 0}, {0, 1}};

struct Schleife {
    Zyklus     z;
    uint32_t   versatz                   = 0;
    Rahmen     unterwegs[RAHMEN_JE_TICK] = {}; /* in diesem Tick gesendet, im naechsten gelesen */
    size_t     unterwegs_n               = 0;
    sim::Offen offen;
    uint32_t   warten_max_ms             = 0;
    char       ort[48]                   = {};
};

void senden(Schleife &s, Rahmen rahmen)
{
    TEST_ASSERT_TRUE_MESSAGE(s.unterwegs_n < RAHMEN_JE_TICK, s.ort);
    s.unterwegs[s.unterwegs_n++] = rahmen;
    zyklus_sendung(s.z);
}

void aendern(Schleife &s, Slot slot, uint32_t t)
{
    sim::aendern(s.offen, s.z, slot, t);
}

uint32_t wartet_ms(const Schleife &s, size_t i, uint32_t t)
{
    return sim::wartet_ms(s.offen, s.z, i, t);
}

/* Ein Tick wie task_anwendung mit app/can_knoten: Schritt 1 lesen und antworten (Rang 1),
 * Schritt 3 der Druck (Rang 2), Schritt 5 Aenderungen melden und der Zyklussender. */
RxTx tick(Schleife &s, uint32_t t, bool druck, bool losgelassen)
{
    snprintf(s.ort, sizeof(s.ort), "Versatz %" PRIu32 ", Tick %" PRIu32, s.versatz, t);
    Rahmen       ein[RAHMEN_JE_TICK];
    const size_t ein_n = s.unterwegs_n;
    for (size_t k = 0; k < ein_n; ++k) {
        ein[k] = s.unterwegs[k];
    }
    s.unterwegs_n = 0;

    zyklus_tick_beginnen(s.z);
    zyklus_empfangen(s.z, static_cast<uint32_t>(ein_n));
    bool led_geschrieben = false;
    for (size_t k = 0; k < ein_n; ++k) {
        if (ein[k] == Rahmen::befehl_neu) {
            led_geschrieben = true;
            senden(s, Rahmen::quittung);
        } else if (ein[k] == Rahmen::ping) {
            senden(s, Rahmen::pong);
        }
    }
    if (druck) {
        zyklus_aendern(s.z, Slot::led_befehl, t);
        senden(s, Rahmen::befehl_neu);
        zyklus_gesendet(s.z, Slot::led_befehl, t);
    }

    zyklus_runde(s.z);
    if (druck || losgelassen) {
        aendern(s, Slot::taster, t);
    }
    if (led_geschrieben) {
        aendern(s, Slot::led_status, t);
    }
    Slot slot = Slot::anzahl;
    for (size_t n = 0; n < SLOTS && zyklus_naechster(s.z, t, slot); ++n) {
        const size_t   i      = static_cast<size_t>(slot);
        const uint32_t warten = wartet_ms(s, i, t);
        TEST_ASSERT_TRUE_MESSAGE(warten <= 4, s.ort);
        if (warten > s.warten_max_ms) {
            s.warten_max_ms = warten;
        }
        if (slot != Slot::diagnose) {
            senden(s, sim::rahmen_von(slot));
        }
        zyklus_gesendet(s.z, slot, t);
        s.offen.offen[i] = false;
    }
    for (size_t i = 0; i < SLOTS; ++i) {
        TEST_ASSERT_TRUE_MESSAGE(wartet_ms(s, i, t) <= 4, s.ort); /* auch was noch wartet */
    }
    TEST_ASSERT_TRUE_MESSAGE(s.z.tick.belegt <= CAN_TX_JE_TICK, s.ort);
    RxTx zahlen;
    zahlen.rx = s.z.tick.rx;
    zahlen.tx = s.z.tick.tx;
    return zahlen;
}

void folge_pruefen(const RxTx ist[], const RxTx soll[], uint32_t versatz)
{
    char ort[40];
    for (size_t k = 0; k < FOLGE; ++k) {
        snprintf(ort, sizeof(ort), "Versatz %" PRIu32 ", P+%u", versatz, static_cast<unsigned>(k));
        TEST_ASSERT_EQUAL_UINT32_MESSAGE(soll[k].rx, ist[k].rx, ort);
        TEST_ASSERT_EQUAL_UINT32_MESSAGE(soll[k].tx, ist[k].tx, ort);
    }
}

/* Ein Druck bei jedem Versatz 0-99 ms gegen den Plan, das Loslassen 120 ms spaeter, je 300 ms.
 * Der Empfangstick R sendet nur die Quittung und liest nur, was der Drucktakt P sandte; kein Tick
 * belegt mehr als 2 Plaetze; keine Sendung wartet laenger als 4 ms; keine Aenderung geht verloren. */
void test_schleife(void)
{
    const uint32_t start      = 1000;
    uint32_t       warten_max = 0;
    uint32_t       lage_eins  = 0; /* Druecke, deren Drucktakt einen Ping beantwortete */
    for (uint32_t versatz = 0; versatz < 100; ++versatz) {
        Schleife s;
        s.versatz = versatz;
        zyklus_starten(s.z, start);
        const uint32_t druck = start + 100 + versatz;
        RxTx           folge[FOLGE];
        for (uint32_t t = start; t < druck + 300; ++t) {
            const RxTx zahlen = tick(s, t, t == druck, t == druck + 120);
            if (t >= druck && t - druck < FOLGE) {
                folge[t - druck] = zahlen;
            }
        }
        TEST_ASSERT_EQUAL_UINT32_MESSAGE(1, folge[1].tx, s.ort);           /* nur die Quittung */
        TEST_ASSERT_EQUAL_UINT32_MESSAGE(folge[0].tx, folge[1].rx, s.ort); /* Befehl, dazu hoechstens ein Pong */
        TEST_ASSERT_TRUE_MESSAGE(folge[1].rx <= 2, s.ort);
        if (folge[1].rx == 2) {
            ++lage_eins;
        }
        for (size_t i = 0; i < SLOTS; ++i) {
            TEST_ASSERT_FALSE_MESSAGE(s.offen.offen[i], s.ort);
        }
        if (s.warten_max_ms > warten_max) {
            warten_max = s.warten_max_ms;
        }
        if (versatz == 0) {
            folge_pruefen(folge, BEI_PING, versatz);
        } else if (versatz == 60) {
            folge_pruefen(folge, OHNE_PLANRAHMEN, versatz);
        }
    }
    TEST_ASSERT_EQUAL_UINT32(4, warten_max);
    TEST_ASSERT_EQUAL_UINT32(1, lage_eins); /* nur Versatz 1: der Ping aus Lage 0 kommt im Drucktakt an */
}

} // namespace

int main()
{
    UNITY_BEGIN();
    RUN_TEST(test_plan);
    RUN_TEST(test_diagnose_fd);
    RUN_TEST(test_versatz);
    RUN_TEST(test_periode);
    RUN_TEST(test_aenderung_und_abstand);
    RUN_TEST(test_wiederholung_verzoegert_nicht);
    RUN_TEST(test_pause_und_heartbeat_aus);
    RUN_TEST(test_ueberlauf);
    RUN_TEST(test_flut_soll);
    RUN_TEST(test_ruhig);
    RUN_TEST(test_rangfolge_und_deckel);
    RUN_TEST(test_schranke);
    RUN_TEST(test_schranke_nach_abstand);
    RUN_TEST(test_raster_bleibt);
    RUN_TEST(test_schleife);
    return UNITY_END();
}
