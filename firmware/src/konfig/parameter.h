/* Parameter des Labors -- alle Konstanten an einer Stelle.
 *
 * Zweck:          Polaritaet, PWM, Entprellung, Blinktest, Pegelprobe, WLAN und
 *                 Live-Push. Werte wie bis 2026-09-10 in main.cpp.
 * Besitzer-Task:  keiner, nur Konstanten.
 * Schnittstelle:  inline constexpr; hostfaehig, kein Arduino.h.
 * Zeitverhalten:  -
 * Quellen:        Pins und Pegel in konfig/pins.h, die 255-Regel des Tastgrads in
 *                 app/led_automat.h; Entwurf docs/entwurf/architektur.md.
 */
#pragma once

#include <cstddef>
#include <cstdint>

/* Massegeschaltet: die Umkehr steht nur hier. konfig/pins.h leitet daraus die
 * Pegel LED_AN und TASTER_GEDRUECKT ab, tastgrad() das Komplement. */
inline constexpr bool LED_AKTIV_LOW    = true;
inline constexpr bool TASTER_AKTIV_LOW = true;

/* PWM an D0 ueber LEDC-Kanal 0 des Arduino-Kerns. Frequenz und Leuchtanteil
 * sind Startwerte; das Dashboard aendert beide zur Laufzeit. */
inline constexpr uint8_t  PWM_KANAL              = 0;
inline constexpr uint32_t PWM_START_HZ           = 1000;
inline constexpr uint32_t PWM_STUFEN_HZ[]        = {1000, 5000};  /* 100 Hz gestrichen 2026-09-12: bei 8 Bit reicht der Teiler des LEDC-Timers nicht (T-L07, Vorlauf 7.6) */
inline constexpr uint8_t  PWM_BITS               = 8;
inline constexpr uint32_t PWM_PERIODE            = 1UL << PWM_BITS;  /* Tastgrad "ganze Periode HIGH" */
inline constexpr uint32_t LED_HELL_START_PROZENT = 50;               /* Anteil der Periode, in dem sie leuchtet */

inline constexpr uint32_t ENTPRELL_MS     = 20;    /* so lange muss der Rohpegel stehen */
inline constexpr uint32_t BLINK_MS        = 200;   /* halbe Periode des Blinktests */
inline constexpr uint32_t BLINK_ANZAHL    = 3;     /* so oft blinkt der Blinktest */
inline constexpr uint32_t USB_WARTEN_MS   = 3000;  /* auf den seriellen Monitor warten */
inline constexpr uint32_t UMLADEN_MS      = 5;     /* nach dem Umschalten eines Pull-Widerstands */
inline constexpr uint32_t MESS_FENSTER_MS = 20;    /* so lange tastet die Pegelprobe D0 ab, in ganzen Perioden */
inline constexpr double   TOLERANZ_PP     = 5.0;   /* erlaubte Abweichung des Tastgrads, Prozentpunkte */
inline constexpr uint32_t BYTE_JE_MB      = 1024U * 1024U;

/* Dashboard und WLAN. Alle Werte gewaehlt, keiner gemessen. */
inline constexpr uint32_t WLAN_TIMEOUT_MS    = 15000;  /* so lange sucht es das Heimnetz, dann Access Point */
inline constexpr uint32_t PEGEL_INTERVALL_MS = 1000;   /* Pegelprobe im Takt, solange das Dashboard fragt */
inline constexpr uint32_t PEGEL_NACHLAUF_MS  = 30;     /* Pegelprobe so lange nach einer Aenderung an D0 */
inline constexpr uint32_t DASHBOARD_AKTIV_MS = 3000;   /* letzte Anfrage juenger -> Dashboard gilt als offen */
inline constexpr size_t   LIVE_ANZAHL        = 4;      /* gleichzeitige Live-Verbindungen (Server-Sent Events) */
inline constexpr uint32_t LIVE_ABSTAND_MS    = 50;     /* Aenderungen hoechstens so dicht hintereinander senden */
inline constexpr uint32_t LIVE_TAKT_MS       = 1000;   /* und den Zustand spaetestens so oft */
inline constexpr size_t   EREIGNIS_ANZAHL    = 16;     /* Tasterflanken im Ringpuffer fuer die Prell-Historie */
inline constexpr size_t   JSON_PUFFER_BYTE   = 6144;   /* ungueinstigster Fall v2 mit CAN: 5550 Byte [gemessen 2026-09-16, test_zustand_json; 4929 vor Stufe 3, 4711 vor Stufe 2b] */

/* Tasks und Kanaele: docs/entwurf/architektur.md, Abschnitte 3 bis 5. Stacks,
 * Prioritaeten und Takt sind Vorgaben des Auftrags (5.3), die Wartezeiten
 * gewaehlt. Stacks in Byte -- so zaehlt ESP-IDF. */
inline constexpr uint32_t TICK_MS              = 1;     /* Takt von task_anwendung */
inline constexpr uint32_t TICK_VERFEHLT_US     = 1100;  /* Abstand zweier Ticks, ab dem er als verfehlt zaehlt */
inline constexpr uint32_t TICK_FRUEH_US        = 900;   /* Abstand zweier Ticks, unter dem er als frueh zaehlt */
inline constexpr uint8_t  WECKRUF_TIMER        = 0;     /* Hardware-Timer des Takts, Arduino-Nummer: Gruppe 0, Timer 0 */
inline constexpr uint32_t WECKRUF_ZEITLIMIT_MS = 2;     /* ohne Weckruf so lange warten; in Systicks, also nie vor einem puenktlichen Alarm */
inline constexpr uint32_t ANWENDUNG_STACK_BYTE = 4096;
inline constexpr uint32_t ANWENDUNG_PRIO       = 4;
inline constexpr int      ANWENDUNG_CORE       = 1;
inline constexpr uint32_t DIAG_STACK_BYTE      = 2048;
inline constexpr uint32_t DIAG_PRIO            = 1;
inline constexpr int      DIAG_CORE            = 1;
inline constexpr uint32_t HTTP_STACK_BYTE      = 8192;
inline constexpr uint32_t HTTP_PRIO            = 2;
inline constexpr int      HTTP_CORE            = 0;
inline constexpr size_t   BEFEHLE_ANZAHL       = 16;    /* Befehls-Queue */
inline constexpr size_t   LOG_ANZAHL           = 16;    /* Log-Queue */
inline constexpr size_t   LOG_ZEILE_BYTE       = 256;   /* eine direkte Zeile ueber log_zeile() */
inline constexpr uint32_t QUITTUNG_MS          = 100;   /* so lange wartet task_http auf die Anwendung */
inline constexpr uint32_t PEGEL_QUITTUNG_MS    = 250;   /* bei pegel_messen: Fenster plus Verdraengung */
inline constexpr uint32_t PEGEL_ZEITLIMIT_MS   = 500;   /* ohne Ergebnis gilt eine Probe als verloren */

/* CAN ueber den MCP2518FD, ab Stufe 2: docs/entwurf/stufe-2a.md. Grenzen aus dem
 * Auftrag (LNFA-01, -05, -07, -11, -12), der Rest sind Vorgaben des Entwurfs.
 * Kennungen, Zyklen und Versaetze stehen im Signalkatalog src/can/lab_can.dbc;
 * tools/can_dbc_check.py prueft ihn gegen dieselben Werte. */
inline constexpr uint32_t CAN_BITRATE             = 500000;  /* Classic in knoten_a/_b, Auftrag E3; FD-faehig CAN_FD_BITRATE */
inline constexpr uint32_t CAN_RX_JE_TICK          = 32;      /* Auftrag 7.4; der Rest zaehlt rx_stau */
inline constexpr uint32_t CAN_TX_JE_TICK          = 2;       /* Deckel ueber alle Raenge, Diagnose inbegriffen; Rang 1 und 2 gehen darueber hinaus (Entwurf 4.3) */
inline constexpr uint32_t CAN_TX_FIFO             = 16;      /* Controller, je 8 Byte Nutzlast (Entwurf 2.2) */
inline constexpr uint32_t CAN_RX_FIFO             = 32;
inline constexpr uint32_t CAN_TX_PUFFER           = 16;      /* Treiber */
inline constexpr uint32_t CAN_RX_PUFFER           = 32;
/* FD-faehige Builds (Stufe 3, docs/entwurf/stufe-3.md 2.5, 18.2 und 18.3): 1 Mbit/s nominal -- auch fuer das Format
 * Classic im FD-Build --, Datenphase 5 x 1 Mbit/s = 5 Mbit/s (Entscheidung Jan 2026-09-18; bis dahin 500 kbit/s x 4).
 * FIFOs mit 64 Byte Nutzlast und Zeitstempeln. Objekte im Controller-RAM (MCP2518FD DS20006027B, S. 65-68): TX Kopf 8 +
 * Nutzlast 64; RX dazu 4 Byte Stempel; TEF Kopf 8 + Stempel 4. Der Controller hat 2048 Byte. */
inline constexpr uint32_t CAN_FD_BITRATE          = 1000000;
inline constexpr uint8_t  CAN_FD_DATENFAKTOR      = 5;
inline constexpr uint32_t CAN_FD_TX_FIFO          = 8;
inline constexpr uint32_t CAN_FD_TEF              = 8;
inline constexpr uint32_t CAN_FD_RX_FIFO          = 18;       /* bis 2026-09-18 20, ohne Stempel und TEF */
inline constexpr uint32_t CAN_FD_OBJEKT_BYTE      = 72;
inline constexpr uint32_t CAN_STEMPEL_BYTE        = 4;
inline constexpr uint32_t CAN_TEF_OBJEKT_BYTE     = 8 + CAN_STEMPEL_BYTE;
inline constexpr uint32_t CAN_RAM_BYTE            = 2048;
static_assert(CAN_FD_TX_FIFO * CAN_FD_OBJEKT_BYTE + CAN_FD_TEF * CAN_TEF_OBJEKT_BYTE
                      + CAN_FD_RX_FIFO * (CAN_FD_OBJEKT_BYTE + CAN_STEMPEL_BYTE)
                  <= CAN_RAM_BYTE,
              "Controller-RAM des MCP2518FD");
/* Zeitstempel: der Time Base Counter zaehlt alle CAN_TBC_TEILER Takte des 40-MHz-Quarzes (CiTSCON.TBCPRE = Teiler - 1,
 * S. 33), also in us; Stempel am Abtastpunkt des SOF. */
inline constexpr uint32_t CAN_SYSCLK_HZ           = 40000000; /* OSC_40MHz in hal/can_mcp2518fd.cpp */
inline constexpr uint16_t CAN_TBC_TEILER          = 40;
static_assert(CAN_SYSCLK_HZ / CAN_TBC_TEILER == 1000000, "Zeitstempel in us");
inline constexpr uint32_t CAN_TEF_JE_TICK         = CAN_FD_TEF;  /* die TEF in einem Tick leeren */
inline constexpr size_t   CAN_MITSCHNITT_ANZAHL   = 64;          /* Nachrichtenpuffer mit Zeitstempel (Befehl m) */
inline constexpr uint32_t CAN_ZUG_RAHMEN          = 8;           /* Sende-Zug (z, k): passt in TX-FIFO und TEF */
static_assert(CAN_ZUG_RAHMEN <= CAN_FD_TX_FIFO && CAN_ZUG_RAHMEN <= CAN_FD_TEF, "Sende-Zug zu lang");
inline constexpr uint32_t CAN_ZUG_ZEITLIMIT_MS    = 50;          /* vom Einreihen bis zum letzten TEF-Eintrag */
inline constexpr uint32_t CAN_DIAGNOSE_MS         = 100;     /* CiTREC und OPMOD lesen, als Slot des Zyklussenders */
inline constexpr uint32_t CAN_DIAGNOSE_VERSATZ_MS = 5;       /* gegen den Start des Plans, zwischen Ping (0) und LED-Befehl (10) */
inline constexpr uint32_t MODUS_PHASE_MS          = 50;      /* je Phase des Moduswechsels x */
inline constexpr uint32_t MODUS_QUITTUNG_MS       = 150;     /* so lange wartet x auf die Anwendung */
inline constexpr uint32_t PARTNER_TIMEOUT_MS      = 500;     /* LFA-07 */
inline constexpr uint32_t L1_DEADLINE_US          = 10000;   /* LNFA-01 und -11 */
inline constexpr uint32_t PONG_FENSTER            = 8;       /* ein Pong gehoert zu einem der letzten 8 Pings */
inline constexpr uint32_t ZYKLUS_ABSTAND_MS       = 10;      /* GenMsgDelayTime der DBC */
inline constexpr uint32_t ZYKLUS_WEICHEN_MAX_MS   = 4;       /* so lange weichen Raster und Aenderung einem Tick, der nicht ruhig ist; mit vollem Deckel ein Tick mehr, also hoechstens 5 ms [gemessen am Host, Entwurf 2b 16.1]; bis 2026-09-16 5 */
inline constexpr uint32_t FLUT_HZ                 = 500;     /* LNFA-05 und -12 */
inline constexpr uint32_t FLUT_DAUER_MS           = 60000;
inline constexpr uint32_t FLUT_NACHLAUF_MS        = 100;     /* dann steht die Bilanz */
inline constexpr uint32_t LATENZ_FACH_US          = 100;     /* Verteilung fuer p50 und p95 (Entwurf 2.5) */
inline constexpr size_t   LATENZ_FAECHER          = 128;
