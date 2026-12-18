/* MCP2518FD -- Schnittstelle: can_mcp2518fd.h. Nur Target, nur in CAN-Builds. */
#include "can_mcp2518fd.h"

#include <ACAN2517FD.h>
#include <Arduino.h>
#include <SPI.h>

#include <cstring>

#include "../konfig/knoten.h"
#include "../konfig/parameter.h"
#include "../konfig/pins.h"

/* FD-faehige Builds brauchen die Laborfassung mit Zeitstempeln (lib_fd/, platformio.ini [knoten_fd]); die Classic-Builds
 * die Registry-Fassung, mit der Stufe 2b gemessen ist (docs/entwurf/stufe-3.md, 18.4). */
#if CAN_FD && !defined(ACAN2517FD_LABOR_PATCH)
#error "knoten_*_fd ohne lib_fd/ACAN2517FD -- platformio.ini, Abschnitt [knoten_fd]"
#endif
#if !CAN_FD && defined(ACAN2517FD_LABOR_PATCH)
#error "Classic-Build mit lib_fd/ACAN2517FD -- knoten_a/_b binden pierremolinaro/ACAN2517FD@2.1.16"
#endif

/* INT 255: begin() setzt weder pinMode() noch attachInterrupt(), und receive() pollt
 * selbst (ACAN2517FD.cpp:793-796). Die Handler-Task legt begin() trotzdem an
 * (:504-506); ohne isr() und poll() wartet sie dauerhaft auf ihre Semaphore. */
static ACAN2517FD   can(PIN_CAN_CS, SPI, 255);
static CANFDMessage empfang;             /* nicht auf dem Stack von task_anwendung */
static CANFDMessage senden;
static uint32_t     bitrate      = 0;
static uint32_t     datenbitrate = 0;
static uint32_t     ram_byte     = 0;
static bool         rest     = false;    /* im Treiber lagen nach dem letzten Aufruf noch Rahmen */
static TaskHandle_t handler  = nullptr;

#if CAN_FD
static CanStempel    rx_stempel[CAN_RX_JE_TICK]; /* zum letzten can_hal_empfangen() */
static CanHalBitzeit bitzeit;

static CanFormat format_aus(CANFDMessage::Type typ)
{
    switch (typ) {
    case CANFDMessage::CANFD_WITH_BIT_RATE_SWITCH: return CanFormat::fd_brs;
    case CANFDMessage::CANFD_NO_BIT_RATE_SWITCH:   return CanFormat::fd;
    default:                                       return CanFormat::classic;
    }
}

/* Die Laborfassung zaehlt den TBC und stempelt Empfang und TEF (docs/entwurf/stufe-3.md, 18.4). */
static void stempel_einstellen(ACAN2517FDSettings &e)
{
    e.mTimeBaseCounterEnabled   = true;
    e.mTimeBaseCounterPrescaler = static_cast<uint16_t>(CAN_TBC_TEILER - 1);
    e.mReceiveTimeStampEnabled  = true;
    e.mControllerTEFSize        = static_cast<uint8_t>(CAN_FD_TEF);
    e.mTEFTimeStampEnabled      = true;
    bitzeit.brp                 = e.mBitRatePrescaler;
    bitzeit.nominal_ps1         = e.mArbitrationPhaseSegment1;
    bitzeit.nominal_ps2         = e.mArbitrationPhaseSegment2;
    bitzeit.nominal_sjw         = e.mArbitrationSJW;
    bitzeit.nominal_tq          = static_cast<uint16_t>(1 + e.mArbitrationPhaseSegment1 + e.mArbitrationPhaseSegment2);
    bitzeit.daten_ps1           = e.mDataPhaseSegment1;
    bitzeit.daten_ps2           = e.mDataPhaseSegment2;
    bitzeit.daten_sjw           = e.mDataSJW;
    bitzeit.daten_tq            = static_cast<uint8_t>(1 + e.mDataPhaseSegment1 + e.mDataPhaseSegment2);
    bitzeit.tdco                = e.mTDCO;
    bitzeit.exakt               = e.exactArbitrationBitRate() && e.exactDataBitRate();
}
#endif

uint32_t can_hal_starten(uint8_t opmod_start)
{
    SPI.begin(PIN_SPI_SCK, PIN_SPI_MISO, PIN_SPI_MOSI, PIN_CAN_CS);
    pinMode(PIN_CAN_INT, INPUT_PULLUP);

    /* 40-MHz-Quarz des Moduls. Classic ohne Datenphase, die FIFOs mit je 8 Byte Nutzlast
     * (Entwurf 2a 2.2). FD-faehig einmal mit Datenphase und 64 Byte -- Classic und FD
     * waehlt danach nur die Betriebsart, ein zweites begin() braucht es nicht (Entwurf 3,
     * 2.2 und 6). Drei Sendeversuche statt unbegrenzt, damit "Normal" ohne Partner den
     * Controller nicht verstopft. */
    const auto faktor   = static_cast<DataBitRateFactor>(KNOTEN_FD ? CAN_FD_DATENFAKTOR : 1);
    const auto nutzlast = KNOTEN_FD ? ACAN2517FDSettings::PAYLOAD_64 : ACAN2517FDSettings::PAYLOAD_8;
    const uint32_t nominal = KNOTEN_FD ? CAN_FD_BITRATE : CAN_BITRATE; /* FD-faehig 1 Mbit/s (Entwurf 3, 2.5) */
    ACAN2517FDSettings einstellung(ACAN2517FDSettings::OSC_40MHz, nominal, faktor);
    einstellung.mRequestedMode                                = static_cast<ACAN2517FDSettings::OperationMode>(opmod_start);
    einstellung.mControllerTransmitFIFOSize                   = static_cast<uint8_t>(KNOTEN_FD ? CAN_FD_TX_FIFO : CAN_TX_FIFO);
    einstellung.mControllerTransmitFIFOPayload                = nutzlast;
    einstellung.mControllerTransmitFIFORetransmissionAttempts = ACAN2517FDSettings::ThreeAttempts;
    einstellung.mControllerReceiveFIFOSize                    = static_cast<uint8_t>(KNOTEN_FD ? CAN_FD_RX_FIFO : CAN_RX_FIFO);
    einstellung.mControllerReceiveFIFOPayload                 = nutzlast;
    einstellung.mDriverTransmitFIFOSize                       = static_cast<uint16_t>(CAN_TX_PUFFER);
    einstellung.mDriverReceiveFIFOSize                        = static_cast<uint16_t>(CAN_RX_PUFFER);
#if CAN_FD
    stempel_einstellen(einstellung);
#endif
    bitrate      = einstellung.actualArbitrationBitRate();
    datenbitrate = KNOTEN_FD ? einstellung.actualDataBitRate() : 0;
    ram_byte     = einstellung.ramUsage();

    const uint32_t fehler = can.begin(einstellung, nullptr);
    handler               = xTaskGetHandle("ACAN2517Handler");
    return fehler;
}

const char *can_hal_fehlername(uint32_t bit)
{
    switch (bit) {
    case ACAN2517FD::kRequestedConfigurationModeTimeOut:           return "RequestedConfigurationModeTimeOut";
    case ACAN2517FD::kReadBackErrorWith1MHzSPIClock:               return "ReadBackErrorWith1MHzSPIClock";
    case ACAN2517FD::kTooFarFromDesiredBitRate:                    return "TooFarFromDesiredBitRate";
    case ACAN2517FD::kInconsistentBitRateSettings:                 return "InconsistentBitRateSettings";
    case ACAN2517FD::kINTPinIsNotAnInterrupt:                      return "INTPinIsNotAnInterrupt";
    case ACAN2517FD::kISRIsNull:                                   return "ISRIsNull";
    case ACAN2517FD::kFilterDefinitionError:                       return "FilterDefinitionError";
    case ACAN2517FD::kMoreThan32Filters:                           return "MoreThan32Filters";
    case ACAN2517FD::kControllerReceiveFIFOSizeIsZero:             return "ControllerReceiveFIFOSizeIsZero";
    case ACAN2517FD::kControllerReceiveFIFOSizeGreaterThan32:      return "ControllerReceiveFIFOSizeGreaterThan32";
    case ACAN2517FD::kControllerTransmitFIFOSizeIsZero:            return "ControllerTransmitFIFOSizeIsZero";
    case ACAN2517FD::kControllerTransmitFIFOSizeGreaterThan32:     return "ControllerTransmitFIFOSizeGreaterThan32";
    case ACAN2517FD::kControllerRamUsageGreaterThan2048:           return "ControllerRamUsageGreaterThan2048";
    case ACAN2517FD::kControllerTXQPriorityGreaterThan31:          return "ControllerTXQPriorityGreaterThan31";
    case ACAN2517FD::kControllerTransmitFIFOPriorityGreaterThan31: return "ControllerTransmitFIFOPriorityGreaterThan31";
    case ACAN2517FD::kControllerTXQSizeGreaterThan32:              return "ControllerTXQSizeGreaterThan32";
    case ACAN2517FD::kRequestedModeTimeOut:                        return "RequestedModeTimeOut";
    case ACAN2517FD::kX10PLLNotReadyWithin1MS:                     return "X10PLLNotReadyWithin1MS";
    case ACAN2517FD::kReadBackErrorWithFullSpeedSPIClock:          return "ReadBackErrorWithFullSpeedSPIClock";
    case ACAN2517FD::kISRNotNullAndNoIntPin:                       return "ISRNotNullAndNoIntPin";
    case ACAN2517FD::kInvalidTDCO:                                 return "InvalidTDCO";
#if CAN_FD
    case ACAN2517FD::kControllerTEFSizeGreaterThan32:              return "ControllerTEFSizeGreaterThan32";
    case ACAN2517FD::kInvalidTimeBasePrescaler:                    return "InvalidTimeBasePrescaler";
#endif
    default:                                                       return nullptr;
    }
}

/* Ohne INT-Pin entnimmt receive() erst aus dem Treiberpuffer und pollt danach den
 * Controller (ACAN2517FD.cpp:792-796). War der Puffer leer, liefert der erste Aufruf
 * false, obwohl sein Poll gerade Rahmen geholt hat -- deshalb ein zweiter. Nach einem
 * Treffer beendet das erste false die Runde; was der letzte Poll noch geholt hat,
 * meldet available() fuer den naechsten Tick. */
uint32_t can_hal_empfangen(CanFrame ziel[], uint32_t max, CanHalEmpfang &info)
{
    info = CanHalEmpfang{};
    if (!rest && digitalRead(PIN_CAN_INT) == HIGH && can.driverTransmitBufferCount() == 0) {
        return 0;
    }
    uint32_t n           = 0;
    bool     noch_einmal = true;
    while (n < max) {
        ++info.polls;
        if (!can.receive(empfang)) {
            if (!noch_einmal) {
                break;
            }
            noch_einmal = false;
            continue;
        }
        noch_einmal = false;
        CanFrame &f = ziel[n++];
        f           = CanFrame{};
        f.id        = empfang.ext || empfang.type == CANFDMessage::CAN_REMOTE ? UINT32_MAX : empfang.id;
        f.fd        = empfang.type == CANFDMessage::CANFD_WITH_BIT_RATE_SWITCH
               || empfang.type == CANFDMessage::CANFD_NO_BIT_RATE_SWITCH;
        f.laenge    = empfang.len < CAN_FRAME_MAX_BYTE ? empfang.len : CAN_FRAME_MAX_BYTE;
        memcpy(f.daten, empfang.data, f.laenge);
#if CAN_FD
        CanStempel &s = rx_stempel[n - 1];
        s             = CanStempel{};
        s.t_us        = empfang.timeStamp;
        s.id          = f.id;
        s.laenge      = f.laenge;
        s.format      = format_aus(empfang.type);
#endif
    }
    rest      = can.available();
    info.stau = n == max && rest;
    return n;
}

/* Standard-type einer CANFDMessage ist FD mit Bitratenumschaltung
 * (ACAN2517FD_CANFDMessage.h:33) -- deshalb immer ausdruecklich. idx ungleich 0 und 255
 * meldete true, ohne zu senden. Eine unzulaessige FD-Laenge lehnt tryToSend() ab
 * (isValid(), :112-122). */
bool can_hal_senden(const CanFrame &frame)
{
    const uint8_t hoechst = frame.fd ? CAN_FRAME_MAX_BYTE : CAN_FRAME_CLASSIC_BYTE;
    senden                = CANFDMessage();
    senden.id             = frame.id;
    senden.ext            = false;
    senden.type           = frame.fd ? CANFDMessage::CANFD_WITH_BIT_RATE_SWITCH : CANFDMessage::CAN_DATA;
    senden.idx            = 0;
    senden.len            = frame.laenge > hoechst ? hoechst : frame.laenge;
    memcpy(senden.data, frame.daten, senden.len);
    return can.tryToSend(senden);
}

void can_hal_modus_anfordern(uint8_t opmod)
{
    can.setOperationMode(static_cast<ACAN2517FDSettings::OperationMode>(opmod));
}

uint8_t can_hal_modus_lesen()
{
    return static_cast<uint8_t>(can.currentOperationMode());
}

void can_hal_diagnose(CanHalDiagnose &aus)
{
    aus.trec          = can.errorCounters();
    aus.bdiag1        = (aus.trec & (1UL << 21)) != 0 ? can.diagInfos(1) : 0; /* TXBO, CiTREC Bit 21 */
    aus.rx_ueberlauf  = can.hardwareReceiveBufferOverflowCount();
    aus.tx_puffer     = can.driverTransmitBufferCount();
    aus.tx_puffer_max = can.driverTransmitBufferPeakCount();
    aus.rx_puffer_max = can.driverReceiveBufferPeakCount();
}

void can_hal_ueberlauf_zuruecksetzen()
{
    can.resetHardwareReceiveBufferOverflowCount();
}

#if CAN_FD
const CanStempel *can_hal_rx_stempel()
{
    return rx_stempel;
}

uint32_t can_hal_tef_holen(CanStempel ziel[], uint32_t max)
{
    if (digitalRead(PIN_CAN_INT) == HIGH) {
        return 0;
    }
    uint32_t           n = 0;
    ACAN2517FDTEFEntry e;
    while (n < max && can.receiveTEF(e)) {
        CanStempel &s = ziel[n++];
        s             = CanStempel{};
        s.t_us        = e.timeStamp;
        s.id          = e.ext || e.type == CANFDMessage::CAN_REMOTE ? UINT32_MAX : e.id;
        s.seq         = e.sequence;
        s.laenge      = e.len;
        s.format      = format_aus(e.type);
        s.richtung    = CanRichtung::tx;
    }
    return n;
}

uint32_t can_hal_zeit()
{
    return can.timeBaseCounter();
}

uint32_t can_hal_tef_ueberlauf()
{
    return can.tefOverflowCount();
}

/* Wie can_hal_senden(), aber als Zug ueber tryToSendBurst() der Laborfassung. */
uint32_t can_hal_zug_senden(const CanFrame &frame, uint32_t anzahl)
{
    const uint8_t hoechst = frame.fd ? CAN_FRAME_MAX_BYTE : CAN_FRAME_CLASSIC_BYTE;
    senden                = CANFDMessage();
    senden.id             = frame.id;
    senden.ext            = false;
    senden.type           = frame.fd ? CANFDMessage::CANFD_WITH_BIT_RATE_SWITCH : CANFDMessage::CAN_DATA;
    senden.idx            = 0;
    senden.len            = frame.laenge > hoechst ? hoechst : frame.laenge;
    memcpy(senden.data, frame.daten, senden.len);
    return can.tryToSendBurst(senden, anzahl);
}

void can_hal_bitzeit(CanHalBitzeit &aus)
{
    aus = bitzeit;
}
#endif

uint32_t can_hal_bitrate()
{
    return bitrate;
}

uint32_t can_hal_datenbitrate()
{
    return datenbitrate;
}

uint32_t can_hal_ram_byte()
{
    return ram_byte;
}

uint32_t can_hal_handler_stack_frei()
{
    return handler != nullptr ? uxTaskGetStackHighWaterMark(handler) : 0;
}
