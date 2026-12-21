#!/usr/bin/env python3
# Prüft, ob jedes interne Linkziel (GoTo mit benanntem Ziel) im PDF existiert.
# Aufruf: qpdf --json=2 --json-key=qpdf <notiz>.pdf | python3 linkziele.py
import json, sys

objs = json.load(sys.stdin)["qpdf"][1]
def obj(ref):
    o = objs.get("obj:" + ref, {})
    return o.get("value", o)
def deref(v):
    return obj(v) if isinstance(v, str) and v.endswith(" R") else v

# Zielnamen aus dem Names-Baum /Dests sammeln (Blätter: /Names [name ref ...])
ziele, offen = set(), []
for k, o in objs.items():
    v = o.get("value") if isinstance(o, dict) else None
    if isinstance(v, dict) and "/Dests" in v and "/Type" not in v:
        offen.append(deref(v["/Dests"]))
while offen:
    n = deref(offen.pop())
    for i, x in enumerate(n.get("/Names", [])[::2]):
        ziele.add(x)
    offen += [deref(k) for k in n.get("/Kids", [])]

fehlt, gesamt = [], 0
for o in objs.values():
    v = o.get("value") if isinstance(o, dict) else None
    if not (isinstance(v, dict) and v.get("/Subtype") == "/Link"):
        continue
    a = deref(v.get("/A", {}))
    d = a.get("/D") if a.get("/S") == "/GoTo" else v.get("/Dest")
    if isinstance(d, str) and not d.endswith(" R"):
        gesamt += 1
        if d not in ziele:
            fehlt.append(d)
print(f"{gesamt} interne Links, {len(ziele)} Ziele, {len(fehlt)} ohne Ziel")
for d in sorted(set(fehlt)):
    print("  fehlt:", d)
sys.exit(1 if fehlt else 0)
