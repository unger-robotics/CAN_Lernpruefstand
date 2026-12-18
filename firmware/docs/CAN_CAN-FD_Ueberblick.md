---
title: "CAN & CAN-FD"
subtitle: "Überblick, Funktionsweise und systematische Fehlerdiagnose"
lang: de-DE
date: "2026-09-10"
version: "1.0"
type: lernnotiz
status: ausgearbeitet
tags:
  - CAN
  - CAN-FD
  - Kfz-Technik
  - Vernetzung
  - Fehlerdiagnose
  - Oszilloskop
evidenztypen:
  - Fachbuchdarstellung
  - Technische Primärquellen
  - Theoretische Herleitung
messdaten: "Keine eigenen Messungen; Spannungswerte sind Orientierungswerte."
buchgrundlage:
  autor: "Martin Frei"
  titel: "Fehlerdiagnose an vernetzten Systemen"
  untertitel: "Grundlagen, Diagnose, Wartung"
  auflage: "5. erweiterte Auflage"
  erschienen: "Oktober 2024"
  verlag: "Krafthand Medien"
  isbn: "978-3-87441-193-6"
  datei: "Frei-fehlerdiagnose-an-vernetzten-systemen-5(1).pdf"
  schwerpunkt: "Kapitel 2–6 und Kapitel 11"
---

# CAN & CAN-FD

**Leitfrage:** Wie übertragen Steuergeräte Informationen über CAN und CAN-FD, und wie lässt sich aus einem Messbefund eine belastbare Fehlerdiagnose ableiten?

Die Darstellung stützt sich auf die CAN-relevanten Abschnitte und Abbildungen in Martin Freis *Fehlerdiagnose an vernetzten Systemen*, 5. erweiterte Auflage, Oktober 2024. Technische Unklarheiten wurden ergänzend anhand von Primärquellen geprüft. Seitenangaben ohne weitere Quellenbezeichnung beziehen sich auf dieses Buch. Die Zahlenbeispiele sind theoretische Herleitungen; eigene Messdaten liegen nicht vor.

**CAN verbindet Steuergeräte über einen gemeinsamen Datenbus. CAN-FD erweitert dieses Prinzip um größere Nachrichten und eine optional schnellere Datenphase.** Für die Fehlerdiagnose bleiben Versorgung, Leitungen und Abschlusswiderstände entscheidend. Bei CAN-FD gewinnt zusätzlich die Signalqualität bei hoher Übertragungsgeschwindigkeit an Bedeutung.

Der Aufbau des Buches ergibt diesen Lernpfad:

| Buchstelle | Inhalt | Zentrale Frage |
| --- | --- | --- |
| Kapitel 2, S. 13–25 | Aufbau, Botschaften, Arbitrierung, Signalbilder | Wie entsteht eine CAN-Nachricht? |
| Kapitel 3, S. 27–39 | Fehlerbehandlung, Differenzsignale, Vernetzung, Gateway | Wie bleibt die Übertragung zuverlässig? |
| Kapitel 4, S. 41–59 | Low-Speed-CAN | Wie arbeitet ein fehlertoleranter Bus bei Leitungsfehlern weiter? |
| Kapitel 5, S. 61–70 | High-Speed-CAN | Welche Auswirkungen haben Kurzschlüsse, Unterbrechungen und falsche Abschlüsse? |
| Kapitel 6, S. 71–83 | Praktische Diagnosefälle | Wie lässt sich ein Fehler systematisch eingrenzen? |
| Kapitel 11, S. 125–131 | CAN-FD, anschließend Sicherheits- und Updatefragen | Was verändert sich gegenüber klassischem CAN? |

**Das Grundmodell besteht aus Datenverarbeitung, Protokoll und elektrischer Übertragung.** CAN steht für *Controller Area Network*. Das Buch zeigt die Aufteilung eines CAN-Teilnehmers auf S. 17–19.

| Bestandteil eines Steuergeräts | Aufgabe |
| --- | --- |
| **Mikrocontroller** – programmierbarer Rechner | Verarbeitet beispielsweise einen Temperatursensor und stellt den Messwert bereit. |
| **CAN-Controller** – Protokollbaustein | Bildet und prüft Nachrichten; übernimmt unter anderem Buszugriff, Prüfsumme und Bitstuffing. |
| **CAN-Transceiver** – elektrischer Sende- und Empfangsbaustein | Wandelt die digitalen Signale des Controllers in Spannungen auf CAN-H und CAN-L um und empfängt Bussignale. |

*Bitstuffing* bezeichnet das regelgebundene Einfügen zusätzlicher Bits, um unter anderem genügend Signalwechsel für die zeitliche Synchronisation bereitzustellen. Es gehört zu den Protokollaufgaben des Controllers. Die Zuordnung zum Transceiver auf S. 23 ist daher zu korrigieren. [Texas Instruments: CAN Physical Layer Requirements, S. 2–3](https://www.ti.com/lit/an/slla270/slla270.pdf)

Beispielsweise kann das Motorsteuergerät die Kühlmitteltemperatur senden. Andere Steuergeräte am selben Bus empfangen die Nachricht und übernehmen sie entsprechend ihrer Filterung und Software. Ein **Gateway**, also ein Verbindungssteuergerät zwischen Netzen, kann benötigte Informationen auf einen anderen Bus weitergeben. *(Buch: S. 17–19 und 35–36.)*

Dabei bezeichnet die **CAN-ID**, der Identifier, eine Nachricht und ihre Priorität. Sie ist nicht grundsätzlich eine eindeutige Steuergeräteadresse: Ein Steuergerät kann mehrere unterschiedliche IDs senden. Welche Temperatur oder Drehzahl die Datenbytes darstellen, ergibt sich erst aus der vereinbarten Signalbeschreibung. [CiA: Classical CAN](https://www.can-cia.org/can-knowledge/can-cc)

**Gleichzeitige Sendeversuche werden durch Arbitrierung entschieden.** Arbitrierung bedeutet, dass mehrere Sender den Buszugriff während der Übertragung des Arbitrierungsfeldes aushandeln.

Der dominante Zustand entspricht einer logischen **0**, der rezessive einer **1**. Dominant setzt sich elektrisch gegen rezessiv durch. Ein Sender, der während der Arbitrierung eine 1 sendet und eine 0 zurückliest, beendet seinen Sendeversuch und empfängt die weiterlaufende Nachricht.

Bei zwei gleichzeitig beginnenden Nachrichten mit einem 11-Bit-Identifier gewinnt beispielsweise `0x100` gegen `0x200`. **Das Verlieren der Arbitrierung ist kein Übertragungsfehler.** Eine bereits laufende Nachricht wird durch eine später anstehende Nachricht höherer Priorität nicht unterbrochen. *(Buch: S. 15–16; ergänzend [CiA: Classical CAN](https://www.can-cia.org/can-knowledge/can-cc).)*

**CAN-FD verändert vor allem Datenmenge und Übertragungsdauer.** FD steht für *Flexible Data Rate*, also flexible Datenrate.

| Merkmal | Klassisches CAN über High-Speed-Transceiver | CAN-FD |
| --- | --- | --- |
| Nutzdaten je Nachricht | $0$ bis $8\,\mathrm{Byte}$ | Bis zu $64\,\mathrm{Byte}$ |
| Identifier | $11$ oder $29\,\mathrm{Bit}$ | $11$ oder $29\,\mathrm{Bit}$ |
| Bitrate | Eine Bitrate für die gesamte Nachricht; bis $1\,\mathrm{Mbit/s}$ | Nominale Bitrate für Arbitrierung und Bestätigung, bis $1\,\mathrm{Mbit/s}$; optional höhere Bitrate in der Datenphase |
| Datenlängen oberhalb von $8\,\mathrm{Byte}$ | Nicht vorgesehen | $12$, $16$, $20$, $24$, $32$, $48$ oder $64\,\mathrm{Byte}$ |
| CRC – Prüfwert zur Fehlererkennung | $15\,\mathrm{Bit}$ | $17\,\mathrm{Bit}$ bis $16\,\mathrm{Byte}$ Nutzdaten, darüber $21\,\mathrm{Bit}$ |
| Remote-Frame – Datenanforderung auf CAN-Protokollebene | Unterstützt | Im FD-Format nicht unterstützt |

Das **FDF-Bit** kennzeichnet das FD-Format. Das **BRS-Bit**, *Bit Rate Switch*, aktiviert den Wechsel zur zweiten, vorab konfigurierten Bitrate. Ein FD-Frame kann auch ohne diesen Wechsel übertragen werden. *Frame* bedeutet hier eine vollständige CAN-Nachricht einschließlich ihrer Protokollfelder. *(Buch: S. 125–128; [CiA: CAN-FD](https://www.can-cia.org/can-knowledge/can-fd-the-basic-idea).)*

Ein gewähltes Rechenbeispiel verdeutlicht den Unterschied. Angenommen werden eine nominale Bitrate $R_\mathrm{N}$ und eine Datenbitrate $R_\mathrm{D}$:

$$
R_\mathrm{N}=500\,\mathrm{kbit/s},
\qquad
R_\mathrm{D}=2\,\mathrm{Mbit/s}.
$$

Die Dauer eines Bits ergibt sich aus der übertragenen Datenmenge von einem Bit, geteilt durch die Bitrate:

$$
t_\mathrm{Bit}=\frac{1\,\mathrm{Bit}}{R}.
$$

Damit folgen:

$$
\begin{aligned}
t_\mathrm{N}
&=\frac{1\,\mathrm{Bit}}{500\,000\,\mathrm{Bit/s}}
=2\,\mu\mathrm{s},\\
t_\mathrm{D}
&=\frac{1\,\mathrm{Bit}}{2\,000\,000\,\mathrm{Bit/s}}
=0{,}5\,\mu\mathrm{s}.
\end{aligned}
$$

Ein Bit dauert in der schnellen Phase somit ein Viertel der nominalen Bitzeit. Im Oszilloskop erscheinen entsprechend unterschiedlich breite Bits. Die vollständige Nachricht wird dadurch nicht pauschal viermal schneller, weil Teile weiterhin mit der nominalen Bitrate übertragen werden. *Evidenztyp: theoretische Herleitung aus den gewählten Bitraten, keine Messung.*

Auch die auf S. 125 genannten $10\,\mathrm{Mbit/s}$ sind keine Zusicherung für jeden Aufbau. Die erreichbare Datenrate hängt unter anderem von Transceivern, Leitungslängen, Abzweigungen und der zeitlichen Konfiguration ab. [CiA: Auslegung eines CAN-Netzes](https://www.can-cia.org/can-knowledge/designing-a-can-network)

**Für die elektrische Diagnose müssen Low-Speed-CAN und High-Speed-CAN getrennt betrachtet werden.** Der im Buch behandelte fehlertolerante Low-Speed-CAN besitzt andere Spannungspegel und kann bei bestimmten Leitungsfehlern im Eindrahtbetrieb weiterarbeiten. High-Speed-CAN und CAN-FD bieten diesen vorgesehenen Ersatzbetrieb nicht.

Die eingestellte Bitrate allein genügt zur Unterscheidung nicht: Auch ein High-Speed-Transceiver kann beispielsweise mit $125\,\mathrm{kbit/s}$ betrieben werden. Maßgeblich ist die elektrische Ausführung. *(Buch: S. 20–23 und 61–65.)*

Für ein typisches aktives High-Speed-CAN-Netz gelten folgende Orientierungswerte. Genaue Sollwerte und zulässige Abweichungen ergeben sich aus den jeweiligen Herstellerunterlagen.

| Buszustand | CAN-H gegen Masse | CAN-L gegen Masse | Differenz CAN-H − CAN-L |
| --- | ---: | ---: | ---: |
| Rezessiv, logische 1 | $\approx 2{,}5\,\mathrm{V}$ | $\approx 2{,}5\,\mathrm{V}$ | $\approx 0\,\mathrm{V}$ |
| Dominant, logische 0 | $\approx 3{,}5\,\mathrm{V}$ | $\approx 1{,}5\,\mathrm{V}$ | $\approx 2\,\mathrm{V}$ |

Der Empfänger wertet wesentlich die **Differenzspannung** aus:

$$
U_\mathrm{diff}=U_{\mathrm{CAN-H}}-U_{\mathrm{CAN-L}}.
$$

Für die angegebenen typischen Pegel ergibt sich:

$$
\begin{aligned}
U_{\mathrm{diff,rezessiv}}
&\approx 2{,}5\,\mathrm{V}-2{,}5\,\mathrm{V}
=0\,\mathrm{V},\\
U_{\mathrm{diff,dominant}}
&\approx 3{,}5\,\mathrm{V}-1{,}5\,\mathrm{V}
=2\,\mathrm{V}.
\end{aligned}
$$

Störungen, die beide Leitungen ähnlich beeinflussen, verändern diese Differenz weniger stark. Die Verdrillung unterstützt diese Störfestigkeit. *(Buch: S. 29–31; [CiA: High-Speed-CAN](https://www.can-cia.org/can-knowledge/can-hs-transmission).)*

Ein Multimeter zeigt bei laufender Kommunikation überwiegend einen zeitlichen Mittelwert. Das Oszilloskop zeigt zusätzlich Pegelwechsel, Flanken, Störungen und zeitliche Abläufe.

**Gleiche Spannungen auf CAN-H und CAN-L beweisen deshalb keinen Kurzschluss.** Im rezessiven Zustand sind sie beim intakten High-Speed-CAN normal. Die Zuordnung auf S. 79–80 ist als allgemeine Diagnoseregel zu pauschal. Erst der Verlauf bei erwarteter Kommunikation und ergänzende Messungen ermöglichen eine belastbare Fehlerzuordnung. Diese Schlussfolgerung ergibt sich bereits aus den normalen rezessiven Pegeln in der obigen Tabelle.

**Die Abschlusswiderstände verhindern Signalreflexionen an den Leitungsenden.** Bei einer üblichen linearen Verbindung liegt an jedem Ende ein Widerstand von $120\,\Omega$ zwischen CAN-H und CAN-L. Bei einer Gleichstrommessung erscheinen beide parallel.

Für zwei Widerstände gilt:

$$
R_\mathrm{gesamt}=\frac{R_1R_2}{R_1+R_2}.
$$

Mit $R_1=R_2=120\,\Omega$ folgt:

$$
R_\mathrm{gesamt}
=\frac{120\,\Omega\cdot120\,\Omega}{120\,\Omega+120\,\Omega}
=60\,\Omega.
$$

Für einen bekannten Aufbau mit genau diesen beiden Abschlüssen ergeben sich folgende Hinweise. Die idealisierte Rechnung vernachlässigt zusätzliche Belastungen durch angeschlossene Bauteile und die kleinen Leitungswiderstände.

| Messwert zwischen CAN-H und CAN-L | Mögliche Bedeutung |
| --- | --- |
| Etwa $60\,\Omega$ | Beide Abschlüsse sind elektrisch erreichbar. |
| Etwa $120\,\Omega$ | Ein Abschluss oder der Leitungsweg dorthin fehlt. |
| Etwa $40\,\Omega$ | Beispielsweise drei parallel angeschlossene $120\,\Omega$-Abschlüsse. |
| Nahe $0\,\Omega$ | Verdacht auf einen Kurzschluss zwischen den Leitungen. |

Die Messung erfolgt am nach Herstellervorgabe spannungsfreien Netz. Fahrzeugspezifische Abschlusskonzepte können abweichen.

**Ein Messwert von $60\,\Omega$ allein bestätigt noch keine korrekte Topologie.** Auch die Position der Abschlüsse ist entscheidend. *Topologie* bezeichnet die tatsächliche Anordnung von Leitungen, Abzweigungen und Teilnehmern. Die Aussage auf S. 126, die Position spiele eine untergeordnete Rolle und höhere Geschwindigkeit erfordere grundsätzlich kleinere Widerstände, ist nicht verallgemeinerbar. Der Abschluss richtet sich nach der **Wellenimpedanz**, einer elektrischen Eigenschaft der Übertragungsleitung. [Texas Instruments: CAN Physical Layer Requirements, S. 5–7](https://www.ti.com/lit/an/slla270/slla270.pdf)

**CAN überwacht die Übertragung mit mehreren Prüfverfahren.** Das Buch unterscheidet auf S. 27–29:

- **ACK-Fehler:** Die Empfangsbestätigung fehlt. ACK steht für *Acknowledgement*.
- **CRC-Fehler:** Empfangene Daten und berechneter Prüfwert passen nicht zusammen. CRC steht für *Cyclic Redundancy Check*, zyklische Redundanzprüfung.
- **Bitfehler:** Gesendeter und zurückgelesener Zustand widersprechen sich außerhalb erlaubter Situationen.
- **Formatfehler:** Festgelegte Teile des Nachrichtenformats sind verletzt.
- **Stuff-Fehler:** Die Regeln für eingefügte Synchronisationsbits sind verletzt.

Erkannte Übertragungsfehler führen üblicherweise zum Verwerfen und erneuten Senden der Nachricht. Fehlerzähler begrenzen dabei den Einfluss eines gestörten Teilnehmers bis zum Zustand **Bus-Off**, in dem dessen CAN-Schnittstelle nicht mehr am Busverkehr teilnimmt. *(Buch: S. 27–29; ergänzend [CiA: Classical CAN](https://www.can-cia.org/can-knowledge/can-cc).)*

Die CRC korrigiert bei CAN keine beschädigten Nutzdaten selbstständig; die Formulierung auf S. 128 ist hier irreführend. Außerdem bestätigt ein ACK lediglich den korrekten Empfang durch mindestens einen anderen Teilnehmer. Es beweist weder die Verarbeitung durch das gewünschte Steuergerät noch die physikalische Richtigkeit eines Sensorwerts. *(Buch: S. 28; [CiA: CRC-Verfahren](https://www.can-cia.org/can-knowledge/cyclic-redundancy-check-crc-in-can-frames).)*

**Für die Werkstatt ergibt sich daraus ein strukturierter Diagnoseablauf:**

1. **Beanstandung und Fehlerspeicher dokumentieren.** Welche Steuergeräte fehlen, welche melden lediglich fehlende Nachrichten?
2. **Vernetzung und Versorgung klären.** Betroffenen Bus, Gateway, Verbindungspunkte, Abschlüsse sowie Spannungs- und Masseversorgung bestimmen.
3. **Fehlerbild messen.** Widerstände unter passenden Messbedingungen; Spannungsverläufe bei definierter Busaktivität.
4. **Betroffenen Bereich eingrenzen.** Leitungszweige gezielt trennen und berücksichtigen, ob dabei Abschlusswiderstände oder andere Teilnehmer mit entfernt werden.
5. **Leitung, Versorgung und Steuergerät unterscheiden.** Ein nicht erreichbares Steuergerät ist noch kein Nachweis eines Steuergerätedefekts.
6. **Nach der Reparatur erneut prüfen.** Ursprungszustand herstellen, Funktion kontrollieren und Fehlerspeicher nach dem Löschen erneut auslesen.

Bei CAN-FD müssen Oszilloskop und gegebenenfalls Protokolldecoder auch die schnelle Datenphase erfassen können. Ein gutes Signal bei niedriger Bitrate belegt noch keinen zuverlässigen Betrieb bei höherer Datenrate. *(Buch: S. 71–83 und 129; ergänzend [CiA: Netzauslegung](https://www.can-cia.org/can-knowledge/designing-a-can-network).)*

Für den Einstieg eignet sich zuerst **S. 17–23**: Bausteine und Signalbilder. Danach folgen **S. 15–16** zur Arbitrierung, **S. 27–31** zur Fehlererkennung und anschließend **S. 125–129** als Erweiterung auf CAN-FD. Die Diagnosefälle auf **S. 61–83** verbinden diese Grundlagen mit konkreten Messentscheidungen.
