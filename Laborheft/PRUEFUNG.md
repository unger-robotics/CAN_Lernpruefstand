# Passen Lernnotiz, Messlabor und Protokoll zusammen?

**KI:** OpenAI GPT-6 · **Version:** 2026-12-21

Die Prüfung vergleicht die Unterlagen mit den im [Projektüberblick](README.md) verlinkten Git-Ständen. Die A/B-Tests beziehen sich auf `99915b2`, die Satzdateien auf `c13cc3e`. Das Ergebnis gilt für diese Stände und die mitgelieferten Dokumente. Die Hardware ist separat am Prüfstand zu beurteilen.

## Fachlicher Abgleich

| Thema | Abgleich und Änderung |
| --- | --- |
| Messaufbau | Die fünf Tafeln und die Lernnotiz unterscheiden den Zweiknotenbetrieb, den I²C-Einzelversuch und den geplanten Ausbau. Die Anschlusslisten ordnen SPI dem Stecker J4 und die Zusatzsignale J5 zu. |
| CAN 2.0B | Die DBC-Datei des Labors führt die Lebenszeichen von A und B mit `0x120` und `0x121`. V06b zeigt die Entscheidung zwischen 11 und 29 Bit. Der Laborversuch verwendet die Basiskennung. |
| CAN FD | V07 trennt das Verhältnis der Raten von der Dauer des Bestätigungsbits. V08 vergleicht je einen langen und einen kurzen Sendezug pro Sender und Lauf. |
| SPI und I²C | Die Signalbilder beziehen sich auf den MCP2518FD, den getrennt betriebenen INA226 an D0/D1 oder den ADS1115 an D4/D5. Die Adressen gelten für die in der Anleitung genannten Brücken. |
| V12 | Die Probe am Messeingang und die 12-V-Rechnung haben eigene Zeilen. Die Vier-Knoten-DBC legt die Spannung ab Bit 16 in `0x300` ab. Für 12 000 mV ergeben sich die Bytes `E0 2E`. |
| CSV | Aus 70 bisherigen Zeilen werden 65. Die zwölf Einträge in V08 bilden sechs Paare. In V12 kommt die Rechenaufgabe hinzu. Die drei Messgrößen pro Zeile entsprechen den Feldnamen und Einheiten des jeweiligen Versuchs. |
| Druckfassung | Das Laborheft behält 20 A4-Seiten mit festen Feldpositionen. Die Lernnotiz entsteht aus Markdown mit den Filtern und dem Satzstil der Vorlage. Ihre fünf Grafikseiten liegen im Querformat. |

## Nachprüfbare Tests

Die Befehle im entpackten Projektstamm ausführen. `make pruefen` liest die unveränderte leere CSV-Vorlage. Eigene Messwerte in einer getrennten Kopie speichern.

```bash
make -B
make pruefen
make pdfpruefung
make hosttest
```

| Prüfung | Umfang und Sollkriterium |
| --- | --- |
| `make -B` | Alle 19 Grafik-PDFs, beide Dokumente und die aus Markdown abgeleitete TeX-Datei neu erzeugen. |
| `make pruefen` | 19 SVGs mit `viewBox="0 0 1920 1080"`, `preserveAspectRatio="xMidYMid meet"`, Gruppen und Text. Interne Dateiverweise, 65 Zeilen mit 36 Spalten, 85 Feldzuordnungen, beide DBC-Dateien, J4 und J5 kontrollieren. Die Rechenproben für V07 und V08 umfassen ungültige und fehlende Werte sowie den Schutz vorhandener Dateien. |
| `make pdfpruefung` | Mit PyMuPDF Seiten, Verweisziele, Textgrenzen und Formularpositionen prüfen. Alle 85 Felder im Speicher ausfüllen, speichern und erneut auslesen. Die 19 Bild-PDFs auf das Format 16∶9 und Vektorinhalt prüfen. |
| `make hosttest` | Mit einem C++17-Compiler den originalen Sendezugcode für A und B ausführen. Die I²C-Probe mit simulierten Registerantworten für beide Module und mit Fehlerfällen testen. |

**Referenzrechnung aus dem Firmwarecode.** Bei 1 000 ns Nennbitzeit und 200 ns Datenbitzeit ergeben sich für die festgelegten Rahmen von A und B je 111,0 µs für Classic mit 8 Byte, 139,0 µs für FD mit 64 Byte und 48,4 µs für FD mit 8 Byte. Die Werte beziehen sich auf den Abstand zweier Rahmenstarts im ungestörten Testzug. Der Rückweg aus den beiden FD-Zeiten ergibt 200 ns und 1 000 ns.

**Grenzen.** Die Softwaretests laufen auf dem Rechner. Sie prüfen keine realen Flanken, Pull-ups, ACK-Pegel oder Latenzen am Prüfstand. Der ESP32-S3-Zielbuild und das Flashen gehören nicht zu diesen Tests. Die USB-Ports bleiben unbenutzt. Die lokalen Verweise und die Struktur der PDF-Links werden geprüft. Die dauerhafte Verfügbarkeit externer Internetseiten ist davon unabhängig.
