/* Mitschnitt -- Nachrichtenpuffer mit den Zeitstempeln des Controllers (Befehl m).
 *
 * Zweck:          die letzten CAN_MITSCHNITT_ANZAHL Rahmen beider Richtungen mit ihrem Stempel aus dem
 *                 MCP2518FD: Empfang aus dem RX-Objekt, Senden aus der Transmit Event FIFO.
 *                 docs/entwurf/stufe-3.md, 2.6 und 18.5.
 * Besitzer-Task:  keiner; app/can_zug haelt den Puffer, schreibt aus task_anwendung und gibt
 *                 task_http Kopien unter einem Spinlock.
 * Schnittstelle:  eintragen in Ankunftsreihenfolge -- je Tick erst die Empfaenge, dann die TEF,
 *                 jede Quelle fuer sich zeitlich geordnet. mitschnitt_ordnen() mischt beide nach
 *                 dem Stempel, auch ueber den Ueberlauf des 32-Bit-Zaehlers hinweg, solange alle
 *                 Eintraege weniger als 2^31 us (rund 35 min) auseinanderliegen [abgeleitet].
 * Zeitverhalten:  eintragen O(1); ordnen O(n^2) mit n <= 64, nur in task_http.
 * Quellen:        MCP2518FD DS20006027B, S. 67 (RXMSGTS) und S. 68 (TXMSGTS).
 * Hostfaehig:     ja.
 */
#pragma once

#include <cstddef>
#include <cstdint>

#include "../hal/can_frame.h"
#include "../konfig/parameter.h"

struct MitschnittEintrag {
    CanStempel s;
    uint32_t   nr = 0;  /* laufende Nummer ab 1; eine Luecke zeigt, was der Ringpuffer verdraengt hat */
};

struct Mitschnitt {
    MitschnittEintrag e[CAN_MITSCHNITT_ANZAHL] = {};
    uint32_t          geschrieben              = 0;  /* seit dem letzten Leeren */
};

void mitschnitt_leeren(Mitschnitt &m);
void mitschnitt_eintragen(Mitschnitt &m, const CanStempel &s);

/* true: a liegt vor b (Differenz als int32_t, also ueber den Ueberlauf hinweg). */
bool mitschnitt_vor(uint32_t a_us, uint32_t b_us);

/* Die gueltigen Eintraege nach dem Stempel geordnet, aelteste zuerst; bei gleichem Stempel nach nr.
 * Liefert ihre Zahl, hoechstens max. */
uint32_t mitschnitt_ordnen(const Mitschnitt &m, MitschnittEintrag aus[], uint32_t max);
