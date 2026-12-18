/* Serielle Befehle -- Schnittstelle: seriell.h. Nur Target. */
#include "seriell.h"

#include <Arduino.h>

#include <cinttypes>

#include "../app/anwendung.h"
#include "../diag/pegelprobe.h"
#include "../konfig/knoten.h"
#include "../konfig/parameter.h"
#include "../konfig/pins.h"
#include "../log/log.h"
#include "../net/http_api.h"
#include "../net/wlan.h"

#if CAN_AKTIV
#include "seriell_can.h"
#endif

static Zustand kopie; /* Snapshot fuer den laufenden Befehl */

void cli_chip_ausgeben()
{
    Serial.printf("Chip       %s Rev. %d, %d Kerne, %" PRIu32 " MHz\n", ESP.getChipModel(),
                  ESP.getChipRevision(), ESP.getChipCores(), ESP.getCpuFreqMHz());
    /* Flash: Groesse aus der JEDEC-ID des Chips, nicht aus der Partitionstabelle.
     * PSRAM: was davon als Heap bereitsteht -- etwas weniger als verbaut. */
    Serial.printf("Flash      %" PRIu32 " MB laut Flash-ID\n", ESP.getFlashChipSize() / BYTE_JE_MB);
    Serial.printf("PSRAM      %.2f MB als Heap\n",
                  ESP.getPsramSize() / static_cast<double>(BYTE_JE_MB));

    const uint64_t mac = ESP.getEfuseMac();
    Serial.print("MAC        ");
    for (int i = 0; i < 6; ++i) {
        Serial.printf("%s%02X", i == 0 ? "" : ":", static_cast<unsigned>((mac >> (8 * i)) & 0xFFU));
    }
    Serial.println();

    Serial.printf("ESP-IDF    %s, Arduino-Kern %d.%d.%d\n", ESP.getSdkVersion(),
                  ESP_ARDUINO_VERSION_MAJOR, ESP_ARDUINO_VERSION_MINOR, ESP_ARDUINO_VERSION_PATCH);
}

void cli_pullup_ausgeben(bool gehalten)
{
    Serial.printf("Pull-up D1 %s\n",
                  gehalten ? "extern, haelt gegen den internen Pull-down  ok"
                           : "FEHLT? D1 fiel gegen den internen Pull-down auf LOW -- "
                             "oder der Taster war gedrueckt");
}

void cli_pwm_ausgeben(const LedZustand &led)
{
    if (led.pwm_hz == 0) {
        Serial.println("PWM D0     FEHLER: ledcSetup() lieferte 0 -- Frequenz oder Aufloesung?");
        return;
    }
    Serial.printf("PWM D0     %" PRIu32 " Hz, %u Bit, LEDC-Kanal %u -- LED an: %" PRIu32
                  " %%, Tastgrad HIGH %" PRIu32 "/%" PRIu32 "\n",
                  led.pwm_hz, static_cast<unsigned>(PWM_BITS), static_cast<unsigned>(PWM_KANAL),
                  led.hell_prozent, tastgrad(led.hell_prozent), PWM_PERIODE);
}

void cli_pegel_ausgeben(const Pegelprobe &p)
{
    Serial.printf("D0 LED     Soll %-3s %3" PRIu32 " %%  Pad %-4s %5.1f %% von %" PRIu32
                  " Proben  %s\n",
                  p.led_soll ? "an" : "aus", p.soll_prozent, LED_AN == LOW ? "LOW" : "HIGH",
                  p.ist_prozent, p.proben,
                  !p.gueltig ? "UNGUELTIG -- keine Probe im Fenster"
                  : p.ok     ? "ok"
                             : "ABWEICHUNG -- zieht aussen etwas an D0?");
    const bool gedrueckt = p.d1_high == (TASTER_GEDRUECKT == HIGH);
    Serial.printf("D1 Taster  Pad %-4s  -> %s\n", p.d1_high ? "HIGH" : "LOW",
                  gedrueckt ? "gedrueckt" : "offen");
}

void cli_hilfe_ausgeben(const LedZustand &led)
{
    Serial.println("Befehle (ein Zeichen):");
    Serial.println("  s  Status: Chip, WLAN, PWM, Pegel, Zaehler");
    Serial.println("  l  LED umschalten -- unabhaengig vom Taster");
    Serial.println("  b  LED dreimal blinken");
    Serial.println("  t  Tasks: Takt, Laufzeiten, Stacks, Verworfenes");
#if CAN_AKTIV
    cli_can_hilfe_ausgeben();
#endif
    Serial.println("  h  diese Hilfe");
#if CAN_AKTIV
    (void)led;
    Serial.println("Taster: jeder Druck schaltet die LED des Partners um (Schleife: die eigene ueber CAN).");
#else
    Serial.printf("Taster: jeder Druck schaltet die LED um (Leuchtanteil %" PRIu32 " %%).\n",
                  led.hell_prozent);
#endif
    Serial.println("Rohflanken je Flanke: 1 = sauber, mehr = geprellt.");
    Serial.println("Dashboard: Adresse in der Zeile WLAN (s); Leuchtanteil und Frequenz nur dort.");
}

/* Befehl an die Anwendung; bei voller Queue oder ohne Quittung eine Zeile und false. */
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

static void status_ausgeben()
{
    snapshot_lesen(kopie);
    cli_chip_ausgeben();
    wlan_ausgeben();
    cli_pullup_ausgeben(kopie.pullup_gehalten);
    cli_pwm_ausgeben(kopie.led);
    Ergebnis ergebnis = Ergebnis::laeuft_schon;
    if (!blinkt(kopie.led) && zustellen(BefehlTyp::pegel_messen, 0, PEGEL_QUITTUNG_MS, ergebnis)) {
        log_leeren(); /* Tasterzeilen aus der Wartezeit vor den Pegelzeilen */
        snapshot_lesen(kopie);
    }
    if (ergebnis == Ergebnis::ok) {
        cli_pegel_ausgeben(kopie.pegel);
    } else if (ergebnis == Ergebnis::laeuft_schon) {
        Serial.println("D0 LED     Pegelprobe ausgelassen -- Blinktest laeuft");
    } else {
        Serial.println("D0 LED     Pegelprobe ohne Ergebnis -- Zeitlimit");
    }
    Serial.printf("Betaetigungen %" PRIu32 ", Rohflanken gesamt %" PRIu32 "\n",
                  kopie.taster.betaetigungen, kopie.rohflanken);
    Serial.printf("Laufzeit %.1f s, freier Heap %" PRIu32 " Byte\n", millis() / 1000.0,
                  ESP.getFreeHeap());
}

/* Nur die besetzten Faecher als "von-bis Anzahl"; ein gesaettigtes Fach traegt ein "+". */
static void abstaende_ausgeben(const Verteilung &v)
{
    Serial.printf("Abstaende  %" PRIu32 " seit Start, max %" PRIu32 " us; je %" PRIu32 " us:", v.anzahl,
                  v.max_us, LATENZ_FACH_US);
    const char *trenner = " ";
    for (size_t i = 0; i < LATENZ_FAECHER; ++i) {
        if (v.fach[i] == 0) {
            continue;
        }
        const uint32_t von = static_cast<uint32_t>(i) * LATENZ_FACH_US;
        Serial.printf("%s%" PRIu32 "-%" PRIu32 " %u%s", trenner, von, von + LATENZ_FACH_US,
                      static_cast<unsigned>(v.fach[i]), v.fach[i] == UINT16_MAX ? "+" : "");
        trenner = ", ";
    }
    if (v.ueberlauf > 0) {
        Serial.printf("%sab %" PRIu32 " %" PRIu32, trenner,
                      static_cast<uint32_t>(LATENZ_FAECHER) * LATENZ_FACH_US, v.ueberlauf);
    }
    Serial.println();
}

/* Wann die Ausreisser fielen (Entwurf Stufe 2a, 4.3): der letzte Tick ohne Warten und der mit
 * der laengsten Arbeit, in Knoten-Builds samt dessen Rahmen. */
static void zuletzt_ausgeben(const Laufzeit &l)
{
    char ohne[24] = "keiner";
    if (l.tick_ohne_warten > 0) {
        snprintf(ohne, sizeof(ohne), "bei %.3f s", l.ohne_warten_ms / 1000.0);
    }
#if CAN_AKTIV
    Serial.printf("Zuletzt    ohne Warten %s; laengste Arbeit %" PRIu32 " us bei %.3f s (rx %u, tx %u)\n", ohne,
                  l.anwendung_max_us, l.anwendung_max_ms / 1000.0, static_cast<unsigned>(l.anwendung_max_rx),
                  static_cast<unsigned>(l.anwendung_max_tx));
#else
    Serial.printf("Zuletzt    ohne Warten %s; laengste Arbeit %" PRIu32 " us bei %.3f s\n", ohne, l.anwendung_max_us,
                  l.anwendung_max_ms / 1000.0);
#endif
}

/* Die Zahlen zu LNFA-06 und -07 und zu den Stacks aus Auftrag 5.3. */
static void tasks_ausgeben()
{
    snapshot_lesen(kopie);
    const Laufzeit &l = kopie.lauf;
    Serial.printf("Takt       Abweichung max %" PRIu32 " us letzte Sekunde, %" PRIu32
                  " us seit Start; verfehlt %" PRIu32 " (Abstand ueber %" PRIu32 " us)\n",
                  l.tick_max_us_1s, l.tick_max_us, l.tick_verfehlt, TICK_VERFEHLT_US);
    Serial.printf("Frueh      eigen %" PRIu32 " (holt auf), fremd %" PRIu32
                  " (ohne); Abstand unter %" PRIu32 " us; ohne Warten %" PRIu32 "; Zeitlimit %" PRIu32
                  "; Ticks %" PRIu32 "\n",
                  l.tick_frueh_eigen, l.tick_frueh_fremd, TICK_FRUEH_US, l.tick_ohne_warten, l.tick_zeitlimit,
                  l.ticks);
    abstaende_ausgeben(l.abstaende);
    Serial.printf("Anwendung  Arbeit je Tick max %" PRIu32 " us letzte Sekunde, %" PRIu32
                  " us seit Start; Stack frei %" PRIu32 " Byte\n",
                  l.anwendung_max_us_1s, l.anwendung_max_us, anwendung_stack_frei());
    zuletzt_ausgeben(l);
    Serial.printf("Diagnose   Pegelprobe max %" PRIu32 " us, letzte #%" PRIu32 " mit %" PRIu32
                  " Proben, groesste Luecke %" PRIu32 " us; Stack frei %" PRIu32 " Byte\n",
                  l.diag_max_us, kopie.pegel.nr, kopie.pegel.proben, kopie.pegel.luecke_max_us,
                  pegel_stack_frei());
    Serial.printf("HTTP       handleClient max %.1f ms; Stack frei %u Byte\n",
                  http_laengste_us() / 1000.0, static_cast<unsigned>(uxTaskGetStackHighWaterMark(nullptr)));
    Serial.printf("Verworfen  Log %" PRIu32 ", Befehle %" PRIu32 ", Pegelproben %" PRIu32
                  ", Zeitueberschreitungen %" PRIu32 "\n",
                  kopie.log_verworfen, befehle_verworfen(), kopie.pegel_verworfen,
                  kopie.pegel_zeitueberschreitung);
    Serial.printf("Heap       frei %" PRIu32 " Byte, min. %" PRIu32 " Byte seit Start; Laufzeit %.1f s\n",
                  ESP.getFreeHeap(), ESP.getMinFreeHeap(), millis() / 1000.0);
#if CAN_AKTIV
    cli_can_tasks_ausgeben(kopie);
#endif
}

void cli_bearbeiten()
{
    if (Serial.available() <= 0) {
        return;
    }
    const int zeichen = Serial.read();
    log_leeren();
    Ergebnis ergebnis = Ergebnis::ok;
    switch (zeichen) {
    case 's':
        status_ausgeben();
        break;
    case 'l':
        if (zustellen(BefehlTyp::led_umschalten, 0, QUITTUNG_MS, ergebnis)) {
            snapshot_lesen(kopie);
            log_zeile("LED %s (Befehl)\n", kopie.led.soll ? "an" : "aus");
        }
        break;
    case 'b':
        if (zustellen(BefehlTyp::blinken, BLINK_ANZAHL, QUITTUNG_MS, ergebnis)
            && ergebnis == Ergebnis::laeuft_schon) {
            Serial.println("Blinktest laeuft schon");
        }
        break;
    case 't':
        tasks_ausgeben();
        break;
    case 'h':
    case '?':
        snapshot_lesen(kopie);
        cli_hilfe_ausgeben(kopie.led);
        break;
    case '\r':
    case '\n':
    case ' ':
        break;
    default:
#if CAN_AKTIV
        if (cli_can_bearbeiten(zeichen)) {
            break;
        }
#endif
        Serial.printf("unbekannt: '%c' -- h fuer Hilfe\n", zeichen);
        break;
    }
}
