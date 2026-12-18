/* Mitschnitt und Sende-Zug seriell -- Schnittstelle: seriell_zug.h. Nur Target, nur FD-faehige Builds. */
#include "../konfig/knoten.h"

#if CAN_FD

#include "seriell_zug.h"

#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

#include <cinttypes>
#include <cstdio>

#include "../app/can_zug.h"
#include "../app/zustand.h"
#include "../diag/sendezug.h"
#include "../hal/can_mcp2518fd.h"
#include "../konfig/parameter.h"

namespace {

constexpr uint32_t WARTEN_MS = 5; /* Abfrage des Zugs, bis er fertig ist */

MitschnittEintrag geordnet[CAN_MITSCHNITT_ANZAHL]; /* nicht auf dem Stack von task_http */

/* Der letzte Zug je Laenge im Format FD -- aus beiden trennt k bzw. z die Bitzeiten. */
struct Messung {
    bool         gueltig   = false;
    uint32_t     nr        = 0;
    SendezugBits bits;
    uint32_t     mittel_ns = 0;
};
Messung lang;
Messung kurz;

const char *format_text(CanFormat f)
{
    switch (f) {
    case CanFormat::fd_brs: return "FD+BRS";
    case CanFormat::fd:     return "FD";
    default:                return "Classic";
    }
}

/* 139000 -> "139.000" */
void tausendstel(char *text, size_t groesse, uint32_t wert)
{
    snprintf(text, groesse, "%" PRIu32 ".%03" PRIu32, wert / 1000U, wert % 1000U);
}

/* Bitzeit in ps als "200.0 ns = 5.000 Mbit/s" */
void bitzeit_text(char *text, size_t groesse, uint32_t ps)
{
    const uint64_t rate = ps == 0 ? 0 : 1000000000000ULL / ps; /* bit/s */
    snprintf(text, groesse, "%" PRIu32 ".%" PRIu32 " ns = %" PRIu32 ".%03" PRIu32 " Mbit/s", ps / 1000U, (ps % 1000U) / 100U,
             static_cast<uint32_t>(rate / 1000000U), static_cast<uint32_t>(rate % 1000000U / 1000U));
}

void mitschnitt_ausgeben()
{
    ZugStand       zug;
    StempelZaehler zz;
    can_zug_lesen(zug, zz);
    const uint32_t n = can_zug_mitschnitt(geordnet, CAN_MITSCHNITT_ANZAHL);
    Serial.printf("Mitschnitt %" PRIu32 " von %" PRIu32
                  " Eintraegen, aelteste zuerst; Zeit = Time Base Counter des MCP2518FD in us, Abtastpunkt des SOF\n",
                  n, zz.mitschnitt);
    Serial.println("  Nr        t_us        Abstand  Ri  Kennung  Format   Laenge  SEQ");
    for (uint32_t i = 0; i < n; ++i) {
        const CanStempel &s = geordnet[i].s;
        char              abstand[12];
        char              kennung[12];
        char              seq[12];
        if (i == 0) {
            snprintf(abstand, sizeof(abstand), "-");
        } else {
            snprintf(abstand, sizeof(abstand), "%" PRIu32, s.t_us - geordnet[i - 1].s.t_us);
        }
        if (s.id == UINT32_MAX) {
            snprintf(kennung, sizeof(kennung), "29 Bit");
        } else {
            snprintf(kennung, sizeof(kennung), "0x%03" PRIX32, s.id);
        }
        if (s.richtung == CanRichtung::tx) {
            snprintf(seq, sizeof(seq), "%" PRIu32, s.seq);
        } else {
            snprintf(seq, sizeof(seq), "-");
        }
        Serial.printf("  %-8" PRIu32 "  %10" PRIu32 "  %7s  %s  %-7s  %-7s  %6u  %s\n", geordnet[i].nr, s.t_us, abstand,
                      s.richtung == CanRichtung::tx ? "tx" : "rx", kennung, format_text(s.format),
                      static_cast<unsigned>(s.laenge), seq);
    }
    Serial.printf("Mitschnitt Ende -- %" PRIu32 " Zeilen\n", n);
}

/* Im Format FD: der Zug dieser Laenge merken und, wenn beide Laengen da sind, die Bitzeiten trennen. */
void trennung_ausgeben(const ZugStand &zug, SendezugBits bits, uint32_t mittel_ns)
{
    Messung &m = zug.laenge == CAN_FRAME_MAX_BYTE ? lang : kurz;
    m.gueltig  = true;
    m.nr       = zug.nr;
    m.bits     = bits;
    m.mittel_ns = mittel_ns;
    if (!lang.gueltig || !kurz.gueltig) {
        Serial.printf("Bitzeit    getrennt nach nominal und Daten erst mit %s im Format FD\n",
                      lang.gueltig ? "k (8 Byte)" : "z (64 Byte)");
        return;
    }
    const SendezugTrennung t = sendezug_trennen(lang.bits, lang.mittel_ns, kurz.bits, kurz.mittel_ns);
    if (!t.gueltig) {
        Serial.println("Bitzeit    Trennung nicht moeglich -- Mittel oder Bitzahlen passen nicht zueinander");
        return;
    }
    char daten[48];
    char nominal[48];
    bitzeit_text(daten, sizeof(daten), t.t_daten_ps);
    bitzeit_text(nominal, sizeof(nominal), t.t_nom_ps);
    Serial.printf("Bitzeit    aus #%" PRIu32 " (64 Byte) und #%" PRIu32 " (8 Byte): Daten %s, nominal %s\n", lang.nr,
                  kurz.nr, daten, nominal);
}

void zug_auswerten(const ZugStand &zug)
{
    const char *format = zug.fd ? "FD+BRS" : "Classic";
    if (zug.gesendet == 0) {
        Serial.printf("Zug        #%" PRIu32 " %s %u Byte abgebrochen -- das Sende-FIFO wurde binnen %" PRIu32
                      " ms nicht leer\n",
                      zug.nr, format, static_cast<unsigned>(zug.laenge), CAN_ZUG_ZEITLIMIT_MS);
        return;
    }
    const uint32_t         n = can_zug_mitschnitt(geordnet, CAN_MITSCHNITT_ANZAHL);
    const SendezugErgebnis e = sendezug_auswerten(geordnet, n, zug.id, zug.t_auftrag_us);
    Serial.printf("Zug        #%" PRIu32 " %s %u Byte, Kennung 0x%03" PRIX32 ": eingereiht %" PRIu32 ", TEF %" PRIu32
                  "%s; TBC bei Auftrag %" PRIu32 " us, erster SOF nach %" PRIu32 " us\n",
                  zug.nr, format, static_cast<unsigned>(zug.laenge), zug.id, zug.gesendet, e.tef,
                  zug.zeit ? " (Zeitlimit)" : "", zug.t_auftrag_us, e.bis_sof_us);
    if (e.kette < 2) {
        Serial.println("Zug        keine zwei lueckenlosen Stempel -- Mitschnitt mit m");
        return;
    }
    const CanFrame     f          = sendezug_frame(zug.id, zug.fd, zug.laenge);
    const SendezugBits b          = sendezug_bits(zug.fd, zug.id, f.daten, f.laenge);
    const uint32_t     bitrate    = can_hal_bitrate();
    const uint32_t     datenrate  = can_hal_datenbitrate();
    const uint32_t     t_nom_ns   = bitrate == 0 ? 0 : 1000000000U / bitrate;
    const uint32_t     t_daten_ns = !zug.fd || datenrate == 0 ? 0 : 1000000000U / datenrate;
    const uint32_t     soll_ns    = sendezug_dauer_ns(b, t_nom_ns, t_daten_ns);
    const int64_t      abw_ns     = static_cast<int64_t>(e.mittel_ns) - static_cast<int64_t>(soll_ns);
    const uint32_t     abw_betrag = static_cast<uint32_t>(abw_ns < 0 ? -abw_ns : abw_ns);
    char               mittel[16];
    char               soll[16];
    char               abw[16];
    char               daten_teil[40] = "";
    tausendstel(mittel, sizeof(mittel), e.mittel_ns);
    tausendstel(soll, sizeof(soll), soll_ns);
    tausendstel(abw, sizeof(abw), abw_betrag);
    if (zug.fd) {
        snprintf(daten_teil, sizeof(daten_teil), " + %" PRIu32 " Bit x %" PRIu32 " ns", b.daten, t_daten_ns);
    }
    Serial.printf("Zug        Kette %" PRIu32 " (%" PRIu32 " Abstaende): min %" PRIu32 ", max %" PRIu32
                  " us, Mittel %s us; SEQ-Luecken %" PRIu32 ", fremd dazwischen %" PRIu32 "\n",
                  e.kette, e.kette - 1, e.min_us, e.max_us, mittel, e.seq_luecken, e.fremd);
    Serial.printf("Zug        Soll %s us = %" PRIu32 " Bit x %" PRIu32 " ns%s, Pause inbegriffen; Abweichung %s%s us\n",
                  soll, b.nominal, t_nom_ns, daten_teil, abw_ns < 0 ? "-" : "+", abw);
    if (zug.fd) {
        trennung_ausgeben(zug, b, e.mittel_ns);
        return;
    }
    char nominal[48];
    bitzeit_text(nominal, sizeof(nominal),
                 static_cast<uint32_t>(static_cast<uint64_t>(e.mittel_ns) * 1000U / b.nominal));
    Serial.printf("Bitzeit    aus #%" PRIu32 ": nominal %s (%" PRIu32 " Bit je Rahmen)\n", zug.nr, nominal, b.nominal);
}

void zug_befehl(bool kurz_zug)
{
    Ergebnis ergebnis = Ergebnis::ok;
    switch (befehl_zustellen(BefehlTyp::can_zug, Quelle::befehl, kurz_zug ? 1 : 0, QUITTUNG_MS, ergebnis)) {
    case Zustellung::quittiert:
        break;
    case Zustellung::voll:
        Serial.println("FEHLER: Befehls-Queue voll -- kein Zug");
        return;
    case Zustellung::keine_antwort:
        Serial.printf("FEHLER: keine Quittung der Anwendung binnen %" PRIu32 " ms\n", QUITTUNG_MS);
        return;
    }
    if (ergebnis == Ergebnis::laeuft_schon) {
        Serial.println("Zug abgelehnt -- ein Zug laeuft noch");
        return;
    }
    if (ergebnis != Ergebnis::ok) {
        Serial.println("Zug abgelehnt -- CAN nicht bereit oder Moduswechsel");
        return;
    }
    ZugStand       zug;
    StempelZaehler zz;
    const uint32_t start = millis();
    do {
        vTaskDelay(pdMS_TO_TICKS(WARTEN_MS));
        can_zug_lesen(zug, zz);
    } while ((zug.wartet || zug.laeuft) && millis() - start < 2 * CAN_ZUG_ZEITLIMIT_MS);
    zug_auswerten(zug);
}

} // namespace

void cli_zug_hilfe_ausgeben()
{
    Serial.printf("  m  Mitschnitt: die letzten %u Rahmen mit Zeitstempel des Controllers (us)\n",
                  static_cast<unsigned>(CAN_MITSCHNITT_ANZAHL));
    Serial.printf("  z  Sende-Zug: %" PRIu32 " Rahmen im aktuellen Format (Classic 8, FD 64 Byte) -- Abstaende, Bitzeit\n",
                  CAN_ZUG_RAHMEN);
    Serial.println("  k  Sende-Zug kurz mit 8 Byte -- im Format FD zusammen mit z Bitzeit nominal und Daten getrennt");
}

void cli_zug_stempel_ausgeben()
{
    ZugStand       zug;
    StempelZaehler zz;
    can_zug_lesen(zug, zz);
    Serial.printf("Stempel    Mitschnitt %" PRIu32 " Eintraege; TEF gelesen %" PRIu32 ", Ueberlauf %" PRIu32
                  ", SEQ-Luecken %" PRIu32 "; Zug-Rahmen gesendet %" PRIu32 ", empfangen %" PRIu32 "; Zuege %" PRIu32
                  "%s\n",
                  zz.mitschnitt, zz.tef_gelesen, zz.tef_ueberlauf, zz.seq_luecken, zz.zug_tx, zz.zug_rx, zug.nr,
                  zug.wartet || zug.laeuft ? " (einer laeuft)" : "");
}

bool cli_zug_bearbeiten(int zeichen)
{
    switch (zeichen) {
    case 'm':
        mitschnitt_ausgeben();
        return true;
    case 'z':
        zug_befehl(false);
        return true;
    case 'k':
        zug_befehl(true);
        return true;
    default:
        return false;
    }
}

#endif
