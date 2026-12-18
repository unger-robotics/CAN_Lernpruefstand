#!/usr/bin/env bash
# Stufe 5 CAN-Lernprüfstand: Schaltplan als PDF für die Fertigungsunterlagen.
#   kicad-cli sch export pdf  -> knoten/fertigung/CAN_Lernpruefstand_Schaltplan.pdf
# Quelle ist der erzeugte Schaltplan knoten/CAN_Lernpruefstand.kicad_sch (gen_schematic.py, build_schaltplan.sh),
# derselbe Export wie reports/CAN_Lernpruefstand_Schaltplan.pdf in build_schaltplan.sh. Seit V0.2
# (Entscheidung Nutzer, 21.11.2026): ersetzt die bis dahin von Hand abgelegte Kopie (Stand V0.1).
# Berührt weder die Gerber- und Bohrdaten noch die ZIP-Datei; export_fertigung.sh ruft dieses Skript nicht auf.
# check_neuaufbau.py führt die Ausgabe als erzeugte Datei (für Commits, die dieses Skript enthalten).
# Aufruf aus dem Projektwurzelverzeichnis: bash knoten/scripts/export_schaltplan_pdf.sh
# Exit 0 = geschrieben, 3 = Werkzeug/Eingabe fehlt.
set -u
cd "$(dirname "$0")/../.." || exit 3
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
C=knoten
SCH=$C/CAN_Lernpruefstand.kicad_sch
PDF=$C/fertigung/CAN_Lernpruefstand_Schaltplan.pdf
filt() { grep -v 'Fontconfig' || true; }

[ -x "$KC" ] || { echo "FEHLER: kicad-cli fehlt: $KC"; exit 3; }
case "$("$KC" version 2>/dev/null)" in 10.0.*) ;; *) echo "FEHLER: KiCad 10.0.x erwartet"; exit 3 ;; esac
[ -s "$SCH" ] || { echo "FEHLER: Schaltplan fehlt, zuerst build_schaltplan.sh"; exit 3; }
mkdir -p "$C/fertigung"
rm -f "$PDF"
"$KC" sch export pdf -o "$PDF" "$SCH" 2>&1 | filt
[ -s "$PDF" ] || exit 3
echo "geschrieben: $PDF"
