# Freerouting-Lauf 4

| | |
|---|---|
| Start | 2026-11-20 22:11:47 |
| Dauer | 19 s |
| Freerouting | 2.5.0, `/Users/jan/Werkzeuge/freerouting/freerouting-2.5.0.jar` |
| Herkunft | https://github.com/freerouting/freerouting/releases/download/v2.5.0/freerouting-2.5.0.jar |
| SHA-256 Soll | `f6f51bb02245e8e717f9359bd260cc9c5c0b1bc0acc8b7cb2cd5b8ffeb5de3c7` |
| SHA-256 Ist | `f6f51bb02245e8e717f9359bd260cc9c5c0b1bc0acc8b7cb2cd5b8ffeb5de3c7` |
| Java | openjdk version "25.0.5" 2026-10-20 LTS |
| Exit-Code Freerouting | 0 |
| Exit-Code SES-Import (Kopie) | 0 |
| DRC der Kopie: Verstöße / unverbunden / Schaltplan-Abweichungen | 0 / 0 / 0 |

Aufruf (aus dem Projektwurzelverzeichnis, `<UD>` = temporäres Einstellungsverzeichnis):

```
java -jar /Users/jan/Werkzeuge/freerouting/freerouting-2.5.0.jar -de knoten/reports/freerouting/lauf_4/CAN_Lernpruefstand.dsn -do knoten/reports/freerouting/lauf_4/CAN_Lernpruefstand.ses -da --gui.enabled=false --api_server.enabled=false --mcp_server.enabled=false --user_data_path=<UD> --logging.file.enabled=false --logging.console.level=INFO --router.autorouter.max_threads=1 --router.optimizer.max_threads=1 --router.autorouter.max_passes=100 --router.automatic_neckdown=false --router.optimizer.enabled=true --router.optimizer.improvement_threshold=0.005 --router.scoring.via_costs=20 
```

Protokoll: `freerouting.log`, Ergebnis: `CAN_Lernpruefstand.ses`, Eingabe: `CAN_Lernpruefstand.dsn`,
Import an der Kopie: `import.txt`, DRC der Kopie: `drc.txt`, `drc.json`.
