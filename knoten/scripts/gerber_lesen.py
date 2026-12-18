# -*- coding: utf-8 -*-
"""Gerber (RS-274X/X2) und Excellon zurücklesen, nur stdlib. Für check_fertigung.py.

Unterstützt, was KiCad 10 schreibt: %FS/%MO/%LP/%AD/%AM/%TF/%TA/%TO/%TD, G01/G02/G03, G74/G75, G36/G37, D01/D02/D03,
Blenden C, R, O, P und Makros mit den Primitiven 1 (Kreis), 4 (Umriss), 5 (Vieleck), 20 (Linie), 21 (Rechteck um
Mitte); Excellon mit M48-Kopf, METRIC/INCH, Werkzeugen TnCd, absoluten Koordinaten, G85-Langlöchern.

Koordinaten bleiben Gerber-Koordinaten in mm (y nach oben). KiCad schreibt y = −y(Platine).
"""
import math
import re

KREIS_SCHRITTE = 72


class GerberFehler(Exception):
    pass


def _anweisungen(text):
    i, n, out = 0, len(text), []
    while i < n:
        c = text[i]
        if c in " \r\n\t":
            i += 1
            continue
        if c == "%":
            j = text.index("%", i + 1)
            out.append(("ext", [t.strip() for t in text[i + 1:j].split("*") if t.strip()]))
            i = j + 1
        else:
            j = text.index("*", i)
            out.append(("wort", text[i:j].strip()))
            i = j + 1
    return out


def _ausdruck(s, var):
    s = re.sub(r"\$(\d+)", lambda m: "(%r)" % var.get(int(m.group(1)), 0.0), s)
    s = s.replace("x", "*").replace("X", "*")
    if not re.fullmatch(r"[0-9.+\-*/() e]*", s):
        raise GerberFehler("Makroausdruck nicht lesbar: %s" % s)
    return float(eval(s, {"__builtins__": {}}, {}))  # nur Zahlen und Rechenzeichen (geprüft)


def _drehen(pts, winkel):
    if not winkel:
        return pts
    c, s = math.cos(math.radians(winkel)), math.sin(math.radians(winkel))
    return [(x * c - y * s, x * s + y * c) for x, y in pts]


def _rechteck(w, h, cx=0.0, cy=0.0):
    return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]


def makro_formen(primitive, parameter):
    """Primitive eines Makros mit Parametern auswerten -> [("kreis", belichtet, d, x, y) | ("vieleck", belichtet, pts)]."""
    var = {i + 1: v for i, v in enumerate(parameter)}
    formen = []
    for p in primitive:
        p = p.replace("\n", "").replace("\r", "").strip()
        if not p or p.startswith("0"):
            if p.startswith("0 ") or p == "0":
                continue
        if p.startswith("$") and "=" in p:
            k, v = p.split("=", 1)
            var[int(k[1:])] = _ausdruck(v, var)
            continue
        teile = [t.strip() for t in p.split(",")]
        code = int(teile[0])
        w = [_ausdruck(t, var) for t in teile[1:]]
        if code == 1:
            bel, d, x, y = int(w[0]), w[1], w[2], w[3]
            rot = w[4] if len(w) > 4 else 0.0
            (x, y), = _drehen([(x, y)], rot)
            formen.append(("kreis", bel, d, x, y))
        elif code == 4:
            bel, nz = int(w[0]), int(w[1])
            pts = [(w[2 + 2 * i], w[3 + 2 * i]) for i in range(nz + 1)]
            formen.append(("vieleck", bel, _drehen(pts[:-1], w[2 + 2 * (nz + 1)])))
        elif code == 5:
            bel, ne, x, y, d = int(w[0]), int(w[1]), w[2], w[3], w[4]
            rot = w[5] if len(w) > 5 else 0.0
            pts = [(x + d / 2 * math.cos(2 * math.pi * k / ne), y + d / 2 * math.sin(2 * math.pi * k / ne))
                   for k in range(ne)]
            formen.append(("vieleck", bel, _drehen(pts, rot)))
        elif code == 20:
            bel, b, x1, y1, x2, y2, rot = int(w[0]), w[1], w[2], w[3], w[4], w[5], w[6]
            dx, dy = x2 - x1, y2 - y1
            l = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / l * b / 2, dx / l * b / 2
            pts = [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)]
            formen.append(("vieleck", bel, _drehen(pts, rot)))
        elif code == 21:
            bel, b, h, x, y, rot = int(w[0]), w[1], w[2], w[3], w[4], w[5]
            formen.append(("vieleck", bel, _drehen(_rechteck(b, h, x, y), rot)))
        else:
            raise GerberFehler("Makroprimitiv %d nicht unterstützt" % code)
    return formen


def blenden_formen(blende, makros):
    """Form einer Blende relativ zum Blitzpunkt."""
    typ, par = blende
    if typ == "C":
        return [("kreis", 1, par[0], 0.0, 0.0)]
    if typ == "R":
        return [("vieleck", 1, _rechteck(par[0], par[1]))]
    if typ == "O":
        w, h = par[0], par[1]
        if w >= h:
            return [("vieleck", 1, _rechteck(w - h, h)), ("kreis", 1, h, -(w - h) / 2, 0.0), ("kreis", 1, h, (w - h) / 2, 0.0)]
        return [("vieleck", 1, _rechteck(w, h - w)), ("kreis", 1, w, 0.0, -(h - w) / 2), ("kreis", 1, w, 0.0, (h - w) / 2)]
    if typ == "P":
        d, ne = par[0], int(par[1])
        rot = par[2] if len(par) > 2 else 0.0
        pts = [(d / 2 * math.cos(2 * math.pi * k / ne), d / 2 * math.sin(2 * math.pi * k / ne)) for k in range(ne)]
        return [("vieleck", 1, _drehen(pts, rot))]
    if typ in makros:
        return makro_formen(makros[typ], par)
    raise GerberFehler("Blende %s unbekannt" % typ)


def formen_rahmen(formen):
    xs, ys = [], []
    for f in formen:
        if f[0] == "kreis":
            _, _, d, x, y = f
            xs += [x - d / 2, x + d / 2]
            ys += [y - d / 2, y + d / 2]
        else:
            for x, y in f[2]:
                xs.append(x)
                ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def bogen_punkte(seg, schritte=KREIS_SCHRITTE):
    """Stützpunkte eines Bogens ("B", x1, y1, x2, y2, cx, cy, im_uhrzeigersinn)."""
    _, x1, y1, x2, y2, cx, cy, cw = seg
    r = math.hypot(x1 - cx, y1 - cy)
    a1, a2 = math.atan2(y1 - cy, x1 - cx), math.atan2(y2 - cy, x2 - cx)
    weg = ((a1 - a2) if cw else (a2 - a1)) % (2 * math.pi)
    if weg < 1e-9:
        weg = 2 * math.pi
    n = max(2, int(schritte * weg / (2 * math.pi)) + 1)
    sg = -1 if cw else 1
    return [(cx + r * math.cos(a1 + sg * weg * k / n), cy + r * math.sin(a1 + sg * weg * k / n)) for k in range(n + 1)]


def kontur_punkte(segmente):
    pts = []
    for s in segmente:
        if s[0] == "L":
            if not pts:
                pts.append((s[1], s[2]))
            pts.append((s[3], s[4]))
        else:
            bp = bogen_punkte(s)
            pts.extend(bp if not pts else bp[1:])
    return pts


def flaeche(pts):
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return s / 2


class Gerber:
    def __init__(self, text):
        self.attribute = {}          # TF.* -> Werte
        self.blenden, self.makros = {}, {}
        self.objekte = []            # dicts: typ draw/flash/region, polaritaet, blende, …
        self.format = None
        self.einheit = None
        self.lpc = 0
        self.netzattribute = 0
        self.unbekannt = []
        self._lesen(text)

    def _zahl(self, s):
        return int(s) / 10 ** self.format[1]

    def _lesen(self, text):
        x = y = 0.0
        interp, quadrant, region, kontur, konturen = "G01", "G75", False, [], []
        blende, pol = None, "D"
        for art, inhalt in _anweisungen(text):
            if art == "ext":
                kopf = inhalt[0]
                if kopf.startswith("FS"):
                    m = re.fullmatch(r"FSLAX(\d)(\d)Y(\d)(\d)", kopf)
                    if not m:
                        raise GerberFehler("Format nicht unterstützt: %s" % kopf)
                    self.format = (int(m.group(1)), int(m.group(2)))
                elif kopf.startswith("MO"):
                    self.einheit = kopf[2:]
                elif kopf.startswith("LP"):
                    pol = kopf[2]
                    self.lpc += pol == "C"
                elif kopf.startswith("AD"):
                    m = re.fullmatch(r"ADD(\d+)([A-Za-z_][A-Za-z0-9_.$]*),?(.*)", kopf)
                    par = [float(v) for v in m.group(3).split("X")] if m.group(3) else []
                    self.blenden[int(m.group(1))] = (m.group(2), par)
                elif kopf.startswith("AM"):
                    self.makros[kopf[2:]] = inhalt[1:]
                elif kopf.startswith("TF."):
                    t = kopf[3:].split(",")
                    self.attribute[t[0]] = t[1:]
                elif kopf.startswith("TO."):
                    self.netzattribute += kopf.startswith("TO.N,")
                elif kopf.startswith(("TA", "TD")):
                    pass
                else:
                    self.unbekannt.append(kopf)
                continue
            w = inhalt
            if w.startswith("G04") or not w:
                continue
            if w == "M02":
                break
            m = re.match(r"^G0?(\d+)", w)
            if m:
                g = int(m.group(1))
                if g in (1, 2, 3):
                    interp = "G0%d" % g
                elif g == 36:
                    region, kontur, konturen = True, [], []
                elif g == 37:
                    if kontur:
                        konturen.append(kontur)
                    self.objekte.append({"typ": "region", "konturen": konturen, "pol": pol})
                    region, kontur, konturen = False, [], []
                elif g in (74, 75):
                    quadrant = "G%d" % g
                elif g == 54:
                    pass
                else:
                    self.unbekannt.append(w)
                w = w[m.end():]
                if not w:
                    continue
            m = re.fullmatch(r"D(\d+)", w)
            if m and int(m.group(1)) >= 10:
                blende = int(m.group(1))
                continue
            koord = dict((k, self._zahl(v)) for k, v in re.findall(r"([XYIJ])([+-]?\d+)", w))
            md = re.search(r"D0?([123])$", w)
            if not md:
                self.unbekannt.append(w)
                continue
            d = int(md.group(1))
            nx, ny = koord.get("X", x), koord.get("Y", y)
            if d == 1:
                if interp == "G01":
                    seg = ("L", x, y, nx, ny)
                else:
                    if quadrant != "G75":
                        raise GerberFehler("Einquadrantenmodus G74 nicht unterstützt")
                    seg = ("B", x, y, nx, ny, x + koord.get("I", 0.0), y + koord.get("J", 0.0), interp == "G02")
                if region:
                    kontur.append(seg)
                else:
                    self.objekte.append({"typ": "draw", "blende": blende, "seg": seg, "pol": pol})
            elif d == 2:
                if region and kontur:
                    konturen.append(kontur)
                    kontur = []
            else:
                self.objekte.append({"typ": "flash", "blende": blende, "x": nx, "y": ny, "pol": pol})
            x, y = nx, ny

    def blenden_durchmesser(self, code):
        typ, par = self.blenden[code]
        return par[0] if typ == "C" else None

    def flash_rahmen(self, obj):
        x0, y0, x1, y1 = formen_rahmen(blenden_formen(self.blenden[obj["blende"]], self.makros))
        return obj["x"] + x0, obj["y"] + y0, obj["x"] + x1, obj["y"] + y1


class Excellon:
    def __init__(self, text):
        self.attribute, self.werkzeuge, self.bohrungen, self.langloecher = {}, {}, [], []
        self.einheit, self.format_zeile, self.dezimal = None, None, True
        kopf, wz = True, None
        for z in text.splitlines():
            z = z.strip()
            if not z:
                continue
            if z.startswith(";"):
                m = re.match(r";\s*#@!\s*TF\.(\w+),(.*)$", z)
                if m:
                    self.attribute[m.group(1)] = m.group(2).split(",")
                if z.startswith("; FORMAT="):
                    self.format_zeile = z[2:]
                continue
            if z in ("METRIC", "INCH") or z.startswith(("METRIC,", "INCH,")):
                self.einheit = z.split(",")[0]
                continue
            if z == "%":
                kopf = False
                continue
            m = re.fullmatch(r"T(\d+)C([\d.]+)", z)
            if m and kopf:
                self.werkzeuge[int(m.group(1))] = float(m.group(2))
                continue
            m = re.fullmatch(r"T(\d+)", z)
            if m and not kopf:
                wz = int(m.group(1))
                continue
            m = re.fullmatch(r"X([+-]?[\d.]+)Y([+-]?[\d.]+)G85X([+-]?[\d.]+)Y([+-]?[\d.]+)", z)
            if m:
                self.langloecher.append((wz,) + tuple(float(v) for v in m.groups()))
                continue
            m = re.fullmatch(r"X([+-]?[\d.]+)Y([+-]?[\d.]+)", z)
            if m:
                if "." not in m.group(1) or "." not in m.group(2):
                    self.dezimal = False
                self.bohrungen.append((wz, float(m.group(1)), float(m.group(2))))
                continue
            # M48, FMAT, G90, G05, M30 u. a.
