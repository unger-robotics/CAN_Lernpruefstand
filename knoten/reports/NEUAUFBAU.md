# Neuaufbau aus den Skripten (Stufe 5, Teil A)

Erzeugt von `knoten/scripts/check_neuaufbau.py`. Alle erzeugten Dateien werden in einem leeren Ordner aus den Skripten neu gebaut und Datei für Datei mit dem freigegebenen Stand verglichen.

**Ergebnis: BESTANDEN** – 7 Builds, 41 erzeugte Dateien verglichen, 0 Abweichungen.

## Ausgangslage

| | |
|---|---|
| freigegebener Stand | Commit `3da8b96` („knoten: V0.2 Stufe 4 freigegeben (Routing)“) |
| Ausgabeordner | temporär (`mktemp`), vor dem Klonen leer (0 Einträge), nach dem Lauf gelöscht |
| Inhalt | `git clone --no-hardlinks` dieses Repositorys, ausgecheckt auf `3da8b96`; Ordner dort `knoten/`, `doku/vorgaben/` |
| gelöschte erzeugte Dateien | 41 (Liste `ERZEUGT` im Skript) |
| verbliebene versionierte Dateien (Quellen) | 390 |
| davon nach Dateityp erzeugt (ohne Herstellerunterlagen in `referenzen/` und Vorgaben in `doku/vorgaben/`) | 0  |
| davon von Hand geschrieben | `knoten/reports/ABNAHME.md`, `knoten/reports/NETZLISTE_VERGLEICH.md` |
| davon Ergebnisse von Stufe 5 (nicht neu gebaut, nicht verglichen) | 13 |
| erzeugt erst ab einem Commit mit `scripts/export_schaltplan_pdf.sh` (in `3da8b96` nicht enthalten: nicht neu gebaut, nicht verglichen) | `knoten/fertigung/CAN_Lernpruefstand_Schaltplan.pdf` |
| Eingaben im Arbeitsverzeichnis gegenüber `3da8b96` geändert (Skripte, Quellen, Vorgaben, SES) | `knoten/scripts/check_fertigung.py`, `knoten/scripts/check_neuaufbau.py`, `knoten/scripts/export_fertigung.sh`, `knoten/scripts/fertigung_flaechen.py`, `knoten/scripts/gen_bestellunterlagen.py`, `knoten/scripts/soll/bestellpositionen.csv` |
| neue, noch nicht versionierte Dateien dort | `knoten/scripts/export_schaltplan_pdf.sh` |
| Werkzeuge | KiCad 10.0.8, Python 3.14.10 |
| Dauer | 38 s |

Quellen sind Skripte, Sollwerte (`scripts/soll/`), Herstellerunterlagen (`referenzen/`), Vorgaben, `reports/NETZLISTE_VERGLEICH.md` und `reports/ABNAHME.md` (von Hand) und `reports/freerouting/` (SES-Bezugsstand und Eingabe-DSN des Bezugslaufs, `reports/freerouting/BEZUG.txt`). Freerouting läuft im Neuaufbau nicht; `build_routing.sh` importiert die abgelegte SES-Datei, wie im freigegebenen Ablauf. Die Skripte der Stufe 5 (`export_fertigung.sh` und folgende) sind am Neuaufbau nicht beteiligt, ihre Ergebnisse im Commit werden weder gelöscht noch verglichen.

## Builds

| Schritt | Exit | Dauer | letzte Ausgabe |
|---|---|---|---|
| gen_lib.py | 0 | 0 s | geschrieben: knoten/CAN_Lernpruefstand.pretty/D_DO-41_SOD81_P10.16mm_Horizontal.kicad_mod |
| check_netzliste_reihenfolge.sh | 0 | 16 s | B: 3V3=Versorgung, 5V=Versorgung, GND=Versorgung, SCK=Default |
| build_schaltplan.sh | 0 | 4 s | ERC-Exit: 0 (0 = keine Meldungen), Prüfung: 0 |
| build_routing.sh (mit build_platine.sh) | 0 | 13 s | SES-Import: 0, Routingprüfung: 0 |
| gen_auflegeprobe.py | 0 | 0 s | geschrieben: knoten/reports/Auflegeprobe_J1_J2_1zu1.pdf |
| gen_auflegeprobe_j5.py | 0 | 0 s | geschrieben: knoten/reports/Auflegeprobe_J5_1zu1.pdf |
| check_dsn.py | 0 | 0 s | DSN-Prüfung: BESTANDEN – 0 Abweichungen; Bericht: knoten/reports/DSN_PRUEFUNG.md |

## Prüfungen im Neuaufbau

| Prüfung | Ergebnis |
|---|---|
| ERC (`--severity-all`) | 0 Meldungen, 0 ausgeblendete Prüfungen |
| DRC Platzierung (`--schematic-parity --severity-all`) | 0 Verstöße, 47 unverbunden (vor dem Routing erwartet), 0 Abweichungen Schaltplan–Platine, 0 ausgeblendete Prüfungen |
| DRC Routing (`--schematic-parity --severity-all`) | 0 Verstöße, 0 unverbunden, 0 Abweichungen Schaltplan–Platine, 0 ausgeblendete Prüfungen |
| Bibliothek (check_lib.py) | **Ergebnis: BESTANDEN** – 391 Prüfungen bestanden, 0 Abweichungen. |
| Schaltplan und Netzliste gegen Soll (check_schaltplan.py) | **Ergebnis: BESTANDEN** – 0 Abweichungen. |
| Netzliste unabhängig von der Build-Reihenfolge | \| A und B ohne Exportdatum identisch \| ja \| |
| Platzierung (check_platzierung.py) | **Ergebnis: BESTANDEN** – 0 Abweichungen. |
| Bauteile J3/J6/TP1 (check_bauteile.py) | **Ergebnis: BESTANDEN** – 0 Abweichungen. |
| DSN-Regeln (check_dsn.py) | **Ergebnis: BESTANDEN** – 0 Abweichungen. |
| DSN gegen Bezugslauf (check_dsn_bezug.py) | **Ergebnis: gleich bis auf Bauteilumrisse** |
| Routing (check_routing.py) | **Ergebnis: BESTANDEN** – 0 Abweichungen. |

Die Netzliste gegen die Verbindungstabelle prüft `check_schaltplan.py` (gegen `soll/verbindungen_soll.csv`, von Hand aus der Tabelle „Verbindungen je Knoten“ abgeschrieben); der Zeilenvergleich von Hand steht in `reports/NETZLISTE_VERGLEICH.md`.

## Vergleich mit dem freigegebenen Stand

Jede erzeugte Datei gegen `git show 3da8b96:<Pfad>`. Ausgeblendet werden nur Zeilen mit Erstellungsdatum und Zeilen mit dem absoluten Pfad des Schaltplans (Muster `DATUM` im Skript); deren Zahl muss auf beiden Seiten gleich sein. PDF-Dateien werden zusätzlich Datenstrom für Datenstrom entpackt verglichen, ohne den Querverweisstrom (nur Byte-Offsets).

| Datei | Ergebnis |
|---|---|
| `knoten/CAN_Lernpruefstand.kicad_pcb` | bitgleich |
| `knoten/CAN_Lernpruefstand.kicad_pro` | bitgleich |
| `knoten/CAN_Lernpruefstand.kicad_sch` | bitgleich |
| `knoten/CAN_Lernpruefstand.kicad_sym` | bitgleich |
| `knoten/CAN_Lernpruefstand.pretty/D_DO-41_SOD81_P10.16mm_Horizontal.kicad_mod` | bitgleich |
| `knoten/CAN_Lernpruefstand.pretty/LED_D3.0mm.kicad_mod` | bitgleich |
| `knoten/CAN_Lernpruefstand.pretty/MountingHole_3.2mm_M3.kicad_mod` | bitgleich |
| `knoten/CAN_Lernpruefstand.pretty/R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal.kicad_mod` | bitgleich |
| `knoten/CAN_Lernpruefstand.pretty/SW_PUSH_6mm.kicad_mod` | bitgleich |
| `knoten/CAN_Lernpruefstand.pretty/Soldered_333020_Sockel_2x06_P2.54mm_Reihe19.00mm.kicad_mod` | bitgleich |
| `knoten/CAN_Lernpruefstand.pretty/TestPoint_Keystone_5010-5014_Multipurpose.kicad_mod` | bitgleich |
| `knoten/CAN_Lernpruefstand.pretty/XIAO_ESP32S3_Sockel_2x07_P2.54mm_Reihe15.24mm.kicad_mod` | bitgleich |
| `knoten/Connector_CAN_Lernpruefstand.pretty/IDC-Header_2x05_P2.54mm_Vertical.kicad_mod` | bitgleich |
| `knoten/Connector_CAN_Lernpruefstand.pretty/PinHeader_1x02_P2.54mm_Vertical.kicad_mod` | bitgleich |
| `knoten/Connector_CAN_Lernpruefstand.pretty/PinHeader_1x06_P2.54mm_Vertical.kicad_mod` | bitgleich |
| `knoten/TerminalBlock_CAN_Lernpruefstand.pretty/TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal.kicad_mod` | bitgleich |
| `knoten/fp-lib-table` | bitgleich |
| `knoten/reports/Auflegeprobe_J1_J2_1zu1.pdf` | Inhalt gleich: alle 35 Datenströme (ohne Querverweisstrom) entpackt gleich bis auf PDF: /CreationDate: 1 (Längen und Offsets verschieben sich dadurch) |
| `knoten/reports/Auflegeprobe_J1_J2_1zu1.svg` | bitgleich |
| `knoten/reports/Auflegeprobe_J5_1zu1.pdf` | Inhalt gleich: alle 39 Datenströme (ohne Querverweisstrom) entpackt gleich bis auf PDF: /CreationDate: 1 (Längen und Offsets verschieben sich dadurch) |
| `knoten/reports/Auflegeprobe_J5_1zu1.svg` | bitgleich |
| `knoten/reports/BAUTEILPRUEFUNG.md` | bitgleich |
| `knoten/reports/CAN_Lernpruefstand_Platzierung_1zu1.pdf` | Inhalt gleich: alle 3 Datenströme (ohne Querverweisstrom) entpackt gleich bis auf PDF: /CreationDate: 1 (Längen und Offsets verschieben sich dadurch) |
| `knoten/reports/CAN_Lernpruefstand_Routing_1zu1.pdf` | Inhalt gleich: alle 26 Datenströme (ohne Querverweisstrom) entpackt gleich bis auf PDF: /CreationDate: 1 (Längen und Offsets verschieben sich dadurch) |
| `knoten/reports/CAN_Lernpruefstand_Schaltplan.pdf` | gleich bis auf PDF: /CreationDate: 1 |
| `knoten/reports/DSN_BEZUG.md` | bitgleich |
| `knoten/reports/DSN_PRUEFUNG.md` | bitgleich |
| `knoten/reports/LIBPRUEFUNG.md` | bitgleich |
| `knoten/reports/NETZLISTE_REIHENFOLGE.md` | gleich bis auf Prüfsumme der Netzliste (enthält den Pfad aus (source …)): 1 |
| `knoten/reports/PLATZIERUNG.md` | bitgleich |
| `knoten/reports/ROUTING.md` | bitgleich |
| `knoten/reports/SCHALTPLANPRUEFUNG.md` | bitgleich |
| `knoten/reports/drc.json` | gleich bis auf JSON: "date": 1 |
| `knoten/reports/drc.txt` | gleich bis auf DRC-Text: „Created on …“: 1 |
| `knoten/reports/drc_routing.json` | gleich bis auf JSON: "date": 1 |
| `knoten/reports/drc_routing.txt` | gleich bis auf DRC-Text: „Created on …“: 1 |
| `knoten/reports/erc.json` | gleich bis auf JSON: "date": 1 |
| `knoten/reports/erc.txt` | gleich bis auf ERC-Text: Kopfzeile mit Datum: 1 |
| `knoten/reports/netlist.net` | gleich bis auf Netzliste: (date …): 2, Netzliste: (source …) absoluter Pfad: 2 |
| `knoten/reports/platzierung.json` | bitgleich |
| `knoten/sym-lib-table` | bitgleich |

Weitere Änderungen im Klon außerhalb der erzeugten Dateien: keine
