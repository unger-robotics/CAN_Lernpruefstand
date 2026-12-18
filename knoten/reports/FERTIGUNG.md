# Fertigungsdaten Knotenplatine CAN-Lernprüfstand (Stufe 5)

Erzeugt von `knoten/scripts/check_fertigung.py` (aufgerufen von `export_fertigung.sh`). Die Fertigungsdaten werden aus der ZIP-Datei zurückgelesen und gegen die Platinendatei `knoten/CAN_Lernpruefstand.kicad_pcb` geprüft. Sollwerte kommen aus der Platinendatei (gelesen mit `sexpr.py`), nicht aus dem Exportskript. Koordinaten in Platinenkoordinaten (mm, y nach unten); Gerber und Excellon führen y mit umgekehrtem Vorzeichen.

**Ergebnis: BESTANDEN** – 0 Abweichungen.

**Keine Fertigungsfreigabe.** Offen sind die Passprobe der fertigen Platine im Maßstab 1:1 und die Punkte unter „Am realen Bauteil zu prüfen“ (siehe `reports/ABNAHME.md`). Die Passprobe lässt sich aus den Dateien nicht ersetzen.

## Ablage

| | |
|---|---|
| ZIP | `knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip` (60556 Bytes) |
| SHA-256 | `4109d8400688d6d797f4812a5bcfb0bbbf4873059c285854f10fb4e3cdd4a910` (stimmt mit `CAN_Lernpruefstand_JLCPCB.zip.sha256`: ja) |
| Platine | CAN-Lernprüfstand – Knotenplatine V0.2, Rev. V0.2, Datum 2026-11-17; Dicke in der Platinendatei 1.60 mm; 2 Kupferlagen (F.Cu, B.Cu) |
| Umrissmaß (aus Edge.Cuts zurückgelesen) | 43.11 mm × 92.55 mm |

Gerber und Bohrdateien tragen das Erstellungsdatum (`TF.CreationDate`, Kommentarzeile). Ein neuer Export ergibt deshalb eine andere SHA-256 der ZIP-Datei; die ZIP-Einträge selbst haben feste Zeitstempel.

## Exporteinstellungen gegen die JLCPCB-Anleitung

Soll: „How to Generate Gerber and Drill Files From KiCad 9“, JLCPCB, Stand 10.11.2026 (Nr. 30). Für KiCad 10 gibt es von JLCPCB keine eigene Anleitung (Abruf 14.11.2026). Ist: aus den zurückgelesenen Dateien, wo es sich dort zeigt; sonst die Einstellung im Skript.

| Punkt | JLCPCB (Nr. 30) | Ist | Einstellung in `export_fertigung.sh` | stimmt |
|---|---|---|---|---|
| Gerber-Format | RS-274X mit Protel-Endungen | RS-274X (Blendendefinitionen %AD im Kopf), Endungen gbl, gbs, gbo, gm1, gtl, gts, gto | Standard von kicad-cli (ohne `--no-protel-ext`) | ja |
| Koordinatenformat | 4.6, mm | 4.6, mm in allen Gerber-Dateien | `--precision 6` | ja |
| Lagen (2 Lagen) | F.Cu, B.Cu, F.Mask, B.Mask, F.Silkscreen, B.Silkscreen, Edge.Cuts | F.Cu, B.Cu, F.Mask, B.Mask, F.SilkS, B.SilkS, Edge.Cuts | `--layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts` | ja |
| Lotpaste F.Paste/B.Paste | nur für Schablone oder Bestückung | nicht exportiert; Pads mit Pastenlage auf der Platine: 0 | nicht in `--layers` | ja |
| Flächen vor dem Plotten prüfen | Check zone fills before plotting | neu gefüllt: ja; Füllung gleich der Platinendatei: ja | `fertigung_flaechen.py` (ZONE_FILLER an der Kopie) und `--check-zones` | ja |
| Bohrmarken | None | keine: Kupfer ohne gelöschte Polarität (LPC), Pads als volle Blitze | kicad-cli zeichnet keine Bohrmarken in Gerber | ja |
| Maßstab | 1:1 | Umriss 43.11 × 92.55 mm = Platine | kicad-cli: immer 1:1 | ja |
| Zeichenmodus | Filled | Pads als Blitze mit voller Form, Fläche als Regionen | kicad-cli: immer gefüllt | ja |
| Extended X2 | angehakt | X2-Attribut `%TF.FileFunction` in 7 von 7 Gerber-Dateien | Standard (ohne `--no-x2`) | ja |
| Netzattribute | angehakt | `%TO.N` in F.Cu: 94, B.Cu: 95 | Standard (ohne `--no-netlist`) | ja |
| Bohrdatenformat | Excellon | Excellon (M48-Kopf, CAN_Lernpruefstand-NPTH.drl, CAN_Lernpruefstand-PTH.drl) | `--format excellon` | ja |
| Langlöcher | alternate drill mode for oval holes | keine Langlöcher auf der Platine (Soll aus der Platine: 0) | `--excellon-oval-format alternate` | ja |
| Ursprung | Absolute | Bohrkoordinaten = Platinenkoordinaten, größte Abweichung 0.0005 mm | `--drill-origin absolute` | ja |
| Einheit | Millimeter | CAN_Lernpruefstand-NPTH.drl: METRIC, CAN_Lernpruefstand-PTH.drl: METRIC | `--excellon-units mm` | ja |
| Nullen | Decimal format | CAN_Lernpruefstand-NPTH.drl: dezimal, CAN_Lernpruefstand-PTH.drl: dezimal | `--excellon-zeros-format decimal` | ja |
| PTH und NPTH | getrennte Dateien | CAN_Lernpruefstand-NPTH.drl (NonPlated,1,2,NPTH), CAN_Lernpruefstand-PTH.drl (Plated,1,2,PTH) | `--excellon-separate-th` | ja |
| Ablage | Gerber und Bohrdaten im selben Ordner, eine .zip | eine ZIP mit 9 Dateien | ZIP aus einem Ordner | ja |
| Dateinamen | englisch, ohne Sonderzeichen | nur A–Z, a–z, 0–9, _ . -: ja | Projektname ohne Umlaut | ja |
| Umriss | Edge.Cuts als eine geschlossene Kontur | geschlossen: ja, 4 Striche | – | ja |
| DRC vor dem Export | Errors 0, Warnings 0 | DRC der neu gefüllten Kopie (`--schematic-parity --severity-all`): 0 Verstöße, 0 unverbunden, 0 Abweichungen Schaltplan, 0 ausgeblendet | `kicad-cli pcb drc` vor dem Export | ja |

Nicht aus der Anleitung, sondern aus den Festlegungen: kein Platzhalter „JLCJLCJLCJLC“ (Texte auf der Platine mit „JLC“: 0, Dateien mit „JLC“: 0); Gerber-Jobdatei (`.gbrjob`) nicht in der ZIP, JLCPCB verlangt sie nicht.

## Dateiliste

Soll: sieben Gerber-Lagen nach Auftrag (B.2) und JLCPCB-Anleitung, je Lage die X2-Dateifunktion und die Protel-Endung; zwei Bohrdateien. Soll-Elemente je Lage: Zahl der Elemente auf dieser Lage in der Platinendatei (Grafik, Texte, Bauteilgrafik, Pads, Leiterbahnen, Durchkontaktierungen, Flächen). Daraus folgt das Soll für den Inhalt: Elemente vorhanden → Datei mit Zeichenbefehlen; keine Elemente → Datei vorhanden und leer.

| Lage | Inhalt | Datei | Bytes | Blitze / Striche / Regionen | Elemente Platine | Objekte Gerber | Soll | Ist | stimmt |
|---|---|---|---|---|---|---|---|---|---|
| F.Cu | Kupfer oben | `CAN_Lernpruefstand-F_Cu.gtl` | 10347 | 80 / 66 / 0 | 152 | 146 | Inhalt | Inhalt | ja |
| B.Cu | Kupfer unten | `CAN_Lernpruefstand-B_Cu.gbl` | 133951 | 80 / 80 / 1 | 167 | 161 | Inhalt | Inhalt | ja |
| F.Mask | Lötstoppmaske oben | `CAN_Lernpruefstand-F_Mask.gts` | 4350 | 83 / 0 / 0 | 83 | 83 | Inhalt | Inhalt | ja |
| B.Mask | Lötstoppmaske unten | `CAN_Lernpruefstand-B_Mask.gbs` | 4350 | 83 / 0 / 0 | 83 | 83 | Inhalt | Inhalt | ja |
| F.SilkS | Bestückungsdruck oben | `CAN_Lernpruefstand-F_Silkscreen.gto` | 143342 | 0 / 2805 / 4 | 202 | 2809 | Inhalt | Inhalt | ja |
| B.SilkS | Bestückungsdruck unten | `CAN_Lernpruefstand-B_Silkscreen.gbo` | 464 | 0 / 0 / 0 | 0 | 0 | leer | leer | ja |
| Edge.Cuts | Umriss | `CAN_Lernpruefstand-Edge_Cuts.gm1` | 697 | 0 / 4 / 0 | 4 | 4 | Inhalt | Inhalt | ja |

Die Zahlen „Elemente Platine“ und „Objekte Gerber“ zählen Verschiedenes: Ein Text ist auf der Platine ein Element und im Gerber viele Striche; NPTH-Pads zählen auf der Platine bei den Kupferlagen mit, erzeugen dort aber kein Kupfer. Geprüft wird hier nur: Lage hat Inhalt genau dann, wenn die Platine dort Elemente hat. Den Inhalt selbst prüfen die Abschnitte Umriss, Bohrungen und Kupfer.

| Bohrdatei | Inhalt | Datei | Bytes | Werkzeuge | Bohrungen |
|---|---|---|---|---|---|
| PTH | Bohrungen durchkontaktiert | `CAN_Lernpruefstand-PTH.drl` | 1890 | 7 | 80 |
| NPTH | Bohrungen nicht durchkontaktiert | `CAN_Lernpruefstand-NPTH.drl` | 416 | 1 | 6 |

| Datei | Format | Einheit | Polarität | Netzattribute `TO.N` | `LPC` |
|---|---|---|---|---|---|
| `CAN_Lernpruefstand-F_Cu.gtl` | 4.6 | MM | Positive | 94 | 0 |
| `CAN_Lernpruefstand-B_Cu.gbl` | 4.6 | MM | Positive | 95 | 0 |
| `CAN_Lernpruefstand-F_Mask.gts` | 4.6 | MM | Negative | 0 | 0 |
| `CAN_Lernpruefstand-B_Mask.gbs` | 4.6 | MM | Negative | 0 | 0 |
| `CAN_Lernpruefstand-F_Silkscreen.gto` | 4.6 | MM | Positive | 0 | 0 |
| `CAN_Lernpruefstand-B_Silkscreen.gbo` | 4.6 | MM | Positive | 0 | 0 |
| `CAN_Lernpruefstand-Edge_Cuts.gm1` | 4.6 | MM | – | 0 | 0 |

**B.SilkS ist leer, Soll leer.** Die Platine hat auf B.SilkS keine Elemente (0); der gesamte Bestückungsdruck liegt auf der Oberseite. Die Datei ist vorhanden und gültig (Kopf, Blendenliste leer, `M02`) und bleibt in der ZIP-Datei. Entscheidung des Nutzers vom 14.11.2026: B.Silkscreen bleibt leer, die freigegebene Platine wird nicht geändert.

## Umriss

| | x min | y min | x max | y max | Breite | Höhe |
|---|---|---|---|---|---|---|
| Edge.Cuts aus `CAN_Lernpruefstand-Edge_Cuts.gm1` | 100.0000 | 60.0000 | 143.1100 | 152.5500 | 43.1100 | 92.5500 |
| Edge.Cuts der Platine (Endpunkte, gr_line) | 100.0000 | 60.0000 | 143.1100 | 152.5500 | 43.1100 | 92.5500 |
| `reports/PLATZIERUNG.md` (Platinengröße) | | | | | 43.11 | 92.55 |

Umriss geschlossen: ja (4 Striche, Strichbreite 0.100 mm; jeder Endpunkt gehört zu zwei Strichen). Maße auf der Mittellinie der Umrisslinie.

## Bohrungen

Soll: jede Bohrung der Platinendatei (Pads mit `drill`, Durchkontaktierungen). Ist: Excellon-Dateien. Lage je Achse auf 0,0005 mm genau (halbe Auflösung: KiCad schreibt Excellon in mm mit drei Nachkommastellen; „größte Abweichung“ = größere Achsabweichung), Durchmesser auf 0.0005 mm. Pads mit `thru_hole` gehören in die PTH-Datei, `np_thru_hole` in die NPTH-Datei.

| Gruppe | Datei | Zahl Soll | Zahl Ist | Ø Soll | Ø Ist | Lage gleich | größte Abweichung |
|---|---|---|---|---|---|---|---|
| J1 | PTH | 14 | 14 | 1.00 | 1.00 | ja | 0.0000 mm |
| J2 | PTH | 12 | 12 | 1.00 | 1.00 | ja | 0.0000 mm |
| Modul-H1/H2 (in J2) | NPTH | 2 | 2 | 3.20 | 3.20 | ja | 0.0000 mm |
| J3 | PTH | 2 | 2 | 1.30 | 1.30 | ja | 0.0000 mm |
| J4 | PTH | 6 | 6 | 1.00 | 1.00 | ja | 0.0000 mm |
| J5 | PTH | 10 | 10 | 1.00 | 1.00 | ja | 0.0000 mm |
| J6 | PTH | 2 | 2 | 1.30 | 1.30 | ja | 0.0000 mm |
| D1 | PTH | 2 | 2 | 1.10 | 1.10 | ja | 0.0000 mm |
| JP2 | PTH | 2 | 2 | 1.00 | 1.00 | ja | 0.0000 mm |
| JP3 | PTH | 2 | 2 | 1.00 | 1.00 | ja | 0.0000 mm |
| JP4 | PTH | 2 | 2 | 1.00 | 1.00 | ja | 0.0000 mm |
| TP1 | PTH | 1 | 1 | 1.60 | 1.60 | ja | 0.0000 mm |
| LED1 | PTH | 2 | 2 | 0.90 | 0.90 | ja | 0.0000 mm |
| R1 | PTH | 2 | 2 | 0.80 | 0.80 | ja | 0.0000 mm |
| R2 | PTH | 2 | 2 | 0.80 | 0.80 | ja | 0.0000 mm |
| R3 | PTH | 2 | 2 | 0.80 | 0.80 | ja | 0.0000 mm |
| R4 | PTH | 2 | 2 | 0.80 | 0.80 | ja | 0.0000 mm |
| R5 | PTH | 2 | 2 | 0.80 | 0.80 | ja | 0.0000 mm |
| R6 | PTH | 2 | 2 | 0.80 | 0.80 | ja | 0.0000 mm |
| R7 | PTH | 2 | 2 | 0.80 | 0.80 | ja | 0.0000 mm |
| R8 | PTH | 2 | 2 | 0.80 | 0.80 | ja | 0.0000 mm |
| S1 | PTH | 4 | 4 | 1.10 | 1.10 | ja | 0.0000 mm |
| H1–H4 (Befestigung M3) | NPTH | 4 | 4 | 3.20 | 3.20 | ja | 0.0000 mm |
| Durchkontaktierungen | PTH | 3 | 3 | 0.40 | 0.40 | ja | 0.0005 mm |
| **Summe** | | 86 | 86 | | | | |

Bohrungen in den Bohrdaten ohne Gegenstück auf der Platine: 0.

| Werkzeug | Datei | Ø | Bohrungen |
|---|---|---|---|
| T1 | `CAN_Lernpruefstand-PTH.drl` | 0.400 mm | 3 |
| T2 | `CAN_Lernpruefstand-PTH.drl` | 0.800 mm | 16 |
| T3 | `CAN_Lernpruefstand-PTH.drl` | 0.900 mm | 2 |
| T4 | `CAN_Lernpruefstand-PTH.drl` | 1.000 mm | 48 |
| T5 | `CAN_Lernpruefstand-PTH.drl` | 1.100 mm | 6 |
| T6 | `CAN_Lernpruefstand-PTH.drl` | 1.300 mm | 4 |
| T7 | `CAN_Lernpruefstand-PTH.drl` | 1.600 mm | 1 |
| T1 | `CAN_Lernpruefstand-NPTH.drl` | 3.200 mm | 6 |

Die einzelnen Bohrungen mit Lage (Platinenkoordinaten):

| Bohrung | Gruppe | Datei | x | y | Ø Soll | Ø Ist | gefunden |
|---|---|---|---|---|---|---|---|
| H4 | H1–H4 (Befestigung M3) | NPTH | 139.110 | 148.550 | 3.20 | 3.20 | ja |
| J3-1 | J3 | PTH | 105.600 | 133.790 | 1.30 | 1.30 | ja |
| J3-2 | J3 | PTH | 105.600 | 138.870 | 1.30 | 1.30 | ja |
| JP2-1 | JP2 | PTH | 125.100 | 149.840 | 1.00 | 1.00 | ja |
| JP2-2 | JP2 | PTH | 122.560 | 149.840 | 1.00 | 1.00 | ja |
| H1 | H1–H4 (Befestigung M3) | NPTH | 104.000 | 64.000 | 3.20 | 3.20 | ja |
| R3-1 | R3 | PTH | 133.500 | 86.110 | 0.80 | 0.80 | ja |
| R3-2 | R3 | PTH | 133.500 | 75.950 | 0.80 | 0.80 | ja |
| R2-1 | R2 | PTH | 117.100 | 131.650 | 0.80 | 0.80 | ja |
| R2-2 | R2 | PTH | 117.100 | 141.810 | 0.80 | 0.80 | ja |
| J4-1 | J4 | PTH | 102.540 | 90.580 | 1.00 | 1.00 | ja |
| J4-2 | J4 | PTH | 102.540 | 93.120 | 1.00 | 1.00 | ja |
| J4-3 | J4 | PTH | 102.540 | 95.660 | 1.00 | 1.00 | ja |
| J4-4 | J4 | PTH | 102.540 | 98.200 | 1.00 | 1.00 | ja |
| J4-5 | J4 | PTH | 102.540 | 100.740 | 1.00 | 1.00 | ja |
| J4-6 | J4 | PTH | 102.540 | 103.280 | 1.00 | 1.00 | ja |
| R7-1 | R7 | PTH | 120.700 | 86.110 | 0.80 | 0.80 | ja |
| R7-2 | R7 | PTH | 120.700 | 75.950 | 0.80 | 0.80 | ja |
| R5-1 | R5 | PTH | 127.100 | 86.110 | 0.80 | 0.80 | ja |
| R5-2 | R5 | PTH | 127.100 | 75.950 | 0.80 | 0.80 | ja |
| J1-1 | J1 | PTH | 136.730 | 89.030 | 1.00 | 1.00 | ja |
| J1-2 | J1 | PTH | 134.190 | 89.030 | 1.00 | 1.00 | ja |
| J1-3 | J1 | PTH | 131.650 | 89.030 | 1.00 | 1.00 | ja |
| J1-4 | J1 | PTH | 129.110 | 89.030 | 1.00 | 1.00 | ja |
| J1-5 | J1 | PTH | 126.570 | 89.030 | 1.00 | 1.00 | ja |
| J1-6 | J1 | PTH | 124.030 | 89.030 | 1.00 | 1.00 | ja |
| J1-7 | J1 | PTH | 121.490 | 89.030 | 1.00 | 1.00 | ja |
| J1-8 | J1 | PTH | 121.490 | 104.270 | 1.00 | 1.00 | ja |
| J1-9 | J1 | PTH | 124.030 | 104.270 | 1.00 | 1.00 | ja |
| J1-10 | J1 | PTH | 126.570 | 104.270 | 1.00 | 1.00 | ja |
| J1-11 | J1 | PTH | 129.110 | 104.270 | 1.00 | 1.00 | ja |
| J1-12 | J1 | PTH | 131.650 | 104.270 | 1.00 | 1.00 | ja |
| J1-13 | J1 | PTH | 134.190 | 104.270 | 1.00 | 1.00 | ja |
| J1-14 | J1 | PTH | 136.730 | 104.270 | 1.00 | 1.00 | ja |
| J5-1 | J5 | PTH | 130.000 | 66.500 | 1.00 | 1.00 | ja |
| J5-2 | J5 | PTH | 130.000 | 69.040 | 1.00 | 1.00 | ja |
| J5-3 | J5 | PTH | 127.460 | 66.500 | 1.00 | 1.00 | ja |
| J5-4 | J5 | PTH | 127.460 | 69.040 | 1.00 | 1.00 | ja |
| J5-5 | J5 | PTH | 124.920 | 66.500 | 1.00 | 1.00 | ja |
| J5-6 | J5 | PTH | 124.920 | 69.040 | 1.00 | 1.00 | ja |
| J5-7 | J5 | PTH | 122.380 | 66.500 | 1.00 | 1.00 | ja |
| J5-8 | J5 | PTH | 122.380 | 69.040 | 1.00 | 1.00 | ja |
| J5-9 | J5 | PTH | 119.840 | 66.500 | 1.00 | 1.00 | ja |
| J5-10 | J5 | PTH | 119.840 | 69.040 | 1.00 | 1.00 | ja |
| JP4-1 | JP4 | PTH | 124.500 | 141.150 | 1.00 | 1.00 | ja |
| JP4-2 | JP4 | PTH | 124.500 | 138.610 | 1.00 | 1.00 | ja |
| R6-1 | R6 | PTH | 123.900 | 86.110 | 0.80 | 0.80 | ja |
| R6-2 | R6 | PTH | 123.900 | 75.950 | 0.80 | 0.80 | ja |
| R8-1 | R8 | PTH | 117.500 | 86.110 | 0.80 | 0.80 | ja |
| R8-2 | R8 | PTH | 117.500 | 75.950 | 0.80 | 0.80 | ja |
| R4-1 | R4 | PTH | 130.300 | 86.110 | 0.80 | 0.80 | ja |
| R4-2 | R4 | PTH | 130.300 | 75.950 | 0.80 | 0.80 | ja |
| R1-1 | R1 | PTH | 120.300 | 131.650 | 0.80 | 0.80 | ja |
| R1-2 | R1 | PTH | 120.300 | 141.810 | 0.80 | 0.80 | ja |
| TP1-1 | TP1 | PTH | 113.500 | 133.050 | 1.60 | 1.60 | ja |
| Modul-H2 | Modul-H1/H2 (in J2) | NPTH | 103.500 | 111.050 | 3.20 | 3.20 | ja |
| Modul-H1 | Modul-H1/H2 (in J2) | NPTH | 135.500 | 111.050 | 3.20 | 3.20 | ja |
| J2-1 | J2 | PTH | 118.950 | 109.550 | 1.00 | 1.00 | ja |
| J2-2 | J2 | PTH | 121.490 | 109.550 | 1.00 | 1.00 | ja |
| J2-3 | J2 | PTH | 124.030 | 109.550 | 1.00 | 1.00 | ja |
| J2-4 | J2 | PTH | 126.570 | 109.550 | 1.00 | 1.00 | ja |
| J2-5 | J2 | PTH | 129.110 | 109.550 | 1.00 | 1.00 | ja |
| J2-6 | J2 | PTH | 131.650 | 109.550 | 1.00 | 1.00 | ja |
| J2-7 | J2 | PTH | 118.950 | 128.550 | 1.00 | 1.00 | ja |
| J2-8 | J2 | PTH | 121.490 | 128.550 | 1.00 | 1.00 | ja |
| J2-9 | J2 | PTH | 124.030 | 128.550 | 1.00 | 1.00 | ja |
| J2-10 | J2 | PTH | 126.570 | 128.550 | 1.00 | 1.00 | ja |
| J2-11 | J2 | PTH | 129.110 | 128.550 | 1.00 | 1.00 | ja |
| J2-12 | J2 | PTH | 131.650 | 128.550 | 1.00 | 1.00 | ja |
| J6-1 | J6 | PTH | 137.510 | 138.750 | 1.30 | 1.30 | ja |
| J6-2 | J6 | PTH | 137.510 | 133.670 | 1.30 | 1.30 | ja |
| D1-1 | D1 | PTH | 130.550 | 143.450 | 1.10 | 1.10 | ja |
| D1-2 | D1 | PTH | 140.710 | 143.450 | 1.10 | 1.10 | ja |
| LED1-1 | LED1 | PTH | 129.000 | 149.840 | 0.90 | 0.90 | ja |
| LED1-2 | LED1 | PTH | 131.540 | 149.840 | 0.90 | 0.90 | ja |
| H2 | H1–H4 (Befestigung M3) | NPTH | 139.110 | 64.000 | 3.20 | 3.20 | ja |
| H3 | H1–H4 (Befestigung M3) | NPTH | 104.000 | 148.550 | 3.20 | 3.20 | ja |
| JP3-1 | JP3 | PTH | 109.300 | 146.050 | 1.00 | 1.00 | ja |
| JP3-2 | JP3 | PTH | 109.300 | 148.590 | 1.00 | 1.00 | ja |
| S1-1 | S1 | PTH | 112.700 | 146.050 | 1.10 | 1.10 | ja |
| S1-1 | S1 | PTH | 119.200 | 146.050 | 1.10 | 1.10 | ja |
| S1-2 | S1 | PTH | 112.700 | 150.550 | 1.10 | 1.10 | ja |
| S1-2 | S1 | PTH | 119.200 | 150.550 | 1.10 | 1.10 | ja |
| Via 3V3 | Durchkontaktierungen | PTH | 117.427 | 115.581 | 0.40 | 0.40 | ja |
| Via 3V3 | Durchkontaktierungen | PTH | 130.822 | 108.044 | 0.40 | 0.40 | ja |
| Via 5V | Durchkontaktierungen | PTH | 119.552 | 106.181 | 0.40 | 0.40 | ja |

## Kupfer, Lötstoppmaske, Bestückungsdruck

| Lage | Pads/Durchkontaktierungen Soll | Blitze Ist | ohne Blitz | Größe falsch | Blitze ohne Pad |
|---|---|---|---|---|---|
| F.Cu | 80 | 80 | 0 | 0 | 0 |
| B.Cu | 80 | 80 | 0 | 0 | 0 |
| F.Mask (Öffnungen, Maskenrand 0.00 mm) | 83 | 83 | 0 | 0 | 0 |
| B.Mask (Öffnungen, Maskenrand 0.00 mm) | 83 | 83 | 0 | 0 | 0 |

Kupfer-Soll: Pads mit Kupferlage und Durchkontaktierungen; NPTH-Pads, die nicht größer als ihr Loch sind, zeichnet KiCad nicht ins Kupfer (H1–H4, Modul-H1/H2). Masken-Soll: jedes Pad mit Maskenlage, Größe = Pad + 2 × Maskenrand; Durchkontaktierungen abgedeckt (Platine: `tenting` oben ja, unten ja), Öffnungen an Durchkontaktierungen: keine erlaubt.

| Lage | Leiterbahnen Soll | Striche Ist | Endpunkte und Breite gleich | Breiten | Fläche Soll | Fläche Ist |
|---|---|---|---|---|---|---|
| F.Cu | 66 | 66 | ja | 0.25, 0.50 mm | 0 Polygone, 0.000 mm² | 0 Regionen, 0.000 mm² |
| B.Cu | 80 | 80 | ja | 0.25, 0.50 mm | 1 Polygone, 3078.977 mm² | 1 Regionen, 3078.977 mm² |

Bögen auf der Platine (Leiterbahnen): 0.

| Lage | kleinste Strichbreite | Striche | Striche über den Umriss hinaus | Blitze/Regionen | Soll |
|---|---|---|---|---|---|
| F.SilkS | 0.150 mm | 2805 | 0 | 4 | ≥ 0.15 mm (Festlegung) |
| B.SilkS | – (leer) | 0 | 0 | 0 | ≥ 0.15 mm (Festlegung) |

Die Schrifthöhe (≥ 1,0 mm) und den Abstand Bestückungsdruck–Pad (≥ 0,15 mm) prüfen `check_platzierung.py` und `check_routing.py` an der Platine (`reports/PLATZIERUNG.md`, `reports/ROUTING.md`); aus den Strichen der Gerber-Datei lässt sich die Schrifthöhe nicht eindeutig zurückgewinnen.

## Flächen neu gefüllt

| Fläche | Lage | Polygone vorher | nachher | Punkte vorher | nachher | mm² vorher | nachher | Punkt für Punkt gleich | Zwischenpunkte auf Geraden vorher / nachher | gleich |
|---|---|---|---|---|---|---|---|---|---|---|
| GND_unten | B.Cu | 1 | 1 | 4792 | 4793 | 3078.977 | 3078.977 | **nein** | 183 / 184 | ja |

`fertigung_flaechen.py` füllt die Flächen einer Kopie mit `pcbnew.ZONE_FILLER` neu; verglichen werden die `filled_polygon`-Einträge der Platinendatei und der Kopie, zuerst Punkt für Punkt, sonst nach dem Entfernen von Zwischenpunkten, die im Raster 1 nm genau auf der Strecke zwischen ihren Nachbarn liegen (sie ändern die Fläche nicht). Aus der Kopie wird exportiert, zusätzlich mit `--check-zones`. Die Platinendatei im Projekt bleibt unverändert.

## Lagenbilder aus den zurückgelesenen Daten

Werkzeuge zum Zurücklesen von Gerber: `gerbv`, `pygerber` und `gerbonara` sind nicht installiert. GerbView (`/Applications/KiCad/GerbView.app`, KiCad 10.0.8) ist vorhanden, hat aber keine Kommandozeile und keine Python-Schnittstelle für einen Bildexport. Die Bilder unten zeichnet deshalb `check_fertigung.py` selbst aus den Gerber- und Excellon-Daten, die sein Leser `gerber_lesen.py` zurückgelesen hat. Das ist **kein unabhängiges Werkzeug**: Ein Fehler im Leser würde Prüfung und Bild gleichermaßen treffen. Unabhängig ansehen lassen sich die Dateien in GerbView (ZIP entpacken, Dateien laden) oder im Gerber-Viewer von JLCPCB beim Hochladen; für eine Prüfung per Skript fehlt `gerbv` (`brew install gerbv`).

Alle Seiten 1:1 in `reports/Fertigung_Gerber_rueckgelesen.pdf` (mit „Tatsächliche Größe“ drucken).

**F.Cu**

![F.Cu](fertigung_bilder/01_F_Cu.png)

**B.Cu**

![B.Cu](fertigung_bilder/02_B_Cu.png)

**F.Mask**

![F.Mask](fertigung_bilder/03_F_Mask.png)

**B.Mask**

![B.Mask](fertigung_bilder/04_B_Mask.png)

**F.SilkS**

![F.SilkS](fertigung_bilder/05_F_SilkS.png)

**B.SilkS**

![B.SilkS](fertigung_bilder/06_B_SilkS.png)

**Edge.Cuts**

![Edge.Cuts](fertigung_bilder/07_Edge_Cuts.png)

**Bohrungen**

![Bohrungen](fertigung_bilder/08_Bohrungen.png)

## Annahmen

- Maßgeblich ist die JLCPCB-Anleitung für KiCad 9 (Nr. 30, Stand 10.11.2026); eine Anleitung für KiCad 10 gibt es nicht. Die Dialogeinstellungen von KiCad 9 sind auf die Optionen von `kicad-cli pcb export gerbers/drill` 10.0.8 übertragen (Tabelle oben).
- F.Paste und B.Paste werden nicht exportiert: Die Platine hat nur bedrahtete Bauteile und keine Pads mit Pastenlage; die Anleitung verlangt die Lagen nur für Schablone oder Bestückung, bestellt wird die unbestückte Leiterplatte.
- Die Gerber-Jobdatei (`.gbrjob`) kommt nicht in die ZIP-Datei; die Anleitung nennt sie nicht.
- Bohrkarte und Bohrbericht (`--generate-map`, `--generate-report`) werden nicht erzeugt; die Anleitung verlangt sie nicht, die Bohrungen stehen in diesem Bericht.
- Exportiert wird aus einer Kopie der Platine mit neu gefüllten Flächen. Weil die Füllung gleich der Platinendatei ist, entsprechen die Fertigungsdaten der freigegebenen Platine.
- Toleranzen beim Zurücklesen: Lage 0,0005 mm, Durchmesser und Größen 0,0005 mm, Kupferfläche 0,01 mm². Gerber 4.6 löst 1 nm auf, Excellon von KiCad 1 µm (drei Nachkommastellen in mm); die Lage einer Bohrung darf deshalb in x und in y je bis zur halben Auflösung (0,5 µm) abweichen (seit V0.2 je Achse geprüft, vorher als Abstand).
- Die Bilder der Lagen stammen aus dem eigenen Leser `gerber_lesen.py`, nicht aus einem unabhängigen Werkzeug.
- Ob eine Gerber-Lage Inhalt haben muss, folgt aus der Platinendatei: B.Silkscreen hat dort keine Elemente und ist deshalb leer zu exportieren (Entscheidung Nutzer, 14.11.2026). Die Datei bleibt in der ZIP-Datei, weil die JLCPCB-Anleitung (Nr. 30) die Lage für 2-Lagen-Platinen nennt.
- Leiterplattendicke 1,6 mm, FR4 und 1 oz Kupfer sind Festlegungen (Nutzer, 14.11.2026); sie stehen nicht in den Gerber-Daten, sondern werden bei der Bestellung gewählt (`fertigung/BESTELLBLATT_JLCPCB.md`). Die Platinendatei führt 1,6 mm als Dicke.

## Offen

- Passprobe der fertigen Platine 1:1 mit aufgelegtem XIAO und CAN-Modul (Abnahme); aus den Dateien nicht ersetzbar.
- Sichtprüfung der Fertigungsdaten durch den Nutzer (ZIP in GerbView oder im JLCPCB-Viewer, Lagenbilder in `reports/Fertigung_Gerber_rueckgelesen.pdf`).
- Punkte unter „Am realen Bauteil zu prüfen“ und Bezug der Unterlegscheibe M3 × 1,0 mm (`reports/ABNAHME.md`).
- Keine Fertigungsfreigabe; nichts hochgeladen, nichts bestellt.

## Unterlagen

Alle Pfade relativ zum Projektwurzelverzeichnis.

| Datei | Inhalt |
|---|---|
| `knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip` | Gerber (7 Lagen) und Bohrdaten (PTH, NPTH) für JLCPCB |
| `knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip.sha256` | SHA-256 der ZIP-Datei |
| `knoten/fertigung/BESTELLBLATT_JLCPCB.md` | Bestellblatt Leiterplatte: Festlegungen und offene Optionen |
| `knoten/fertigung/BESTELLLISTE.md` | Bestellliste der Bauteile für einen und vier Knoten |
| `knoten/fertigung/bestellliste_1_knoten.csv, bestellliste_4_knoten.csv` | Bestellliste als CSV (Semikolon, UTF-8) |
| `knoten/fertigung/CAN_Lernpruefstand_Bestueckungsplan_1zu1.pdf` | Bestückungsplan 1:1 und Lötreihenfolge |
| `knoten/reports/ABNAHME.md` | Abnahmetabelle mit Stand und Beleg (von Hand) |
| `knoten/reports/NEUAUFBAU.md` | Neuaufbau aus den Skripten im leeren Ordner, Vergleich mit dem freigegebenen Stand |
| `knoten/reports/Fertigung_Gerber_rueckgelesen.pdf` | Lagenbilder 1:1 aus den zurückgelesenen Gerber- und Bohrdaten |
| `knoten/reports/fertigung_bilder/` | dieselben Bilder als PNG |
| `knoten/reports/drc_fertigung.json` | DRC der neu gefüllten Kopie |
| `knoten/reports/fertigung_flaechen.json` | Vergleich der Flächenfüllung |
| `knoten/referenzen/JLCPCB_KiCad9_Gerber_Drill_2026-11-14.html` | JLCPCB-Anleitung (Nr. 30) |

## Neuaufbau (Teil A)

`reports/NEUAUFBAU.md`: **Ergebnis: BESTANDEN** – 7 Builds, 41 erzeugte Dateien verglichen, 0 Abweichungen.
