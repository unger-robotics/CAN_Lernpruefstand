# Welche Messung gehört in welches Feld?

**KI:** OpenAI GPT-6 · **Version:** 2026-12-21

Die [Vorlage](Messprotokoll.csv) enthält 65 vorbereitete Zeilen und 36 Spalten. Die [Feldzuordnung](Feldzuordnung.csv) nennt für jedes der 85 Formularfelder im [Laborheft](../docs/CAN-Laborheft.pdf) die Seite und die zugehörigen CSV-Spalten. Ein Feld im Heft kann mehrere Läufe in der Tabelle haben. Der Abgleich erfolgt über Versuch, Variante und Lauf. PDF und CSV synchronisieren sich nicht automatisch.

## Einen Lauf anlegen

1. Im Projektstamm einmalig eine Arbeitskopie erstellen. `cp -n` schützt eine vorhandene Kopie.
2. In Numbers, Excel oder LibreOffice als UTF-8 mit Semikolon als Trennzeichen öffnen. Hexadezimale Werte und kombinierte Angaben als **Text** importieren. So bleiben führende Nullen, `E0 2E` und `200 / 1000` unverändert.
3. Zeilen nach Versuch und Variante filtern. Nur passende Varianten ausfüllen. Je Zustand drei Läufe verwenden, bei V09 zehn Schaltvorgänge. Zu V12 kommt genau eine Rechenzeile. Fehlende Messwerte leer lassen. Null bedeutet ein tatsächliches Ergebnis.
4. Die drei Spalten `Messgröße` enthalten die Beschriftung der Felder im Heft. Werte ohne Einheit in `Messwert 1` bis `Messwert 3` schreiben. `Referenz` enthält die Erwartung oder den Vergleichswert. Die Felder für Messgerät, Aufbau, Befund, Aufzeichnungen und Folgeschritte ergänzen die Kopiervorlage auf Seite 19.

```bash
cp -n protokolle/Messprotokoll.csv protokolle/Mein-Lauf.csv
```

| Versuch | Zuordnung |
| --- | --- |
| V01 · S. 4 | Wert 1 ist der Widerstand der Messleitungen. Wert 2 enthält A und B einzeln in der Reihenfolge `A / B`. Wert 3 ist der korrigierte Gesamtwert. |
| V05 · S. 8 | Die Variante mit 500 kbit/s verlangt ein passend aufgebautes Classic-Paar. Nur zutreffende Zeilen ausfüllen. |
| V06 · S. 9 | Das klassische ACK als Bitwert 0 oder 1 eintragen. Das Feld für die ACK-Dauer in µs gehört zu V07. |
| V06b · S. 17 | Die beiden Bitwerte nach der Basiskennung und die Kennungslänge eintragen. |
| V07 · S. 10 und 18 | Vier Kopfbit und zehn Datenbit jeweils als Gesamtdauer in µs erfassen. Das Ratenverhältnis steht in Wert 3, die ACK-Dauer rechts in der eigenen Spalte. |
| V08 · S. 11 und 18 | Je Sender und Lauf eine Zeile für beide Sendezüge. Vier Summen getrennt nach Oszilloskop und Controller sowie lang und kurz festhalten. |
| V09 · S. 12 | Zehn einzelne Ereignisse protokollieren. Die beiden ersten Zeiten sind in ms, L1 ist in µs angegeben. |
| V10–V11 · S. 14–15 | Das tatsächlich angeschlossene Einzelmodul auswählen. In V11 die maximale Anstiegszeit für SDA und SCL getrennt festhalten. |
| V12 · S. 16 | Die drei Nullproben und die rechnerische Übertragung von `25 80` getrennt halten. Für die Nullprobe nur den auf Seite 16 beschriebenen Messeingang verwenden. |

## V07 und V08 auswerten

**V07.** Das Ratenverhältnis ergibt sich aus `(Messwert 1 / 4) / (Messwert 2 / 10)`. Das Sollbeispiel mit 4,0 µs für vier Kopfbit und 2,0 µs für zehn Datenbit ergibt 5.

**V08.** Jeder Sendezug hat acht Rahmen. Vom ersten bis zum achten Rahmenstart liegen sieben Abstände. Die beiden Summen am Oszilloskop heißen in der Tabelle `FD lang · 7 Abstände / µs` für `z` mit 64 Byte und `FD kurz · 7 Abstände / µs` für `k` mit 8 Byte. Die Controllerwerte stammen aus dem zugehörigen Mitschnitt. Nur vollständige, ungestörte Züge desselben Senders vergleichen.

| Ergebnis | Rechnung | Sollbeispiel |
| --- | --- | --- |
| Wert 1 · L | lange Oszilloskopsumme / 7 | 973,0 µs / 7 = 139,0 µs |
| Wert 2 · K | kurze Oszilloskopsumme / 7 | 338,8 µs / 7 = 48,4 µs |
| Datenbitzeit | tD = (L − K) / 453 | 0,200 µs |
| Nennbitzeit | tN = (K − 97 × tD) / 29 | 1,000 µs |
| Wert 3 · tD und tN in ns | beide Zeiten in µs mit 1 000 multiplizieren | `200 / 1000` |
| Differenz je Abstand | (Controllersumme − Oszilloskopsumme) / 7 | für lang und kurz jeweils in µs |

Die Faktoren gelten für die in V08 verwendeten Testmuster und Kennungen. Das Beispiel ist eine Rechnung mit Sollzeiten. Die realen Messfelder sind anfangs leer.

Nach dem Eintragen und Speichern als CSV kann das Hilfsprogramm die fehlenden Ergebnisse ergänzen. Im Projektstamm ausführen und für jede Ausgabe einen freien Dateinamen wählen.

```bash
python3 scripts/auswertung.py protokolle/Mein-Lauf.csv protokolle/Mein-Lauf-berechnet.csv
```

Das Programm liest Dezimalkomma oder Dezimalpunkt. Es lässt vorhandene Werte stehen, meldet abweichende Einträge und legt eine neue Datei an. Bei unvollständigen Messpaaren bleiben die noch nicht berechenbaren Ergebnisse offen. Bei unplausiblen Zeitwerten die angegebene Zeile prüfen. Die Eingabedatei bleibt unverändert.
