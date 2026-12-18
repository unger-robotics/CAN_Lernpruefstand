---
titel: Auftrag: Knotenplatine des CAN-Lernprüfstands von V0.1 auf V0.2 ändern
typ: anforderungen
tags: [can, kicad, platine, esp32s3, mcp2518]
verwandt: []
status: entwurf
datum: 2026-11-14
---

# Auftrag: Knotenplatine des CAN-Lernprüfstands von V0.1 auf V0.2 ändern

LAGE
- V0.1 ist bis Stufe 5 erzeugt, aber nicht freigegeben und nicht bestellt. Fertigungsdaten:
  knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip, SHA-256
  a9c815d8a266a5072868417bd69bfd35d07a55da6d63195682c3b2b2d5ae39ff
- V0.1 wird nicht gefertigt. Der Prüfstand bekommt vier Knoten (BMS, Sensor, Aktor,
  Dashboard). Dafür braucht die Platine einen größeren Erweiterungsstecker und eine
  Versorgung ohne USB.
- Der KiCad-Ordner der Knotenplatine ist knoten/. Die Anforderungen stehen in
  doku/Anforderungen.md.

GRUNDLAGE, ZUERST LESEN
1. doku/schaltplan/CAN-Lernpruefstand-Knotenplatine-V02-Schaltplan.svg (15.11.2026):
   Funktionsschaltbild der Änderung. Die Metadaten im SVG nennen die Belegung von J5, J6.
2. doku/schaltplan/CAN-Lernpruefstand-Akku-BMS-Schaltplan.svg: woher die 5 V kommen.
3. doku/liste.md: Bauteile, Bezug, offene Punkte.
4. doku/Anforderungen.md: bleibt verbindlich, soweit dieser Auftrag nichts ändert.
Die Dateien unter 1 bis 3 sind Vorgaben, du liest sie nur.
Widerspricht eine Unterlage diesem Auftrag oder einem Datenblatt: anhalten und melden,
nicht selbst entscheiden.

ÄNDERUNGEN (Festlegungen des Nutzers vom 15.11.2026)

A. J5 wird Wannenstecker 2x5
- alt: Buchsenleiste 1x6 (3V3, GND, D4, D5, D6, D7).
- neu: Wannenstecker 2x5, Raster 2,54 mm, gerade, für Flachbandkabel mit Pfostenbuchse.
- Belegung: 1 D0, 2 D1, 3 D4, 4 D5, 5 D6, 6 D7, 7 frei, 8 frei, 9 GND, 10 3V3.
  Zählweise wie am Flachbandkabel: ungerade Pins in einer Reihe, gerade in der anderen.
- Pin 7 und 8 bleiben unbeschaltet und sind im Schaltplan als nicht verbunden markiert.
- Die Gegenstücke X21 (Aktorplatine) und X41 (Sensorplatine) sind 1:1 belegt.

B. R3 bis R8: je 330 Ω in Reihe in jeder Signalleitung von J5
- R3 zwischen D0 und J5-1, R4 zwischen D1 und J5-2, R5 zwischen D4 und J5-3,
  R6 zwischen D5 und J5-4, R7 zwischen D6 und J5-5, R8 zwischen D7 und J5-6.
- Bauform wie R1 und R2. GND und 3V3 gehen ohne Widerstand an J5.
- Die Zuordnung ist bindend: Die Aktorplatine rechnet mit R8 in der Leitung D7.

C. JP2 und JP3: Steckbrücken für LED1 und S1
- JP2 zwischen der Kathode von LED1 und D0. JP3 zwischen dem Knoten R2/S1 und D1.
- Ausführung: Stiftleiste 1x2, Raster 2,54 mm, mit Kurzschlussbrücke.
- Gesteckt verhält sich die Platine wie V0.1. Gezogen sind D0 und D1 frei für J5.
- Die Bezeichner beginnen bei JP2, weil Modul-JP1 auf dem CAN-Modul sitzt.

D. J6 und D1: Einspeisung 5 V von außen
- J6: Klemme 2-polig, gleiche Bauart wie J3. Pin 1 = 5V_EXT, Pin 2 = GND.
- D1: Schottky-Diode 1N5819, DO-41. Anode an J6-1 (Netz 5V_EXT), Kathode am Netz 5V
  (5V-Pin des XIAO, VCC des CAN-Moduls).
- 5V_EXT gehört in die Netzklasse Versorgung.

E. Geänderte Vorgabe zur Versorgung
Sie ersetzt in doku/Anforderungen.md die Sätze „Jeder Knoten wird über USB versorgt“,
„Am 5V-Pin wird von außen nichts eingespeist. Batteriebetrieb ist kein Ziel“, „Eine
Schutzbeschaltung ist nicht vorgesehen“ und das Nicht-Ziel „kein Batteriebetrieb“.
Neu gilt:
- Im Betrieb bekommt jeder Knoten 5 V über J6. Sie kommen aus einem Wandler außerhalb der
  Platine am 12-V-Akku des Prüfstands (U14 im Akku-BMS-Plan).
- USB dient zum Flashen und reicht weiter allein zur Versorgung.
- Eingespeist wird nur über D1. D1 verhindert, dass USB-Spannung aus dem Knoten in den
  Kabelbaum und in andere Knoten fließt.
- Die Netze 5V der Knoten werden nicht direkt verbunden. Der Kabelbaum verbindet nur die
  Klemmen J6.
- An J6 liegen höchstens 5 V. Die 12 V des Akkus kommen nie an J6 und nie an die BAT-Pads
  des XIAO. Die BAT-Pads bleiben frei.
- Auf der Platine sitzt weiter kein Spannungsregler.
- Am CAN-Modul müssen mindestens 4,5 V anliegen (ATA6561, Beleg S3). Das gilt jetzt auch
  bei Versorgung über J6: 5,0 V minus Durchlassspannung von D1.
- Unverändert: kein Einbau ins Fahrzeug, keine Versorgung aus dem Bordnetz, keine
  galvanische Trennung.

WAS GLEICH BLEIBT
- Tabelle „Verbindungen je Knoten“ (XIAO zum CAN-Modul) und die Pinbelegung des XIAO.
- Footprints J1 und J2: Pads und Löcher unverändert, damit die Auflegeprobe vom 14.11.2026
  gilt. Nachweis wie bisher mit check_lib.py.
- J3, J4, TP1, LED1, R1, R2, S1, H1 bis H4 mit Werten und Typen.
- Alle Fertigungs- und Routingregeln. Keine Regel wird gelockert, keine Prüfung
  abgeschaltet oder ausgeblendet.
- Arbeitsweise: Erzeugte Dateien entstehen nur aus den Skripten. Die Sollwerte in
  knoten/scripts/soll/ schreibst du von Hand aus dem Anforderungsdokument, nicht aus der
  erzeugten Netzliste.

ABLAUF
Nach jeder Stufe anhalten und berichten. Weiter erst, wenn der Nutzer die Stufe freigibt.

Schritt 0: Bestandsaufnahme, ändert nichts
- git status und letzter Commit.
- Liegt etwas nicht Committetes im Arbeitsbaum, das nicht zu diesem Auftrag gehört:
  auflisten und fragen.
- Sicherung in knoten/sicherung/ wie vor jeder Stufe.

Stufe 1: Anforderungen, Belege, Bibliothek
1. doku/Anforderungen.md ändern: Aufbau (vier Knoten), LED und Taster (JP2, JP3),
   Versorgung (Abschnitt E), Messen und Erweitern (J5 neu, R3 bis R8), Bauteilliste mit
   beiden Tabellen, Abnahme, Nicht-Ziele. Neue Festlegungen mit Datum 15.11.2026 und
   fortlaufenden Kennungen. Der Status bleibt „entwurf“.
2. Abnahme ergänzen:
   - Diodentest D1: Durchlass von J6-1 zum Netz 5V, gesperrt in Gegenrichtung.
   - Kein Durchgang zwischen 5V_EXT und GND.
   - J5 Pin für Pin: je Signal 330 Ω zwischen XIAO-Pin und J5-Pin, Pin 7 und 8 ohne
     Verbindung, Pin 9 an GND, Pin 10 an 3V3.
   - JP2 und JP3 gezogen: kein Durchgang zwischen LED1-Kathode und D0 sowie zwischen
     R2/S1 und D1.
   - Im Betrieb über J6 ohne USB: an Modul-K2-1 mindestens 4,5 V.
3. V0.1 als ersetzt kennzeichnen: README.md (Tabelle Stand), knoten/reports/ABNAHME.md
   und ein Warnhinweis am Anfang von doku/Fertigung-Bestellung.md: „Stand V0.1, ungültig.
   Nicht bestellen. Wird nach der Gegenprüfung von V0.2 neu geschrieben.“ Den übrigen
   Text der Anleitung nicht ändern. Das alte ZIP bleibt im Git-Verlauf.
4. Belege mit Seite, Datei in knoten/referenzen/ und Zeile in QUELLEN.csv. Liegt ein
   Datenblatt schon in doku/datenblaetter/, nimm es von dort.
   a) Wannenstecker 2x5, Raster 2,54 mm, gerade: Bohrplan, Körpermaß, Lage von Pin 1 und
      Nase, Zählweise an Stecker und Flachbandkabel. Der Nutzer hat die Stecker schon,
      der Typ ist nicht bekannt. Nimm das Datenblatt eines gängigen Typs als Beleg und
      trag die Passprobe mit dem vorhandenen Teil unter „Am realen Bauteil zu prüfen“ ein.
   b) 1N5819: Gehäuse DO-41 mit Drahtdurchmesser, Sperrspannung, Durchlassspannung bei
      0,1 A und 0,5 A. Daraus die erwartete Spannung am CAN-Modul bei 5,0 V an J6.
   c) Seeed: Einspeisung am 5V-Pin nur über eine Diode; im Akkubetrieb keine Spannung am
      5V-Pin. Prüfe, ob die abgelegte Fassung Nr. 2 das enthält, sonst neu abrufen.
   d) Strom am Netz 5V je Knoten: XIAO mit WLAN und CAN-Modul aus den Datenblättern.
      Reichen D1 mit 1 A und 0,5 mm Leiterbahn?
   e) Stiftleiste 1x2 und Kurzschlussbrücke für JP2 und JP3.
   f) Widerstand 330 Ω in der Bauform von R1 und R2.
5. Bibliothek: neue Footprints als Kopien aus KiCad 10.0.8 wie bisher (nur Linienbreite
   im Druck 0,15 mm), jeweils in der Bibliothek, die zum Footprint-Filter des Symbols
   passt. Vorschlag, gegen KiCad 10.0.8 zu prüfen:
   - J5: Connector_Generic:Conn_02x05_Odd_Even mit IDC-Header_2x05_P2.54mm_Vertical
     in Connector_CAN_Lernpruefstand
   - JP2, JP3: Connector:Conn_01x02_Pin mit PinHeader_1x02_P2.54mm_Vertical
     in Connector_CAN_Lernpruefstand
   - J6: wie J3
   - D1: Diode:1N5819 mit D_DO-41_SOD81_P10.16mm_Horizontal in CAN_Lernpruefstand
   - R3 bis R8: wie R1 und R2
   check_lib.py um die neuen Kopien erweitern. J1 und J2 nicht anfassen. Der Footprint
   PinSocket_1x06 des alten J5 entfällt, wenn ihn nichts mehr braucht. Nenne im Bericht,
   was du entfernst.
6. Druckvorlage 1:1 für die Auflegeprobe von J5 mit dem vorhandenen Wannenstecker.
Dann anhalten.

Stufe 2: Schaltplan
- Zuerst knoten/scripts/soll/verbindungen_soll.csv und bauteile_soll.csv aus dem
  Anforderungsdokument schreiben, dann gen_schematic.py ändern.
- ERC mit --severity-all: 0 Meldungen, auch keine Meldung footprint_filter.
- Netzlistenprüfung gegen die Sollwerte: 0 Abweichungen.
- NETZLISTE_VERGLEICH.md: V0.2 gegen V0.1. Erwartet sind nur diese Unterschiede:
  - J5 mit anderem Typ und zehn Pins, neue Netze zwischen R3 bis R8 und J5.
  - D0 und D1 zusätzlich an R3, R4, JP2 und JP3. Die Kathode von LED1 und der Knoten
    R2/S1 hängen nicht mehr direkt an D0 und D1.
  - Neu: R3 bis R8, JP2, JP3, J6, D1, Netz 5V_EXT. Kathode von D1 am Netz 5V, J6-2 an GND.
  Jeder andere Unterschied ist ein Fehler.
- Schaltplan-PDF mit Version V0.2 und festem Datum, nicht dem Datum des Laufs.
Dann anhalten.

Stufe 3: Platzierung
- Platine so klein wie sinnvoll, höchstens 100 x 100 mm, H1 bis H4 in den Ecken.
- J5 an einer Kante, das Flachbandkabel geht frei ab. Pin 1 und Nase im Druck markiert,
  Pinnamen am Stecker.
- J6 an einer Kante, Leitereinführung zur Kante. Druck: „5V EXT“, „+“ an Pin 1, „GND“ an
  Pin 2. J6 sitzt getrennt von J3 und ist nicht mit J3 zu verwechseln.
- D1 neben J6, Kathodenring im Druck.
- JP2 bei LED1, JP3 bei S1, Druck „JP2 LED“ und „JP3 S1“.
- R3 bis R8 bei J5 in Pinreihenfolge.
- Unverändert: keine Bauteile unter XIAO und CAN-Modul; USB-Kante, Modul-K3, Modul-JP1,
  BOOT und RESET bleiben erreichbar.
- Druck: Version V0.2 und festes Datum.
- DRC, Platzierungsprüfung, 1:1-PDF mit 50-mm-Linie.
Dann anhalten.

Stufe 4: Routing
- Neuer Freerouting-Lauf mit den bisherigen Regeln. Der alte SES-Bezugsstand gilt nicht
  mehr.
- GND-Fläche unten wie bisher. DRC: 0 Verstöße, 0 unverbunden. Leiterbahnen nur in 0,25
  und 0,5 mm.
- Prüfskripte, die gegen den freigegebenen Stand V0.1 vergleichen, auf V0.2 umstellen.
  Nenne im Bericht je Skript den neuen Bezug.
Dann anhalten.

Stufe 5: Fertigungsdaten
- Neues ZIP mit SHA-256 in knoten/fertigung/, zurückgelesen und geprüft wie bei V0.1.
- Bestellunterlagen neu: Bestellblatt, Bestellliste für 1 und für 4 Knoten mit den neuen
  Teilen, Bestückungsplan 1:1, Bestückung mit Polung von D1 und LED1.
- knoten/reports/ABNAHME.md und README.md auf den Stand V0.2.
Dann anhalten. Keine Fertigungsfreigabe: Sie kommt erst nach der unabhängigen
Gegenprüfung des neuen ZIP außerhalb des Projekts und nach der Passprobe des Nutzers.

REGELN
- Du bestellst nichts, lädst nichts hoch und pushst nicht.
- Schreiben darfst du in knoten/, in doku/Anforderungen.md, in README.md und den einen
  Warnhinweis in doku/Fertigung-Bestellung.md. Alles andere liest du nur: doku/schaltplan/,
  doku/liste.md, firmware/, aktor/, bms/, dashboard/, sensor/. CLAUDE.md gilt weiter.
- Keine Installation. Herunterladen darfst du nur Herstellerdatenblätter für die neuen
  Bauteile, das ist hiermit freigegeben. Blockt eine Seite automatische Abrufe: nicht
  umgehen, sondern melden.
- sudo führt der Nutzer selbst aus.
- Committen erst nach der Freigabe einer Stufe, ein Commit je Stufe.
- Fehlt ein Beleg, steht dort „offen“. Annahmen sind als Annahme gekennzeichnet.
- Dokumente nach den Schreib- und Satzregeln des Projekts.

BERICHT JE STUFE
Zuerst das Ergebnis in einem Satz. Dann die Prüfungen als Tabelle, die Abweichungen, die
offenen Entscheidungen und die geänderten Dateien. Nenne am Ende die Dateien, die der
Nutzer zur unabhängigen Gegenprüfung weitergeben soll.
