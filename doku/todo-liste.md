---
titel: CAN-Lernprüfstand – Todo-Liste
typ: todo
tags: [can-lernpruefstand, todo, can, vier-knoten]
verwandt: [can_botschaften_vier_knoten, liste, Anforderungen]
status: offen
datum: 2026-11-21
---

# CAN-Lernprüfstand – Todo-Liste

Aufgaben, die als Nächstes anstehen. Weitere offene Punkte stehen in den Fachdokumenten, siehe „Offene Punkte an anderer Stelle“. Dort werden sie abgehakt, nicht hier.

## 1. CAN im Vier-Knoten-Aufbau

Grundlage: `doku/can_botschaften_vier_knoten.md` (Vorschlag vom 21.11.2026) und der Plan `doku/schaltplan/CAN_Lernpruefstand_4x_Knoten_16x9.svg`.

### 1.1 Kennungen und Takte festlegen (erledigt: Festlegung A6, Nutzer, 21.11.2026)

- [x] Bitrate bestätigen: Classic CAN, \qty{500}{\kilo\bit\per\second}, 11-Bit-Kennungen, 8 Byte.
- [x] Kennungen bestätigen: 0x040 Stopp, 0x180 BMS, 0x200 Sollwerte, 0x280 Istzustand Aktor, 0x300 BMS (bis 21.11.2026 Sensor), 0x310 Sensor, 0x700+n Lebenszeichen, 0x7E0+n und 0x7E8+n Diagnose.
- [x] Takte bestätigen: \qty{100}{\milli\second} für 0x040 bis 0x310, \qty{1}{\second} für 0x700+n, Stopp und Taster S1 zusätzlich bei Änderung.
- [x] Zeitüberwachung im Dashboard festlegen: Knoten gilt nach drei fehlenden Lebenszeichen (\qty{3}{\second}) als abwesend.
- [x] Festlegungen in `doku/Anforderungen.md` übernehmen (neuer Abschnitt „CAN-Botschaften“), Status von `can_botschaften_vier_knoten.md` auf „festgelegt“ setzen.

### 1.2 Reaktion des Aktors, wenn 0x300 ausbleibt (erledigt: Möglichkeit A, Nutzer, 21.11.2026)

Ohne 0x300 sieht der Aktor den Strom an J22 nicht, die Abschaltung über \qty{8}{\ampere} wirkt dann nicht. F21 mit \qty{10}{\ampere} schützt nur die Leitungen.

| Möglichkeit | Verhalten nach \qty{300}{\milli\second} ohne 0x300    | Folge                                                                                                                                    |
|-------------|-------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------|
| A (ja)      | alle Ausgänge aus, wie bei fehlender 0x040 oder 0x200 | eine Regel für alle Zeitüberwachungen; fällt die Strommessung aus, steht der Aufbau                                                      |
| B           | nur H4 und Relais aus, Brücke läuft weiter            | Brücke allein bleibt meist unter 8 A (Motor \qty{0,33}{\ampere}, Lampe 21 W etwa \qty{1,75}{\ampere}); unbelegt für andere Lasten an J23 |
| C           | weiterlaufen, Fehler in 0x280 melden                  | Last an J22 unüberwacht bis zum Auslösen von F21                                                                                         |

- [x] Möglichkeit wählen, in `can_botschaften_vier_knoten.md` (Abschnitt „Regeln“) und im Plan (`gen_vier_knoten.py`, Hinweise und `meta['can']`) eintragen.
- [x] Im Istzustand 0x280 ein Fehlerbit „Strommessung fehlt“ vorsehen.

### 1.3 DBC anlegen (angelegt 21.11.2026)

- [x] Ort und Name: `firmware/can_4k/pruefstand_4k.dbc`, außerhalb von `src/`, damit die Laborfirmware den Code nicht mit übersetzt; Knoten `BMS`, `SENSOR`, `AKTOR`, `DASHBOARD`.
- [x] Signale je Botschaft mit Bitlage, Faktor, Einheit und Wertebereich als Vorschlag in der DBC, Schreibweise wie `lab_can.dbc` (Botschaften UPPER_SNAKE, Signale lower_snake, Intel).
- [ ] Signale und Bitlage bestätigen (Entscheidung Nutzer).
  - 0x180: Spannung, Strom (mit Vorzeichen), Ladezustand, Fehlerbits des JBD SP04S010A (U11, seit 21.11.2026 statt Daly R05J)
  - 0x200: Richtung, PWM in Prozent, Relais, Zähler
  - 0x280: Ausgänge, Relais, RÜCK, Fehlerbits, Echo des Zählers aus 0x200
  - 0x300 (BMS-Knoten seit 21.11.2026): Strom J22, Spannung
  - 0x310: dunkel, Helligkeit, Abstand mit Zähler, Drehzahl, Raumtemperatur
  - 0x700+n: Zähler, Softwarestand (Bau-Kennung), Taster S1
- [x] Attribute eingetragen: `GenMsgCycleTime`, `GenMsgSendType`, `GenMsgDelayTime` (\qty{10}{\milli\second}), versetzte `GenMsgStartDelayTime`.
- [x] Prüfwerkzeug `firmware/tools/can_4k.py` (neun Schritte, Sollwerte von Hand aus A6, einmal rot geprüft): strict laden, keine Kennung aus `lab_can.dbc` und 0x7AA/0x7AB, keine Überlappung, Hin- und Rückumwandlung, Buslast.
- [x] Generat `firmware/can_4k/generiert/` mit cantools, Ziele `make can-4k` und `make can-4k-pruefen`; `make test` prüft den Katalog mit.
- [x] Kennungen, Sender und Takte der DBC gegen Festlegung A6 geprüft (Schritt 2 der Prüfung); Dokument und Plan tragen dieselbe Tabelle.

### 1.4 Sonst offen zu CAN

- [ ] BMS 0x180 alle \qty{100}{\milli\second}: Antwortzeit des JBD-UART klären (9600 Bd, 8N1 laut Datenblatt A01), JBD-Protokoll im Projekt ablegen.
- [ ] Packgrenze \qty{8}{\ampere} gilt für J22 und den Eingang von U14 zusammen (Klarstellung Nutzer, 21.11.2026). Die Abschaltung im Aktor über \qty{8}{\ampere} an J22 rechnet U14 nicht ein; bei voll belastetem U14 bleiben für J22 etwa \qty{6,7}{\ampere}. Schwelle in der Firmware prüfen.
- [ ] Firmware für die vier Knoten: noch nicht begonnen.

## 2. Leiterplatten bei JLCPCB bestellen (Knotenplatine V0.2)

Anleitung Schritt für Schritt: `doku/bestellung/knoten_v0.2/Anleitung-Bestellung.md`. **Fertigungsfreigabe vom Nutzer am 21.11.2026** für genau diese Datei:

| Angabe        | Wert                                                               |
|---------------|--------------------------------------------------------------------|
| Datei         | `knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip`, 60 556 Byte      |
| SHA-256       | `4109d8400688d6d797f4812a5bcfb0bbbf4873059c285854f10fb4e3cdd4a910` |
| Kontrollwerte | 2 Lagen, 43,11 mm × 92,55 mm, FR-4, 1,6 mm, 1 oz, 5 Stück          |
| Bestellblatt  | `knoten/fertigung/BESTELLBLATT_JLCPCB.md`                          |

### 2.1 Vor der Freigabe (erledigt 21.11.2026)

- [x] A4 Passprobe 1:1 der Platine bestanden (Nutzer, 21.11.2026).
- [x] A5, A6 Bestückungsdruck eindeutig (Urteil des Nutzers, 21.11.2026).
- [x] V1 Passprobe J5 bestanden (Nutzer, 21.11.2026).
- [x] Z6 Sichtprüfung der Gerber-Daten in GerbView (Nutzer, 21.11.2026).
- [x] Z4 Sperrflächen, Schraube DIN 84, Strom des Moduls festgelegt (Nutzer, 21.11.2026); Isolierkörperhöhe bleibt offen (D6).

### 2.2 Fertigungsfreigabe (erledigt 21.11.2026)

- [x] Freigabe erteilt (Nutzer, 21.11.2026), Prüfsumme der ZIP verglichen.
- [x] Eingetragen in `knoten/reports/ABNAHME.md` und `doku/Anforderungen.md`; Bestellblatt mit `gen_bestellunterlagen.py` neu erzeugt, ZIP unverändert.
- [x] `doku/Fertigung-Bestellung.md` (Stand V0.1) entfernt, ersetzt durch `doku/Anleitung-Bestellung.md` (seit 21.11.2026 `doku/bestellung/knoten_v0.2/`).

### 2.3 Bestellung (erledigt 21.11.2026; Nutzer, auf jlcpcb.com; Anleitung Abschnitt 1)

- [x] Prüfsumme vergleichen, ZIP hochladen.
- [x] JLCDFM-Prüfung: nur bekannte Stellen (H1) und Warnungen innerhalb der Festlegungen (`ABNAHME.md`, Z10).
- [x] Erkennung prüfen: 2 Lagen, 43,11 mm × 92,55 mm.
- [x] Vorschau im Gerber-Viewer mit `knoten/reports/Fertigung_Gerber_rueckgelesen.pdf` verglichen: gleich, 80 PTH und 6 NPTH (`ABNAHME.md`, Z11).
- [x] Festgelegte Optionen eingestellt, frei wählbare gewählt: Grün, Bleifreies HASL, Confirm Production file „Yes“ (`ABNAHME.md`, Z12).
- [x] Bestellt am 21.11.2026, 15:49: Auftrag W2026112122495327, Position Y2-2721904A, 17,84 € gesamt, Versand EuroPacket (laut Kaufvertrag DDP); in der Anleitung (Abschnitt 1.6) und in `ABNAHME.md` (Z13) eingetragen.

### 2.4 Nach der Bestellung (`ABNAHME.md`, Z13)

- [ ] Produktionsdaten bestätigen: JLCPCB legt die umgesetzten Daten vor („Confirm Production file“). Vor der Bestätigung Bildschirmfoto an Claude zur Prüfung; nichts an den Daten ändern lassen, ohne den Grund zu kennen.
- [ ] Zustellung: Verlangt der Zusteller Zoll oder eine Gebühr, zuerst bei JLCPCB nachfragen und auf den Kaufvertrag (Handelsart DDP) verweisen.
- [ ] Lieferdatum in der Anleitung (Abschnitt 1.6, „Lieferung am“) eintragen.

### 2.5 Bauteile bestellen (Anleitung Abschnitt 2)

- [ ] Knotenplatinen nach `knoten/fertigung/bestellliste_4_knoten.csv`, Bezeichnungen im Warenkorb verglichen.
- [ ] Aktor, Sensor, BMS und Zubehör nach `doku/liste.md`, Abschnitt „Noch zu kaufen“.
- [ ] Unterlegscheibe für Modul-H2 nach der Messung D6 (Bezug offen).

### 2.6 Nach der Lieferung (Anleitung Abschnitt 3)

- [ ] Wareneingang nach Anleitung Abschnitt 3.1: 5 Platinen, Maße 43,11 mm × 92,55 mm, Dicke 1,44 bis 1,76 mm, Sichtprüfung (Druck oben lesbar, Unterseite ohne Druck, Bohrungen offen, Kupfer ohne Kratzer).
- [ ] Bestückt nach `knoten/fertigung/BESTUECKUNG.md`.
- [ ] Prüfungen aus `knoten/reports/ABNAHME.md` eingetragen.

## Offene Punkte an anderer Stelle

| Datei                                          | Inhalt                                                                                                                                                        | Stand 21.11.2026 |
|------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------|
| `doku/liste.md`, „Offene Punkte“               | Bauteile, Messungen am Aufbau, F21, F22, Kühlkörper, UART des BMS                                                                                             | 29 offen         |
| `doku/can_botschaften_vier_knoten.md`, „Offen“ | Signale bestätigen, Zeiten des JBD-UART                                                                                                                       | 2 offen          |
| `doku/Anforderungen.md`                        | Knotenplatine, Festlegungen und Prüfungen                                                                                                                     | 37 offen         |
| `knoten/reports/ABNAHME.md`                    | Fertigungsfreigabe erteilt und bestellt (21.11.2026); offen: Bestätigung der Produktionsdaten, Zustellung (Z13), Prüfungen nach dem Löten und am Bauteil (B, C, D, V2 bis V13), Bezugsquellen (Z2, Z3), Isolierkörperhöhe (D6) | siehe Datei      |
