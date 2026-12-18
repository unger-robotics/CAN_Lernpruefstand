#!/usr/bin/env bash
# Stufe 3 CAN-Lernprüfstand: Platine platzieren und prüfen (kein Routing, keine Kupferflächen).
#   Voraussetzung: build_schaltplan.sh ist gelaufen (reports/netlist.net).
#   1. check_lib.py              -> Bibliotheken inkl. Kopien der Standard-Footprints
#   2. gen_pcb.py                -> CAN_Lernpruefstand.kicad_pcb, Regeln in .kicad_pro, reports/platzierung.json
#   3. kicad-cli pcb drc         -> reports/drc.txt, reports/drc.json (--schematic-parity --severity-all)
#   4. export_1zu1.py            -> reports/CAN_Lernpruefstand_Platzierung_1zu1.pdf (Maßstab 1, A4, Schrift schwarz)
#   5. check_platzierung.py      -> reports/PLATZIERUNG.md
#   6. check_bauteile.py         -> reports/BAUTEILPRUEFUNG.md (J3, J6, TP1 gegen Datenblatt)
# Aufruf aus dem Projektwurzelverzeichnis: bash knoten/scripts/build_platine.sh
# Exit 0 = bestanden (unverbundene Netze sind in Stufe 3 erwartet), 1 = Abweichung, 3 = Werkzeug/Eingabe fehlt.
set -u
cd "$(dirname "$0")/../.." || exit 3
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
C=knoten
PCB=$C/CAN_Lernpruefstand.kicad_pcb
R=$C/reports
PDF=$R/CAN_Lernpruefstand_Platzierung_1zu1.pdf
[ -x "$KC" ] && [ -x "$KPY" ] || { echo "FEHLER: KiCad fehlt"; exit 3; }
case "$("$KC" version 2>/dev/null)" in 10.0.*) ;; *) echo "FEHLER: KiCad 10.0.x erwartet"; exit 3 ;; esac
[ -s "$R/netlist.net" ] || { echo "FEHLER: $R/netlist.net fehlt, zuerst build_schaltplan.sh"; exit 3; }
rm -f "$R/drc.txt" "$R/drc.json" "$PDF" "$R/PLATZIERUNG.md" "$R/platzierung.json" "$R/BAUTEILPRUEFUNG.md"
filt() { grep -v -e 'Fontconfig' -e 'traits' -e 'wxApp' || true; }

"$KPY" $C/scripts/check_lib.py 2>&1 | filt
lib_rc=${PIPESTATUS[0]}
[ $lib_rc -eq 3 ] && exit 3
"$KPY" $C/scripts/gen_pcb.py 2>&1 | filt
[ ${PIPESTATUS[0]} -eq 0 ] || exit 3

"$KC" pcb drc --schematic-parity --severity-all -o "$R/drc.txt" "$PCB" 2>&1 | filt
"$KC" pcb drc --schematic-parity --severity-all --format json -o "$R/drc.json" "$PCB" >/dev/null 2>&1
[ -s "$R/drc.json" ] || exit 3
python3 $C/scripts/export_1zu1.py || exit 3
[ -s "$PDF" ] || exit 3

"$KPY" $C/scripts/check_platzierung.py 2>&1 | filt
chk_rc=${PIPESTATUS[0]}
[ $chk_rc -eq 3 ] && exit 3
python3 $C/scripts/check_bauteile.py
bt_rc=$?
[ $bt_rc -eq 3 ] && exit 3
echo "Bibliotheksprüfung: $lib_rc, Platzierungsprüfung: $chk_rc, Bauteilprüfung J3/J6/TP1: $bt_rc"
[ $lib_rc -eq 0 ] && [ $chk_rc -eq 0 ] && [ $bt_rc -eq 0 ] && exit 0
exit 1
