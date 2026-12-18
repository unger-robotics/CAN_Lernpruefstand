#!/usr/bin/env python3
"""Prüft den Schaltplan der Knotenplatine gegen die Anforderungen.

Eingaben (von build_schaltplan.sh erzeugt):
  reports/netlist.net  Netzliste von kicad-cli (kicadsexpr)
  reports/erc.json     ERC von kicad-cli (--severity-all)
Sollwerte, von Hand aus doku/Anforderungen.md abgeschrieben, NICHT aus gen_schematic.py abgeleitet:
  scripts/soll/verbindungen_soll.csv  ("Verbindungen je Knoten", LED, Taster, V1, F2, F3, F4, F9 bis F12,
                                       nicht belegte Anschlüsse)
  Netz "*Name": Netz ohne Namen in den Anforderungen. Geprüft werden nur seine Pins; der Name im
  Schaltplan ist beliebig, darf aber kein Sollname und kein "unconnected-…" sein.
  scripts/soll/bauteile_soll.csv      (Bauteilliste: Bezeichner, KiCad-Symbol, KiCad-Footprint)

Aufruf: python3 knoten/scripts/check_schaltplan.py [netlist.net [erc.json]]
Exit 0 = bestanden, 1 = Abweichung, 3 = Eingabe fehlt.  Bericht: reports/SCHALTPLANPRUEFUNG.md
"""
import csv
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sexpr import find, find_all, parse  # noqa: E402

OUT = os.path.dirname(HIER)
REPORTS = os.path.join(OUT, "reports")
NETLIST = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPORTS, "netlist.net")
ERC = sys.argv[2] if len(sys.argv) > 2 else os.path.join(REPORTS, "erc.json")
BERICHT = os.path.join(REPORTS, "SCHALTPLANPRUEFUNG.md")


def lies_csv(name):
    with open(os.path.join(HIER, "soll", name), encoding="utf-8") as fh:
        zeilen = list(csv.DictReader(fh, delimiter=";"))
    for z in zeilen:
        if None in z or None in z.values():
            raise SystemExit("FEHLER: %s, falsche Spaltenzahl: %s" % (name, z))
    return zeilen


def wert(node, name):
    ch = find(node, name)
    return str(ch[1]) if ch is not None and len(ch) > 1 else ""


def pkey(ref, pin):
    return (ref, pin)


def pstr(k):
    return "%s-%s" % k


def sortkey(k):
    ref, pin = k
    kopf = ref.rstrip("0123456789")
    return (kopf, int(ref[len(kopf):] or 0), int(pin) if pin.isdigit() else 0, pin)


def main():
    for p in (NETLIST, ERC):
        if not os.path.exists(p):
            print("FEHLER: Eingabe fehlt:", p)
            return 3
    with open(NETLIST, encoding="utf-8") as fh:
        net = parse(fh.read())
    with open(ERC, encoding="utf-8") as fh:
        erc = json.load(fh)
    soll_v = lies_csv("verbindungen_soll.csv")
    soll_b = lies_csv("bauteile_soll.csv")

    fehler = []
    zeilen = []

    # ---------------------------------------------------------------- ERC
    verstoesse = [v for s in erc.get("sheets", []) for v in s.get("violations", [])]
    erc_ok = not verstoesse and not erc.get("ignored_checks") and \
        set(erc.get("included_severities", [])) >= {"error", "warning"}
    if not erc_ok:
        fehler.append("ERC: %d Meldungen, ausgeblendet: %s" % (len(verstoesse), erc.get("ignored_checks")))

    # ---------------------------------------------------------------- Bauteile
    comps = {}
    for c in find_all(find(net, "components"), "comp"):
        ls = find(c, "libsource")
        comps[wert(c, "ref")] = dict(value=wert(c, "value"), fp=wert(c, "footprint"),
                                     sym="%s:%s" % (wert(ls, "lib"), wert(ls, "part")))
    bauteil_zeilen = []
    soll_refs = [b["Ref"] for b in soll_b]
    for b in soll_b:
        ist = comps.get(b["Ref"])
        ok = ist is not None and ist["sym"] == b["Symbol"] and ist["fp"] == b["Footprint"]
        if not ok:
            fehler.append("Bauteil %s: Soll %s / %s, Ist %s" % (b["Ref"], b["Symbol"], b["Footprint"], ist))
        bauteil_zeilen.append("| %s | `%s` | `%s` | %s | %s |" % (
            b["Ref"], ist["sym"] if ist else "fehlt", ist["fp"] if ist else "fehlt",
            ist["value"] if ist else "–", "ja" if ok else "**nein**"))
    for ref in sorted(set(comps) - set(soll_refs)):
        fehler.append("Bauteil %s steht nicht in der Bauteilliste" % ref)
        bauteil_zeilen.append("| %s | `%s` | `%s` | %s | **nein** (nicht in Bauteilliste) |" % (
            ref, comps[ref]["sym"], comps[ref]["fp"], comps[ref]["value"]))

    # ---------------------------------------------------------------- Pins aller Bauteile (libparts)
    libpins = {}                        # Symbol -> {Pinnummer: Pinname}
    for lp in find_all(find(net, "libparts"), "libpart"):
        pins = find(lp, "pins")
        libpins["%s:%s" % (wert(lp, "lib"), wert(lp, "part"))] = \
            {wert(p, "num"): wert(p, "name") for p in find_all(pins, "pin")} if pins is not None else {}
    alle_pins = {pkey(r, p) for r, c in comps.items() for p in libpins.get(c["sym"], {})}

    # ---------------------------------------------------------------- Netze Ist
    ist_netze = {}                      # Name -> {Pin: (Pinname, Pintyp)}
    pin_netz = {}
    for n in find_all(find(net, "nets"), "net"):
        name = wert(n, "name")
        knoten = {}
        for k in find_all(n, "node"):
            key = pkey(wert(k, "ref"), wert(k, "pin"))
            # Pinname aus libparts. KiCad 10.0.8 schreibt pinfunction als "<Pinname>_<Pinnummer>"
            # (z. B. "D8_9"), bei leerem Pinnamen fehlt pinfunction. Beides wird gegengeprüft.
            pname = libpins.get(comps.get(key[0], {}).get("sym"), {}).get(key[1])
            pf = wert(k, "pinfunction")
            if pname is None or pf not in ((pname + "_" + key[1]) if pname else "", pname):
                fehler.append("Pin %s: pinfunction %r passt nicht zum Pinnamen %r" % (pstr(key), pf, pname))
            knoten[key] = (pname or "", wert(k, "pintype"))
            if key in pin_netz:
                fehler.append("Pin %s liegt in zwei Netzen" % pstr(key))
            pin_netz[key] = name
        if name in ist_netze:
            fehler.append("Netzname %s kommt mehrfach vor" % name)
        ist_netze[name] = knoten

    # ---------------------------------------------------------------- Netze Soll
    soll_netze = {}
    for z in soll_v:
        soll_netze.setdefault(z["Netz"], []).append(z)
    soll_pins = {pkey(z["Ref"], z["Pin"]) for z in soll_v}
    if len(soll_pins) != len(soll_v):
        fehler.append("Solltabelle: ein Pin steht mehrfach")

    benutzt = set()
    netz_zeilen = []
    pin_zeilen = []
    for netz, zs in soll_netze.items():
        soll = {pkey(z["Ref"], z["Pin"]): z for z in zs}
        if netz == "NC":
            for k, z in soll.items():
                name = pin_netz.get(k, "")
                kn = ist_netze.get(name, {})
                ok = name.startswith("unconnected-") and set(kn) == {k} and "no_connect" in kn[k][1] \
                    and kn[k][0] == z["Pinname"]
                benutzt.add(name)
                if not ok:
                    fehler.append("NC %s: Ist %s %s" % (pstr(k), name, kn))
                netz_zeilen.append("| nicht verbunden | %s (%s), Kennzeichen „Nicht verbunden“ | %s | %s |" % (
                    pstr(k), z["Pinname"], "%s (%s), %s" % (pstr(k), kn.get(k, ("?",))[0], name) if kn else "fehlt",
                    "ja" if ok else "**nein**"))
                pin_zeilen.append((k, "nicht verbunden", z, kn.get(k, ("", ""))[0], name, ok))
            continue
        if netz.startswith("*"):        # Netz ohne Namen: über den ersten Soll-Pin suchen
            name = pin_netz.get(sorted(soll, key=sortkey)[0], "")
            anzeige = "ohne Namen (%s)" % netz[1:]
            name_ok = name not in soll_netze and not name.startswith("unconnected-")
        else:
            name = netz
            anzeige = netz
            name_ok = name in ist_netze
        benutzt.add(name)
        ist = ist_netze.get(name, {})
        menge_ok = name_ok and set(ist) == set(soll)
        namen_ok = all(ist.get(k, (None,))[0] == z["Pinname"] for k, z in soll.items())
        ok = menge_ok and namen_ok
        if not ok:
            fehler.append("Netz %s: Soll %s, Ist %s (%s)" % (anzeige, sorted(map(pstr, soll)),
                                                           sorted(map(pstr, ist)), name))
        fmt = lambda ks, quelle: ", ".join(                                   # noqa: E731
            "%s%s" % (pstr(k), " (%s)" % quelle(k) if quelle(k) else "") for k in sorted(ks, key=sortkey))
        netz_zeilen.append("| %s | %s | %s | %s |" % (
            anzeige, fmt(soll, lambda k: soll[k]["Pinname"]),
            (fmt(ist, lambda k: ist[k][0]) or "fehlt") + ("" if name == netz else " – Netz `%s`" % name),
            "ja" if ok else "**nein**"))
        for k, z in soll.items():
            pin_zeilen.append((k, anzeige, z, ist.get(k, ("",))[0], pin_netz.get(k, "fehlt"),
                               pin_netz.get(k) == name and ist.get(k, (None,))[0] == z["Pinname"] and name_ok))

    for name in sorted(set(ist_netze) - benutzt):
        fehler.append("zusätzliches Netz %s: %s" % (name, sorted(map(pstr, ist_netze[name]))))
        netz_zeilen.append("| %s | – | %s | **nein** (nicht in den Anforderungen) |" % (
            name, ", ".join(map(pstr, sorted(ist_netze[name], key=sortkey)))))
    ohne_soll = alle_pins - soll_pins
    if ohne_soll:
        fehler.append("Pins ohne Sollangabe: %s" % sorted(map(pstr, ohne_soll)))
    ohne_netz = soll_pins - set(pin_netz)
    if ohne_netz:
        fehler.append("Soll-Pins fehlen in der Netzliste: %s" % sorted(map(pstr, ohne_netz)))

    # ---------------------------------------------------------------- Bericht
    ergebnis = "BESTANDEN" if not fehler else "NICHT BESTANDEN"
    pin_zeilen.sort(key=lambda t: sortkey(t[0]))
    L = ["# Schaltplanprüfung Knotenplatine CAN-Lernprüfstand", "",
         "Erzeugt von `knoten/scripts/check_schaltplan.py`. Ist = Netzliste von kicad-cli %s "
         "(`reports/netlist.net`). Soll = von Hand aus `doku/Anforderungen.md` abgeschrieben "
         "(`scripts/soll/verbindungen_soll.csv`, `scripts/soll/bauteile_soll.csv`), nicht aus dem Generator abgeleitet."
         % erc.get("kicad_version", "?"), "",
         "**Ergebnis: %s** – %d Abweichungen." % (ergebnis, len(fehler)), ""]
    if fehler:
        L += ["## Abweichungen", ""] + ["- " + f for f in fehler] + [""]
    L += ["## ERC", "",
          "kicad-cli `sch erc --severity-all`: %d Meldungen, ausgeblendete Prüfungen: %s. Ergebnis: %s." % (
              len(verstoesse), ", ".join(erc.get("ignored_checks", [])) or "keine", "ja" if erc_ok else "**nein**"), "",
          "## Netze", "",
          "Pinangabe als Bezeichner-Pinnummer (Pinname im Symbol).", "",
          "| Netz | Soll | Ist | stimmt |", "|---|---|---|---|"] + netz_zeilen + [
          "", "## Pins einzeln", "",
          "| Pin | Netz Soll | Pinname Soll | Pinname Ist | Netz Ist | Quelle | stimmt |",
          "|---|---|---|---|---|---|---|"]
    for k, anzeige, z, pn_ist, n_ist, ok in pin_zeilen:
        L.append("| %s | %s | %s | %s | %s | %s | %s |" % (pstr(k), anzeige, z["Pinname"] or "–", pn_ist or "–",
                                                           n_ist, z["Quelle"], "ja" if ok else "**nein**"))
    L += ["", "Alle %d Pins der %d Bauteile stehen in der Solltabelle: %s." % (
        len(alle_pins), len(comps), "ja" if not ohne_soll else "**nein**"),
          "", "## Bauteile", "",
          "| Bezeichner | Symbol Ist | Footprint Ist | Wert Ist | stimmt mit Bauteilliste |",
          "|---|---|---|---|---|"] + bauteil_zeilen + [""]
    with open(BERICHT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    print("Schaltplanprüfung:", ergebnis, "-", len(fehler), "Abweichungen; Bericht:", os.path.relpath(BERICHT, os.path.dirname(OUT)))
    for f in fehler:
        print("  -", f)
    return 0 if not fehler else 1


if __name__ == "__main__":
    sys.exit(main())
