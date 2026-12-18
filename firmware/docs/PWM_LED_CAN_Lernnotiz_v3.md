---
title: "PWM, LED-Messung und CAN-Lernprüfstand"
subtitle: "Messwerte, elektrische Aufnahmeleistung, Wärmeverluste und CAN-Diagnose"
date: "2026-09-13"
created: "2026-09-12"
updated: "2026-09-13"
measurement_date: null
lang: de-DE
type: lern-und-messnotiz
version: "3.0"
status: "LED-DC-Auswertung aktualisiert; CAN statisch teilgeprüft; PWM und Kommunikation offen"
tags: [Elektronik, PWM, LED, Verlustleistung, Fluke-175, CAN, CAN-FD, MCP2518FD]
source_file: "PWM_LED_CAN_Lernnotiz_v2.md"
original_source_file: "PWM_LED_CAN_Lernnotiz(1).md"
companion_file: "Messprotokoll_LED_PWM_CAN_v2.md"
basis:
  - "Angehängte Lernnotiz Version 1.0: Gliederung und Grundlagen beibehalten"
  - "Korrigierte Nutzermesswerte aus dem Gespräch: aktuelle Rechenbasis"
  - "Herstellerunterlagen: ausdrücklich zugeordnete technische Ergänzungen"
measurements:
  instrument: "Fluke 175"
  led_condition: "Dauerlicht, keine PWM; Spannungen im Bereich V DC"
  led: "rot, 3 mm; HOTTECH DLE3MMR laut angegebener Bezugsquelle"
  supply_voltage_V: 3.279
  resistor_voltage_V: 1.527
  led_forward_voltage_V: 1.750
  led_resistance_display_ohm: 3896
  led_test_lead_resistance_ohm: 0.3
  can_board: "Soldered 333020 / MCP2518FD"
  can_board_revision: null
  can_jp1: "geschlossen"
  can_termination_display_ohm: 120.3
  can_test_lead_resistance_ohm: 0.5
  can_H_to_GND_V: 2.532
  can_L_to_GND_V: 2.502
  can_traffic_state: null
led_identification:
  manufacturer: "HOTTECH SEMICONDUCTOR"
  manufacturer_part_number: "DLE3MMR"
  supplier: "reichelt elektronik"
  supplier_part_number: "LED 3MM RT"
  supplier_product_id: "10228"
  source: "https://www.reichelt.de/de/de/shop/produkt/led_3_mm_bedrahtet_rot_191_mcd_50_-10228"
  datasheet: "https://cdn-reichelt.de/documents/datenblatt/A500/DLE3MMR_HOTTECH.pdf"
  source_checked: "2026-09-13"
  identification_basis: "Vom Nutzer genannte Bezugsquelle und dort verlinktes Herstellerdatenblatt"
  physical_part_or_batch_independently_verified: false
  datasheet_test_current_mA: 20
  datasheet_test_temperature_C: 25
  current_limit_ambiguity: "Datenblatt trennt IF 50 mA, IL 20 mA und IFP 220 mA; 50 mA nicht als Dauerfreigabe verwendet"
assumptions:
  - "LED und Vorwiderstand liegen in Reihe; tatsächlicher GPIO-Strompfad noch nicht dokumentiert"
  - "Widerstände nur spannungsfrei messen; damalige Messbedingungen noch zu bestätigen"
  - "119.8 Ohm gilt nur bei unkorrigierter 120.3-Ohm-Anzeige und passendem 0.5-Ohm-Leitungswert"
  - "CAN-Spannungsdifferenz stammt aus zwei DC-Einzelwerten, nicht aus einer direkten Differenzmessung"
  - "PWM-Ergebnisse sind Modellwerte, keine bereits erhobenen PWM-Messungen"
---

# PWM, LED-Messung und CAN-Lernprüfstand

**Leitfrage:** Welche elektrische Leistung nimmt der LED-Zweig auf, welcher Anteil ist Wärmeverlust, und was belegen die vorliegenden LED- und CAN-Messungen tatsächlich?

**Ergebnis vorab:** Der LED-Zweig nimmt ungefähr **$1{,}28\,\mathrm{mW}$ elektrische Leistung** auf. Davon werden am Vorwiderstand etwa **$0{,}598\,\mathrm{mW}$ als Wärme** umgesetzt. Die LED nimmt **$0{,}686\,\mathrm{mW}$ elektrisch** auf; ihre Aufteilung in Licht und Wärme ist nicht gemessen. Der CAN-Abschluss ist mit ungefähr $120\,\Omega$ plausibel, ein fehlerfreier CAN-Betrieb ist damit noch nicht nachgewiesen.

## 1. Messbasis: Was ist bekannt?

### 1.1 Aktueller LED-Datensatz

Die Spannungen wurden mit dem **Fluke 175 im Bereich `V⎓` bei dauerhaft eingeschalteter LED, ohne PWM** gemessen. Für die aktuelle Auswertung gelten ausschließlich die zuletzt korrigierten Werte.[^messwerte]

| Größe                                                         | Symbol               |                           Aktueller Wert | Evidenz                                                                                                     |
|---------------------------------------------------------------|----------------------|-----------------------------------------:|-------------------------------------------------------------------------------------------------------------|
| Versorgung, 3V3 gegen GND                                     | $U_V$                |                    $3{,}279\,\mathrm{V}$ | Nutzermesswert                                                                                              |
| Spannung direkt über dem Vorwiderstand                        | $U_R$                |                    $1{,}527\,\mathrm{V}$ | Nutzermesswert                                                                                              |
| Spannung direkt über der LED                                  | $U_F$                |                    $1{,}750\,\mathrm{V}$ | Nutzermesswert, kein Diodentest                                                                             |
| Vorwiderstand                                                 | $R$                  | $3{,}896\,\mathrm{k\Omega}=3896\,\Omega$ | Nutzerangabe der Widerstandsanzeige                                                                         |
| Kurzgeschlossene Messleitungen bei der LED-Widerstandsmessung | $R_{L,\mathrm{LED}}$ |                          $0{,}3\,\Omega$ | Frühere Nutzerangabe zu dieser Messung                                                                      |
| LED                                                           | —                    |   Rot, $3\,\mathrm{mm}$; HOTTECH DLE3MMR | Zuordnung über genannte Bezugsquelle, nicht aus Spannungsmessung identifiziert[^reichelt-led][^hottech-led] |

Der **Arbeitspunkt** ist eine bestimmte Kombination aus LED-Strom und LED-Spannung. Eine LED hat keine unter allen Bedingungen unveränderliche Durchlassspannung: Strom und Temperatur beeinflussen sie. Der Einzelmesswert identifiziert weder den LED-Typ noch die vollständige Kennlinie oder den zulässigen Maximalstrom.[^ti-led] **Die Typzuordnung ist nun über die vom Nutzer genannte Bezugsquelle möglich:** Reichelt führt den Artikel als HOTTECH DLE3MMR. Ein unabhängiger Abgleich des physischen Exemplars beziehungsweise seiner Charge wurde nicht durchgeführt.[^reichelt-led]

### 1.2 Aktueller CAN-Datensatz

| Größe                                                 | Symbol                   |                Nutzerangabe | Noch offener Kontext                                    |
|-------------------------------------------------------|--------------------------|----------------------------:|---------------------------------------------------------|
| Modul                                                 | —                        | Soldered 333020 / MCP2518FD | Boardrevision und Transceiver-Aufdruck                  |
| Abschlussjumper                                       | JP1                      |                 Geschlossen | Exakte Messpunkte und vom übrigen Bus getrennt?         |
| Widerstandsanzeige bei geschlossenem JP1              | $R_{T,\mathrm{Anzeige}}$ |           $120{,}3\,\Omega$ | Als Messung CAN_H gegen CAN_L interpretiert; bestätigen |
| Kurzgeschlossene Messleitungen bei dieser CAN-Messung | $R_{L,\mathrm{CAN}}$     |             $0{,}5\,\Omega$ | Rohanzeige noch nicht korrigiert?                       |
| CAN_H gegen Modul-GND                                 | $U_H$                    |       $2{,}532\,\mathrm{V}$ | Versorgung, Betriebsmodus und Busverkehr                |
| CAN_L gegen denselben GND                             | $U_L$                    |       $2{,}502\,\mathrm{V}$ | Gleicher, stabiler Betriebszustand?                     |

**Die $0{,}3\,\Omega$ und $0{,}5\,\Omega$ gehören zu unterschiedlichen Messungen.** Sie werden nicht vereinheitlicht. Die gemessenen $3{,}279\,\mathrm{V}$ gehören zur 3V3-/LED-Versorgung; sie sind **kein Messwert der 5-V-Busversorgung des CAN-Transceivers**.

### 1.3 Was noch nicht dokumentiert ist

Messdatum/-zeit, Umgebungstemperatur, Kalibrierstand, Wiederholungsmessungen, LED-Strompfad beziehungsweise GPIO-Polung, Modulrevision, Zahl der angeschlossenen CAN-Knoten und der Busverkehr während der Spannungsmessung sind offen. Es liegen einzelne mitgeteilte Anzeigen vor, keine Messreihen mit statistisch bestimmter Streuung.

### 1.4 Ergänzte LED-Quelle und Datenblattwerte

**Herkunft:** Der Nutzer nennt den Reichelt-Artikel **LED 3MM RT**, Produkt-ID **10228**, als Bezugsquelle. Die abgerufene Artikelseite und ihr verlinktes HOTTECH-Datenblatt nennen **DLE3MMR**. In dieser Notiz wird deshalb „DLE3MMR laut Bezugsquelle“ dokumentiert; die Messung selbst beweist keine Bauteilidentität.[^reichelt-led][^hottech-led]

Die nachfolgende Tabelle gibt **Herstellerangaben, keine Messwerte dieses Exemplars**, wieder. Die elektrischen/optischen Kennwerte auf PDF-Seite 2 beziehen sich auf $T_a=25\,{}^\circ\mathrm{C}$ und – in den entsprechend bezeichneten Zeilen – $I_F=20\,\mathrm{mA}$.[^hottech-led]

| Größe                           | Angabe im Datenblatt                                                         | Bedingung / Bedeutung                                                                                                                  |
|---------------------------------|------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------|
| Gehäuse                         | $3\,\mathrm{mm}$, rot diffus                                                 | PDF-Seite 1                                                                                                                            |
| Durchlassspannung $U_F$         | Min. $1{,}4\,\mathrm{V}$; typ. $1{,}8\,\mathrm{V}$; max. $2{,}5\,\mathrm{V}$ | Bei $20\,\mathrm{mA}$ und $25\,{}^\circ\mathrm{C}$; keine feste Spannung für jeden Strom                                               |
| Lichtstärke $I_v$               | Min. $141\,\mathrm{mcd}$; typ. $191\,\mathrm{mcd}$; max. $245\,\mathrm{mcd}$ | Bei $20\,\mathrm{mA}$ und $25\,{}^\circ\mathrm{C}$; nicht am Prüfstand gemessen                                                        |
| Dominante Wellenlänge           | $620$ bis $630\,\mathrm{nm}$                                                 | Bei $20\,\mathrm{mA}$; kein gemessenes Spektrum                                                                                        |
| Abstrahlwinkel $2\theta_{1/2}$  | Typ. $50^\circ$                                                              | Datenblattwert bei $20\,\mathrm{mA}$                                                                                                   |
| Dauerstrom, Tabellenzeile $I_L$ | $20\,\mathrm{mA}$                                                            | Grenzwerttabelle bei $25\,{}^\circ\mathrm{C}$; weitere Stromzeilen siehe Abschnitt 5.6                                                 |
| Leistungsgrenze $P_D$           | $90\,\mathrm{mW}$                                                            | „Power Dissipation“ in der Grenzwerttabelle bei $25\,{}^\circ\mathrm{C}$; **keine tatsächliche Aufnahme oder gemessene Wärmeleistung** |

**Wichtig:** Der Prüfstrom $20\,\mathrm{mA}$ ist nicht als Mindeststrom spezifiziert. Für den vorhandenen Versuchsaufbau bleibt der aus Messwerten berechnete Arbeitspunkt maßgeblich. Grenzwerte werden nicht als einzustellende Zielwerte behandelt.

## 2. Durchlassspannung und Widerstandsspannung messen

### 2.1 Bezugsaufbau und tatsächliche Verdrahtung

Für die Spannungsbilanz dient folgende Reihenschaltung als **Rechenmodell, nicht als bestätigter Verdrahtungsplan**:

```text
3V3 ── Vorwiderstand ── Anode [rote LED] Kathode ── GND
```

Ein tatsächlich beteiligter GPIO muss mit Pinbezeichnung, Ein-/Aus-Pegel und Strompfad ergänzt werden. Die gemessene Versorgung ersetzt nicht automatisch dessen tatsächlichen HIGH-Pegel unter Last.

Der Vorwiderstand bleibt bei Spannungsmessungen eingebaut. Vor Umverdrahtung die Versorgung ausschalten; einen GPIO nicht versehentlich mit einer festen Versorgung verbinden.

### 2.2 Messpunkte mit dem Fluke 175

Schwarze Messleitung in **`COM`**, rote in **`V/Ω`**; Gleichspannung **`V⎓`** wählen. Das Voltmeter liegt parallel zum jeweiligen Bauteil. Die Strombuchsen werden hierfür nicht verwendet.[^fluke-dc]

| Größe                              | Rote Messspitze                                           | Schwarze Messspitze          |
|------------------------------------|-----------------------------------------------------------|------------------------------|
| $U_V$                              | 3V3-Anschluss des Aufbaus                                 | Gemeinsamer GND-Bezugspunkt  |
| $U_F$                              | LED-Anode                                                 | LED-Kathode                  |
| $U_R$                              | Widerstandsanschluss auf der Seite des höheren Potenzials | Anderer Widerstandsanschluss |
| $U_\mathrm{GPIO}$, falls beteiligt | LED-schaltender GPIO                                      | Derselbe GND-Bezugspunkt     |

$$
U_F=U_\mathrm{Anode}-U_\mathrm{Kathode}
\qquad
I_F\approx\frac{U_R}{R}
$$

Eine Messung „Anode gegen Masse“ ist nur dann gleich $U_F$, wenn die Kathode direkt an Masse liegt. Eine Strommessung durch Auftrennen des Zweigs ist für diese Auswertung nicht erforderlich.

### 2.3 Widerstand und Messleitungen

Widerstand nur **spannungsfrei** messen, nach Trennen aller Versorgungen einschließlich USB. Bei einer Einzelbauteilmessung mögliche Parallelpfade ausschließen, gegebenenfalls einen Anschluss lösen.[^fluke-manual]

Für eine nicht bereits korrigierte Anzeige gilt näherungsweise:

$$
R_\mathrm{korr}=R_\mathrm{Anzeige}-R_\mathrm{Messleitungen}
$$

Für den LED-Widerstand wäre dies rechnerisch $3896-0{,}3=3895{,}7\,\Omega$. Im $6$-kΩ-Bereich beträgt die Anzeigeauflösung des Fluke 175 aber $1\,\Omega$. Deshalb wird ohne zusätzliche Genauigkeitsbehauptung weiter mit **$3896\,\Omega$** gerechnet. Eine bereits korrigierte Angabe darf nicht nochmals korrigiert werden.[^fluke-manual]

### 2.4 Abgrenzung zum Diodentest

Beim Diodentest erzeugt das Multimeter selbst die Prüfbedingungen. Dafür externe Versorgung trennen und Nebenpfade vermeiden. Das Ergebnis gehört zum Prüfstrom des Multimeters, nicht automatisch zum Betriebsstrom der Schaltung.[^fluke-diode]

Am Fluke 175 die gemeinsame Stellung Durchgang/Diodentest wählen und mit der gelben Taste die Diodenfunktion aktivieren. Die Anleitung beschreibt dies auf Seite 10. Oberhalb von $2{,}4\,\mathrm{V}$ zeigt diese Funktion `OL`; dies allein beweist bei unbekanntem LED-Typ keinen Defekt.[^fluke-manual]

**Die aktuelle Auswertung verwendet $U_F=1{,}750\,\mathrm{V}$ aus der Messung bei Dauerlicht.**

## 3. LED bei Dauerlicht: Spannung, Strom und Leistung

### 3.1 Messbasis und Annahmen

$$
U_V=3{,}279\,\mathrm{V},\qquad
U_R=1{,}527\,\mathrm{V},\qquad
U_F=1{,}750\,\mathrm{V},\qquad
R=3896\,\Omega
$$

LED und Widerstand werden als Reihenschaltung betrachtet. Die geringe Voltmeterbelastung und Veränderungen zwischen den Einzelmessungen werden für die Rechnung vernachlässigt. **Strom und Leistung werden berechnet, nicht als unmittelbar gemessene Größen ausgegeben.**

### 3.2 Zuerst die Spannungsbilanz prüfen

$$
U_R+U_F=1{,}527\,\mathrm{V}+1{,}750\,\mathrm{V}
=3{,}277\,\mathrm{V}
$$

$$
\Delta U=U_V-(U_R+U_F)
=\boxed{0{,}002\,\mathrm{V}=2\,\mathrm{mV}}
$$

Die Differenz beträgt rund $0{,}061\,\%$ der Versorgungsspannung. Für eine einfache Reihenschaltung ist sie mit der Messgenauigkeit vereinbar. Im $6$-V-DC-Bereich nennt Fluke für das 175 $1\,\mathrm{mV}$ Auflösung und $\pm(0{,}15\,\%\text{ des Messwerts}+2\,\mathrm{mV})$ unter den spezifizierten Bedingungen.[^fluke-manual]

**Die $2\,\mathrm{mV}$ sind kein eindeutig nachgewiesener GPIO- oder Leitungsverlust.** Für den Strom wird die direkt gemessene Widerstandsspannung verwendet, nicht die Differenz zweier anderer Messwerte.

### 3.3 Strom durch LED und Widerstand

$$
I_F\approx\frac{U_R}{R}
=\frac{1{,}527\,\mathrm{V}}{3896\,\Omega}
=0{,}00039194\,\mathrm{A}
$$

$$
\boxed{I_F\approx0{,}392\,\mathrm{mA}=392\,\mathrm{\mu A}}
$$

Der bestimmte Arbeitspunkt lautet somit:

$$
\boxed{U_F=1{,}750\,\mathrm{V}\quad\text{bei}\quad I_F\approx0{,}392\,\mathrm{mA}}
$$

Die erste Größe wurde gemessen, die zweite aus Messwerten hergeleitet.

### 3.4 Leistung am Vorwiderstand

Für den ohmschen Widerstand gilt:

$$
P_R=U_RI_F=I_F^2R=\frac{U_R^2}{R}
$$

$$
P_R=\frac{(1{,}527\,\mathrm{V})^2}{3896\,\Omega}
\approx\boxed{0{,}598\,\mathrm{mW}}
$$

Im stationären ohmschen Modell wird diese elektrische Leistung vollständig in Wärme umgesetzt. **Am Vorwiderstand ist $P_R$ daher zugleich die Wärmeverlustleistung.**

### 3.5 Elektrische Leistung der LED

$$
P_{\mathrm{LED,el}}=U_FI_F
=1{,}750\,\mathrm{V}\cdot\frac{1{,}527\,\mathrm{V}}{3896\,\Omega}
\approx\boxed{0{,}686\,\mathrm{mW}}
$$

Das ist die elektrische Aufnahmeleistung der LED. Die Aufteilung in abgegebene optische Strahlungsleistung und Wärme ist damit noch nicht bekannt.[^cree-thermal]

### 3.6 Aufnahmeleistung des LED-Zweigs

Aus den beiden Bauteilspannungen:

$$
P_{\mathrm{Zweig,el}}=(U_R+U_F)I_F
=P_R+P_{\mathrm{LED,el}}
\approx\boxed{1{,}284\,\mathrm{mW}}
$$

Die Gegenrechnung mit der Versorgung ergibt:

$$
P_{\mathrm{Versorgung,Zweig}}\approx U_VI_F
\approx1{,}285\,\mathrm{mW}
$$

Die rechnerische Differenz ist $\Delta U\,I_F\approx0{,}784\,\mathrm{\mu W}$. Da $\Delta U$ messtechnisch nicht als eigener Spannungsabfall gesichert ist, wird daraus **keine zusätzlich gemessene Verlustleistung** abgeleitet.

**Zusammenfassung: ungefähr $1{,}28\,\mathrm{mW}$ elektrische Aufnahmeleistung des LED-Zweigs.** Die Versorgung von Mikrocontroller und CAN-Modul ist darin nicht enthalten.

### 3.7 Ist diese Aufnahmeleistung gleich der Verlustleistung?

**Nicht vollständig.** Bei der gewünschten Funktion „Licht erzeugen“ ist die austretende optische Leistung Nutzleistung, während Wärme als Verlust betrachtet wird. Hier wird als Systemgrenze der LED-Zweig mit Widerstand und LED gewählt, nicht ein ganzer Raum, in dem das Licht später wieder absorbiert wird.

**Hersteller-Ergänzung:** Die Cree-Anwendungsschrift unterscheidet elektrische Eingangsleistung, Lichtabgabe und Wärme. Ihre prozentualen Beispiele für andere LED-Typen werden ausdrücklich **nicht** auf die vorhandene rote DLE3MMR übertragen.[^cree-thermal]

Für stationären Betrieb folgt aus der Energiebilanz:

$$
P_{\mathrm{LED,el}}
=P_{\mathrm{opt}}+P_{\mathrm{LED,th}}
$$

Dabei ist $P_{\mathrm{opt}}$ die aus der LED austretende optische Strahlungsleistung in Watt und $P_{\mathrm{LED,th}}$ die Wärmeabgabe der LED. Somit:

$$
\boxed{P_{\mathrm{LED,th}}=P_{\mathrm{LED,el}}-P_{\mathrm{opt}}}
$$

$$
\boxed{P_{\mathrm{Verlust,Zweig}}
=P_R+P_{\mathrm{LED,th}}
=P_{\mathrm{Zweig,el}}-P_{\mathrm{opt}}}
$$

| Größe                                             |                   Ergebnis | Bedeutung                                                          |
|---------------------------------------------------|---------------------------:|--------------------------------------------------------------------|
| Widerstandsleistung $P_R$                         |     $0{,}598\,\mathrm{mW}$ | Wärmeverlust im ohmschen Modell                                    |
| Elektrische LED-Leistung $P_{\mathrm{LED,el}}$    |     $0{,}686\,\mathrm{mW}$ | Wärme **plus** Licht                                               |
| Optische Strahlungsleistung $P_\mathrm{opt}$      |             Nicht bestimmt | Nicht aus $U_F$ und $I_F$ allein ableitbar                         |
| LED-Wärmeleistung $P_{\mathrm{LED,th}}$           |             Nicht bestimmt | Elektrische LED-Leistung minus optische Leistung                   |
| Elektrische Zweigleistung $P_{\mathrm{Zweig,el}}$ |     $1{,}284\,\mathrm{mW}$ | Aufnahmeleistung, keine vollständig bestimmte Wärmeverlustleistung |
| Gesamte Wärmeverlustleistung                      | Nicht vollständig bestimmt | $1{,}284\,\mathrm{mW}-P_\mathrm{opt}$                              |

Für eine konservative thermische Abschätzung kann die gesamte Aufnahmeleistung von rund $1{,}28\,\mathrm{mW}$ als Wärme angesetzt werden. Das ist eine **Abschätzung mit vernachlässigter Lichtabgabe**, keine Messung der tatsächlichen Wärme. Mit dem Fluke 175 allein lässt sich die optische Strahlungsleistung nicht bestimmen. Eine LED-Temperatur oder eine Lichthelligkeit wird aus den vorliegenden Werten ebenfalls nicht berechnet.

**Kein Doppelzählen:** $P_R+P_{\mathrm{LED,el}}$ ist bereits die Bauteilsumme. Die Versorgungsleistung darf nicht noch einmal hinzuaddiert werden.

### 3.8 Genauigkeit der Rechenwerte

Die Fluke-Spezifikation für Widerstand im $6$-kΩ-Bereich beträgt $\pm(0{,}9\,\%\text{ des Messwerts}+1\,\Omega)$. Die Anzeige $3896\,\Omega$ bedeutet daher nicht, dass der reale Widerstand auf $1\,\Omega$ genau bekannt ist. Die Spezifikationen gelten unter anderem ein Jahr ab Kalibrierung bei $18$ bis $28\,{}^\circ\mathrm{C}$; diese Bedingungen wurden nicht bestätigt.[^fluke-manual]

Die nachfolgenden Rechenstellen dienen der Nachvollziehbarkeit. Ein vollständiges Unsicherheitsbudget mit Wiederholbarkeit, Temperatur und Kontaktierung liegt nicht vor. Eine reine Geräte-Grenzbetrachtung steht im Messprotokoll.

### 3.9 Datenblatt und Messung richtig vergleichen

**Methodik:** Zuerst den Prüfstrom und die Temperatur des Herstellerwerts prüfen, erst danach mit dem eigenen Arbeitspunkt vergleichen. Das Datenblatt nennt $U_{F,\mathrm{typ}}=1{,}8\,\mathrm{V}$ bei $20\,\mathrm{mA}$ und $25\,{}^\circ\mathrm{C}$; die eigene LED-Spannung wurde bei einem berechneten Strom von ungefähr $0{,}392\,\mathrm{mA}$ und nicht dokumentierter Temperatur gemessen.[^hottech-led][^messwerte]

$$
\frac{I_{F,\mathrm{Messung}}}{I_{F,\mathrm{Datenblatt}}}
=\frac{0{,}391940\,\mathrm{mA}}{20\,\mathrm{mA}}
\approx0{,}0196=1{,}96\,\%
$$

Der Versuchsaufbau arbeitet also bei ungefähr **einem Fünfzigstel des Datenblatt-Prüfstroms**. Das ist kein Helligkeitsverhältnis. Die $1{,}750\,\mathrm{V}$ werden **nicht** durch $1{,}8\,\mathrm{V}$ ersetzt. Insbesondere ist „$1{,}750\,\mathrm{V}$ liegt zwischen $1{,}4$ und $2{,}5\,\mathrm{V}$“ allein keine gültige Datenblattprüfung: Die tabellierten Grenzen gelten bei einem anderen Prüfstrom.

Die typische Strom-Spannungs-Kurve auf PDF-Seite 4 zeigt die Stromabhängigkeit, stellt den Bereich um $0{,}392\,\mathrm{mA}$ aber nicht ausreichend aufgelöst dar. Daraus wird kein exakter Sollwert und keine bestandene Bauteilprüfung abgelesen.[^hottech-led] Die sinnvolle Dokumentation bleibt:

> DLE3MMR laut angegebener Bezugsquelle. Bei Dauerlicht wurde $U_F=1{,}750\,\mathrm{V}$ gemessen. Aus $U_R=1{,}527\,\mathrm{V}$ und $R=3896\,\Omega$ folgt $I_F\approx0{,}392\,\mathrm{mA}$. Umgebungstemperatur nicht dokumentiert; kein Test bei $20\,\mathrm{mA}$.

**Was bedeuten $191\,\mathrm{mcd}$ und $90\,\mathrm{mW}$ für die Wärmebilanz?**

$191\,\mathrm{mcd}=0{,}191\,\mathrm{cd}$ ist eine **Lichtstärke**, also eine richtungsbezogene, nach der Hellempfindlichkeit des Auges bewertete Größe. Sie ist nicht gleich optischer Strahlungsleistung in Watt. Auch die dominante Wellenlänge und der einzelne Abstrahlwinkel liefern ohne zusätzliche Modellannahmen keine vollständige räumliche und spektrale Leistungsbilanz.[^nist-candela]

Außerdem gilt die genannte Lichtstärke bei $20\,\mathrm{mA}$, nicht beim aktuellen Arbeitspunkt. Eine lineare Herunterskalierung auf etwa $2\,\%$ wird nicht als Messung oder garantierter Herstellerwert verwendet. Das Datenblatt enthält typische optische Kurven, aber keine individuelle Leistungsbestimmung bei $0{,}392\,\mathrm{mA}$.[^hottech-led]

Die $90\,\mathrm{mW}$ sind ein **Datenblatt-Grenzwert**. Die bereits berechneten $0{,}686\,\mathrm{mW}$ sind dagegen die tatsächliche elektrische LED-Aufnahme im angenommenen Messmodell. Daraus ergibt sich als bloßer Größenvergleich $0{,}686/90\approx0{,}76\,\%$; dies ist weder ein Wirkungsgrad noch eine gemessene thermische Auslastung.

**Folge:** Alle LED-Strom- und Leistungsrechnungen aus Abschnitt 3 bleiben unverändert. Die Quelle schließt die Lücke bei der Typzuordnung, nicht die Lücke bei der optischen Leistung:

$$
P_{\mathrm{Verlust,Zweig}}
=P_{\mathrm{Zweig,el}}-P_\mathrm{opt}
\approx1{,}284\,\mathrm{mW}-P_\mathrm{opt}
$$

Für eine numerisch gesicherte Wärmebilanz fehlt weiterhin eine geeignete optische Messung am tatsächlichen Arbeitspunkt. Das Fluke allein liefert diese Größe nicht.

## 4. PWM: Frequenz, Periodendauer und Tastgrad

### 4.1 Welche Größe beschreibt was?

**PWM** bedeutet *Pulsweitenmodulation*. Ein Ausgang wechselt zwischen LOW und HIGH. Die Frequenz beschreibt die Wiederholungen pro Sekunde, die Periodendauer die Dauer einer Wiederholung und der Tastgrad den Anteil der HIGH-Zeit an dieser Periode.[^fluke-pwm]

$$
T=t_H+t_L
\qquad
f=\frac{1}{T}
$$

Dabei sind $t_H$ die HIGH-Zeit und $t_L$ die LOW-Zeit.

Mit dem dimensionslosen Anteil $d_H$ zwischen $0$ und $1$ gilt:

$$
\boxed{d_H=\frac{t_H}{T}}
\qquad
\boxed{D_H=d_H\cdot100\,\%}
$$

Umgekehrt:

$$
\boxed{t_H=d_HT=\frac{d_H}{f}}
\qquad
\boxed{t_L=(1-d_H)T}
$$

**Aus Frequenz und $3{,}3\,\mathrm{V}$ Signalhöhe allein folgt kein bestimmter Tastgrad.** Dafür wird zusätzlich die HIGH-Zeit oder eine andere geeignete Messgröße benötigt.

### 4.2 Berechnung für die drei PWM-Frequenzen

Die folgenden Werte ergeben sich aus $T=1/f$ und $t_H=d_HT$:

| Frequenz $f$       |     Periodendauer $T$ |    $t_H$ bei $25\,\%$ |    $t_H$ bei $50\,\%$ |    $t_H$ bei $75\,\%$ |
|--------------------|----------------------:|----------------------:|----------------------:|----------------------:|
| $100\,\mathrm{Hz}$ |     $10\,\mathrm{ms}$ |  $2{,}5\,\mathrm{ms}$ |      $5\,\mathrm{ms}$ |  $7{,}5\,\mathrm{ms}$ |
| $1\,\mathrm{kHz}$  |      $1\,\mathrm{ms}$ | $250\,\mathrm{\mu s}$ | $500\,\mathrm{\mu s}$ | $750\,\mathrm{\mu s}$ |
| $5\,\mathrm{kHz}$  | $200\,\mathrm{\mu s}$ |  $50\,\mathrm{\mu s}$ | $100\,\mathrm{\mu s}$ | $150\,\mathrm{\mu s}$ |

**Beispiel:** Bei $1\,\mathrm{kHz}$ dauert eine Periode $1000\,\mathrm{\mu s}$. Eine HIGH-Zeit von $300\,\mathrm{\mu s}$ ergibt:

$$
D_H=\frac{300\,\mathrm{\mu s}}{1000\,\mathrm{\mu s}}\cdot100\,\%
=\boxed{30\,\%}
$$

Die LOW-Zeit beträgt dann $700\,\mathrm{\mu s}$.

### 4.3 HIGH-Tastgrad und LED-Einschaltdauer unterscheiden

**Aktiv-high:** Die LED leuchtet bei HIGH.

```text
GPIO ── 3,9 kΩ ── Anode [LED] Kathode ── GND
```

Dann gilt für den LED-Einschaltanteil:

$$
d_\mathrm{LED}=d_H
$$

**Aktiv-low:** Die LED leuchtet bei LOW; der GPIO nimmt den Strom auf.

```text
3,3 V ── 3,9 kΩ ── Anode [LED] Kathode ── GPIO
```

Dann gilt im idealen Schaltmodell:

$$
\boxed{d_\mathrm{LED}=1-d_H}
$$

Bei $25\,\%$ HIGH-Anteil wäre eine aktiv-low geschaltete LED somit $75\,\%$ der Zeit eingeschaltet. Entscheidend ist der Strompfad, nicht allein die Bezeichnung des Softwarewerts. Die Unterscheidung zwischen plus- und massegeschalteten Lasten ist auch bei der Tastgradauswertung in der Fahrzeugtechnik relevant.[^fluke-pwm]

## 5. PWM: Mittelwerte, Leistung und Messgrenzen

### 5.1 Tastgrad aus dem Spannungsmittelwert abschätzen

Für ein ideales Rechtecksignal mit bekannten Pegeln gilt:

$$
\overline U=d_HU_H+(1-d_H)U_L
\qquad
\boxed{D_H=\frac{\overline U-U_L}{U_H-U_L}\cdot100\,\%}
$$

**Rechenbeispiel, keine GPIO-Messung:** Wird $U_H=3{,}279\,\mathrm{V}$ und $U_L=0\,\mathrm{V}$ angenommen, entsprechen $1{,}6395\,\mathrm{V}$ Mittelwert einem HIGH-Anteil von $50\,\%$. Der tatsächlich gemessene 3V3-Wert ist dabei nur als Modellpegel eingesetzt; $U_H$ und $U_L$ am GPIO müssen unter Last separat geprüft werden.

Das Fluke 175 besitzt eine Frequenzmessung, aber keine eigene Tastgradanzeige in Prozent. Die direkte Bestimmung von $t_H$ und $T$ erfolgt am Oszilloskop. Eine DC-Anzeige ist nur dann für die Mittelwertformel geeignet, wenn das Messverfahren das betreffende PWM-Signal ausreichend korrekt erfasst.[^fluke-manual]

**Messpunkt beachten:** Der HIGH-Pegel des GPIO ist nicht die Durchlassspannung der LED und nicht die Spannung über dem Vorwiderstand.

### 5.2 Mittlerer LED-Strom

**Modellannahmen:** Während der Einschaltphase gelten dieselben Spannungen und derselbe Strom wie bei Dauerlicht. Während der Ausschaltphase fließt kein Strom; Flankenzeiten und Temperaturänderungen werden vernachlässigt.

$$
\boxed{\overline I_F=d_\mathrm{LED}I_\mathrm{ein}}
$$

Bei $50\,\%$ LED-Einschaltdauer:

$$
\overline I_F\approx0{,}5\cdot0{,}39194\,\mathrm{mA}
\approx\boxed{0{,}196\,\mathrm{mA}}
$$

**Die PWM halbiert hier die Einschaltdauer, nicht den eingeschalteten Strom.** Dieser bleibt im Modell ungefähr $0{,}392\,\mathrm{mA}$.[^ti-led]

### 5.3 Mittlere elektrische Leistungen

$$
\overline P_R=d_\mathrm{LED}I_\mathrm{ein}^{\,2}R
$$

$$
\overline P_{\mathrm{LED,el}}=d_\mathrm{LED}U_FI_\mathrm{ein}
\qquad
\overline P_{\mathrm{Zweig,el}}
=\overline P_R+\overline P_{\mathrm{LED,el}}
$$

**Sämtliche Tabellenwerte sind berechnete Modellwerte, keine bereits erhobenen PWM-Messungen.** Grundlage sind die aktuellen Dauerlichtdaten.

| LED-Einschaltdauer |         Mittlerer Strom | Widerstands-Wärmeleistung | Elektrische LED-Leistung | Elektrische Zweigleistung |
|--------------------|------------------------:|--------------------------:|-------------------------:|--------------------------:|
| $0\,\%$            |        $0\,\mathrm{mA}$ |          $0\,\mathrm{mW}$ |         $0\,\mathrm{mW}$ |          $0\,\mathrm{mW}$ |
| $25\,\%$           | $0{,}0980\,\mathrm{mA}$ |    $0{,}150\,\mathrm{mW}$ |   $0{,}171\,\mathrm{mW}$ |    $0{,}321\,\mathrm{mW}$ |
| $50\,\%$           |  $0{,}196\,\mathrm{mA}$ |    $0{,}299\,\mathrm{mW}$ |   $0{,}343\,\mathrm{mW}$ |    $0{,}642\,\mathrm{mW}$ |
| $75\,\%$           |  $0{,}294\,\mathrm{mA}$ |    $0{,}449\,\mathrm{mW}$ |   $0{,}514\,\mathrm{mW}$ |    $0{,}963\,\mathrm{mW}$ |
| $100\,\%$          |  $0{,}392\,\mathrm{mA}$ |    $0{,}598\,\mathrm{mW}$ |   $0{,}686\,\mathrm{mW}$ |    $1{,}284\,\mathrm{mW}$ |

Diese Mittelwerte sind bei $100\,\mathrm{Hz}$, $1\,\mathrm{kHz}$ und $5\,\mathrm{kHz}$ im idealisierten Modell gleich, sofern der Einschaltanteil und der eingeschaltete Strom gleich bleiben. Über subjektiv wahrgenommene Helligkeit wird damit keine lineare Aussage getroffen.

Für Widerstandsleistung ist grundsätzlich der quadratische zeitliche Verlauf maßgeblich:

$$
\boxed{\overline P_R=\frac{1}{T}\int_0^T\frac{u_R(t)^2}{R}\,\mathrm{d}t}
$$

Im Allgemeinen gilt deshalb **nicht** $\overline P_R=\overline I_F^{\,2}R$. Für ideale Rechteckstrompulse ist $I_\mathrm{RMS}=I_\mathrm{ein}\sqrt{d_\mathrm{LED}}$ und $\overline P_R=I_\mathrm{RMS}^2R$.

### 5.4 PWM-Mittelwert und LED-Durchlassspannung unterscheiden

Unter der zusätzlichen Annahme $U_{F,\mathrm{aus}}=0\,\mathrm{V}$ ergäbe sich bei $50\,\%$ Einschaltdauer:

$$
\overline U_\mathrm{LED}=0{,}5\cdot1{,}750\,\mathrm{V}
=0{,}875\,\mathrm{V}
$$

Das wäre der Spannungsmittelwert, nicht die Durchlassspannung während der eingeschalteten Phase. Tatsächlicher Aus-Pegel und Messverfahren sind zu berücksichtigen. Der vorliegende Wert $1{,}750\,\mathrm{V}$ wurde ausdrücklich bei Dauerlicht erfasst.

### 5.5 Praktische Stromauswertung bei PWM

Bei einer geeigneten Mittelwertmessung direkt über dem ohmschen Vorwiderstand gilt unabhängig von der LED-Kennlinie:

$$
\overline I_R=\frac{\overline U_R}{R}
$$

Bei einer reinen LED-Reihenschaltung ist dies näherungsweise der mittlere LED-Strom. Für die **Wärmeleistung** genügt dieser Spannungsmittelwert dagegen nicht; dafür ist der Effektivwert beziehungsweise der zeitliche Verlauf von $u_R(t)$ erforderlich. Dies ist eine mathematische Folge des Quadrierens, keine besondere CAN- oder LED-Eigenschaft.

### 5.6 Stromangaben der DLE3MMR nicht als pauschale PWM-Freigabe verwenden

**Quellenbefund:** Reichelt nennt im Beschreibungstext unter anderem $50\,\mathrm{mA}$ und $220\,\mathrm{mA}$, in den strukturierten elektrischen Werten aber $20\,\mathrm{mA}$. Diese Angaben werden nicht stillschweigend gleichgesetzt.[^reichelt-led] Die Grenzwerttabelle auf PDF-Seite 2 unterscheidet:[^hottech-led]

| Tabellenzeile                       |               Wert | Einordnung für den Prüfstand                                                                               |
|-------------------------------------|-------------------:|------------------------------------------------------------------------------------------------------------|
| $I_L$, „Continuous Forward Current“ |  $20\,\mathrm{mA}$ | Explizit als Dauerstrom bezeichnet                                                                         |
| $I_F$, „Forward Current“            |  $50\,\mathrm{mA}$ | Zusätzliche, nicht eindeutig von $I_L$ abgegrenzte Angabe; **keine daraus abgeleitete Dauerstromfreigabe** |
| $I_{FP}$, „Peak Forward Current“    | $220\,\mathrm{mA}$ | Impulsgrenzwert; englische Fußnote: Impulsbreite $\le10\,\mathrm{ms}$ und Tastgrad $\le10\,\%$             |

Die englischsprachige Impulsfußnote ist hier ausdrücklich als solche wiedergegeben. Sie ersetzt weder eine vollständige thermische Auslegung noch die Belastbarkeitsprüfung eines GPIO. Bei ungeklärter Hochstromauslegung ist Herstellerklärung erforderlich; für diesen Lernaufbau wird daraus keine Stromerhöhung abgeleitet.

Die geplanten $25\,\%$, $50\,\%$ und $75\,\%$ LED-Einschaltdauer erfüllen **nicht** die $\le10\,\%$-Bedingung für den genannten Spitzenstrom. Das ist keine Einschränkung der geplanten PWM bei ungefähr $0{,}392\,\mathrm{mA}$: Hier wird nicht der Impulsgrenzwert ausgenutzt. Der vorhandene Vorwiderstand bleibt für die bisherige Messreihe unverändert. Aus einer höheren PWM-Frequenz entsteht keine Erlaubnis für beliebig hohe Stromspitzen.

## 6. Parallelschaltung: Warum ergeben zwei 120-Ω-Widerstände 60 Ω?

Für zwei parallel geschaltete Widerstände gilt:

$$
\frac{1}{R_\parallel}=\frac{1}{R_1}+\frac{1}{R_2}
$$

Daraus folgt:

$$
\boxed{R_\parallel=\frac{R_1R_2}{R_1+R_2}}
$$

Einsetzen ergibt:

$$
120\,\Omega\parallel120\,\Omega
=\frac{120\,\Omega\cdot120\,\Omega}{120\,\Omega+120\,\Omega}
=\frac{14400\,\Omega^2}{240\,\Omega}
=\boxed{60\,\Omega}
$$

In einer Rechenzeile sind die Klammern erforderlich:

```text
R_parallel = (R1 * R2) / (R1 + R2)
```

`a*b/a+b` wäre wegen der Rechenreihenfolge nicht die gesuchte Formel.

### Bedeutung für Highspeed-CAN und CAN FD

Bei einem üblichen linearen Highspeed-CAN-Bus sitzt **an jedem Leitungsende ein $120\,\Omega$-Abschluss zwischen CAN_H und CAN_L**. Die Abschlüsse passen zur Leitungsimpedanz und vermindern Reflexionen. Das gilt auch für die entsprechende Highspeed-CAN-FD-Verkabelung.[^ni-can]

Spannungsfrei erscheinen die beiden Abschlüsse bei der Widerstandsmessung parallel. Daraus folgen idealisiert:

| Wirksame $120\,\Omega$-Abschlüsse | Rechnerischer Gesamtwiderstand |
|-----------------------------------|-------------------------------:|
| Einer                             |                  $120\,\Omega$ |
| Zwei                              |                   $60\,\Omega$ |
| Drei                              |                   $40\,\Omega$ |

**Zwei räumlich verteilte $120\,\Omega$-Abschlüsse sind nicht durch einen einzelnen $60\,\Omega$-Widerstand irgendwo am Bus ersetzbar.** Gleicher Gleichstromwiderstand bedeutet nicht gleichen Leitungsabschluss.[^ni-can]

Vor der Widerstandsmessung sämtliche Versorgungen einschließlich USB trennen und Spannungsfreiheit prüfen.[^fluke-manual] Ein Messwert von ungefähr $60\,\Omega$ ist eine Plausibilitätsprüfung, kein vollständiger Nachweis für richtige Verdrahtung, Signalqualität oder fehlerfreie Kommunikation.

## 7. CAN: Highspeed, Lowspeed und CAN FD unterscheiden

**CAN** steht für *Controller Area Network*. Zwei unterschiedliche Ebenen sind auseinanderzuhalten: Die elektrische Übertragung bestimmt unter anderem Pegel und Abschluss; das Protokoll bestimmt Aufbau und Verarbeitung der Telegramme.[^ni-can]

| Begriff                                  | Ebene                                       | Kerneigenschaft                                                                              |
|------------------------------------------|---------------------------------------------|----------------------------------------------------------------------------------------------|
| **Highspeed-CAN, HS-CAN**                | Elektrische Übertragung, ISO 11898-2        | Differenzielle Übertragung auf CAN_H und CAN_L; bei Classical CAN bis $1\,\mathrm{Mbit/s}$   |
| **Lowspeed-/Fault-Tolerant-CAN, LS-CAN** | Andere elektrische Übertragung, ISO 11898-3 | Bis $125\,\mathrm{kbit/s}$; kann bestimmte Leitungsfehler durch Einleiterbetrieb überbrücken |
| **Classical CAN**                        | Protokoll                                   | Bis zu $8$ Nutzdatenbytes pro Datenframe                                                     |
| **CAN FD**                               | Protokollerweiterung                        | Bis zu $64$ Nutzdatenbytes; optional schnellere Datenphase                                   |

Die Einordnung der elektrischen Varianten folgt der NI-Dokumentation, die Lowspeed-Eigenschaften dem NXP-Datenblatt und die Protokollerweiterung der Bosch-Beschreibung.[^ni-can][^nxp-ls][^bosch-fd]

### 7.1 Eine niedrige Bitrate erzeugt keinen Lowspeed-Transceiver

Ein Highspeed-CAN-Transceiver bleibt bei einer Einstellung von beispielsweise $125\,\mathrm{kbit/s}$ elektrisch ein Highspeed-CAN-Transceiver. Die kleinere Zahl erzeugt keine fehlertolerante Lowspeed-Schnittstelle. Lowspeed-CAN besitzt außerdem ein anderes Abschlusskonzept; die $60\,\Omega$-Prüfregel ist darauf nicht unverändert übertragbar.[^ni-can][^nxp-ls]

### 7.2 Was CAN FD verändert

**FD** bedeutet *Flexible Data Rate*. **BRS** bedeutet *Bit Rate Switching*, also Umschalten der Bitrate innerhalb des FD-Telegramms.[^bosch-fd][^mcp2518fd]

Ein mögliches Konfigurationsbeispiel lautet:

$$
f_\mathrm{Bit,nominal}=500\,\mathrm{kbit/s}
\qquad
f_\mathrm{Bit,Daten}=2\,\mathrm{Mbit/s}
$$

Die **Arbitrierung**, also die Entscheidung, welcher Teilnehmer senden darf, erfolgt mit der nominalen Bitrate. Bei aktiviertem BRS wird für den dafür vorgesehenen Teil des FD-Telegramms die höhere Datenbitrate verwendet. Nicht das gesamte Telegramm läuft schneller; CAN FD ist auch ohne Bitratenumschaltung möglich.[^mcp2518fd]

FD-fähige Controller können auch klassische Telegramme verarbeiten. Gewöhnliche Classical-CAN-Controller können FD-Telegramme dagegen als Fehler behandeln. Für den einfachen Prüfstand sollen deshalb beide aktiven Teilnehmer den gewählten FD-Betrieb unterstützen; ein beliebig gemischter Betrieb ist nicht vorauszusetzen.[^cia-hybrid]

### 7.3 CAN_H und CAN_L sind keine zwei Busarten

**CAN_H und CAN_L bezeichnen die beiden Busleitungen, nicht „Highspeed“ und „Lowspeed“.**

Für den ATA6561 bei $5\,\mathrm{V}$ Busversorgung sind im normalen Betrieb folgende typische Pegel anschaulich; sie sind keine festen Grenzwerte und nicht auf alle Betriebsmodi übertragbar.[^ata6561]

| Buszustand          |              CAN_H gegen GND |              CAN_L gegen GND | Differenz $U_\mathrm{diff}$ |
|---------------------|-----------------------------:|-----------------------------:|----------------------------:|
| Rezessiv, logisch 1 | ungefähr $2{,}5\,\mathrm{V}$ | ungefähr $2{,}5\,\mathrm{V}$ |    ungefähr $0\,\mathrm{V}$ |
| Dominant, logisch 0 | ungefähr $3{,}5\,\mathrm{V}$ | ungefähr $1{,}5\,\mathrm{V}$ |    ungefähr $2\,\mathrm{V}$ |

$$
U_\mathrm{diff}=U_\mathrm{CAN\_H}-U_\mathrm{CAN\_L}
$$

Die Abschlüsse liegen zwischen den Busleitungen, nicht zwischen $3{,}3\,\mathrm{V}$ und Masse. Bei angenommenen $2\,\mathrm{V}$ Differenzspannung ergibt sich für beide Abschlüsse zusammen:

$$
I_\mathrm{Abschluss}=\frac{2\,\mathrm{V}}{60\,\Omega}
\approx\boxed{33{,}3\,\mathrm{mA}}
$$

Das ist der berechnete Strom durch die Abschlusswiderstände während dieses Zustands, nicht die gesamte Modulstromaufnahme.

## 8. Was lässt sich mit dem Soldered 333020 umsetzen?

### 8.1 Aussagen des angehängten Datenblatts

Das hochgeladene Datenblatt **„Soldered 333020 CAN Transceiver MCP2518“** bestätigt auf Seite 1 einen MCP2518FD, einen zusätzlichen CAN-Transceiver, SPI, CAN 2.0B, CAN FD und einen zuschaltbaren $120\,\Omega$-Abschluss. Es nennt auf dieser Seite jedoch nicht den genauen zusätzlichen Transceivertyp.[^soldered-upload]

### 8.2 Ergänzende Herstellerunterlagen: Controller und Transceiver

Die bereits herangezogene Hersteller-Stückliste für **Boardrevision V1.2.0** nennt **MCP2518FDT-E/SL** und **ATA6561-GAQW-N**. Die tatsächliche Revision des vorhandenen Moduls wurde im Gespräch nicht bestätigt.[^soldered-bom]

**MCP2518FD – Controller:** Bearbeitet das CAN-Protokoll und kommuniziert über **SPI**, eine serielle Peripherieschnittstelle, mit dem Mikrocontroller.[^mcp2518fd]

**ATA6561 – Transceiver:** Übersetzt zwischen den Logiksignalen des Controllers und der elektrischen Highspeed-CAN-Busschnittstelle.[^ata6561]

```text
Mikrocontroller
      ↕ SPI
MCP2518FD: CAN-Protokoll
      ↕ TX/RX-Logiksignale
ATA6561: elektrische Busschnittstelle
      ↕
CAN_H / CAN_L
```

Aus dieser Bestückung folgt:

| Vorhaben                             | Mit unverändertem Modul dieser Bestückung                           |
|--------------------------------------|---------------------------------------------------------------------|
| Highspeed-Classical-CAN              | Ja                                                                  |
| CAN FD auf geeignetem Highspeed-Bus  | Ja                                                                  |
| Highspeed-CAN mit kleinerer Bitrate  | Ja, bei passender Konfiguration                                     |
| Echtes fehlertolerantes Lowspeed-CAN | Nein; dafür wäre eine andere elektrische Schnittstelle erforderlich |

### 8.3 Versorgung und maximale Bitrate nicht verwechseln

Der ATA6561 benötigt an **VCC $4{,}5$ bis $5{,}5\,\mathrm{V}$**. Seine separate Logikversorgung VIO unterstützt $3{,}3\,\mathrm{V}$. Ein $3{,}3$-V-GPIO-Pegel bedeutet deshalb nicht, dass die gesamte Platine an jedem Versorgungsanschluss mit $3{,}3\,\mathrm{V}$ betrieben werden darf.[^ata6561]

Die knappe Spannungsangabe im angehängten Produktdatenblatt ist keine vollständige Anschlussanweisung. Für den konkreten Versorgungsanschluss und die Logikpegel ist der Schaltplan der tatsächlich vorhandenen Boardrevision maßgeblich.[^soldered-upload][^soldered-hardware]

Der **MCP2518FD-Controller unterstützt bis $8\,\mathrm{Mbit/s}$ Datenbitrate**, der genannte **ATA6561 bis $5\,\mathrm{Mbit/s}$**. Daraus folgt keine Zusicherung für einen vollständigen Prüfstand mit $8\,\mathrm{Mbit/s}$. Ebenso ist die erreichbare Datenrate nicht allein durch einen Bausteinwert nachgewiesen.[^mcp2518fd][^ata6561]

### 8.4 Abschlussjumper

Laut Soldered verbindet **JP1** im geschlossenen Zustand den Abschlusswiderstand. Für einen Bus mit genau zwei Modulen an den beiden Leitungsenden ist daher an beiden Enden der Abschluss zu aktivieren. Bei weiteren Knoten wird nicht an jedem Modul zusätzlich abgeschlossen.[^soldered-hardware][^ni-can]

### 8.5 Vorliegende Messung: JP1 geschlossen

**Nutzermessung:** Anzeige $120{,}3\,\Omega$, Kurzschlusswert der Messleitungen $0{,}5\,\Omega$.[^messwerte]

**Voraussetzungen für die folgende Interpretation:** Gemessen wurde zwischen CAN_H und CAN_L am spannungsfreien Modul, ohne weiteren externen Abschluss; die Anzeige ist noch nicht rechnerisch korrigiert. Diese Prüfbedingungen sind noch zu bestätigen. Direkt über dem geschlossenen JP1 selbst wäre der Brückenwiderstand zu prüfen, **nicht der $120$-Ω-Busabschluss**.

$$
R_{T,\mathrm{korr}}\approx120{,}3\,\Omega-0{,}5\,\Omega
=\boxed{119{,}8\,\Omega}
$$

$$
\varepsilon_R=\frac{119{,}8-120}{120}\cdot100\,\%
\approx-0{,}17\,\%
$$

**Bewertung:** Der Wert ist mit einem nominellen $120$-Ω-Abschluss plausibel. $119{,}8\,\Omega$ ist ein korrigierter Schätzwert des gemessenen Pfads, keine unabhängige Präzisionsbestimmung des ausgebauten Widerstands. Messgerät, Kontakte und angeschlossene Elektronik begrenzen die Aussage.

Das Fluke 175 hat im $600$-Ω-Bereich $0{,}1\,\Omega$ Auflösung und $\pm(0{,}9\,\%+2\text{ Zählimpulse})$ Genauigkeit. Bei $120{,}3\,\Omega$ entspricht das bereits etwa $\pm1{,}28\,\Omega$ für die Rohmessung, zusätzlich zur Unsicherheit einer separat abgezogenen Leitungsanzeige.[^fluke-manual] Eine Widerstandstoleranzklasse wird aus den rund $0{,}17\,\%$ Abweichung nicht abgeleitet.

Bei zwei angeschlossenen Busenden sind ungefähr $60\,\Omega$ zu erwarten, nicht $120\,\Omega$. Ein zweiter Abschluss und der Gesamtbus wurden noch nicht vermessen. Bei offenem JP1 entfällt der zugeschaltete $120$-Ω-Pfad; wegen der übrigen Elektronik ist **nicht automatisch `OL`** zu erwarten.

### 8.6 Vorliegende CAN-Spannungsanzeigen

Die Nutzerangaben lauten:

$$
U_H=2{,}532\,\mathrm{V},\qquad U_L=2{,}502\,\mathrm{V}
$$

Aus den beiden DC-Anzeigen ergeben sich rechnerisch:

$$
\boxed{U_{\mathrm{diff,DC}}=U_H-U_L=0{,}030\,\mathrm{V}=30\,\mathrm{mV}}
$$

Die **Gleichtaktspannung** bezeichnet den Mittelwert beider Leiterpotenziale gegen denselben Massebezug:

$$
\boxed{U_{\mathrm{CM,DC}}=\frac{U_H+U_L}{2}=2{,}517\,\mathrm{V}}
$$

**Interpretation, kein gesicherter Betriebsnachweis:** Beide Anzeigen liegen nahe dem typischen rezessiven Pegel eines versorgten Highspeed-CAN-Transceivers. Bei tatsächlich ruhendem Bus und geeignetem Normalbetrieb sind sie damit vereinbar.[^ata6561]

**Nicht ableitbar:** Ob der Bus während der Messung durchgehend rezessiv war, ob Telegramme gesendet werden, welche Bitrate oder welches Telegrammformat aktiv ist und ob die Kommunikation fehlerfrei funktioniert. Die zwei nacheinander erfassten Multimeterwerte bilden keine simultane Signalform ab. Seltener Busverkehr, zeitliche Mittelung und Änderungen zwischen den Messungen bleiben möglich.[^tek-can]

Eine direkte DC-Messung CAN_H gegen CAN_L im gleichen stabilen Zustand ist als Gegenprobe vorgesehen. Für Pegel während einzelner Bits, Flanken und Telegramme sind Oszilloskop und CAN-Dekodierung erforderlich. **CAN_H und CAN_L sind keine 3,3-V-GPIO-Ausgänge.**

### 8.7 Verlustleistung der CAN-Abschlüsse

Ein Abschlusswiderstand setzt die an ihm aufgenommene elektrische Leistung in Wärme um. Für **einen** Abschluss und den tatsächlichen zeitlichen Spannungsverlauf zwischen CAN_H und CAN_L gilt:

$$
\boxed{\overline P_T=\frac{1}{T_M}\int_0^{T_M}\frac{u_\mathrm{diff}(t)^2}{R_T}\,\mathrm{d}t}
$$

$T_M$ ist hier das Beobachtungsintervall, nicht zwingend eine PWM-Periode. Ein CAN-Signal ist ein Datenstrom, kein PWM-Signal mit festem Tastgrad.

**Rechenbeispiel, nicht gemessen:** Bei $U_\mathrm{diff}=2\,\mathrm{V}$ während eines dominanten Bits und $R_T=120\,\Omega$:

$$
P_{T,\mathrm{dominant}}=\frac{(2\,\mathrm{V})^2}{120\,\Omega}
\approx33{,}3\,\mathrm{mW}
$$

An zwei gleichen Abschlüssen entstehen zusammen ungefähr $66{,}7\,\mathrm{mW}$ während dieses Zustands. Im vereinfachten Modell mit rezessiv $0\,\mathrm{V}$ wird der Zeitmittelwert mit dem Anteil dominanter Zeit $d_\mathrm{dom}$ multipliziert. Dieser Anteil ist weder automatisch die Busauslastung noch der LED-Tastgrad.

**Die gemeldeten $30\,\mathrm{mV}$ aus der Differenz der DC-Anzeigen dürfen nicht ungeprüft quadriert werden, um daraus die tatsächliche Abschluss-Wärmeleistung im Datenverkehr zu bestimmen.** Allgemein gilt $\overline{u^2}\ne\overline u^{\,2}$. Die tatsächliche mittlere Abschlussleistung bleibt deshalb offen.

Die elektrische Aufnahmeleistung des ganzen CAN-Moduls benötigt eine eigene Messung an seinen Versorgungseingängen. Sie ist weder aus CAN_H gegen Masse noch aus dem LED-Strom ableitbar. Bei ihrer Wärmebilanz ist zusätzlich zu beachten, dass Energie über den Bus abgegeben oder von anderen Sendern aufgenommen werden kann.

## 9. Verbindung der Themen im Lernprüfstand

**Versuchsvorschlag, noch kein bestätigter Aufbau oder Messerfolg:** Zwei Mikrocontroller mit je einem Soldered-Modul tauschen Stellwerte aus. CAN_H wird mit CAN_H, CAN_L mit CAN_L verbunden; für den nicht isolierten Kleinspannungsprüfstand wird eine gemeinsame Masseverbindung vorgesehen. Die beiden Busenden erhalten ihre Abschlüsse.

```text
Knoten A
Taster einlesen → Frequenz und Tastgrad festlegen
                         ↓
            Werte als CAN-Nachricht übertragen
                         ↓
Knoten B
Werte empfangen → lokale PWM erzeugen → LED ansteuern
```

**Über CAN werden die Zahlen für Frequenz und Tastgrad übertragen, nicht die einzelnen PWM-Pulse.** Die PWM entsteht lokal am empfangenden Mikrocontroller.

Als Konfigurationsbeispiele können zunächst **Classical CAN mit $500\,\mathrm{kbit/s}$** und anschließend **CAN FD mit $500\,\mathrm{kbit/s}$ nominal sowie $2\,\mathrm{Mbit/s}$ Datenbitrate** untersucht werden. Die LED-PWM kann unabhängig davon zwischen $100\,\mathrm{Hz}$, $1\,\mathrm{kHz}$ und $5\,\mathrm{kHz}$ wechseln.

Die Versuchsgrößen bleiben getrennt: **CAN-Bitrate** beschreibt die Kommunikation, **PWM-Frequenz** die lokalen Schaltperioden und **PWM-Tastgrad** die zeitliche Einschaltdauer. Für wenige Steuerwerte genügt bereits Classical CAN; CAN FD dient hier dem zusätzlichen Vergleich.

## 10. Ergebnis, Grenzen und nächste Messungen

### 10.1 Aktueller Befund

| Teilprüfung                     | Befund                                                       | Grenze                                                                           |
|---------------------------------|--------------------------------------------------------------|----------------------------------------------------------------------------------|
| LED-Spannungsbilanz             | $2\,\mathrm{mV}$ Rest; messtechnisch plausibel               | Kein eindeutig lokalisierter Zusatzverlust                                       |
| LED-Arbeitspunkt                | $1{,}750\,\mathrm{V}$ bei berechneten $0{,}392\,\mathrm{mA}$ | Typ über Bezugsquelle zugeordnet; Temperatur und unabhängige Strommessung fehlen |
| Elektrische Zweigleistung       | Etwa $1{,}28\,\mathrm{mW}$                                   | Nicht gleich vollständig bestimmter Wärmeverlust                                 |
| Widerstands-Wärmeleistung       | Etwa $0{,}598\,\mathrm{mW}$                                  | Unter den erläuterten Mess-/Modellannahmen                                       |
| LED-Wärme und optische Leistung | Nicht bestimmt                                               | Optischer Nachweis fehlt                                                         |
| CAN-JP1-Abschluss               | $120{,}3\,\Omega$ roh, bedingt $119{,}8\,\Omega$ korrigiert  | Einzelmodul/Messpunkte/Spannungsfreiheit bestätigen                              |
| CAN-DC-Pegel                    | H: $2{,}532\,\mathrm{V}$; L: $2{,}502\,\mathrm{V}$           | Mit rezessivem Pegelniveau vereinbar; Zustand nicht bewiesen                     |
| PWM und CAN-Kommunikation       | Noch nicht messtechnisch nachgewiesen                        | Zeitverläufe, Konfiguration und Fehlerprotokolle fehlen                          |

Das separate **Messprotokoll `Messprotokoll_LED_PWM_CAN_v2.md`** enthält die Rohdaten, Rechenwerte, Messpunkte, Prüfzustände und ausfüllbare Tabellen für LED, PWM, CAN-Abschlüsse, CAN-Pegel, Versorgung und Kommunikation.

Für den nächsten Schritt sind vor allem der reale LED-Strompfad, die CAN-Modulversorgung, ein zweiter Abschluss samt Gesamtbusmessung und ein aufgezeichneter Zwei-Knoten-Kommunikationstest relevant. Die bisher fehlende LED-Widerstandsspannung und der Widerstandswert liegen nun vor und werden nicht mehr als offene Messlücke geführt.

### 10.2 Änderungsnachweis gegenüber den bisherigen Fassungen

| Bereich                       | Frühere Grundlage / Zwischenstand                                               | Aktueller Stand                                                                       |
|-------------------------------|---------------------------------------------------------------------------------|---------------------------------------------------------------------------------------|
| LED-Spannung                  | Erstwert $1{,}751\,\mathrm{V}$                                                  | Neueste Messung $1{,}750\,\mathrm{V}$                                                 |
| Versorgung                    | Zunächst $3{,}3\,\mathrm{V}$ angenommen; später $3{,}238\,\mathrm{V}$ gemeldet  | Korrigierter Wert $3{,}279\,\mathrm{V}$                                               |
| Widerstandsspannung           | Zunächst $1{,}549\,\mathrm{V}$ berechnet; später $1{,}519\,\mathrm{V}$ gemeldet | Korrigierter Messwert $1{,}527\,\mathrm{V}$                                           |
| Vorwiderstand                 | Nennwert $3900\,\Omega$                                                         | Anzeige $3896\,\Omega$                                                                |
| LED-Strom                     | Etwa $0{,}397\,\mathrm{mA}$ aus alten Nennwerten                                | Etwa $0{,}392\,\mathrm{mA}$ aus aktuellen Messwerten                                  |
| Elektrische Zweigleistung     | Etwa $1{,}311\,\mathrm{mW}$                                                     | Bauteilsumme etwa $1{,}284\,\mathrm{mW}$                                              |
| Leistungsbegriff              | Elektrische Leistung erläutert                                                  | Wärmeverlust und optische Leistung explizit getrennt                                  |
| LED-Quelle (neu in 3.0)       | Hersteller und Typ bislang unbekannt                                            | HOTTECH DLE3MMR laut Reichelt-Quelle; Datenblattwerte und Prüfbedingungen aufgenommen |
| Optische Angaben (neu in 3.0) | Kein typspezifischer Bezug                                                      | Lichtstärke nicht als Strahlungsleistung verwendet; Wärmeaufteilung weiterhin offen   |
| Stromgrenzen (neu in 3.0)     | Kein LED-Datenblatt zugeordnet                                                  | 20-/50-/220-mA-Angaben und Impulsbedingungen getrennt dokumentiert                    |
| CAN                           | Grundlagen und Versuchsplanung                                                  | Erste statische Messungen aufgenommen, Funktionsnachweis offen                        |

Frühere Werte stehen ausschließlich in diesem Änderungsnachweis. Die nicht zusammenpassende frühere Spannungsbilanz wird nicht mit dem korrigierten Datensatz vermischt. Das Erstellungsdatum dieses Dokuments ist **kein nachgewiesenes Messdatum**.

---

[^ti-led]: Texas Instruments: *LED Temperature Protection by Vf Monitoring*, SLVAEB5, Mai 2019, insbesondere Abschnitt 4 „Vf vs Temperature“ und 4.1 „PWM Current“. Hersteller-Anwendungsschrift; nicht das Datenblatt der vorhandenen 3-mm-LED. <https://www.ti.com/lit/pdf/slvaeb5>.

[^fluke-dc]: Fluke: *How to Measure DC Voltage with a Digital Multimeter*. Herstelleranleitung zur Gleichspannungsmessung. <https://www.fluke.com/en-us/learn/blog/digital-multimeters/how-to-measure-dc-voltage-with-a-digital-multimeter>.

[^fluke-diode]: Fluke: *How to Test Diodes with a Digital Multimeter*. Herstelleranleitung zu Prüfbedingungen und Polung. <https://www.fluke.com/en-us/learn/blog/digital-multimeters/how-to-test-diodes>.

[^fluke-manual]: Fluke: *175, 177, 179 – Bedienungshandbuch*, Rev. 3, April 2023, deutsch. Gedruckte Seiten 3–4: Messfunktionen; Seite 9: Spannungs- und Widerstandsmessung; Seite 10: Diodenprüfung; Seite 12: Frequenzmessung; Seiten 15 und 17: Bedingungen und elektrische Genauigkeitsspezifikationen. Erneut geprüft am 13. September 2026. <https://media.fluke.com/50a36ad5-8a82-4741-b406-b10800c13cc9_original%20file.pdf>.

[^fluke-pwm]: Fluke: *What is Duty Cycle?* Herstellererläuterung zu Einschaltanteil, Mittelwert und plus-/massegeschalteten Lasten. <https://www.fluke.com/en-us/learn/blog/electrical/what-is-duty-cycle>.

[^ni-can]: NI: *CAN Physical Layer and Termination Guide*, Stand 15. August 2024. Herstellerdokumentation zu elektrischen CAN-Varianten und Abschlusskonzepten. <https://www.ni.com/en/support/documentation/supplemental/09/can-physical-layer-and-termination-guide.html>.

[^nxp-ls]: NXP: *TJA1054 – Fault-tolerant CAN transceiver*, Rev. 4, 3. August 2010, insbesondere Seite 1 und Abschnitt 6. Herstellerdatenblatt als Beispiel für echte Lowspeed-/Fault-Tolerant-Hardware. <https://www.nxp.com/docs/en/data-sheet/TJA1054.pdf>.

[^bosch-fd]: Bosch: *CAN FD Protocol*. Primärbeschreibung der Protokollerweiterung. <https://www.bosch-semiconductors.com/products/ip-modules/can-protocols/can-fd/>.

[^mcp2518fd]: Microchip: *MCP2518FD – External CAN FD Controller with SPI Interface*, DS20006027B, 2019–2020. Insbesondere Seite 1 sowie Abschnitte 1 und 2. <https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/External-CAN-FD-Controller-with-SPI-Interface-DS20006027B.pdf>.

[^cia-hybrid]: Tony Adamson, NXP: *Hybridization of CAN and CAN FD networks*, iCC 2015, CAN in Automation, insbesondere Seite 03-9 zu klassischen Controllern auf einem FD-Bus. Technischer Konferenzbeitrag, hier nur für die grundsätzliche Protokollverträglichkeit verwendet. <https://www.can-cia.org/fileadmin/cia/documents/proceedings/2015_adamson.pdf>.

[^ata6561]: Microchip: *ATA6560/1 – High-Speed CAN Transceiver with Standby Mode, CAN FD Ready*, DS20005991B, 2018–2019. Seite 1: Typ und Bitrate; Seite 10: Versorgung; Seite 11: typische Buspegel. <https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/20005991B.pdf>.

[^soldered-upload]: Soldered: *CAN Transceiver MCP2518 board datasheet*, PN 333020. Im Gespräch hochgeladene Datei „Soldered 333020 CAN Transceiver MCP2518.pdf“, insbesondere Seite 1. Die Formulierung „Voltage: 2.7V i 5V“ wird nicht als vollständiger Beleg für die Versorgung der gesamten Platine interpretiert.

[^soldered-bom]: Soldered Electronics: *CAN Transceiver MCP2518 board BOM.csv*, Hardware-Repository, OUTPUTS/V1.2.0; Bauteile U2 und U3. Im Gespräch abgerufene Hersteller-Stückliste. <https://github.com/SolderedElectronics/CAN-Transceiver-MCP2518-board-hardware-design/blob/main/OUTPUTS/V1.2.0/CAN%20Transceiver%20MCP2518%20board%20BOM.csv>.

[^soldered-hardware]: Soldered: *CAN Transciever MCP2518 – Hardware details*, insbesondere „Jumper Details“ und versionsbezogene Hardwareunterlagen. <https://docs.soldered.com/mcp2518/hardware/>.


[^messwerte]: Quelle der empirischen Angaben: die vom Nutzer in diesem Gespräch mitgeteilten und zuletzt korrigierten Werte. LED: 3V3–GND $3{,}279\,\mathrm{V}$; Widerstand $1{,}527\,\mathrm{V}$; LED $1{,}750\,\mathrm{V}$; $R=3896\,\Omega$. CAN: JP1 geschlossen; $120{,}3\,\Omega$ Anzeige, $0{,}5\,\Omega$ Messleitungen; CAN_H–GND $2{,}532\,\mathrm{V}$ und CAN_L–GND $2{,}502\,\mathrm{V}$. Keine unabhängige Fernmessung oder Serienmessung; Messdatum nicht angegeben.

[^cree-thermal]: **Neu ergänzte Herstellerquelle zur Wärme-/Lichtbilanz:** Cree: *Thermal Management of Cree XLamp LEDs*, CLD-AP05, Rev. 3M, 2020, Seite 5 „Heat Generation“. Hersteller-Anwendungsschrift, gehostet bei Mouser. Nur die grundsätzliche Energieaufteilung wird verwendet; keine Wirkungsgradzahl dieses Dokuments wird der vorhandenen roten DLE3MMR zugewiesen. <https://www.mouser.com/pdfDocs/XLampThermalManagement.pdf>. Geprüft am 13. September 2026.

[^tek-can]: **Neu ergänzte Herstellerquelle zur dynamischen Prüfung:** Tektronix: *CAN Bus Troubleshooting and Decoding with Oscilloscopes*. Grundlage für die Trennung zwischen statischer Pegelprüfung, Signalform und Telegrammanalyse. <https://www.tek.com/en/solutions/industry/automotive-test-solutions/in-vehicle-networks/can-bus-troubleshooting-oscilloscope-can-bus-decoder>. Geprüft am 13. September 2026.

[^reichelt-led]: **Vom Nutzer genannte LED-Bezugsquelle:** reichelt elektronik, Artikel „LED 3MM RT“, Produkt-ID 10228, Hersteller HOTTECH SEMICONDUCTOR, Hersteller-Teilenummer DLE3MMR. Artikelseite am 13. September 2026 abgerufen. <https://www.reichelt.de/de/de/shop/produkt/led_3_mm_bedrahtet_rot_191_mcd_50_-10228>. Die sichtbaren 20-/50-/220-mA-Angaben werden getrennt dokumentiert; keine unabhängige Identifikation des physischen Exemplars.

[^hottech-led]: **Zugeordnetes Herstellerdatenblatt:** HOTTECH, *DLE3MMR — Specification for LED Product*, 6 PDF-Seiten, von der genannten Reichelt-Seite verlinkt. PDF-Seite 1: Bauform; Seite 2: elektrische/optische Kennwerte, Grenzwerte und englische Impulsfußnote; Seite 4: typische Kennlinien. Tabelle und Kennlinien am 13. September 2026 visuell geprüft. <https://cdn-reichelt.de/documents/datenblatt/A500/DLE3MMR_HOTTECH.pdf>. Keine eindeutig ausgewiesene Revisionskennung/Datierung übernommen.

[^nist-candela]: **Ergänzende metrologische Begriffsklärung:** NIST, *Candela*, insbesondere die Unterscheidung zwischen richtungsbezogener Lichtstärke, spektraler Bewertung und radiometrischer Leistung. <https://www.nist.gov/si-redefinition/candela>. Ergänzend *SI Units – Luminous Intensity*: <https://www.nist.gov/pml/owm/si-units-luminous-intensity>. Abgerufen am 13. September 2026. Keine Messung der vorliegenden LED.
