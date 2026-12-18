#!/usr/bin/env bash
# Nachweis: Die Netzliste hängt nicht von der Reihenfolge der Builds ab.
#   0. frischer Stand: erzeugte Projektdatei und Platine löschen, Projekt mit gen_lib.py neu anlegen
#   1. build_schaltplan.sh          -> Netzliste A (vor build_platine.sh)
#   2. build_platine.sh
#   3. build_schaltplan.sh          -> Netzliste B (nach build_platine.sh)
#   4. A und B vergleichen (nur die Zeile mit dem Exportdatum darf abweichen), Bericht reports/NETZLISTE_REIHENFOLGE.md
# Aufruf aus dem Projektwurzelverzeichnis: bash knoten/scripts/check_netzliste_reihenfolge.sh
# Exit 0 = gleich, 1 = verschieden, 3 = ein Build ist gescheitert.
set -u
cd "$(dirname "$0")/../.." || exit 3
C=knoten
R=$C/reports
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

rm -f $C/CAN_Lernpruefstand.kicad_pro $C/CAN_Lernpruefstand.kicad_pcb $R/netlist.net
python3 $C/scripts/gen_lib.py >/dev/null || exit 3
bash $C/scripts/build_schaltplan.sh >"$TMP/s1.log" 2>&1; s1=$?
cp $R/netlist.net "$TMP/A.net" 2>/dev/null || exit 3
bash $C/scripts/build_platine.sh >"$TMP/p.log" 2>&1; p=$?
bash $C/scripts/build_schaltplan.sh >"$TMP/s2.log" 2>&1; s2=$?
cp $R/netlist.net "$TMP/B.net" 2>/dev/null || exit 3
[ $s1 -eq 0 ] && [ $p -eq 0 ] && [ $s2 -eq 0 ] || { echo "Build gescheitert: schaltplan $s1, platine $p, schaltplan $s2"; exit 3; }

grep -v '(date ' "$TMP/A.net" > "$TMP/A.ohne_datum"
grep -v '(date ' "$TMP/B.net" > "$TMP/B.ohne_datum"
diff -q "$TMP/A.ohne_datum" "$TMP/B.ohne_datum" >/dev/null; gleich=$?
nA=$(diff "$TMP/A.net" "$TMP/B.net" | grep -c '^[<>]')
klassen() { python3 - "$1" <<'EOF'
import sys
sys.path.insert(0, "knoten/scripts")
from sexpr import find, find_all, parse
n = parse(open(sys.argv[1], encoding="utf-8").read())
print(", ".join("%s=%s" % (find(x, "name")[1], find(x, "class")[1]) for x in find_all(find(n, "nets"), "net")
                if find(x, "name")[1] in ("5V", "3V3", "GND", "SCK")))
EOF
}
kA=$(klassen "$TMP/A.net"); kB=$(klassen "$TMP/B.net")
{
  echo "# Netzliste unabhängig von der Build-Reihenfolge"
  echo
  echo "Erzeugt von \`knoten/scripts/check_netzliste_reihenfolge.sh\`. Frischer Stand: erzeugte Projektdatei und"
  echo "Platine gelöscht, Projekt mit \`gen_lib.py\` neu angelegt (Netzklasse „Versorgung“ für 5V, 3V3, GND)."
  echo
  echo "| Schritt | Ergebnis |"
  echo "|---|---|"
  echo "| build_schaltplan.sh vor build_platine.sh (Netzliste A) | Exit $s1 |"
  echo "| build_platine.sh | Exit $p |"
  echo "| build_schaltplan.sh nach build_platine.sh (Netzliste B) | Exit $s2 |"
  echo "| Netzklassen in A | $kA |"
  echo "| Netzklassen in B | $kB |"
  echo "| abweichende Zeilen A/B gesamt | $nA (nur Exportdatum erwartet: 2) |"
  echo "| A und B ohne Exportdatum identisch | $([ $gleich -eq 0 ] && echo ja || echo '**nein**') |"
  echo
  echo "Netzliste A: SHA-256 ohne Datumszeile $(shasum -a 256 "$TMP/A.ohne_datum" | cut -c1-16)…, Netzliste B: $(shasum -a 256 "$TMP/B.ohne_datum" | cut -c1-16)…"
} > $R/NETZLISTE_REIHENFOLGE.md
echo "Netzliste vor/nach build_platine.sh ohne Datum identisch: $([ $gleich -eq 0 ] && echo ja || echo nein) ($nA abweichende Zeilen)"
echo "A: $kA"
echo "B: $kB"
[ $gleich -eq 0 ] && exit 0
exit 1
