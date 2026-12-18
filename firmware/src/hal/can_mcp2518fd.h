/* MCP2518FD ueber ACAN2517FD 2.1.16 -- der CAN-Adapter, INT als Pegel gepollt.
 *
 * Zweck:          Controller einrichten (500 kbit/s Classic; FD-faehig 1 Mbit/s nominal, 5 Mbit/s in der
 *                 Datenphase, 64-Byte-FIFOs und Zeitstempel -- docs/entwurf/stufe-3.md, 18; Startmodus),
 *                 Rahmen senden und empfangen, Betriebsart anfordern und lesen,
 *                 Fehlerzaehler und Pufferstaende. Die Bibliothek laeuft ohne INT-Pin:
 *                 receive() pollt den Controller selbst, und alle Aufrufe kommen aus
 *                 einer Task -- so gibt es keinen Wettlauf um den Empfangspuffer
 *                 (docs/entwurf/stufe-2a.md, 1.1 und 2.1). Wessen Nachricht ein Rahmen
 *                 ist, entscheidet nicht der Adapter, sondern can/signale.
 * Besitzer-Task:  can_hal_starten() in setup(), danach nur task_anwendung. Ausnahmen,
 *                 die jede Task rufen darf: can_hal_bitrate(), can_hal_ram_byte(),
 *                 can_hal_handler_stack_frei(), can_hal_bitzeit(). SPI nur aus task_anwendung --
 *                 auch can_hal_zeit() nie aus task_http.
 * Schnittstelle:  ohne ACAN- und Arduino-Typen; Rahmen als CanFrame (hal/can_frame.h),
 *                 Betriebsart als OPMOD-Wert (can/betrieb.h). Das Format jedes Rahmens
 *                 steht in CanFrame.fd; welches gilt, entscheidet can/signale. Rahmen mit
 *                 29-Bit-Kennung und Remote-Rahmen kommen mit Kennung UINT32_MAX an.
 * Zeitverhalten:  can_hal_starten() einige 10 ms (begin() wartet bis 2 + 10 ms).
 *                 can_hal_empfangen() ohne Arbeit ein digitalRead(), sonst je receive()
 *                 eine SPI-Transaktion mit gesperrten Interrupts auf diesem Kern
 *                 [abgeleitet: unter 150 us je Rahmen; gemessen als can.max_us].
 *                 Senden, Modus und Diagnose je eine Transaktion; ein 64-Byte-Rahmen
 *                 schreibt 74 statt 18 Byte (ACAN2517FD.cpp:680-695).
 * Quellen:        ACAN2517FD 2.1.16 (GitHub-Tag): receive() ACAN2517FD.cpp:791-819,
 *                 isr_poll_core() :890-936, tryToSend() :583-611, available() :772-787,
 *                 setOperationMode() :1231-1235, Einstellungen ACAN2517FDSettings.h;
 *                 Pins variants/XIAO_ESP32S3/pins_arduino.h, SPI.begin() SPI.h:63.
 */
#pragma once

#include <cstdint>

#include "can_frame.h"

/* begin() mit den Einstellungen aus Entwurf 2.2, danach die Betriebsart opmod_start.
 * 0 = ok, sonst die Fehlerbits von begin(). */
uint32_t can_hal_starten(uint8_t opmod_start);

/* Name eines Fehlerbits von begin() ohne das k, etwa "RequestedModeTimeOut";
 * nullptr fuer ein Bit, das die Bibliothek nicht kennt. */
const char *can_hal_fehlername(uint32_t bit);

struct CanHalEmpfang {
    uint32_t polls = 0;      /* Aufrufe von receive() in diesem Tick */
    bool     stau  = false;  /* max erreicht, und im Treiber liegen noch Rahmen */
};

/* Holt bis zu max Rahmen. Ohne Arbeit -- D2 HIGH, Sendepuffer des Treibers leer,
 * kein Rest aus dem letzten Aufruf -- ohne SPI. */
uint32_t can_hal_empfangen(CanFrame ziel[], uint32_t max, CanHalEmpfang &info);

/* false: Controller-FIFO und Treiberpuffer sind voll. true heisst nur "angenommen". */
bool can_hal_senden(const CanFrame &frame);

void    can_hal_modus_anfordern(uint8_t opmod);
uint8_t can_hal_modus_lesen();

struct CanHalDiagnose {
    uint32_t trec          = 0;  /* CiTREC roh */
    uint32_t bdiag1        = 0;  /* BDIAG1, nur bei Bus-Off gelesen */
    uint32_t rx_ueberlauf  = 0;  /* Ueberlaeufe des Controller-Empfangs-FIFO, saettigt bei 255 */
    uint32_t tx_puffer     = 0;  /* Rahmen im Sendepuffer des Treibers */
    uint32_t tx_puffer_max = 0;
    uint32_t rx_puffer_max = 0;
};

void can_hal_diagnose(CanHalDiagnose &aus);

/* Nach einem Moduswechsel: der Ueberlaufzaehler beginnt bei 0. */
void can_hal_ueberlauf_zuruecksetzen();

/* ---- Nur FD-faehige Builds (docs/entwurf/stufe-3.md, 18): Laborfassung lib_fd/ACAN2517FD mit Zeitstempeln
 * des Controllers. Ausserhalb von CAN_FD nicht definiert -- ein Aufruf scheitert beim Linken. */

/* Stempel der Rahmen aus dem letzten can_hal_empfangen(), gleicher Index wie dort. */
const CanStempel *can_hal_rx_stempel();

/* Holt bis zu max Eintraege der Transmit Event FIFO. Bei D2 HIGH ohne SPI: TEFIE zieht INT, solange sie nicht leer ist. */
uint32_t can_hal_tef_holen(CanStempel ziel[], uint32_t max);

uint32_t can_hal_zeit();                /* Time Base Counter, us */
uint32_t can_hal_tef_ueberlauf();       /* Ueberlaeufe der TEF seit begin() */

/* Sende-Zug: anzahl gleiche Rahmen ohne Luecke; nur bei leerem Sende-FIFO. Liefert die eingereihten, sonst 0. */
uint32_t can_hal_zug_senden(const CanFrame &frame, uint32_t anzahl);

struct CanHalBitzeit {
    uint16_t brp         = 0;
    uint16_t nominal_tq  = 0;
    uint16_t nominal_ps1 = 0;
    uint8_t  nominal_ps2 = 0;
    uint8_t  nominal_sjw = 0;
    uint8_t  daten_tq    = 0;
    uint8_t  daten_ps1   = 0;
    uint8_t  daten_ps2   = 0;
    uint8_t  daten_sjw   = 0;
    int8_t   tdco        = 0;
    bool     exakt       = false;  /* beide Raten ohne Abweichung */
};

/* Bitzeit laut Einstellungen; jede Task darf lesen (eine Kopie aus setup()). */
void can_hal_bitzeit(CanHalBitzeit &aus);

uint32_t can_hal_bitrate();             /* laut Einstellungen; 0 vor dem Start */
uint32_t can_hal_datenbitrate();        /* Datenphase laut Einstellungen; 0 in Classic-Builds */
uint32_t can_hal_ram_byte();            /* Controller-RAM der FIFOs laut Einstellungen */
uint32_t can_hal_handler_stack_frei();  /* ACAN2517Handler -- blockiert, 0 ohne Handle */
