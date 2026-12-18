# DSN-Prüfung (Stufe 4, vor Freerouting)

Erzeugt von `knoten/scripts/check_dsn.py`. Geprüft wird `knoten/reports/freerouting/CAN_Lernpruefstand.dsn` (Export mit pcbnew.ExportSpecctraDSN aus der platzierten Platine) gegen die Sollwerte in `scripts/soll/routing_regeln.csv` und `scripts/soll/sperrflaechen_soll.csv`. Koordinaten in mm, Ursprung linke obere Ecke des Umrisses, y nach unten.

**Ergebnis: BESTANDEN** – 0 Abweichungen.

## Regeln

| Prüfung | Soll | Ist in der DSN | stimmt |
|---|---|---|---|
| Umriss: Breite | 43.11 mm | 43.11 mm | ja |
| Umriss: Hoehe | 92.55 mm | 92.55 mm | ja |
| Grundregel (structure/rule): Breite | 0.25 mm (Default) | 0.250 mm | ja |
| Grundregel (structure/rule): Abstand | 0.25 mm (Default) | 0.250 mm | ja |
| Netzklasse Default: Leiterbahnbreite | 0.25 mm | 0.250 mm | ja |
| Netzklasse Default: Abstand | 0.25 mm | 0.250 mm | ja |
| Netzklasse Default: Durchkontaktierung | Via[0-1]_900:400_um | Via[0-1]_900:400_um | ja |
| Netzklasse Versorgung: Leiterbahnbreite | 0.50 mm | 0.500 mm | ja |
| Netzklasse Versorgung: Abstand | 0.25 mm | 0.250 mm | ja |
| Netzklasse Versorgung: Durchkontaktierung | Via[0-1]_900:400_um | Via[0-1]_900:400_um | ja |
| Netzklasse Versorgung: Netze | 3V3 5V 5V_D1 5V_EXT GND | 3V3 5V 5V_D1 5V_EXT GND | ja |
| jedes Netz genau einer Klasse | 30 Netze | 30 Zuordnungen | ja |
| Durchkontaktierung F.Cu: Kupfer-Ø (Padstack) | 0.90 mm | 0.900 mm | ja |
| Durchkontaktierung B.Cu: Kupfer-Ø (Padstack) | 0.90 mm | 0.900 mm | ja |
| Durchkontaktierung: Bohrung (nur im Padstack-Namen) | 0.40 mm | 0.400 mm | ja |
| Durchkontaktierung: Restring (Ø − Bohrung)/2 | ≥ 0.25 mm | 0.250 mm | ja |
| DSN ohne Leiterbahnen (Ausgang Platzierung) | 0 | 0 | ja |

## Sperrflächen

`keepout` sperrt in Specctra Leiterbahnen und Durchkontaktierungen. Sperrkreise sind 32-Ecke, die den Kreis umschließen: Innenkreis = kleinster Abstand der Kanten zur Mitte (muss ≥ Soll sein).

| Name | Lage | Soll (mm) | Ist in der DSN (mm) | stimmt |
|---|---|---|---|---|
| H1 | F.Cu | Kreis r ≥ 2.89, Mitte (4.00 | 4.00) | keepout, Innenkreis r = 2.890, Außenkreis r = 2.904 | ja |
| H1 | B.Cu | Kreis r ≥ 2.89, Mitte (4.00 | 4.00) | keepout, Innenkreis r = 2.890, Außenkreis r = 2.904 | ja |
| H2 | F.Cu | Kreis r ≥ 2.89, Mitte (39.11 | 4.00) | keepout, Innenkreis r = 2.890, Außenkreis r = 2.904 | ja |
| H2 | B.Cu | Kreis r ≥ 2.89, Mitte (39.11 | 4.00) | keepout, Innenkreis r = 2.890, Außenkreis r = 2.904 | ja |
| H3 | F.Cu | Kreis r ≥ 2.89, Mitte (4.00 | 88.55) | keepout, Innenkreis r = 2.890, Außenkreis r = 2.904 | ja |
| H3 | B.Cu | Kreis r ≥ 2.89, Mitte (4.00 | 88.55) | keepout, Innenkreis r = 2.890, Außenkreis r = 2.904 | ja |
| H4 | F.Cu | Kreis r ≥ 2.89, Mitte (39.11 | 88.55) | keepout, Innenkreis r = 2.890, Außenkreis r = 2.904 | ja |
| H4 | B.Cu | Kreis r ≥ 2.89, Mitte (39.11 | 88.55) | keepout, Innenkreis r = 2.890, Außenkreis r = 2.904 | ja |
| Modul-H2 | F.Cu | Kreis r ≥ 3.50, Mitte (3.50 | 51.05) | keepout, Innenkreis r = 3.500, Außenkreis r = 3.517 | ja |
| Modul-H2 | B.Cu | Kreis r ≥ 3.50, Mitte (3.50 | 51.05) | keepout, Innenkreis r = 3.500, Außenkreis r = 3.517 | ja |
| H1 | F.Cu | Ø 3.80, Mitte (4.00 | 4.00) | Ø 3.800, Mitte (4.000 | 4.000), Bild von H1 | ja |
| H1 | B.Cu | Ø 3.80, Mitte (4.00 | 4.00) | Ø 3.800, Mitte (4.000 | 4.000), Bild von H1 | ja |
| H2 | F.Cu | Ø 3.80, Mitte (39.11 | 4.00) | Ø 3.800, Mitte (39.110 | 4.000), Bild von H2 | ja |
| H2 | B.Cu | Ø 3.80, Mitte (39.11 | 4.00) | Ø 3.800, Mitte (39.110 | 4.000), Bild von H2 | ja |
| H3 | F.Cu | Ø 3.80, Mitte (4.00 | 88.55) | Ø 3.800, Mitte (4.000 | 88.550), Bild von H3 | ja |
| H3 | B.Cu | Ø 3.80, Mitte (4.00 | 88.55) | Ø 3.800, Mitte (4.000 | 88.550), Bild von H3 | ja |
| H4 | F.Cu | Ø 3.80, Mitte (39.11 | 88.55) | Ø 3.800, Mitte (39.110 | 88.550), Bild von H4 | ja |
| H4 | B.Cu | Ø 3.80, Mitte (39.11 | 88.55) | Ø 3.800, Mitte (39.110 | 88.550), Bild von H4 | ja |
| Modul-H2 | F.Cu | Ø 3.80, Mitte (3.50 | 51.05) | Ø 3.800, Mitte (3.500 | 51.050), Bild von J2 | ja |
| Modul-H2 | B.Cu | Ø 3.80, Mitte (3.50 | 51.05) | Ø 3.800, Mitte (3.500 | 51.050), Bild von J2 | ja |
| Modul-H1 | F.Cu | Ø 3.80, Mitte (35.50 | 51.05) | Ø 3.800, Mitte (35.500 | 51.050), Bild von J2 | ja |
| Modul-H1 | B.Cu | Ø 3.80, Mitte (35.50 | 51.05) | Ø 3.800, Mitte (35.500 | 51.050), Bild von J2 | ja |
| Kante oben | F.Cu | Streifen 0.50 mm, x 0.00–43.11, y 0.00–0.50 | keepout, x 0.000–43.110, y 0.000–0.500 | ja |
| Kante oben | B.Cu | Streifen 0.50 mm, x 0.00–43.11, y 0.00–0.50 | keepout, x 0.000–43.110, y 0.000–0.500 | ja |
| Kante unten | F.Cu | Streifen 0.50 mm, x 0.00–43.11, y 92.05–92.55 | keepout, x 0.000–43.110, y 92.050–92.550 | ja |
| Kante unten | B.Cu | Streifen 0.50 mm, x 0.00–43.11, y 92.05–92.55 | keepout, x 0.000–43.110, y 92.050–92.550 | ja |
| Kante links | F.Cu | Streifen 0.50 mm, x 0.00–0.50, y 0.00–92.55 | keepout, x 0.000–0.500, y 0.000–92.550 | ja |
| Kante links | B.Cu | Streifen 0.50 mm, x 0.00–0.50, y 0.00–92.55 | keepout, x 0.000–0.500, y 0.000–92.550 | ja |
| Kante rechts | F.Cu | Streifen 0.50 mm, x 42.61–43.11, y 0.00–92.55 | keepout, x 42.610–43.110, y 0.000–92.550 | ja |
| Kante rechts | B.Cu | Streifen 0.50 mm, x 42.61–43.11, y 0.00–92.55 | keepout, x 42.610–43.110, y 0.000–92.550 | ja |

## Hinweise

- Specctra kennt keinen eigenen Kantenabstand; die DSN enthält nur den Umriss (`boundary`). Der Abstand Kupfer zur Kante kommt deshalb über die Sperrstreifen in die DSN.
- Specctra kennt keine Bohrung. Die Bohrung der Durchkontaktierung steht nur im Padstack-Namen; KiCad liest sie beim SES-Import daraus zurück. Geprüft wird sie nach dem Import auf der Platine (ROUTING.md).
- Unbeschichtetes Loch zu Kupfer: KiCad schreibt um jedes NPTH einen Sperrkreis mit Ø Loch + 2 × 0,30 mm.
- Loch zu Loch (0,50 mm) steht nicht in der DSN; das prüft der DRC nach dem Import.
