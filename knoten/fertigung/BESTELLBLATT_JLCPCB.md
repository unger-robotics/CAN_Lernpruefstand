# Bestellblatt Leiterplatte JLCPCB – Knotenplatine CAN-Lernprüfstand

Erzeugt von `knoten/scripts/gen_bestellunterlagen.py`. Bestellt wird nur die unbestückte Leiterplatte. **Fertigungsfreigabe vom Nutzer am 21.11.2026 erteilt** für genau die Datei unten (Passprobe 1:1, Passprobe J5, Sichtprüfung der Gerber-Daten, Urteil zum Bestückungsdruck; `knoten/reports/ABNAHME.md`). Bestellt wird von Hand nach `doku/Anleitung-Bestellung.md`. **Von Claude Code ist nichts hochgeladen oder bestellt.**

## Datei

| | |
|---|---|
| Hochladen | `knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip` |
| SHA-256 | `4109d8400688d6d797f4812a5bcfb0bbbf4873059c285854f10fb4e3cdd4a910` |
| Inhalt | 7 Gerber-Lagen (F.Cu, B.Cu, F.Mask, B.Mask, F.Silkscreen, B.Silkscreen, Edge.Cuts), Bohrdaten PTH und NPTH |
| Prüfung | `knoten/reports/FERTIGUNG.md` |

## Festgelegt

| Angabe | Wert | Herkunft | Gegenprobe in den Daten |
|---|---|---|---|
| Fertiger | JLCPCB, nur unbestückte Leiterplatte | Festlegung (Nutzer, 14.11.2026) | – |
| Basismaterial | FR-4 | Festlegung (Nutzer, 14.11.2026, Stufe 5) | steht nicht in den Gerber-Daten |
| Lagenzahl | 2 | Festlegung A4 | 2 Kupferlagen in der Platinendatei (F.Cu, B.Cu), Gerber F.Cu und B.Cu |
| Leiterplattendicke | 1,6 mm | Festlegung (Nutzer, 14.11.2026, Stufe 5) | Platinendatei: 1,60 mm |
| Kupfer außen | 1 oz | Festlegung (Nutzer, 14.11.2026, Stufe 5) | steht nicht in den Gerber-Daten |
| Stückzahl | 5 | Festlegung (Nutzer, 21.11.2026): JLCPCB fertigt Prototypen ab 5 Stück, gebraucht werden 4 (Festlegung A5) | steht nicht in den Gerber-Daten |
| Abmessungen | 43,11 mm × 92,55 mm | Umriss Edge.Cuts der Platine | aus `Edge_Cuts.gm1` zurückgelesen: 43,110 mm × 92,550 mm |

JLCPCB bietet für FR-4 die Dicke 1,6 mm und für 2 Lagen außen 1 oz an (Nr. 27, Capabilities-Seite vom 14.11.2026). Dickentoleranz laut Nr. 27 ±10 % ab 1,0 mm, bei 1,6 mm also 1,44 mm bis 1,76 mm.

## Aus den Fertigungsdaten folgend (zur Kontrolle im Bestellformular)

Keine neuen Festlegungen, sondern Eigenschaften der Daten. Die Feldnamen im Bestellformular sind hier nicht belegt; beim Bestellen den passenden Eintrag suchen.

| Eigenschaft | Wert in den Daten |
|---|---|
| verschiedene Entwürfe in der Datei | 1 (eine Platine, kein Nutzen) |
| Durchkontaktierungen | 3 Stück, Ø 0,90 mm, Bohrung 0,40 mm; von Lötstopplack abgedeckt (keine Maskenöffnung) |
| kleinste Bohrung | 0,40 mm |
| Leiterbahnbreiten | 0,25, 0,50 mm, Abstand mindestens 0,25 mm |
| Halblöcher, Goldkontakte, Kantenmetallisierung | keine |
| Bestückungsdruck | nur oben; unten leer |
| Platzhalter für die Auftragsnummer („JLCJLCJLCJLC“) | keiner (Festlegung) |

## Bei der Bestellung zu wählen (nicht festgelegt)

Nur aufgelistet. Die Auswahl trifft der Nutzer bei der Bestellung.

| Option | Hinweis |
|---|---|
| Farbe (Lötstopplack, damit auch Bestückungsdruck) | Nr. 27 nennt Green, Purple, Red, Yellow, Blue, White, Black. |
| Oberfläche | Nr. 27: HASL (mit Blei / bleifrei), ENIG, OSP. |
| Markierung (Auftragsnummer) | Nichts ändern. Laut der JLCPCB-Hilfe „How to mark on PCB“ (Stand 22.05.2026, https://jlcpcb.com/help/article/How-to-mark-on-PCB; Recherche Claude im Chat, nicht abgelegt) gibt es die Auftragsnummer seit Mai 2026 nicht mehr. Auf der Platine ist kein Platzhalter vorgesehen (Festlegung). |
| Prüfung der Produktionsdatei | Option im Formular, Kosten und Ablauf dort. |
| Versandart | im Formular |

## Vor dem Absenden

- Gerber-Ansicht im JLCPCB-Formular mit `knoten/reports/Fertigung_Gerber_rueckgelesen.pdf` vergleichen (Umriss, Bohrungen, Bestückungsdruck oben).
- Erkannte Lagenzahl 2 und Maße 43,11 mm × 92,55 mm im Formular prüfen.
- Passprobe 1:1 der fertigen Platine und Abnahme „Vor der Bestellung“ abgeschlossen (`knoten/reports/ABNAHME.md`).

