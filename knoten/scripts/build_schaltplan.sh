#!/usr/bin/env bash
# Stufe 2 CAN-Lernprüfstand: Schaltplan erzeugen und prüfen (kein Layout).
#   1. gen_schematic.py        -> CAN_Lernpruefstand.kicad_sch
#   2. kicad-cli sch erc       -> reports/erc.txt, reports/erc.json (--severity-all, nichts ausgeblendet)
#   3. kicad-cli netlist       -> reports/netlist.net
#   4. kicad-cli export pdf    -> reports/CAN_Lernpruefstand_Schaltplan.pdf
#   5. check_schaltplan.py     -> reports/SCHALTPLANPRUEFUNG.md (Netzliste gegen Solltabelle)
# Aufruf aus dem Projektwurzelverzeichnis: bash knoten/scripts/build_schaltplan.sh
# Exit 0 = bestanden, 1 = ERC-Meldungen oder Abweichungen, 3 = Werkzeug/Eingabe fehlt.
set -u
cd "$(dirname "$0")/../.." || exit 3
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
C=knoten
SCH=$C/CAN_Lernpruefstand.kicad_sch
R=$C/reports
[ -x "$KC" ] || { echo "FEHLER: kicad-cli fehlt: $KC"; exit 3; }
case "$("$KC" version 2>/dev/null)" in 10.0.*) ;; *) echo "FEHLER: KiCad 10.0.x erwartet"; exit 3 ;; esac
mkdir -p "$R"
rm -f "$R/erc.txt" "$R/erc.json" "$R/netlist.net" "$R/CAN_Lernpruefstand_Schaltplan.pdf" "$R/SCHALTPLANPRUEFUNG.md"

python3 $C/scripts/gen_schematic.py || exit 3
filt() { grep -v 'Fontconfig' || true; }

"$KC" sch erc --severity-all --exit-code-violations -o "$R/erc.txt" "$SCH" 2>&1 | filt
erc_rc=${PIPESTATUS[0]}
"$KC" sch erc --severity-all --format json -o "$R/erc.json" "$SCH" >/dev/null 2>&1 || exit 3
"$KC" sch export netlist --format kicadsexpr -o "$R/netlist.net" "$SCH" 2>&1 | filt
[ -s "$R/netlist.net" ] || exit 3
"$KC" sch export pdf -o "$R/CAN_Lernpruefstand_Schaltplan.pdf" "$SCH" 2>&1 | filt
[ -s "$R/CAN_Lernpruefstand_Schaltplan.pdf" ] || exit 3

python3 $C/scripts/check_schaltplan.py "$R/netlist.net" "$R/erc.json"
chk_rc=$?
[ $chk_rc -eq 3 ] && exit 3
echo "ERC-Exit: $erc_rc (0 = keine Meldungen), Prüfung: $chk_rc"
[ $erc_rc -eq 0 ] && [ $chk_rc -eq 0 ] && exit 0
exit 1
