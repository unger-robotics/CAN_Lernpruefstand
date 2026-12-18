# ACAN2517FD – Laborfassung für die FD-Knoten

Kopie der Bibliothek **ACAN2517FD 2.1.16** von Pierre Molinaro, nur für die Umgebungen `knoten_a_fd` und `knoten_b_fd`
(`platformio.ini`, Abschnitt `[knoten_fd]`). `knoten_a` und `knoten_b` binden weiter die unveränderte Registry-Fassung ein.
Warum es die Kopie gibt: `docs/entwurf/stufe-3.md`, 2.6 und 18.4.

## Herkunft

| | |
|---|---|
| Quelle | PlatformIO-Registry `pierremolinaro/ACAN2517FD` 2.1.16 (id 5848), Upstream https://github.com/pierremolinaro/acan2517FD |
| Kopiert | 2026-09-18 aus `.pio/libdeps/knoten_a/ACAN2517FD/`: `src/`, `LICENSE`, `library.properties`, `README.md` |
| Weggelassen | `examples/`, `keywords.txt`, `.gitignore`, `.piopm` (Metadaten der Registry) |
| Lizenz | MIT, `LICENSE` unverändert; Änderungen und Weitergabe sind erlaubt, der Hinweis bleibt stehen |

## Stand

**2.1.16-labor.1** (2026-09-18): Zeitstempel des Controllers, Transmit Event FIFO und Sende-Zug. Jede geänderte Stelle trägt
`LABOR-PATCH`, der Header definiert `ACAN2517FD_LABOR_PATCH`. **Ohne die neuen Einstellungen verhält sich die Kopie wie 2.1.16**
(keine TEF, kein Zeitstempel, SPI-Längen wie vorher).

| # | Datei | Änderung | Beleg MCP2518FD DS20006027B |
|---|---|---|---|
| P1 | `ACAN2517FDSettings.h` | `mTimeBaseCounterEnabled`, `mTimeBaseCounterPrescaler` (0–1023), `mReceiveTimeStampEnabled`, `mControllerTEFSize` (0 = keine TEF), `mTEFTimeStampEnabled` | S. 27, 33, 46, 55 |
| P2 | `ACAN2517FDSettings.cpp` `ramUsage()` | RX-Objekt + 4 Byte mit RXTSEN; TEF-Objekt 8 bzw. 12 Byte | S. 65, 67, 68 |
| P3 | `ACAN2517FD_CANFDMessage.h` | `uint32_t timeStamp` hinter der Union, in beiden Konstruktoren 0; `sizeof` 72 → 80 Byte | S. 67 |
| P4 | `ACAN2517FD.h` | `ACAN2517FD_LABOR_PATCH`, `struct ACAN2517FDTEFEntry`, `tryToSendBurst()`, `receiveTEF()`, `timeBaseCounter()`, `tefOverflowCount()`, Fehlerbits `kControllerTEFSizeGreaterThan32` (1 << 21), `kInvalidTimeBasePrescaler` (1 << 22), private Stände aus `begin()` | – |
| P5 | `ACAN2517FD.cpp` `begin()` | Prüfung TEF ≤ 32 und Teiler ≤ 1023; TSCON = TBCEN \| TBCPRE mit TSEOF = TSRES = 0 (Stempel am Abtastpunkt des SOF); STEF in CON; TEFCON mit FSIZE, TEFTSEN, TEFOVIE, TEFNEIE; RXTSEN in FIFOCON1; TEFIE in INT; Stände merken | S. 9–10, 27, 33, 46, 55 |
| P6 | `appendInControllerTxFIFO()` | fortlaufende SEQ in T1 bits 31–9 (nur mit TEF); Parameter `inRequest`: ohne ihn nur UINC | S. 55, 66 |
| P7 | `tryToSendBurst()` (neu) | Vorbedingung: Treiberpuffer leer, Sende-FIFO leer (TFERFFIF), TXREQ nicht gesetzt; dann n Objekte nur mit UINC, je in eigener Transaktion, danach einmal TXREQ. TXREQ = 0 bei gesetztem Bit bräche eine Sendung ab | S. 55, 58 |
| P8 | `receiveInterrupt()` | Puffer 78 Byte; mit RXTSEN Zeitstempel ab Byte 10, Daten ab Byte 14 (sonst 10, Länge 74 wie 2.1.16) | S. 67 |
| P9 | `receiveTEF()`, `timeBaseCounter()` (neu) | TEFSTA lesen, TEFOVIF zählen und löschen; mit TEFNEIF TEFUA → Objekt (10 bzw. 14 Byte) → UINC; nie FIFOCI (Erratum DS80000789E Nr. 6). TBC mit einem 32-Bit-Zugriff | S. 32, 46, 48, 68 |

**Unverändert:** `isr_poll_core()` (TEFIF, Bit 4 im INT, behandelt sie nicht; die Schleife endet trotzdem), `setOperationMode()`,
`end()`, die TXQ (`sendViaTXQ()` trägt keine SEQ ein; die Knoten nutzen die TXQ nicht).

**Ausnahme LNFA-10:** `ACAN2517FD.cpp` hat über 1300 Zeilen. Die 500-Zeilen-Regel gilt für eigenen Code.

Die Unterschiede zeigt:

```bash
diff -ru .pio/libdeps/knoten_a/ACAN2517FD/src lib_fd/ACAN2517FD/src   # aus Code/esp32s3, nach einem Bau von knoten_a
```
