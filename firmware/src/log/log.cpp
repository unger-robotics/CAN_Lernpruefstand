/* Log-Saetze und direkte Zeilen -- siehe log.h.
 *
 * Nachgebaut am 2026-11-15 aus Entwurf und Mitschriften; das Original ist verloren.
 * Wo eine Zeile nur im Entwurf steht und nie gemessen ist, sagt es der Kommentar.
 */
#include "log.h"

#include <Arduino.h>

#include <cinttypes>
#include <cstdarg>
#include <cstdio>

#include "../app/flut.h"
#include "../app/zustand.h"
#include "../can/betrieb.h"
#include "../konfig/parameter.h"

/* Praefix jeder Zeile (frueher zeitstempel() in main.cpp). */
static void praefix(uint32_t t_ms)
{
    Serial.printf("[%9.3f s] ", t_ms / 1000.0);
}

static const char *an_aus(uint32_t wert)
{
    return wert != 0 ? "an" : "aus";
}

static const char *format_name(uint32_t fd)
{
    return fd != 0 ? "FD" : "Classic";
}

static void taster_ausgeben(const LogSatz &s)
{
    switch (s.typ) {
    case LogTyp::taster_gedrueckt:
        Serial.printf("Taster gedrueckt    #%" PRIu32 "      Rohflanken %" PRIu32 "  -> LED %s\n", s.a, s.b, an_aus(s.c));
        break;
    case LogTyp::taster_losgelassen:
        Serial.printf("Taster losgelassen  %5" PRIu32 " ms  Rohflanken %" PRIu32 "\n", s.a, s.b);
        break;
    default: /* taster_kreuz */
        Serial.printf("Taster gedrueckt    #%" PRIu32 "      Rohflanken %" PRIu32 "  -> Partner-LED %s (Zaehler %" PRIu32
                      ")\n",
                      s.a, s.b, an_aus(s.c), s.d);
        break;
    }
}

/* Kreuz und Partner (Stufe 2a): a bis d wie app/can_knoten.cpp. */
static void kreuz_ausgeben(const LogSatz &s)
{
    switch (s.typ) {
    case LogTyp::led_can:
        Serial.printf("LED %s (CAN, Zaehler %" PRIu32 ", intern %" PRIu32 " us", an_aus(s.a), s.b, s.c);
        if (s.d != UINT32_MAX) { /* nur in der Schleife: dieselbe Uhr */
            Serial.printf(", seit Druck %" PRIu32 " us", s.d);
        }
        Serial.println(")");
        break;
    case LogTyp::quittung_l1:
        Serial.printf("Quittung Zaehler %" PRIu32 ": L1 %" PRIu32 " us, RTT %" PRIu32 " us, intern %" PRIu32 " us", s.a,
                      s.b, s.c, s.d);
        /* Zusatz nur im Entwurf (stufe-2a.md 7), nie gemessen; Grenze wie app/kreuz.cpp */
        if (s.b > L1_DEADLINE_US) {
            Serial.printf(" -- UEBER %" PRIu32 " ms", L1_DEADLINE_US / 1000U);
        }
        Serial.println();
        break;
    case LogTyp::partner_lebt:
        Serial.printf("Partner lebt (Alive %" PRIu32 ")\n", s.a);
        break;
    default: /* partner_abwesend; b = 1: noch nie ein Heartbeat */
        Serial.printf("Partner abwesend nach %" PRIu32 " ms%s -- Timeouts %" PRIu32 ", LED bleibt\n", PARTNER_TIMEOUT_MS,
                      s.b != 0 ? " ohne ersten Heartbeat" : "", s.a);
        break;
    }
}

/* Modus, Zustand und Mischbetrieb: a bis d wie app/can_wechsel.cpp und app/can_knoten.cpp. */
static void can_ausgeben(const LogSatz &s)
{
    switch (s.typ) {
    case LogTyp::can_modus:
        Serial.printf("CAN Modus %s", betrieb_modus_text(static_cast<CanModus>(s.a)));
#if CAN_FD
        Serial.printf(", Format %s", format_name(s.d));
#endif
        Serial.printf(" (nach %" PRIu32 " ms%s)\n", s.b, s.c != 0 ? ", Anlauf" : "");
        break;
    case LogTyp::can_modus_fehler: /* nur im Entwurf (stufe-2a.md 7, README Stufe 3), nie gemessen */
        Serial.printf("CAN FEHLER: Modus %s", betrieb_modus_text(static_cast<CanModus>(s.a)));
#if CAN_FD
        Serial.printf(", Format %s", format_name(s.c));
#endif
        Serial.printf(" ohne Antwort binnen %" PRIu32 " ms, OPMOD %" PRIu32 "\n", MODUS_PHASE_MS, s.b);
        break;
    case LogTyp::can_zustand:
        Serial.printf("CAN Zustand %s -> %s (TEC %" PRIu32 ", REC %" PRIu32 ")\n",
                      betrieb_zustand_name(static_cast<CanZustand>(s.a)),
                      betrieb_zustand_name(static_cast<CanZustand>(s.b)), s.c, s.d);
        break;
    default: /* can_mischbetrieb; gemessen nur am Knoten im Format FD (T-L12) */
        if (s.a != 0) {
            Serial.printf("CAN Mischbetrieb Classic/FD -- der Partner sendet nicht %s (rx_format %" PRIu32
                          "); Format an beiden Knoten gleich stellen (d)\n",
                          format_name(s.c), s.b);
        } else {
            Serial.printf("CAN Mischbetrieb beendet -- %" PRIu32 " ms kein Rahmen im falschen Format (rx_format %" PRIu32
                          ")\n",
                          PARTNER_TIMEOUT_MS, s.b);
        }
        break;
    }
}

/* Flut: a bis d wie app/flut.cpp. */
static void flut_ausgeben(const LogSatz &s)
{
    switch (s.typ) {
    case LogTyp::flut_ende1:
        if (s.b == UINT32_MAX) { /* ausser der Schleife zaehlt der Partner */
            Serial.printf("Flut Ende: gesendet %" PRIu32 ", rx_ueberlauf %" PRIu32
                          " -- empfangen und Luecken zaehlt der Partner\n",
                          s.a, s.d);
        } else {
            Serial.printf("Flut Ende: gesendet %" PRIu32 ", empfangen %" PRIu32 ", Luecken %" PRIu32
                          ", rx_ueberlauf %" PRIu32 "\n",
                          s.a, s.b, s.c, s.d);
        }
        break;
    case LogTyp::flut_ende2:
        Serial.printf("Flut Ende: tx_voll %" PRIu32 ", rx_stau %" PRIu32 ", tick_verfehlt +%" PRIu32 ", TEC max %" PRIu32
                      ", Bus-Off %s\n",
                      s.a, s.b, s.c, s.d & 0xFFU, (s.d & 0x100U) != 0 ? "ja" : "nein");
        break;
    case LogTyp::flut_partner_beginn:
        Serial.printf("Flut des Partners beginnt (Alive %" PRIu32 ")%s\n", s.a,
                      s.b != 0 ? "" : " -- Partner vorher nicht gehoert, Bilanz ohne Anfang");
        break;
    case LogTyp::flut_partner1: {
        const uint32_t summe   = s.a + s.b;
        const double   verlust = summe != 0 ? 100.0 * s.b / summe : 0.0;
        Serial.printf("Flut des Partners Ende: empfangen %" PRIu32 ", Luecken %" PRIu32 " (Verlust %.3f %%), rx_ueberlauf %" PRIu32
                      ", Dauer %" PRIu32 " ms\n",
                      s.a, s.b, verlust, s.c, s.d);
        break;
    }
    default: /* flut_partner2; Bit 8 von d (ab_anfang) erscheint nicht in der Zeile */
        Serial.printf("Flut des Partners Ende (#%" PRIu32 "): rx_stau %" PRIu32 ", tick_verfehlt +%" PRIu32 ", %s\n", s.c,
                      s.a, s.b, flut_ende_text(static_cast<FlutEnde>(s.d & 0xFFU)));
        break;
    }
}

/* Stempel: Lagen im Tick in us, Bitpackung wie app/stempel.cpp. */
static void stempel_ausgeben(const LogSatz &s)
{
    const uint32_t zaehler = s.a & 0xFFU;
    const uint32_t rx      = (s.a >> 16) & 0xFFU;
    const uint32_t tx      = (s.a >> 24) & 0xFFU;
    switch (s.typ) {
    case LogTyp::stempel_l1: /* nur in der Schleife; nur im Entwurf (stufe-2a.md 7), ohne Mitschrift mit Zahlen */
        Serial.printf("Stempel Zaehler %" PRIu32 ": Druck +%" PRIu32 " us, Empfang +%" PRIu32 " us (Tick +%" PRIu32
                      "), ledcWrite +%" PRIu32 " us, Quittung +%" PRIu32 " us (Tick +%" PRIu32 ")\n",
                      zaehler, s.b, s.c & 0xFFFFU, (s.a >> 8) & 0xFFU, s.c >> 16, s.d, (s.a >> 16) & 0xFFU);
        break;
    case LogTyp::stempel_druck:
        Serial.printf("Stempel Zaehler %" PRIu32 ": Druck +%" PRIu32 " us, Quittung +%" PRIu32 " us (Tick +%" PRIu32
                      "); Quittungstick rx %" PRIu32 ", tx %" PRIu32 ", Schritt 5 bis +%" PRIu32 " us\n",
                      zaehler, s.b, s.c, (s.a >> 8) & 0xFFU, rx, tx, s.d);
        break;
    default: /* stempel_befehl */
        Serial.printf("Stempel Zaehler %" PRIu32 ": Empfang +%" PRIu32 " us, ledcWrite +%" PRIu32
                      " us; Empfangstick rx %" PRIu32 ", tx %" PRIu32 ", Schritt 5 bis +%" PRIu32 " us\n",
                      zaehler, s.b, s.c, rx, tx, s.d);
        break;
    }
}

static void satz_ausgeben(const LogSatz &s)
{
    praefix(s.t_ms);
    switch (s.typ) {
    case LogTyp::taster_gedrueckt:
    case LogTyp::taster_losgelassen:
    case LogTyp::taster_kreuz:
        taster_ausgeben(s);
        break;
    case LogTyp::led_can:
    case LogTyp::quittung_l1:
    case LogTyp::partner_lebt:
    case LogTyp::partner_abwesend:
        kreuz_ausgeben(s);
        break;
    case LogTyp::can_modus:
    case LogTyp::can_modus_fehler:
    case LogTyp::can_zustand:
    case LogTyp::can_mischbetrieb:
        can_ausgeben(s);
        break;
    case LogTyp::flut_ende1:
    case LogTyp::flut_ende2:
    case LogTyp::flut_partner_beginn:
    case LogTyp::flut_partner1:
    case LogTyp::flut_partner2:
        flut_ausgeben(s);
        break;
    case LogTyp::stempel_l1:
    case LogTyp::stempel_druck:
    case LogTyp::stempel_befehl:
        stempel_ausgeben(s);
        break;
    }
}

void log_leeren()
{
    LogSatz satz;
    while (log_holen(satz)) {
        satz_ausgeben(satz);
    }
}

void log_zeile(const char *format, ...)
{
    log_leeren();
    char    zeile[LOG_ZEILE_BYTE];
    va_list argumente;
    va_start(argumente, format);
    const int laenge = vsnprintf(zeile, sizeof zeile, format, argumente);
    va_end(argumente);
    if (laenge < 0) {
        return;
    }
    if (static_cast<size_t>(laenge) >= sizeof zeile) { /* gekuerzt: die Zeile endet trotzdem */
        zeile[sizeof zeile - 2] = '\n';
    }
    praefix(millis());
    Serial.print(zeile);
}
