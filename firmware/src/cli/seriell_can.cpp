/* Serielle Zeilen und Befehle zu CAN -- Schnittstelle: seriell_can.h.
 * Nur Target, nur CAN-Builds. */
#include "seriell_can.h"

#include <Arduino.h>

#include <cinttypes>
#include <cstdio>

#include "../hal/can_mcp2518fd.h"
#include "../konfig/knoten.h"
#include "../konfig/parameter.h"
#include "../log/log.h"
#if CAN_FD
#include "seriell_zug.h"
#endif

static Zustand kopie; /* Snapshot fuer den laufenden Befehl */

#if CAN_FD
/* Die ganze Bitzeit: begin() prueft nur die Arbitrationsrate (Entwurf 3, 18.2). Abtastpunkt = (1 + PS1) / TQ. */
static void bitzeit_ausgeben()
{
    CanHalBitzeit b;
    can_hal_bitzeit(b);
    const auto promille = [](uint32_t ps1, uint32_t tq) { return tq == 0 ? 0U : (1U + ps1) * 1000U / tq; };
    const uint32_t nominal = promille(b.nominal_ps1, b.nominal_tq);
    const uint32_t daten   = promille(b.daten_ps1, b.daten_tq);
    Serial.printf("CAN        Bitzeit BRP %u; nominal %u TQ (PS1 %u, PS2 %u, SJW %u, Abtastpunkt %" PRIu32 ".%" PRIu32
                  " %%), Daten %u TQ (PS1 %u, PS2 %u, SJW %u, Abtastpunkt %" PRIu32 ".%" PRIu32
                  " %%), TDCO %d, exakt %s; Zeitstempel %" PRIu32 " us; FIFO TX %" PRIu32 ", TEF %" PRIu32
                  ", RX %" PRIu32 "\n",
                  static_cast<unsigned>(b.brp), static_cast<unsigned>(b.nominal_tq), static_cast<unsigned>(b.nominal_ps1),
                  static_cast<unsigned>(b.nominal_ps2), static_cast<unsigned>(b.nominal_sjw), nominal / 10, nominal % 10,
                  static_cast<unsigned>(b.daten_tq), static_cast<unsigned>(b.daten_ps1), static_cast<unsigned>(b.daten_ps2),
                  static_cast<unsigned>(b.daten_sjw), daten / 10, daten % 10, static_cast<int>(b.tdco),
                  b.exakt ? "ja" : "nein", CAN_TBC_TEILER * 1000000U / CAN_SYSCLK_HZ, CAN_FD_TX_FIFO, CAN_FD_TEF,
                  CAN_FD_RX_FIFO);
}
#endif

/* Die Pins nennt die Zeile wie der Auftrag (5.2) -- konfig/pins.h legt sie fest. */
void cli_can_kopf_ausgeben(uint32_t fehler, CanModus modus, bool fd)
{
#if CAN_FD
    if (fehler == 0) {
        Serial.printf("CAN        MCP2518FD begin 0x%08" PRIX32 " ok, %" PRIu32 " bit/s, Daten %" PRIu32
                      " bit/s, RAM %" PRIu32 " Byte, SPI D8/D9/D10 CS D3, INT D2 gepollt, Modus %s, Format %s\n",
                      fehler, can_hal_bitrate(), can_hal_datenbitrate(), can_hal_ram_byte(), betrieb_modus_text(modus),
                      fd ? "FD" : "Classic");
        bitzeit_ausgeben();
        return;
    }
#else
    (void)fd;
    if (fehler == 0) {
        Serial.printf("CAN        MCP2518FD begin 0x%08" PRIX32 " ok, %" PRIu32
                      " bit/s Classic, SPI D8/D9/D10 CS D3, INT D2 gepollt, Modus %s\n",
                      fehler, can_hal_bitrate(), betrieb_modus_text(modus));
        return;
    }
#endif
    Serial.printf("CAN        FEHLER begin 0x%08" PRIX32 ":", fehler);
    const char *trenner = " ";
    for (uint32_t bit = 0; bit < 32; ++bit) {
        const uint32_t maske = 1U << bit;
        if ((fehler & maske) == 0) {
            continue;
        }
        const char *name = can_hal_fehlername(maske);
        Serial.printf("%s%s", trenner, name != nullptr ? name : "?");
        trenner = ", ";
    }
    Serial.println(" -- 5 V am Modul, SPI-Leitungen, Quarz?");
}

void cli_can_hilfe_ausgeben()
{
    Serial.println("  c  CAN: Modus, Rahmen, Fehlerzaehler, Puffer, Flut");
    Serial.println("  p  Ping und L1: Laufzeiten, Latenz, Partner");
    Serial.printf("  f  Flut-Test %" PRIu32 " s mit %" PRIu32 " Heartbeats/s -- f erneut bricht ab\n",
                  FLUT_DAUER_MS / 1000, FLUT_HZ);
    Serial.println("  x  CAN-Modus weiter: Normal -> Schleife extern -> Schleife intern -> Normal");
#if CAN_FD
    Serial.printf("  d  CAN-Format weiter: Classic <-> FD (Daten %" PRIu32 " bit/s) -- der Partner wechselt nicht mit\n",
                  can_hal_datenbitrate());
    cli_zug_hilfe_ausgeben();
#endif
}

void cli_can_tasks_ausgeben(const Zustand &k)
{
    Serial.printf("CAN        Arbeit je Tick max %" PRIu32 " us letzte Sekunde, %" PRIu32 " us seit Start; Polls %"
                  PRIu32 "; ACAN2517Handler Stack frei %" PRIu32 " Byte\n",
                  k.can.max_us_1s, k.can.max_us, k.can.polls, can_hal_handler_stack_frei());
}

static bool zustellen(BefehlTyp typ, uint32_t wert, uint32_t warten_ms, Ergebnis &ergebnis)
{
    switch (befehl_zustellen(typ, Quelle::befehl, wert, warten_ms, ergebnis)) {
    case Zustellung::quittiert:
        return true;
    case Zustellung::voll:
        Serial.println("FEHLER: Befehls-Queue voll -- nichts geschaltet");
        return false;
    case Zustellung::keine_antwort:
        Serial.printf("FEHLER: keine Quittung der Anwendung binnen %" PRIu32 " ms\n", warten_ms);
        return false;
    }
    return false;
}

static const char *warnbits(uint32_t trec, char *puffer, size_t groesse)
{
    const Fehlerzaehler f = betrieb_trec(trec);
    snprintf(puffer, groesse, "%s%s%s%s%s", f.ewarn ? " EWARN" : "", f.rxwarn ? " RXWARN" : "",
             f.txwarn ? " TXWARN" : "", f.rxbp ? " RXBP" : "", f.txbp ? " TXBP" : "");
    return puffer[0] != '\0' ? puffer + 1 : "-";
}

/* Nur ausserhalb der Schleife: dort rechnet der Sender selbst ab (Entwurf 2b, 5.2). */
static void flut_partner_ausgeben(const Zustand &z, uint32_t jetzt)
{
    const FlutPartner &e = z.can.flut_partner;
    const FlutBilanz   b = flut_partner_stand(z, jetzt);
    if (e.laeuft) {
        Serial.printf("Flut       des Partners laeuft: empfangen %" PRIu32 ", Luecken %" PRIu32 ", seit %" PRIu32 " s%s\n",
                      b.empfangen, b.luecken, b.dauer_ms / 1000, b.ab_anfang ? "" : " -- ohne Anfang");
    } else if (e.nr > 0) {
        Serial.printf("Flut       des Partners aus -- letzte (#%" PRIu32 "): empfangen %" PRIu32 ", Luecken %" PRIu32
                      ", rx_ueberlauf %" PRIu32 ", tick_verfehlt +%" PRIu32 ", %s\n",
                      e.nr, b.empfangen, b.luecken, b.rx_ueberlauf, b.verfehlt, flut_ende_text(b.ende));
    } else {
        Serial.println("Flut       des Partners aus -- noch keine");
    }
}

#if CAN_FD
/* Format und Mischbetrieb (Stufe 3, Entwurf 10). */
static void format_ausgeben(const CanBlock &c, uint32_t jetzt)
{
    const Mischbetrieb &m = c.misch;
    char                lage[64];
    if (m.erkannt) {
        snprintf(lage, sizeof(lage), "ja, seit %" PRIu32 " ms, Hinweise %" PRIu32, jetzt - m.seit_ms, m.hinweise);
    } else {
        snprintf(lage, sizeof(lage), "nein");
    }
    Serial.printf("Format     %s, Daten %" PRIu32 " bit/s; Formatwechsel %" PRIu32 ", rx_format %" PRIu32
                  "; Mischbetrieb %s (erkannt %" PRIu32 "-mal)\n",
                  c.wechsel.fd ? "FD" : "Classic", c.wechsel.fd ? c.bitrate_daten : 0U, c.wechsel.format_wechsel,
                  c.rx_format, lage, m.anzahl);
}

/* Diagnose des Partners; die Kennung kommt vom Bus -- was kein ASCII ist, wird "?". */
static void diagnose_ausgeben(const Partner &p, uint32_t jetzt)
{
    if (p.diagnosen == 0) {
        Serial.printf("Diagnose   des Partners noch keine -- nur im Format FD; Partner meldet %s\n",
                      p.heartbeat.fd ? "FD" : "Classic");
        return;
    }
    const SigDiagnose &d = p.diagnose;
    char               kennung[SIG_KENNUNG_ZEICHEN + 1];
    for (unsigned i = 0; i < SIG_KENNUNG_ZEICHEN; ++i) {
        const unsigned char zeichen = static_cast<unsigned char>(d.kennung[i]);
        kennung[i]                  = zeichen < 0x20 || zeichen >= 0x7F ? '?' : static_cast<char>(zeichen);
    }
    kennung[SIG_KENNUNG_ZEICHEN] = '\0';
    Serial.printf("Diagnose   des Partners %s: Heap frei %" PRIu32 " Byte, min. %" PRIu32 "; Takt max %" PRIu32
                  " us, HTTP max %" PRIu32 " us; RTT p50 %u, p95 %u, max %u us; Alter %" PRIu32 " ms, Anzahl %" PRIu32
                  "\n",
                  kennung, d.heap_frei, d.heap_min, d.tick_max_us, d.http_max_us, static_cast<unsigned>(d.rtt_p50_us),
                  static_cast<unsigned>(d.rtt_p95_us), static_cast<unsigned>(d.rtt_max_us), jetzt - p.diagnose_ms,
                  p.diagnosen);
}
#endif

static void can_ausgeben()
{
    snapshot_lesen(kopie);
    const CanBlock     &c     = kopie.can;
    const Fehlerzaehler f     = betrieb_trec(c.trec);
    const uint32_t      jetzt = static_cast<uint32_t>(millis());
    char                bits[40];
    Serial.printf("CAN        begin 0x%08" PRIX32 ", Modus %s%s, OPMOD %u (%s), Zustand %s, %" PRIu32
                  " bit/s, RAM %" PRIu32 " Byte\n",
                  c.fehler_treiber, betrieb_modus_text(c.wechsel.modus),
                  wechsel_laeuft(c.wechsel) ? " (Wechsel laeuft)" : "", static_cast<unsigned>(c.opmod),
                  betrieb_opmod_name(c.opmod), betrieb_zustand_name(c.zustand), c.bitrate, can_hal_ram_byte());
    Serial.printf("Rahmen     rx %" PRIu32 ", tx %" PRIu32 ", tx_voll %" PRIu32 ", rx_stau %" PRIu32 ", rx_fremd %"
                  PRIu32 ", rx_ueberlauf %" PRIu32 "%s\n",
                  c.rx, c.tx, c.tx_voll, c.rx_stau, c.rx_fremd, c.rx_ueberlauf,
                  c.rx_ueberlauf >= 255U ? " (gesaettigt)" : "");
#if CAN_FD
    format_ausgeben(c, jetzt);
    cli_zug_stempel_ausgeben();
#endif
    Serial.printf("Fehler     TEC %u, REC %u, Bus-Off %s, Warnbits %s; Moduswechsel %" PRIu32 ", ohne Antwort %"
                  PRIu32 "\n",
                  static_cast<unsigned>(f.tec), static_cast<unsigned>(f.rec), f.bus_off ? "ja" : "nein",
                  warnbits(c.trec, bits, sizeof(bits)), c.wechsel.wechsel, c.wechsel.zeitueberschreitungen);
    Serial.printf("Treiber    TX-Puffer max %" PRIu32 "/%" PRIu32 ", RX-Puffer max %" PRIu32 "/%" PRIu32 ", Polls %"
                  PRIu32 "; Arbeit je Tick max %" PRIu32 " us letzte Sekunde, %" PRIu32 " us seit Start\n",
                  c.tx_puffer_max, CAN_TX_PUFFER, c.rx_puffer_max, CAN_RX_PUFFER, c.polls, c.max_us_1s, c.max_us);
    Serial.printf("Handler    ACAN2517Handler Stack frei %" PRIu32 " Byte -- blockiert, INT gepollt\n",
                  can_hal_handler_stack_frei());

    const FlutStand &fl    = c.flut;
    const FlutSicht  sicht = flut_sicht(kopie);
    if (fl.laeuft || fl.nachlauf) {
        const uint32_t vergangen = jetzt - fl.start_ms;
        const uint32_t rest_s    = fl.laeuft && vergangen < FLUT_DAUER_MS ? (FLUT_DAUER_MS - vergangen) / 1000 : 0;
        if (sicht.zaehlt_hier) {
            Serial.printf("Flut       %s: gesendet %" PRIu32 ", empfangen %" PRIu32 ", Luecken %" PRIu32 ", tx_voll %"
                          PRIu32 ", noch %" PRIu32 " s\n",
                          fl.laeuft ? "laeuft" : "Nachlauf", fl.gesendet, sicht.empfangen, sicht.luecken, fl.tx_voll,
                          rest_s);
        } else {
            Serial.printf("Flut       %s: gesendet %" PRIu32 ", tx_voll %" PRIu32 ", noch %" PRIu32
                          " s -- Empfang zaehlt der Partner\n",
                          fl.laeuft ? "laeuft" : "Nachlauf", fl.gesendet, fl.tx_voll, rest_s);
        }
    } else if (fl.nr > 0 && sicht.zaehlt_hier) {
        Serial.printf("Flut       aus -- letzte (#%" PRIu32 "): gesendet %" PRIu32 ", empfangen %" PRIu32 ", Luecken %"
                      PRIu32 ", tx_voll %" PRIu32 "\n",
                      fl.nr, fl.gesendet, sicht.empfangen, sicht.luecken, fl.tx_voll);
    } else if (fl.nr > 0) {
        Serial.printf("Flut       aus -- letzte (#%" PRIu32 "): gesendet %" PRIu32 ", tx_voll %" PRIu32
                      " -- Empfang zaehlt der Partner\n",
                      fl.nr, fl.gesendet, fl.tx_voll);
    } else {
        Serial.println("Flut       aus -- noch keine");
    }
    if (!betrieb_schleife(c.wechsel.modus)) {
        flut_partner_ausgeben(kopie, jetzt);
    }
}

static void ping_ausgeben()
{
    snapshot_lesen(kopie);
    const Kreuz   &k     = kopie.kreuz;
    const Partner &p     = k.partner;
    const uint32_t jetzt = static_cast<uint32_t>(millis());
    const uint32_t alter = p.alive_empfangen == 0 ? 0 : jetzt - p.letzter_hb_ms; /* nie gehoert: kein Alter */
    Serial.printf("Ping       gesendet %" PRIu32 ", Pongs %" PRIu32 ", fremd %" PRIu32 "; RTT letzte %" PRIu32
                  " us, p50 %" PRIu32 " us, p95 %" PRIu32 " us, max %" PRIu32 " us\n",
                  k.pings, k.pongs, k.pong_fremd, k.rtt_letzte_us, kopie.latenz.rtt_p50_us, kopie.latenz.rtt_p95_us,
                  k.rtt_max_us);
    Serial.printf("L1         Anzahl %" PRIu32 ", letzte %" PRIu32 " us, direkt %" PRIu32 " us, p95 %" PRIu32
                  " us, max %" PRIu32 " us, ueber %" PRIu32 " ms %" PRIu32 "; Quittungen fremd %" PRIu32 "\n",
                  k.l1_anzahl, k.l1_letzte_us, k.l1_direkt_us, kopie.latenz.l1_p95_us, k.l1_max_us,
                  L1_DEADLINE_US / 1000, k.deadline_verfehlt, k.quittung_fremd);
    Serial.printf("Partner    %s, Alter %" PRIu32 " ms, Alive %u, empfangen %" PRIu32 ", verpasst %" PRIu32
                  ", Timeouts %" PRIu32 ", Neustarts %" PRIu32 "%s\n",
                  partner_lage_name(p.lage), alter, static_cast<unsigned>(p.heartbeat.alive), p.alive_empfangen,
                  p.verpasst, p.timeouts, p.neustarts,
                  betrieb_schleife(kopie.can.wechsel.modus) ? " -- Schleife: Partner = dieser Knoten" : "");
#if CAN_FD
    diagnose_ausgeben(p, jetzt);
#endif
}

static void flut_befehl()
{
    Ergebnis ergebnis = Ergebnis::ok;
    if (!zustellen(BefehlTyp::flut, 0, QUITTUNG_MS, ergebnis)) {
        return;
    }
    snapshot_lesen(kopie);
    if (ergebnis == Ergebnis::nicht_bereit) {
        log_zeile("Flut nicht moeglich -- CAN nicht bereit, Moduswechsel oder Nachlauf der letzten Flut\n");
    } else if (kopie.can.flut.laeuft) {
        log_zeile("Flut laeuft: %" PRIu32 " Heartbeats/s ueber %" PRIu32 " s -- f erneut bricht ab\n", FLUT_HZ,
                  FLUT_DAUER_MS / 1000);
    } else {
        log_zeile("Flut abgebrochen -- die Bilanz folgt nach %" PRIu32 " ms Nachlauf\n", FLUT_NACHLAUF_MS);
    }
}

/* Erfolg und Zeitlimit meldet die Anwendung selbst (Log-Saetze can_modus und
 * can_modus_fehler); hier nur die Ablehnung. */
static void modus_befehl()
{
    Ergebnis ergebnis = Ergebnis::ok;
    if (!zustellen(BefehlTyp::can_modus, 0, MODUS_QUITTUNG_MS, ergebnis)) {
        return;
    }
    if (ergebnis == Ergebnis::laeuft_schon) {
        log_zeile("CAN Moduswechsel abgelehnt -- ein Wechsel oder die Flut laeuft\n");
    } else if (ergebnis == Ergebnis::nicht_bereit) {
        log_zeile("CAN Moduswechsel abgelehnt -- begin() ist gescheitert\n");
    }
}

#if CAN_FD
/* d: umschalten (wert 2). Erfolg und Zeitlimit meldet die Anwendung (can_modus, can_modus_fehler). */
static void format_befehl()
{
    Ergebnis ergebnis = Ergebnis::ok;
    if (!zustellen(BefehlTyp::can_format, 2, MODUS_QUITTUNG_MS, ergebnis)) {
        return;
    }
    if (ergebnis == Ergebnis::laeuft_schon) {
        log_zeile("CAN Formatwechsel abgelehnt -- ein Wechsel oder die Flut laeuft\n");
    } else if (ergebnis == Ergebnis::nicht_bereit) {
        log_zeile("CAN Formatwechsel abgelehnt -- begin() ist gescheitert\n");
    }
}
#endif

bool cli_can_bearbeiten(int zeichen)
{
    switch (zeichen) {
    case 'c':
        can_ausgeben();
        return true;
    case 'p':
        ping_ausgeben();
        return true;
    case 'f':
        flut_befehl();
        return true;
    case 'x':
        modus_befehl();
        return true;
#if CAN_FD
    case 'd':
        format_befehl();
        return true;
    case 'm':
    case 'z':
    case 'k':
        return cli_zug_bearbeiten(zeichen);
#endif
    default:
        return false;
    }
}
