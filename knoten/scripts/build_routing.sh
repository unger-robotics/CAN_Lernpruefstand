#!/usr/bin/env bash
# Stufe 4 CAN-Lernprüfstand: geroutete Platine aus Platzierung und SES-Bezugsstand bauen und prüfen.
# Freerouting läuft hier nicht (das macht run_freerouting.sh); verwendet wird die abgelegte SES-Datei.
#   Voraussetzung: build_schaltplan.sh ist gelaufen (reports/netlist.net),
#                  reports/freerouting/CAN_Lernpruefstand.ses (Bezugsstand aus run_freerouting.sh)
#   1. build_platine.sh            -> platzierte Platine mit Sperrflächen, Platzierungsprüfung (Stufe 3)
#   2. export_dsn.py (temporär), check_dsn_bezug.py -> reports/DSN_BEZUG.md: DSN der Platzierung = Eingabe des
#      Bezugslaufs bis auf die outline-Einträge der Bauteilbilder; sonst Abbruch (SES-Bezugsstand ungültig)
#   3. gen_routing.py              -> SES-Import, GND-Fläche unten -> CAN_Lernpruefstand.kicad_pcb
#   4. kicad-cli pcb drc           -> reports/drc_routing.txt, drc_routing.json (--schematic-parity --severity-all)
#   5. export_1zu1.py --routing    -> reports/CAN_Lernpruefstand_Routing_1zu1.pdf (3 Seiten, Maßstab 1)
#   6. check_routing.py            -> reports/ROUTING.md
# Aufruf aus dem Projektwurzelverzeichnis: bash knoten/scripts/build_routing.sh
# Exit 0 = bestanden, 1 = Abweichung, 3 = Werkzeug/Eingabe fehlt.
set -u
cd "$(dirname "$0")/../.." || exit 3
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
C=knoten
PCB=$C/CAN_Lernpruefstand.kicad_pcb
R=$C/reports
[ -x "$KC" ] && [ -x "$KPY" ] || { echo "FEHLER: KiCad fehlt"; exit 3; }
[ -s "$R/freerouting/CAN_Lernpruefstand.ses" ] || { echo "FEHLER: SES-Bezugsstand fehlt, zuerst run_freerouting.sh"; exit 3; }
rm -f "$R/drc_routing.txt" "$R/drc_routing.json" "$R/ROUTING.md" "$R/CAN_Lernpruefstand_Routing_1zu1.pdf" "$R/DSN_BEZUG.md"
filt() { grep -v -e 'Fontconfig' -e 'traits' -e 'wxApp' -e 'duplicate image handler' || true; }

bash $C/scripts/build_platine.sh
pl_rc=$?
[ $pl_rc -eq 0 ] || { echo "FEHLER: build_platine.sh nicht bestanden ($pl_rc)"; exit $pl_rc; }
T=$(mktemp -d "${TMPDIR:-/tmp}/dsn_aktuell.XXXXXX")
"$KPY" $C/scripts/export_dsn.py --ziel "$T" 2>&1 | filt
[ ${PIPESTATUS[0]} -eq 0 ] || { rm -rf "$T"; exit 3; }
python3 $C/scripts/check_dsn_bezug.py "$T/CAN_Lernpruefstand.dsn"
db_rc=$?
rm -rf "$T"
[ $db_rc -eq 0 ] || { echo "ABBRUCH: DSN weicht vom Bezugslauf ab, SES-Bezugsstand ungültig ($db_rc)"; exit $db_rc; }
"$KPY" $C/scripts/gen_routing.py 2>&1 | filt
rt_rc=${PIPESTATUS[0]}
[ $rt_rc -eq 3 ] && exit 3
"$KC" pcb drc --schematic-parity --severity-all -o "$R/drc_routing.txt" "$PCB" 2>&1 | filt
"$KC" pcb drc --schematic-parity --severity-all --format json -o "$R/drc_routing.json" "$PCB" >/dev/null 2>&1
[ -s "$R/drc_routing.json" ] || exit 3
python3 $C/scripts/export_1zu1.py --routing || exit 3
"$KPY" $C/scripts/check_routing.py 2>&1 | filt
chk_rc=${PIPESTATUS[0]}
[ $chk_rc -eq 3 ] && exit 3
echo "SES-Import: $rt_rc, Routingprüfung: $chk_rc"
[ $rt_rc -eq 0 ] && [ $chk_rc -eq 0 ] && exit 0
exit 1
