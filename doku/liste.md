---
titel: CAN-Lernprüfstand – Bauteilliste Knoten, Aktor- und Sensorschaltung
typ: bauteilliste
tags: [can-lernpruefstand, knotenplatine, aktorplatine, sensorknoten, bauteile]
verwandt: [CAN-Lernpruefstand-Aktor-Anforderungen, Anleitung-Bestellung]
status: entwurf
datum: 2026-11-21
---

# CAN-Lernprüfstand – Bauteilliste Knoten, Aktor- und Sensorschaltung

Die Liste folgt den Schaltplänen vom 21.11.2026 in `doku/schaltplan/` und dem Leitungsverzeichnis `Leitungsverzeichnis.csv` daneben:

- `CAN-Lernpruefstand-Knotenplatine-V02-Schaltplan.svg` (Änderungen V0.2)
- `CAN-Lernpruefstand-Aktorplatine-Schaltplan.svg`
- `CAN-Lernpruefstand-Sensorknoten-Schaltplan.svg`
- `CAN-Lernpruefstand-Akku-BMS-Schaltplan.svg` (Akku, BMS, F21, Laden, UART)
- `CAN_Lernpruefstand_4x_Knoten_16x9.svg` (Busleitung, Belegung J5 je Knoten)

Mengen: vier Knotenplatinen (BMS, Sensor, Aktor, Dashboard), eine Aktorplatine, ein Sensorknoten. Die Grundbestückung der Knotenplatine aus V0.1 (Buchsenleisten, LED1, S1, J3, J4, TP1, Füße) steht in der Bestellliste der Knotenplatine. Hier stehen nur die Teile, die V0.2 dazubringt.

Spalte „Bezug“:

- vorhanden: liegt beim Nutzer (Angabe vom 15.11.2026).
- Sortiment: aus dem Widerstandssortiment, je 20 Stück, \qty{0,25}{\watt}.
- kaufen: noch zu beschaffen.

Spalte „Stand“:

- Beleg: aus Datenblatt oder Messung bestätigt. Liegt das Datenblatt nicht im Projekt, steht das beim Bauteil.
- Festlegung: vom Nutzer entschieden, Datum beim Bauteil. Ein Datenblatt steht dahinter nicht.
- Annahme: Wert oder Typ noch zu belegen, bei den Platinen in Stufe 1. Sonst steht beim Bauteil, was fehlt.
- Vorschlag: Typ frei wählbar, hier nur ein Beispiel.

## Knotenplatinen V0.2, vier Stück

| Bez.        | Wert, Typ                      | Bauteil                                       | Menge | Bezug     | Stand   |
|-------------|--------------------------------|-----------------------------------------------|-------|-----------|---------|
| –           | Seeed XIAO ESP32-S3            | Mikrocontroller                               | 4     | vorhanden | Beleg   |
| –           | DEBO CAN MCP2518               | CAN-Modul                                     | 2     | vorhanden | Beleg   |
| –           | DEBO CAN MCP2518               | CAN-Modul                                     | 2     | kaufen    | Beleg   |
| J5          | Wannenstecker 2x5              | Erweiterung, 10-polig                         | 4     | vorhanden | Annahme |
| –           | 10-adrig mit Pfostenbuchsen    | Flachbandkabel zu X21 und X41                 | 2     | vorhanden | Annahme |
| R3 bis R8   | \qty{330}{\ohm}                | Schutz in jeder Signalleitung von J5          | 24    | Sortiment | Annahme |
| JP2 bis JP4 | Stiftleiste 1x2, MPE 087-1-002 | Steckbrücke LED1, S1 und Einspeisung J6       | 12    | vorhanden | Annahme |
| –           | Kurzschlussbrücke MPE 149      | Jumper für JP2 bis JP4                        | 12    | kaufen    | Beleg   |
| J6          | Phoenix MKDS 1,5/2-5,08        | Einspeisung 5 V: 5V_EXT, GND                  | 4     | kaufen    | Beleg   |
| D1          | 1N5817                         | Schottky-Diode von J6 über JP4 an das 5V-Netz | 4     | kaufen    | Beleg   |

> [!warning] 330 Ohm reichen nicht
>
> Vier Knoten brauchen 24 Stück, das Sortiment hat 20. Am einfachsten vier Stück mitbestellen. Ausweg ohne Kauf: Der Dashboard-Knoten bekommt \qty{390}{\ohm} aus dem Sortiment, ein Kurzschluss bleibt dort bei etwa \qty{8,5}{\milli\ampere}. Der Aktorknoten darf die \qty{390}{\ohm} nicht bekommen: R38 ist mit \qty{330}{\ohm} in der Leitung D7 gerechnet. Im Entwurf der Platine bleibt der Wert \qty{330}{\ohm}.

Wannenstecker, J6, D1 und JP4 haben auf der Platine Platz: Die Platzierung aus Stufe 3 ergibt \qty{43,11}{\milli\metre} mal \qty{92,55}{\milli\metre} (17.11.2026, `knoten/reports/PLATZIERUNG.md`). Die zwölf Stiftleisten für JP2 bis JP4 sind vorhanden, auch die vier für JP4 (Angabe Nutzer, 17.11.2026). J6 ist dieselbe Klemme wie J3: Phoenix Contact MKDS 1,5/2-5,08, Artikel 1715721 (Festlegung F12 und Beleg Nr. 28 im Anforderungsdokument der Knotenplatine).

R3 bis R8: Der Wert \qty{330}{\ohm} ist festgelegt (F10 im Anforderungsdokument). Als Typ nennt der Entwurf Yageo MF0207 mit \qty{0,6}{\watt}, wie R1 und R2 (Beleg Nr. 21). Die Widerstände aus dem Sortiment haben \qty{0,25}{\watt}. Das reicht: Bei \qty{3,3}{\volt} fallen an \qty{330}{\ohm} höchstens etwa \qty{33}{\milli\watt} an. Der Stand „Annahme“ gilt ihrer Bauform, sie ist nicht belegt. Vor dem Bestücken Körperlänge und Drahtdurchmesser messen: Die Platine hat \qty{10,16}{\milli\metre} Lochabstand und Bohrungen mit \qty{0,8}{\milli\metre}.

JP2 bis JP4: Festgelegt sind die Stiftleiste MPE 087-1-002 und die Kurzschlussbrücke MPE 149 (F11 und F12, Belege Nr. 19 und Nr. 35). Der Stand „Annahme“ gilt den vorhandenen Stiftleisten, ihr Typ ist nicht bestimmt. Sie passen, wenn der Stift \qty{0,64}{\milli\metre} im Quadrat misst und das Raster \qty{2,54}{\milli\metre} beträgt. Die Platine bohrt \qty{1,0}{\milli\metre}.

Modul-H2: Hülse, Unterlegscheibe Ø \qty{7}{\milli\metre} und Schrauben stehen in der Bestellliste der Knotenplatine und gelten unverändert. Die Platine hält um Modul-H2 \qty{3,50}{\milli\metre} frei, gemessen ab Lochmitte beginnt unten die GND-Fläche bei \qty{3,50}{\milli\metre}, oben liegt das nächste Kupfer bei \qty{7,0}{\milli\metre} (21.11.2026). Die Abstände ab \qty{1,90}{\milli\metre} aus der Chat-Prüfung gehören zu Modul-H1, dort sitzt keine Hülse.

Über J6, D1 und JP4 bekommt jeder Knoten \qty{5,2}{\volt} vom Wandler U14. D1 sitzt mit der Anode an J6, die Kathode geht über die Steckbrücke JP4 an das 5V-Netz (5V-Pin des XIAO, VCC des CAN-Moduls). Die BAT-Pads des XIAO bleiben frei.

- JP4 gesteckt: Der Knoten läuft aus J6.
- JP4 gezogen: Der Knoten ist von J6 getrennt und läuft nur über USB. Vor dem Anstecken eines USB-Kabels wird JP4 gezogen (Entscheidung Nutzer, 15.11.2026).
- D1 allein hält nur die USB-Spannung vom Kabelbaum fern. Den Rechner schützt D1 nicht, siehe „Versorgung der Knoten mit 5 V“.
- An JP4 lässt sich der Strom des Knotens messen, das Multimeter im 10-A-Bereich statt des Jumpers. Das Messgerät ersetzt dabei JP4 im Stromweg. Bei \qty{5,05}{\volt} an J6 dürfen Messgerät und Leitungen zusammen höchstens etwa \qty{0,2}{\ohm} haben, sonst fehlt in der WLAN-Spitze die Spannung am CAN-Modul. Der Wert ist mit dem Rechenwert für die Leiterbahn gerechnet und liegt auf der sicheren Seite. Mit dem gerouteten Weg sind es etwa \qty{0,28}{\ohm}. Im Milliampere-Bereich liegt ein Multimeter meist darüber.

## Außerhalb der Platinen

| Bez.        | Wert, Typ                                                 | Bauteil                                      | Menge | Bezug     | Stand      |
|-------------|-----------------------------------------------------------|----------------------------------------------|-------|-----------|------------|
| BT1 bis BT3 | Samsung INR18650-35E                                      | Li-Ionen-Zelle                               | 3     | vorhanden | Beleg      |
| –           | Halter 3S                                                 | Zellenhalter für 18650                       | 1     | vorhanden | Vorschlag  |
| U11         | JBD SP04S010A, 3S Li-ion, \qty{20}{\ampere}, UART         | Batterieschutz, Common Port (C−)             | 1     | kaufen    | Beleg      |
| –           | Zellmesskabel 3S, Fühler RT11, Bluetooth, UART-Leitung    | JBD-Zubehör, Lieferumfang bestätigen         | 1     | kaufen    | Beleg      |
| U12, U13    | PC817, DIP-4                                              | Trennstufe für UART, Entwurfsoption          | 2     | kaufen    | Vorschlag  |
| F21         | \qty{10}{\ampere}                                         | Flachsicherung im Kabel BT3+ → J41, am Akku  | 1     | kaufen    | Festlegung |
| –           | fliegender Halter                                         | Sicherungshalter für F21, im Kabel           | 1     | vorhanden | Festlegung |
| –           | ENERpower FY1261000, \qty{12,6}{\volt}, \qty{1}{\ampere}  | Ladegerät 3S Li-Ion, DC 5,5 × 2,1 mm         | 1     | kaufen    | Beleg      |
| –           | DC5521-Buchse auf XT60-Male                               | Ladeadapter, Polung vor Gebrauch messen      | 1     | kaufen    | Vorschlag  |
| X13         | XT60-Female                                               | Ladebuchse: + an J12 (CHG+), − an P−         | 1     | vorhanden | Vorschlag  |
| U14         | Pololu D30V30MAS (Art. 4875), auf 5,2 V, 2 A Last         | Versorgung der vier Knoten                   | 1     | kaufen    | Beleg      |
| S11         | Kippschalter Mini On-Off, 12 V/8 A                        | schaltet P_SW an U14, auf der BMS-Platine    | 1     | kaufen    | Festlegung |
| –           | Kabelbaum 5 V                                             | von J13 über X15 an J6 der vier Knoten       | 1     | vorhanden | Annahme    |
| X15         | DEUTSCH DTM 2-polig, Set Kalitec KALI-1402                | Steckverbindung in der Zuleitung zu jedem J6 | 4     | kaufen    | Annahme    |

F21: \qty{10}{\ampere} statt \qty{7,5}{\ampere} (Festlegung Nutzer, 21.11.2026). Die vorhandene Sicherung mit \qty{7,5}{\ampere} reicht für die Dauerlast von \qty{8}{\ampere} an J22 nicht. Den vorhandenen fliegenden Halter auf \qty{10}{\ampere} prüfen. F21 schützt die Leitungen, nicht die Zellen: Die INR18650-35E sind für \qty{8}{\ampere} dauernd angegeben. In 3S1P gilt das für den ganzen Pack, also für J22 und den Eingangsstrom von U14 zusammen (Klarstellung Nutzer, 21.11.2026). U14 zieht bei voller Last (\qty{10,4}{\watt}, angenommen \qty{90}{\percent}, \qty{9,0}{\volt} am Eingang) \qty{1,28}{\ampere}, für J22 bleiben dann höchstens etwa \qty{6,7}{\ampere}. Die \qty{8}{\ampere} an J22 betreffen nur den Aktorzweig. Alle Leitungen hinter F21 werden für \qty{10}{\ampere} ausgelegt: P+ über J41 und J42 bis J22 und der Rückleiter mindestens \qty{1,0}{\milli\metre\squared}, besser \qty{1,5}{\milli\metre\squared}. F21 sitzt im fliegenden Halter im Kabel vom Pluspol BT3 zu J41 der BMS-Platine, so dicht wie möglich am Akku (Entscheidung Nutzer, 21.11.2026). Vor F21 schaltet nur der JBD einen Schluss gegen P− ab, gegen B− schützt nichts.

X15: Je Verbindung ein Set Kalitec KALI-1402 mit Stift- und Buchsengehäuse, zwei Haltekeilen und je zwei Stift- und Buchsenkontakten (Größe 20). Typ DEUTSCH DTM statt AMP Superseal 1.5 (Entscheidung Nutzer, 21.11.2026, `bms/CAN_Akku_BMS_Bauteile_und_Links.md`). Der XT60 scheidet für \qty{5}{\volt} aus, weil die Akkus des Nutzers XT60 tragen (Angabe vom 17.11.2026); am Prüfstand sitzt ein XT60 nur an der Ladebuchse X13. Der Stand „Annahme“ gilt für die Kennwerte: TE nennt für DTM \qty{7,5}{\ampere} je Kontakt und Leiter \qtyrange{0,35}{2,5}{\milli\metre\squared}, Kalitec für das Set \qtyrange{0,35}{1,5}{\milli\metre\squared} (Recherche Claude, 21.11.2026, nicht abgelegt). Steckzyklen und Kontaktwiderstand sind nicht belegt, sie stehen vermutlich in der TE-Produktspezifikation 108-151010.

U11 ist seit 21.11.2026 der JBD SP04S010A statt des Daly R05J (`bms/CAN_Akku_BMS_Bauteile_und_Links.md`). Daten laut Datenblatt Li-ion A01 (2021), 20-A-Ausführung: \qty{20}{\ampere} Dauerstrom beim Laden und Entladen, Überstrom Entladen \qty{30 \pm 5}{\ampere} nach \qty{10}{\second}, Stufe 2 \qty{87 \pm 17}{\ampere} nach \qty{0,64}{\second}, Kurzschluss \qty{325 \pm 65}{\ampere} nach \qty{400}{\micro\second}, Überladung \qty{4,25}{\volt} (zurück \qty{4,15}{\volt}) und Unterspannung \qty{2,8}{\volt} (zurück \qty{3,0}{\volt}) je Zelle, Balancing ab \qty{4,0}{\volt} mit \qty{60}{\milli\ampere}, Eigenverbrauch höchstens \qty{20}{\milli\ampere} im Betrieb und \qty{3}{\milli\ampere} im Ruhezustand, UART mit 9600 Bd, 8N1. Li-Ion-Profil bestellen und bestätigen lassen, nicht LiFePO4.

- Unterspannung per App von \qty{2,8}{\volt} auf \qty{3,0}{\volt} je Zelle anheben (Projekteinstellung; die Rückkehrschwelle muss darüber liegen, Einstellbarkeit am Gerät prüfen). Das BMS schaltet ab, sobald eine Zelle diesen Wert erreicht. Die \qty{9,0}{\volt} am Akku gelten nur bei gleich entladenen Zellen.
- Der Temperaturfühler des BMS (RT11 im Plan, an RT2, HY2.0-2P) liegt am Zellpaket. RT41 am Sensorknoten misst nur die Raumluft.
- Anschluss: zuerst B-, dann das Zellmesskabel an J1 (HY2.0-5P). Für 3S nennt das Datenblatt in Abschnitt 7.2 nur „Short BC2-BC3“; im Plan als J1/3 und J1/4 gebrückt an B2 gedeutet, mit der gelieferten Revision prüfen. Ladegerät und Lasten an P+ und C− (im Projekt P-, Common Port).
- Einschaltstrom der kalten H4: grob \qty{35}{\ampere} für einige Millisekunden (Annahme, Abschätzung). Beim JBD löst Stufe 1 (\qty{30 \pm 5}{\ampere}) erst nach \qty{10}{\second} aus, Stufe 2 ab \qty{87 \pm 17}{\ampere}, der Kurzschlussschutz ab \qty{325 \pm 65}{\ampere}. Der Einschaltstoß bleibt darunter (abgeleitet aus dem Datenblatt).

> [!warning] Die Zellen sind für den Einschaltstrom der H4 nicht freigegeben
>
> Dass das BMS beim Einschalten nicht abschaltet, schützt die Zellen nicht. Für die Zelle INR18650-35E nennt Samsung \qty{8}{\ampere} dauernd und \qty{13}{\ampere} kurzzeitig (Beleg, Spezifikation Ver. 1.1, Punkt 3.8). Drei Zellen in Reihe ändern daran nichts. Vor dem Betrieb der H4 am Akku wird der Einschaltstrom begrenzt oder gemessen (offen, K02 der Gesamtprüfung vom 15.11.2026).

> [!warning] UART des BMS erst anschließen, wenn der Massebezug geklärt ist
>
> Bis dahin bleibt der UART des JBD bei der Inbetriebnahme vom XIAO getrennt (Schaltplan Akku und BMS, 21.11.2026). Laut Datenblatt A01, Abschnitt 7.1, liegt der UART an J4 (HY2.0-4P: 1 GND, 2 RXD, 3 TxD, 4 VDD). GND ist B-, der UART ist nicht getrennt und laut Hersteller nicht für Ladegerät oder Last gedacht. Der Hinweis darunter nennt die Buchse „J5-UART“, in der Tabelle ist J5 aber RS485. Pegel von TxD, RXD und die Spannung an VDD nennt das Datenblatt nicht.
>
> Die Knotenplatinen liegen auf P-. Eine direkte Verbindung von J4/1 mit P- überbrückt die Schutz-MOSFETs im Minuszweig, der Unterspannungsschutz wirkt dann nicht mehr. Deshalb nur über die Trennstufe U12, U13.
>
> 1. Die UART-Buchse an der gelieferten Platine bestimmen (Beschriftung, Lage wie im Bild in Abschnitt 7.1).
> 2. Gemessen wird am BMS ohne Akku: B-, Zellmesskabel und C- sind abgeklemmt. Multimeter auf Widerstand.
> 3. J4/1 gegen B- und gegen C- messen. Erwartet ist nahe \qty{0}{\ohm} gegen B-.
> 4. Danach im Betrieb gegen B- messen: Spannung an VDD (J4/4) und Ruhepegel an TxD (J4/3). Erst dann die Trennstufe auslegen.
>
> Nicht am eingeschalteten BMS auf Durchgang messen: Die leitenden Schutz-MOSFETs verbinden B- und P-, das Messgerät zeigt dann Durchgang zu beiden (K03 der Gesamtprüfung vom 15.11.2026).
>
> Die Masse der Platinen ist P-, nie B-.

U12 und U13 sind eine Entwurfsoption, ihre Beschaltung ist noch auszulegen. Zwei PC817 allein sind noch keine fertige Trennung. Es fehlen die Vorwiderstände der LEDs, die Pull-ups an den Ausgängen und die Versorgung auf beiden Seiten. Ob der PC817 für 9600 Bd (Datenblatt A01, Abschnitt 4.9) schnell genug ist, ist zu belegen. Die Schaltung entsteht nach der Messung (offen).

Am BMS-Knoten liegt der UART an J5, über die BMS-Platine (X12, U12, U13, X11): BMS_TX geht an J5/4 (D5, RX), J5/3 (D4, TX) geht an BMS_RX. Am JBD sind das J4/3 (TxD) und J4/2 (RXD). Das Bluetooth-Modul steckt statt der UART-Leitung an J4, also erst per App einstellen, dann die Leitung zur BMS-Platine anstecken.

### BMS-Platine mit Strommessung

Die BMS-Platine hängt wie Sensor- und Aktorplatine über ein Flachbandkabel an J5 des BMS-Knotens, Knoten 1 (Entscheidung Nutzer, 21.11.2026). Die BMS-Platine ist eine Europlatine (Lochraster), die Module werden gelötet und geschraubt (Entscheidung Nutzer, 21.11.2026). Darauf sitzen X11 (Wannenstecker 2×5, Belegung 1:1 wie J5), X12 (UART zum JBD, 4-polig 1:1 zu J4), die Trennstufe U12, U13, die Strommessung und der Leistungsteil mit S11 und U14. Der INA226 misst Strom und Spannung der Aktorplatine an J22 (vorher am Sensorknoten). I²C an X11/1 (D0, SDA) und X11/2 (D1, SCL), UART an X11/3 (D4, TX) und X11/4 (D5, RX), 3V3 an X11/10, GND an X11/9. Mit der BMS-Platine sind JP2 und JP3 am BMS-Knoten gezogen, LED1 und S1 liegen dann nicht an D0 und D1. Ohne Platine arbeitet der Knoten allein mit LED1 und S1 (JP2 und JP3 gesteckt). Der BMS-Knoten sendet den Strom in 0x300 (Festlegung A6, geändert am 21.11.2026). Bezeichner wie bisher: U41, R43, J41, J42; dazu J11 bis J13 (Entscheidung Nutzer, 21.11.2026).

| Bez.     | Wert, Typ                                  | Bauteil                       | Menge | Bezug  | Stand   |
|----------|--------------------------------------------|-------------------------------|-------|--------|---------|
| U41      | INA226-Modul, Adresse 0x40                 | Strom- und Spannungsmesser    | 1     | kaufen | Annahme |
| R43      | \qty{10}{\milli\ohm}, mind. \qty{1}{\watt} | Shunt, parallel zu RS auf U41 | 1     | kaufen | Annahme |
| J41, J42 | mind. \qty{10}{\ampere}                    | Klemmen P+ ein und aus        | 2     | kaufen | Annahme |
| J11      | 1-polig                                    | Masse der Platine an JBD C−   | 1     | kaufen | Festlegung |
| J12      | 1-polig                                    | CHG+ an X13 +                 | 1     | kaufen | Festlegung |
| J13      | 8-polig                                    | 5 V aus, je Knoten ein Paar   | 1     | kaufen | Festlegung |
| –        | Europlatine, Lochraster                    | Träger der BMS-Platine        | 1     | offen  | Festlegung |
| X11      | Wannenstecker 2x5                          | Stecker 1:1 zu J5             | 1     | kaufen | Annahme |
| X12      | 4-polig, passend zur JBD-UART-Leitung      | UART zu J4 des JBD            | 1     | offen  | offen   |

J41 nimmt P_FUSED von F21 auf, J42 führt P_LOAD an J22 + der Aktorplatine. Auf der Platine zweigen S11 mit U14 und J12 (CHG+ zu X13) hinter J41 und vor R43 ab, ihr Strom zählt nicht mit. J11 führt die Masse der Platine (U14 GND, Rückleiter des Kabelbaums von J13) an JBD C−. J13 hat je Knoten ein Paar: ungerade Pole 5V_EXT, gerade 0V_P (1/2 BMS, 3/4 Sensor, 5/6 Aktor, 7/8 Dashboard). Den Laststrom von J41 über R43 an J42 auf der Europlatine mit Draht oder Schiene von mindestens \qty{1,5}{\milli\metre\squared} führen, nicht über Lochrasterpunkte. U41 misst also nur den Aktorzweig; der Packstrom ist J22 plus Eingangsstrom von U14.

R43 kommt parallel zum Shunt RS auf dem INA226-Modul (meist \qty{0,1}{\ohm}), kein Auslöten. Zusammen sind das etwa \qty{9,1}{\milli\ohm}. Bei \qty{8}{\ampere} Dauerlast an J22 fließen rund \qty{0,73}{\ampere} durch RS, das sind etwa \qty{53}{\milli\watt}, an R43 etwa \qty{0,53}{\watt}. Die Shuntspannung liegt dann bei etwa \qty{73}{\milli\volt}, unter der Messgrenze von \qty{81,92}{\milli\volt}. Mit der Packgrenze (J22 höchstens etwa \qty{6,7}{\ampere}) sind es etwa \qty{61}{\milli\volt}. Den genauen Wert in der Firmware mit einer bekannten Last kalibrieren, weil die Toleranz von RS unbekannt ist.

- Der Messbereich endet mit \qty{9,1}{\milli\ohm} bei etwa \qty{9}{\ampere}. Zwischen \qty{9}{\ampere} und dem Auslösen von F21 (\qty{10}{\ampere}) misst der INA226 nicht mehr richtig. Der Einschaltstrom der H4 liegt darüber und wird nicht richtig gemessen.
- Löst sich R43, fließt der ganze Strom über RS. Bei \qty{8}{\ampere} wären das etwa \qty{6,4}{\watt} an einem kleinen SMD-Widerstand. R43 deshalb fest anschließen und nicht stecken.
- Hat U41 keine eigenen I2C-Pull-ups, kommen \qty{4,7}{\kilo\ohm} an SDA und SCL gegen 3V3 dazu (Annahme, Modul nachsehen).

### Versorgung der Knoten mit 5 V

Die Knoten laufen im Betrieb aus dem 12-V-Akku, USB dient nur noch zum Flashen. U14 sitzt auf der BMS-Platine und hängt hinter J41 und S11 an P+, mit Minus über J11 an P-, vor dem Shunt R43. Der Kabelbaum führt die Spannung von J13 über je einen Stecker X15 an J6 der vier Knoten.

U14 ist ein einstellbarer Wandler und wird auf \qty{5,2}{\volt} gestellt. An J6 sind \qtyrange{5,05}{5,25}{\volt} zulässig. Gewählt ist der Pololu D30V30MAS, Art. 4875 (`bms/CAN_Akku_BMS_Bauteile_und_Links.md`, 21.11.2026). Pololu nennt: Eingang bis \qty{45}{\volt} (Tabelle ab \qty{4,2}{\volt}), Ausgang \qtyrange{4,2}{15}{\volt} mit 11-Gang-Trimmer, ab Werk etwa \qty{5}{\volt}, Dauerstrom typisch \qtyrange{1}{4}{\ampere} je nach Ein- und Ausgangsspannung (nur als Kennlinie), Wirkungsgrad typisch \qtyrange{80}{95}{\percent}, Verpolschutz bis \qty{40}{\volt}, Überstrom-, Kurzschluss- und Übertemperaturschutz, Anschlüsse VIN, GND, VOUT, EN und PG (Produktseite 4875, abgerufen 21.11.2026, nicht abgelegt). Gefordert sind \qty{5,2}{\volt} bei \qty{2,0}{\ampere} Last, also \qty{10,4}{\watt}. Bis 21.11.2026 stand hier als Vorschlag der DEBO DCDC 2.5W mit LM2596S.

Spannung am CAN-Modul (Anforderungen S8). Die ersten vier Zeilen der Tabelle sind in Stufe 1 der Knotenplatine V0.2 mit dem Rechenwert für die Leiterbahn gerechnet, die letzten beiden mit dem gerouteten Weg aus Stufe 4. Die Durchlassspannung von D1 ist zwischen den Höchstwerten des Datenblatts bei \qty{0,1}{\ampere} und \qty{1}{\ampere} logarithmisch interpoliert, dazu kommen \qty{120}{\milli\metre} Leiterbahn und \qty{0,1}{\ohm} für die beiden Kontakte von JP4 (Rechenwert, bestätigt am 17.11.2026; die Datenblätter nennen keinen Wert, deshalb wird der Spannungsfall über JP4 gemessen). Geroutet ist der Weg von J6 zum Modul und zurück \qty{43,5}{\milli\metre} lang und überall \qty{0,5}{\milli\metre} breit. Das sind \qty{0,0427}{\ohm} statt \qty{0,118}{\ohm} (Stufe 4, 20.11.2026, `knoten/reports/ROUTING.md`). Je Knoten fließen im Mittel etwa \qty{0,13}{\ampere}, in der WLAN-Spitze etwa \qty{0,45}{\ampere}:

| Diode D1         | Fall   | 4,9 V an J6       | 5,05 V an J6      | 5,15 V an J6      | 5,25 V an J6      |
|------------------|--------|-------------------|-------------------|-------------------|-------------------|
| Typ 1N5819       | Mittel | \qty{4,50}{\volt} | \qty{4,65}{\volt} | \qty{4,75}{\volt} | \qty{4,85}{\volt} |
| Typ 1N5819       | Spitze | \qty{4,29}{\volt} | \qty{4,44}{\volt} | \qty{4,54}{\volt} | \qty{4,64}{\volt} |
| Typ 1N5817       | Mittel | \qty{4,54}{\volt} | \qty{4,69}{\volt} | \qty{4,79}{\volt} | \qty{4,89}{\volt} |
| Typ 1N5817       | Spitze | \qty{4,40}{\volt} | \qty{4,55}{\volt} | \qty{4,65}{\volt} | \qty{4,75}{\volt} |
| 1N5817, geroutet | Mittel | \qty{4,55}{\volt} | \qty{4,70}{\volt} | \qty{4,80}{\volt} | \qty{4,90}{\volt} |
| 1N5817, geroutet | Spitze | \qty{4,43}{\volt} | \qty{4,58}{\volt} | \qty{4,68}{\volt} | \qty{4,78}{\volt} |

Zulässig an J6 sind \qtyrange{5,05}{5,25}{\volt}. Die Spalte mit \qty{4,9}{\volt} ist der untere Rand eines festen 5-V-Wandlers: In der WLAN-Spitze reicht es dort mit keiner der beiden Dioden, auch nicht mit dem gerouteten Weg. Die Werte sind wie in S8 auf \qty{0,01}{\volt} gerundet.

Daraus folgt, gerechnet mit dem Rechenwert:

- Am CAN-Modul müssen mindestens \qty{4,5}{\volt} anliegen (ATA6561, Beleg S3 im Anforderungsdokument der Knotenplatine). Mit dem 1N5819 bleiben bei \qty{5,05}{\volt} an J6 in der WLAN-Spitze nur \qty{4,44}{\volt}.
- D1 wird deshalb ein 1N5817. Er braucht in der Spitze mindestens \qty{5,01}{\volt} an J6, der 1N5819 bräuchte \qty{5,11}{\volt}. Gehäuse und Platz auf der Platine sind gleich.
- Mit \qty{5,2}{\volt} am Wandler bleiben \qty{0,19}{\volt} Reserve für Kabelbaum und Welligkeit. Davon liegen \qty{0,15}{\volt} zwischen Wandler und der unteren Grenze an J6. Bei \qty{0,85}{\ampere} und \qty{0,5}{\milli\metre\squared} sind das etwa \qty{2,5}{\metre} Kabelbaum (abgeleitet). Die Stecker X15 liegen vor J6. Für den DTM ist der Kontaktwiderstand nicht belegt (TE 108-151010 nicht gelesen). Selbst \qty{10}{\milli\ohm} je Kontakt kosten bei \qty{0,45}{\ampere} über beide Kontakte nur \qty{9}{\milli\volt} (Einschätzung).
- Die untere Grenze von \qty{5,05}{\volt} an J6 liegt nur \qty{0,04}{\volt} über dem Mindestwert. Gerechnet ist mit Höchstwerten. Mit dem typischen Wert der Diode bleiben bei \qty{5,05}{\volt} an J6 in der Spitze \qty{4,58}{\volt} statt \qty{4,55}{\volt} am Modul (Anforderungen S8).
- Ein fester Wandler mit \qty{5,0}{\volt} reicht rechnerisch nicht sicher: Bei \qty{4,9}{\volt} am unteren Rand seiner Toleranz bleiben in der Spitze nur \qty{4,40}{\volt}, bei genau \qty{5,0}{\volt} knapp unter \qty{4,5}{\volt}.
- Obere Grenze \qty{5,25}{\volt}: Mehr liefert auch USB nicht. Der ATA6561 arbeitet bis \qty{5,5}{\volt}.
- Mit dem gerouteten Weg (Stufe 4, 20.11.2026) wird die Reserve größer, die Entscheidungen bleiben: Der 1N5817 braucht in der Spitze mindestens \qty{4,97}{\volt} an J6 statt \qty{5,01}{\volt}. Die untere Grenze von \qty{5,05}{\volt} liegt damit \qty{0,08}{\volt} über dem Mindestwert statt \qty{0,04}{\volt}. Der 1N5819 käme bei \qty{5,05}{\volt} in der Spitze auf \qty{4,48}{\volt} und reicht weiter nicht. Ein fester Wandler mit genau \qty{5,0}{\volt} käme auf \qty{4,53}{\volt}, am unteren Rand seiner Toleranz auf \qty{4,43}{\volt}. Die Grenzen \qtyrange{5,05}{5,25}{\volt} an J6 gelten unverändert.
- Bedarf der vier Knoten zusammen: etwa \qty{0,5}{\ampere}, in der Spitze etwa \qty{0,85}{\ampere}, weil nur der Dashboard-Knoten WLAN nutzt (abgeleitet).

Zum Wandler:

- Pololu gibt den Dauerstrom nur als Kennlinie an. Für \qty{2}{\ampere} bei \qty{5,2}{\volt} aus \qtyrange{9}{12,6}{\volt} an der Kennlinie prüfen und vor dem Einsatz mit einer Last von etwa \qty{1}{\ampere} nachmessen, ob die Spannung stehen bleibt.
- Eingangsstrom bei voller Last: \qty{10,4}{\watt} bei angenommen \qty{90}{\percent} sind \qty{1,28}{\ampere} bei \qty{9,0}{\volt} und \qty{0,92}{\ampere} bei \qty{12,6}{\volt}. Er zählt zur Packgrenze von \qty{8}{\ampere}.
- Ohne Last zieht der Wandler einen Ruhestrom, den Pololu nur als Kennlinie angibt. Ohne S11 entlädt er den Akku.
- EN und PG bleiben frei. EN hat einen internen Pull-up nach VIN, der Wandler läuft also ohne Beschaltung.
- Zuleitung zu U14 auf der Europlatine wie die übrigen Leitungen hinter F21 für \qty{10}{\ampere} auslegen (Draht, nicht Lochrasterpunkte), sonst eigene Sicherung mit \qty{2}{\ampere}. Bis zum 21.11.2026 stand hier \qty{0,75}{\milli\metre\squared}, gerechnet für F21 mit \qty{7,5}{\ampere}.
- Minus des Kabelbaums nur über J13 an U14 GND und von dort über J11 auf P- legen.
- Pololu nennt einen Kurzschlussschutz, aber keinen Wert für die Strombegrenzung. Bei einem Kurzschluss im Kabelbaum löst F21 deshalb vermutlich nicht aus (Einschätzung). Der Kabelbaum bekommt mindestens \qty{0,5}{\milli\metre\squared} (Einschätzung).
- Eine eigene Sicherung im 5,2-V-Abgang gibt es nicht (Entscheidung Nutzer, 15.11.2026). Den Schutz gegen Verpolung übernehmen die Stecker X15 an den Knoten und die Messung vor dem ersten Anstecken.
- S11 schaltet nur U14. Die Aktorplatine bleibt am Akku, eine Abschaltung der Lastseite fehlt noch (offen, K06).

> [!warning] Erst einstellen, dann anschließen
>
> Der D30V30MAS kommt ab Werk mit etwa \qty{5}{\volt} (Pololu), lässt sich aber bis \qty{15}{\volt} verstellen. Steht der Trimmer falsch oder fällt der Wandler aus, liegt bis zur Akkuspannung von \qty{12,6}{\volt} an allen vier Knoten. Deshalb ohne Knoten einschalten, auf \qty{5,2}{\volt} stellen, Trimmer mit Lack sichern und nach jedem Umbau nachmessen. Der Lack sichert nur gegen Verstellen. Ein Schutz gegen Überspannung bei einem Ausfall fehlt (offen, K07).

> [!warning] USB nur bei gezogener JP4
>
> Der 5V-Pin des XIAO hängt ohne Diode an der USB-Buchse (Beleg, Schaltpläne von Seeed). D1 schützt nur den Kabelbaum. Steckt das USB-Kabel, während J6 den Knoten speist, liegt die Spannung aus J6 am USB-Anschluss des Rechners:
>
> - Rechner aus oder im Ruhezustand: Der Anschluss wird aus J6 gespeist.
> - Rechner an: Liegt seine USB-Spannung unter der aus J6, fließt Strom in den Anschluss, im ungünstigsten Fall bis etwa \qty{0,5}{\ampere} je Knoten (Einschätzung, Anforderungen S9).
>
> Deshalb vor dem Anstecken des USB-Kabels JP4 am Knoten ziehen. Der Knoten läuft dann nur über USB. JP4 erst wieder stecken, wenn das Kabel abgezogen ist.

> [!warning] Spannungen nachmessen
>
> Am aufgebauten Knoten messen: an J6 \qtyrange{5,05}{5,25}{\volt}, am VCC des CAN-Moduls mindestens \qty{4,5}{\volt}. Die WLAN-Spitze ist kurz: Den kleinsten Wert zeigt nur das Oszilloskop, das Multimeter zeigt den Mittelwert.
>
> Spannungsfall über der gesteckten JP4, von Stift zu Stift: im Mittel höchstens etwa \qty{13}{\milli\volt}. Das entspricht den angesetzten \qty{0,1}{\ohm} bei \qty{0,13}{\ampere}. Mehr deutet auf einen schlechten Kontakt.

> [!warning] Stecker für 5 V und 12 V
>
> Der Kabelbaum für die 5-V-Versorgung und der 12-V-Akku brauchen verschiedene Steckertypen. Lässt sich ein Knoten an \qty{12}{\volt} stecken, ist er nach der ersten Verwechslung zerstört.
>
> Der Stecker für \qty{5}{\volt} sitzt in der Zuleitung zu jedem der vier J6 und heißt X15 (Entscheidung Nutzer, 17.11.2026). So lässt sich jeder Knoten einzeln vom Kabelbaum nehmen. Die Platine ändert sich nicht, J6 bleibt eine Klemme.
>
> X15 ist ein DEUTSCH DTM, 2-polig, als Set Kalitec KALI-1402 (Entscheidung Nutzer, 21.11.2026; vom 17.11.2026 bis dahin AMP Superseal 1.5). Das Gehäuse passt nur in einer Lage zusammen und rastet ein, der Haltekeil sichert die Kontakte. Die Buchsenkontakte gehören an den Kabelbaum, die Stiftkontakte an das Anschlussstück des Knotens: So liegen an der speisenden Seite keine offenen Stifte (Vorschlag). Kammer 1 ist Plus und führt zu J6-1, Kammer 2 ist Minus und führt zu J6-2, an allen acht Gehäusen gleich (Vorschlag). Die Nummern der Kammern am Gehäuse nachsehen.
>
> Der XT60 scheidet aus: Die Akkus des Nutzers tragen XT60 (Angabe vom 17.11.2026). Ein solcher Akku würde an einen Knoten passen und ihn zerstören. Am Prüfstand sitzt ein XT60 nur an der Ladebuchse X13. Deshalb gilt:
>
> - Für \qty{5}{\volt} wird kein XT60 verwendet.
> - Der DTM 2-polig ist am Prüfstand nur für \qty{5}{\volt} da, auf der 12-V-Seite sitzt keiner.
> - Beide Hälften jedes X15 werden mit „5 V“ beschriftet.
>
> Die Kontakte (Größe 20) werden gecrimpt, für das Set nennt Kalitec \qtyrange{0,35}{1,5}{\milli\metre\squared}. Die Zuleitung am Stecker wird in \qty{0,75}{\milli\metre\squared} ausgeführt (Bauteilliste). Die Steckzyklen des DTM sind nicht belegt. Die Knoten deshalb nur bei Bedarf abziehen, zum Flashen reicht es, JP4 zu ziehen.
>
> X15 schützt nur, wenn beide Hälften richtig bestückt sind. Bei Verpolung an J6 sperrt D1, der Knoten bleibt aus. Ein einzeln verpolter Knoten schließt aber U14 kurz, und zwar auf diesen Wegen:
>
> - über J3 und die GND-Ader des Busses zu den anderen Knoten,
> - über J5-9 und das Flachbandkabel zur Aktor- oder Sensorplatine,
> - über ein USB-Kabel, wenn am selben Rechner ein zweiter Knoten steckt.
>
> Ein Kontakt des Wannensteckers ist für \qty{1}{\ampere} angegeben. Für U14 (Pololu D30V30MAS) nennt der Hersteller einen Kurzschlussschutz, aber keinen Wert (Anforderungen, Absatz „Verpolung“).
>
> Deshalb an jedem der vier X15 messen, bevor der Knoten zum ersten Mal angesteckt wird:
>
> - an der Hälfte am Kabelbaum die Spannung: Plus in Kammer 1, \qtyrange{5,05}{5,25}{\volt},
> - am Anschlussstück des Knotens den Durchgang: von Kammer 1 nach J6-1, von Kammer 2 nach J6-2.
>
> Sind die beiden Leiter schon an U14 vertauscht, sind alle vier Knoten zugleich verpolt. Dann entfallen die Wege über J3 und über USB zwischen zwei Knoten, weil GND aller Knoten auf demselben Potential liegt. Der Weg über J5-9 bleibt. Über USB wird U14 dann nur kurzgeschlossen, wenn der Rechner auf anderem Weg mit P- verbunden ist, etwa über die Masse eines Messgeräts.

Warum nicht anders: Ein 3,7-V-Akku an den BAT-Pads und \qty{3,3}{\volt} am 3V3-Pin lassen beide den 5V-Pin ohne Spannung. An ihm hängt das CAN-Modul.

## Aktorplatine

### Halbleiter

| Bez.        | Wert, Typ         | Bauteil                                 | Menge | Bezug  | Stand     |
|-------------|-------------------|-----------------------------------------|-------|--------|-----------|
| Q21, Q23    | IRF4905, TO-220   | P-Kanal-MOSFET, oben                    | 2     | kaufen | Beleg     |
| Q22, Q24    | IRLZ44N, TO-220   | N-Kanal-MOSFET, unten                   | 2     | kaufen | Beleg     |
| U21, U22    | TC4428, DIP-8     | MOSFET-Treiber, je ein Kanal invertiert | 2     | kaufen | Beleg     |
| –           | DIP-8             | Fassung für U21 und U22                 | 2     | kaufen | Vorschlag |
| Q25 bis Q28 | BC337             | NPN-Transistor                          | 4     | kaufen | Beleg     |
| D21         | 1N4007            | Freilaufdiode an K21                    | 1     | kaufen | Beleg     |
| D22         | 1N5819            | Schottky-Diode in Reihe am LED-Streifen | 1     | kaufen | Vorschlag |
| –           | Kühlkörper TO-220 | Kühlung Q21 bis Q24                     | 4     | kaufen | Vorschlag |

Kühlkörper: Bei \qty{8}{\ampere} setzt der IRF4905 mit \qty{0,02}{\ohm} etwa \qty{1,28}{\watt} um, der IRLZ44N mit \qty{0,022}{\ohm} etwa \qty{1,41}{\watt} (Höchstwerte bei \qty{25}{\celsius}). Ohne Kühlkörper sind das bei \qty{62}{\kelvin\per\watt} rund \qtyrange{80}{90}{\kelvin} Übertemperatur (Schaltplan der Aktorplatine, 21.11.2026). Die Kühlfahnen liegen auf Drain: Teilen sich Transistoren verschiedener Halbbrücken einen Kühlkörper, werden sie isoliert montiert. Wärmewiderstand und Typ sind offen.

Beim TC4428 invertiert OUT A an Pin 7, OUT B an Pin 5 invertiert nicht (Beleg, Microchip DS20001422G, so auch `BELEGE_AKTOR_SENSOR.md` und die Gesamtprüfung vom 15.11.2026).

### Widerstände

| Bez.        | Wert                 | Aufgabe                         | Menge | Bezug     | Stand   |
|-------------|----------------------|---------------------------------|-------|-----------|---------|
| R21 bis R24 | \qty{33}{\ohm}       | Gate-Widerstände                | 4     | Sortiment | Annahme |
| R25, R27    | \qty{10}{\kilo\ohm}  | Gate nach Source, P-Kanal       | 2     | Sortiment | Annahme |
| R26, R28    | \qty{10}{\kilo\ohm}  | Gate nach Source, N-Kanal       | 2     | Sortiment | Annahme |
| R29, R30    | \qty{10}{\kilo\ohm}  | D4 und D5 nach Masse            | 2     | Sortiment | Annahme |
| R31         | \qty{4,7}{\kilo\ohm} | Basis Q25 nach Masse            | 1     | Sortiment | Annahme |
| R32         | \qty{56}{\kilo\ohm}  | Rücklesung, Basis Q28           | 1     | Sortiment | Annahme |
| R33         | \qty{15}{\kilo\ohm}  | Rücklesung, Basis nach Masse    | 1     | Sortiment | Annahme |
| R34, R35    | \qty{1}{\kilo\ohm}   | Schutz vor RE und LI            | 2     | Sortiment | Annahme |
| R36, R37    | \qty{10}{\kilo\ohm}  | Basis Q26 und Q27, Verriegelung | 2     | Sortiment | Annahme |
| R38         | \qty{100}{\ohm}      | Basis Q25, Relais               | 1     | Sortiment | Beleg   |
| R39         | \qty{10}{\kilo\ohm}  | Pull-up RÜCK an 3V3             | 1     | Sortiment | Annahme |
| R40         | \qty{1}{\kilo\ohm}   | Schutz vor D6                   | 1     | Sortiment | Annahme |

R38 ist aus dem gemessenen Spulenwiderstand von K21 (\qty{86,1}{\ohm}) berechnet. RELAIS läuft über R8 der Knotenplatine (\qty{330}{\ohm}) und R38, zusammen \qty{430}{\ohm}. Mit \qty{0,8}{\volt} an der Basis und dem Anteil von R31 ergibt das etwa \qty{5,6}{\milli\ampere} Basisstrom, Kollektorstrom zu Basisstrom 26 bei vollem Akku. Der BC337 hat bei \qty{100}{\milli\ampere} mindestens hFE 100 (Beleg). Dieser Wert gilt bei \qty{1}{\volt} am Transistor. Ob Q25 sättigt, zeigt die Spannung zwischen Kollektor und Emitter bei angezogenem Relais (offen).

### Kondensatoren, Sicherung, Relais, Anschlüsse

| Bez.     | Wert, Typ                                      | Bauteil                                                      | Menge | Bezug     | Stand     |
|----------|------------------------------------------------|--------------------------------------------------------------|-------|-----------|-----------|
| C21, C22 | \qty{100}{\nano\farad}                         | Stützkondensator an U21 und U22                              | 2     | vorhanden | Annahme   |
| C23      | \qty{470}{\micro\farad}, mind. \qty{25}{\volt} | Elko an Klemme 30                                            | 1     | vorhanden | Annahme   |
| C24      | \qty{100}{\nano\farad}                         | Glättung Rücklesung                                          | 1     | vorhanden | Annahme   |
| F22      | PTC \qty{0,1}{\ampere}, Bourns MF-R010         | Rückstellende Sicherung in der Bezugsader X21/9              | 1     | kaufen    | Vorschlag |
| K21      | Hella 4RA 933 791-061                          | Relais 12 V, 40 A, Schließer                                 | 1     | vorhanden | Beleg     |
| –        | passend zu K21                                 | Relaissockel oder Flachstecker                               | 1     | vorhanden | Vorschlag |
| X21      | Wannenstecker 2x5                              | Stecker 1:1 zu J5                                            | 1     | vorhanden | Annahme   |
| J22      | mind. \qty{10}{\ampere}                        | Klemme 2-polig: P_LOAD, GND; Brücke und H4 bis 8 A           | 1     | vorhanden | Annahme   |
| J23      | mind. \qty{10}{\ampere}                        | Klemme 2-polig: A, B für Motor, LED-Streifen oder 21-W-Lampe | 1     | vorhanden | Annahme   |
| J24      | mind. \qty{10}{\ampere}                        | Klemme 2-polig: 87, Masse für die H4                         | 1     | vorhanden | Annahme   |

J22: Brücke und H4 laufen über J22 + und J22 −, zusammen bis \qty{8}{\ampere} Dauerlast (Festlegung Nutzer, 21.11.2026). Mit der H4 (\qty{4,6}{\ampere}) bleiben der Brücke \qty{3,4}{\ampere}. X21 führt nur Steuerleitungen und Daten. Rückleiter J22 −: Richtwert höchstens \qty{12}{\milli\ohm}, das sind \qty{0,1}{\volt} bei \qty{8}{\ampere}; mit \qty{1,5}{\milli\metre\squared} reicht das bis etwa \qty{0,8}{\metre}.

F22: Die Ader X21/9 ist nur der Bezug der Steuersignale und liegt über F22 an der Masse der Aktorplatine. Löst sich J22 −, begrenzt F22 den Strom über das Flachbandkabel. Vorschlag Bourns MF-R010: Haltestrom \qty{0,1}{\ampere}, Auslösestrom \qty{0,2}{\ampere}, \qty{60}{\volt}, \qtyrange{2,5}{7,5}{\ohm} (Datenblatt MF-R, Recherche von Claude im Chat, 21.11.2026, im Projekt nicht abgelegt). Ab etwa \qty{0,25}{\volt} zwischen J22 − und X21/9 kann F22 im Betrieb auslösen.

K21 zieht laut Messung am Labornetzteil bei \qty{8}{\volt} an. Bei C23 die Spannungsfestigkeit des vorhandenen Elkos prüfen.

An J23 hängt immer nur eine Last: Motor, LED-Streifen oder 21-W-Lampe. Der LED-Streifen leuchtet nur bei RECHTS (A Plus, B Masse). D22 sitzt in der Plusleitung am Streifen: Anode an J23-A, Kathode an Streifen +. Bei LINKS sperrt D22, der Streifen bleibt dunkel und sieht keine Spannung in Sperrrichtung. Sind RECHTS und LINKS gleich, sperren alle vier MOSFET und der Motor läuft aus, einen Bremszustand gibt es nicht. Der Streifen wird dadurch etwas dunkler, grob \qty{85}{\percent} (Annahme).

## Sensorknoten

### Halbleiter und Module

| Bez.  | Wert, Typ                   | Bauteil                    | Menge | Bezug  | Stand     |
|-------|-----------------------------|----------------------------|-------|--------|-----------|
| U42   | ADS1115-Modul, Adresse 0x48 | AD-Wandler, 4 Kanäle       | 1     | kaufen | Annahme   |
| U43   | LM393, DIP-8                | Komparator                 | 1     | kaufen | Annahme   |
| –     | DIP-8                       | Fassung für U43            | 1     | kaufen | Vorschlag |
| RT41  | \qty{10}{\kilo\ohm}, B 3988 | NTC für die Raumtemperatur | 1     | kaufen | Annahme   |
| LDR41 | GL5528                      | Fotowiderstand             | 1     | kaufen | Vorschlag |
| –     | HC-SR04P                    | Ultraschallmodul, 3,3 V    | 1     | kaufen | Vorschlag |
| –     | Open-Drain, 3,3 V           | Drehzahl-Hallgeber, später | 1     | kaufen | Vorschlag |

RT41: Der verlinkte Fühler von TDK (B57500M0103A005) hat $B_{25/100} = \qty{3988}{\kelvin}$ (Beleg, Produktdaten bei DigiKey), nicht \qty{3950}{\kelvin}. Typnummer am gelieferten Fühler prüfen. Die Firmware rechnet mit dem B-Wert des gelieferten Typs.

Der LM393 arbeitet an 3,3 V, wenn REF unter \qty{1,3}{\volt} bleibt (Gleichtaktbereich über 0 bis \qty{70}{\celsius}, Beleg). Mit R45 \qty{22}{\kilo\ohm} und RV41 \qty{10}{\kilo\ohm} liegt REF höchstens bei \qty{1,03}{\volt}. Mit R46 \qty{4,7}{\kilo\ohm} schaltet die Brücke bei einem LDR-Widerstand ab etwa \qty{10}{\kilo\ohm} (Annahme Dämmerung). Dass M bei Helligkeit über den Bereich steigt, stört nicht, solange REF darin bleibt.

### Widerstände

| Bez.     | Wert                                       | Aufgabe                       | Menge | Bezug     | Stand   |
|----------|--------------------------------------------|-------------------------------|-------|-----------|---------|
| R41, R42 | \qty{4,7}{\kilo\ohm}                       | Pull-up SDA und SCL           | 2     | Sortiment | Annahme |
| R44      | \qty{10}{\kilo\ohm}                        | Festwiderstand NTC-Teiler     | 1     | Sortiment | Annahme |
| R45      | \qty{22}{\kilo\ohm}                        | Brücke, Referenz oben         | 1     | Sortiment | Annahme |
| RV41     | \qty{10}{\kilo\ohm}                        | Poti/Trimmer, Schaltschwelle  | 1     | kaufen    | Annahme |
| R46      | \qty{4,7}{\kilo\ohm}                       | Brücke, unter dem LDR         | 1     | Sortiment | Annahme |
| R47      | \qty{10}{\kilo\ohm}                        | Pull-up Ausgang U43           | 1     | Sortiment | Annahme |
| R48      | \qty{470}{\kilo\ohm}                       | Hysterese                     | 1     | Sortiment | Annahme |
| R49      | \qty{10}{\kilo\ohm}                        | Pull-up Drehzahlgeber         | 1     | Sortiment | Annahme |
| R50, R51 | \qty{1}{\kilo\ohm}                         | Schutz vor D6 und D7          | 2     | Sortiment | Annahme |

Hat das ADS1115-Modul eigene I2C-Pull-ups, wirken sie parallel zu R41 und R42. Dann die Werte auf dem Modul nachsehen. Meist entfallen R41 und R42 (Annahme). Die Strommessung mit dem INA226 sitzt seit 21.11.2026 am BMS-Knoten (Abschnitt „BMS-Platine mit Strommessung“).

### Kondensatoren und Anschlüsse

| Bez.     | Wert, Typ               | Bauteil                               | Menge | Bezug     | Stand     |
|----------|-------------------------|---------------------------------------|-------|-----------|-----------|
| C41      | \qty{100}{\nano\farad}  | Glättung NTC-Teiler                   | 1     | vorhanden | Annahme   |
| C42      | \qty{100}{\nano\farad}  | Stützkondensator an U43               | 1     | vorhanden | Annahme   |
| X41      | Wannenstecker 2x5       | Stecker 1:1 zu J5                     | 1     | vorhanden | Annahme   |
| J43      | 2-polig                 | Klemme für RT41: 1 NTC_RAUM, 2 NTC_0V | 1     | kaufen    | Vorschlag |
| J45      | 3-polig                 | Anschluss Drehzahlgeber               | 1     | kaufen    | Vorschlag |
| J46      | 4-polig                 | VCC, TRIG, ECHO, GND                  | 1     | kaufen    | Vorschlag |

J43: Pad 1 liegt am Messknoten R44 / ADS1115 A0, Pad 2 an 0V_P. Am NTC sind beide Anschlüsse gleichwertig. Prüfwert bei \qty{3,3}{\volt} und zweimal \qty{10}{\kilo\ohm}: \qty{1,65}{\volt} an J43/1 gegen J43/2, beim Erwärmen sinkt er.

> [!note] Ultraschall an D0 und D1
>
> Der HC-SR04P hat kein I2C. TRIG liegt an D0, ECHO an D1, versorgt an 3V3, damit ist auch ECHO ein 3,3-V-Signal. Auf dem Sensorknoten bleiben JP2 und JP3 offen, sonst hängen LED1 und S1 an TRIG und ECHO.

## Widerstände aus dem Sortiment zusammen

| Wert                 | Knoten, 4 Stück | Aktor | Sensor | zusammen | vorhanden |
|----------------------|-----------------|-------|--------|----------|-----------|
| \qty{33}{\ohm}       | 0               | 4     | 0      | 4        | 20        |
| \qty{100}{\ohm}      | 0               | 1     | 0      | 1        | 20        |
| \qty{330}{\ohm}      | 24              | 0     | 0      | 24       | 20        |
| \qty{1}{\kilo\ohm}   | 0               | 3     | 2      | 5        | 20        |
| \qty{3,9}{\kilo\ohm} | 4               | 0     | 0      | 4        | 20        |
| \qty{4,7}{\kilo\ohm} | 0               | 1     | 3      | 4        | 20        |
| \qty{10}{\kilo\ohm}  | 4               | 9     | 3      | 16       | 20        |
| \qty{15}{\kilo\ohm}  | 0               | 1     | 0      | 1        | 20        |
| \qty{22}{\kilo\ohm}  | 0               | 0     | 1      | 1        | 20        |
| \qty{56}{\kilo\ohm}  | 0               | 1     | 0      | 1        | 20        |
| \qty{470}{\kilo\ohm} | 0               | 0     | 1      | 1        | 20        |

In der Spalte Knoten stehen R1 (\qty{3,9}{\kilo\ohm}), R2 (\qty{10}{\kilo\ohm}) und R3 bis R8 (\qty{330}{\ohm}) je Platine. Bis auf \qty{330}{\ohm} reicht das Sortiment. Bei \qty{10}{\kilo\ohm} sind 16 von 20 verplant.

## Noch zu kaufen

Links und Preise vom 15.11.2026, Bestand nicht geprüft. Die Zeile für X15 kam am 17.11.2026 dazu (damals Superseal), seit 21.11.2026 DEUTSCH DTM. Am 21.11.2026 wurden BMS, Wandler U14 und Ladegerät nach `bms/CAN_Akku_BMS_Bauteile_und_Links.md` getauscht. Am 21.11.2026 kamen F21 mit \qty{10}{\ampere}, F22 und die Kühlkörper dazu, ohne Preis. Wo kein Produktlink steht, den Suchbegriff im Shop eingeben. Reichelt blockt automatische Abrufe, die Reichelt-Artikel sind deshalb nur teilweise direkt verlinkt.

### Reichelt, eine Bestellung

| Teil                        | Menge  | Suchbegriff, Link                                                                                                                         | Hinweis                                              |
|-----------------------------|--------|-------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------|
| CAN-Modul                   | 2      | DEBO CAN MCP2518                                                                                                                          | lieferbar ab 23.11.2026                              |
| ADS1115-Modul               | 1      | DEBO ADC 16BIT                                                                                                                            | Adresse am Modul prüfen                              |
| IRF4905                     | 2      | IRF 4905                                                                                                                                  | sonst Digi-Key, Link unten                           |
| IRLZ44N                     | 2      | IRLZ 44N                                                                                                                                  | sonst Digi-Key, Link unten                           |
| BC337                       | 4      | [BC 337-25](https://www.reichelt.de/bipolartransistor-npn-45v-0-8a-0-625w-to-92-bc-337-25-p4986.html)                                     | hFE 160 bis 400                                      |
| 1N4007                      | 1      | 1N 4007                                                                                                                                   |                                                      |
| 1N5819                      | 1      | 1N 5819                                                                                                                                   | DO-41, 40 V, 1 A; D22                                |
| 1N5817                      | 4      | 1N 5817                                                                                                                                   | DO-41, 20 V, 1 A; D1 je Knoten                       |
| LM393                       | 1      | LM 393 DIP                                                                                                                                | LM 293 DIP passt auch                                |
| IC-Fassung DIP-8            | 3      | IC-Fassung 8-polig                                                                                                                        | U21, U22, U43                                        |
| NTC \qty{10}{\kilo\ohm}     | 1      | [TDK NTC 10 kOhm mit Leitung](https://www.reichelt.de/de/de/shop/produkt/ntc_widerstand_62_mw_10_kohm-240074)                             | Lufttemperaturfühler, B 3988, Typ prüfen             |
| Trimmer \qty{10}{\kilo\ohm} | 1      | Trimmer 10k liegend                                                                                                                       | RV41                                                 |
| Jumper 2,54 mm              | 12     | Kurzschlussbrücke 2,54                                                                                                                    | JP2 bis JP4; Typ MPE 149, Bestellnummer nicht belegt |
| \qty{330}{\ohm}             | 4      | METALL 330                                                                                                                                | oder 390 Ohm nur am Dashboard-Knoten                 |
| Klemmen J41, J42            | je 1   | Leiterplattenklemme RM 5,08                                                                                                               | mind. 10 A                                           |
| Klemmen J11 bis J13         | je 1   | Leiterplattenklemme RM 5,08, 1-, 1- und 8-polig                                                                                           | BMS-Platine                                          |
| Europlatine                 | 1      | Lochrasterplatine 160 × 100                                                                                                               | BMS-Platine, Bezug offen                             |
| Klemmen J43, J45, J46       | je 1   | Leiterplattenklemme 2-, 3- und 4-polig                                                                                                    | J44 gibt es nicht                                    |
| Klemme J6                   | 4      | MKDS 1,5 2 5,08                                                                                                                           | Phoenix 1715721, wie J3; 5 V an den Knoten           |
| Schalter S11                | 1      | Kippschalter Mini On-Off 12 V/8 A                                                                                                         | P_SW vor U14, DC-Bemessung für 12,6 V prüfen         |
| PC817                       | 2      | PC 817                                                                                                                                    | U12, U13, nur wenn Trennung nötig                    |
| Flachsicherung F21          | 1      | Flachsicherung 10 A                                                                                                                       | Bauform wie der vorhandene Halter                    |
| Kühlkörper TO-220           | 4      | Kühlkörper TO-220                                                                                                                         | Q21 bis Q24, Typ offen                               |
| Zwillings-Aderendhülsen     | 1 Pack | Zwillingsaderendhülse 0,5                                                                                                                 | CANH, CANL Modul-K3                                  |

### Andere Händler

| Teil                   | Menge | Link                                                                                                                                                     | Hinweis                                                                           |
|------------------------|-------|----------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------|
| TC4428CPA              | 2     | [RS 207-0196](https://de.rs-online.com/web/p/gate-treiber/2070196)                                                                                       | falls Reichelt ihn nicht führt                                                    |
| JBD SP04S010A (U11)    | 1     | [JBD-Produktseite](https://jbdbms.com/products/sp04s010a)                                                                                                | 3S Li-ion, 20 A, UART; Zubehör und Lieferumfang bestätigen lassen                  |
| Pololu D30V30MAS (U14) | 1     | [Botland 4875](https://botland.de/abwartswandler/26482-d30v30mas-abwartswandler-42v-15v-3a-pololu-4875-5904422387778.html)                               | einstellbar, auf 5,2 V stellen                                                    |
| Ladegerät FY1261000    | 1     | [ENERpower 3S 1 A](https://enerprof.de/products/1a-ladegerat-3s-fur-li-ion-akkus-10-8v-11-1v-wall)                                                      | 12,6 V, 1 A, DC 5,5 × 2,1 mm                                                      |
| Ladeadapter DC5521–XT60 | 1    | [eBay 317012292496](https://www.ebay.de/itm/317012292496)                                                                                                | Angebot mit zwei Stück, Polung messen                                             |
| INA226-Modul           | 1     | [CJMCU-226 bei OpenELAB](https://openelab.io/de/products/ina226-voltage-and-current-module-cjmcu-226-monitor)                                            | Shunt auf dem Modul nachmessen                                                    |
| Shunt R43              | 1     | [Isabellenhütte PBV 0,01 bei Conrad](https://www.conrad.de/de/messwiderstand-001-10-w-l-x-b-x-h-22-x-4-x-17-mm-isabellenhuette-pbv-001-1-st-447323.html) | 4-Leiter, etwa 27 Euro                                                            |
| DEUTSCH DTM, 2-polig   | 4     | [Kalitec KALI-1402](https://www.kabelschuhe-shop.de/Kalitec-KALI-1402)                                                                                   | X15: je Set Stift- und Buchsengehäuse, Haltekeile, je zwei Kontakte               |
| HC-SR04P               | 1     | Suche HC-SR04P                                                                                                                                           | mit P, der HC-SR04 braucht 5 V                                                    |
| LDR GL5528             | 1     | Suche GL5528                                                                                                                                             | BerryBase oder Reichelt                                                           |
| IRF4905, Ersatz        | 2     | [Digi-Key IRF4905PBF](https://www.digikey.de/en/products/detail/infineon-technologies/IRF4905PBF/812139)                                                 | nur wenn Reichelt nicht hat                                                       |
| IRLZ44N, Ersatz        | 2     | [Digi-Key IRLZ44NPBF](https://www.digikey.de/en/products/detail/infineon-technologies/IRLZ44NPBF/811808)                                                 | nur wenn Reichelt nicht hat                                                       |
| F22, Bourns MF-R010    | 1     | [Digi-Key MF-R010](https://www.digikey.com/en/products/detail/bourns-inc/MF-R010/259959)                                                                 | PTC 0,1 A in X21/9, Vorschlag                                                     |

Später: Drehzahlgeber, wenn die Untersetzung des Motors feststeht.

Der PBV ist teuer. Weil R43 ohnehin kalibriert wird, reicht auch ein günstiger bedrahteter Widerstand mit \qty{10}{\milli\ohm} und mindestens \qty{1}{\watt} (Annahme).

## Hinweise für die Firmware

Aus dem Prüfbericht `BELEGE_AKTOR_SENSOR.md` vom 15.11.2026:

- ADS1115: PGA auf \qty{\pm 4,096}{\volt} setzen (001b). Mit der Vorgabe \qty{\pm 2,048}{\volt} werden A1 und A2 abgeschnitten.
- D6 (GPIO43) sendet beim Booten. RÜCK und DUNKEL erst nach dem Start auswerten.
- D7 (GPIO44) ist beim Booten ein Eingang mit Pull-up. R31 hält das Relais dabei aus (Anforderungen, Hinweis bei F9).
- Richtungswechsel der Brücke: beide Signale aus, feste Pause, dann umschalten. Die Dauer der Pause wird in den Aktor-Anforderungen festgelegt und an den Gates gemessen (offen, K04).
- NTC: Kennlinie des gelieferten Fühlers, beim TDK-Fühler $B_{25/100} = \qty{3988}{\kelvin}$.
- LED-Streifen an J23: leuchtet nur bei RECHTS, D22 schützt bei LINKS.
- INA226 auf der BMS-Platine: I²C an D0 (SDA) und D1 (SCL), JP2 und JP3 am BMS-Knoten gezogen. Shunt mit etwa \qty{9,1}{\milli\ohm} ansetzen (R43 parallel zu RS), Kalibrierwert mit bekannter Last bestimmen.
- Aktor: Summe an J22 höchstens \qty{8}{\ampere}. Der Aktor liest den Strom aus 0x300 vom BMS-Knoten und schaltet darüber ab (Festlegung A6). Für den Pack zählt zusätzlich der Eingangsstrom von U14: Ist U14 voll belastet, bleiben für J22 höchstens etwa \qty{6,7}{\ampere}.
- HC-SR04P: TRIG an D0, ECHO an D1. Beim Warten auf ECHO eine Zeitgrenze setzen, damit ein fehlendes Echo die Schleife nicht blockiert.
- BMS-Knoten: JBD-UART über die Trennstufe an J5/3 (D4, TX → RXD an J4/2) und J5/4 (D5, RX ← TxD an J4/3), 9600 Bd, 8N1 (Datenblatt A01, Abschnitt 4.9). Das Datenprotokoll des JBD liegt nicht im Projekt.

## Offene Punkte

- [x] Platz für den Wannenstecker J5, J6, D1 und JP4 auf der Knotenplatine: vorhanden, die Platine misst \qty{43,11}{\milli\metre} mal \qty{92,55}{\milli\metre} (Stufe 3, 17.11.2026).
- [x] Leitungsweg von J6 zum CAN-Modul und zurück nach dem Routing: \qty{43,5}{\milli\metre}, \qty{0,0427}{\ohm}, unter dem Rechenwert von \qty{0,118}{\ohm} (Stufe 4, 20.11.2026).
- [ ] Flachbandkabel so konfektionieren, dass es an J5 auf der Seite der Nase abgeht, also über die Oberkante der Platine. Sonst liegt es über R3 bis R8 und dem XIAO.
- [x] Stiftleisten für JP2 bis JP4: zwölf Stück vorhanden (Angabe Nutzer, 17.11.2026).
- [ ] Vorhandene Stiftleisten prüfen: Stift \qty{0,64}{\milli\metre} im Quadrat, Raster \qty{2,54}{\milli\metre}.
- [ ] Widerstände \qty{330}{\ohm} aus dem Sortiment vor dem Bestücken messen: Körperlänge und Drahtdurchmesser, passend zu \qty{10,16}{\milli\metre} Lochabstand und \qty{0,8}{\milli\metre} Bohrung.
- [x] Anforderungen ändern: Der 5V-Pin wird über J6 und D1 gespeist. Steht seit 15.11.2026 in F12 und F13.
- [x] JP4 in die Anforderungen der Knotenplatine aufnehmen (Entscheidung Nutzer, 15.11.2026). Steht seit 17.11.2026 in F12, F13, S8 und S9.
- [ ] JP4: Spannungsfall über der gesteckten Brücke messen, im Mittel höchstens etwa 13 mV. Das prüft die angesetzten \qty{0,1}{\ohm}.
- [x] Sicherung im 5,2-V-Abgang von U14: entfällt (Entscheidung Nutzer, 15.11.2026).
- [x] U14: einstellbarer Wandler, Sollwert 5,2 V. Ein fester Wandler mit 5,0 V reicht rechnerisch nicht sicher.
- [x] D1: 1N5817 statt 1N5819 (Stufe 1 der Knotenplatine V0.2).
- [ ] Flachbandkabel durchmessen: Pin 1 auf Pin 1 bis Pin 10 auf Pin 10.
- [ ] Am aufgebauten Knoten VCC des CAN-Moduls messen: mindestens 4,5 V hinter D1 und JP4.
- [x] Ort des Steckers für 5 V: in der Zuleitung zu jedem J6 (Entscheidung Nutzer, 17.11.2026).
- [x] Steckertyp für 5 V: DEUTSCH DTM, 2-polig (Kalitec KALI-1402), als X15 in der Zuleitung zu jedem J6 (Entscheidung Nutzer, 21.11.2026; vorher AMP Superseal 1.5, 17.11.2026). XT60 bleibt den Akkus und der Ladebuchse X13 vorbehalten.
- [ ] DTM kaufen: vier Sets KALI-1402, Kontakte passend zu \qty{0,75}{\milli\metre\squared}, Inhalt des Sets vorher prüfen.
- [ ] DTM 2-polig nur für 5 V verwenden, beide Hälften jedes X15 mit „5 V“ beschriften.
- [ ] An jedem der vier X15 messen, bevor der Knoten zum ersten Mal angesteckt wird: an der Hälfte am Kabelbaum die Spannung (Plus in Kammer 1, \qtyrange{5,05}{5,25}{\volt}), am Anschlussstück des Knotens den Durchgang (Kammer 1 nach J6-1, Kammer 2 nach J6-2).
- [ ] TE-Produktspezifikation DTM (108-151010) im Projekt ablegen und gegenlesen (Steckzyklen, Kontaktwiderstand), dann X15 auf „Beleg“ setzen.
- [x] Kanalzuordnung des TC4428 am Datenblatt belegen: OUT A invertiert.
- [x] Gleichtaktbereich des LM393 an 3,3 V prüfen: REF unter 1,3 V.
- [x] Sperrspannung des LED-Streifens: nicht angegeben, D22 fängt Verpolung ab.
- [ ] Modul-K3 für zwei Adern: im Datenblatt nicht angegeben, Zwillings-Aderendhülsen nehmen.
- [x] BMS auswählen: JBD SP04S010A, 3S Li-ion, 20 A, UART, Common Port (Bauteilliste 21.11.2026; vorher Daly Smart BMS 3S 30A).
- [ ] Am BMS ohne Akku messen, ob J4/1 (GND) wie im Datenblatt auf B- liegt, danach die Trennung auslegen (K03).
- [ ] JBD: UART-Buchse (J4 oder „J5-UART“) und 3S-Belegung von J1 an der gelieferten Revision klären, Pegel an TxD und RXD und Spannung an VDD messen. Bis dahin UART vom XIAO getrennt lassen.
- [ ] JBD: Aktivierung nach dem Anschließen mit dem Lieferanten klären, das Datenblatt A01 nennt sie nicht.
- [ ] Ladeadapter DC5521 auf XT60: Polung vor dem ersten Anstecken mit dem Fluke messen, +12,6 V an XT60-Plus.
- [ ] Untersetzung des Motors klären, danach den Drehzahlgeber wählen.
- [x] Ultraschallmodul: HC-SR04P an D0 und D1, kein I2C.
- [ ] Typen für NTC und LDR festlegen.
- [ ] Bestellnummern ergänzen, wenn die Typen feststehen.

Aus der Gesamtprüfung vom 15.11.2026, für die Anforderungen an Aktorplatine und Akku:

- [ ] K02: Einschaltstrom der H4 begrenzen oder messen. Die Zellen sind für \qty{8}{\ampere} dauernd und \qty{13}{\ampere} kurzzeitig angegeben.
- [ ] K04: feste Pause beim Richtungswechsel festlegen und an den Gates messen.
- [ ] K05: Rückspeisung des Motors. Für den Faulhaber 2619 mit \qty{0,33}{\ampere} und \qty{2,2}{\milli\henry} unkritisch: In der Induktivität stecken etwa \qty{0,12}{\milli\joule}, C23 nimmt bis \qty{16}{\volt} etwa \qty{23}{\milli\joule} auf. Grenze für andere Motoren an J23 festlegen.
- [ ] K06: Abschaltung der Lastseite. S11 schaltet nur U14.
- [ ] K07: U14 unter Last prüfen (Spannung, Erwärmung, Welligkeit). Schutz gegen Überspannung bei Ausfall des Trimmers offen.
- [ ] Q25: Spannung zwischen Kollektor und Emitter bei angezogenem Relais messen.
- [x] Lastmasse: Der Strom von Motor und Lampen fließt nur über J22 zurück. X21/9 liegt über F22 an der Masse der Aktorplatine (Schaltplan 21.11.2026).
- [ ] Kühlkörper für Q21 bis Q24 auslegen: Wärmewiderstand und Typ festlegen. Die Kühlfahnen liegen auf Drain.
- [x] F21 auf \qty{10}{\ampere}, J22 bis \qty{8}{\ampere} Dauerlast (Festlegung Nutzer, 21.11.2026).
- [ ] F21 mit \qty{10}{\ampere} kaufen, Halter auf \qty{10}{\ampere} prüfen und im Kabel dicht an BT3+ setzen.
- [ ] Leitungen hinter F21 für \qty{10}{\ampere} ausführen, mindestens \qty{1,0}{\milli\metre\squared}, besser \qty{1,5}{\milli\metre\squared}; auf der Europlatine Draht oder Schiene statt Lochrasterpunkte.
- [ ] F22: Typ festlegen und Datenblatt im Projekt ablegen (Vorschlag Bourns MF-R010).
- [ ] Spannung zwischen J22 − und X21/9 bei Volllast messen, Richtwert unter \qty{0,1}{\volt}.
- [ ] Fehlerfall prüfen: J22 − abziehen, Last einschalten. F22 löst aus, das Flachbandkabel bleibt kalt.
- [ ] Pegel an X21 bei ausgelöster F22 bewerten: Die Masse der Aktorplatine liegt dann bis etwa \qty{12}{\volt} über der des Knotens.
