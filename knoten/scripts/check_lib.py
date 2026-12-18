#!/usr/bin/env python3
"""Selbstprüfung der Footprints J1/J2 (und seit V0.2 J5, JP2/JP3, D1 gegen ihre Datenblätter): Pads aus den erzeugten .kicad_mod mit dem KiCad-Parser
(pcbnew.FootprintLoad) zurücklesen und gegen Sollwerte stellen.

Sollwerte sind NICHT aus gen_lib.py abgeleitet:
  - J2: Tabelle S1 in Anforderungen.md (von Hand übernommen) und unabhängig
        das Soldered-Layout Nr. 3f (Pads Modul-K1/K2, Löcher Modul-H1/H2, relativ zur Modulecke).
  - J1: Seeed-Footprint XIAO-ESP32-S3-DIP (Nr. 25, direkt aus dem ZIP gelesen) und die Regeln aus S5.
  - Pad-Form/-Größe/Bohrung: KiCad-Standard PinSocket_1x07/1x06_P2.54mm_Vertical der laufenden KiCad-Version.

Aufruf (KiCad-Python, aus dem Projektwurzelverzeichnis):
  $KPY knoten/scripts/check_lib.py
Exit 0 = alle Prüfungen bestanden, 1 = Abweichung, 3 = Eingabe fehlt.
Bericht: knoten/reports/LIBPRUEFUNG.md
"""
import math
import os
import shutil
import sys
import tempfile
import zipfile

import subprocess

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexpr import find, parse  # noqa: E402

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HIER)
ROOT = os.path.dirname(OUT)
REF = os.path.join(OUT, "referenzen")
PRETTY = os.path.join(OUT, "CAN_Lernpruefstand.pretty")
FP_J1 = "XIAO_ESP32S3_Sockel_2x07_P2.54mm_Reihe15.24mm"
FP_J2 = "Soldered_333020_Sockel_2x06_P2.54mm_Reihe19.00mm"
STD = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/Connector_PinSocket_2.54mm.pretty"
TOL = 0.001  # mm
STD_FP_DIR = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
# Kopien der Standard-Footprints (Quelle KiCad 10.0.8): (Standardbibliothek, Name, Projektbibliothek)
KOPIEN = [
    ("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", "TerminalBlock_CAN_Lernpruefstand"),
    ("Connector_PinHeader_2.54mm", "PinHeader_1x06_P2.54mm_Vertical", "Connector_CAN_Lernpruefstand"),
    # PinSocket_1x06 (alter J5) entfällt mit der Platine V0.2 (Stufe 3, 17.11.2026)
    ("TestPoint", "TestPoint_Keystone_5010-5014_Multipurpose", "CAN_Lernpruefstand"),
    ("LED_THT", "LED_D3.0mm", "CAN_Lernpruefstand"),
    ("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "CAN_Lernpruefstand"),
    ("Button_Switch_THT", "SW_PUSH_6mm", "CAN_Lernpruefstand"),
    ("MountingHole", "MountingHole_3.2mm_M3", "CAN_Lernpruefstand"),
    # V0.2 (Nutzer, 15.11.2026): J5, JP2/JP3, D1
    ("Connector_IDC", "IDC-Header_2x05_P2.54mm_Vertical", "Connector_CAN_Lernpruefstand"),
    ("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "Connector_CAN_Lernpruefstand"),
    ("Diode_THT", "D_DO-41_SOD81_P10.16mm_Horizontal", "CAN_Lernpruefstand"),
]
# Stand der Auflegeprobe J1/J2 (14.11.2026): Commit "Schaltplan freigegeben"
AUFLEGEPROBE_COMMIT = "ee8f129"
SILK_MIN_LINIE, SILK_MIN_TEXT, SILK_MIN_STRICH = 0.15, 1.0, 0.15
PAD_SILK_ABSTAND = 0.15   # JLCPCB Nr. 27, "Pad To Silkscreen"; Anforderungen, Fertigung: Bestückungsdruck zu Pad 0,15 mm
# Kopien, deren Linien/Bögen im Bestückungsdruck an den Enden gekürzt sein dürfen (Nutzer 14.11.2026, Stufe 4):
# sonst läge der auf 0,15 mm verbreiterte Druck näher als 0,15 mm an den Pads.
GEKUERZT = ("LED_D3.0mm",)

# --- Soll J2 aus S1 (Anforderungen, Tabelle S1), von Hand übernommen -------------------------
S1_X = [18.45, 20.99, 23.53, 26.07, 28.61, 31.15]
S1_K2_Y, S1_K1_Y = 1.5, 20.5
S1_NAMEN_K2 = ["VCC", "GND", "SCK", "SDO", "SDI", "NCS"]
S1_NAMEN_K1 = ["VCC", "GND", "INT1", "INT0", "INT", "CLKO"]
S1_LOECHER = {"Modul-H2": (3.0, 3.0), "Modul-H1": (35.0, 3.0)}
S1_LOCH_D = 3.2
# --- Soll V0.2 aus den Datenblättern, von Hand abgeschrieben (Anforderungen, Bauteilliste; QUELLEN.csv) ---
# J5 Wannenstecker 2x5: CNC Tech 3020-XX-0100-00 (Nr. 34): Raster 2,54 x 2,54 mm, Bohrbild 1,02 mm,
# Stift 0,64 mm quadratisch, Körper 9,00 mm breit, Länge A = 20,32 +- 0,30 mm (10 Kontakte),
# ungerade Pins in einer Reihe, gerade in der anderen, Kodierschlitz mittig auf der Seite der ungeraden Pins.
IDC_RASTER, IDC_BOHR_EMPF, IDC_STIFT = 2.54, 1.02, 0.64
IDC_KOERPER_B, IDC_KOERPER_L_MAX = 9.00, 20.32 + 0.30
# D1 1N5817 (Nutzer, 15.11.2026, statt 1N5819; gleiches Gehäuse), DO-41: onsemi 1N5817/D (Nr. 33) S. 7: Körper A max 5,20 mm, Durchmesser B max 2,70 mm, Draht D max 0,86 mm.
DO41_A_MAX, DO41_B_MAX, DO41_D_MAX = 5.20, 2.70, 0.86
# JP2/JP3: Stiftleiste 1x2 nach Nr. 19 (Stift 0,64 mm quadratisch), Kurzschlussbrücke MPE 149 (Nr. 35), Raster 2,54 mm.
JP_RASTER, JP_STIFT = 2.54, 0.64
# Bohrungen der Bauteile laut Anforderungen (Fertigung): 0,8 mm bis 1,6 mm
BOHR_MIN, BOHR_MAX = 0.8, 1.6
LIB_CONN_DIR = os.path.join(OUT, "Connector_CAN_Lernpruefstand.pretty")
# --- Soll J1 aus S5 --------------------------------------------------------------------------
S5_NAMEN = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "3V3", "GND", "5V"]

mm = pcbnew.ToMM
zeilen, fehler = [], []


def pads_von(fp):
    """{nummer: (x, y, bohrung, form, gx, gy)} für THT-Pads, Liste der NPTH-Löcher."""
    tht, npth = {}, []
    for p in fp.Pads():
        pos = p.GetPosition()
        x, y = mm(pos.x), mm(pos.y)
        d = mm(p.GetDrillSize().x)
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            npth.append((x, y, d))
        elif p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:   # SMD-Pads (z. B. im Seeed-DIP) nicht werten
            sz = p.GetSize()
            tht[int(p.GetNumber())] = (x, y, d, p.GetShape(), mm(sz.x), mm(sz.y))
    return tht, npth


def pruef(name, soll, ist, tol=TOL, einheit="mm"):
    ok = abs(soll - ist) <= tol
    zeilen.append("| %s | %.3f | %.3f | %+.3f | %s |" % (name, soll, ist, ist - soll, "OK" if ok else "**ABWEICHUNG**"))
    if not ok:
        fehler.append(name)


def pruef_text(name, soll, ist):
    ok = soll == ist
    zeilen.append("| %s | %s | %s | – | %s |" % (name, soll, ist, "OK" if ok else "**ABWEICHUNG**"))
    if not ok:
        fehler.append(name)


def kopf(titel):
    zeilen.extend(["", "### " + titel, "", "| Prüfgröße | Soll | Ist | Ist − Soll | Ergebnis |", "|---|---|---|---|---|"])


def lade(pretty, name):
    fp = pcbnew.FootprintLoad(pretty, name)
    if fp is None:
        print("FEHLER: Footprint %s in %s nicht lesbar" % (name, pretty))
        sys.exit(3)
    return fp


def ohne_uuid(el):
    if not isinstance(el, list):
        return el
    return [ohne_uuid(c) for c in el if not (isinstance(c, list) and c and c[0] == "uuid")]


def lies_mod(pfad):
    with open(pfad, encoding="utf-8") as fh:
        return parse(fh.read())


def layer_von(el):
    lay = find(el, "layer")
    return str(lay[1]) if lay is not None else ""


def unterschiede(a, b, pfad=""):
    """Liste (Pfad, a, b) aller abweichenden Atome/Strukturen."""
    if not isinstance(a, list) or not isinstance(b, list):
        return [] if a == b and type(a) is type(b) or (a == b) else [(pfad, a, b)]
    if len(a) != len(b):
        return [(pfad, "Länge %d" % len(a), "Länge %d" % len(b))]
    res = []
    for i, (x, y) in enumerate(zip(a, b)):
        kopfname = x[0] if isinstance(x, list) and x else str(i)
        res += unterschiede(x, y, pfad + "/" + str(kopfname))
    return res


def _punkt(el, name):
    k = find(el, name)
    return float(k[1]), float(k[2])


def teilstueck(es, ek):
    """True, wenn ek (Kopie) ein Teilstück von es (Standard) ist: gleiche Art, Lage, Breite >= Standard,
    Linie: Endpunkte auf der Originalstrecke; Bogen: Punkte auf dem Originalkreis innerhalb des Originalbogens."""
    if es[0] != ek[0] or es[0] not in ("fp_line", "fp_arc") or layer_von(es) != layer_von(ek):
        return False
    if float(find(find(ek, "stroke"), "width")[1]) != max(SILK_MIN_LINIE, float(find(find(es, "stroke"), "width")[1])):
        return False
    a, e = _punkt(es, "start"), _punkt(es, "end")
    neu = [_punkt(ek, "start"), _punkt(ek, "end")] + ([_punkt(ek, "mid")] if es[0] == "fp_arc" else [])
    if es[0] == "fp_line":
        lx, ly = e[0] - a[0], e[1] - a[1]
        ll = lx * lx + ly * ly
        for x, y in neu:
            t = ((x - a[0]) * lx + (y - a[1]) * ly) / ll
            if not -1e-6 <= t <= 1 + 1e-6 or math.hypot(a[0] + t * lx - x, a[1] + t * ly - y) > 1e-4:
                return False
        return True
    m = _punkt(es, "mid")
    (ax, ay), (bx, by), (cx, cy) = a, m, e
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    wa, wm, we = (math.atan2(p[1] - uy, p[0] - ux) for p in (a, m, e))
    sweep = (we - wa) % (2 * math.pi)
    if (wm - wa) % (2 * math.pi) > sweep:
        sweep -= 2 * math.pi
    for x, y in neu:
        if abs(math.hypot(x - ux, y - uy) - r) > 1e-4:
            return False
        t = ((math.atan2(y - uy, x - ux) - wa) % (2 * math.pi)) / sweep if sweep > 0 else \
            ((wa - math.atan2(y - uy, x - ux)) % (2 * math.pi)) / -sweep
        if not -1e-6 <= t <= 1 + 1e-6:
            return False
    return True


def pruef_kopien():
    kopf("Kopien der Standard-Footprints gegen KiCad %s (Pads, Bohrungen, Höfe; einzige erlaubte Änderung: "
         "Linienbreite im Bestückungsdruck)" % pcbnew.GetBuildVersion())
    for quelle, name, ziel in KOPIEN:
        std = lies_mod(os.path.join(STD_FP_DIR, quelle + ".pretty", name + ".kicad_mod"))
        kop = lies_mod(os.path.join(OUT, ziel + ".pretty", name + ".kicad_mod"))
        if len(std) != len(kop):
            pruef_text("%s: Anzahl Elemente" % name, str(len(std)), str(len(kop)))
            continue
        n_pad = n_crt = n_silk = n_kurz = 0
        pad_ok = crt_ok = rest_ok = True
        for es, ek in zip(std[1:], kop[1:]):
            if not isinstance(es, list):
                rest_ok &= es == ek
                continue
            d = unterschiede(es, ek)
            if es[0] == "pad":
                n_pad += 1
                pad_ok &= not d
            elif layer_von(es) == "F.CrtYd":
                n_crt += 1
                crt_ok &= not d
            elif layer_von(es) == "F.SilkS" and d:
                erlaubt = all(pf.endswith("/stroke/width/1") and float(a) < SILK_MIN_LINIE and float(b) == SILK_MIN_LINIE
                              for pf, a, b in d)
                if not erlaubt and name in GEKUERZT and teilstueck(es, ek):
                    erlaubt = True
                    n_kurz += 1
                rest_ok &= erlaubt
                n_silk += 1
            else:
                rest_ok &= not d
        bohr = sum(1 for es in std[1:] if isinstance(es, list) and es[0] == "pad" and find(es, "drill") is not None)
        pruef_text("%s: %d Pads gleich (Lage, Form, Größe, Lagen)" % (name, n_pad), "gleich",
                   "gleich" if pad_ok else "verschieden")
        pruef_text("%s: %d Bohrungen gleich (in den Pads enthalten)" % (name, bohr), "gleich",
                   "gleich" if pad_ok else "verschieden")
        pruef_text("%s: %d Hof-Elemente F.CrtYd gleich" % (name, n_crt), "gleich", "gleich" if crt_ok else "verschieden")
        if name in GEKUERZT:
            pruef_text("%s: sonst nur Silk-Linienbreite geändert und %d Silk-Linien/-Bögen an den Enden gekürzt "
                       "(Teilstück des Originals; %d Silk-Elemente geändert)" % (name, n_kurz, n_silk), "ja",
                       "ja" if rest_ok else "nein")
        else:
            pruef_text("%s: sonst nur Silk-Linienbreite geändert (%d Elemente)" % (name, n_silk), "ja",
                       "ja" if rest_ok else "nein")
        pruef_text("%s: Footprint-Name" % name, name, str(kop[1]))


def pruef_auflegeprobe_stand():
    kopf("J1/J2 – Pads und Löcher unverändert gegenüber dem Stand der Auflegeprobe (Commit %s)" % AUFLEGEPROBE_COMMIT)
    for name in (FP_J1, FP_J2):
        # Im Commit der Auflegeprobe hieß der Ordner noch 03_Ausgabe_RevC/ (umbenannt am 14.11.2026).
        rel = "03_Ausgabe_RevC/CAN_Lernpruefstand.pretty/%s.kicad_mod" % name
        try:
            alt_text = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (AUFLEGEPROBE_COMMIT, rel)],
                                      check=True, capture_output=True, text=True).stdout
        except (OSError, subprocess.CalledProcessError) as e:
            print("FEHLER: Stand der Auflegeprobe nicht lesbar:", e)
            sys.exit(3)
        alt = [ohne_uuid(e) for e in parse(alt_text)[1:] if isinstance(e, list) and e[0] == "pad"]
        neu = [ohne_uuid(e) for e in lies_mod(os.path.join(PRETTY, name + ".kicad_mod"))[1:]
               if isinstance(e, list) and e[0] == "pad"]
        pruef_text("%s: Anzahl Pads/Löcher" % name, str(len(alt)), str(len(neu)))
        pruef_text("%s: Pads und Löcher (ohne UUID) identisch" % name, "ja", "ja" if alt == neu else "nein")


def pruef_silk_regeln():
    kopf("Bestückungsdruck aller Projekt-Footprints: Linie >= %.2f mm, Schrift >= %.1f mm, Strich >= %.2f mm"
         % (SILK_MIN_LINIE, SILK_MIN_TEXT, SILK_MIN_STRICH))
    for lib in ("CAN_Lernpruefstand", "Connector_CAN_Lernpruefstand", "TerminalBlock_CAN_Lernpruefstand"):
        d = os.path.join(OUT, lib + ".pretty")
        for datei in sorted(os.listdir(d)):
            root = lies_mod(os.path.join(d, datei))
            w_min, t_min, s_min = 99.0, 99.0, 99.0
            for el in root[1:]:
                if not isinstance(el, list) or layer_von(el) != "F.SilkS":
                    continue
                if el[0] in ("fp_line", "fp_arc", "fp_circle", "fp_rect", "fp_poly"):
                    w_min = min(w_min, float(find(find(el, "stroke"), "width")[1]))
                elif el[0] in ("fp_text", "property"):
                    fo = find(find(el, "effects"), "font")
                    t_min = min(t_min, float(find(fo, "size")[1]), float(find(fo, "size")[2]))
                    s_min = min(s_min, float(find(fo, "thickness")[1]))
            n = datei[:-len(".kicad_mod")]
            if w_min < 99:
                pruef("%s: kleinste Silk-Linie >= Soll" % n, SILK_MIN_LINIE, max(w_min, SILK_MIN_LINIE) if w_min >= SILK_MIN_LINIE else w_min)
            if t_min < 99:
                pruef("%s: kleinste Silk-Schrift >= Soll" % n, SILK_MIN_TEXT, t_min if t_min < SILK_MIN_TEXT else SILK_MIN_TEXT)
                pruef("%s: kleinster Silk-Strich >= Soll" % n, SILK_MIN_STRICH, s_min if s_min < SILK_MIN_STRICH else SILK_MIN_STRICH)


def _abstand(sa, sb, grenze=1.0):
    """Kleinster Abstand zweier pcbnew-SHAPE in mm (1 µm genau); None wenn >= grenze."""
    if sa.Collide(sb, 0):
        return 0.0
    hi = int(grenze * 1e6)
    if not sa.Collide(sb, hi):
        return None
    lo = 0
    while hi - lo > 1000:
        mid = (lo + hi) // 2
        if sa.Collide(sb, mid):
            hi = mid
        else:
            lo = mid
    return lo / 1e6


def pruef_silk_pad():
    kopf("Bestückungsdruck zu Pad >= %.2f mm in allen Projekt-Footprints (Grafik und Text auf F.SilkS gegen das Kupfer "
         "der Pads, Formen aus pcbnew, 1 µm genau; Felder wie die Referenz prüft check_routing.py auf der Platine)"
         % PAD_SILK_ABSTAND)
    for lib in ("CAN_Lernpruefstand", "Connector_CAN_Lernpruefstand", "TerminalBlock_CAN_Lernpruefstand"):
        d = os.path.join(OUT, lib + ".pretty")
        for datei in sorted(os.listdir(d)):
            name = datei[:-len(".kicad_mod")]
            fp = lade(d, name)
            pads = [(p, p.GetEffectiveShape(pcbnew.F_Cu)) for p in fp.Pads()
                    if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH and p.IsOnLayer(pcbnew.F_Cu)]
            dmin, wo = None, "–"
            for g in fp.GraphicalItems():
                if g.GetLayer() != pcbnew.F_SilkS:
                    continue
                sg = g.GetEffectiveShape(pcbnew.F_SilkS)
                for p, sp in pads:
                    a = _abstand(sg, sp)
                    if a is not None and (dmin is None or a < dmin):
                        dmin, wo = a, "%s ↔ Pad %s" % (g.GetFriendlyName(), p.GetNumber())
            if dmin is None:
                zeilen.append("| %s: Bestückungsdruck zu Pad | >= %.2f | > 1 | – | OK |" % (name, PAD_SILK_ABSTAND))
                continue
            ok = dmin >= PAD_SILK_ABSTAND - TOL
            zeilen.append("| %s: Bestückungsdruck zu Pad (%s) | >= %.2f | %.3f | – | %s |" % (
                name, wo, PAD_SILK_ABSTAND, dmin, "OK" if ok else "**ABWEICHUNG**"))
            if not ok:
                fehler.append("%s: Bestückungsdruck %.3f mm am Pad" % (name, dmin))


def pruef_j2_texte():
    kopf("J2 – Silk-Texte: keine Überlappung untereinander, Abstand zu Pads und Löchern >= %.2f mm "
         "(Rahmen aus pcbnew)" % PAD_SILK_ABSTAND)
    fp = lade(PRETTY, FP_J2)
    texte = []
    for g in fp.GraphicalItems():
        if g.GetClass() in ("PCB_TEXT", "FP_TEXT") and g.GetLayer() == pcbnew.F_SilkS:
            b = g.GetBoundingBox()
            texte.append((g.GetText(), mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()), mm(b.GetBottom())))
    pads = []
    for p in fp.Pads():
        b = p.GetBoundingBox()
        pads.append(("Pad %s" % (p.GetNumber() or "NPTH"), mm(b.GetLeft()), mm(b.GetTop()), mm(b.GetRight()),
                     mm(b.GetBottom())))

    def abstand(a, b):
        dx = max(b[1] - a[3], a[1] - b[3], 0.0)
        dy = max(b[2] - a[4], a[2] - b[4], 0.0)
        return math.hypot(dx, dy) if (dx or dy) else -1.0

    for i, a in enumerate(texte):
        zeilen.append("| Text „%s“ Rahmen x %.2f…%.2f, y %.2f…%.2f | – | – | – | Info |" % (a[0], a[1], a[3], a[2], a[4]))
        for b in texte[i + 1:]:
            d = abstand(a, b)
            ok = d > 0
            zeilen.append("| „%s“ zu „%s“: Abstand | > 0 | %.3f | – | %s |" % (a[0], b[0], d, "OK" if ok else "**ABWEICHUNG**"))
            if not ok:
                fehler.append("J2 Text %s überlappt %s" % (a[0], b[0]))
        dmin, naechst = min((abstand(a, p), p[0]) for p in pads)
        ok = dmin >= PAD_SILK_ABSTAND
        zeilen.append("| „%s“ zum nächsten Pad/Loch (%s) | >= %.2f | %.3f | – | %s |" % (
            a[0], naechst, PAD_SILK_ABSTAND, dmin, "OK" if ok else "**ABWEICHUNG**"))
        if not ok:
            fehler.append("J2 Text %s zu nah an %s" % (a[0], naechst))


def _fab_rahmen(fp):
    """Rahmen aller F.CrtYd-Elemente eines pcbnew-Footprints in mm (links, oben, rechts, unten)."""
    xs, ys = [], []
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.F_CrtYd:
            for p in (g.GetStart(), g.GetEnd()):
                xs.append(mm(p.x))
                ys.append(mm(p.y))
    return min(xs), min(ys), max(xs), max(ys)


def pruef_v02():
    """V0.2: neue Footprints gegen die Datenblätter (Sollwerte oben von Hand abgeschrieben)."""
    # ---------------- J5
    kopf("J5 – IDC-Header_2x05_P2.54mm_Vertical gegen CNC Tech 3020-XX-0100-00 (Nr. 34)")
    fp = lade(LIB_CONN_DIR, "IDC-Header_2x05_P2.54mm_Vertical")
    j5, _ = pads_von(fp)
    pruef_text("J5 Anzahl Pads", "10", str(len(j5)))
    for nr in range(1, 11):
        x, y, d = j5[nr][0], j5[nr][1], j5[nr][2]
        reihe = 0 if nr % 2 else 1                        # ungerade: Reihe 0, gerade: Reihe 1
        pruef("J5 Pad %d x (Reihe der %s Pins)" % (nr, "ungeraden" if reihe == 0 else "geraden"), reihe * IDC_RASTER, x)
        pruef("J5 Pad %d y (Paar %d)" % (nr, (nr - 1) // 2 + 1), ((nr - 1) // 2) * IDC_RASTER, y)
        pruef_text("J5 Pad %d Bohrung %.2f mm zwischen Stiftdiagonale %.3f mm und Bohrbild %.2f mm + 0,1" % (
            nr, d, IDC_STIFT * math.sqrt(2), IDC_BOHR_EMPF), "ja",
            "ja" if IDC_STIFT * math.sqrt(2) < d <= IDC_BOHR_EMPF + 0.1 and BOHR_MIN <= d <= BOHR_MAX else "nein")
    pruef_text("J5 Pad 1 eckig markiert (Form)", "nicht rund", "nicht rund" if j5[1][3] != pcbnew.PAD_SHAPE_CIRCLE else "rund")
    l, o, r, u = _fab_rahmen(fp)
    mx, my = IDC_RASTER / 2, 2 * IDC_RASTER
    pruef_text("J5 Hof umfasst Körper %.2f × %.2f mm (Datenblatt, Länge mit Toleranz)" % (IDC_KOERPER_B, IDC_KOERPER_L_MAX),
               "ja", "ja" if l <= mx - IDC_KOERPER_B / 2 and r >= mx + IDC_KOERPER_B / 2
               and o <= my - IDC_KOERPER_L_MAX / 2 and u >= my + IDC_KOERPER_L_MAX / 2 else "nein")
    # Kodierschlitz: waagrechte Silk-Linien an der Außenwand auf der Seite der ungeraden Pins (x < 0), mittig in y
    schlitz = []
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            s, e = g.GetStart(), g.GetEnd()
            if abs(mm(s.y) - mm(e.y)) < 1e-6 and max(mm(s.x), mm(e.x)) < 0 and 0 < mm(s.y) < 4 * IDC_RASTER:
                schlitz.append(mm(s.y))
    pruef_text("J5 Kodierschlitz im Druck auf der Seite der ungeraden Pins", "2 Kanten", "%d Kanten" % len(schlitz))
    if len(schlitz) == 2:
        pruef("J5 Kodierschlitz mittig zwischen Pad 1 und Pad 9 (y)", my, sum(schlitz) / 2)
    # ---------------- JP2/JP3
    kopf("JP2/JP3 – PinHeader_1x02_P2.54mm_Vertical gegen Stiftleiste Nr. 19 und Kurzschlussbrücke MPE 149 (Nr. 35)")
    fp = lade(LIB_CONN_DIR, "PinHeader_1x02_P2.54mm_Vertical")
    jp, _ = pads_von(fp)
    pruef_text("JP Anzahl Pads", "2", str(len(jp)))
    pruef("JP Raster Pad 1→2", JP_RASTER, math.hypot(jp[2][0] - jp[1][0], jp[2][1] - jp[1][1]))
    for nr in (1, 2):
        pruef_text("JP Pad %d Bohrung %.2f mm > Stiftdiagonale %.3f mm, im Bereich 0,8–1,6 mm" % (
            nr, jp[nr][2], JP_STIFT * math.sqrt(2)), "ja",
            "ja" if JP_STIFT * math.sqrt(2) < jp[nr][2] and BOHR_MIN <= jp[nr][2] <= BOHR_MAX else "nein")
    # ---------------- D1
    kopf("D1 – D_DO-41_SOD81_P10.16mm_Horizontal gegen onsemi 1N5817/D, Case 59-10 (Nr. 33)")
    fp = lade(PRETTY, "D_DO-41_SOD81_P10.16mm_Horizontal")
    d1, _ = pads_von(fp)
    pruef_text("D1 Anzahl Pads", "2", str(len(d1)))
    abst = math.hypot(d1[2][0] - d1[1][0], d1[2][1] - d1[1][1])
    pruef_text("D1 Lochabstand %.2f mm > Körperlänge max %.2f mm" % (abst, DO41_A_MAX), "ja", "ja" if abst > DO41_A_MAX else "nein")
    for nr in (1, 2):
        pruef_text("D1 Pad %d Bohrung %.2f mm > Draht max %.2f mm, im Bereich 0,8–1,6 mm" % (nr, d1[nr][2], DO41_D_MAX),
                   "ja", "ja" if d1[nr][2] > DO41_D_MAX and BOHR_MIN <= d1[nr][2] <= BOHR_MAX else "nein")
    l, o, r, u = _fab_rahmen(fp)
    pruef_text("D1 Hof umfasst Körper %.2f × %.2f mm mittig zwischen den Pads" % (DO41_A_MAX, DO41_B_MAX), "ja",
               "ja" if l <= abst / 2 - DO41_A_MAX / 2 and r >= abst / 2 + DO41_A_MAX / 2
               and o <= -DO41_B_MAX / 2 and u >= DO41_B_MAX / 2 else "nein")
    # Kathode: Pad 1 (Diode:1N5817 Pin 1 = K), Ring im Druck näher an Pad 1 als an Pad 2
    ring = [mm(g.GetStart().x) for g in fp.GraphicalItems() if g.GetLayer() == pcbnew.F_SilkS
            and g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_SEGMENT
            and abs(g.GetStart().x - g.GetEnd().x) == 0
            and 0 < mm(g.GetStart().x) < abst / 2]
    pruef_text("D1 Kathodenring im Druck auf der Seite von Pad 1 (%d Linien quer zum Körper)" % len(ring), "ja",
               "ja" if ring else "nein")
    k_text = [g for g in fp.GraphicalItems() if g.GetClass() in ("PCB_TEXT", "FP_TEXT") and g.GetText() == "K"
              and g.GetLayer() == pcbnew.F_SilkS]
    pruef_text("D1 Text „K“ im Druck über Pad 1", "ja", "ja" if k_text and abs(mm(k_text[0].GetPosition().x) - d1[1][0]) < 0.01
               else "nein")


def main():
    for p in (os.path.join(PRETTY, FP_J1 + ".kicad_mod"), os.path.join(PRETTY, FP_J2 + ".kicad_mod")):
        if not os.path.exists(p):
            print("FEHLER: fehlt", p)
            sys.exit(3)
    tmp = tempfile.mkdtemp(prefix="check_lib_")
    try:
        # Unabhängige Quellen in ein Temp-Verzeichnis holen (nichts in referenzen/ anlegen)
        seeed = os.path.join(tmp, "seeed.pretty")
        os.makedirs(seeed)
        with zipfile.ZipFile(os.path.join(REF, "Seeed_XIAO_Series_KiCad_Footprints.zip")) as z:
            with open(os.path.join(seeed, "XIAO-ESP32-S3-DIP.kicad_mod"), "wb") as fh:
                fh.write(z.read("New_XIAO_Series_Footprints/XIAO-ESP32-S3-DIP.kicad_mod"))
        modpcb = os.path.join(tmp, "modul.kicad_pcb")
        shutil.copy(os.path.join(REF, "Soldered_CAN_MCP2518FDT_V1.1.1.kicad_pcb"), modpcb)

        std = {n: pads_von(lade(STD, "PinSocket_1x0%d_P2.54mm_Vertical" % n))[0] for n in (6, 7)}
        j1, j1_npth = pads_von(lade(PRETTY, FP_J1))
        j2, j2_npth = pads_von(lade(PRETTY, FP_J2))

        # ------------------------------------------------------------------ J2 gegen S1
        kopf("J2 – Pads gegen Tabelle S1 (Koordinaten 1:1, Ursprung linke obere Modulecke)")
        for i in range(6):
            for nr, yk, reihe, namen in ((1 + i, S1_K2_Y, "K2", S1_NAMEN_K2), (7 + i, S1_K1_Y, "K1", S1_NAMEN_K1)):
                x, y = j2[nr][0], j2[nr][1]
                pruef("Pad %d = Modul-%s-%d (%s) x" % (nr, reihe, i + 1, namen[i]), S1_X[i], x)
                pruef("Pad %d = Modul-%s-%d (%s) y" % (nr, reihe, i + 1, namen[i]), yk, y)
        for name, (sx, sy) in S1_LOECHER.items():
            treffer = [h for h in j2_npth if abs(h[0] - sx) < 0.5 and abs(h[1] - sy) < 0.5]
            if len(treffer) != 1:
                zeilen.append("| %s | vorhanden | fehlt | – | **ABWEICHUNG** |" % name)
                fehler.append(name)
                continue
            hx, hy, hd = treffer[0]
            pruef(name + " x", sx, hx)
            pruef(name + " y", sy, hy)
            pruef(name + " Durchmesser", S1_LOCH_D, hd)
        pruef_text("Anzahl NPTH-Löcher J2", "2", str(len(j2_npth)))

        kopf("J2 – Raster, Reihenabstand, Lochabstand")
        for reihe, nrs in (("K2", range(1, 7)), ("K1", range(7, 13))):
            for a in list(nrs)[:-1]:
                pruef("Raster %s Pad %d→%d" % (reihe, a, a + 1), 2.54, j2[a + 1][0] - j2[a][0])
        for i in range(6):
            pruef("Reihenabstand Pad %d→%d" % (1 + i, 7 + i), 19.00, j2[7 + i][1] - j2[1 + i][1])
        h = sorted(j2_npth)
        pruef("Lochabstand Modul-H2→Modul-H1", 32.00, math.hypot(h[1][0] - h[0][0], h[1][1] - h[0][1]))

        kopf("J2 – Gegenprobe am Soldered-Layout Nr. 3f (relativ zur Modulecke 101,4 | 87,0)")
        board = pcbnew.LoadBoard(modpcb)
        ecke = (101.4, 87.0)
        for fpm in board.GetFootprints():
            ref = fpm.GetReference()
            if ref in ("K1", "K2"):
                basis = 0 if ref == "K2" else 6
                for p in fpm.Pads():
                    n = int(p.GetNumber())
                    pos = p.GetPosition()
                    pruef("Modul-%s-%d x" % (ref, n), mm(pos.x) - ecke[0], j2[basis + n][0])
                    pruef("Modul-%s-%d y" % (ref, n), mm(pos.y) - ecke[1], j2[basis + n][1])
            if ref in ("H1", "H2"):
                pos = fpm.GetPosition()
                sx, sy = mm(pos.x) - ecke[0], mm(pos.y) - ecke[1]
                hx, hy, hd = min(j2_npth, key=lambda t: math.hypot(t[0] - sx, t[1] - sy))
                pruef("Modul-%s x" % ref, sx, hx)
                pruef("Modul-%s y" % ref, sy, hy)

        # ------------------------------------------------------------------ J1 gegen S5 / Seeed
        kopf("J1 – Pads gegen Seeed-Footprint XIAO-ESP32-S3-DIP (Nr. 25), THT-Pads")
        seeed_fp, _ = pads_von(lade(seeed, "XIAO-ESP32-S3-DIP"))
        for nr in range(1, 15):
            pruef("Pad %d (%s) x" % (nr, S5_NAMEN[nr - 1]), seeed_fp[nr][0], j1[nr][0])
            pruef("Pad %d (%s) y" % (nr, S5_NAMEN[nr - 1]), seeed_fp[nr][1], j1[nr][1])

        kopf("J1 – Regeln aus S5: Raster, Reihenabstand, Reihenfolge, USB-Ende")
        for a in range(1, 7):
            pruef("Raster Reihe D0–D6 Pad %d→%d" % (a, a + 1), 2.54, abs(j1[a + 1][0] - j1[a][0]))
        for a in range(8, 14):
            pruef("Raster Reihe D7–5V Pad %d→%d" % (a, a + 1), 2.54, abs(j1[a + 1][0] - j1[a][0]))
        for nr in range(1, 8):
            gegen = 15 - nr
            pruef("Reihenabstand Pad %d (%s)→Pad %d (%s)" % (nr, S5_NAMEN[nr - 1], gegen, S5_NAMEN[gegen - 1]),
                  15.24, abs(j1[gegen][1] - j1[nr][1]))
            pruef("Pad %d gegenüber Pad %d (gleiches x)" % (nr, gegen), j1[nr][0], j1[gegen][0])
        xmax = max(v[0] for v in j1.values())
        pruef("Pad 1 (D0) am USB-Ende (+x)", xmax, j1[1][0])
        pruef("Pad 14 (5V) am USB-Ende (+x)", xmax, j1[14][0])

        # ------------------------------------------------------------------ Pad-Ausführung
        kopf("Pad-Ausführung gegen KiCad-Standard PinSocket_1x0N_P2.54mm_Vertical")
        for name, pads, n in (("J1", j1, 7), ("J2", j2, 6)):
            s1, s2 = std[n][1], std[n][2]
            for nr, (x, y, d, form, gx, gy) in sorted(pads.items()):
                ref = s1 if nr == 1 else s2
                pruef("%s Pad %d Bohrung" % (name, nr), ref[2], d)
                pruef("%s Pad %d Größe x" % (name, nr), ref[4], gx)
                pruef("%s Pad %d Größe y" % (name, nr), ref[5], gy)
                pruef_text("%s Pad %d Form" % (name, nr), str(ref[3]), str(form))
            pruef_text("%s Anzahl Pads" % name, str(2 * n), str(len(pads)))
        pruef_auflegeprobe_stand()
        pruef_kopien()
        pruef_v02()
        pruef_silk_regeln()
        pruef_silk_pad()
        pruef_j2_texte()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    os.makedirs(os.path.join(OUT, "reports"), exist_ok=True)
    n_ok = sum(1 for z in zeilen if z.endswith("| OK |"))
    kopftext = [
        "# Selbstprüfung Bibliotheken CAN_Lernpruefstand (J1, J2, Kopien der Standard-Footprints)",
        "",
        "Erzeugt von `knoten/scripts/check_lib.py` mit KiCad %s (pcbnew.FootprintLoad liest die "
        "erzeugten `.kicad_mod`). Toleranz %.3f mm. Formen: 0 = rund, 1 = rechteckig, 2 = oval (PAD_SHAPE)." % (
            pcbnew.GetBuildVersion(), TOL),
        "",
        "**Ergebnis: %s** – %d Prüfungen bestanden, %d Abweichungen." % (
            "BESTANDEN" if not fehler else "NICHT BESTANDEN", n_ok, len(fehler)),
    ]
    with open(os.path.join(OUT, "reports", "LIBPRUEFUNG.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(kopftext + zeilen) + "\n")
    print("Prüfungen bestanden: %d, Abweichungen: %d" % (n_ok, len(fehler)))
    for f_ in fehler:
        print("  ABWEICHUNG:", f_)
    sys.exit(1 if fehler else 0)


if __name__ == "__main__":
    main()
