#!/usr/bin/env python3
"""Stufe 4 CAN-Lernprüfstand: platzierte Platine als Specctra-DSN für Freerouting exportieren.

kicad-cli 10.0.8 kann kein Specctra; der Export läuft über pcbnew.ExportSpecctraDSN.
Eingabe:  knoten/CAN_Lernpruefstand.kicad_pcb aus gen_pcb.py (platziert, ohne Leiterbahnen)
Ausgabe:  knoten/reports/freerouting/CAN_Lernpruefstand.dsn (Dateiname relativ, kein Pfad in der Kopfzeile)
Aufruf (KiCad-Python): $KPY knoten/scripts/export_dsn.py [--ziel VERZEICHNIS]      Exit 0 = ok, 1 = Platine nicht unverlegt, 3 = Fehler
"""
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HIER)
PCB = os.path.join(OUT, "CAN_Lernpruefstand.kicad_pcb")
ZIEL = os.path.join(OUT, "reports", "freerouting")
DSN = "CAN_Lernpruefstand.dsn"


def main():
    if not os.path.exists(PCB):
        print("FEHLER: Platine fehlt, zuerst gen_pcb.py")
        return 3
    board = pcbnew.LoadBoard(PCB)
    n_bahnen = len(board.GetTracks())
    n_flaechen = sum(1 for z in board.Zones() if not z.GetIsRuleArea())
    if n_bahnen or n_flaechen:
        print("FEHLER: Platine enthält schon %d Leiterbahnen/Durchkontaktierungen und %d Kupferflächen; "
              "die DSN muss aus der Platzierung (gen_pcb.py) kommen" % (n_bahnen, n_flaechen))
        return 1
    ziel = sys.argv[sys.argv.index("--ziel") + 1] if "--ziel" in sys.argv[1:-1] else ZIEL
    os.makedirs(ziel, exist_ok=True)
    os.chdir(ziel)
    if os.path.exists(DSN):
        os.remove(DSN)
    if not pcbnew.ExportSpecctraDSN(board, DSN) or not os.path.getsize(DSN):
        print("FEHLER: ExportSpecctraDSN fehlgeschlagen")
        return 3
    print("geschrieben: %s (%d Bytes)" % (os.path.join(ziel, DSN), os.path.getsize(DSN)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
