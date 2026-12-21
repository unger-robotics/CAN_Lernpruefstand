# Schreib-Hinweise: Schreibsystem und wissenschaftliches Arbeiten

Die Notizen sind keine wissenschaftlichen Arbeiten. Aus dem wissenschaftlichen
Arbeiten gelten für jede Notiz sechs Regeln. Wie eine Angabe je Quellenart
aussieht, steht in der Root-`README.md` unter „Quellenregel“.

- **Belegen:** Jede fremde Zahl, jeder Grenzwert und jede Pinbelegung bekommt
  Quelle und Stelle.
- **Gelesen haben:** Nur angeben, was du gelesen hast. Fehlt der Normtext, steht
  der Katalogeintrag da.
- **Rang:** Datenblatt, Norm, Herstellerunterlage und eigene Messung gehen vor
  das Fachbuch, das Fachbuch vor Forum und Video.
- **Fassung nennen:** Auflage, Ausgabedatum, Revision oder Abrufdatum. Das
  INA226-Datenblatt etwa liegt seit August 2026 in Revision C vor.
- **Knapp:** Nur was zu Grundlagen, Erkenntnis, Erklärung oder Thema beiträgt;
  keine Sätze über die Notiz selbst, keine Ankündigungen und Wiederholungen.
- **Ein Stil:** Autor-Jahr-System: im Text Verfasser, Jahr und Stelle, die volle
  Angabe einmal am Ende, alphabetisch nach Verfasser.

Dazu die Kopfzeile, einmal direkt unter der H1:

```markdown
**KI:** Claude Opus 5.5, von Jan Unger gepromptet und korrigiert · **Version:** 2026-11-27
```

Im PDF steht die Zeile im Titelblock unter den Tags, `**KI:**` wird zum
KI-Symbol (`latex/kisymbol.lua`, BUILD-HINWEISE §18). Genannt wird nur das
zuletzt beteiligte Modell, keine Liste früherer Fassungen. Der Zusatz „von Jan
Unger gepromptet und korrigiert“ steht nur, wenn er zutrifft; ohne ihn:
`**KI:** Claude Opus 5.5 · **Version:** 2026-11-27`. Die Version ist das Datum
der Notiz: kein `datum:` oder `erstellt:` im YAML-Kopf, sonst steht im
Titelblock ein zweites Datum.

Was die KI ohne Quelle ergänzt, trägt im Text die Marke `[KI-Ergänzung]`. So
bleibt sichtbar, was aus einer Quelle stammt und was von der KI.

Grundlage: die Stichwortsammlungen zum Zitieren und zu Quellen im Ordner
`wissenschaftliches-arbeiten`.
