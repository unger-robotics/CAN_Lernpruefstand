# Bauteilprüfung J3, J6 und TP1 gegen Herstellerdatenblätter

Erzeugt von `knoten/scripts/check_bauteile.py`. Sollwerte von Hand aus den Datenblättern (Nummern aus `knoten/referenzen/QUELLEN.csv`), Toleranz 0.005 mm.

**Ergebnis: BESTANDEN** – 0 Abweichungen.

## J3 und J6 – Phoenix Contact MKDS 1,5/ 2-5,08 (1715721) gegen Footprint

Footprint `knoten/TerminalBlock_CAN_Lernpruefstand.pretty/TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal.kicad_mod`.

| Prüfgröße | Soll | Ist | Quelle Soll | stimmt |
|---|---|---|---|---|
| Anzahl Pads | 2.000 | 2.000 | 2 Pole | ja |
| Pad 1 Bohrung Ø | 1.300 | 1.300 | Nr. 28 S. 7, S. 3 „Bohrlochdurchmesser“ | ja |
| Pad 2 Bohrung Ø | 1.300 | 1.300 | Nr. 28 S. 7, S. 3 „Bohrlochdurchmesser“ | ja |
| Raster Pad 1 → Pad 2 | 5.080 | 5.080 | Nr. 28 S. 7 | ja |
| Gehäusebreite (F.Fab, Richtung Raster) | 10.160 | 10.160 | Nr. 28 S. 3 Breite [w] | ja |
| Pad 1 zum Gehäuserand (Richtung Raster) | 2.540 | 2.540 | Nr. 28 S. 7 2,54 | ja |
| Pad 2 zum Gehäuserand (Richtung Raster) | 2.540 | 2.540 | Nr. 28 S. 7 2,54 | ja |
| Gehäusetiefe (F.Fab) | 9.800 | 9.800 | Nr. 28 S. 3/6 Länge 9,8 | ja |
| Stiftreihe zur Front (+y-Seite des Footprints) | 4.600 | 4.600 | Nr. 28 S. 6/7 4,6 | ja |
| Stiftreihe zur Rückseite (−y) | 5.200 | 5.200 | Nr. 28 S. 6: 9,8 − 4,6 | ja |
| Leitereinführung auf der Platine | −x (linke Kante, wie Modul-K3) | −x (linke Kante); Front bei x = 1.00 mm | Festlegung F2; Front = +y-Seite des Footprints | ja |
| J6: Leitereinführung zur Kante, nicht an der Kante von J3 | Front ≤ 1,5 mm vor der Kante, ≠ −x (linke Kante) | +x (rechte Kante); Front 1.00 mm vor der Kante | Mechanik V0.2; 1,5 mm Kriterium Claude (J3: 1,0 mm) | ja |

## TP1 – Keystone 5011 gegen Footprint

Footprint `knoten/CAN_Lernpruefstand.pretty/TestPoint_Keystone_5010-5014_Multipurpose.kicad_mod`.

| Prüfgröße | Soll | Ist | Quelle Soll | stimmt |
|---|---|---|---|---|
| Anzahl Pads | 1.000 | 1.000 | 1 Anschluss | ja |
| Bohrung Ø (Mtg. Hole .063") | 1.600 | 1.600 | Nr. 29 (K75 S. 62), Nr. 14 (M65 S. 56) | ja |
| Basis Ø (F.Fab-Kreis, nur Zeichnung) | 3.200 | 3.200 | Nr. 29 „.125 [3.2] DIA.“ (metrischer Katalogwert; .125" = 3,175 mm) | ja |
| Restring (Pad Ø 2.80 − Bohrung) / 2 | ≥ 0,250 | 0.600 | Regel Restring | ja |

