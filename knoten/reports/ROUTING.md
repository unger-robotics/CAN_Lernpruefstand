# Routing Knotenplatine CAN-Lernprüfstand (Stufe 4)

Erzeugt von `knoten/scripts/check_routing.py` mit KiCad 10.0.8. Platine aus `gen_pcb.py` (Platzierung) und `gen_routing.py` (SES-Import, GND-Fläche). Koordinaten platinenbezogen: Ursprung linke obere Ecke, x nach rechts, y nach unten, in mm.

**Ergebnis: BESTANDEN** – 0 Abweichungen.

## Freerouting

| | |
|---|---|
| Bezugsstand | `knoten/reports/freerouting/CAN_Lernpruefstand.ses` (SHA-256 `fc57259c17d0aa502dd6a1d1fd1dee9c41f54b6590a81dfa8249e458d43063ab`) |
| aus Lauf | `knoten/reports/freerouting/lauf_5/` (Aufruf, Version, Protokoll in `LAUF.md`, `freerouting.log`) |
| Werkzeug | Freerouting 2.5.0, `~/Werkzeuge/freerouting/freerouting-2.5.0.jar`, SHA-256 `f6f51bb02245e8e717f9359bd260cc9c5c0b1bc0acc8b7cb2cd5b8ffeb5de3c7`, Java 25 (Temurin) |
| Eingabe-DSN des Bezugslaufs | `knoten/reports/freerouting/lauf_5/CAN_Lernpruefstand.dsn` (SHA-256 `818592d6a0116e6f7d6c93c68c482d29525b1bc30dd8c9f394e29302481191c2`) |
| DSN der aktuellen Platzierung | gleich bis auf Bauteilumrisse (`reports/DSN_BEZUG.md`) |

**Gültigkeit der Leiterbahnen:** Belegt wird sie an der fertigen Platine, durch den DRC (alle Prüfungen, alle Schweregrade, mit Schaltplanabgleich) und den Vergleich jedes Pads mit der Netzliste in diesem Bericht, nicht durch einen erneuten Routing-Lauf. Die SES-Datei aus lauf_5 (V0.2) bleibt Bezugsstand; die SES von V0.1 (lauf_2) gilt nicht mehr. `build_routing.sh` prüft bei jedem Build, dass die DSN der aktuellen Platzierung gleich der Eingabe des Bezugslaufs ist (ausgenommen nur die `outline`-Einträge der Bauteilbilder), und bricht bei jeder anderen Abweichung ab.

## DRC (kicad-cli 10.0.8, --schematic-parity --severity-all)

| Prüfung | Anzahl | Soll |
|---|---|---|
| Verstöße | 0 | 0 |
| unverbundene Verbindungen | 0 | 0 |
| Abweichungen Schaltplan–Platine | 0 | 0 |
| ausgeblendete Prüfungen (ignored_checks) | 0 | 0 |
| Prüfungen auf „ignore“ in der Projektdatei | 0 | 0 |
| Ausnahmen (drc_exclusions, excluded) | 0 | 0 |

## Pads gegen Netzliste

75 Pins der Netzliste, 77 Kupfer-Pads auf der Platine (S1 hat je Pin zwei Pads). Ergebnis: alle stimmen.

| Pin | Netz Soll (Netzliste) | Netz Ist (Pad) | Pads | stimmt |
|---|---|---|---|---|
| D1-1 | 5V_D1 | 5V_D1 | 1 | ja |
| D1-2 | 5V_EXT | 5V_EXT | 1 | ja |
| J1-1 | LED | LED | 1 | ja |
| J1-2 | TASTER | TASTER | 1 | ja |
| J1-3 | INT | INT | 1 | ja |
| J1-4 | nCS | nCS | 1 | ja |
| J1-5 | D4 | D4 | 1 | ja |
| J1-6 | D5 | D5 | 1 | ja |
| J1-7 | D6 | D6 | 1 | ja |
| J1-8 | D7 | D7 | 1 | ja |
| J1-9 | SCK | SCK | 1 | ja |
| J1-10 | MISO | MISO | 1 | ja |
| J1-11 | MOSI | MOSI | 1 | ja |
| J1-12 | 3V3 | 3V3 | 1 | ja |
| J1-13 | GND | GND | 1 | ja |
| J1-14 | 5V | 5V | 1 | ja |
| J2-1 | 5V | 5V | 1 | ja |
| J2-2 | GND | GND | 1 | ja |
| J2-3 | SCK | SCK | 1 | ja |
| J2-4 | MISO | MISO | 1 | ja |
| J2-5 | MOSI | MOSI | 1 | ja |
| J2-6 | nCS | nCS | 1 | ja |
| J2-7 | 5V | 5V | 1 | ja |
| J2-8 | GND | GND | 1 | ja |
| J2-9 | unconnected-(J2-INT1-Pad9) | unconnected-(J2-INT1-Pad9) | 1 | ja |
| J2-10 | unconnected-(J2-INT0-Pad10) | unconnected-(J2-INT0-Pad10) | 1 | ja |
| J2-11 | INT | INT | 1 | ja |
| J2-12 | unconnected-(J2-CLKO-Pad12) | unconnected-(J2-CLKO-Pad12) | 1 | ja |
| J3-1 | GND | GND | 1 | ja |
| J3-2 | GND | GND | 1 | ja |
| J4-1 | GND | GND | 1 | ja |
| J4-2 | SCK | SCK | 1 | ja |
| J4-3 | MOSI | MOSI | 1 | ja |
| J4-4 | MISO | MISO | 1 | ja |
| J4-5 | nCS | nCS | 1 | ja |
| J4-6 | INT | INT | 1 | ja |
| J5-1 | J5_D0 | J5_D0 | 1 | ja |
| J5-2 | J5_D1 | J5_D1 | 1 | ja |
| J5-3 | J5_D4 | J5_D4 | 1 | ja |
| J5-4 | J5_D5 | J5_D5 | 1 | ja |
| J5-5 | J5_D6 | J5_D6 | 1 | ja |
| J5-6 | J5_D7 | J5_D7 | 1 | ja |
| J5-7 | unconnected-(J5-Pin_7-Pad7) | unconnected-(J5-Pin_7-Pad7) | 1 | ja |
| J5-8 | unconnected-(J5-Pin_8-Pad8) | unconnected-(J5-Pin_8-Pad8) | 1 | ja |
| J5-9 | GND | GND | 1 | ja |
| J5-10 | 3V3 | 3V3 | 1 | ja |
| J6-1 | 5V_EXT | 5V_EXT | 1 | ja |
| J6-2 | GND | GND | 1 | ja |
| JP2-1 | LED_K | LED_K | 1 | ja |
| JP2-2 | LED | LED | 1 | ja |
| JP3-1 | TASTER_S1 | TASTER_S1 | 1 | ja |
| JP3-2 | TASTER | TASTER | 1 | ja |
| JP4-1 | 5V_D1 | 5V_D1 | 1 | ja |
| JP4-2 | 5V | 5V | 1 | ja |
| LED1-1 | LED_K | LED_K | 1 | ja |
| LED1-2 | Net-(LED1-A) | Net-(LED1-A) | 1 | ja |
| R1-1 | 3V3 | 3V3 | 1 | ja |
| R1-2 | Net-(LED1-A) | Net-(LED1-A) | 1 | ja |
| R2-1 | 3V3 | 3V3 | 1 | ja |
| R2-2 | TASTER_S1 | TASTER_S1 | 1 | ja |
| R3-1 | LED | LED | 1 | ja |
| R3-2 | J5_D0 | J5_D0 | 1 | ja |
| R4-1 | TASTER | TASTER | 1 | ja |
| R4-2 | J5_D1 | J5_D1 | 1 | ja |
| R5-1 | D4 | D4 | 1 | ja |
| R5-2 | J5_D4 | J5_D4 | 1 | ja |
| R6-1 | D5 | D5 | 1 | ja |
| R6-2 | J5_D5 | J5_D5 | 1 | ja |
| R7-1 | D6 | D6 | 1 | ja |
| R7-2 | J5_D6 | J5_D6 | 1 | ja |
| R8-1 | D7 | D7 | 1 | ja |
| R8-2 | J5_D7 | J5_D7 | 1 | ja |
| S1-1 | TASTER_S1 | TASTER_S1 | 2 | ja |
| S1-2 | GND | GND | 2 | ja |
| TP1-1 | GND | GND | 1 | ja |

## Je Netz

Länge = Summe der Leiterbahnlängen (ohne Pads und Fläche). Breite Soll: Default 0.25 mm, Versorgung 0.50 mm (3V3, 5V, 5V_D1, 5V_EXT, GND).

| Netz | Netzklasse Soll | Netzklasse Ist | Länge F.Cu | Länge B.Cu | Länge gesamt | Lagen | Breiten Ist | Durchkontaktierungen | Breite = Klasse |
|---|---|---|---|---|---|---|---|---|---|
| 3V3 | Versorgung | Versorgung | 20.32 | 65.28 | 85.60 | F.Cu+B.Cu | 0.50 | 2 | ja |
| 5V | Versorgung | Versorgung | 35.05 | 17.97 | 53.01 | F.Cu+B.Cu | 0.50 | 1 | ja |
| 5V_D1 | Versorgung | Versorgung | 0.00 | 7.00 | 7.00 | B.Cu | 0.50 | 0 | ja |
| 5V_EXT | Versorgung | Versorgung | 0.00 | 6.03 | 6.03 | B.Cu | 0.50 | 0 | ja |
| D4 | Default | Default | 0.00 | 3.14 | 3.14 | B.Cu | 0.25 | 0 | ja |
| D5 | Default | Default | 2.97 | 0.00 | 2.97 | F.Cu | 0.25 | 0 | ja |
| D6 | Default | Default | 3.25 | 0.00 | 3.25 | F.Cu | 0.25 | 0 | ja |
| D7 | Default | Default | 19.81 | 0.00 | 19.81 | F.Cu | 0.25 | 0 | ja |
| GND | Versorgung | Versorgung | 24.08 | 141.82 | 165.90 | F.Cu+B.Cu | 0.50 | 0 | ja |
| INT | Default | Default | 45.17 | 37.04 | 82.21 | F.Cu+B.Cu | 0.25 | 0 | ja |
| J5_D0 | Default | Default | 0.00 | 10.90 | 10.90 | B.Cu | 0.25 | 0 | ja |
| J5_D1 | Default | Default | 7.03 | 0.00 | 7.03 | F.Cu | 0.25 | 0 | ja |
| J5_D4 | Default | Default | 0.00 | 10.35 | 10.35 | B.Cu | 0.25 | 0 | ja |
| J5_D5 | Default | Default | 8.38 | 0.00 | 8.38 | F.Cu | 0.25 | 0 | ja |
| J5_D6 | Default | Default | 12.25 | 0.00 | 12.25 | F.Cu | 0.25 | 0 | ja |
| J5_D7 | Default | Default | 10.28 | 0.00 | 10.28 | F.Cu | 0.25 | 0 | ja |
| LED | Default | Default | 68.26 | 4.98 | 73.24 | F.Cu+B.Cu | 0.25 | 0 | ja |
| LED_K | Default | Default | 0.00 | 3.90 | 3.90 | B.Cu | 0.25 | 0 | ja |
| MISO | Default | Default | 5.28 | 39.85 | 45.13 | F.Cu+B.Cu | 0.25 | 0 | ja |
| MOSI | Default | Default | 5.28 | 34.07 | 39.35 | F.Cu+B.Cu | 0.25 | 0 | ja |
| Net-(LED1-A) | Default | Default | 0.00 | 14.57 | 14.57 | B.Cu | 0.25 | 0 | ja |
| SCK | Default | Default | 5.28 | 30.66 | 35.94 | F.Cu+B.Cu | 0.25 | 0 | ja |
| TASTER | Default | Default | 76.93 | 5.10 | 82.03 | F.Cu+B.Cu | 0.25 | 0 | ja |
| TASTER_S1 | Default | Default | 10.93 | 10.74 | 21.67 | F.Cu+B.Cu | 0.25 | 0 | ja |
| nCS | Default | Default | 22.18 | 35.02 | 57.20 | F.Cu+B.Cu | 0.25 | 0 | ja |
| unconnected-(J2-CLKO-Pad12) | Default | Default | 0.00 | 0.00 | 0.00 | – | – | 0 | ja |
| unconnected-(J2-INT0-Pad10) | Default | Default | 0.00 | 0.00 | 0.00 | – | – | 0 | ja |
| unconnected-(J2-INT1-Pad9) | Default | Default | 0.00 | 0.00 | 0.00 | – | – | 0 | ja |
| unconnected-(J5-Pin_7-Pad7) | Default | Default | 0.00 | 0.00 | 0.00 | – | – | 0 | ja |
| unconnected-(J5-Pin_8-Pad8) | Default | Default | 0.00 | 0.00 | 0.00 | – | – | 0 | ja |
| **Summe** | | | 382.74 | 478.41 | 861.15 | | | 3 | |

146 Leiterbahnstücke, 3 Durchkontaktierungen. Durchkontaktierungen: Soll Ø 0.90 mm, Bohrung 0.40 mm, Restring ≥ 0.25 mm – alle eingehalten.

- Durchkontaktierung 3V3 bei (17.43 | 55.58): Ø 0.90 mm, Bohrung 0.40 mm, Restring 0.250 mm
- Durchkontaktierung 3V3 bei (30.82 | 48.04): Ø 0.90 mm, Bohrung 0.40 mm, Restring 0.250 mm
- Durchkontaktierung 5V bei (19.55 | 46.18): Ø 0.90 mm, Bohrung 0.40 mm, Restring 0.250 mm

## V0.2: Weg J6 bis CAN-Modul (S8)

Stromweg nach F12: J6-1 (5V_EXT) → D1 → 5V_D1 → JP4 → Netz 5V → VCC des CAN-Moduls, zurück über GND vom Modul nach J6-2. Je Strecke der Weg mit dem kleinsten Widerstand über die Leiterbahnen des Netzes, Pads ohne Länge (auch Lötaugen anderer Bauteile desselben Netzes, sie sind Kupfer). Widerstand der Bahnen mit ρ = 0.0172 Ω mm²/m und 35 µm Kupfer (S8), Durchkontaktierungen mit je 1.1 mΩ (Einschätzung). Der Rückweg zählt nur GND-Leiterbahnen; die GND-Fläche unten liegt parallel und senkt den Widerstand nur (obere Grenze).

| Netz | Strecke | Länge (mm) | kleinste Breite (mm) | Länge je Lage (mm) | Durchkontaktierungen | R (Ω) |
|---|---|---|---|---|---|---|
| 5V_EXT | J6-1 → D1-2 | 6.03 | 0.50 | B.Cu 6.03 | 0 | 0.0059 |
| 5V_D1 | D1-1 → JP4-1 | 7.00 | 0.50 | B.Cu 7.00 | 0 | 0.0069 |
| 5V | JP4-2 → J2-7 | 12.31 | 0.50 | F.Cu 12.31 | 0 | 0.0121 |
| 5V | JP4-2 → J2-1 | 31.31 | 0.50 | F.Cu 31.31 | 0 | 0.0308 |
| GND | J2-8 → J6-2 | 18.14 | 0.50 | B.Cu 18.14 | 0 | 0.0178 |
| GND | J2-2 → J6-2 | 37.14 | 0.50 | B.Cu 18.14, F.Cu 19.00 | 0 | 0.0365 |

Gespeist wird das Modul über J2-7 (Modul-K1-1): der Weg mit dem kleineren Widerstand ab JP4-2. Der Rückweg beginnt an J2-8. Modul-K1 und Modul-K2 sind auf dem Modul verbunden (S3); der jeweils andere Anschluss liegt parallel und senkt den Widerstand nur.

| Größe | Ist | Rechenwert S8 | eingehalten |
|---|---|---|---|
| Länge hin und zurück (Bahnen) | 43.5 mm | 120 mm | ja |
| kleinste Breite auf dem Weg | 0.50 mm | 0,5 mm | ja |
| Durchkontaktierungen auf dem Weg | 0 | – | – |
| Widerstand des Wegs | 0.0427 Ω | ≤ 0.118 Ω | ja |

Spannung am CAN-Modul nach S8 mit dem gerouteten Weg: U_K2 = U_J6 − vF − I · (0.1 Ω + 0.0427 Ω) (JP4 Rechenwert + Weg). vF als obere Grenze, logarithmisch zwischen 0,1 A und 1,0 A (Nr. 33 S. 2).

| Fall | Strom | vF höchstens | U_J6 = 5.05 V | U_J6 = 5.15 V | U_J6 = 5.25 V |
|---|---|---|---|---|---|
| Mittel | 0.13 A | 0.335 V | 4.70 V | 4.80 V | 4.90 V |
| WLAN-Spitze | 0.45 A | 0.405 V | 4.58 V | 4.68 V | 4.78 V |

Mindestspannung an J6 für 4.5 V am Modul: 4.853 V (Mittel), 4.969 V (WLAN-Spitze). Mit dem Rechenwert 0,118 Ω waren es 4,87 V und 5,01 V (S8).

## Kleinster Abstand und kleinste Breite

Gemessen an den Kupferformen der Platine (Pads, Leiterbahnen, Durchkontaktierungen, gefüllte Fläche), 1 µm genau. Abstand nur zwischen verschiedenen Netzen auf derselben Lage.

| Größe | Ist | zwischen / an | Lage | Soll |
|---|---|---|---|---|
| kleinster Abstand Kupfer–Kupfer | 0.250 mm | Pad JP2-1 ↔ Fläche GND_unten | B.Cu | ≥ 0.25 mm |
| kleinste Leiterbahnbreite | 0.250 mm | D4 | B.Cu | ≥ 0.25 mm (Klasse) |
| kleinster Abstand Kupfer–Kante | 0.500 mm | Fläche GND_unten (B.Cu) | – | ≥ 0.50 mm |
| kleinste Stegbreite Fläche GND_unten (Füllparameter) | 0.250 mm | Wärmefallen-Steg 0.500 mm | B.Cu | ≥ 0.25 mm |

## Sperrflächen

Regelbereiche auf F.Cu und B.Cu (keine Leiterbahn, keine Durchkontaktierung, keine Fläche). Gemessen: kleinster Abstand von Kupfer (Leiterbahn, Durchkontaktierung, Fläche, fremdes Pad) zur Kreismitte.

| Name | Mitte | Soll r ≥ | nächstes Kupfer | Abstand zur Mitte | frei |
|---|---|---|---|---|---|
| H1 | (4.00 \| 4.00) | 2.89 | Fläche GND_unten (B.Cu) | 2.890 | ja |
| H2 | (39.11 \| 4.00) | 2.89 | Fläche GND_unten (B.Cu) | 2.890 | ja |
| H3 | (4.00 \| 88.55) | 2.89 | Fläche GND_unten (B.Cu) | 2.890 | ja |
| H4 | (39.11 \| 88.55) | 2.89 | Fläche GND_unten (B.Cu) | 2.890 | ja |
| Modul-H2 | (3.50 \| 51.05) | 3.50 | Fläche GND_unten (B.Cu) | 3.500 | ja |

9 Regelbereiche auf der Platine (5 Kreise, 4 Kantenstreifen à 0.50 mm), alle sperren Leiterbahnen, Durchkontaktierungen und Flächen auf beiden Lagen: ja.

## GND-Fläche

Fläche „GND_unten“ auf B.Cu, Netz GND, Abstand 0.25 mm, kleinste Stegbreite 0.25 mm, Anschluss der Pads: Wärmefalle (Spalt 0.50 mm, Steg 0.50 mm), Inseln entfernen: immer. 11 GND-Pads auf B.Cu.

| Teilfläche | Fläche | berührte GND-Elemente | davon Pads |
|---|---|---|---|
| 1 | 3079.0 mm² | 34 | Pad J1-13, Pad J2-2, Pad J2-8, Pad J3-1, Pad J3-2, Pad J4-1, Pad J5-9, Pad J6-2, Pad S1-2, Pad TP1-1 |

## Bestückungsdruck

202 Elemente auf dem Bestückungsdruck gegen 154 Pads geprüft. Bestückungsdruck auf einem Pad: 0. Kleinster Abstand Bestückungsdruck–Pad: 0.154 mm („Segment“ (LED1) ↔ Pad LED1-1); Soll ≥ 0.15 mm (Anforderungen, Fertigung: „Bestückungsdruck zu Pad“, von JLCPCB übernommen). Der DRC von KiCad meldet Abstände darunter nicht.

## Platzierung gegenüber dem freigegebenen Stand

Vergleich mit `git show 5e82e44:knoten/CAN_Lernpruefstand.kicad_pcb` (Platzierung freigegeben, Stufe 3): jeder Footprint vollständig (Lage, Drehung, Pads, Netze, Bestückungsdruck, UUIDs) und jedes Grafik-/Textelement der Platine (`gr_*`: Umriss, Bestückungsdruck, 50-mm-Linie).

| Vergleich | freigegeben | jetzt | gleich |
|---|---|---|---|
| Footprints | 25 | 25 | ja |
| Grafik- und Textelemente | 73 | 73 | ja |
| LED1: Linien/Bögen auf F.SilkS | 6 | 6 (0 gekürzt, = Bibliothekskopie: ja) | ja (gekürzt, Entscheidung Nutzer) |

Ausgenommen vom Footprint-Vergleich sind nur die Linien und Bögen im Bestückungsdruck von LED1: Sie sind an den Enden gekürzt, damit sie mindestens 0.15 mm von den Pads bleiben (Nutzer, 14.11.2026). Sie müssen der Bibliothekskopie entsprechen; dass diese nur Teilstücke der KiCad-Originale enthält und Pads, Bohrungen und Hof gleich sind, belegt `reports/LIBPRUEFUNG.md`.

Verglichen wird mit dem freigegebenen Stand, nachdem pcbnew 10.0.8 ihn geladen und gespeichert hat. Ohne diesen Schritt unterscheiden sich 25 Footprints nur darin, dass pcbnew die Standard-Strichstärke ausgeblendeter Felder als „(thickness 0.15)“ ausschreibt; ein bloßes Laden/Speichern des freigegebenen Stands erzeugt genau diese Zeilen.

Neu gegenüber Stufe 3: 9 Regelbereiche (Sperrflächen), 146 Leiterbahnstücke, 3 Durchkontaktierungen, 1 Kupferfläche; Kommentar im Schriftfeld.

## Festlegungen

- Routing mit Freerouting per Skript, Handrouting in KiCad als Rückfallebene; durchgehende GND-Fläche auf der Unterseite (Nutzer, 14.11.2026).
- Netzklassen Default 0,25/0,25 mm, Versorgung (5V, 3V3, GND; seit V0.2 auch 5V_EXT und 5V_D1, F12) 0,5/0,25 mm; Durchkontaktierung 0,9 mm, Bohrung 0,4 mm, Restring 0,25 mm; unbeschichtetes Loch zu Kupfer 0,3 mm; Kupfer zur Kante 0,5 mm; keine Regel gelockert (Nutzer, 14.11.2026).
- Freerouting routet alle Netze als Leiterbahnen, auch GND; danach GND-Fläche unten mit Wärmefallen, ohne Inseln (Nutzer, 14.11.2026).
- Specctra-Austausch über pcbnew (ExportSpecctraDSN/ImportSpecctraSES), weil kicad-cli 10.0.8 ihn nicht kann (Nutzer, 14.11.2026).

## Annahmen

1. Freiraum an Modul-H2 3,50 mm (Radius der Unterlegscheibe Ø 7 mm, die auf der Trägerplatine liegt; Anforderungen, „Platz für die Hülse“). Der Platzierungsbericht nennt nur den Freiraum an H1–H4 (2,89 mm); 3,50 mm ist der größere der beiden Werte aus dem Anforderungsdokument (Hülsenecke 2,89 mm, Scheibe 3,50 mm).
2. Freiraum an H1–H4 2,89 mm (Hülsenecke 5,0/√3 = 2,887 mm, aufgerundet) wie im Platzierungsbericht; die Schraube DIN 84 (Kopf Ø 5,5 mm, Annahme aus Stufe 3) liegt darunter.
3. Kupfer zur Kante: Specctra kennt keinen Kantenabstand. Damit Freerouting ihn einhält, liegt entlang jeder Kante ein Sperrstreifen in der Breite 0,5 mm (Regelbereich, beide Lagen). Freerouting hält zusätzlich seinen Abstand 0,25 mm zum Streifen ein; die GND-Fläche hält den Kantenabstand über die Regel der Platine ein.
4. Wärmefallen der GND-Fläche: Spalt 0,5 mm, Steg 0,5 mm (KiCad-Standard für den Spalt, Steg = Versorgungsbreite); Abstand der Fläche 0,25 mm, kleinste Stegbreite 0,25 mm (= Regeln aus Teil B).
5. Freerouting-Einstellungen ohne Einfluss auf Platinenregeln: automatic_neckdown aus (sonst 75 % der Klassenbreite, Lauf 1), je Stufe ein Thread, höchstens 100 Durchgänge, Optimierer bis 0,5 % Verbesserung, Nutzungsdaten aus (-da), eigenes Einstellungsverzeichnis statt ~/Library/Application Support/freerouting.
6. V0.2 (Lauf 5): --router.scoring.via_costs=30 statt der Vorgabe 50. Das sind Suchkosten des Routers für eine Durchkontaktierung, keine Platinenregel; Maße und Regeln der Durchkontaktierungen sind unverändert (DSN_PRUEFUNG.md, dieser Bericht). Mit 50 blieb in Lauf 3 MOSI J1-11 → J4-3 unverlegt, weil Freerouting 2.5.0 nach 10 Durchgängen ohne Verbesserung um 0,5 Punkte fest abbricht. Vollständig geroutet haben in den Versuchen nur via_costs 20 (9 Durchkontaktierungen, Lauf 4, ersetzt) und 28 bis 31 (je 3); 30 liegt in der Mitte dieses Bereichs und hält „so wenige Durchkontaktierungen wie möglich“ (Anforderungen, Fertigung) am besten ein. Alle Werte im Kommentar von run_freerouting.sh.
7. Ab Werk führt Freerouting GND und VCC als Lagennetze mit verbilligten Durchkontaktierungen. Die Option dafür heißt in 2.5.0 router.scoring.plane_via_costs; die in Lauf 2 (V0.1) benutzte Schreibweise router.plane_via_costs hat Freerouting ignoriert. Lauf 4 setzt sie nicht.
8. Ausdruck Unterseite: Ansicht von oben durch die Platine (nicht gespiegelt), damit sie deckungsgleich zur Oberseite liegt; Bestückungsdruck der Oberseite zur Orientierung auf allen drei Seiten.
9. Platzierung, Bestückungsdruck und Regelwerte aus Stufe 3 unverändert; deren Annahmen gelten weiter (reports/PLATZIERUNG.md).
10. V0.2, Weg J6 bis CAN-Modul: Widerstand nur der Leiterbahnen, R = ρ·L/(b·d) mit ρ = 0,0172 Ω mm²/m und d = 35 µm wie in S8; Pads gelten als Knoten ohne Länge. Durchkontaktierungen auf dem Weg sind mit je etwa 1,1 mΩ eingerechnet (Einschätzung, Wand 20 µm angenommen). Der Rückweg zählt nur die GND-Leiterbahnen: Die GND-Fläche liegt parallel dazu und senkt den Widerstand nur, der Wert ist also eine obere Grenze. Übergänge in J6, J2 und D1 sind wie in S8 nicht eingerechnet, JP4 mit dem Rechenwert 0,1 Ω.

## Offen

- Passprobe: fertige Platine 1:1 ausdrucken, Linie nachmessen, XIAO und Modul auflegen (Abnahme). Aus den Dateien nicht ersetzbar.
- Ein neuer Freerouting-Lauf kann anders ausfallen; Bezugsstand ist die abgelegte SES-Datei.
- Punkte unter „Am realen Bauteil zu prüfen“ im Anforderungsdokument; Unterlegscheibe M3 1,0 mm ohne Bezugsquelle.
- Keine Fertigungsdaten (Gerber, Bohrdaten) erzeugt; keine Fertigungsfreigabe.

## Unterlagen

Alle Pfade relativ zum Projektwurzelverzeichnis.

| Datei | Inhalt |
|---|---|
| `knoten/reports/ROUTING.md` | dieser Bericht |
| `knoten/reports/CAN_Lernpruefstand_Routing_1zu1.pdf` | Ausdruck 1:1, 3 Seiten: Oberseite, Unterseite, beide Lagen übereinander, jeweils mit Bestückungsdruck; mit „Tatsächliche Größe“ drucken |
| `knoten/reports/drc_routing.txt`, `drc_routing.json` | DRC der gerouteten Platine |
| `knoten/reports/DSN_PRUEFUNG.md` | Regeln in der DSN gegen die Sollwerte |
| `knoten/reports/DSN_BEZUG.md` | DSN der aktuellen Platzierung gegen die Eingabe des Bezugslaufs |
| `knoten/reports/freerouting/CAN_Lernpruefstand.dsn` | DSN des letzten Freerouting-Laufs (= Eingabe von lauf_5); geprüft in `DSN_PRUEFUNG.md` |
| `knoten/reports/freerouting/CAN_Lernpruefstand.ses` | SES-Bezugsstand |
| `knoten/reports/freerouting/lauf_<n>/` | je Lauf: DSN, SES, Protokoll, Aufruf (`LAUF.md`), Import und DRC an der Kopie |
| `knoten/reports/PLATZIERUNG.md` | Platzierung (Stufe 3) |
