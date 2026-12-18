---
titel: CAN-Lernprüfstand – Bestellung für vier Knotenplatinen V0.2
typ: bauteilliste
tags: [can-lernpruefstand, knotenplatine, bauteile, bestellung]
verwandt: [liste, links, Fertigung-Bestellung]
status: entwurf
datum: 2026-11-21
---

# CAN-Lernprüfstand – Bestellung für vier Knotenplatinen V0.2

Die Notiz nennt alles, was vier bestückte Knotenplatinen V0.2 brauchen, und rechnet die Kosten mit Versand. Grundlage sind der Schaltplan V0.2 vom 21.11.2026, `liste.md`, `links.md` und die Grundbestückung aus der Bestellliste der Knotenplatine (Stand Chat vom 15.11.2026).

Preise und Lieferbarkeit: am 21.11.2026 in den Shops nachgesehen (Claude im Chat). Alle Beträge in Euro mit Mehrwertsteuer. Die Leiterplatten sind seit dem 21.11.2026 bestellt, ihr Betrag stammt aus der Rechnung von JLCPCB. Für die Bauteile gilt, was Warenkorb und Kasse am Bestelltag zeigen.

## Ergebnis

- **Gesamtkosten:** rund 85 Euro für vier Knoten, das sind etwa 21 Euro je Knoten. XIAO und zwei CAN-Module sind vorhanden und nicht eingerechnet.
- **Zwei Bestellungen genügen:** JLCPCB für die Leiterplatten (17,84 Euro laut Rechnung), Reichelt für alle Bauteile (61,44 Euro Ware und 5,95 Euro Versand).
- **Reichelt-Liste:** Alle zwölf Artikel stehen mit Menge in der öffentlichen Liste [Knotenplatine V0.2](https://www.reichelt.de/my/2410305).
- **Größter Posten:** die zwei fehlenden CAN-Module mit zusammen 31,98 Euro bei Reichelt. Schneller lieferbar sind sie bei BerryBase für 39,45 Euro mit Versand.
- **Drei Teile sind bei Reichelt am 21.11.2026 nicht ab Lager:** CAN-Modul, Taster S1 und die Klemme für J3 und J6.

## Bedarf für vier Platinen

| Bez.        | Bauteil              | Typ, Wert                                  | Menge | Bezug                  |
|-------------|----------------------|--------------------------------------------|-------|------------------------|
| –           | Leiterplatte V0.2    | 2 Lagen, \qty{43,11}{\milli\metre} mal \qty{92,55}{\milli\metre} | 4     | kaufen, JLCPCB liefert 5 |
| –           | Mikrocontroller      | Seeed XIAO ESP32-S3                        | 4     | vorhanden              |
| –           | CAN-Modul            | DEBO CAN MCP2518                           | 4     | 2 vorhanden, 2 kaufen  |
| J1          | Buchsenleiste 1x7    | MPE 094-1-007, Aufnahme XIAO               | 8     | kaufen                 |
| J2          | Buchsenleiste 1x6    | MPE 094-1-006, Aufnahme CAN-Modul          | 8     | kaufen                 |
| J3          | Klemme 2-polig       | Phoenix MKDS 1,5/2-5,08, GND               | 4     | kaufen                 |
| J6          | Klemme 2-polig       | Phoenix MKDS 1,5/2-5,08, 5V_EXT und GND    | 4     | kaufen                 |
| J4          | Stiftleiste 1x6      | Messleiste, MPE 087-1-006                  | 4     | kaufen                 |
| J5          | Wannenstecker 2x5    | Raster \qty{2,54}{\milli\metre}            | 4     | vorhanden              |
| JP2 bis JP4 | Stiftleiste 1x2      | MPE 087-1-002                              | 12    | vorhanden              |
| –           | Jumper               | MPE 149, für JP2 bis JP4                   | 12    | kaufen                 |
| R1          | Widerstand           | \qty{3,9}{\kilo\ohm}                       | 4     | Sortiment              |
| R2          | Widerstand           | \qty{10}{\kilo\ohm}                        | 4     | Sortiment              |
| R3 bis R8   | Widerstand           | \qty{330}{\ohm}                            | 24    | 20 Sortiment, 4 kaufen |
| LED1        | LED \qty{3}{\milli\metre}, rot | Kingbright L-7104SURDK           | 4     | kaufen                 |
| S1          | Taster               | Omron B3F-1002                             | 4     | kaufen                 |
| D1          | Schottky-Diode       | 1N5817                                     | 4     | kaufen                 |
| TP1         | Messöse              | Keystone 5011 oder Drahtbügel              | 4     | Drahtbügel             |
| H1 bis H4   | Distanzhülse M3 x 10 | DI 10MM, Füße                              | 16    | kaufen                 |
| –           | Schraube M3 x 6      | Zylinderkopf mit Schlitz, DIN 84           | 16    | kaufen                 |
| Modul-H2    | Hülse, Scheibe, 2 Schrauben | optional (Anforderungen F5)         | 4, 4, 8 | optional             |

Annahmen in dieser Tabelle:

- **Grundbestückung:** J1 bis J4, LED1, S1, TP1, Hülsen und Schrauben stehen hier für vier Platinen als „kaufen“. Liegen die Teile für zwei Knoten aus der früheren Bestellliste schon bereit, halbieren sich diese Zeilen.
- **J4:** Die Bestellliste der Knotenplatine lag im Chat nicht vor. Die Stiftleiste steht mit MPE 087-1-006 aus derselben Reihe wie JP2 bis JP4 (Annahme).
- **Sortiment:** R1, R2 und 20 der 24 Widerstände mit \qty{330}{\ohm} kommen laut `liste.md` aus dem Sortiment. Vor dem Bestücken Körperlänge und Drahtdurchmesser messen. Passen sie nicht, kosten alle 32 Widerstände als METALL-Typ bei Reichelt zusammen unter 2 Euro.

## Bestellung 1: Leiterplatten bei JLCPCB

Bestellt am 21.11.2026: fünf Leiterplatten, die kleinste Menge, Versand mit EuroPacket. Die Beträge stammen aus der Rechnung von JLCPCB.

| Posten                                    | Betrag    | Stand                    |
|-------------------------------------------|-----------|--------------------------|
| 5 Leiterplatten, 2 Lagen, je 1,14         | 5,69      | Rechnung vom 21.11.2026  |
| Versand EuroPacket                        | 8,79      | Rechnung                 |
| Service und Abwicklung                    | 0,51      | Rechnung                 |
| Zwischensumme                             | 14,99     | Rechnung                 |
| Mehrwertsteuer \qty{19}{\percent}         | 2,85      | Rechnung                 |
| **Gesamtsumme**                           | **17,84** | Rechnung                 |

- **Lieferzeit:** 2 Tage Fertigung, danach nennt der Preisrechner von JLCPCB für EuroPacket 4 bis 7 Werktage. Die Platinen sind damit etwa zwischen dem 30.11. und 4.12.2026 da (Schätzung).

> [!warning] Zoll kann bei der Zustellung dazukommen
>
> Auf der Rechnung steht die Mehrwertsteuer, aber kein Zoll. Seit dem 1.7.2026 fallen für private Sendungen in die EU 3 Euro Zoll je Position an (JLCPCB, Stand 29.6.2026). Läuft die Sendung über IOSS, zieht JLCPCB nur die Mehrwertsteuer ein. Den Zoll zahlt dann der Empfänger bei der Einfuhr.
>
> - Offen ist, ob EuroPacket den Zoll bei der Zustellung kassiert und ob eine Gebühr des Paketdienstes dazukommt.
> - Den Betrag nach der Lieferung hier nachtragen.

## Bestellung 2: Bauteile bei Reichelt

Die Mengen enthalten eine kleine Reserve für Teile, die beim Löten leiden oder verloren gehen. Alle zwölf Artikel stehen mit diesen Mengen in der öffentlichen Reichelt-Liste [Knotenplatine V0.2](https://www.reichelt.de/my/2410305), angelegt am 21.11.2026. Ob der Link ohne Anmeldung aufgeht, ist nicht getestet.

| Teil                     | Artikel-Nr.      | Menge  | Einzelpreis | Summe | Lager am 21.11.2026             |
|--------------------------|------------------|--------|-------------|-------|---------------------------------|
| CAN-Modul                | DEBO CAN MCP2518 | 2      | 15,99       | 31,98 | lieferbar ab 7.12.2026          |
| Buchsenleiste 1x7, J1    | MPE 094-1-007    | 9      | 0,31        | 2,79  | ab Lager                        |
| Buchsenleiste 1x6, J2    | MPE 094-1-006    | 9      | 0,27        | 2,43  | ab Lager                        |
| Stiftleiste 1x6, J4      | MPE 087-1-006    | 5      | 0,15        | 0,75  | ab Lager                        |
| Klemme, J3 und J6        | MKDS 1,5 2 5,08  | 8      | 0,98        | 7,84  | nicht bestellbar, erwartet seit 20.11.2026 |
| Jumper, JP2 bis JP4      | MPE 149-2-002-F0 | 15     | 0,05        | 0,75  | ab Lager                        |
| Diode D1                 | 1N 5817          | 6      | 0,05        | 0,30  | ab Lager                        |
| Taster S1                | OMR B3F-1002     | 5      | 0,32        | 1,60  | lieferbar ab 27.11.2026         |
| LED1                     | KBT L-7104SURDK  | 6      | 0,15        | 0,90  | ab Lager                        |
| \qty{330}{\ohm}, R3 bis R8 | METALL 330     | 10     | 0,035       | 0,35  | ab Lager, Staffelpreis ab 10    |
| Distanzhülse M3 x 10     | DI 10MM          | 20     | 0,175       | 3,50  | ab Lager, Aktionspreis          |
| Schrauben M3 x 6         | SP M3X6          | 1 Pack | 8,25        | 8,25  | ab Lager, 100 Stück, Polyamid   |
| **Summe Ware**           |                  |        |             | **61,44** |                             |
| Versand DHL, bis 10 kg   |                  |        |             | 5,95  | DPD kostet 7,95                 |
| **Summe Reichelt**       |                  |        |             | **67,39** |                             |

Ohne Reserve, also mit genau den Mengen aus der Bedarfstabelle, kostet die Ware 59,07 Euro.

Hinweise zu einzelnen Zeilen:

- **Nicht lieferbare Artikel:** Für CAN-Modul, Taster und Klemme nimmt der Warenkorb noch keine Menge an. In der Reichelt-Liste stehen sie mit 2, 5 und 8 Stück.
- **CAN-Modul:** `liste.md` und `links.md` nennen noch „lieferbar ab 23.11.2026“. Der Shop zeigt am 21.11.2026 den 7.12.2026. Schnellere Quellen stehen im Abschnitt „CAN-Modul: andere Bezugsquellen“.
- **Klemme:** Der Termin 20.11.2026 ist überschritten, im Shop steht nur „Nachricht bei Verfügbarkeit“. Ersatzquelle für dieselbe Klemme ist Bürklin mit 1,31 Euro je Stück (Suchtreffer, Versand nicht geprüft).
- **Schrauben:** SP M3X6 sind Kunststoffschrauben von Würth in der Form DIN 84. Metallschrauben M3 x 6 mit Zylinderkopf fand die Suche bei Reichelt nicht. Liegen passende Schrauben in der Werkstatt, entfallen 8,25 Euro. Der Kopf darf höchstens \qty{5,5}{\milli\metre} Durchmesser haben, damit er im Freiraum von \qty{2,89}{\milli\metre} um H1 bis H4 bleibt. Andere Kopfformen vorher messen.
- **Jumper:** Die Bestellnummer ist im Projekt nicht festgelegt. Gewählt ist die geschlossene Ausführung in Schwarz (Vorschlag). Für JP4 gibt es den Jumper mit Grifflasche, MPE 149-4-002-F0 für 0,11 Euro. Er lässt sich vor dem Anstecken des USB-Kabels leichter ziehen (Vorschlag).
- **Hülsen:** 16 Stück für die Füße, 4 für die optionale Abstützung an Modul-H2. Der Shop zeigt 0,18 Euro je Stück, der Warenkorb rechnet für 20 Stück 3,50 Euro.
- **TP1:** Die Messöse Keystone 5011 gibt es bei DigiKey. Für vier Stück lohnt der Versand nicht. Ersatz ist ein Bügel aus blankem Draht im Loch von TP1, wie in der Anleitung vom 15.11.2026.

Nur bei Bedarf dazulegen:

| Teil                         | Artikel-Nr.   | Preis | Wann                                         |
|------------------------------|---------------|-------|----------------------------------------------|
| Unterlegscheiben M3, 100 Stück | CIMCO 192600 | 2,19  | für Modul-H2, erst nach dem Messen           |
| Wannenstecker 2x5            | WSL 10G       | 0,14  | falls keine vier Stück vorhanden sind        |
| Stiftleiste 1x2              | MPE 087-1-002 | 0,06  | falls die vorhandenen nicht passen (Suchtreffer) |

Unterlegscheiben: Der Shop nennt für CIMCO 192600 nur den Außendurchmesser \qty{7}{\milli\metre}, die Dicke fehlt. Scheiben nach DIN 125 sind bei M3 \qty{0,5}{\milli\metre} dick. Der Plan verlangt \qty{1,0}{\milli\metre}, das wären zwei Scheiben übereinander (Vorschlag). Erst nach der Messung der Höhe der Modul-Stiftleiste entscheiden (offen, D6).

### CAN-Modul: andere Bezugsquellen

Alle Angebote sind dasselbe Board von Soldered mit der Herstellernummer 333020. Die Summe gilt für zwei Stück, Stand 21.11.2026.

| Händler   | Einzelpreis | Versand                    | Summe              | Lager                   |
|-----------|-------------|----------------------------|--------------------|-------------------------|
| Reichelt  | 15,99       | im Paket der Bauteile      | 31,98              | lieferbar ab 7.12.2026  |
| BerryBase | 17,25       | 4,95 mit DHL               | 39,45              | 10 Stück, 1 bis 3 Tage  |
| Soldered  | 17,95       | erst an der Kasse sichtbar | 35,90 plus Versand | 97 Stück                |
| Amazon    | 25,97       | nicht geprüft              | 51,94              | 11 Stück                |

- **Wenn Warten geht:** Reichelt ist am günstigsten und braucht keinen eigenen Versand. Zwei Module sind vorhanden, die ersten beiden Knoten lassen sich vorher aufbauen. Der Termin ist schon einmal vom 23.11. auf den 7.12.2026 gerutscht.
- **Wenn es schneller gehen soll:** BerryBase, das kostet 7,47 Euro mehr als Reichelt. Dann das CAN-Modul aus der Reichelt-Liste nehmen.
- **Soldered direkt:** lohnt nur, wenn der Versand unter 3,55 Euro liegt. Ob die 17,95 Euro die Mehrwertsteuer enthalten, sagt die Shopseite nicht.
- **Amazon:** mit knapp 20 Euro Aufpreis die teuerste Quelle.

## Versand sparen

1. Alle Bauteile in einen Warenkorb bei Reichelt legen. Ein Paket kostet 5,95 Euro, gleich wie viel darin liegt.
2. Die Reichelt-Teile für Aktorplatine und Sensorknoten aus `liste.md`, Abschnitt „Noch zu kaufen“, in denselben Warenkorb legen. Der Versand bleibt bei 5,95 Euro.
3. Bei Reichelt erst bestellen, wenn Taster und Klemme lieferbar sind, voraussichtlich ab 27.11.2026. Mit dem CAN-Modul von Reichelt wird es der 7.12.2026. Die Leiterplatten kommen etwa zwischen dem 30.11. und 4.12.2026. Wie Reichelt Teillieferungen berechnet, ist nicht geprüft.
4. TP1 als Drahtbügel ausführen. Für DigiKey nennt der Stand vom 15.11.2026 18 Euro Versand unter 50 Euro Bestellwert (nicht neu geprüft).
5. Schrauben M3 x 6 aus dem Bestand nehmen, wenn der Kopf passt.
6. BerryBase, Soldered und Bürklin nur nutzen, wenn der Termin drängt. Jede weitere Quelle bringt eigenen Versand, bei BerryBase 4,95 Euro.

## Kosten zusammen

| Posten                                  | Betrag    |
|-----------------------------------------|-----------|
| JLCPCB, 5 Leiterplatten laut Rechnung   | 17,84     |
| Reichelt, Ware mit Reserve              | 61,44     |
| Reichelt, Versand                       | 5,95      |
| **Gesamt**                              | **85,23** |
| je Knoten                               | 21,31     |

- Ohne Reserve sind es 82,86 Euro.
- Mit Schrauben aus dem Bestand sinkt die Summe um 8,25 Euro.
- Mit den CAN-Modulen von BerryBase statt Reichelt steigt sie um 7,47 Euro.
- Ein möglicher Zoll von 3 Euro für die Leiterplatten ist nicht eingerechnet.

Nicht in dieser Rechnung, weil außerhalb der Platine: Wandler U14, Schalter S11, Stecker X15, Kabelbaum für \qty{5}{\volt}, Flachbandkabel, Busleitung und Zwillings-Aderendhülsen. Sie stehen in `liste.md`.

## Checkliste

- [x] JLCPCB: fünf Leiterplatten am 21.11.2026 bestellt, Versand mit EuroPacket.
- [x] Reichelt-Liste „Knotenplatine V0.2“ angelegt, öffentlich, alle zwölf Artikel mit Menge.
- [ ] Link der Reichelt-Liste in einem privaten Fenster testen.
- [ ] Nachsehen, ob Teile aus der früheren Bestellliste für zwei Knoten schon vorhanden sind.
- [ ] Vorhandene Teile zählen: 4 Wannenstecker, 12 Stiftleisten 1x2, 4 XIAO, 2 CAN-Module.
- [ ] Widerstände aus dem Sortiment messen: Körperlänge und Drahtdurchmesser, passend zu \qty{10,16}{\milli\metre} Lochabstand und \qty{0,8}{\milli\metre} Bohrung.
- [ ] Entscheiden: CAN-Modul bei Reichelt abwarten oder bei BerryBase bestellen.
- [ ] Reichelt: Lieferbarkeit von Taster und Klemme prüfen, dann die Liste in den Warenkorb legen und bestellen.
- [ ] Zoll für die Leiterplatten nach der Zustellung nachtragen.
- [ ] In `liste.md` und `links.md` den Liefertermin des CAN-Moduls auf den 7.12.2026 ändern.

## Quellen

- JLCPCB, Rechnung vom 21.11.2026 (`rechnung.pdf`)
- [Reichelt, Liste Knotenplatine V0.2](https://www.reichelt.de/my/2410305)
- [Reichelt, Versandkosten](https://www.reichelt.de/de/de/shop/service/-12_28)
- [Reichelt, DEBO CAN MCP2518](https://www.reichelt.de/de/de/shop/produkt/entwicklerboards_-_can-modul_mcp2518-376524)
- [JLCPCB, Preisrechner](https://cart.jlcpcb.com/quote)
- [JLCPCB, EU-Zollreform ab Juli 2026](https://jlcpcb.com/de/help/article/eu-customs-reform-faq)
- [BerryBase, Soldered CAN-Bus Breakout MCP2518FD](https://www.berrybase.de/en/soldered-can-bus-breakout-mcp2518fd-can-2.0b-can-fd-spi-schraubklemmen-2-7-5-v)
- [BerryBase, Versand und Zahlungsbedingungen](https://www.berrybase.de/footer/informationen/versand-und-zahlungsbedingungen/)
- [Soldered, CAN-Modul MCP2518FD](https://soldered.com/products/can-transceiver-mcp2518-board)
- [Soldered, Versandoptionen](https://soldered.com/de/pages/delivery-options)
- [Amazon, Soldered CAN Transceiver MCP2518 Board](https://www.amazon.de/Soldered-Transceiver-MCP2518-Board-333020/dp/B0FXYGQCCF)
- [Bürklin, Phoenix 1715721](https://www.buerklin.com/de/p/phoenix-contact/leiterplattenklemmen/1715721/63P4164/)
