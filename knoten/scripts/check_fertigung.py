#!/usr/bin/env python3
"""Stufe 5 CAN-Lernprüfstand: Fertigungsdaten (ZIP für JLCPCB) zurücklesen und gegen die Platinendatei prüfen.

Sollwerte kommen aus der Platinendatei knoten/CAN_Lernpruefstand.kicad_pcb (gelesen mit sexpr.py), nicht aus dem
Exportskript. Die Gerber- und Bohrdateien liest gerber_lesen.py (eigener Leser, nur stdlib).

  1. Dateiliste: je Lage genau eine Datei mit passender X2-Dateifunktion und Protel-Endung, Bohrdaten PTH/NPTH;
     Inhalt je Lage: Soll aus der Platinendatei. Hat die Platine Elemente auf der Lage, darf die Datei nicht leer
     sein; hat sie keine (B.Silkscreen, Entscheidung Nutzer 14.11.2026), muss die Datei vorhanden und leer sein
  2. Umriss: Edge.Cuts geschlossen, Rahmen = Edge.Cuts der Platine = Platinengröße in reports/PLATZIERUNG.md
  3. Bohrungen: jede Bohrung der Platine (Pads, Durchkontaktierungen, H1–H4, Modul-H1/H2 in J2) nach Zahl,
     Durchmesser, Lage und Datei (PTH/NPTH); keine zusätzlichen Bohrungen
  4. Kupfer: Pads als Blitze (Lage, Größe), Leiterbahnen (Endpunkte, Breite), GND-Fläche (Fläche in mm²);
     Lötstoppmaske: Öffnung je Pad (Größe inkl. Maskenrand), keine Öffnung an Durchkontaktierungen (abgedeckt);
     Bestückungsdruck: kleinste Strichbreite ≥ 0,15 mm, kein „JLC“-Platzhalter
  5. Exporteinstellungen: Soll aus der JLCPCB-Anleitung für KiCad 9 (Nr. 30), Ist aus den Dateien gelesen
  6. Lagenbilder aus den zurückgelesenen Daten (SVG -> PNG und PDF 1:1 mit rsvg-convert)

Ausgabe: knoten/reports/FERTIGUNG.md, knoten/reports/fertigung_bilder/*.png, knoten/reports/Fertigung_Gerber_rueckgelesen.pdf
Aufruf: python3 knoten/scripts/check_fertigung.py --zip ZIP [--flaechen JSON] [--drc JSON]
Exit 0 = bestanden, 1 = Abweichung, 3 = Eingabe/Werkzeug fehlt.
"""
import argparse
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from sexpr import find, find_all, parse  # noqa: E402
import gerber_lesen as gl  # noqa: E402

OUT = os.path.dirname(HIER)
WURZEL = os.path.dirname(OUT)
PCB = os.path.join(OUT, "CAN_Lernpruefstand.kicad_pcb")
R = os.path.join(OUT, "reports")
BERICHT = os.path.join(R, "FERTIGUNG.md")
BILDER = os.path.join(R, "fertigung_bilder")
PDF = os.path.join(R, "Fertigung_Gerber_rueckgelesen.pdf")
PLATZIERUNG = os.path.join(R, "PLATZIERUNG.md")
NEUAUFBAU = os.path.join(R, "NEUAUFBAU.md")

TOL_POS = 0.0005           # mm, Lage (Gerber 4.6 und Excellon schreiben auf 1 µm bzw. 0,1 µm)
TOL_MASS = 0.0005          # mm, Durchmesser und Größen
TOL_BOHR = 0.0005 + 1e-7   # mm, Lage der Bohrungen: Excellon von KiCad schreibt mm mit 3 Nachkommastellen (1 µm),
                           # Rundung bis zur halben Auflösung (z. B. 74,6165 -> 74,617); 1e-7 nur gegen Gleitkommareste
SILK_MIN = 0.15            # Festlegung (Nutzer, 14.11.2026): Linien und Schriftstrich mindestens 0,15 mm

# Lage -> (X2-Dateifunktion, Protel-Endung, Beschreibung); Auftrag Stufe 5 B.2 und JLCPCB-Anleitung (Nr. 30)
LAGEN = [
    ("F.Cu", "Copper,L1,Top", ".gtl", "Kupfer oben"),
    ("B.Cu", "Copper,L2,Bot", ".gbl", "Kupfer unten"),
    ("F.Mask", "Soldermask,Top", ".gts", "Lötstoppmaske oben"),
    ("B.Mask", "Soldermask,Bot", ".gbs", "Lötstoppmaske unten"),
    ("F.SilkS", "Legend,Top", ".gto", "Bestückungsdruck oben"),
    ("B.SilkS", "Legend,Bot", ".gbo", "Bestückungsdruck unten"),
    ("Edge.Cuts", "Profile,NP", ".gm1", "Umriss"),
]
BOHR = [("PTH", "Plated,1,2,PTH", "-PTH.drl", "Bohrungen durchkontaktiert"),
        ("NPTH", "NonPlated,1,2,NPTH", "-NPTH.drl", "Bohrungen nicht durchkontaktiert")]
FARBE = {"F.Cu": "#C83434", "B.Cu": "#4D7FC4", "F.Mask": "#1E1E1E", "B.Mask": "#1E1E1E", "F.SilkS": "#000000",
         "B.SilkS": "#000000", "Edge.Cuts": "#000000"}

# Module-Löcher im Footprint J2 (Anforderungen S1: Modul-H2 bei (3,0 | 3,0), Modul-H1 bei (35,0 | 3,0))
J2_LOECHER = {(3.0, 3.0): "Modul-H2", (35.0, 3.0): "Modul-H1"}


# ---------------------------------------------------------------- Platinendatei (Soll)
def f(v):
    return float(v)


def kicad_drehen(x, y, winkel):
    """KiCad-Drehung (Grad, gegen den Uhrzeigersinn in der Ansicht, y nach unten)."""
    if not winkel:
        return x, y
    c, s = math.cos(math.radians(winkel)), math.sin(math.radians(winkel))
    return x * c + y * s, -x * s + y * c


def lagen_aus(liste):
    erg = set()
    for l in liste:
        if l.startswith("*."):
            erg |= {"F." + l[2:], "B." + l[2:]}
        else:
            erg.add(l)
    return erg


def platine_lesen():
    with open(PCB, encoding="utf-8") as fh:
        b = parse(fh.read())
    s = {"dicke": f(find(find(b, "general"), "thickness")[1])}
    lagen = find(b, "layers")
    s["lagen"] = {x[1]: x[2] for x in lagen[1:] if isinstance(x, list)}
    s["kupferlagen"] = [n for n, t in s["lagen"].items() if n.endswith(".Cu") and t in ("signal", "power", "mixed")]
    setup = find(b, "setup")
    s["maskenrand"] = f(find(setup, "pad_to_mask_clearance")[1]) if find(setup, "pad_to_mask_clearance") else 0.0
    tent = find(setup, "tenting")
    s["tenting"] = {k: find(tent, k)[1] == "yes" for k in ("front", "back")} if tent else {"front": False, "back": False}
    tb = find(b, "title_block")
    s["titel"] = {k: (find(tb, k)[1] if tb and find(tb, k) else "") for k in ("title", "rev", "date")}

    pads, elemente, texte = [], {}, []
    rand = []

    def zaehle(lage):
        elemente[lage] = elemente.get(lage, 0) + 1

    for n in b[1:]:
        if not isinstance(n, list):
            continue
        if n[0].startswith("gr_"):
            l = find(n, "layer")
            if l:
                zaehle(l[1])
                if l[1] == "Edge.Cuts":
                    rand.append(n)
            if n[0] == "gr_text":
                texte.append((n[1], l[1] if l else ""))
    for fp in find_all(b, "footprint"):
        at = find(fp, "at")
        fx, fy, fw = f(at[1]), f(at[2]), f(at[3]) if len(at) > 3 else 0.0
        ref = next((p[2] for p in find_all(fp, "property") if p[1] == "Reference"), "?")
        fp_rand = find(fp, "solder_mask_margin")
        for p in find_all(fp, "property"):
            l = find(p, "layer")
            versteckt = (find(p, "hide") is not None and find(p, "hide")[1:] != ["no"]) or \
                (find(p, "effects") is not None and find(find(p, "effects"), "hide") is not None)
            if l and not versteckt:
                zaehle(l[1])
                texte.append((p[2], l[1]))
        for n in fp[1:]:
            if isinstance(n, list) and n[0].startswith("fp_"):
                l = find(n, "layer")
                if l:
                    zaehle(l[1])
                if n[0] == "fp_text":
                    texte.append((n[2], l[1] if l else ""))
        for p in find_all(fp, "pad"):
            pat = find(p, "at")
            px, py = f(pat[1]), f(pat[2])
            pw = f(pat[3]) if len(pat) > 3 else 0.0
            dx, dy = kicad_drehen(px, py, fw)
            gr = find(p, "size")
            dr = find(p, "drill")
            bohr = None
            if dr:
                if dr[1] == "oval":
                    bohr = ("oval", f(dr[2]), f(dr[3]) if len(dr) > 3 and not isinstance(dr[3], list) else f(dr[2]))
                else:
                    bohr = ("rund", f(dr[1]))
            pr = find(p, "solder_mask_margin")
            pads.append({
                "ref": ref, "nr": p[1], "art": p[2], "form": p[3], "x": fx + dx, "y": fy + dy, "winkel": pw,
                "rel": (px, py), "w": f(gr[1]), "h": f(gr[2]), "bohr": bohr, "lagen": lagen_aus(find(p, "layers")[1:]),
                "maskenrand": f(pr[1]) if pr else (f(fp_rand[1]) if fp_rand else s["maskenrand"]),
                "netz": find(p, "net")[1] if find(p, "net") else ""})
    s["pads"], s["elemente"], s["texte"], s["rand"] = pads, elemente, texte, rand
    s["vias"] = [{"x": f(find(v, "at")[1]), "y": f(find(v, "at")[2]), "d": f(find(v, "size")[1]),
                  "bohr": f(find(v, "drill")[1]), "netz": find(v, "net")[1]} for v in find_all(b, "via")]
    s["bahnen"] = [{"lage": find(t, "layer")[1], "w": f(find(t, "width")[1]),
                    "a": (f(find(t, "start")[1]), f(find(t, "start")[2])),
                    "e": (f(find(t, "end")[1]), f(find(t, "end")[2]))} for t in find_all(b, "segment")]
    s["boegen"] = len(find_all(b, "arc"))
    for v in s["vias"]:
        for l in ("F.Cu", "B.Cu"):
            zaehle(l)
    for t in s["bahnen"]:
        zaehle(t["lage"])
    zonen = {}
    for z in find_all(b, "zone"):
        if find(z, "keepout") is not None or find(z, "rule_area") is not None:
            continue
        for fp_ in find_all(z, "filled_polygon"):
            l = find(fp_, "layer")[1]
            pts = [(f(xy[1]), f(xy[2])) for xy in find_all(find(fp_, "pts"), "xy")]
            zonen.setdefault(l, []).append(abs(gl.flaeche(pts)))
            zaehle(l)
    s["zonen"] = zonen
    for p in pads:
        for l in p["lagen"]:
            zaehle(l)
    # Umrissrahmen aus den Endpunkten der Edge.Cuts-Elemente
    pts = []
    for n in rand:
        for k in ("start", "end", "mid", "center"):
            e = find(n, k)
            if e:
                pts.append((f(e[1]), f(e[2])))
    s["umriss"] = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
    s["umriss_arten"] = sorted(set(n[0] for n in rand))
    return s


# ---------------------------------------------------------------- Prüfungen
class Pruefung:
    def __init__(self):
        self.abw = []

    def ok(self, bedingung, text):
        if not bedingung:
            self.abw.append(text)
        return bool(bedingung)


def ja(b):
    return "ja" if b else "**nein**"


def mm(v, n=3):
    return ("%%.%df" % n) % v


def dateien_lesen(zip_pfad):
    with zipfile.ZipFile(zip_pfad) as z:
        return {i.filename: z.read(i.filename) for i in z.infolist()}


def zuordnen(dateien, pr):
    """Lage -> (Dateiname, Gerber) über die X2-Dateifunktion; Bohrart -> (Dateiname, Excellon)."""
    gerber, bohr, zeilen = {}, {}, []
    for name, daten in sorted(dateien.items()):
        text = daten.decode("ascii", "replace")
        if name.lower().endswith(".drl"):
            ex = gl.Excellon(text)
            ff = ",".join(ex.attribute.get("FileFunction", []))
            art = next((a for a, fun, _, _ in BOHR if fun == ff), None)
            bohr[art] = (name, ex)
            zeilen.append((name, len(daten), ff or "–", art or "?"))
        else:
            g = gl.Gerber(text)
            ff = ",".join(g.attribute.get("FileFunction", []))
            lage = next((l for l, fun, _, _ in LAGEN if fun == ff), None)
            gerber[lage] = (name, g)
            zeilen.append((name, len(daten), ff or "–", lage or "?"))
    return gerber, bohr, zeilen


def bohrungen_soll(s):
    soll = []
    for p in s["pads"]:
        if not p["bohr"]:
            continue
        if p["bohr"][0] != "rund":
            soll.append({"gruppe": p["ref"], "name": "%s-%s" % (p["ref"], p["nr"] or "Loch"), "x": p["x"], "y": p["y"],
                         "d": p["bohr"][1], "art": "PTH" if p["art"] == "thru_hole" else "NPTH", "oval": True})
            continue
        art = "PTH" if p["art"] == "thru_hole" else "NPTH"
        gruppe, name = p["ref"], "%s-%s" % (p["ref"], p["nr"])
        if art == "NPTH":
            if re.fullmatch(r"H\d", p["ref"]):
                gruppe, name = "H1–H4 (Befestigung M3)", p["ref"]
            elif p["ref"] == "J2":
                lage = J2_LOECHER.get((round(p["rel"][0], 3), round(p["rel"][1], 3)), "J2-?")
                gruppe, name = "Modul-H1/H2 (in J2)", lage
        soll.append({"gruppe": gruppe, "name": name, "x": p["x"], "y": p["y"], "d": p["bohr"][1], "art": art,
                     "oval": False})
    for i, v in enumerate(s["vias"]):
        soll.append({"gruppe": "Durchkontaktierungen", "name": "Via %s" % v["netz"], "x": v["x"], "y": v["y"],
                     "d": v["bohr"], "art": "PTH", "oval": False})
    return soll


def achsabstand(a, b):
    """Größere der beiden Achsabweichungen |dx|, |dy| in mm."""
    return max(abs(a["x"] - b["x"]), abs(a["y"] - b["y"]))


def bohrungen_pruefen(s, bohr, pr):
    soll = bohrungen_soll(s)
    ist = []
    for art in ("PTH", "NPTH"):
        if art not in bohr:
            continue
        name, ex = bohr[art]
        for wz, x, y in ex.bohrungen:
            ist.append({"art": art, "d": ex.werkzeuge[wz], "x": x, "y": -y, "frei": True})
    zeilen, max_abw = [], 0.0
    for b in soll:
        treffer = None
        for i in ist:
            # je Achse: Excellon rundet x und y einzeln auf 1 µm (seit V0.2; vorher Abstand, der bei 0,5 µm in x und
            # 0,1 µm in y schon 0,51 µm ergibt, Via 3V3 bei x = 117,4265)
            if i["frei"] and i["art"] == b["art"] and achsabstand(i, b) <= TOL_BOHR:
                treffer = i
                break
        if treffer:
            treffer["frei"] = False
            abw = achsabstand(treffer, b)
            max_abw = max(max_abw, abw)
            b["ist_d"], b["abw"] = treffer["d"], abw
            pr.ok(abs(treffer["d"] - b["d"]) <= TOL_MASS, "Bohrung %s: Ø %s statt %s mm" % (b["name"], treffer["d"], b["d"]))
        else:
            b["ist_d"], b["abw"] = None, None
            pr.ok(False, "Bohrung %s (%s, Ø %s) bei (%.3f | %.3f) fehlt in den Bohrdaten"
                  % (b["name"], b["art"], b["d"], b["x"], b["y"]))
    extra = [i for i in ist if i["frei"]]
    pr.ok(not extra, "%d Bohrungen in den Bohrdaten ohne Gegenstück auf der Platine" % len(extra))
    pr.ok(not any(b["oval"] for b in soll), "Langlöcher auf der Platine (Prüfung nicht vorgesehen)")
    return soll, ist, extra, max_abw


def pad_rahmen(p, zuschlag=0.0):
    w, h = p["w"] + 2 * zuschlag, p["h"] + 2 * zuschlag
    if p["form"] == "circle":
        h = w
    if round(p["winkel"]) % 180 == 90:
        w, h = h, w
    return w, h


def blitze_pruefen(s, g, lage, pr, maske=False):
    """Jedes Pad mit dieser Lage als Blitz an seiner Stelle mit seiner Größe (Maske: plus Maskenrand)."""
    blitze = [o for o in g.objekte if o["typ"] == "flash"]
    frei = [True] * len(blitze)
    soll = []
    for p in s["pads"]:
        if lage not in p["lagen"]:
            continue
        if not maske and p["art"] == "np_thru_hole" and p["bohr"] and p["w"] <= p["bohr"][1] + 1e-9:
            continue                   # KiCad zeichnet kein Kupfer, wenn das NPTH-Pad nicht größer als das Loch ist
        soll.append(("%s-%s" % (p["ref"], p["nr"] or "Loch"), p["x"], p["y"], pad_rahmen(p, p["maskenrand"] if maske else 0)))
    if not maske:
        for v in s["vias"]:
            soll.append(("Via %s" % v["netz"], v["x"], v["y"], (v["d"], v["d"])))
    fehlt, falsch = [], []
    for name, x, y, (w, h) in soll:
        k = next((i for i, o in enumerate(blitze) if frei[i] and abs(o["x"] - x) <= TOL_POS and abs(o["y"] + y) <= TOL_POS), None)
        if k is None:
            fehlt.append(name)
            continue
        frei[k] = False
        x0, y0, x1, y1 = g.flash_rahmen(blitze[k])
        if abs((x1 - x0) - w) > TOL_MASS or abs((y1 - y0) - h) > TOL_MASS:
            falsch.append("%s: %.3f × %.3f statt %.3f × %.3f" % (name, x1 - x0, y1 - y0, w, h))
    extra = sum(frei)
    pr.ok(not fehlt, "%s: Pads ohne Blitz: %s" % (lage, ", ".join(fehlt)))
    pr.ok(not falsch, "%s: Größe weicht ab: %s" % (lage, "; ".join(falsch)))
    pr.ok(extra == 0, "%s: %d Blitze ohne Pad" % (lage, extra))
    return len(soll), len(blitze), fehlt, falsch, extra


def bahnen_pruefen(s, g, lage, pr):
    def schl(a, e, w):
        p1, p2 = (round(a[0], 4), round(a[1], 4)), (round(e[0], 4), round(e[1], 4))
        return (min(p1, p2), max(p1, p2), round(w, 4))
    soll = sorted(schl(t["a"], t["e"], t["w"]) for t in s["bahnen"] if t["lage"] == lage)
    ist = []
    for o in g.objekte:
        if o["typ"] == "draw":
            sg = o["seg"]
            d = g.blenden_durchmesser(o["blende"])
            if sg[0] == "L" and d is not None:
                ist.append(schl((sg[1], -sg[2]), (sg[3], -sg[4]), d))
            else:
                ist.append(("anders", sg[0], o["blende"]))
    ist.sort(key=str)
    gleich = soll == sorted(ist)
    pr.ok(gleich, "%s: Leiterbahnen weichen ab (Soll %d, Ist %d Striche)" % (lage, len(soll), len(ist)))
    breiten = sorted(set(k[2] for k in soll))
    return len(soll), len(ist), gleich, breiten


def regionen_flaeche(g):
    summe, n = 0.0, 0
    for o in g.objekte:
        if o["typ"] == "region":
            for k in o["konturen"]:
                summe += abs(gl.flaeche(gl.kontur_punkte(k)))
                n += 1
    return summe, n


def umriss_pruefen(g):
    striche = [o["seg"] for o in g.objekte if o["typ"] == "draw"]
    pts = []
    enden = {}
    for sg in striche:
        pp = [(sg[1], sg[2]), (sg[3], sg[4])] if sg[0] == "L" else gl.bogen_punkte(sg)
        pts += pp
        for e in ((sg[1], sg[2]), (sg[3], sg[4])):
            k = (round(e[0], 4), round(e[1], 4))
            enden[k] = enden.get(k, 0) + 1
    geschlossen = bool(striche) and all(v % 2 == 0 for v in enden.values())
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    breiten = sorted(set(g.blenden_durchmesser(o["blende"]) for o in g.objekte if o["typ"] == "draw"))
    return {"striche": len(striche), "geschlossen": geschlossen, "rahmen": (x0, -y1, x1, -y0), "breiten": breiten,
            "andere": sum(1 for o in g.objekte if o["typ"] != "draw")}


def silk_breiten(g):
    erg = []
    for o in g.objekte:
        if o["typ"] == "draw":
            d = g.blenden_durchmesser(o["blende"])
            erg.append(d if d is not None else min(gl.formen_rahmen(gl.blenden_formen(g.blenden[o["blende"]], g.makros))[2:]))
    return erg


def ausserhalb(g, rahmen):
    x0, y0, x1, y1 = rahmen
    n = 0
    for o in g.objekte:
        if o["typ"] == "draw":
            d = g.blenden_durchmesser(o["blende"]) or 0
            sg = o["seg"]
            for x, y in ((sg[1], -sg[2]), (sg[3], -sg[4])):
                if x - d / 2 < x0 - 1e-6 or x + d / 2 > x1 + 1e-6 or y - d / 2 < y0 - 1e-6 or y + d / 2 > y1 + 1e-6:
                    n += 1
                    break
    return n


# ---------------------------------------------------------------- Bilder
def svg_formen(formen, fx, fy, farbe):
    teile = []
    for fo in formen:
        fa = farbe if fo[1] else "#FFFFFF"
        if fo[0] == "kreis":
            _, _, d, x, y = fo
            teile.append('<circle cx="%.4f" cy="%.4f" r="%.4f" fill="%s"/>' % (fx + x, -(fy + y), d / 2, fa))
        else:
            teile.append('<polygon points="%s" fill="%s"/>' % (" ".join("%.4f,%.4f" % (fx + x, -(fy + y)) for x, y in fo[2]), fa))
    return teile


def svg_pfad(segmente):
    t = []
    for i, sg in enumerate(segmente):
        if i == 0:
            t.append("M%.4f,%.4f" % (sg[1], -sg[2]))
        if sg[0] == "L":
            t.append("L%.4f,%.4f" % (sg[3], -sg[4]))
        else:
            for x, y in gl.bogen_punkte(sg)[1:]:
                t.append("L%.4f,%.4f" % (x, -y))
    return " ".join(t)


def svg_lage(g, farbe, rahmen, titel, umriss=None, bohr=None):
    x0, y0, x1, y1 = rahmen          # Platinenkoordinaten (y nach unten) = SVG-Koordinaten
    rd, oben = 4.0, 13.0
    breite = max((x1 - x0) + 2 * rd, 120.0)   # Platz für die Überschrift
    vb = (x0 - rd, y0 - oben, breite, (y1 - y0) + rd + oben)
    t = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.3fmm" height="%.3fmm" viewBox="%.4f %.4f %.4f %.4f">'
         % ((vb[2], vb[3]) + vb), '<rect x="%.4f" y="%.4f" width="%.4f" height="%.4f" fill="#FFFFFF"/>' % vb]
    for i, (zeile, gr, fa) in enumerate(((titel[0], 2.4, "#000"), (titel[1], 1.6, "#444"), (titel[2], 1.6, "#444"))):
        t.append('<text x="%.3f" y="%.3f" font-family="Helvetica,Arial,sans-serif" font-size="%.1f" fill="%s">%s</text>'
                 % (x0 - rd + 1, y0 - oben + 3.4 + 3.0 * i, gr, fa, zeile))
    if g is not None:
        for o in g.objekte:
            fa = farbe if o["pol"] == "D" else "#FFFFFF"
            if o["typ"] == "flash":
                t += svg_formen(gl.blenden_formen(g.blenden[o["blende"]], g.makros), o["x"], o["y"], fa)
            elif o["typ"] == "draw":
                d = g.blenden_durchmesser(o["blende"]) or 0.1
                t.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.4f" stroke-linecap="round" '
                         'stroke-linejoin="round"/>' % (svg_pfad([o["seg"]]), fa, d))
            else:
                t.append('<path d="%s" fill="%s" fill-rule="nonzero"/>' % (" ".join(svg_pfad(k) + " Z" for k in o["konturen"]), fa))
    if bohr is not None:
        for art, ex in bohr:
            for wz, x, y in ex.bohrungen:
                d = ex.werkzeuge[wz]
                if art == "PTH":
                    t.append('<circle cx="%.4f" cy="%.4f" r="%.4f" fill="#000"/>' % (x, -y, d / 2))
                else:
                    t.append('<circle cx="%.4f" cy="%.4f" r="%.4f" fill="none" stroke="#000" stroke-width="0.15"/>'
                             % (x, -y, d / 2 - 0.075))
                    t.append('<path d="M%.4f,%.4f L%.4f,%.4f M%.4f,%.4f L%.4f,%.4f" stroke="#000" stroke-width="0.1"/>'
                             % (x - d / 2, -y, x + d / 2, -y, x, -y - d / 2, x, -y + d / 2))
    if umriss is not None:
        for o in umriss.objekte:
            if o["typ"] == "draw":
                t.append('<path d="%s" fill="none" stroke="#9A9A9A" stroke-width="0.1"/>' % svg_pfad([o["seg"]]))
    t.append("</svg>")
    return "\n".join(t)


def bilder(gerber, bohr, rahmen):
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        return None, "rsvg-convert fehlt (brew install librsvg)"
    os.makedirs(BILDER, exist_ok=True)
    for alt in os.listdir(BILDER):
        os.remove(os.path.join(BILDER, alt))
    umriss = gerber.get("Edge.Cuts", (None, None))[1]
    seiten, liste = [], []
    tmp = tempfile.mkdtemp(prefix="fertigung_bilder_")
    try:
        for i, (lage, fun, end, besch) in enumerate(LAGEN):
            if lage not in gerber:
                continue
            name, g = gerber[lage]
            hinweis = "Ansicht von oben, Maßstab 1:1, grau: Umriss aus %s" % gerber["Edge.Cuts"][0]
            if "Mask" in lage:
                hinweis = "schwarz = Öffnung der Maske; " + hinweis
            if lage.startswith("B."):
                hinweis = "von oben durch die Platine gesehen, nicht gespiegelt; " + hinweis
            if not g.objekte:
                hinweis = "LEER: keine Zeichenbefehle in der Datei; " + hinweis
            svg = svg_lage(g, FARBE[lage], rahmen, ("%s – %s" % (lage, besch), "zurückgelesen aus %s" % name, hinweis),
                           umriss)
            seiten.append((lage, svg))
        bohrliste = [(a, bohr[a][1]) for a in ("PTH", "NPTH") if a in bohr]
        seiten.append(("Bohrungen", svg_lage(None, None, rahmen, (
            "Bohrungen", "zurückgelesen aus %s" % ", ".join(bohr[a][0] for a in ("PTH", "NPTH") if a in bohr),
            "gefüllt = durchkontaktiert (PTH), Kreis mit Kreuz = nicht durchkontaktiert (NPTH); Maßstab 1:1"),
            umriss, bohrliste)))
        svgs = []
        for i, (lage, svg) in enumerate(seiten):
            p = os.path.join(tmp, "%02d_%s.svg" % (i + 1, lage.replace(".", "_")))
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(svg)
            svgs.append(p)
            png = os.path.join(BILDER, "%02d_%s.png" % (i + 1, lage.replace(".", "_")))
            subprocess.run([rsvg, "-z", "4", "-f", "png", "-o", png, p], check=True)
            liste.append((lage, os.path.relpath(png, R)))
        subprocess.run([rsvg, "-f", "pdf", "-o", PDF] + svgs, check=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return liste, None


# ---------------------------------------------------------------- Hauptteil
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True)
    ap.add_argument("--flaechen")
    ap.add_argument("--drc")
    a = ap.parse_args()
    for p in (a.zip, PCB, PLATZIERUNG):
        if not os.path.exists(p):
            print("FEHLER: Eingabe fehlt:", p)
            return 3
    pr = Pruefung()
    s = platine_lesen()
    dateien = dateien_lesen(a.zip)
    zip_sha = hashlib.sha256(open(a.zip, "rb").read()).hexdigest()
    sha_datei = a.zip + ".sha256"
    sha_ok = os.path.exists(sha_datei) and open(sha_datei).read().split()[0] == zip_sha
    pr.ok(sha_ok, "SHA-256 der ZIP-Datei stimmt nicht mit %s überein" % os.path.basename(sha_datei))
    try:
        gerber, bohr, dateizeilen = zuordnen(dateien, pr)
    except gl.GerberFehler as e:
        print("FEHLER beim Lesen:", e)
        return 1

    # 1. Dateiliste
    namen_ascii = all(re.fullmatch(r"[A-Za-z0-9_.\-]+", n) for n in dateien)
    pr.ok(namen_ascii, "Dateinamen nicht nur ASCII-Buchstaben, Ziffern, _ . -")
    pr.ok(len(dateien) == len(LAGEN) + len(BOHR), "ZIP enthält %d Dateien, erwartet %d" % (len(dateien), len(LAGEN) + len(BOHR)))
    lagen_zeilen = []
    for lage, fun, end, besch in LAGEN:
        da = lage in gerber
        pr.ok(da, "Gerber für %s fehlt" % lage)
        definiert = lage in s["lagen"]
        pr.ok(definiert, "Lage %s auf der Platine nicht definiert" % lage)
        if not da:
            lagen_zeilen.append((lage, besch, "–", "–", "–", s["elemente"].get(lage, 0), 0, "**fehlt**"))
            continue
        name, g = gerber[lage]
        pr.ok(name.lower().endswith(end), "%s: Endung %s erwartet" % (name, end))
        n_fl = sum(o["typ"] == "flash" for o in g.objekte)
        n_dr = sum(o["typ"] == "draw" for o in g.objekte)
        n_re = sum(o["typ"] == "region" for o in g.objekte)
        soll_n = s["elemente"].get(lage, 0)
        nicht_leer = (n_fl + n_dr + n_re) > 0
        soll_inhalt = soll_n > 0
        pr.ok(nicht_leer == soll_inhalt, "%s (%s): %s, die Platine hat %d Elemente auf %s (Soll: %s)"
              % (lage, name, "Zeichenbefehle vorhanden" if nicht_leer else "leer, keine Zeichenbefehle", soll_n, lage,
                 "Inhalt" if soll_inhalt else "leer"))
        lagen_zeilen.append((lage, besch, name, len(dateien[name]), "%d / %d / %d" % (n_fl, n_dr, n_re), soll_n,
                             n_fl + n_dr + n_re, "Inhalt" if soll_inhalt else "leer",
                             "Inhalt" if nicht_leer else "leer", ja(nicht_leer == soll_inhalt)))
    bohr_zeilen = []
    for art, fun, end, besch in BOHR:
        da = art in bohr
        pr.ok(da, "Bohrdatei %s fehlt" % art)
        if da:
            name, ex = bohr[art]
            pr.ok(name.endswith(end), "%s: Name endet nicht auf %s" % (name, end))
            pr.ok(len(ex.bohrungen) > 0, "%s ist leer" % name)
            bohr_zeilen.append((art, besch, name, len(dateien[name]), len(ex.werkzeuge), len(ex.bohrungen)))
    pr.ok(len(gerber.get("F.Cu", ("", None))) and len(s["kupferlagen"]) == 2,
          "Platine hat %d Kupferlagen, erwartet 2" % len(s["kupferlagen"]))

    # Formatkopf
    fmt_zeilen = []
    for lage, (name, g) in sorted(gerber.items(), key=lambda kv: [l for l, *_ in LAGEN].index(kv[0])):
        pr.ok(g.format == (4, 6) and g.einheit == "MM", "%s: Format %s %s statt 4.6 mm" % (name, g.format, g.einheit))
        pr.ok(not g.unbekannt, "%s: unbekannte Befehle %s" % (name, g.unbekannt[:3]))
        fmt_zeilen.append((name, "%d.%d" % g.format, g.einheit, ",".join(g.attribute.get("FilePolarity", ["–"])),
                           g.netzattribute, g.lpc))

    # 2. Umriss
    bericht_mass = None
    with open(PLATZIERUNG, encoding="utf-8") as fh:
        m = re.search(r"Rechteck ([\d.]+) mm × ([\d.]+) mm", fh.read())
        if m:
            bericht_mass = (float(m.group(1)), float(m.group(2)))
    pr.ok(bericht_mass is not None, "Platinengröße in PLATZIERUNG.md nicht gefunden")
    um = umriss_pruefen(gerber["Edge.Cuts"][1]) if "Edge.Cuts" in gerber else None
    sx0, sy0, sx1, sy1 = s["umriss"]
    if um:
        ix0, iy0, ix1, iy1 = um["rahmen"]
        pr.ok(um["geschlossen"], "Umriss in Edge.Cuts nicht geschlossen")
        pr.ok(um["andere"] == 0, "Edge.Cuts enthält Blitze oder Flächen")
        pr.ok(max(abs(ix0 - sx0), abs(iy0 - sy0), abs(ix1 - sx1), abs(iy1 - sy1)) <= TOL_POS,
              "Umriss Gerber (%.4f, %.4f)–(%.4f, %.4f) ≠ Platine (%.4f, %.4f)–(%.4f, %.4f)"
              % (ix0, iy0, ix1, iy1, sx0, sy0, sx1, sy1))
        if bericht_mass:
            pr.ok(abs((ix1 - ix0) - bericht_mass[0]) <= 0.005 and abs((iy1 - iy0) - bericht_mass[1]) <= 0.005,
                  "Umrissmaß %.3f × %.3f mm ≠ Bericht %.2f × %.2f mm" % ((ix1 - ix0, iy1 - iy0) + bericht_mass))
    rahmen = s["umriss"]

    # 3. Bohrungen
    soll_b, ist_b, extra_b, max_abw_b = bohrungen_pruefen(s, bohr, pr)
    for art in ("PTH", "NPTH"):
        if art in bohr:
            ex = bohr[art][1]
            pr.ok(ex.einheit == "METRIC", "%s: Einheit %s statt METRIC" % (bohr[art][0], ex.einheit))
            pr.ok(ex.dezimal and ex.format_zeile and "decimal" in ex.format_zeile,
                  "%s: kein Dezimalformat" % bohr[art][0])
            pr.ok(ex.format_zeile and "absolute" in ex.format_zeile, "%s: nicht absolut" % bohr[art][0])

    # 4. Kupfer, Maske, Bestückungsdruck
    kupfer = {}
    for lage in ("F.Cu", "B.Cu"):
        if lage in gerber:
            g = gerber[lage][1]
            kupfer[lage] = {"blitze": blitze_pruefen(s, g, lage, pr), "bahnen": bahnen_pruefen(s, g, lage, pr),
                            "flaeche": regionen_flaeche(g), "soll_flaeche": (sum(s["zonen"].get(lage, [])),
                                                                              len(s["zonen"].get(lage, [])))}
            fi, ni = kupfer[lage]["flaeche"]
            fs, ns = kupfer[lage]["soll_flaeche"]
            pr.ok(ni == ns and abs(fi - fs) <= 0.01, "%s: Kupferfläche %d Polygone %.3f mm², Platine %d Polygone %.3f mm²"
                  % (lage, ni, fi, ns, fs))
            pr.ok(g.netzattribute > 0, "%s: keine Netzattribute (TO.N)" % lage)
            pr.ok(g.lpc == 0, "%s: gelöschte Polarität (LPC) verwendet, Bohrmarken?" % lage)
    maske = {}
    for lage, seite in (("F.Mask", "front"), ("B.Mask", "back")):
        if lage in gerber:
            g = gerber[lage][1]
            maske[lage] = blitze_pruefen(s, g, lage, pr, maske=True)
            via_offen = [v for v in s["vias"] for o in g.objekte if o["typ"] == "flash"
                         and abs(o["x"] - v["x"]) <= TOL_POS and abs(o["y"] + v["y"]) <= TOL_POS]
            pr.ok(s["tenting"][seite] and not via_offen, "%s: Durchkontaktierung nicht abgedeckt" % lage)
    silk = {}
    for lage in ("F.SilkS", "B.SilkS"):
        if lage in gerber:
            g = gerber[lage][1]
            br = silk_breiten(g)
            silk[lage] = (min(br) if br else None, len(br), ausserhalb(g, rahmen),
                          sum(o["typ"] != "draw" for o in g.objekte))
            if br:
                pr.ok(min(br) >= SILK_MIN - 1e-9, "%s: Strichbreite %.3f mm < %.2f mm" % (lage, min(br), SILK_MIN))
    jlc_platine = [t for t, l in s["texte"] if "JLC" in str(t).upper()]
    jlc_dateien = [n for n, d in dateien.items() if b"JLC" in d.upper()]
    pr.ok(not jlc_platine and not jlc_dateien, "Platzhalter JLC gefunden: %s %s" % (jlc_platine, jlc_dateien))

    # Flächen neu gefüllt, DRC der Kopie
    fl = json.load(open(a.flaechen, encoding="utf-8")) if a.flaechen and os.path.exists(a.flaechen) else None
    pr.ok(fl is not None and fl["gleich"], "Flächen nach dem Neufüllen nicht gleich oder nicht geprüft")
    drc = None
    if a.drc and os.path.exists(a.drc):
        d = json.load(open(a.drc, encoding="utf-8"))
        drc = (len(d.get("violations", [])), len(d.get("unconnected_items", [])), len(d.get("schematic_parity", [])),
               len(d.get("ignored_checks", [])))
    pr.ok(drc == (0, 0, 0, 0), "DRC der neu gefüllten Kopie: %s" % (drc,))

    # 6. Bilder
    bildliste, bild_fehler = bilder(gerber, bohr, rahmen)

    # ------------------------------------------------------------ Bericht
    ergebnis = "BESTANDEN" if not pr.abw else "NICHT BESTANDEN"
    L = []
    w = L.append
    w("# Fertigungsdaten Knotenplatine CAN-Lernprüfstand (Stufe 5)")
    w("")
    w("Erzeugt von `knoten/scripts/check_fertigung.py` (aufgerufen von `export_fertigung.sh`). Die Fertigungsdaten "
      "werden aus der ZIP-Datei zurückgelesen und gegen die Platinendatei `knoten/CAN_Lernpruefstand.kicad_pcb` "
      "geprüft. Sollwerte kommen aus der Platinendatei (gelesen mit `sexpr.py`), nicht aus dem Exportskript. "
      "Koordinaten in Platinenkoordinaten (mm, y nach unten); Gerber und Excellon führen y mit umgekehrtem Vorzeichen.")
    w("")
    w("**Ergebnis: %s** – %d Abweichungen." % (ergebnis, len(pr.abw)))
    w("")
    if pr.abw:
        for x in pr.abw:
            w("- Abweichung: %s" % x)
        w("")
    w("**Keine Fertigungsfreigabe.** Offen sind die Passprobe der fertigen Platine im Maßstab 1:1 und die Punkte unter "
      "„Am realen Bauteil zu prüfen“ (siehe `reports/ABNAHME.md`). Die Passprobe lässt sich aus den Dateien nicht ersetzen.")
    w("")
    w("## Ablage")
    w("")
    w("| | |")
    w("|---|---|")
    w("| ZIP | `%s` (%d Bytes) |" % (os.path.relpath(a.zip, WURZEL), os.path.getsize(a.zip)))
    w("| SHA-256 | `%s` (stimmt mit `%s`: %s) |" % (zip_sha, os.path.basename(sha_datei), ja(sha_ok)))
    w("| Platine | %s, Rev. %s, Datum %s; Dicke in der Platinendatei %.2f mm; %d Kupferlagen (%s) |"
      % (s["titel"]["title"] or "CAN_Lernpruefstand", s["titel"]["rev"], s["titel"]["date"], s["dicke"],
         len(s["kupferlagen"]), ", ".join(s["kupferlagen"])))
    if um:
        w("| Umrissmaß (aus Edge.Cuts zurückgelesen) | %.2f mm × %.2f mm |" % (um["rahmen"][2] - um["rahmen"][0],
                                                                            um["rahmen"][3] - um["rahmen"][1]))
    w("")
    w("Gerber und Bohrdateien tragen das Erstellungsdatum (`TF.CreationDate`, Kommentarzeile). Ein neuer Export ergibt "
      "deshalb eine andere SHA-256 der ZIP-Datei; die ZIP-Einträge selbst haben feste Zeitstempel.")
    w("")

    # Exporteinstellungen Soll-Ist
    gx = gerber.get("F.Cu", (None, None))[1]
    alle_x2 = all("FileFunction" in g.attribute for _, g in gerber.values())
    w("## Exporteinstellungen gegen die JLCPCB-Anleitung")
    w("")
    w("Soll: „How to Generate Gerber and Drill Files From KiCad 9“, JLCPCB, Stand 10.11.2026 (Nr. 30). Für KiCad 10 "
      "gibt es von JLCPCB keine eigene Anleitung (Abruf 14.11.2026). Ist: aus den zurückgelesenen Dateien, wo es sich "
      "dort zeigt; sonst die Einstellung im Skript.")
    w("")
    w("| Punkt | JLCPCB (Nr. 30) | Ist | Einstellung in `export_fertigung.sh` | stimmt |")
    w("|---|---|---|---|---|")
    zeilen = [
        ("Gerber-Format", "RS-274X mit Protel-Endungen",
         "RS-274X (Blendendefinitionen %%AD im Kopf), Endungen %s" % ", ".join(n.rsplit(".", 1)[1] for n, _ in gerber.values()),
         "Standard von kicad-cli (ohne `--no-protel-ext`)", all(gerber[l][0].lower().endswith(e) for l, _, e, _ in LAGEN if l in gerber)),
        ("Koordinatenformat", "4.6, mm", "%s, %s in allen Gerber-Dateien" % ("4.6" if all(g.format == (4, 6) for _, g in gerber.values()) else "abweichend",
                                                                            "mm" if all(g.einheit == "MM" for _, g in gerber.values()) else "abweichend"),
         "`--precision 6`", all(g.format == (4, 6) and g.einheit == "MM" for _, g in gerber.values())),
        ("Lagen (2 Lagen)", "F.Cu, B.Cu, F.Mask, B.Mask, F.Silkscreen, B.Silkscreen, Edge.Cuts",
         ", ".join(l for l, *_ in LAGEN if l in gerber), "`--layers %s`" % ",".join(
             {"F.SilkS": "F.Silkscreen", "B.SilkS": "B.Silkscreen"}.get(l, l) for l, *_ in LAGEN),
         all(l in gerber for l, *_ in LAGEN)),
        ("Lotpaste F.Paste/B.Paste", "nur für Schablone oder Bestückung", "nicht exportiert; Pads mit Pastenlage auf der "
         "Platine: %d" % sum(1 for p in s["pads"] if p["lagen"] & {"F.Paste", "B.Paste"}),
         "nicht in `--layers`", not any(p["lagen"] & {"F.Paste", "B.Paste"} for p in s["pads"])),
        ("Flächen vor dem Plotten prüfen", "Check zone fills before plotting",
         "neu gefüllt: %s; Füllung gleich der Platinendatei: %s" % ("ja" if fl else "nein", ja(fl and fl["gleich"])),
         "`fertigung_flaechen.py` (ZONE_FILLER an der Kopie) und `--check-zones`", bool(fl and fl["gleich"])),
        ("Bohrmarken", "None", "keine: Kupfer ohne gelöschte Polarität (LPC), Pads als volle Blitze",
         "kicad-cli zeichnet keine Bohrmarken in Gerber", all(g.lpc == 0 for _, g in gerber.values())),
        ("Maßstab", "1:1", "Umriss %.2f × %.2f mm = Platine" % ((um["rahmen"][2] - um["rahmen"][0], um["rahmen"][3] - um["rahmen"][1]) if um else (0, 0)),
         "kicad-cli: immer 1:1", bool(um)),
        ("Zeichenmodus", "Filled", "Pads als Blitze mit voller Form, Fläche als Regionen", "kicad-cli: immer gefüllt",
         bool(kupfer)),
        ("Extended X2", "angehakt", "X2-Attribut `%%TF.FileFunction` in %d von %d Gerber-Dateien" % (
            sum("FileFunction" in g.attribute for _, g in gerber.values()), len(gerber)), "Standard (ohne `--no-x2`)", alle_x2),
        ("Netzattribute", "angehakt", "`%%TO.N` in F.Cu: %d, B.Cu: %d" % (
            gerber["F.Cu"][1].netzattribute if "F.Cu" in gerber else 0, gerber["B.Cu"][1].netzattribute if "B.Cu" in gerber else 0),
         "Standard (ohne `--no-netlist`)", gx is not None and gx.netzattribute > 0),
        ("Bohrdatenformat", "Excellon", "Excellon (M48-Kopf, %s)" % ", ".join(n for n, _ in bohr.values()),
         "`--format excellon`", len(bohr) == 2),
        ("Langlöcher", "alternate drill mode for oval holes", "keine Langlöcher auf der Platine (Soll aus der Platine: %d)"
         % sum(b["oval"] for b in soll_b), "`--excellon-oval-format alternate`", not any(b["oval"] for b in soll_b)),
        ("Ursprung", "Absolute", "Bohrkoordinaten = Platinenkoordinaten, größte Abweichung %.4f mm" % max_abw_b,
         "`--drill-origin absolute`", max_abw_b <= TOL_BOHR and all("absolute" in (ex.format_zeile or "") for _, ex in bohr.values())),
        ("Einheit", "Millimeter", ", ".join("%s: %s" % (n, ex.einheit) for n, ex in bohr.values()), "`--excellon-units mm`",
         all(ex.einheit == "METRIC" for _, ex in bohr.values())),
        ("Nullen", "Decimal format", ", ".join("%s: %s" % (n, "dezimal" if ex.dezimal and "decimal" in (ex.format_zeile or "") else "abweichend")
                                              for n, ex in bohr.values()), "`--excellon-zeros-format decimal`",
         all(ex.dezimal for _, ex in bohr.values())),
        ("PTH und NPTH", "getrennte Dateien", "%s" % ", ".join("%s (%s)" % (n, ",".join(ex.attribute.get("FileFunction", [])))
                                                          for n, ex in bohr.values()), "`--excellon-separate-th`", len(bohr) == 2),
        ("Ablage", "Gerber und Bohrdaten im selben Ordner, eine .zip", "eine ZIP mit %d Dateien" % len(dateien),
         "ZIP aus einem Ordner", len(dateien) == 9),
        ("Dateinamen", "englisch, ohne Sonderzeichen", "nur A–Z, a–z, 0–9, _ . -: %s" % ja(namen_ascii), "Projektname ohne Umlaut", namen_ascii),
        ("Umriss", "Edge.Cuts als eine geschlossene Kontur", "geschlossen: %s, %d Striche" % (ja(um and um["geschlossen"]), um["striche"] if um else 0),
         "–", bool(um and um["geschlossen"])),
        ("DRC vor dem Export", "Errors 0, Warnings 0", "DRC der neu gefüllten Kopie (`--schematic-parity --severity-all`): "
         "%s Verstöße, %s unverbunden, %s Abweichungen Schaltplan, %s ausgeblendet" % (drc if drc else ("–",) * 4),
         "`kicad-cli pcb drc` vor dem Export", drc == (0, 0, 0, 0)),
    ]
    for p, soll, ist, einst, ok in zeilen:
        w("| %s | %s | %s | %s | %s |" % (p, soll, ist, einst, ja(ok)))
    w("")
    w("Nicht aus der Anleitung, sondern aus den Festlegungen: kein Platzhalter „JLCJLCJLCJLC“ (Texte auf der Platine mit "
      "„JLC“: %d, Dateien mit „JLC“: %d); Gerber-Jobdatei (`.gbrjob`) nicht in der ZIP, JLCPCB verlangt sie nicht."
      % (len(jlc_platine), len(jlc_dateien)))
    w("")

    w("## Dateiliste")
    w("")
    w("Soll: sieben Gerber-Lagen nach Auftrag (B.2) und JLCPCB-Anleitung, je Lage die X2-Dateifunktion und die "
      "Protel-Endung; zwei Bohrdateien. Soll-Elemente je Lage: Zahl der Elemente auf dieser Lage in der Platinendatei "
      "(Grafik, Texte, Bauteilgrafik, Pads, Leiterbahnen, Durchkontaktierungen, Flächen). Daraus folgt das Soll für "
      "den Inhalt: Elemente vorhanden → Datei mit Zeichenbefehlen; keine Elemente → Datei vorhanden und leer.")
    w("")
    w("| Lage | Inhalt | Datei | Bytes | Blitze / Striche / Regionen | Elemente Platine | Objekte Gerber | Soll | Ist | stimmt |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for z in lagen_zeilen:
        w("| %s | %s | `%s` | %s | %s | %d | %s | %s | %s | %s |" % z)
    w("")
    w("Die Zahlen „Elemente Platine“ und „Objekte Gerber“ zählen Verschiedenes: Ein Text ist auf der Platine ein "
      "Element und im Gerber viele Striche; NPTH-Pads zählen auf der Platine bei den Kupferlagen mit, erzeugen dort "
      "aber kein Kupfer. Geprüft wird hier nur: Lage hat Inhalt genau dann, wenn die Platine dort Elemente hat. Den "
      "Inhalt selbst prüfen die Abschnitte Umriss, Bohrungen und Kupfer.")
    w("")
    w("| Bohrdatei | Inhalt | Datei | Bytes | Werkzeuge | Bohrungen |")
    w("|---|---|---|---|---|---|")
    for z in bohr_zeilen:
        w("| %s | %s | `%s` | %d | %d | %d |" % z)
    w("")
    w("| Datei | Format | Einheit | Polarität | Netzattribute `TO.N` | `LPC` |")
    w("|---|---|---|---|---|---|")
    for z in fmt_zeilen:
        w("| `%s` | %s | %s | %s | %d | %d |" % z)
    w("")
    if "B.SilkS" in gerber and not any(True for _ in gerber["B.SilkS"][1].objekte):
        w("**B.SilkS ist leer, Soll leer.** Die Platine hat auf B.SilkS keine Elemente (%d); der gesamte "
          "Bestückungsdruck liegt auf der Oberseite. Die Datei ist vorhanden und gültig (Kopf, Blendenliste leer, "
          "`M02`) und bleibt in der ZIP-Datei. Entscheidung des Nutzers vom 14.11.2026: B.Silkscreen bleibt leer, die "
          "freigegebene Platine wird nicht geändert." % s["elemente"].get("B.SilkS", 0))
        w("")

    w("## Umriss")
    w("")
    if um:
        w("| | x min | y min | x max | y max | Breite | Höhe |")
        w("|---|---|---|---|---|---|---|")
        w("| Edge.Cuts aus `%s` | %.4f | %.4f | %.4f | %.4f | %.4f | %.4f |" % ((gerber["Edge.Cuts"][0],) + um["rahmen"] + (
            um["rahmen"][2] - um["rahmen"][0], um["rahmen"][3] - um["rahmen"][1])))
        w("| Edge.Cuts der Platine (Endpunkte, %s) | %.4f | %.4f | %.4f | %.4f | %.4f | %.4f |" % (
            ", ".join(s["umriss_arten"]), sx0, sy0, sx1, sy1, sx1 - sx0, sy1 - sy0))
        if bericht_mass:
            w("| `reports/PLATZIERUNG.md` (Platinengröße) | | | | | %.2f | %.2f |" % bericht_mass)
        w("")
        w("Umriss geschlossen: %s (%d Striche, Strichbreite %s mm; jeder Endpunkt gehört zu zwei Strichen). Maße auf "
          "der Mittellinie der Umrisslinie." % (ja(um["geschlossen"]), um["striche"], ", ".join(mm(b) for b in um["breiten"])))
        w("")

    w("## Bohrungen")
    w("")
    w("Soll: jede Bohrung der Platinendatei (Pads mit `drill`, Durchkontaktierungen). Ist: Excellon-Dateien. Lage "
      "je Achse auf 0,0005 mm genau (halbe Auflösung: KiCad schreibt Excellon in mm mit drei Nachkommastellen; "
      "„größte Abweichung“ = größere Achsabweichung), Durchmesser auf "
      "%.4f mm. Pads mit `thru_hole` gehören in die PTH-Datei, `np_thru_hole` in die NPTH-Datei." % TOL_MASS)
    w("")
    reihe = ["J1", "J2", "Modul-H1/H2 (in J2)", "J3", "J4", "J5", "J6", "D1", "JP2", "JP3", "JP4", "TP1", "LED1",
             "R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "S1",
             "H1–H4 (Befestigung M3)", "Durchkontaktierungen"]
    gruppen = sorted(set(b["gruppe"] for b in soll_b), key=lambda g_: (reihe.index(g_) if g_ in reihe else 99, g_))
    w("| Gruppe | Datei | Zahl Soll | Zahl Ist | Ø Soll | Ø Ist | Lage gleich | größte Abweichung |")
    w("|---|---|---|---|---|---|---|---|")
    for gname in gruppen:
        bb = [b for b in soll_b if b["gruppe"] == gname]
        ist_n = sum(1 for b in bb if b["ist_d"] is not None)
        dsoll = ", ".join(mm(d, 2) for d in sorted(set(b["d"] for b in bb)))
        dist = ", ".join(mm(d, 2) for d in sorted(set(b["ist_d"] for b in bb if b["ist_d"] is not None))) or "–"
        abw = max((b["abw"] for b in bb if b["abw"] is not None), default=None)
        w("| %s | %s | %d | %d | %s | %s | %s | %s |" % (gname, "/".join(sorted(set(b["art"] for b in bb))), len(bb), ist_n,
                                                     dsoll, dist, ja(ist_n == len(bb)), "%.4f mm" % abw if abw is not None else "–"))
    w("| **Summe** | | %d | %d | | | | |" % (len(soll_b), sum(1 for b in soll_b if b["ist_d"] is not None)))
    w("")
    w("Bohrungen in den Bohrdaten ohne Gegenstück auf der Platine: %d." % len(extra_b))
    w("")
    w("| Werkzeug | Datei | Ø | Bohrungen |")
    w("|---|---|---|---|")
    for art in ("PTH", "NPTH"):
        if art in bohr:
            name, ex = bohr[art]
            for wz, d in sorted(ex.werkzeuge.items()):
                w("| T%d | `%s` | %s mm | %d |" % (wz, name, mm(d), sum(1 for b in ex.bohrungen if b[0] == wz)))
    w("")
    w("Die einzelnen Bohrungen mit Lage (Platinenkoordinaten):")
    w("")
    w("| Bohrung | Gruppe | Datei | x | y | Ø Soll | Ø Ist | gefunden |")
    w("|---|---|---|---|---|---|---|---|")
    for b in soll_b:
        w("| %s | %s | %s | %.3f | %.3f | %s | %s | %s |" % (b["name"], b["gruppe"], b["art"], b["x"], b["y"], mm(b["d"], 2),
                                                          mm(b["ist_d"], 2) if b["ist_d"] is not None else "–",
                                                          ja(b["ist_d"] is not None)))
    w("")

    w("## Kupfer, Lötstoppmaske, Bestückungsdruck")
    w("")
    w("| Lage | Pads/Durchkontaktierungen Soll | Blitze Ist | ohne Blitz | Größe falsch | Blitze ohne Pad |")
    w("|---|---|---|---|---|---|")
    for lage in ("F.Cu", "B.Cu"):
        if lage in kupfer:
            ns, ni, fe, fa, ex = kupfer[lage]["blitze"]
            w("| %s | %d | %d | %d | %d | %d |" % (lage, ns, ni, len(fe), len(fa), ex))
    for lage in ("F.Mask", "B.Mask"):
        if lage in maske:
            ns, ni, fe, fa, ex = maske[lage]
            w("| %s (Öffnungen, Maskenrand %s mm) | %d | %d | %d | %d | %d |" % (lage, mm(s["maskenrand"], 2), ns, ni, len(fe), len(fa), ex))
    w("")
    w("Kupfer-Soll: Pads mit Kupferlage und Durchkontaktierungen; NPTH-Pads, die nicht größer als ihr Loch sind, "
      "zeichnet KiCad nicht ins Kupfer (H1–H4, Modul-H1/H2). Masken-Soll: jedes Pad mit Maskenlage, Größe = Pad + "
      "2 × Maskenrand; Durchkontaktierungen abgedeckt (Platine: `tenting` oben %s, unten %s), Öffnungen an "
      "Durchkontaktierungen: keine erlaubt." % ({True: "ja", False: "nein"}[s["tenting"]["front"]],
                                                {True: "ja", False: "nein"}[s["tenting"]["back"]]))
    w("")
    w("| Lage | Leiterbahnen Soll | Striche Ist | Endpunkte und Breite gleich | Breiten | Fläche Soll | Fläche Ist |")
    w("|---|---|---|---|---|---|---|")
    for lage in ("F.Cu", "B.Cu"):
        if lage in kupfer:
            ns, ni, gleich, br = kupfer[lage]["bahnen"]
            fs, nfs = kupfer[lage]["soll_flaeche"]
            fi, nfi = kupfer[lage]["flaeche"]
            w("| %s | %d | %d | %s | %s mm | %d Polygone, %.3f mm² | %d Regionen, %.3f mm² |" % (
                lage, ns, ni, ja(gleich), ", ".join(mm(b, 2) for b in br), nfs, fs, nfi, fi))
    w("")
    w("Bögen auf der Platine (Leiterbahnen): %d." % s["boegen"])
    w("")
    w("| Lage | kleinste Strichbreite | Striche | Striche über den Umriss hinaus | Blitze/Regionen | Soll |")
    w("|---|---|---|---|---|---|")
    for lage in ("F.SilkS", "B.SilkS"):
        if lage in silk:
            mi, n, au, an = silk[lage]
            w("| %s | %s | %d | %d | %d | ≥ %.2f mm (Festlegung) |" % (lage, mm(mi) + " mm" if mi is not None else "– (leer)", n, au, an, SILK_MIN))
    w("")
    w("Die Schrifthöhe (≥ 1,0 mm) und den Abstand Bestückungsdruck–Pad (≥ 0,15 mm) prüfen `check_platzierung.py` und "
      "`check_routing.py` an der Platine (`reports/PLATZIERUNG.md`, `reports/ROUTING.md`); aus den Strichen der Gerber-"
      "Datei lässt sich die Schrifthöhe nicht eindeutig zurückgewinnen.")
    w("")

    w("## Flächen neu gefüllt")
    w("")
    if fl:
        w("| Fläche | Lage | Polygone vorher | nachher | Punkte vorher | nachher | mm² vorher | nachher | Punkt für "
          "Punkt gleich | Zwischenpunkte auf Geraden vorher / nachher | gleich |")
        w("|---|---|---|---|---|---|---|---|---|---|---|")
        for z in fl["flaechen"]:
            w("| %s | %s | %d | %d | %d | %d | %.3f | %.3f | %s | %s / %s | %s |" % (
                z["flaeche"], z["lage"], z["polygone_vorher"], z["polygone_nachher"], z["punkte_vorher"],
                z["punkte_nachher"], z["mm2_vorher"], z["mm2_nachher"], ja(z.get("gleich_exakt", z["gleich"])),
                z.get("zwischenpunkte_vorher", "–"), z.get("zwischenpunkte_nachher", "–"), ja(z["gleich"])))
        w("")
        w("`fertigung_flaechen.py` füllt die Flächen einer Kopie mit `pcbnew.ZONE_FILLER` neu; verglichen werden die "
          "`filled_polygon`-Einträge der Platinendatei und der Kopie, zuerst Punkt für Punkt, sonst nach dem Entfernen von "
          "Zwischenpunkten, die im Raster 1 nm genau auf der Strecke zwischen ihren Nachbarn liegen (sie ändern die "
          "Fläche nicht). Aus der Kopie wird exportiert, zusätzlich mit `--check-zones`. Die Platinendatei im Projekt "
          "bleibt unverändert.")
        w("")

    w("## Lagenbilder aus den zurückgelesenen Daten")
    w("")
    w("Werkzeuge zum Zurücklesen von Gerber: `gerbv`, `pygerber` und `gerbonara` sind nicht installiert. GerbView "
      "(`/Applications/KiCad/GerbView.app`, KiCad 10.0.8) ist vorhanden, hat aber keine Kommandozeile und keine "
      "Python-Schnittstelle für einen Bildexport. Die Bilder unten zeichnet deshalb `check_fertigung.py` selbst aus den "
      "Gerber- und Excellon-Daten, die sein Leser `gerber_lesen.py` zurückgelesen hat. Das ist **kein unabhängiges "
      "Werkzeug**: Ein Fehler im Leser würde Prüfung und Bild gleichermaßen treffen. Unabhängig ansehen lassen sich die "
      "Dateien in GerbView (ZIP entpacken, Dateien laden) oder im Gerber-Viewer von JLCPCB beim Hochladen; für eine "
      "Prüfung per Skript fehlt `gerbv` (`brew install gerbv`).")
    w("")
    if bildliste:
        w("Alle Seiten 1:1 in `reports/%s` (mit „Tatsächliche Größe“ drucken)." % os.path.basename(PDF))
        w("")
        for lage, pfad in bildliste:
            w("**%s**" % lage)
            w("")
            w("![%s](%s)" % (lage, pfad))
            w("")
    else:
        w("Keine Bilder: %s" % bild_fehler)
        w("")

    w("## Annahmen")
    w("")
    for x in ANNAHMEN:
        w("- %s" % x)
    w("")
    w("## Offen")
    w("")
    for x in OFFEN:
        w("- %s" % x)
    w("")
    w("## Unterlagen")
    w("")
    w("Alle Pfade relativ zum Projektwurzelverzeichnis.")
    w("")
    w("| Datei | Inhalt |")
    w("|---|---|")
    for d, t in UNTERLAGEN:
        w("| `%s` | %s |" % (d, t))
    w("")
    neu = None
    if os.path.exists(NEUAUFBAU):
        with open(NEUAUFBAU, encoding="utf-8") as fh:
            neu = next((z.strip() for z in fh if z.startswith("**Ergebnis")), None)
    w("## Neuaufbau (Teil A)")
    w("")
    w("`reports/NEUAUFBAU.md`: %s" % (neu or "– (Bericht fehlt, zuerst `check_neuaufbau.py`)"))
    w("")
    with open(BERICHT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print("Fertigungsdaten-Prüfung: %s – %d Abweichungen; Bericht: %s" % (ergebnis, len(pr.abw), os.path.relpath(BERICHT, WURZEL)))
    for x in pr.abw:
        print("  Abweichung:", x)
    return 0 if not pr.abw else 1


ANNAHMEN = [
    "Maßgeblich ist die JLCPCB-Anleitung für KiCad 9 (Nr. 30, Stand 10.11.2026); eine Anleitung für KiCad 10 gibt es "
    "nicht. Die Dialogeinstellungen von KiCad 9 sind auf die Optionen von `kicad-cli pcb export gerbers/drill` 10.0.8 "
    "übertragen (Tabelle oben).",
    "F.Paste und B.Paste werden nicht exportiert: Die Platine hat nur bedrahtete Bauteile und keine Pads mit Pastenlage; "
    "die Anleitung verlangt die Lagen nur für Schablone oder Bestückung, bestellt wird die unbestückte Leiterplatte.",
    "Die Gerber-Jobdatei (`.gbrjob`) kommt nicht in die ZIP-Datei; die Anleitung nennt sie nicht.",
    "Bohrkarte und Bohrbericht (`--generate-map`, `--generate-report`) werden nicht erzeugt; die Anleitung verlangt sie "
    "nicht, die Bohrungen stehen in diesem Bericht.",
    "Exportiert wird aus einer Kopie der Platine mit neu gefüllten Flächen. Weil die Füllung gleich der Platinendatei "
    "ist, entsprechen die Fertigungsdaten der freigegebenen Platine.",
    "Toleranzen beim Zurücklesen: Lage 0,0005 mm, Durchmesser und Größen 0,0005 mm, Kupferfläche 0,01 mm². Gerber 4.6 "
    "löst 1 nm auf, Excellon von KiCad 1 µm (drei Nachkommastellen in mm); die Lage einer Bohrung darf deshalb in x und "
    "in y je bis zur halben Auflösung (0,5 µm) abweichen (seit V0.2 je Achse geprüft, vorher als Abstand).",
    "Die Bilder der Lagen stammen aus dem eigenen Leser `gerber_lesen.py`, nicht aus einem unabhängigen Werkzeug.",
    "Ob eine Gerber-Lage Inhalt haben muss, folgt aus der Platinendatei: B.Silkscreen hat dort keine Elemente und ist "
    "deshalb leer zu exportieren (Entscheidung Nutzer, 14.11.2026). Die Datei bleibt in der ZIP-Datei, weil die "
    "JLCPCB-Anleitung (Nr. 30) die Lage für 2-Lagen-Platinen nennt.",
    "Leiterplattendicke 1,6 mm, FR4 und 1 oz Kupfer sind Festlegungen (Nutzer, 14.11.2026); sie stehen nicht in den "
    "Gerber-Daten, sondern werden bei der Bestellung gewählt (`fertigung/BESTELLBLATT_JLCPCB.md`). Die Platinendatei "
    "führt 1,6 mm als Dicke.",
]
OFFEN = [
    "Passprobe der fertigen Platine 1:1 mit aufgelegtem XIAO und CAN-Modul (Abnahme); aus den Dateien nicht ersetzbar.",
    "Sichtprüfung der Fertigungsdaten durch den Nutzer (ZIP in GerbView oder im JLCPCB-Viewer, Lagenbilder in "
    "`reports/Fertigung_Gerber_rueckgelesen.pdf`).",
    "Punkte unter „Am realen Bauteil zu prüfen“ und Bezug der Unterlegscheibe M3 × 1,0 mm (`reports/ABNAHME.md`).",
    "Keine Fertigungsfreigabe; nichts hochgeladen, nichts bestellt.",
]
UNTERLAGEN = [
    ("knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip", "Gerber (7 Lagen) und Bohrdaten (PTH, NPTH) für JLCPCB"),
    ("knoten/fertigung/CAN_Lernpruefstand_JLCPCB.zip.sha256", "SHA-256 der ZIP-Datei"),
    ("knoten/fertigung/BESTELLBLATT_JLCPCB.md", "Bestellblatt Leiterplatte: Festlegungen und offene Optionen"),
    ("knoten/fertigung/BESTELLLISTE.md", "Bestellliste der Bauteile für einen und vier Knoten"),
    ("knoten/fertigung/bestellliste_1_knoten.csv, bestellliste_4_knoten.csv", "Bestellliste als CSV (Semikolon, UTF-8)"),
    ("knoten/fertigung/CAN_Lernpruefstand_Bestueckungsplan_1zu1.pdf", "Bestückungsplan 1:1 und Lötreihenfolge"),
    ("knoten/reports/ABNAHME.md", "Abnahmetabelle mit Stand und Beleg (von Hand)"),
    ("knoten/reports/NEUAUFBAU.md", "Neuaufbau aus den Skripten im leeren Ordner, Vergleich mit dem freigegebenen Stand"),
    ("knoten/reports/Fertigung_Gerber_rueckgelesen.pdf", "Lagenbilder 1:1 aus den zurückgelesenen Gerber- und Bohrdaten"),
    ("knoten/reports/fertigung_bilder/", "dieselben Bilder als PNG"),
    ("knoten/reports/drc_fertigung.json", "DRC der neu gefüllten Kopie"),
    ("knoten/reports/fertigung_flaechen.json", "Vergleich der Flächenfüllung"),
    ("knoten/referenzen/JLCPCB_KiCad9_Gerber_Drill_2026-11-14.html", "JLCPCB-Anleitung (Nr. 30)"),
]


if __name__ == "__main__":
    sys.exit(main())
