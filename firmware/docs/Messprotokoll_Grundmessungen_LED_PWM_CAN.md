---
title: "Messprotokoll: Grundmessungen LED, PWM und CAN"
date: "2026-09-13"
measurement_date: null
lang: de-DE
version: "3.0-kurz"
status: "Vorhandene Messwerte eingetragen; übrige Prüfungen offen"
instrument: "Fluke 175"
source_protocol: "Messprotokoll_LED_PWM_CAN_v2(1).md"
source_schematic: "CAN_Lernpruefstand_2x_XIAO_2x_MCP2518_16x9(2).svg"
tags: [Messprotokoll, Grundmessungen, LED, PWM, CAN]
---

# Grundmessungen: LED, PWM und CAN

**Leitfrage:** Stimmen Versorgung, LED-/Tasterfunktion und die grundlegenden CAN-Anschlüsse?

Messdatum: __________ · Gemessener Knoten / Modul: __________

Vorhandene Werte sind übernommen; Zuordnung zu Knoten A/B noch eintragen. Am anderen Knoten getrennt wiederholen. **Offen = nicht gemessen oder nicht dokumentiert.**[^protokoll]

## Vorbereitung

**Widerstand:** Alle Versorgungen einschließlich USB trennen, Spannungsfreiheit prüfen. Einzelne Widerstände ohne verfälschende Parallelpfade messen, gegebenenfalls einen Anschluss lösen. **Spannung:** Fluke auf `V⎓`, Leitungen in `COM` und `V/Ω`; parallel zum Bauteil messen. Keine Strommessung erforderlich.

**Nach beigefügtem Schaltbild:**[^plan]

- LED: `3V3 → 3,9 kΩ → LED → D0 / GPIO1`. **Aktiv LOW:** LED an, wenn D0 LOW ist.
- Taster: `D1 / GPIO2 → Taster → GND`; externer $10\,\mathrm{k\Omega}$-Pull-up nach 3V3, interner Pull-up aus. Offen = HIGH, gedrückt = LOW.
- CAN: CAN_H mit CAN_H, CAN_L mit CAN_L und GND mit GND verbinden; JP1 an beiden Busenden geschlossen.

Tatsächlicher Aufbau stimmt mit dem Plan überein: __________

## 1. Widerstände – Versorgung AUS

| Messung | Messpunkte / Zustand | Erwartung | Vorhandener Wert / neue Messung |
|---|---|---|---|
| LED-Vorwiderstand | Direkt über dem Widerstand, ohne Nebenpfade | Etwa $3{,}9\,\mathrm{k\Omega}$ | **$3{,}896\,\mathrm{k\Omega}=3896\,\Omega$** |
| Erster CAN-Abschluss | Einzelmodul vom Bus getrennt; JP1 zu; CAN_H gegen CAN_L | Etwa $120\,\Omega$ | **$120{,}3\,\Omega$ Anzeige** |
| Zweiter CAN-Abschluss | Anderes Modul einzeln; JP1 zu; CAN_H gegen CAN_L | Etwa $120\,\Omega$ | Offen: __________ |
| Gesamter CAN-Bus | Beide Module verbunden, beide JP1 zu; CAN_H gegen CAN_L | Etwa $60\,\Omega$ | Offen: __________ |

Gemeldete Messleitungswiderstände: **LED-Messung $0{,}3\,\Omega$**, **CAN-Messung $0{,}5\,\Omega$**. Bei Wiederholung durch Kurzschließen der Messspitzen neu prüfen. Nur von unkorrigierten Anzeigen abziehen:

$$
R_{\mathrm{CAN,korr}}\approx120{,}3\,\Omega-0{,}5\,\Omega=119{,}8\,\Omega
\qquad
120\,\Omega\parallel120\,\Omega=60\,\Omega
$$

**Offen bei der bisherigen CAN-Widerstandsmessung:** Spannungsfreiheit, Messung zwischen H/L am getrennten Einzelmodul und unkorrigierte Anzeige bestätigen. Nicht direkt über JP1 messen. Für die LED-Rechnung bleibt $R=3896\,\Omega$ die gerundete Grundlage.

## 2. Versorgung und LED – Dauerlicht, keine PWM

D0 nach Plan dauerhaft LOW schalten. Für Messungen gegen Masse denselben GND-Punkt verwenden.

| Messgröße | Messpunkte | Vorhandener Wert / neue Messung |
|---|---|---|
| 3V3-Versorgung | XIAO 3V3 gegen GND | **$3{,}279\,\mathrm{V}$** |
| CAN-Modulversorgung | 5-V-Anschluss laut Plan gegen Modul-GND | Offen: __________ V; Orientierung etwa $5\,\mathrm{V}$ |
| Widerstandsspannung $U_R$ | Direkt über dem LED-Vorwiderstand; Rot auf der 3V3-Seite | **$1{,}527\,\mathrm{V}$** |
| LED-Spannung $U_F$ | Anode gegen Kathode | **$1{,}750\,\mathrm{V}$** |
| LED-Ausgang bei Dauerlicht | D0 / GPIO1 gegen GND | Offen: __________ V; nach Plan nahe $0\,\mathrm{V}$ |

### Kurze Auswertung

$$
I_F\approx\frac{U_R}{R}=\frac{1{,}527\,\mathrm{V}}{3896\,\Omega}
\approx\boxed{0{,}392\,\mathrm{mA}}
$$

| Berechnete Größe | Formel | Ergebnis |
|---|---|---:|
| Widerstands-Wärmeleistung | $P_R=U_R^2/R$ | $0{,}598\,\mathrm{mW}$ |
| Elektrische LED-Leistung | $P_{\mathrm{LED}}=U_F I_F$ | $0{,}686\,\mathrm{mW}$ |
| Elektrische Aufnahme des Zweigs | $P_R+P_{\mathrm{LED}}$ | $1{,}284\,\mathrm{mW}$ |

**Aufnahmeleistung ist nicht vollständig Wärmeverlust:** Der Widerstand erzeugt Wärme; die LED gibt Licht und Wärme ab. Eine optische Messung gehört nicht zu dieser Grundprüfung.

Spannungs-Gegenprobe: $3{,}279-1{,}527-1{,}750=0{,}002\,\mathrm{V}$. Der Rest von $2\,\mathrm{mV}$ ist kein separat gemessener GPIO-Spannungsabfall; D0 dafür direkt messen.

## 3. Taster – Versorgung EIN

Mit `V⎓` jeweils **D1 / GPIO2 gegen GND** messen. Die Erwartungen folgen dem beigefügten Tasterzweig.

| Tasterzustand | Erwartung | Messwert |
|---|---|---|
| Nicht gedrückt | Nahe der 3V3-Versorgung, HIGH | Offen: __________ V |
| Gedrückt | Nahe $0\,\mathrm{V}$, LOW | Offen: __________ V |

## 4. PWM – vier grundlegende Prüfpunkte

**PWM = Pulsweitenmodulation.** $D_{\mathrm{LED}}$ bezeichnet hier den zeitlichen LED-Einschaltanteil. Nach Plan ist das der **LOW-Anteil an D0**, nicht sein HIGH-Anteil:

$$
D_{\mathrm{LED}}=100\,\%-D_H
$$

Frequenz mit der Hz-Funktion an **D0 gegen GND** prüfen. Den Spannungsmittelwert anschließend mit `V⎓` **direkt über dem LED-Vorwiderstand** erfassen.

| Eingestellte Frequenz | LED-Einschaltanteil | Erwarteter Spannungsmittelwert über R, Modell | Angezeigte Frequenz | Gemessener DC-Wert über R |
|---|---:|---:|---|---|
| $1\,\mathrm{kHz}$ | $25\,\%$ | Etwa $0{,}382\,\mathrm{V}$ | __________ Hz | __________ V |
| $1\,\mathrm{kHz}$ | $50\,\%$ | Etwa $0{,}764\,\mathrm{V}$ | __________ Hz | __________ V |
| $1\,\mathrm{kHz}$ | $75\,\%$ | Etwa $1{,}145\,\mathrm{V}$ | __________ Hz | __________ V |
| $5\,\mathrm{kHz}$ | $50\,\%$ | Etwa $0{,}764\,\mathrm{V}$ | __________ Hz | __________ V |

**Modellwerte:** $\overline U_R\approx(D_{\mathrm{LED}}/100\,\%)\cdot1{,}527\,\mathrm{V}$; unveränderten Ein-Zustand und etwa $0\,\mathrm{V}$ über R im Aus-Zustand angenommen. Höherer Einschaltanteil → höherer Mittelwert; Frequenzwechsel allein → ungefähr gleicher Mittelwert.

DC-Werte nur bei geeigneter Mittelwerterfassung als grobe Plausibilitätsprüfung verwenden. **Das Fluke 175 zeigt keinen Tastgrad in Prozent an.** Eine genaue Tastgrad-/Signalformprüfung benötigt ein Oszilloskop und gehört nicht zum Grundumfang.

## 5. CAN-Pegel – Versorgung EIN

Für vergleichbare Ruhewerte: Beide Module versorgt, passende Betriebsart, keine gesendeten Telegramme. **Dieser Zustand ist für die bisherigen Werte noch nicht bestätigt.**

CAN-Betriebszustand bei Messung: __________

| Messgröße | Messpunkte | Orientierung bei ruhendem Bus im passenden Normalbetrieb | Vorhandener Wert / neue Messung |
|---|---|---|---|
| CAN_H | CAN_H gegen Modul-GND | Etwa $2{,}5\,\mathrm{V}$ | **$2{,}532\,\mathrm{V}$** |
| CAN_L | CAN_L gegen denselben GND | Etwa $2{,}5\,\mathrm{V}$ | **$2{,}502\,\mathrm{V}$** |
| Differenz direkt | Rot an CAN_H, Schwarz an CAN_L; `V⎓` | Nahe $0\,\mathrm{V}$ | Offen: __________ V |

Aus den beiden vorhandenen Anzeigen folgt $2{,}532-2{,}502=0{,}030\,\mathrm{V}$. Das sind **$30\,\mathrm{mV}$ berechnete Differenz**, keine direkte oder zeitaufgelöste Messung. Die Pegel sind mit Ruhe vereinbar, belegen aber keine funktionierende Datenübertragung.

## 6. Einfache CAN-Funktionsprobe

**Ergänzender Grundtest:** Mit passender Firmware und übereinstimmender CAN-Konfiguration eine bekannte Nachricht senden. Empfang und Inhalt am anderen Knoten prüfen.

CAN-Modus: __________ · Nominale Bitrate: __________ · Bei CAN FD Datenbitrate / BRS: __________

| Richtung | Gesendete Kennung und Daten | Tatsächlich empfangene Kennung und Daten | Stimmen überein? |
|---|---|---|---|
| A → B | __________ | __________ | __________ |
| B → A | __________ | __________ | __________ |

Ein Sendeaufruf allein genügt nicht. Die Probe prüft den Empfang, **nicht dauerhaft fehlerfreien Betrieb oder CAN-FD-Signalqualität**.

**Gesamtbefund / Auffälligkeiten:** ______________________________________________

---

[^protokoll]: Grundlage: `Messprotokoll_LED_PWM_CAN_v2(1).md`, Abschnitte 3–6. LED laut Bezugsquelle: HOTTECH DLE3MMR / Reichelt LED 3MM RT. Erwartungswerte sind Orientierungen, keine Abnahmegrenzen. PWM-Werte sind berechnet; Funktionsprobe als zusätzlicher Grundtest vorgeschlagen.

[^plan]: `CAN_Lernpruefstand_2x_XIAO_2x_MCP2518_16x9(2).svg`: Messpunkte nach Plan, nicht unabhängig kontrollierter Istaufbau.
