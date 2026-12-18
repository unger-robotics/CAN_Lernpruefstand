#!/usr/bin/env python3
"""Stufe 4 CAN-Lernprüfstand: Freerouting-Ergebnis (Specctra-SES) in die platzierte Platine übernehmen,
danach GND-Fläche auf der Unterseite anlegen und füllen.

kicad-cli 10.0.8 kann kein Specctra; der Import läuft über pcbnew.ImportSpecctraSES.
Eingabe:  platzierte Platine aus gen_pcb.py (ohne Leiterbahnen),
          SES-Bezugsstand knoten/reports/freerouting/CAN_Lernpruefstand.ses (oder --ses)
Ausgabe:  knoten/CAN_Lernpruefstand.kicad_pcb (oder --out, z. B. eine Kopie zum Testen)
Nachweis im Lauf: Bauteile vor/nach dem Import gleich (Lage, Drehung, Seite, Pads), Leiterbahnen vorhanden,
Durchkontaktierungen 0,9/0,4 mm.
Aufruf (KiCad-Python): $KPY knoten/scripts/gen_routing.py [--in PCB] [--ses SES] [--out PCB]
Exit 0 = ok, 1 = Import liefert ein abweichendes Ergebnis, 3 = Eingabe fehlt oder Import schlägt fehl.
"""
import argparse
import os
import sys

import pcbnew

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HIER)
PCB = os.path.join(OUT, "CAN_Lernpruefstand.kicad_pcb")
SES = os.path.join(OUT, "reports", "freerouting", "CAN_Lernpruefstand.ses")
KIID_SEED = 0x43414E34                    # "CAN4"

# GND-Fläche auf der Unterseite (Festlegung Nutzer 14.11.2026; Stufe 4 Teil C)
GND = "GND"
FL_ABSTAND = 0.25                         # = Abstand der Netzklassen (Nutzer, Teil B)
FL_MIN_BREITE = 0.25                      # kleinste Stegbreite der Fläche = kleinste Leiterbahnbreite (Teil B)
WAERME_SPALT = 0.50                       # Annahme: Wärmefalle, Spalt Pad–Fläche (KiCad-Standard 0,5 mm)
WAERME_STEG = 0.50                        # Annahme: Wärmefalle, Stegbreite = Versorgungsbreite 0,5 mm
VIA_D, VIA_B = 0.90, 0.40                 # Nutzer 14.11.2026, Entscheidung 4


def mm(v):
    return int(round(v * 1e6))


def bauteil_stand(board):
    st = {}
    for fp in board.GetFootprints():
        pads = sorted((p.GetNumber(), p.GetPosition().x, p.GetPosition().y, p.GetSize().x, p.GetSize().y,
                       p.GetDrillSize().x, p.GetNetname()) for p in fp.Pads())
        st[fp.GetReference()] = (fp.GetFPIDAsString(), fp.GetPosition().x, fp.GetPosition().y,
                                 fp.GetOrientationDegrees(), fp.GetLayer(), tuple(pads))
    return st


def umriss(board):
    bb = None
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts:
            for p in (d.GetStart(), d.GetEnd()):
                bb = (p.x, p.y, p.x, p.y) if bb is None else (min(bb[0], p.x), min(bb[1], p.y),
                                                               max(bb[2], p.x), max(bb[3], p.y))
    return bb


def gnd_flaeche(board):
    ni = board.FindNet(GND)
    if ni is None:
        raise SystemExit("Netz GND fehlt")
    x1, y1, x2, y2 = umriss(board)
    z = pcbnew.ZONE(board)
    z.SetZoneName("GND_unten")
    z.SetLayer(pcbnew.B_Cu)
    z.SetNet(ni)
    z.SetLocalClearance(mm(FL_ABSTAND))
    z.SetMinThickness(mm(FL_MIN_BREITE))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(WAERME_SPALT))
    z.SetThermalReliefSpokeWidth(mm(WAERME_STEG))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)   # keine Kupferinseln ohne Anschluss
    z.SetFillMode(pcbnew.ZONE_FILL_MODE_POLYGONS)
    z.SetAssignedPriority(0)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):         # Umriss; Kantenabstand hält der Füller ein
        ol.Append(x, y)
    board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    return z


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", default=PCB)
    ap.add_argument("--ses", default=SES)
    ap.add_argument("--out", default=PCB)
    a = ap.parse_args()
    for p in (a.inp, a.ses):
        if not os.path.exists(p):
            print("FEHLER: Eingabe fehlt:", p)
            return 3
    pcbnew.KIID.SeedGenerator(KIID_SEED)
    pro = os.path.splitext(a.out)[0] + ".kicad_pro"
    pro_vorher = open(pro, "rb").read() if os.path.exists(pro) else None

    board = pcbnew.LoadBoard(a.inp)
    if len(board.GetTracks()) or any(not z.GetIsRuleArea() for z in board.Zones()):
        print("FEHLER: Eingangsplatine ist nicht unverlegt (zuerst gen_pcb.py)")
        return 3
    vorher = bauteil_stand(board)
    if not pcbnew.ImportSpecctraSES(board, a.ses):
        print("FEHLER: ImportSpecctraSES fehlgeschlagen:", a.ses)
        return 3
    nachher = bauteil_stand(board)
    fehler = []
    geaendert = sorted(r for r in vorher if vorher[r] != nachher.get(r))
    if geaendert or set(vorher) != set(nachher):
        fehler.append("Bauteile durch den SES-Import verändert: %s" % (geaendert or sorted(set(vorher) ^ set(nachher))))
    bahnen = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
    vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
    if not bahnen:
        fehler.append("keine Leiterbahnen nach dem Import")
    falsch = [v for v in vias if v.GetWidth(pcbnew.F_Cu) != mm(VIA_D) or v.GetDrillValue() != mm(VIA_B)]
    if falsch:
        fehler.append("%d Durchkontaktierungen nicht %.1f/%.1f mm" % (len(falsch), VIA_D, VIA_B))

    gnd_flaeche(board)
    tb = board.GetTitleBlock()
    tb.SetComment(0, "Stufe 4: Routing (Freerouting-SES), GND-Fläche unten; gen_pcb.py + gen_routing.py")
    pcbnew.SaveBoard(a.out, board)
    if pro_vorher is not None:                 # SaveBoard schreibt die Projektdatei neu: Stand aus gen_lib/gen_pcb
        with open(pro, "wb") as fh:
            fh.write(pro_vorher)
    print("SES-Import: %d Leiterbahnen, %d Durchkontaktierungen, Bauteile unverändert: %s; geschrieben: %s"
          % (len(bahnen), len(vias), "ja" if not geaendert else "NEIN", a.out))
    for f in fehler:
        print("  Abweichung:", f)
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
