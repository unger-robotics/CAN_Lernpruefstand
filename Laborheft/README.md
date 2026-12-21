# CAN-Lernprüfstand · Messlabor und Lernnotiz

**KI:** OpenAI GPT-6 · **Version:** 2026-12-21

**Wie lässt sich vom Tastendruck bis zur LED an Knoten B verfolgen, was auf den Leitungen passiert?** Die fünf Grundlagentafeln erklären den Datenweg. Das Laborheft führt durch zwölf Versuche und die Zusatzaufgabe V06b. Erwartungsbilder, ältere Messungen aus dem Projekt und neue eigene Messungen bleiben getrennt.

## Einstieg am Prüfstand

1. [Lernnotiz öffnen](docs/Lernnotiz-Busprotokolle.pdf) und mit der Übersicht auf Seite 2 beginnen. Die Seitenzahlen im Text verweisen auf das Laborheft.
2. [Laborheft öffnen](docs/CAN-Laborheft.pdf). Vor dem ersten Einschalten die Hinweise auf den Seiten 1–3 und den eigenen Platinenstand abgleichen. V01 spannungsfrei durchführen. Akku, Ladegerät, Fahrzeug und Motor bleiben getrennt.
3. [Messprotokoll kopieren](protokolle/Messprotokoll.csv). Pro Versuch, Variante und Lauf eine Zeile verwenden. Bilder und Monitorprotokolle unter den eingetragenen Namen sichern. Die [Anleitung zur Auswertung](protokolle/README.md) erläutert die Zuordnung zum PDF.
4. Zum Nachschlagen am Bildschirm enthält die [Versuchsreihe](CAN-Versuchsreihe.md) die Messpunkte sowie 13 Signalbilder. Die zusätzlichen Vektorgrafiken lassen sich einzeln vergrößern und bearbeiten.

| Aufbau | Versuch und Heftseiten | Worum geht es? |
| --- | --- | --- |
| A und B | V01–V04 · S. 4–7 | Abschluss, Versorgung und SPI am MCP2518FD |
| A und B | V05–V06 · S. 8–9, V06b · S. 17 | CAN 2.0B, Lebenszeichen `0x120` und `0x121`, Bestätigung und Kennungslänge |
| A und B | V07–V08 · S. 10–11 und 18 | CAN FD, Bitratenwechsel und Zeitvergleich mit den Controllerstempeln |
| A und B | V09 · S. 12 | Zehn Schaltvorgänge zwischen S1 und Partner-LED |
| Separater XIAO | V10–V12 · S. 13–16 | I²C an jeweils einem Einzelmodul. [Anschlüsse und Prüfprogramm](I2C-Probe/README.md) |
| Geplanter Ausbau | V12 · S. 16 | Die Zuordnung zu `0x300` ist eine Rechenaufgabe. Die A/B-Firmware sendet diese BMS-Nachricht noch nicht. |

Die Seiten 19 und 20 enthalten eine Kopiervorlage und die Quellen. Beim Speichern von Formularwerten eine eigene Datei anlegen. Ein PDF-Programm mit Unterstützung für AcroForm erhält die bearbeitbaren Felder.

## Quellen zum Bearbeiten

| Inhalt | Bearbeitbare Quelle |
| --- | --- |
| Laborheft | [CAN-Laborheft.tex](docs/CAN-Laborheft.tex) mit festen A4-Seiten, TikZ-Zeichnungen und 85 Formularfeldern |
| Lernnotiz | [Markdown](docs/Lernnotiz-Busprotokolle.md) und die daraus erzeugte [LaTeX-Fassung](docs/Lernnotiz-Busprotokolle.tex) |
| Fünf Infografiken | [Überblick](images/grundlagen/01-Busvergleich.svg) · [CAN 2.0B](images/grundlagen/02-CAN-2-0B.svg) · [CAN FD](images/grundlagen/03-CAN-FD.svg) · [SPI](images/grundlagen/04-SPI.svg) · [I²C](images/grundlagen/05-I2C.svg) |
| Messpunkte und Signalbilder | [Ordner mit den 14 Laborbildern](images/messlabor/) |
| Datenerfassung | [CSV-Vorlage](protokolle/Messprotokoll.csv) und [Zuordnung der PDF-Felder](protokolle/Feldzuordnung.csv) |
| Satz und Prüfung | [Makefile](Makefile), [Satzdateien und Schriften](latex/), [Hilfsprogramme](scripts/), [Prüfbericht](PRUEFUNG.md) |

Die SVG-Dateien haben das Seitenverhältnis 16∶9, editierbare Texte und Gruppen. Neben jeder SVG liegt eine Vektor-PDF für die druckgetreue Ansicht. Bei abweichenden Schriftbildern im SVG-Editor die mitgelieferten Schriften verwenden. Änderungen an den fünf Grundlagentafeln fließen beim Neubau in die Lernnotiz ein. Die Zeichnungen im Laborheft sind eigenständige TikZ-Zeichnungen und werden in der TeX-Quelle gepflegt.

## PDFs auf dem Mac neu erstellen

Für die fertigen PDFs ist keine Installation nötig. Für den Satz aus den mitgelieferten TeX-Dateien genügen Make und eine vollständige TeX-Installation mit XeLaTeX, deutschem Babel, TikZ und siunitx v3, etwa MacTeX. Für den Neubau aus Markdown und SVG werden zusätzlich Python 3, Pandoc 3 und librsvg mit `rsvg-convert` benötigt. Alle Befehle im entpackten Ordner `CAN-Lernpruefstand` ausführen. Die Schriften werden über relative Projektpfade geladen.

```bash
# Beide vorhandenen TeX-Dateien mit den mitgelieferten Vektorgrafiken setzen
make tex
```

```bash
# Alternativ alle Bild-PDFs und die Lernnotiz aus ihren Quellen neu erzeugen
make -B
make pruefen
```

**Beim Bearbeiten beachten.** `make -B` erzeugt die TeX-Fassung der Lernnotiz erneut aus Markdown. Dauerhafte Textänderungen dort eintragen oder eine geänderte TeX-Fassung vorab separat sichern. `make tex` nutzt beide vorhandenen TeX-Dateien direkt. Die TeX-Quelle des Laborhefts bleibt in beiden Fällen erhalten.

`make` aktualisiert nur überholte Ziele. `make grafik`, `make notiz` und `make laborheft` bauen einzelne Teile. `make aufraeumen` entfernt Hilfsdateien des LaTeX-Laufs. Die hier verwendeten Pfade im Markdown der Lernnotiz beziehen sich gemäß Satzvorlage auf den Projektstamm.

## Stand und Herkunft

- [CAN_Lernpruefstand · 99915b2](https://github.com/unger-robotics/CAN_Lernpruefstand/tree/99915b2e5e8250b8a20ea34ee9397cf2bd62e019) von Jan Unger. Die [lokale Auswahl](quellen/CAN_Lernpruefstand/) enthält die zwei CAN-Signalbeschreibungen (DBC), Anschlusslisten und die für die Prüfungen benötigten Teile der Firmware. Die vollständige A/B-Firmware und die Hardwareentwürfe stehen im verlinkten Repository. Die [Lizenzangaben](quellen/CAN_Lernpruefstand/LICENSE) liegen bei.
- [schreiben_md_pdf · c13cc3e](https://github.com/unger-robotics/schreiben_md_pdf/tree/c13cc3e8ec847202b8e313d240da00de7053e26b) von Jan Unger. Satzstil, Schriften, Filter und Kennzeichen stammen aus dieser Vorlage. Das lokale Makefile und die Vorlage für die Lernnotiz sind auf das Messlabor zugeschnitten. Die [Lizenzhinweise](latex/LICENSE-Vorlage) und die Lizenzdateien der Schriften gelten für die übernommenen Bestandteile. Logo und QR-Code von Jan Unger sind gesondert geschützt.
- Ausgangsmaterial waren das Messlabor, die zugehörige LaTeX-Quelle und das Lernpaket zu den vier Protokollen. Die Änderungen und Grenzen der Prüfung sind [hier dokumentiert](PRUEFUNG.md).
