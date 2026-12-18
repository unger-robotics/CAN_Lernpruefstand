#!/usr/bin/env bash
# Stufe 4 CAN-Lernprüfstand: ein Freerouting-Lauf. Nicht Teil des Builds: Ein neuer Lauf kann anders ausfallen,
# Bezugsstand ist die abgelegte SES-Datei reports/freerouting/CAN_Lernpruefstand.ses.
#   1. build_platine.sh                 -> platzierte Platine mit Sperrflächen, DRC der Platzierung
#   2. export_dsn.py, check_dsn.py      -> reports/freerouting/CAN_Lernpruefstand.dsn, reports/DSN_PRUEFUNG.md
#   3. JAR gegen SHA-256 prüfen, Java 25 prüfen
#   4. Freerouting ohne Oberfläche      -> reports/freerouting/lauf_<n>/ (DSN, SES, Protokoll, LAUF.md)
#   5. SES-Import an einer Kopie (temporäres Projektverzeichnis), DRC der Kopie -> lauf_<n>/drc.json
#   6. besteht der DRC (0 Verstöße, 0 unverbunden): SES als Bezugsstand nach reports/freerouting/ kopieren
# Aufruf aus dem Projektwurzelverzeichnis: bash knoten/scripts/run_freerouting.sh
# Exit 0 = Lauf besteht den DRC (Bezugsstand gesetzt), 1 = Lauf besteht nicht, 3 = Werkzeug/Eingabe fehlt.
set -u
cd "$(dirname "$0")/../.." || exit 3
FR_JAR="$HOME/Werkzeuge/freerouting/freerouting-2.5.0.jar"
FR_VERSION=2.5.0
FR_SHA256=f6f51bb02245e8e717f9359bd260cc9c5c0b1bc0acc8b7cb2cd5b8ffeb5de3c7   # GitHub-Release v2.5.0, Asset-Digest
FR_QUELLE=https://github.com/freerouting/freerouting/releases/download/v2.5.0/freerouting-2.5.0.jar
JAVA_SOLL=25
KC=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
C=knoten
R=$C/reports/freerouting
filt() { grep -v -e 'Fontconfig' -e 'traits' -e 'wxApp' || true; }

[ -x "$KC" ] && [ -x "$KPY" ] || { echo "FEHLER: KiCad fehlt"; exit 3; }
command -v java >/dev/null || { echo "FEHLER: java fehlt"; exit 3; }
JAVA_V=$(java -version 2>&1 | head -1)
case "$JAVA_V" in *\"$JAVA_SOLL.*) ;; *) echo "FEHLER: Java $JAVA_SOLL erwartet, gefunden: $JAVA_V"; exit 3 ;; esac
[ -f "$FR_JAR" ] || { echo "FEHLER: Freerouting fehlt: $FR_JAR"; exit 3; }
IST=$(shasum -a 256 "$FR_JAR" | cut -d' ' -f1)
[ "$IST" = "$FR_SHA256" ] || { echo "FEHLER: SHA-256 der JAR weicht ab: $IST"; exit 3; }

bash $C/scripts/build_platine.sh >/dev/null 2>&1 || { echo "FEHLER: build_platine.sh nicht bestanden"; exit 3; }
"$KPY" $C/scripts/export_dsn.py 2>&1 | filt
[ ${PIPESTATUS[0]} -eq 0 ] || exit 3
python3 $C/scripts/check_dsn.py || { echo "FEHLER: Regeln nicht in der DSN"; exit 1; }

# Nächste Nummer = höchste vorhandene + 1 (seit 21.11.2026). lauf_1 und lauf_2 (V0.1, 14.11.2026) sind gelöscht,
# stehen aber im Git-Verlauf (zuletzt Commit 9f42102); ihre Nummern werden nicht neu vergeben.
n=2; for d in "$R"/lauf_*; do [ -d "$d" ] || continue; k=${d##*/lauf_}; case "$k" in *[!0-9]*|"") continue ;; esac
  [ "$k" -gt "$n" ] && n=$k; done; n=$((n + 1))
L=$R/lauf_$n
mkdir -p "$L"
cp "$R/CAN_Lernpruefstand.dsn" "$L/"
UD=$(mktemp -d "${TMPDIR:-/tmp}/freerouting_ud.XXXXXX")       # eigene Einstellungen, nicht ~/Library/…
ARGS=(-de "$L/CAN_Lernpruefstand.dsn" -do "$L/CAN_Lernpruefstand.ses" -da
      --gui.enabled=false --api_server.enabled=false --mcp_server.enabled=false
      --user_data_path="$UD" --logging.file.enabled=false --logging.console.level=INFO
      --router.autorouter.max_threads=1 --router.optimizer.max_threads=1 --router.autorouter.max_passes=100
      --router.automatic_neckdown=false
      --router.optimizer.enabled=true --router.optimizer.improvement_threshold=0.005
      --router.scoring.via_costs=30)
# Lauf 1 und Lauf 2 (V0.1) sind seit 21.11.2026 nur noch im Git-Verlauf (Commit 9f42102, reports/freerouting/).
# automatic_neckdown=false: sonst verschmälert Freerouting Leiterbahnen auf 75 % der Klassenbreite (Lauf 1).
# Lauf 2 (Bezugsstand V0.1) hatte zusätzlich --router.plane_via_costs=50; Freerouting 2.5.0 kennt die Option unter
# diesem Namen nicht und hat sie ignoriert (WARN im Protokoll). Richtig hieße sie router.scoring.plane_via_costs
# (Feld planeViaCosts in RoutingCostSettings, gelesen mit javap aus der JAR, 20.11.2026).
# via_costs=30 (V0.2, seit Lauf 5; Vorgabe von Freerouting 50): Suchkosten des Routers für eine Durchkontaktierung,
# keine Platinenregel. Mit 50 blieb in Lauf 3 MOSI J1-11 -> J4-3 unverlegt: Freerouting 2.5.0 bricht fest nach
# 10 Durchgängen ohne Verbesserung um 0,5 Punkte ab. Versuche an der DSN von Lauf 3 (Scratchpad, 20.11.2026),
# offen / Durchkontaktierungen: algorithm v19, plane_via_costs 50, start_ripup_costs 50 und 20: je 1 offen;
# via_costs 100: 2/-, 45/40/35: 1/4, 34: 1/5, 33: 2/5, 32: 1/3, 31: 0/3, 30: 0/3, 29: 0/3, 28: 0/3, 27/26: 3/2,
# 25: 1/7, 20: 0/9 (Lauf 4). 30 liegt in der Mitte des Bereichs 28 bis 31 mit vollständigem Routing und den
# wenigsten Durchkontaktierungen (Anforderungen, Fertigung: „so wenige wie möglich“).
# improvement_threshold ist ein Anteil: 0.5 wurde als 50 % gelesen (Lauf 1), 0.005 = 0,5 %.
# Ein Thread je Stufe, damit der Lauf nicht von der Thread-Reihenfolge abhängt.
START=$(date '+%Y-%m-%d %H:%M:%S')
T0=$(date +%s)
java -jar "$FR_JAR" "${ARGS[@]}" > "$L/freerouting.log" 2>&1
FR_RC=$?
DAUER=$(( $(date +%s) - T0 ))
rm -rf "$UD"

# SES-Import an einer Kopie: temporäres Projekt mit Projektdatei, Schaltplan und Bibliotheken
DRC_V=-; DRC_U=-; IMP_RC=-
if [ $FR_RC -eq 0 ] && [ -s "$L/CAN_Lernpruefstand.ses" ]; then
  K=$(mktemp -d "${TMPDIR:-/tmp}/ses_kopie.XXXXXX")
  cp $C/CAN_Lernpruefstand.kicad_pcb $C/CAN_Lernpruefstand.kicad_pro $C/CAN_Lernpruefstand.kicad_sch \
     $C/CAN_Lernpruefstand.kicad_sym $C/fp-lib-table $C/sym-lib-table "$K/"
  cp -R $C/*.pretty "$K/"
  "$KPY" $C/scripts/gen_routing.py --in "$K/CAN_Lernpruefstand.kicad_pcb" --ses "$L/CAN_Lernpruefstand.ses" \
         --out "$K/CAN_Lernpruefstand.kicad_pcb" 2>&1 | filt | tee "$L/import.txt"
  IMP_RC=${PIPESTATUS[0]}
  "$KC" pcb drc --schematic-parity --severity-all --format json -o "$L/drc.json" "$K/CAN_Lernpruefstand.kicad_pcb" >/dev/null 2>&1
  "$KC" pcb drc --schematic-parity --severity-all -o "$L/drc.txt" "$K/CAN_Lernpruefstand.kicad_pcb" >/dev/null 2>&1
  read -r DRC_V DRC_U DRC_P < <(python3 -c "
import json,sys; d=json.load(open(sys.argv[1]))
print(len(d.get('violations',[])), len(d.get('unconnected_items',[])), len(d.get('schematic_parity',[])))" "$L/drc.json")
  rm -rf "$K"
fi
cat > "$L/LAUF.md" <<EOF
# Freerouting-Lauf $n

| | |
|---|---|
| Start | $START |
| Dauer | $DAUER s |
| Freerouting | $FR_VERSION, \`$FR_JAR\` |
| Herkunft | $FR_QUELLE |
| SHA-256 Soll | \`$FR_SHA256\` |
| SHA-256 Ist | \`$IST\` |
| Java | $JAVA_V |
| Exit-Code Freerouting | $FR_RC |
| Exit-Code SES-Import (Kopie) | $IMP_RC |
| DRC der Kopie: Verstöße / unverbunden / Schaltplan-Abweichungen | $DRC_V / $DRC_U / ${DRC_P:--} |

Aufruf (aus dem Projektwurzelverzeichnis, \`<UD>\` = temporäres Einstellungsverzeichnis):

\`\`\`
java -jar $FR_JAR $(printf '%s ' "${ARGS[@]}" | sed "s|$UD|<UD>|g")
\`\`\`

Protokoll: \`freerouting.log\`, Ergebnis: \`CAN_Lernpruefstand.ses\`, Eingabe: \`CAN_Lernpruefstand.dsn\`,
Import an der Kopie: \`import.txt\`, DRC der Kopie: \`drc.txt\`, \`drc.json\`.
EOF
echo "Lauf $n: Freerouting $FR_RC, Import $IMP_RC, DRC Verstöße $DRC_V, unverbunden $DRC_U ($DAUER s) -> $L"
if [ "$FR_RC" = 0 ] && [ "$IMP_RC" = 0 ] && [ "$DRC_V" = 0 ] && [ "$DRC_U" = 0 ] && [ "${DRC_P:-x}" = 0 ]; then
  cp "$L/CAN_Lernpruefstand.ses" "$R/CAN_Lernpruefstand.ses"
  echo "lauf_$n" > "$R/BEZUG.txt"
  echo "Bezugsstand: $R/CAN_Lernpruefstand.ses (aus lauf_$n)"
  exit 0
fi
exit 1
