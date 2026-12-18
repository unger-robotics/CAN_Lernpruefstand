#!/usr/bin/env python3
"""Stufe 4 CAN-Lernprüfstand: DSN der aktuellen Platzierung gegen die Eingabe-DSN des Bezugslaufs prüfen.

Der SES-Bezugsstand gilt nur, solange die Platzierung für Freerouting dieselbe ist. Verglichen wird strukturiert
(S-Ausdrücke); ausgenommen sind nur die `outline`-Einträge der Bauteilbilder (library/image/outline): Darin schreibt
pcbnew den Bestückungsdruck, und Freerouting 2.5.0 behandelt Bauteilumrisse nicht als Hindernis
(ComponentOutline.isObstacle() = false). Jede andere Abweichung ist ein Fehler (Nutzer, 14.11.2026, Variante A).

Aufruf: python3 knoten/scripts/check_dsn_bezug.py AKTUELL.dsn
  Bezug: knoten/reports/freerouting/<Lauf aus BEZUG.txt>/CAN_Lernpruefstand.dsn
Bericht: knoten/reports/DSN_BEZUG.md.  Exit 0 = gleich bis auf Bauteilumrisse, 1 = Abweichung, 3 = Eingabe fehlt.
"""
import hashlib
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sexpr import dumps, parse  # noqa: E402

OUT = os.path.dirname(HIER)
FR = os.path.join(OUT, "reports", "freerouting")
BERICHT = os.path.join(OUT, "reports", "DSN_BEZUG.md")


def lade(p):
    with open(p, encoding="utf-8") as fh:
        text = fh.read()
    return parse(re.sub(r'\(string_quote\s+"\s*\)', "", text))   # einzelnes " versteht der Parser nicht


def sha(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def ohne_bild_umrisse(root):
    """Kopie ohne (outline …) direkt unter (library (image …)); sonst unverändert."""
    def bild(img):
        return [c for c in img if not (isinstance(c, list) and c and c[0] == "outline")]

    def lib(node):
        return [bild(c) if isinstance(c, list) and c and c[0] == "image" else c for c in node]
    return [lib(c) if isinstance(c, list) and c and c[0] == "library" else c for c in root]


def bilder(root):
    for c in root:
        if isinstance(c, list) and c and c[0] == "library":
            return {str(i[1]): i for i in c[1:] if isinstance(i, list) and i and i[0] == "image"}
    return {}


def unterschiede(a, b, pfad="pcb"):
    if not isinstance(a, list) or not isinstance(b, list):
        return [] if a == b else [pfad]
    if len(a) != len(b):
        return [pfad + " (Anzahl Einträge %d → %d)" % (len(a), len(b))]
    res = []
    for x, y in zip(a, b):
        name = x[0] + ("" if len(x) < 2 or isinstance(x[1], list) else " " + str(x[1])) if isinstance(x, list) and x else str(x)
        res += unterschiede(x, y, pfad + "/" + name)
    return res


def main():
    if len(sys.argv) != 2 or not os.path.exists(sys.argv[1]):
        print("FEHLER: aktuelle DSN fehlt")
        return 3
    bezug_txt = os.path.join(FR, "BEZUG.txt")
    if not os.path.exists(bezug_txt):
        print("FEHLER: BEZUG.txt fehlt")
        return 3
    lauf = open(bezug_txt, encoding="utf-8").read().strip()
    ref = os.path.join(FR, lauf, "CAN_Lernpruefstand.dsn")
    if not os.path.exists(ref):
        print("FEHLER: Eingabe-DSN des Bezugslaufs fehlt:", ref)
        return 3
    a, b = lade(ref), lade(sys.argv[1])
    rest = unterschiede(ohne_bild_umrisse(a), ohne_bild_umrisse(b))
    ba, bb = bilder(a), bilder(b)
    umriss = sorted(k for k in set(ba) | set(bb) if k in ba and k in bb and ba[k] != bb[k])
    ok = not rest
    L = ["# DSN gegen die Eingabe des Bezugslaufs (Stufe 4)", "",
         "Erzeugt von `knoten/scripts/check_dsn_bezug.py` (Aufruf aus `build_routing.sh`). Die SES-Datei "
         "`reports/freerouting/CAN_Lernpruefstand.ses` stammt aus `%s`. Sie bleibt Bezugsstand, solange die DSN der "
         "aktuellen Platzierung der Eingabe dieses Laufs entspricht; ausgenommen sind nur die `outline`-Einträge der "
         "Bauteilbilder (Bestückungsdruck; Freerouting 2.5.0: `ComponentOutline.isObstacle()` liefert `false`). "
         "Jede andere Abweichung bricht den Build ab (Nutzer, 14.11.2026)." % lauf, "",
         "**Ergebnis: %s**" % ("gleich bis auf Bauteilumrisse" if ok else "ABWEICHUNG – SES-Bezugsstand ungültig"), "",
         "| DSN | Datei | SHA-256 |", "|---|---|---|",
         "| Eingabe %s (Bezug) | `knoten/reports/freerouting/%s/CAN_Lernpruefstand.dsn` | `%s` |" % (lauf, lauf, sha(ref)),
         "| aktuelle Platzierung | Export in ein temporäres Verzeichnis | `%s` |" % sha(sys.argv[1]), "",
         "| Vergleich | Ergebnis |", "|---|---|",
         "| ohne `outline` der Bauteilbilder | %s |" % ("gleich" if ok else "**%d Abweichungen**" % len(rest)),
         "| Bauteilbilder mit anderem `outline` | %s |" % (", ".join("`%s`" % k for k in umriss) or "keine"), ""]
    if rest:
        L += ["Abweichungen:", ""] + ["- `%s`" % r for r in rest[:50]] + [""]
    with open(BERICHT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    print("DSN gegen %s: %s; Bericht: knoten/reports/DSN_BEZUG.md" % (
        lauf, "gleich bis auf Bauteilumrisse (%s)" % (", ".join(umriss) or "keine") if ok
        else "ABWEICHUNG (%d), SES-Bezugsstand ungültig" % len(rest)))
    for r in rest[:10]:
        print("  Abweichung:", r)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
