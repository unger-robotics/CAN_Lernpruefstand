# CAN-Lernprüfstand – Knotenplatine

Trägerplatine für einen CAN-Knoten im Lernprüfstand. Auf ihr stecken ein XIAO ESP32-S3 (oder XIAO ESP32-S3 Plus) von Seeed und ein CAN-Modul DEBO CAN MCP2518 (Soldered 333020). Dazu kommen eine rote LED, ein Taster, eine Messleiste, ein Wannenstecker für Erweiterungen, eine GND-Klemme und die Einspeisung 5 V. Die Platine ersetzt die Einzelverdrahtung durch feste Leiterbahnen.

Der Prüfstand hat vier Knoten: BMS, Sensor, Aktor und Dashboard. Jeder sitzt auf einer unveränderten, baugleichen Knotenplatine V0.2. Die Knoten unterscheiden sich nur darin, was an J5 angeschlossen ist und ob JP2 und JP3 gesteckt sind (Festlegung A5).

Der Prüfstand ist für den Schreibtisch gedacht: Firmware aufspielen, Botschaften senden und empfangen, am Bus messen. Für den Einbau ins Fahrzeug ist er nicht vorgesehen.

Verbindlich ist die Spezifikation [`doku/Anforderungen.md`](doku/Anforderungen.md). Dieses README fasst sie nur zusammen.

## Stand

**V0.2, Stufe 5 freigegeben (21.11.2026), bei JLCPCB bestellt (21.11.2026), Leiterplatten geliefert (Stand 18.12.2026), noch nicht bestückt.**

| Stufe | Inhalt | V0.2 |
|---|---|---|
| 1 | Anforderungen, Belege, Bibliothek, Auflegeprobe J5 | freigegeben (17.11.2026) |
| 2 | Schaltplan | freigegeben (17.11.2026), 25 Bauteile, ERC 0 Meldungen |
| 3 | Platzierung | freigegeben (17.11.2026), DRC 0 Verstöße |
| 4 | Routing (Freerouting, GND-Fläche unten) | freigegeben (21.11.2026), DRC 0 Verstöße, 0 unverbunden, 3 Durchkontaktierungen |
| 5 | Fertigungsdaten und Abnahme | freigegeben (21.11.2026), ZIP-SHA-256 `4109d840…a910`, Gegenprüfung des Nutzers mit 0 Abweichungen |

Platine V0.2: 43,11 mm × 92,55 mm, zwei Lagen, FR4, 1,6 mm, Kupfer außen 1 oz, nur bedrahtete Bauteile. Gefertigt wird die unbestückte Leiterplatte bei JLCPCB, Stückzahl 5: JLCPCB fertigt Prototypen ab 5 Stück, gebraucht werden 4. Hochgeladen oder bestellt hat Claude Code nichts.

Ein Neuaufbau aller erzeugten Dateien aus den Skripten in einem leeren Ordner ergibt den freigegebenen Stand (`knoten/reports/NEUAUFBAU.md`). Die Fertigungsdaten sind aus der ZIP zurückgelesen und gegen die Platinendatei geprüft (`knoten/reports/FERTIGUNG.md`).

**Fertigungsfreigabe vom Nutzer am 21.11.2026** für genau die ZIP `4109d840…a910`: Passprobe der Platine 1:1 (A4), Urteil zum Bestückungsdruck (A5, A6), Passprobe J5 (V1) und Sichtprüfung der Gerber-Daten (Z6) bestanden (`knoten/reports/ABNAHME.md`). Bestellt hat der Nutzer von Hand am 21.11.2026 nach [`doku/bestellung/knoten_v0.2/Anleitung-Bestellung.md`](doku/bestellung/knoten_v0.2/Anleitung-Bestellung.md), die Leiterplatten sind geliefert (Meldung des Nutzers, 18.12.2026). Offen bleiben die Prüfungen am Bauteil und nach dem Löten.

## Aufbau eines Knotens

```text
            +-------------------+   SPI, INT   +--------------------+
 USB-C ---> |  XIAO ESP32-S3    | <----------> |  DEBO CAN MCP2518  | --- Schraubklemme
 (Flashen)  |                   |   5V, GND    |                    |     CANH, CANL
            +-------------------+ <----+-----> +--------------------+
              |    |     |  D4..D7     |  5V
              D0   D1    |            JP4 (Steckbrücke)
              |    |     |             |  5V_D1
              |    |     R5..R8      D1 (1N5817) <-- J6 (5V_EXT, GND) <-- Wandler U14 am 12-V-Akku
             JP2  JP3    |
              |    |     J5 Wannenstecker 2 x 5 (D0, D1 über R3, R4; D4..D7; GND; 3V3)
        LED1 + R1  S1 + R2
```

### Versorgung

- Im Betrieb über J6 aus dem Wandler U14 am 12-V-Akku des Prüfstands: an J6 5,05 V bis 5,25 V, Sollwert 5,2 V. Stromlauf J6-1, D1 (1N5817), Netz 5V_D1, Steckbrücke JP4, Netz 5V (5V-Pin des XIAO, VCC des CAN-Moduls). Auf der Platine sitzt kein Spannungsregler, die 12 V kommen nie auf die Platine.
- In der Zuleitung zu jedem J6 sitzt außerhalb der Platine der verpolsichere Stecker X15 (DEUTSCH DTM, 2-polig; bis 21.11.2026 AMP Superseal 1.5). Vor dem ersten Anstecken eines Knotens wird an jedem X15 gemessen (Abnahme).
- USB-C dient zum Flashen und reicht allein zur Versorgung. **Ein USB-Kabel steckt nur bei gezogener JP4.** Der 5V-Pin des XIAO liegt ohne Diode an VBUS; bei gesteckter JP4 könnte Strom aus J6 in den Rechner fließen (Anforderungen, S9). Zum Flashen wird JP4 gezogen, nicht X15.
- Am CAN-Modul müssen mindestens 4,5 V anliegen. Mit dem gerouteten Weg (43,5 mm, 0,0427 Ω) und 5,05 V an J6 sind es in der WLAN-Spitze rechnerisch 4,58 V (Anforderungen, S8). Gemessen wird bei der Abnahme.

### CAN-Bus

- Der Bus läuft als verdrilltes Adernpaar von Schraubklemme zu Schraubklemme der Module, nicht über die Platine. GND wird als dritte Ader an J3 mitgeführt.
- Den Abschluss bilden die 120-Ω-Widerstände der Module (Lötbrücke Modul-JP1, ab Werk offen). Geschlossen wird Modul-JP1 nur am BMS- und am Dashboard-Knoten.

### Verbindungen

| Netz | XIAO-Pin | GPIO | Modul-Pin | Modul-Kontakt |
|---|---|---|---|---|
| 5V | 5V | – | VCC | K2-1 und K1-1 |
| GND | GND | – | GND | K2-2 und K1-2 |
| SCK | D8 | 7 | SCK | K2-3 |
| MOSI | D10 | 9 | SDI | K2-5 |
| MISO | D9 | 8 | SDO | K2-4 |
| nCS | D3 | 4 | NCS | K2-6 |
| INT | D2 | 3 | INT | K1-5 |

- **LED1:** 3V3 → R1 (3,9 kΩ) → Anode, Kathode über JP2 an D0 (GPIO1). Aktiv LOW.
- **Taster S1:** R2 (10 kΩ) von 3V3 an den Knoten R2/S1, von dort über JP3 an D1 (GPIO2); S1 schaltet gegen GND. Offen HIGH, gedrückt LOW.
- **JP2, JP3:** Gesteckt arbeiten LED und Taster wie oben, gezogen sind D0 und D1 frei für J5.
- **J4 Messleiste** (Stiftleiste 1 × 6): GND, SCK, MOSI, MISO, nCS, INT. Dazu Messöse TP1 an GND.
- **J5 Wannenstecker 2 × 5:** 1 D0, 2 D1, 3 D4, 4 D5, 5 D6, 6 D7, 7 und 8 frei, 9 GND, 10 3V3. Jedes Signal läuft über 330 Ω (R3 bis R8 in dieser Reihenfolge).
- **J3:** GND-Klemme 2-polig neben Modul-K3. **J6:** Einspeisung, 1 5V_EXT, 2 GND, an der rechten Kante unter dem Modul.

Die Firmware unter `firmware/` baut auf dieser Belegung auf.

## Bestellen und Bestücken

Bestellung bei JLCPCB, Bauteilkauf, Wareneingang, Bestücken und Prüfen beschreibt die Anleitung [`doku/bestellung/knoten_v0.2/Anleitung-Bestellung.md`](doku/bestellung/knoten_v0.2/Anleitung-Bestellung.md). Die Anleitung für V0.1 (`doku/Fertigung-Bestellung.md`) ist am 21.11.2026 entfernt.

| Datei in `knoten/fertigung/` | Inhalt |
|---|---|
| `CAN_Lernpruefstand_JLCPCB.zip`, `.sha256` | Gerber (F.Cu, B.Cu, F.Mask, B.Mask, F.Silkscreen, B.Silkscreen, Edge.Cuts) und Excellon-Bohrdaten (PTH, NPTH) |
| `BESTELLBLATT_JLCPCB.md` | Lagenzahl, Maße, Dicke, Kupfer, Material; Optionen, die erst bei der Bestellung gewählt werden |
| `BESTELLLISTE.md`, `bestellliste_1_knoten.csv`, `bestellliste_4_knoten.csv` | Bauteile mit Bestellnummern, Vermerk zur Verfügbarkeit |
| `CAN_Lernpruefstand_Schaltplan.pdf` | Schaltplan V0.2 für den Arbeitsplatz, erzeugt aus dem Schaltplan (`export_schaltplan_pdf.sh`) |
| `CAN_Lernpruefstand_Bestueckungsplan_1zu1.pdf`, `BESTUECKUNG.md` | Bestückungsplan 1:1, Lötreihenfolge von flach nach hoch |

B.Silkscreen ist leer, weil der gesamte Bestückungsdruck oben liegt; die Datei bleibt trotzdem in der ZIP. Die Abstandshülse unter dem CAN-Modul sitzt nur an Modul-H2. Offen sind der Bezug der Unterlegscheibe M3 × 1,0 mm und die Verfügbarkeit einiger Teile (`knoten/reports/ABNAHME.md`, Z2 und Z3).

### Passproben 1:1

- **Platine (A4):** `knoten/fertigung/CAN_Lernpruefstand_Bestueckungsplan_1zu1.pdf` mit „Tatsächliche Größe“ drucken und die 50-mm-Linie nachmessen. Dann XIAO und CAN-Modul mit den Stiften nach unten auflegen. Alle Stifte müssen auf die Bohrungen treffen, USB-Seite, Klemmenseite und Pin 1 müssen mit dem Aufdruck übereinstimmen.
- **J5 (V1):** `knoten/reports/Auflegeprobe_J5_1zu1.pdf` ebenso drucken und den vorhandenen Wannenstecker auflegen.

## Hardware-Pakete D01 und E01

Im Wurzelverzeichnis liegen zwei Pakete, je ein ZIP mit KiCad-Projekten und Listen, daneben der Zeichnungssatz als PDF. Sie sind nicht aus den Skripten unter `knoten/scripts/` erzeugt und gehören nicht zu den Stufenfreigaben.

- [`Hardware-gefertigt-V0.2-D01/`](Hardware-gefertigt-V0.2-D01/): Zeichnungssatz D01 der Knotenplatine V0.2 vom 19.12.2026, 14 Seiten. Das ZIP enthält das KiCad-Projekt der Knotenplatine mit überarbeiteter Darstellung (Schriftfeld, Maßblatt, Kupferlagen, Anschlussplan), den Verbindungsplan des Vier-Knoten-Aufbaus als KiCad-Projekt, Funktionspläne, Listen (Adern, Stecker, Bauteilfinder, CAN-Botschaften und -Signale), ERC- und DRC-Berichte, ein ausfüllbares Prüfprotokoll, die Hilfsskripte und unter `90-GitHub-9df91f2/` den Stand der öffentlichen Fassung. D01 ist ein Dokumentationspaket. Fertigungsdaten bleiben `knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip` (`4109d840…a910`). Nach `05-Pruefung/Vergleich-D01.md` im Paket sind Bauteile, Netze und Leiterbahnen gleich V0.2, geändert sind nur Schriftfeld und Zeichnungselemente.
- [`Hardware-Entwurf-E01/`](Hardware-Entwurf-E01/): Entwurf E01 der Zusatzplatinen vom 20.12.2026, 15 Seiten: BMS und Verteilung (160 × 100 mm), Sensor (110 × 80 mm), Aktor (160 × 100 mm), je mit Schaltplan, gerouteter Platine mit zwei Lagen, eigenen Bibliotheken, Stückliste, Anschlussliste und Maßblatt. ERC und DRC je 0 Meldungen, die J5-Pins sind mit dem Leitungsverzeichnis abgeglichen. Technischer Entwurf ohne Fertigungs- oder Lastfreigabe; offene Punkte in `05-Unterlagen/Pruefhinweise.md` im Paket.

Die Bezeichner in beiden Paketen folgen der Benennung dieser Fassung (J5, U14, X11, X21, X41 …).

## Laborheft

[`Laborheft/`](Laborheft/README.md) (21.12.2026) führt mit dem Oszilloskop durch zwölf Versuche und die Zusatzaufgabe V06b: Abschluss, Versorgung, SPI, CAN 2.0B, CAN FD und die Zeit vom Tastendruck bis zur LED am Aufbau mit Knoten A und B, dazu I²C an einem separaten XIAO.

- [Laborheft](Laborheft/docs/CAN-Laborheft.pdf) (PDF, 20 Seiten mit Formularfeldern) und [Lernnotiz zu den Busprotokollen](Laborheft/docs/Lernnotiz-Busprotokolle.pdf)
- [Messprotokoll-Vorlage](Laborheft/protokolle/README.md) (CSV) und [I²C-Probe](Laborheft/I2C-Probe/README.md) (eigenes PlatformIO-Projekt)
- [Prüfbericht](Laborheft/PRUEFUNG.md): Die Prüfungen laufen nur auf dem Rechner. Der ESP32-Build der I²C-Probe und die Messungen am Prüfstand stehen aus.

## Verzeichnisse

```text
doku/
  Anforderungen.md                    Spezifikation (verbindlich)
  todo-liste.md                       nächste Aufgaben: CAN im Vier-Knoten-Aufbau, Bestellung
  can_botschaften_vier_knoten.md      CAN-Botschaften im Vier-Knoten-Aufbau (Vorschlag)
  Auftrag-Knotenplatine-aendern.md    Auftrag des Nutzers zu V0.2 (unverändert, die Anforderungen gehen vor)
  liste.md                            Bauteilliste Knoten, Aktor- und Sensorschaltung (Vorgabe des Nutzers)
  auftragsphasen_anforderung_bis_fertigung.html  Phasenübersicht zum Abhaken, Stand bleibt im Browser gespeichert
  bestellung/<platine>_<rev>/         je Bestellung: Anleitung, DFM-Bericht, Bildschirmfotos JLCPCB
    knoten_v0.2/Anleitung-Bestellung.md  Anleitung: Bestellung JLCPCB, Bauteile, Wareneingang, Bestücken, Prüfen
    knoten_v0.2/kosten/               Rechnung, Kaufvertrag (nur lokal, .gitignore)
  schaltplan/                         Schaltbilder zum Vier-Knoten-Aufbau mit Generatoren, links.md
  vorgaben/                           Vorgaben des Nutzers: Funktionsschaltbild, Seeed-Daten des XIAO Plus
  datenblaetter/                      Datenblätter, Fotos und Notizen, Verzeichnis INDEX.md, Belege BELEGE_AKTOR_SENSOR.md
firmware/                             Firmware der Knoten (PlatformIO, XIAO ESP32-S3), eigene README.md
knoten/
  CAN_Lernpruefstand.kicad_*          KiCad-Projekt, Schaltplan, Platine, Symbolbibliothek (erzeugt)
  *.pretty/                           drei Footprint-Bibliotheken (erzeugt)
  scripts/                            Generatoren, Prüfungen, Build-Skripte
  scripts/soll/                       Sollwerte und Bestelldaten, von Hand aus Spezifikation und Datenblättern abgeschrieben
  reports/                            ERC, DRC, Netzliste, Prüfberichte, PDFs, Abnahme
  reports/freerouting/                SES-Bezugsstand und Freerouting-Läufe
  fertigung/                          Fertigungsdaten und Bestellunterlagen (erzeugt)
  referenzen/                         Herstellerunterlagen, Verzeichnis in QUELLEN.csv
  sicherung/                          Sicherungen vor jeder Stufe (nicht versioniert)
aktor/, bms/, sensor/, dashboard/     angelegt, noch leer
Hardware-gefertigt-V0.2-D01/          Zeichnungssatz D01 der Knotenplatine V0.2: ZIP und PDF (19.12.2026)
Hardware-Entwurf-E01/                 Entwurf E01 der Zusatzplatinen BMS, Sensor, Aktor: ZIP und PDF (20.12.2026)
Laborheft/                            Messlabor mit zwölf Versuchen, Lernnotiz, Messprotokoll, I²C-Probe; eigenes Makefile
```

Schaltplan, Bibliotheken, Platine und Fertigungsdaten werden von Skripten erzeugt und nicht von Hand bearbeitet. Elektrische Änderungen gehören in `gen_schematic.py`, Platzierung und Bestückungsdruck in `gen_pcb.py`, Bibliotheken, Projektdatei und Netzklassen in `gen_lib.py`. Zwei Läufe ergeben bitgleiche Schaltpläne und Platinen.

## Voraussetzungen

- KiCad 10.0.x (geprüft mit 10.0.8 unter macOS, `/Applications/KiCad/`). `kicad-cli` wird über den vollen Pfad aufgerufen.
- Python 3 (Homebrew) für die Skripte ohne `pcbnew`. Skripte mit `import pcbnew` laufen mit dem Python von KiCad.
- `rsvg-convert` für die PDF- und Bildexporte (`brew install librsvg`).
- Nur für einen neuen Routing-Lauf: Freerouting 2.5.0 und Java 25 (`run_freerouting.sh`). Der Build nimmt die abgelegte SES-Datei.

## Bauen und prüfen

Alle Befehle vom Projektwurzelverzeichnis aus:

```bash
python3 knoten/scripts/gen_lib.py                     # Projektdatei, Bibliotheken, Bibliothekstabellen, Netzklassen
bash knoten/scripts/build_schaltplan.sh               # Schaltplan, ERC, Netzliste, Schaltplan-PDF, Netzlistenprüfung
bash knoten/scripts/build_platine.sh                  # Bibliotheksprüfung, Platine (platziert), DRC, 1:1-PDF, Platzierungs- und Bauteilprüfung
bash knoten/scripts/build_routing.sh                  # Platine mit Leiterbahnen aus der SES-Datei und GND-Fläche, DRC, 1:1-PDF, Routingprüfung
bash knoten/scripts/export_fertigung.sh               # Flächen neu füllen, DRC, Gerber/Excellon, ZIP, Bestellunterlagen, Zurücklesen und Prüfen
bash knoten/scripts/export_schaltplan_pdf.sh          # Schaltplan-PDF in knoten/fertigung/, berührt die ZIP nicht
python3 knoten/scripts/check_neuaufbau.py             # Neuaufbau aus den Skripten in einem leeren Ordner, Vergleich mit dem freigegebenen Stand
bash knoten/scripts/check_netzliste_reihenfolge.sh    # prüft, ob die Netzliste von der Build-Reihenfolge abhängt
python3 knoten/scripts/gen_auflegeprobe.py            # Auflegeprobe J1/J2 im Maßstab 1:1
python3 knoten/scripts/gen_auflegeprobe_j5.py         # Auflegeprobe J5 im Maßstab 1:1
```

Reihenfolge: `build_schaltplan.sh` vor `build_platine.sh`, `build_routing.sh` vor `export_fertigung.sh`. Nach `build_platine.sh` ist die Platine wieder unverlegt, bis `build_routing.sh` läuft. Jeder Export ändert die SHA-256 der ZIP, weil Gerber und Bohrdaten das Erstellungsdatum tragen. Exit-Codes: **0** bestanden, **1** Abweichung, **3** Werkzeug oder Eingabe fehlt.

ERC und DRC laufen mit `--severity-all`. Die Prüfungen, die KiCad ab Werk auf „ignore“ stellt, sind auf „warning“ geschaltet. Es wird nichts ausgeblendet.

### Berichte

| Datei in `knoten/reports/` | Inhalt |
|---|---|
| `erc.txt`, `erc.json` | ERC des Schaltplans |
| `SCHALTPLANPRUEFUNG.md` | Netzliste gegen `soll/verbindungen_soll.csv` und `soll/bauteile_soll.csv` |
| `NETZLISTE_VERGLEICH.md` | Zeilenvergleich der Netzliste (von Hand geschrieben) |
| `LIBPRUEFUNG.md` | Footprints J1/J2 und Kopien der Standard-Footprints |
| `drc.txt`, `drc.json`, `PLATZIERUNG.md` | DRC und Prüfung der Platzierung |
| `BAUTEILPRUEFUNG.md` | Bohrpläne J3, J6 und TP1 gegen Datenblätter |
| `DSN_PRUEFUNG.md`, `DSN_BEZUG.md` | Regeln in der Specctra-DSN, DSN gegen den Bezugslauf |
| `drc_routing.txt`, `drc_routing.json`, `ROUTING.md` | DRC und Prüfung der gerouteten Platine, Weg J6 bis CAN-Modul |
| `NEUAUFBAU.md` | Neuaufbau aus den Skripten, Vergleich Datei für Datei |
| `FERTIGUNG.md`, `drc_fertigung.json`, `fertigung_flaechen.json` | Fertigungsdaten zurückgelesen und geprüft, DRC vor dem Export, Flächenfüllung |
| `ABNAHME.md` | Abnahmetabelle mit Stand und Beleg (von Hand geschrieben) |
| `CAN_Lernpruefstand_Schaltplan.pdf` | Schaltplan |
| `CAN_Lernpruefstand_Platzierung_1zu1.pdf`, `CAN_Lernpruefstand_Routing_1zu1.pdf` | Platine 1:1 mit 50-mm-Kontrolllinie |
| `Fertigung_Gerber_rueckgelesen.pdf`, `fertigung_bilder/` | Lagenbilder aus den zurückgelesenen Gerber- und Bohrdaten |
| `Auflegeprobe_J1_J2_1zu1.pdf`, `Auflegeprobe_J5_1zu1.pdf` | Druckvorlagen für die Auflegeproben von XIAO und CAN-Modul bzw. Wannenstecker |

## Quellen

Herstellerunterlagen liegen in `knoten/referenzen/`, jede mit einer Zeile in `QUELLEN.csv` (URL, Abrufdatum, SHA-256). Zitiert wird mit der Nummer, z. B. „Nr. 28“. Die Lücken in der Nummerierung sind gewollt, sie stammen aus der Quellenliste der früheren Rev. B.

## Geschichte

- Bis 15.11.2026 hießen `knoten/`, `firmware/` und `doku/vorgaben/` noch `kicad/`, `esp32s3/` und `vorgaben/`, `Anforderungen.md` und `Fertigung-Bestellung.md` lagen im Wurzelverzeichnis. Bis 14.11.2026 hießen `kicad/` und `vorgaben/` noch `03_Ausgabe_RevC/` und `02_Referenzen/`.
- Rev. A und Rev. B des früheren XIAO Plus CAN Laborboards sind aus dem Projekt entfernt, Rev. A steht noch im Git-Verlauf (Commit `7fe2bd9`).

## Lizenz und veröffentlichte Fassung

Hardware und Dokumentation stehen unter der [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt), Firmware und Skripte unter der [MIT-Lizenz](LICENSES/MIT.txt); die Aufteilung und die fremden Bestandteile nennt [`LICENSE`](LICENSE).

Dieses Repository ist eine bereinigte Fassung des privaten Arbeitsrepositorys mit neuem Git-Verlauf. Datenblätter, Herstellerunterlagen und Buchseiten Dritter sind nicht enthalten, ihre Quellen stehen in `knoten/referenzen/QUELLEN.csv` und `doku/datenblaetter/INDEX.md`. Commit-Kennungen in Dokumentation und Berichten (wie `7fe2bd9` oben) beziehen sich auf das Arbeitsrepository. Was fehlt und welche Prüfskripte deshalb Herstellerdateien nachladen müssen: [`VEROEFFENTLICHUNG.md`](VEROEFFENTLICHUNG.md). Entwickelt wird im Arbeitsrepository; neue Stände kommen als eigener Commit hierher, `VEROEFFENTLICHUNG.md` nennt jeweils den Bezugsstand.
