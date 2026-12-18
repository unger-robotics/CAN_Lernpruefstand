/* Sende-Zug -- Rahmen, Bitzahl und Auswertung der Stempelabstaende (Befehle z und k).
 *
 * Zweck:          Ein Zug sind CAN_ZUG_RAHMEN gleiche Rahmen ohne Luecke auf dem Bus. Ihre Stempel aus
 *                 der Transmit Event FIFO liegen je eine Rahmendauer samt Pause auseinander; mit der
 *                 Bitzahl des Rahmens ergibt sich daraus die Bitzeit. Kennungen 0x7AA (A) und 0x7AB (B)
 *                 mit Fuellmuster 0x55: niedrigste Prioritaet, ausserhalb des Signalkatalogs, ohne
 *                 dynamisches Stopfbit. docs/entwurf/stufe-3.md, 18.6 und 18.7.
 * Besitzer-Task:  keiner; app/can_zug baut den Rahmen, cli/seriell_zug wertet in task_http aus.
 * Schnittstelle:  sendezug_bits() zaehlt je Rate, Pause (3 Bit) inbegriffen, BRS nominal und den
 *                 CRC-Begrenzer als Datenbit -- die Summe beider Teilbits ist t_nom + t_Daten, gleich
 *                 wo die Abtastpunkte liegen. Stopfen: Classic von SOF bis CRC-Ende, FD von SOF bis
 *                 Datenende; im FD-CRC-Feld nur feste Stopfbits (6 bei CRC-17, 7 bei CRC-21).
 * Zeitverhalten:  sendezug_bits() rund 600 Bitschritte, nur in task_http.
 * Quellen:        Feldbreiten nach ISO 11898-1:2015 aus dem Gedaechtnis [Einschaetzung], wie in
 *                 tools/can_modell.py; CRC-15 mit Polynom 0x4599, Pruefwert "123456789" -> 0x059E.
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstdint>

#include "../hal/can_frame.h"
#include "mitschnitt.h"

inline constexpr uint32_t SENDEZUG_ID_A   = 0x7AA;
inline constexpr uint32_t SENDEZUG_ID_B   = 0x7AB;
inline constexpr uint8_t  SENDEZUG_MUSTER = 0x55;

uint32_t sendezug_id(uint8_t knoten_nr); /* 1 = A, sonst B */
bool     sendezug_kennung(uint32_t id);  /* Zug-Rahmen beider Knoten */

/* Rahmen des Zugs: Kennung, Format (fd = FD mit BRS), Laenge mit Fuellmuster. */
CanFrame sendezug_frame(uint32_t id, bool fd, uint8_t laenge);

/* CRC-15 von CAN ueber ganze Bytes, MSB zuerst, Startwert 0. */
uint16_t sendezug_crc15(const uint8_t daten[], uint32_t n);

struct SendezugBits {
    uint32_t nominal = 0;  /* Bitzeiten mit der nominalen Rate */
    uint32_t daten   = 0;  /* Bitzeiten der Datenphase; Classic 0 */
};

/* Datenrahmen mit 11-Bit-Kennung; FD immer mit BRS. laenge: Classic 0-8, FD 0-8, 12, 16, 20, 24, 32, 48, 64. */
SendezugBits sendezug_bits(bool fd, uint32_t id, const uint8_t daten[], uint8_t laenge);

/* Dauer samt Pause in ns. */
uint32_t sendezug_dauer_ns(SendezugBits b, uint32_t t_nom_ns, uint32_t t_daten_ns);

struct SendezugErgebnis {
    uint32_t tef         = 0;  /* Zug-Eintraege (tx, Kennung) ab dem Auftrag */
    uint32_t kette       = 0;  /* laengste Kette: SEQ fortlaufend, kein fremder Eintrag dazwischen */
    uint32_t min_us      = 0;  /* Abstaende in der Kette */
    uint32_t max_us      = 0;
    uint32_t summe_us    = 0;
    uint32_t mittel_ns   = 0;  /* summe / (kette - 1); 0 ohne Abstand */
    uint32_t seq_luecken = 0;  /* zwischen aufeinanderfolgenden Zug-Eintraegen */
    uint32_t fremd       = 0;  /* fremde Eintraege zwischen dem ersten und dem letzten Zug-Eintrag */
    uint32_t bis_sof_us  = 0;  /* Auftrag bis zum Stempel des ersten Zug-Eintrags */
};

/* geordnet: aus mitschnitt_ordnen(). Empfaenge mit derselben Kennung (eigenes Echo in der Schleife)
 * zaehlen nicht als fremd. */
SendezugErgebnis sendezug_auswerten(const MitschnittEintrag geordnet[], uint32_t n, uint32_t id, uint32_t t_auftrag_us);

struct SendezugTrennung {
    bool     gueltig    = false;
    uint32_t t_nom_ps   = 0;
    uint32_t t_daten_ps = 0;
};

/* Zwei Zuege im Format FD mit gleicher Nominalbitzahl und verschiedener Datenbitzahl: t_Daten aus der
 * Differenz, t_nom aus dem kurzen. */
SendezugTrennung sendezug_trennen(SendezugBits lang, uint32_t lang_ns, SendezugBits kurz, uint32_t kurz_ns);
