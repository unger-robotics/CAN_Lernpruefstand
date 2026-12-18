#!/usr/bin/env bash
# Stufe 5 CAN-Lernprüfstand: Fertigungsdaten für JLCPCB (unbestückte Leiterplatte) erzeugen und prüfen.
#   Voraussetzung: build_routing.sh ist gelaufen (geroutete Platine mit GND-Fläche, reports/drc_routing.json).
#   1. Kopie in ein temporäres Projektverzeichnis (Platine, Projekt, Schaltplan, Bibliotheken, Tabellen)
#   2. fertigung_flaechen.py      -> Flächen der Kopie neu füllen, Füllung gegen die Platinendatei vergleichen
#   3. kicad-cli pcb drc          -> DRC der neu gefüllten Kopie (--schematic-parity --severity-all)
#   4. kicad-cli pcb export gerbers (--check-zones) -> F.Cu, B.Cu, F.Mask, B.Mask, F.Silkscreen, B.Silkscreen, Edge.Cuts
#      Einstellungen nach der JLCPCB-Anleitung für KiCad 9 (Nr. 30): Protel-Endungen, Format 4.6 mm, X2,
#      Netzattribute; keine Bohrmarken, Maßstab 1:1, gefüllt (kicad-cli-Standard)
#   5. kicad-cli pcb export drill -> Excellon, mm, absoluter Ursprung, Dezimalformat, Langlöcher „alternate“,
#      PTH und NPTH getrennt
#   6. ZIP mit festen Zeitstempeln -> knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip, daneben .sha256
#   7. gen_bestellunterlagen.py   -> fertigung/: Bestellblatt JLCPCB, Bestellliste (MD, CSV 1 und 4 Knoten),
#                                    Bestückungsplan 1:1 (PDF) mit Lötreihenfolge, BESTUECKUNG.md
#   8. check_fertigung.py         -> ZIP zurücklesen, gegen die Platinendatei prüfen, Lagenbilder, reports/FERTIGUNG.md
# Lädt nichts hoch und bestellt nichts.
# Aufruf aus dem Projektwurzelverzeichnis: bash knoten/scripts/export_fertigung.sh
# Exit 0 = bestanden, 1 = Abweichung, 3 = Werkzeug/Eingabe fehlt.
set -u
cd "$(dirname "$0")/../.." || exit 3
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
C=knoten
P=CAN_Lernpruefstand
R=$C/reports
F=$C/fertigung
ZIP=$F/${P}_JLCPCB.zip
LAGEN=F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts
filt() { grep -v -e 'Fontconfig' -e 'traits' -e 'wxApp' || true; }

[ -x "$KC" ] && [ -x "$KPY" ] || { echo "FEHLER: KiCad fehlt"; exit 3; }
case "$("$KC" version 2>/dev/null)" in 10.0.*) ;; *) echo "FEHLER: KiCad 10.0.x erwartet"; exit 3 ;; esac
[ -s "$C/$P.kicad_pcb" ] && [ -s "$R/drc_routing.json" ] || { echo "FEHLER: geroutete Platine fehlt, zuerst build_routing.sh"; exit 3; }
grep -q '^	(segment' "$C/$P.kicad_pcb" || { echo "FEHLER: Platine ohne Leiterbahnen, zuerst build_routing.sh"; exit 3; }

T=$(mktemp -d "${TMPDIR:-/tmp}/fertigung.XXXXXX")
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/projekt" "$T/gerber" "$F" "$R"
cp "$C/$P.kicad_pro" "$C/$P.kicad_sch" "$C/$P.kicad_sym" "$C/fp-lib-table" "$C/sym-lib-table" "$T/projekt/"
cp -R "$C/$P.pretty" "$C/Connector_$P.pretty" "$C/TerminalBlock_$P.pretty" "$T/projekt/"
rm -f "$R/FERTIGUNG.md" "$R/drc_fertigung.json" "$R/fertigung_flaechen.json" "$ZIP" "$ZIP.sha256" \
  "$R/Fertigung_Gerber_rueckgelesen.pdf" "$F"/BESTELL* "$F"/bestellliste_*.csv "$F/BESTUECKUNG.md" "$F"/*Bestueckungsplan*.pdf

# 2. Flächen neu füllen (Kopie), Füllung vergleichen
"$KPY" $C/scripts/fertigung_flaechen.py --out "$T/projekt/$P.kicad_pcb" --json "$R/fertigung_flaechen.json" 2>&1 | filt
fl_rc=${PIPESTATUS[0]}
[ $fl_rc -eq 3 ] && exit 3
cp "$C/$P.kicad_pro" "$T/projekt/"          # SaveBoard schreibt die Projektdatei neu; Stand aus gen_lib/gen_pcb

# 3. DRC der neu gefüllten Kopie
"$KC" pcb drc --schematic-parity --severity-all --format json -o "$R/drc_fertigung.json" "$T/projekt/$P.kicad_pcb" 2>&1 | filt >/dev/null
[ -s "$R/drc_fertigung.json" ] || exit 3
# Seit V0.2 (21.11.2026): Export nur bei 0 Verstößen, 0 unverbunden, 0 Abweichungen Schaltplan–Platine und 0
# ausgeblendeten Prüfungen im DRC unmittelbar davor (an der neu gefüllten Kopie, aus der die Gerber entstehen)
python3 - "$R/drc_fertigung.json" <<'EOF' || { echo "FEHLER: DRC vor dem Export nicht 0/0/0/0, kein Export"; exit 1; }
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
n = (len(d.get("violations", [])), len(d.get("unconnected_items", [])), len(d.get("schematic_parity", [])),
     len(d.get("ignored_checks", [])))
print("DRC vor dem Export (%s): %d Verstöße, %d unverbunden, %d Abweichungen Schaltplan–Platine, %d ausgeblendet"
      % (d.get("date", "?"), *n))
sys.exit(0 if n == (0, 0, 0, 0) else 1)
EOF

# 4. Gerber
"$KC" pcb export gerbers --layers "$LAGEN" --check-zones --precision 6 -o "$T/gerber/" "$T/projekt/$P.kicad_pcb" 2>&1 | filt >/dev/null
# 5. Bohrdaten
"$KC" pcb export drill --format excellon --drill-origin absolute --excellon-units mm --excellon-zeros-format decimal \
  --excellon-oval-format alternate --excellon-separate-th -o "$T/gerber/" "$T/projekt/$P.kicad_pcb" 2>&1 | filt >/dev/null

# 6. ZIP: nur Gerber der sieben Lagen und die beiden Bohrdateien (die Gerber-Jobdatei verlangt JLCPCB nicht)
python3 - "$T/gerber" "$ZIP" <<'EOF' || exit 3
import os, sys, zipfile
quelle, ziel = sys.argv[1], sys.argv[2]
endungen = (".gtl", ".gbl", ".gts", ".gbs", ".gto", ".gbo", ".gm1", ".drl")
namen = sorted(n for n in os.listdir(quelle) if n.lower().endswith(endungen))
if len(namen) != 9:
    print("FEHLER: erwartet 9 Dateien, gefunden:", namen)
    sys.exit(3)
with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as z:
    for n in namen:
        info = zipfile.ZipInfo(n, date_time=(2026, 11, 14, 0, 0, 0))   # feste Zeit: Inhalt bestimmt die Prüfsumme
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        with open(os.path.join(quelle, n), "rb") as fh:
            z.writestr(info, fh.read())
print("geschrieben:", ziel, "(%d Dateien)" % len(namen))
EOF
(cd "$F" && shasum -a 256 "$(basename "$ZIP")" > "$(basename "$ZIP").sha256" && cat "$(basename "$ZIP").sha256")

# 7. Bestellunterlagen und Bestückungsplan
python3 $C/scripts/gen_bestellunterlagen.py
bu_rc=$?
[ $bu_rc -eq 3 ] && exit 3

# 8. Zurücklesen und prüfen
python3 $C/scripts/check_fertigung.py --zip "$ZIP" --flaechen "$R/fertigung_flaechen.json" --drc "$R/drc_fertigung.json"
chk_rc=$?
[ $chk_rc -eq 3 ] && exit 3
echo "Flächen neu gefüllt und gleich: $fl_rc, Bestellunterlagen: $bu_rc, Prüfung der Fertigungsdaten: $chk_rc"
[ $fl_rc -eq 0 ] && [ $bu_rc -eq 0 ] && [ $chk_rc -eq 0 ] && exit 0
exit 1
