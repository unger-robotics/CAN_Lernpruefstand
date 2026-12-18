# Bestückung – Knotenplatine CAN-Lernprüfstand

Erzeugt von `knoten/scripts/gen_bestellunterlagen.py`. Bestückungsplan 1:1: `knoten/fertigung/CAN_Lernpruefstand_Bestueckungsplan_1zu1.pdf` (mit „Tatsächliche Größe“ drucken).

## Lötreihenfolge von flach nach hoch

Höhe = Höhe des Bauteils über der Platinenoberseite laut Datenblatt. Reihenfolge nach dieser Höhe; so liegt die Platine beim Löten von unten jeweils auf den zuletzt gesteckten, höheren Bauteilen auf.

| Schritt | Bezeichner | Bauteil | Höhe | Beleg |
|---|---|---|---|---|
| 1 | R1, R2, R3–R8 | 3,9 kΩ (Metallschichtwiderstand 3,9 kΩ, Bauform 0207 (LED-Vorwiderstand)); 10 kΩ (Metallschichtwiderstand 10 kΩ, Bauform 0207 (Pull-up S1)); 330 Ω (Metallschichtwiderstand 330 Ω, Bauform 0207 (Schutz in den Signalleitungen von J5)) | 2,40 mm | Nr. 21: Durchmesser 2,4 mm, liegend |
| 2 | D1 | 1N5817 (Schottky-Diode 20 V, 1 A, DO-41 (Einspeisung J6)) | 2,70 mm | Nr. 33 S. 7: Durchmesser höchstens 2,70 mm, liegend |
| 3 | S1 | B3F-1002 (Taster 6 × 6 mm, Schließer) | 4,30 mm | Nr. 10 S. 4: 4,3 ± 0,2 mm |
| 4 | LED1 | L-7104SURDK rot (LED rot, 3 mm) | 5,40 mm | Nr. 22: 5,4 ± 0,5 mm mit Kragen |
| 5 | J4, JP2–JP4 | MPE 087-1-006 (Stiftleiste 1×6, RM 2,54 mm (Messleiste)); MPE 087-1-002 (Stiftleiste 1×2, RM 2,54 mm (Steckbrücken LED1, S1, Einspeisung J6)) | 7,70 mm | Nr. 19: Isolierkörper L 2,50 mm + Stift darüber B ≥ 5,20 mm (Ausführung bei Reichelt nicht belegt, kürzeste angesetzt) |
| 6 | J1, J2 | 2× MPE 094-1-007 (Buchsenleiste 1×7, RM 2,54 mm, Höhe 8,50 mm (Aufnahme XIAO)); 2× MPE 094-1-006 (Buchsenleiste 1×6, RM 2,54 mm, Höhe 8,50 mm (Aufnahme CAN-Modul)) | 8,50 mm | Nr. 18: Isolierkörper 8,50 mm |
| 7 | J5 | Wannenstecker 2×5 (Wannenstecker 2×5, RM 2,54 mm, gerade (Erweiterung, Flachbandkabel)) | 9,00 mm | Nr. 34: Höhe 9,0 mm (Körper 8,90 mm) |
| 8 | TP1 | Keystone 5011 (Messöse für das Oszilloskop, schwarz) | 11,3 mm | Nr. 29: Höhe .445 [11.3] |
| 9 | J3, J6 | MKDS 1,5/2-5,08 (Leiterplattenklemme 2-polig, RM 5,08 mm (GND)); MKDS 1,5/2-5,08 (Leiterplattenklemme 2-polig, RM 5,08 mm (Einspeisung 5 V)) | 13,8 mm | Nr. 28 S. 6: Bauhöhe 13,8 mm |

## Hinweise

- **LED1 Polung:** Kathode (K) an die Abflachung des Gehäuses (Nr. 22, „Cathode“) und in das eckige Pad 1, das im Bestückungsdruck mit „K“ markiert ist; dieses Pad liegt an D0. Anode (A) in das runde Pad 2 an R1.
- R1 = 3,9 kΩ (LED-Vorwiderstand), R2 = 10 kΩ (Pull-up für S1). Widerstände sind nicht gepolt.
- **D1 Polung:** Kathode (Ring am Gehäuse, Nr. 33) in das eckige Pad 1, im Bestückungsdruck mit Ring und „K“ markiert, links zu JP4. Anode in Pad 2 rechts, nahe J6-1.
- **J5:** Pin 1 am Dreieck, Nase (Kodierschlitz) auf der Seite der ungeraden Pins zur Oberkante, wie im Bestückungsdruck.
- R3–R8 = 330 Ω. J4 und JP2–JP4 sind Stiftleisten, J1 und J2 Buchsenleisten. Vorschlag: Buchsenleisten von J1 und J2 mit eingestecktem XIAO bzw. CAN-Modul ausrichten und zuerst nur je einen Kontakt heften; dann ohne Modul fertig löten.
- J3 und J6 mit der Leitereinführung zur Platinenkante (Bestückungsdruck). J6: „+“ an Pin 1 (5V_EXT), GND an Pin 2.
- JP2–JP4: Kurzschlussbrücken stecken. USB-Kabel nur bei gezogener JP4 (F13).
- Füße H1–H4 (DI 10MM, Schraube M3 × 6 von oben) nach dem Löten montieren.
- Optional: Abstandshülse nur an Modul-H2, Unterlegscheibe 1,0 mm zwischen Hülse und Trägerplatine.
- Vor dem Einstecken von XIAO und CAN-Modul: Abnahme „Nach dem Löten“ (Durchgang, keine Kurzschlüsse 5V/3V3/GND, Polung LED1 und D1), siehe `knoten/reports/ABNAHME.md`. Modul-JP1 (Abschluss 120 Ω) nur an den beiden Enden der Busleitung vor dem Einstecken schließen (Anforderungen, Ergänzung zu A3).

