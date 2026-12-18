# DSN gegen die Eingabe des Bezugslaufs (Stufe 4)

Erzeugt von `knoten/scripts/check_dsn_bezug.py` (Aufruf aus `build_routing.sh`). Die SES-Datei `reports/freerouting/CAN_Lernpruefstand.ses` stammt aus `lauf_5`. Sie bleibt Bezugsstand, solange die DSN der aktuellen Platzierung der Eingabe dieses Laufs entspricht; ausgenommen sind nur die `outline`-Einträge der Bauteilbilder (Bestückungsdruck; Freerouting 2.5.0: `ComponentOutline.isObstacle()` liefert `false`). Jede andere Abweichung bricht den Build ab (Nutzer, 14.11.2026).

**Ergebnis: gleich bis auf Bauteilumrisse**

| DSN | Datei | SHA-256 |
|---|---|---|
| Eingabe lauf_5 (Bezug) | `knoten/reports/freerouting/lauf_5/CAN_Lernpruefstand.dsn` | `818592d6a0116e6f7d6c93c68c482d29525b1bc30dd8c9f394e29302481191c2` |
| aktuelle Platzierung | Export in ein temporäres Verzeichnis | `818592d6a0116e6f7d6c93c68c482d29525b1bc30dd8c9f394e29302481191c2` |

| Vergleich | Ergebnis |
|---|---|
| ohne `outline` der Bauteilbilder | gleich |
| Bauteilbilder mit anderem `outline` | keine |
