/* Knotenrolle -- liest ausschliesslich build_flags.
 *
 * Zweck:          Stufe, Knoten-ID, Rolle, Hostname und SSID des Access Points
 *                 fuer die Umgebungen der platformio.ini. Stufe 1 kennt nur solo;
 *                 die Rollen A und B stehen schon hier, weil Hostname und SSID
 *                 im Auftrag festliegen (LFA-02).
 * Besitzer-Task:  keiner, nur Konstanten.
 * Schnittstelle:  inline constexpr; hostfaehig.
 * Zeitverhalten:  -
 * Quellen:        docs/plan/auftrag-lab-can.md, LFA-02 und Abschnitt 5.3; FD-faehig:
 *                 docs/entwurf/stufe-3.md, Abschnitt 4.
 */
#pragma once

#include <cstdint>

#ifndef STUFE
#define STUFE 1
#endif
#ifndef KNOTEN_ID
#define KNOTEN_ID 0 /* 0 solo, 1 Knoten A, 2 Knoten B */
#endif
#ifndef CAN_FD
#define CAN_FD 0 /* 1: FD-faehig -- Einstellungen, Formatwechsel und Route (docs/entwurf/stufe-3.md, 4) */
#endif
#ifndef FLASH_GEBAUT_MB
#define FLASH_GEBAUT_MB 0 /* 0 = unbekannt; tools/pio_vorbau.py setzt es aus board_upload.flash_size */
#endif
#ifndef CAN_AKTIV
#define CAN_AKTIV 0 /* 1 in den Knoten-Umgebungen; steuert #if-Haken in anwendung.cpp und seriell.cpp */
#endif
#ifndef CAN_START_SCHLEIFE
#define CAN_START_SCHLEIFE 0 /* Startmodus: 0 Normal, 1 Schleife extern, 2 Schleife intern (LFA-12) */
#endif
#ifndef CAN_START_FD
#define CAN_START_FD CAN_FD /* Startformat: 0 Classic, 1 FD -- nur in FD-faehigen Builds 1 */
#endif

static_assert(STUFE >= 1 && STUFE <= 3, "STUFE: 1, 2 oder 3");
static_assert(KNOTEN_ID >= 0 && KNOTEN_ID <= 2, "KNOTEN_ID: 0 solo, 1 A, 2 B");
static_assert(CAN_AKTIV == 0 || CAN_AKTIV == 1, "CAN_AKTIV: 0 oder 1");
static_assert(CAN_START_SCHLEIFE >= 0 && CAN_START_SCHLEIFE <= 2, "CAN_START_SCHLEIFE: 0, 1 oder 2");
static_assert(CAN_AKTIV == 0 || (KNOTEN_ID >= 1 && STUFE >= 2), "CAN braucht KNOTEN_ID 1 oder 2 und STUFE ab 2");
static_assert(CAN_FD == 0 || CAN_FD == 1, "CAN_FD: 0 oder 1");
static_assert(CAN_FD == 0 || (CAN_AKTIV == 1 && STUFE == 3), "CAN_FD braucht CAN_AKTIV und STUFE 3");
static_assert(STUFE != 3 || CAN_FD == 1, "STUFE 3 ist die FD-faehige Stufe: CAN_FD=1");
static_assert(CAN_START_FD == 0 || CAN_START_FD <= CAN_FD, "CAN_START_FD verlangt CAN_FD");

inline constexpr uint8_t KNOTEN_STUFE = STUFE;
inline constexpr uint8_t KNOTEN_NR    = KNOTEN_ID;
inline constexpr bool    KNOTEN_FD    = CAN_FD != 0;
inline constexpr bool    KNOTEN_CAN   = CAN_AKTIV != 0;

inline constexpr uint8_t KNOTEN_START_SCHLEIFE = CAN_START_SCHLEIFE;
inline constexpr bool    KNOTEN_START_FD       = CAN_START_FD != 0;

inline constexpr uint32_t KNOTEN_FLASH_GEBAUT_MB = FLASH_GEBAUT_MB;

inline constexpr const char *KNOTEN_ROLLE = KNOTEN_ID == 1 ? "A" : KNOTEN_ID == 2 ? "B" : "solo";
inline constexpr const char *HOSTNAME     = KNOTEN_ID == 1   ? "amr-knoten-a"
                                            : KNOTEN_ID == 2 ? "amr-knoten-b"
                                                             : "amr-esp32s3";
inline constexpr const char *AP_SSID      = KNOTEN_ID == 1   ? "AMR-KNOTEN-A"
                                            : KNOTEN_ID == 2 ? "AMR-KNOTEN-B"
                                                             : "AMR-ESP32S3";
