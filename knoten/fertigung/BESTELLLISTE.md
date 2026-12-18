# Bestellliste Bauteile – Knotenplatine CAN-Lernprüfstand

Erzeugt von `knoten/scripts/gen_bestellunterlagen.py` aus `knoten/scripts/soll/bestellpositionen.csv` (von Hand aus dem Anforderungsdokument, Abschnitt „Bauteilliste“, abgeschrieben). Abgleich mit der Netzliste und den Footprints: siehe unten. Nicht in der Liste: XIAO ESP32-S3, CAN-Modul DEBO CAN MCP2518, die Leiterplatte (JLCPCB, `BESTELLBLATT_JLCPCB.md`) und die Teile außerhalb der Platine (Flachbandkabel, Stecker X15, U14; `doku/liste.md`).

Verfügbarkeit: „ab Lager“ heißt, die Reichelt-Seite zeigte es am angegebenen Tag (Anforderungsdokument, „Bezug“). **Nicht geprüft** sind die Artikelnummern aus der Stückliste der früheren Rev. B (Stand 14.09.2026). **Nicht sicher geprüft**: TP1, die Lieferbarkeit bei DigiKey kam über einen Abruf-Agenten und ist nicht wörtlich gegengelesen. Seit V0.2 **nicht geprüft**: R3–R8, D1 und die Kurzschlussbrücken (Anforderungen, „Bezug“). „Vorhanden beim Nutzer“: J5 und die Stiftleisten für JP2–JP4 (`doku/liste.md`). Vor der Bestellung im Shop nachsehen.

Artikel-ID bei Reichelt: die Zahl am Ende der Produkt-URL. Bei LED1, R1, R2, S1 und den Schrauben stammt sie aus der Rev.-B-Stückliste, bei J1–J4, J6 und den Hülsen aus der Produkt-URL vom 14.11.2026; bei R3–R8, D1 und JP2–JP4 ist sie nicht belegt.

## Ein Knoten

CSV: `knoten/fertigung/bestellliste_1_knoten.csv` (Semikolon, UTF-8).

| Pos | Bezeichner | Bauteil | Hersteller/Typ | Pflicht | optional | Lieferant | Bestellnummer | Artikel-ID | Verfügbarkeit |
|---|---|---|---|---|---|---|---|---|---|
| 1 | J1 | Buchsenleiste 1×7, RM 2,54 mm, Höhe 8,50 mm (Aufnahme XIAO) | Binder MPE 094-1-007 | 2 | – | Reichelt | MPE 094-1-007 | 119916 | ab Lager (geprüft 2026-11-14) |
| 2 | J2 | Buchsenleiste 1×6, RM 2,54 mm, Höhe 8,50 mm (Aufnahme CAN-Modul) | Binder MPE 094-1-006 | 2 | – | Reichelt | MPE 094-1-006 | 119915 | ab Lager (geprüft 2026-11-14) |
| 3 | J5 | Wannenstecker 2×5, RM 2,54 mm, gerade (Erweiterung, Flachbandkabel) | Typ des vorhandenen Steckers unbekannt, Maße nach CNC Tech 3020-10-0100-00 | 1 | – | vorhanden beim Nutzer | – | – | vorhanden beim Nutzer |
| 4 | J4 | Stiftleiste 1×6, RM 2,54 mm (Messleiste) | Binder MPE 087-1-006 | 1 | – | Reichelt | MPE 087-1-006 | 119883 | ab Lager (geprüft 2026-11-14) |
| 5 | J3, J6 | Leiterplattenklemme 2-polig, RM 5,08 mm | Phoenix Contact MKDS 1,5/ 2-5,08 (1715721) | 2 | – | Reichelt | MKDS 1,5 2 5,08 | 440491 | ab Lager (geprüft 2026-11-14) |
| 6 | TP1 | Messöse für das Oszilloskop, schwarz | Keystone 5011 | 1 | – | DigiKey | 36-5011-ND | – | **nicht sicher geprüft** |
| 7 | LED1 | LED rot, 3 mm | Kingbright L-7104SURDK | 1 | – | Reichelt | KBT L-7104SURDK | 391941 | **nicht geprüft** |
| 8 | R1 | Metallschichtwiderstand 3,9 kΩ, Bauform 0207 (LED-Vorwiderstand) | Yageo MF0207FTE52-3K9 | 1 | – | Reichelt | METALL 3,90K | 11706 | **nicht geprüft** |
| 9 | R2 | Metallschichtwiderstand 10 kΩ, Bauform 0207 (Pull-up S1) | Yageo MF0207FTE52-10K | 1 | – | Reichelt | METALL 10,0K | 11449 | **nicht geprüft** |
| 10 | R3–R8 | Metallschichtwiderstand 330 Ω, Bauform 0207 (Schutz in den Signalleitungen von J5) | Yageo MF0207FTE52-330R | 6 | – | Reichelt | METALL 330 | – | **nicht geprüft** |
| 11 | S1 | Taster 6 × 6 mm, Schließer | Omron B3F-1002 | 1 | – | Reichelt | OMR B3F-1002 | 258312 | **nicht geprüft** |
| 12 | D1 | Schottky-Diode 20 V, 1 A, DO-41 (Einspeisung J6) | onsemi 1N5817 (oder Vishay) | 1 | – | Reichelt | 1N 5817 | – | **nicht geprüft** |
| 13 | JP2–JP4 | Stiftleiste 1×2, RM 2,54 mm (Steckbrücken LED1, S1, Einspeisung J6) | Binder MPE 087-1-002 | 3 | – | Reichelt | MPE 087-1-002 | – | vorhanden beim Nutzer |
| 14 | JP2–JP4 | Kurzschlussbrücke RM 2,54 mm (Jumper für JP2 bis JP4) | MPE 149 | 3 | – | Reichelt | – | – | **nicht geprüft** |
| 15 | H1–H4, Modul-H2 (optional) | Distanzhülse Metall, Sechskant M3 × 10 mm, Innengewinde | Reichelt DI 10MM (Alutronic DI 650/10J) | 4 | 1 | Reichelt | DI 10MM | 7119 | ab Lager (geprüft 2026-11-14) |
| 16 | H1–H4, Modul-H2 (optional) | Schraube M3 × 6 mm | SP M3X6 (DIN 84, Annahme) | 4 | 2 | Reichelt | SP M3X6 | 299048 | **nicht geprüft** |
| 17 | Modul-H2 (optional) | Unterlegscheibe M3, 1,0 mm dick, Außendurchmesser höchstens 7 mm | – | – | 1 | offen | – | – | **Bezug offen** |

## Vier Knoten (BMS, Sensor, Aktor, Dashboard; Festlegung A5)

CSV: `knoten/fertigung/bestellliste_4_knoten.csv` (Semikolon, UTF-8).

| Pos | Bezeichner | Bauteil | Hersteller/Typ | Pflicht | optional | Lieferant | Bestellnummer | Artikel-ID | Verfügbarkeit |
|---|---|---|---|---|---|---|---|---|---|
| 1 | J1 | Buchsenleiste 1×7, RM 2,54 mm, Höhe 8,50 mm (Aufnahme XIAO) | Binder MPE 094-1-007 | 8 | – | Reichelt | MPE 094-1-007 | 119916 | ab Lager (geprüft 2026-11-14) |
| 2 | J2 | Buchsenleiste 1×6, RM 2,54 mm, Höhe 8,50 mm (Aufnahme CAN-Modul) | Binder MPE 094-1-006 | 8 | – | Reichelt | MPE 094-1-006 | 119915 | ab Lager (geprüft 2026-11-14) |
| 3 | J5 | Wannenstecker 2×5, RM 2,54 mm, gerade (Erweiterung, Flachbandkabel) | Typ des vorhandenen Steckers unbekannt, Maße nach CNC Tech 3020-10-0100-00 | 4 | – | vorhanden beim Nutzer | – | – | vorhanden beim Nutzer |
| 4 | J4 | Stiftleiste 1×6, RM 2,54 mm (Messleiste) | Binder MPE 087-1-006 | 4 | – | Reichelt | MPE 087-1-006 | 119883 | ab Lager (geprüft 2026-11-14) |
| 5 | J3, J6 | Leiterplattenklemme 2-polig, RM 5,08 mm | Phoenix Contact MKDS 1,5/ 2-5,08 (1715721) | 8 | – | Reichelt | MKDS 1,5 2 5,08 | 440491 | ab Lager (geprüft 2026-11-14) |
| 6 | TP1 | Messöse für das Oszilloskop, schwarz | Keystone 5011 | 4 | – | DigiKey | 36-5011-ND | – | **nicht sicher geprüft** |
| 7 | LED1 | LED rot, 3 mm | Kingbright L-7104SURDK | 4 | – | Reichelt | KBT L-7104SURDK | 391941 | **nicht geprüft** |
| 8 | R1 | Metallschichtwiderstand 3,9 kΩ, Bauform 0207 (LED-Vorwiderstand) | Yageo MF0207FTE52-3K9 | 4 | – | Reichelt | METALL 3,90K | 11706 | **nicht geprüft** |
| 9 | R2 | Metallschichtwiderstand 10 kΩ, Bauform 0207 (Pull-up S1) | Yageo MF0207FTE52-10K | 4 | – | Reichelt | METALL 10,0K | 11449 | **nicht geprüft** |
| 10 | R3–R8 | Metallschichtwiderstand 330 Ω, Bauform 0207 (Schutz in den Signalleitungen von J5) | Yageo MF0207FTE52-330R | 24 | – | Reichelt | METALL 330 | – | **nicht geprüft** |
| 11 | S1 | Taster 6 × 6 mm, Schließer | Omron B3F-1002 | 4 | – | Reichelt | OMR B3F-1002 | 258312 | **nicht geprüft** |
| 12 | D1 | Schottky-Diode 20 V, 1 A, DO-41 (Einspeisung J6) | onsemi 1N5817 (oder Vishay) | 4 | – | Reichelt | 1N 5817 | – | **nicht geprüft** |
| 13 | JP2–JP4 | Stiftleiste 1×2, RM 2,54 mm (Steckbrücken LED1, S1, Einspeisung J6) | Binder MPE 087-1-002 | 12 | – | Reichelt | MPE 087-1-002 | – | vorhanden beim Nutzer |
| 14 | JP2–JP4 | Kurzschlussbrücke RM 2,54 mm (Jumper für JP2 bis JP4) | MPE 149 | 12 | – | Reichelt | – | – | **nicht geprüft** |
| 15 | H1–H4, Modul-H2 (optional) | Distanzhülse Metall, Sechskant M3 × 10 mm, Innengewinde | Reichelt DI 10MM (Alutronic DI 650/10J) | 16 | 4 | Reichelt | DI 10MM | 7119 | ab Lager (geprüft 2026-11-14) |
| 16 | H1–H4, Modul-H2 (optional) | Schraube M3 × 6 mm | SP M3X6 (DIN 84, Annahme) | 16 | 8 | Reichelt | SP M3X6 | 299048 | **nicht geprüft** |
| 17 | Modul-H2 (optional) | Unterlegscheibe M3, 1,0 mm dick, Außendurchmesser höchstens 7 mm | – | – | 4 | offen | – | – | **Bezug offen** |

## Hinweise

- Die Buchsenleiste MPE 094-1-006 kommt zweimal je Knoten vor, beide in J2 (CAN-Modul). Seit V0.2 ist J5 ein Wannenstecker 2 × 5 (vorhanden beim Nutzer, Typ unbekannt, Passprobe offen).
- J3 und J6 sind dieselbe Klemme Phoenix MKDS 1,5/2-5,08 (F12): zwei je Knoten.
- R3–R8 (330 Ω): Das Sortiment des Nutzers hat 20 Stück, vier Knoten brauchen 24 (`doku/liste.md`).
- Die Stiftleisten für JP2–JP4 sind vorhanden, die Kurzschlussbrücken werden gekauft (`doku/liste.md`).
- **Die Abstandshülse sitzt nur an Modul-H2**, mit Unterlegscheibe 1,0 mm (Gesamthöhe 11,0 mm). An Modul-H1 ist kein Platz (Anforderungen, „Platz für die Hülse“). Hülse, Scheibe und zwei Schrauben sind optional.
- Unterlegscheibe M3 × 1,0 mm: Bezug offen. Ihre Dicke hängt an der Höhe der Modul-Stiftleiste, die am realen Modul gemessen wird (Annahme 2,50 mm).
- Schraube SP M3X6: DIN 84 mit Kopf Ø 5,5 mm ist Annahme (Rev.-B-Stückliste ohne Datenblatt).
- Keine Mengenreserve eingerechnet.

## Einzelpositionen

| Pos | Bezeichner | Wert (Netzliste) | Menge je Knoten | Art | Beleg | Bemerkung |
|---|---|---|---|---|---|---|
| 1 | J1 | 2x MPE 094-1-007 | 2 | Pflicht | Nr. 18 | zwei Leisten bilden J1 |
| 2 | J2 | 2x MPE 094-1-006 | 2 | Pflicht | Nr. 18 | zwei Leisten bilden J2 |
| 3 | J5 | Wannenstecker 2x5 | 1 | Pflicht | Nr. 34 | vier Stück vorhanden (doku/liste.md) – Typ unbekannt, Passprobe J5 offen (Anforderungen, Am realen Bauteil zu prüfen) |
| 4 | J4 | MPE 087-1-006 | 1 | Pflicht | Nr. 19 |  |
| 5 | J3 | MKDS 1,5/2-5,08 | 1 | Pflicht | Nr. 28 |  |
| 6 | J6 | MKDS 1,5/2-5,08 | 1 | Pflicht | Nr. 28 | wie J3 (F12) – am 14.11.2026 für J3 ab Lager, für J6 nicht neu geprüft |
| 7 | TP1 | Keystone 5011 | 1 | Pflicht | Nr. 29 | laut Abruf vom 14.11.2026 lieferbar, über Abruf-Agent, nicht wörtlich gegengelesen, Farnell nicht erreichbar |
| 8 | LED1 | L-7104SURDK rot | 1 | Pflicht | Nr. 22 | Artikelnummer aus der Stückliste der früheren Rev. B (14.09.2026) |
| 9 | R1 | 3k9 | 1 | Pflicht | Nr. 21 | Artikelnummer aus der Stückliste der früheren Rev. B |
| 10 | R2 | 10k | 1 | Pflicht | Nr. 21 | Artikelnummer aus der Stückliste der früheren Rev. B |
| 11 | R3–R8 | 330 | 6 | Pflicht | Nr. 21 | Sortiment des Nutzers 20 Stück, vier Knoten brauchen 24 (doku/liste.md) – Artikel-ID nicht belegt |
| 12 | S1 | B3F-1002 | 1 | Pflicht | Nr. 10 | Artikelnummer aus der Stückliste der früheren Rev. B |
| 13 | D1 | 1N5817 | 1 | Pflicht | Nr. 33 | gepolt: Kathode (Ring) in Pad 1 mit „K“, links zu JP4 – Artikel-ID nicht belegt |
| 14 | JP2–JP4 | MPE 087-1-002 | 3 | Pflicht | Nr. 19 | zwölf Stück vorhanden (Angabe Nutzer, 17.11.2026, doku/liste.md) |
| 15 | JP2–JP4 | – | 3 | Pflicht | Nr. 35 | nicht gelötet – Bestellnummer nicht belegt, Suchbegriff „Kurzschlussbrücke 2,54“ (doku/liste.md) – USB-Kabel nur bei gezogener JP4 (F13) |
| 16 | H1–H4 | M3 | 4 | Pflicht | Nr. 24 | Füße an H1–H4, nach dem Löten montieren |
| 17 | H1–H4 | M3 | 4 | Pflicht | – | Artikelnummer aus der Stückliste der früheren Rev. B, DIN 84 nicht bestätigt, von oben in den Fuß |
| 18 | Modul-H2 | – | 1 | optional | Nr. 24 | mit Scheibe 1,0 mm Gesamthöhe 11,0 mm (Festlegung F8), an Modul-H1 kein Platz |
| 19 | Modul-H2 | – | 1 | optional | – | bei Reichelt am 14.11.2026 keine M3-Scheibe mit belegter Dicke 1,0 mm, Dicke hängt an der Höhe der Modul-Stiftleiste (am realen Modul messen) |
| 20 | Modul-H2 | – | 2 | optional | – | Artikelnummer aus der Stückliste der früheren Rev. B, je eine von oben und von unten in die Hülse |

## Abgleich

Jedes Bauteil der Netzliste hat eine Bestellposition, Werte gleich, Kontaktzahl der Leisten = Pads des Footprints: ja

