---
titel: CAN-Lernprüfstand – Anleitung Bestellung, Bauteile, Wareneingang
typ: anleitung
tags: [can-lernpruefstand, knotenplatine, jlcpcb, bestellung, bestueckung]
verwandt: [Anforderungen, liste, todo-liste]
status: aktuell
datum: 2026-11-21
---

# CAN-Lernprüfstand – Anleitung Bestellung, Bauteile, Wareneingang

Diese Anleitung führt von der freigegebenen Fertigungsdatei zur bestückten Knotenplatine V0.2: Leiterplatten bei JLCPCB bestellen, Bauteile bestellen, Wareneingang, Bestücken und Prüfen. Sie ersetzt `doku/Fertigung-Bestellung.md` (Stand V0.1, am 21.11.2026 entfernt, im Git-Verlauf bis `06d5661`).

**Fertigungsfreigabe vom Nutzer am 21.11.2026** (`knoten/reports/ABNAHME.md`): Passprobe 1:1 der Platine, Urteil zum Bestückungsdruck, Passprobe J5 und Sichtprüfung der Gerber-Daten bestanden. Bestellt wird von Hand. Claude Code lädt nichts hoch und bestellt nichts.

> [!warning] Nur diese Datei bestellen
>
> `knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip`, 60 556 Byte, SHA-256 `4109d8400688d6d797f4812a5bcfb0bbbf4873059c285854f10fb4e3cdd4a910`. Ein neuer Export ergibt eine andere Prüfsumme, auch bei gleichem Inhalt, weil Gerber und Bohrdaten das Erstellungsdatum tragen. Dann nicht bestellen, sondern nachfragen.

## Unterlagen

Alle in `knoten/fertigung/`, erzeugt von `knoten/scripts/gen_bestellunterlagen.py`:

| Datei                                          | Zweck                                                  |
|------------------------------------------------|--------------------------------------------------------|
| `CAN_Lernpruefstand_JLCPCB.zip`                | Fertigungsdaten zum Hochladen                          |
| `BESTELLBLATT_JLCPCB.md`                       | Festlegungen und Kontrollwerte für das Bestellformular |
| `BESTELLLISTE.md`, `bestellliste_4_knoten.csv` | Bauteile der vier Knotenplatinen mit Bestellnummern    |
| `BESTUECKUNG.md`                               | Lötreihenfolge und Polung                              |
| `CAN_Lernpruefstand_Bestueckungsplan_1zu1.pdf` | Bestückungsplan 1:1                                    |
| `CAN_Lernpruefstand_Schaltplan.pdf`            | Schaltplan V0.2                                        |

Zum Vergleich der Vorschau: `knoten/reports/Fertigung_Gerber_rueckgelesen.pdf`.

## 1. Leiterplatten bei JLCPCB bestellen

### 1.1 Datei prüfen und hochladen

1. Im Projektordner die Prüfsumme bilden und mit dem Wert oben vergleichen:

   ```bash
   shasum -a 256 knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip
   ```

2. Auf jlcpcb.com das Angebot für Leiterplatten öffnen und die ZIP als Gerber-Datei hochladen. Nicht entpacken.

### 1.2 Erkennung prüfen

JLCPCB liest Lagenzahl und Maße aus der Datei. Weicht ein Wert ab, nicht bestellen.

| Angabe | Soll                |
|--------|---------------------|
| Lagen  | 2                   |
| Maße   | 43,11 mm × 92,55 mm |

### 1.3 Vorschau vergleichen

Die Vorschau von Ober- und Unterseite mit `knoten/reports/Fertigung_Gerber_rueckgelesen.pdf` vergleichen:

- Umriss rechteckig, 43,11 mm × 92,55 mm.
- Bohrungen: 80 durchkontaktiert, 6 ohne Kupfer mit 3,2 mm (H1 bis H4 in den Ecken, Modul-H1 und Modul-H2).
- Bestückungsdruck nur oben, Unterseite ohne Druck.
- Unten die GND-Fläche.

Weicht etwas ab, nicht bestellen.

### 1.4 Optionen: festgelegt

Diese Werte stehen fest (Bestellblatt, Abschnitt „Festgelegt“, und Anforderungsdokument, Abschnitt „Fertigung“). Die Feldnamen sind die des deutschen Formulars von JLCPCB am 21.11.2026 (`doku/bestellung/knoten_v0.2/jlcpcb_bestellung.png`), in Klammern der englische Name.

| Option                                         | Feld im Formular                                               | Wert                                  | Herkunft                                 |
|------------------------------------------------|----------------------------------------------------------------|---------------------------------------|------------------------------------------|
| Basismaterial                                  | Basismaterial (Base Material)                                  | FR-4                                  | Festlegung (Nutzer, 14.11.2026)          |
| Lagen                                          | Lagen (Layers)                                                 | 2                                     | Festlegung A4                            |
| Stückzahl                                      | PCB-Menge (PCB Qty)                                            | 5                                     | Festlegung (Nutzer, 21.11.2026)          |
| Entwürfe in der Datei                          | Unterschiedliches Design (Different Design)                    | 1                                     | aus den Daten                            |
| Lieferform                                     | Lieferungsformat (Delivery Format)                             | Einzelne Leiterplatte                 | aus den Daten                            |
| Dicke                                          | PCB-Dicke (PCB Thickness)                                      | 1,6 mm                                | Festlegung (Nutzer, 14.11.2026)          |
| Kupfer außen                                   | Äußeres Kupfergewicht (Outer Copper Weight)                    | 1 oz                                  | Festlegung (Nutzer, 14.11.2026)          |
| Durchkontaktierungen                           | Via-Abdeckung (Via Covering)                                   | Mit Zelt                              | aus den Daten: 3 Vias ohne Maskenöffnung |
| Markierung                                     | Bestellnummer entfernen (Mark on PCB)                          | Markierung entfernen (Voreinstellung) | Festlegung, kein Platzhalter             |
| Bestückung, Schablone                          | Leiterplattenmontage, Schablone (PCB Assembly, SMT-Stencil)    | aus                                   | Festlegung: gelötet wird von Hand        |
| Goldkontakte, Halblöcher, Kantenmetallisierung | Goldene Finger, Kastellierte Löcher, Edge Plating              | Nein / Nein / No                      | aus den Daten: keine                     |

Kleinste Bohrung 0,40 mm, Leiterbahnen 0,25 und 0,50 mm, Abstand mindestens 0,25 mm: Das liegt in den Standardregeln, Sonderoptionen sind nicht nötig (Bestellblatt). Im Formular heißt das: „Min. Größe/Durchmesser des Durchgangslochs“ bleibt auf 0.3mm/(0.4/0.45mm).

### 1.5 Optionen: frei wählbar

| Option                       | Feld im Formular        | Vorschlag      | Hinweis                                                                 |
|------------------------------|-------------------------|----------------|-------------------------------------------------------------------------|
| Farbe                        | PCB-Farbe (PCB Color)                       | Grün           | Standard, guter Kontrast zum weißen Druck                                                                                 |
| Oberfläche                   | Oberflächenfinish (Surface Finish)          | Bleifreies HASL | lötet sich gut von Hand; HASL mit Blei noch leichter, ENIG ohne Vorteil; nicht OSP (kurz lötbar, empfindlich). Am 21.11.2026 1,09 € Aufpreis |
| Prüfung der Produktionsdatei | Confirm Production file                     | Yes            | vor der Fertigung ansehen, wie JLCPCB die Daten umsetzt. Am 21.11.2026 0,96 € Aufpreis; ab Werk steht „No“               |
| Versandart                   | an der Kasse                                | mit DDP        | Abgaben im Preis, keine Nachzahlung bei der Zustellung; siehe unten                                                        |
| alles andere                 | –                                           | Voreinstellung | Sonderoptionen kosten Aufpreis; die Voreinstellungen stehen in der Tabelle unten                                         |

Zum Versand: Ohne DDP fallen bei der Zustellung 3 Euro Zoll je Position und die Auslagegebühr des Paketdienstes an, bei DHL laut JLCPCB mindestens 15 Euro (Kundeninformation von JLCPCB, Stand 29.06.2026). Maßgeblich ist, was die Kasse am Bestelltag anzeigt.

Bestellung vom 21.11.2026: gewählt war **EuroPacket** (8,79 €, 4 bis 7 Werktage, gesamt 17,84 €). Im Namen steht kein „DDP“, der Kaufvertrag zur Bestellung nennt aber „Handelsart DDP“: Der Verkäufer trägt danach Einfuhrabfertigung, Steuern und Abgaben. DHL Express (DDP) (21,31 €) hätte die Bestellung auf etwa 47 € gebracht (Nutzer). Ob im Betrag für „Zölle und Steuern“ (2,84 €) der Zoll von 3 € steckt, zeigt die Rechnung nicht; er entspricht genau 19 % Mehrwertsteuer. Verlangt der Zusteller Geld, zuerst mit Verweis auf den Kaufvertrag bei JLCPCB nachfragen. Bei der nächsten Bestellung den Kaufvertrag vor dem Bezahlen ansehen: Steht dort DDP, genügt auch eine Versandart ohne „DDP“ im Namen.

Voreinstellungen, mit denen am 21.11.2026 bestellt wurde (Produktdetails der Bestellung, `doku/bestellung/knoten_v0.2/jlcpcb_produktdetails.png`; erweiterte Optionen `doku/bestellung/knoten_v0.2/jlcpcb_bestellung2.png`). Nichts davon ändern:

| Feld im Formular                             | Wert                      |
|----------------------------------------------|---------------------------|
| Produktart                                   | Industrie-/Konsumelektronik |
| Siebdruck                                    | Weiß                      |
| Materialtyp                                  | FR4 TG135                 |
| Via Plating Method                           | Not Specified             |
| Min. Größe/Durchmesser des Durchgangslochs   | 0.3mm/(0.4/0.45mm)        |
| Toleranz des Platinenumrisses                | ±0.2mm (Regular)          |
| Elektrische Prüfung                          | Flying-Probe-Vollprüfung  |
| Blind Slots, UL Marking, Humidity Indicator Card | No                    |
| PCB Bauzeit                                  | 2 days (ohne Aufpreis)    |
| 4-Wire Kelvin Test, Paper between PCBs       | No                        |
| Appearance Quality                           | IPC Class 2 Standard      |
| Siebdrucktechnologie                         | Ink-jet Printing Silkscreen |
| Package Box                                  | With JLCPCB logo          |
| Inspection Report                            | No                        |
| PCB-Anmerkung                                | leer                      |

In den Produktdetails stehen zusätzlich „Stackup festlegen: no“, „Entgraten/Kantenverrunden: Nein“, „Countersink Hole: No“, „Impedance Test Report: No“ und „Fehlmenge bevorzugen: Volle Menge anfordern“; im Formular sind diese Felder nicht zu sehen.

### 1.6 Bestellen

1. Als Privatperson bestellen.
2. Bezahlen und die Bestellbestätigung aufheben.
3. Mit „Prüfung der Produktionsdatei“: im Bestellverlauf die umgesetzten Daten ansehen und erst dann zur Fertigung freigeben.
4. Fragt JLCPCB zu den Daten nach, vor der Antwort Rücksprache halten (Claude Code oder Chat). Nichts an den Daten ändern lassen, ohne den Grund zu kennen.

| Eintrag       | Wert |
|---------------|------|
| Bestelldatum  | 21.11.2026, 15:49 |
| Bestellnummer | W2026112122495327, Position Y2-2721904A |
| Preis gesamt  | 17,84 € (Platine 5,69 €, Versand 8,79 €, Service 0,51 €, MwSt. 2,85 €) |
| Versandart    | EuroPacket, laut Kaufvertrag DDP |
| Lieferung am  |      |

Rechnung und Kaufvertrag liegen in `doku/bestellung/knoten_v0.2/kosten/` (`2026-11-21_JLCPCB_W2026112122495327_Rechnung.pdf`, `…_Kaufvertrag.pdf`) nur auf dem Rechner, nicht im Repository (`.gitignore`): Sie enthalten Anschrift und Kontaktdaten. Stand der Bestellung und offene Punkte: `knoten/reports/ABNAHME.md`, Z12 und Z13.

## 2. Bauteile bestellen

### 2.1 Knotenplatinen

Grundlage ist `knoten/fertigung/bestellliste_4_knoten.csv` (Übersicht in `BESTELLLISTE.md`), ohne Reserve. Nicht darauf stehen XIAO, CAN-Modul und Leiterplatte.

Einige Bestellnummern sind nicht geprüft (`ABNAHME.md`, Z3). Im Warenkorb die Bezeichnung vergleichen:

- LED1: Kingbright L-7104SURDK, rot, 3 mm
- R1, R2, R3 bis R8: Metallschicht, Bauform 0207, 3,9 kΩ, 10 kΩ und 330 Ω
- S1: Omron B3F-1002, 6 × 6 mm
- D1: 1N5817, DO-41
- Kurzschlussbrücken MPE 149 für JP2 bis JP4
- Schrauben M3 × 6 nach DIN 84, Kopf Ø 5,5 mm (Festlegung, 21.11.2026)
- J6 ist dieselbe Klemme wie J3: Phoenix MKDS 1,5/2-5,08, 1715721

Reserve für Kleinteile einplanen, die beim Löten leiden oder verloren gehen. Eine schief eingelötete Buchsenleiste lässt sich kaum wieder auslöten.

Messöse TP1: Die Keystone 5011 gibt es bei DigiKey, dort kostet der Versand unter 50 Euro extra. Ohne Bestellung geht auch eine Öse aus blankem Draht, etwa aus einem abgeschnittenen Widerstandsbein, beide Enden in die Bohrung mit 1,6 mm und verlöten.

### 2.2 Aktor, Sensor, BMS und Zubehör

- `doku/liste.md`, Abschnitt „Noch zu kaufen“, mit Links in `doku/schaltplan/links.md`. Darin auch die zwei weiteren CAN-Module, F21 mit 10 A, F22, die Kühlkörper und die Stecker X15 (seit 21.11.2026 DEUTSCH DTM statt Superseal).
- Leitungen nach dem Leitungsverzeichnis (`doku/schaltplan/Leitungsverzeichnis.csv`, Spalte „Querschnitt“): hinter F21 1,5 mm², Kabelbaum 5 V 0,75 mm², CAN als verdrilltes Paar 0,5 mm².

### 2.3 Unterlegscheibe für Modul-H2

Nur nötig, wenn die optionale Abstandshülse an Modul-H2 gesetzt wird: Unterlegscheibe M3, 1,0 mm dick, Außendurchmesser höchstens 7 mm. Die Bezugsquelle ist offen (`ABNAHME.md`, Z2). Die Dicke hängt an der Höhe der Modul-Stiftleiste (Annahme 2,50 mm, `ABNAHME.md`, D6). Erst messen, dann kaufen.

## 3. Nach der Lieferung

### 3.1 Wareneingang

- [ ] 5 Platinen geliefert.
- [ ] Maße 43,11 mm × 92,55 mm nachgemessen.
- [ ] Dicke zwischen 1,44 mm und 1,76 mm (1,6 mm ± 10 %, JLCPCB, Nr. 27).
- [ ] Sichtprüfung: Druck oben lesbar, Unterseite ohne Druck, Bohrungen offen, keine Kratzer im Kupfer.

### 3.2 Bestücken

Maßgeblich ist `knoten/fertigung/BESTUECKUNG.md` mit dem Bestückungsplan 1:1. Gelötet wird von flach nach hoch. Wichtig:

- LED1 und D1 sind gepolt. Die Kathode gehört jeweils in das eckige Pad mit „K“.
- J5: Pin 1 am Dreieck, die Nase zur Oberkante.
- Buchsenleisten J1 und J2 mit eingestecktem XIAO und CAN-Modul ausrichten, je einen Kontakt heften, dann ohne Module fertig löten.
- An Modul-H1 nichts festschrauben: Unten beginnt die GND-Fläche schon 1,90 mm von der Lochmitte, also 0,3 mm vom Lochrand.
- Modul-JP1 (Abschluss 120 Ω) nur am BMS- und am Dashboard-Knoten schließen.

### 3.3 Prüfen

Die Punkte stehen in `knoten/reports/ABNAHME.md` und werden dort eingetragen:

- [ ] Nach dem Löten, vor dem Einstecken von XIAO und CAN-Modul: B1 bis B3, V3 bis V6, V12 (Durchgang, keine Kurzschlüsse zwischen 5V, 3V3 und GND, Polung von LED1 und D1, J5 Pin für Pin).
- [ ] Im Betrieb mit USB, JP4 gezogen: C1 (an Modul-K2-1 mindestens 4,5 V).
- [ ] Vor dem ersten Anstecken an den Kabelbaum: V9 an jedem der vier X15. Danach im Betrieb über J6: V7, V10, V13.
- [ ] Am Bauteil: D1 und D2 (Aufdruck und Stiftleisten des CAN-Moduls), D6 (Höhe der Modul-Stiftleiste), V2 (Zählweise am Flachbandkabel).

## Quellen

- [JLCPCB: How to mark on PCB](https://jlcpcb.com/help/article/How-to-mark-on-PCB)
- [JLCPCB: EU-Zollreform ab Juli 2026, Kunden-FAQ](https://jlcpcb.com/de/help/article/eu-customs-reform-faq)
- [JLCPCB: PCB Surface Finish](https://jlcpcb.com/quote/pcbOrderFaq/PCB%20Surface%20Finish)
- [JLCPCB: How to generate Gerber and Drill files in KiCAD 9](https://jlcpcb.com/help/article/how-to-generate-gerber-and-drill-files-in-kicad-9) (Nr. 30)
- JLCPCB Capabilities, Nr. 27 in `knoten/referenzen/QUELLEN.csv`
