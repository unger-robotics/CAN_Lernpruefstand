# Netzliste unabhängig von der Build-Reihenfolge

Erzeugt von `knoten/scripts/check_netzliste_reihenfolge.sh`. Frischer Stand: erzeugte Projektdatei und
Platine gelöscht, Projekt mit `gen_lib.py` neu angelegt (Netzklasse „Versorgung“ für 5V, 3V3, GND).

| Schritt | Ergebnis |
|---|---|
| build_schaltplan.sh vor build_platine.sh (Netzliste A) | Exit 0 |
| build_platine.sh | Exit 0 |
| build_schaltplan.sh nach build_platine.sh (Netzliste B) | Exit 0 |
| Netzklassen in A | 3V3=Versorgung, 5V=Versorgung, GND=Versorgung, SCK=Default |
| Netzklassen in B | 3V3=Versorgung, 5V=Versorgung, GND=Versorgung, SCK=Default |
| abweichende Zeilen A/B gesamt | 2 (nur Exportdatum erwartet: 2) |
| A und B ohne Exportdatum identisch | ja |

Netzliste A: SHA-256 ohne Datumszeile 2f0b0fe640f7b76e…, Netzliste B: 2f0b0fe640f7b76e…
