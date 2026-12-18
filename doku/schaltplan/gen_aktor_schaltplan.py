"""Schaltplan der Aktorplatine als SVG (1920 x 1580, natives SVG, editierbarer Text).

Aufruf:  python3 gen_aktor_schaltplan.py <ausgabe.svg>

Aendern: Bauteilwerte stehen in den Aufrufen res_h/res_v/cap_v/diode_h, die Lage in den
Konstanten unten. Jedes Bauteil ist eine Gruppe <g id="R21" data-wert="...">, jedes Netz ein
Pfad mit id "n-...". Farben und Schriften stehen im <style>-Block.
Stand: Entwurf. Alle Typen und Bauteilwerte sind Annahmen bis zum Beleg in Stufe 1.
"""
from leitungen import add_register
import sys, json, html

OUT = sys.argv[1]
W, H = 1920, 1580
FH = "Oswald, 'DejaVu Sans Condensed', 'Arial Narrow', sans-serif"
FM = "'JetBrains Mono', 'DejaVu Sans Mono', Consolas, monospace"
FT = "'DejaVu Sans', Arial, sans-serif"

# x-Lage der linken Halbbruecke; die rechte liegt gespiegelt an XM
XM = 1230                 # Spiegelachse (Mitte der Last)
XV = 710                  # Stuetzkondensator am Treiber
XI1, XI2 = 730, 850       # Treiber, linke und rechte Kante
XC = (XI1 + XI2) // 2
XG = 910                  # Mitte der Gate-Widerstaende
XR = 960                  # Widerstaende Gate nach Source
XQ = 1042                 # Strang der beiden Transistoren
XD = 1160                 # Teiler der Ruecklesung
XT = 1180                 # Klemme des Ausgangs
XK = 1262                 # Kondensator der Ruecklesung
# y-Lage der Bruecke
YP, YH, YA, YL, YG = 260, 410, 560, 710, 840   # +12 V, oberer Transistor, Ausgang, unterer Transistor, GND
YR = 660                  # Abgriff der Ruecklesung

o, teile = [], []
def e(s): return html.escape(str(s), quote=True)
def add(s): o.append(s)
def grp(i, cls=None, **data):
    d = ''.join(f' data-{k}="{e(v)}"' for k, v in data.items())
    add(f'<g id="{i}"' + (f' class="{cls}"' if cls else '') + d + '>')
def end(): add('</g>')
def teil(i, typ, wert):
    teile.append({'id': i, 'typ': typ, 'wert': wert}); grp(i, 'bt', typ=typ, wert=wert)
def raw(d, cls='', i=None):
    add('<path' + (f' id="{i}"' if i else '') + f' class="d {cls}" d="{d}"/>')
def wire(pts, cls='', i=None):
    if len(pts) == 2 and pts[0] == pts[1]: return
    raw('M' + ' L'.join(f'{x:g} {y:g}' for x, y in pts), cls, i)
def dot(x, y, cls=''): add(f'<circle class="p {cls}" cx="{x:g}" cy="{y:g}" r="4.6"/>')
def txt(x, y, s, cls, anchor='start'):
    a = '' if anchor == 'start' else f' text-anchor="{anchor}"'
    add(f'<text class="{cls}" x="{x:g}" y="{y:g}"{a}>{e(s)}</text>')
def gnd(x, y):
    raw(f'M{x-12:g} {y:g} L{x+12:g} {y:g} M{x-8:g} {y+6:g} L{x+8:g} {y+6:g} M{x-4:g} {y+12:g} L{x+4:g} {y+12:g}', 'gnd')

def res_h(i, cx, y, wert, x1, x2, cls=''):
    teil(i, 'Widerstand', wert)
    lo, hi = sorted((x1, x2))
    wire([(lo, y), (cx-30, y)], cls); wire([(cx+30, y), (hi, y)], cls)
    add(f'<rect class="k" x="{cx-30:g}" y="{y-11:g}" width="60" height="22"/>')
    txt(cx, y-19, f'{i} · {wert}', 'bz', 'middle'); end()
def res_v(i, x, y1, y2, wert, cls='', side=1, cy=None):
    teil(i, 'Widerstand', wert)
    cy = cy if cy is not None else (y1+y2)/2
    wire([(x, y1), (x, cy-25)], cls); wire([(x, cy+25), (x, y2)], cls)
    add(f'<rect class="k" x="{x-11:g}" y="{cy-25:g}" width="22" height="50"/>')
    a = 'start' if side > 0 else 'end'
    txt(x+18*side, cy-2, i, 'bz', a); txt(x+18*side, cy+15, wert, 'wt', a); end()
def cap_v(i, x, y1, y2, wert, cls='', side=1, cy=None, polar=False):
    teil(i, 'Kondensator', wert)
    cy = cy if cy is not None else (y1+y2)/2
    wire([(x, y1), (x, cy-5)], cls); wire([(x, cy+5), (x, y2)], cls)
    raw(f'M{x-15:g} {cy-5:g} L{x+15:g} {cy-5:g} M{x-15:g} {cy+5:g} L{x+15:g} {cy+5:g}', 'pl')
    if polar: txt(x+24*(-side), cy-9, '+', 'wt', 'middle')
    a = 'start' if side > 0 else 'end'
    txt(x+22*side, cy-2, i, 'bz', a); txt(x+22*side, cy+15, wert, 'wt', a); end()
def diode_h(i, xa, xk, y, wert, cls=''):
    """Anode bei xa, Kathode bei xk."""
    teil(i, 'Diode', wert)
    s = 1 if xk > xa else -1
    cx = (xa+xk)/2
    wire([(xa, y), (cx-11*s, y)], cls); wire([(cx+11*s, y), (xk, y)], cls)
    add(f'<path class="k" d="M{cx-11*s:g} {y-11:g} L{cx-11*s:g} {y+11:g} L{cx+11*s:g} {y:g} Z"/>')
    raw(f'M{cx+11*s:g} {y-11:g} L{cx+11*s:g} {y+11:g}', 'pl')
    txt(cx, y-19, f'{i} · {wert}', 'bz', 'middle'); end()
def ptc_h(i, cx, y, wert, x1, x2, cls='', typ='Rückstellende Sicherung (PTC)', teilwert=None):
    """Rueckstellende Sicherung (PTC) waagerecht: Rechteck mit Kennlinienstrich, Beschriftung darunter."""
    teil(i, typ, teilwert or wert)
    lo, hi = sorted((x1, x2))
    wire([(lo, y), (cx-30, y)], cls); wire([(cx+30, y), (hi, y)], cls)
    add(f'<rect class="k" x="{cx-30:g}" y="{y-11:g}" width="60" height="22"/>')
    raw(f'M{cx-23:g} {y+15:g} L{cx-13:g} {y+15:g} L{cx+15:g} {y-15:g}', 'fein')
    txt(cx, y+32, f'{i} · {wert}', 'bz', 'middle'); end()
def diode_v(i, x, ya, yk, wert, cls='', side=-1):
    """Senkrechte Diode: Anode bei ya, Kathode bei yk."""
    teil(i, 'Diode', wert)
    s = 1 if yk > ya else -1
    cy = (ya+yk)/2
    wire([(x, ya), (x, cy-11*s)], cls); wire([(x, cy+11*s), (x, yk)], cls)
    add(f'<path class="k" d="M{x-11:g} {cy-11*s:g} L{x+11:g} {cy-11*s:g} L{x:g} {cy+11*s:g} Z"/>')
    raw(f'M{x-11:g} {cy+11*s:g} L{x+11:g} {cy+11*s:g}', 'pl')
    a = 'start' if side > 0 else 'end'
    txt(x+20*side, cy-2, i, 'bz', a); txt(x+20*side, cy+15, wert, 'wt', a); end()
def mosfet(i, x, y, m, kanal, typ):
    """Leistungs-MOSFET, Gate bei (x-60m, y). kanal 'N': Drain oben, Source unten.
    kanal 'P': Source oben, Drain unten. Anschluesse bei (x, y-50) und (x, y+50)."""
    teil(i, f'{kanal}-Kanal-MOSFET', typ)
    xc, xg, xd = x-22*m, x-30*m, x+22*m
    wire([(x-60*m, y), (xg, y)])
    raw(f'M{xg:g} {y-22:g} L{xg:g} {y+22:g} M{xc:g} {y-26:g} L{xc:g} {y-14:g} M{xc:g} {y-6:g} L{xc:g} {y+6:g} M{xc:g} {y+14:g} L{xc:g} {y+26:g}', 'pl')
    wire([(xc, y-20), (x, y-20), (x, y-50)]); wire([(xc, y+20), (x, y+20), (x, y+50)])
    if kanal == 'N':
        wire([(xc, y), (x, y), (x, y+20)])
        add(f'<path class="pf" d="M{xc+3*m:g} {y:g} L{xc+13*m:g} {y-5:g} L{xc+13*m:g} {y+5:g} Z"/>')
    else:
        wire([(xc, y), (x, y), (x, y-20)])
        add(f'<path class="pf" d="M{xc+14*m:g} {y:g} L{xc+4*m:g} {y-5:g} L{xc+4*m:g} {y+5:g} Z"/>')
    raw(f'M{x:g} {y-38:g} L{xd:g} {y-38:g} L{xd:g} {y-7:g} M{xd:g} {y+7:g} L{xd:g} {y+38:g} L{x:g} {y+38:g} M{xd-7:g} {y-7:g} L{xd+7:g} {y-7:g}', 'dd')
    add(f'<path class="kd" d="M{xd-7:g} {y+7:g} L{xd+7:g} {y+7:g} L{xd:g} {y-7:g} Z"/>')
    a = 'start' if m > 0 else 'end'
    txt(x+40*m, y-4, i, 'bz', a); txt(x+40*m, y+13, typ, 'wt', a)
    end()
def npn(i, x, y, typ='BC337', cls='sig'):
    """NPN-Transistor: Kollektor (x, y-25), Emitter (x, y+25), Basis (x-40, y)."""
    teil(i, 'NPN-Transistor', typ)
    wire([(x-40, y), (x-14, y)], cls)
    raw(f'M{x-14:g} {y-14:g} L{x-14:g} {y+14:g}', 'pl')
    wire([(x-14, y-6), (x, y-18), (x, y-25)]); wire([(x-14, y+6), (x, y+18), (x, y+25)])
    add(f'<path class="pf" d="M{x-1:g} {y+17.1:g} L{x-10.4:g} {y+14.3:g} L{x-5.2:g} {y+8.3:g} Z"/>')
    txt(x+18, y-2, i, 'bz'); txt(x+18, y+15, typ, 'wt'); end()
def fw(s): return 8.6*len(s)+18
def flag_r(x, y, s, cls):
    """Fahne mit Spitze rechts; flache Seite bei x. Liefert x der Spitze."""
    w = fw(s)
    add(f'<path class="f {cls}" d="M{x:g} {y-13:g} L{x+w:g} {y-13:g} L{x+w+12:g} {y:g} L{x+w:g} {y+13:g} L{x:g} {y+13:g} Z"/>')
    txt(x+w/2+2, y+5, s, 'fl', 'middle'); return x+w+12
def flag_l(xt, y, s, cls):
    """Fahne mit Spitze links bei xt."""
    w = fw(s)
    add(f'<path class="f {cls}" d="M{xt:g} {y:g} L{xt+12:g} {y-13:g} L{xt+12+w:g} {y-13:g} L{xt+12+w:g} {y+13:g} L{xt+12:g} {y+13:g} Z"/>')
    txt(xt+12+w/2-2, y+5, s, 'fl', 'middle')
def term(x, y, s, cls, dy=-18):
    add(f'<circle class="k {cls}" cx="{x:g}" cy="{y:g}" r="7.5"/>'); txt(x, y+dy, s, 'tm '+cls, 'middle')

# ---------------------------------------------------------------- Kopf
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="titel beschreibung" version="1.1" style="display:block;width:100%;height:auto;max-width:100%">')
add('<title id="titel">CAN-Lernprüfstand: Schaltplan der Aktorplatine, H-Brücke aus zwei IRF4905 und zwei IRLZ44N mit Treibern TC4428, Relais K21 für die H4</title>')
add('<desc id="beschreibung">Funktionsschaltbild, Entwurf vom 21.11.2026. Zwei Halbbrücken A und B: oben je ein P-Kanal-MOSFET IRF4905 an +12 V, unten je ein N-Kanal-MOSFET IRLZ44N an Masse. Je Halbbrücke ein Treiber TC4428: Ausgang A invertiert und steuert den oberen, Ausgang B den unteren Transistor. RECHTS (D4) schaltet Q21 und Q24, LINKS (D5) schaltet Q23 und Q22. Die Transistoren Q26 und Q27 verriegeln beide Signale gegeneinander. Das Relais K21 (Schließer, an D7 über Q25) schaltet +12 V auf die Klemme 87 für die H4-Lampe. Rücklesung von Ausgang A an D6. Anforderung: Brücke und H4 laufen über J22, zusammen bis 8 A Dauerlast, F21 hat 10 A; die Packgrenze von 8 A gilt für J22 und den Eingang von U14 zusammen, J22 also höchstens etwa 6,7 A bei voll belastetem U14; X21 führt nur Steuerleitungen und Daten. Einen Bremszustand gibt es nicht: Sind beide Signale gleich, sperren alle vier MOSFET und der Motor läuft aus. Masseschutz: Der Laststrom fließt über J22 − zurück; die Bezugsader X21 Pin 9 liegt über die rückstellende Sicherung F22 (PTC, Haltestrom 0,1 A) an der Masse der Platine. Versorgung aus einem Akku mit 12 V über eine Sicherung mit 10 A; Akku, BMS und Sicherung stehen im Plan CAN-Lernpruefstand-Akku-BMS-Schaltplan.svg. Alle Typen und Bauteilwerte sind Annahmen.</desc>')
add('__META__')
add(f'''<style>
  .bg{{fill:#F2F6FA}} .karte{{fill:#FFFFFF;stroke:#C9D5E2;stroke-width:1.5}} .block{{fill:none;stroke:#5C6E82;stroke-width:1.5;stroke-dasharray:6 5}}
  .stk{{fill:#F2F6FA;stroke:#C9D5E2;stroke-width:1.5}} .relais{{fill:none;stroke:#5C6E82;stroke-width:1.5;stroke-dasharray:10 4 2 4}}
  .d{{fill:none;stroke:#1A2430;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}}
  .d.plus{{stroke:#C21E3C}} .d.gnd{{stroke:#5C6E82}} .d.a{{stroke:#C25E0F}} .d.b{{stroke:#0B8A3E}} .d.sig{{stroke:#007A99}}
  .d.ext{{stroke:#5C6E82;stroke-dasharray:7 6}} .d.pl{{stroke-width:3.2}} .d.dd{{stroke:#5C6E82;stroke-width:1.6}} .d.fein{{stroke-width:1.2}}
  .d.mech{{stroke:#5C6E82;stroke-width:1.6;stroke-dasharray:4 4}}
  .k{{fill:#FFFFFF;stroke:#1A2430;stroke-width:2.6;stroke-linejoin:round}} .k.a{{stroke:#C25E0F}} .k.b{{stroke:#0B8A3E}} .k.plus{{stroke:#C21E3C}} .k.gnd{{stroke:#5C6E82}}
  .k.ext{{stroke:#5C6E82;stroke-dasharray:7 6}}
  .kd{{fill:#FFFFFF;stroke:#5C6E82;stroke-width:1.6;stroke-linejoin:round}} .ic{{fill:#F2F6FA;stroke:#1A2430;stroke-width:2.6}}
  .p{{fill:#1A2430}} .p.plus{{fill:#C21E3C}} .p.gnd{{fill:#5C6E82}} .p.a{{fill:#C25E0F}} .p.b{{fill:#0B8A3E}} .p.sig{{fill:#007A99}} .pf{{fill:#1A2430}}
  .f{{stroke:none}} .f.sig{{fill:#007A99}} .f.plus{{fill:#C21E3C}} .marke{{fill:#007A99}}
  text{{font-family:{FM};fill:#1A2430}}
  .kl{{font-size:12px}} .bz{{font-size:14px;font-weight:700}} .wt{{font-size:14px;fill:#5C6E82}} .pn{{font-size:13px}} .nr{{font-size:11px;fill:#5C6E82}}
  .fl{{font-size:14px;font-weight:700;fill:#FFFFFF}} .tm{{font-size:20px;font-weight:700}} .tm.a{{fill:#C25E0F}} .tm.b{{fill:#0B8A3E}} .tm.plus{{fill:#C21E3C}} .tm.gnd{{fill:#5C6E82}}
  .kick{{font-family:{FH};font-size:15px;font-weight:700;letter-spacing:1.6px;fill:#5C6E82}}
  .h1{{font-family:{FH};font-size:46px;font-weight:700;fill:#0B131E}} .h2{{font-family:{FH};font-size:21px;font-weight:700;fill:#007A99;letter-spacing:1px}}
  .sub{{font-family:{FT};font-size:21px;fill:#5C6E82}} .tx{{font-family:{FT};font-size:15px}} .txm{{font-family:{FT};font-size:14px;fill:#5C6E82}}
  .icn{{font-family:{FH};font-size:24px;font-weight:700;fill:#0B131E}} .icn.klein{{font-size:18px}} .th{{font-size:14px;font-weight:700;fill:#5C6E82}} .td{{font-size:15px}}
  .rail{{font-size:17px;font-weight:700}} .rail.plus{{fill:#C21E3C}} .rail.gnd{{fill:#5C6E82}}
</style>''')
add(f'<rect class="bg" x="0" y="0" width="{W}" height="{H}"/>')

grp('kopf')
add('<rect class="marke" x="64" y="38" width="46" height="5" rx="2.5"/>')
txt(124, 47, 'SCHALTPLAN · ENTWURF', 'kick')
txt(64, 106, 'CAN-Lernprüfstand · Aktorplatine', 'h1')
txt(64, 142, 'H-Brücke aus zwei IRF4905 und zwei IRLZ44N · Treiber TC4428 · Relais K21 als Schließer für die H4', 'sub')
add('<rect class="karte" x="1548" y="46" width="324" height="78" rx="14"/>')
txt(1710, 79, 'ENTWURF · NICHT FREIGEGEBEN', 'kick', 'middle')
txt(1710, 105, 'Typen und Werte sind Annahmen', 'txm', 'middle')
end()

add('<rect class="karte" x="48" y="168" width="1824" height="832" rx="18"/>')
grp('schaltung')

# ---------------------------------------------------------------- Versorgung und Relais
# Darstellung wie im Kfz-Stromlaufplan: Klemme 30 oben, Klemme 31 unten, Strom von oben nach unten.
grp('versorgung-relais')
txt(72, 208, 'VERSORGUNG · RELAIS FÜR DIE H4', 'kick')
Y31 = 525                                     # Linie Klemme 31
XCB, XDI, X86, X30 = 200, 262, 384, 474       # Stuetzkondensator, Freilaufdiode, Spule, Kontakt
term(88, YP, 'J22 +', 'plus', dy=27)
# F21 sitzt nicht auf der Platine, sondern direkt am Akku (siehe Plan Akku und BMS)
txt(150, YP-14, 'P_LOAD', 'txm', 'middle')
# Klemme 30: eine gerade Linie von J22 + bis zur rechten Halbbruecke
wire([(95.5, YP), (2*XM-XV, YP)], 'plus', 'n-plus-schiene')
for x in (XCB, XDI, X86, X30): dot(x, YP, 'plus')
txt(232, YP-16, '30 · +12 V', 'rail plus')
cap_v('C23', XCB, YP, YP+82, '470 µF', '', side=-1, cy=YP+42, polar=True); gnd(XCB, YP+82)
# Klemme 31
term(88, Y31, 'J22 −', 'gnd')
wire([(95.5, Y31), (575, Y31), (575, Y31+6)], 'gnd', 'n-31'); gnd(575, Y31+6)
txt(590, Y31-10, '31 · GND', 'rail gnd', 'end')
# Relais K21: Spule links (86 oben, 85 unten), Schliesser rechts (30 oben, 87 unten)
teil('K21', 'Relais', 'Hella 4RA 933 791-061, Schließer 12 V / 40 A, Spule 86,1 Ω gemessen (Datenblatt 85 bis 95 Ω), zieht bei 8 V an')
add('<rect class="relais" x="348" y="300" width="170" height="104" rx="4"/>')
txt(526, 334, 'K21', 'bz'); txt(526, 351, 'Hella 4RA 933 791-061', 'wt'); txt(526, 368, '12 V / 40 A', 'wt'); txt(526, 385, 'Spule 86,1 Ω', 'wt')
wire([(X86, YP), (X86, 337)], 'plus')
add(f'<rect class="k" x="{X86-28}" y="337" width="56" height="30"/>'); raw(f'M{X86-20} 363 L{X86+20} 341')
wire([(X86, 367), (X86, 404)])
wire([(X30, YP), (X30, 334)], 'plus')
wire([(X30, 372), (X30-14, 336)], 'plus'); wire([(X30, 372), (X30, 404)], 'plus')
raw(f'M{X86+28} 352 L{X30-8} 352', 'mech')
txt(X86+6, 292, '86 (1)', 'kl'); txt(X30+6, 292, '30 (3)', 'kl')
txt(X86+6, 418, '85 (2)', 'kl'); txt(X30+6, 418, '87 (5)', 'kl')
end()
# Arbeitsstromkreis: 30 - Kontakt - 87 - H4 - 31
wire([(X30, 404), (X30, 438.5)], 'plus', 'n-87')
term(X30, 446, '', 'plus'); txt(X30+20, 453, '87 · J24', 'tm plus')
grp('last-H4')
wire([(X30, 453.5), (X30, 469)], 'ext'); wire([(X30, 499), (X30, Y31)], 'ext')
add(f'<circle class="k ext" cx="{X30}" cy="484" r="15"/>')
raw(f'M{X30-10.6:g} 473.4 L{X30+10.6:g} 494.6 M{X30-10.6:g} 494.6 L{X30+10.6:g} 473.4', 'dd')
txt(X30+22, 489, 'H4, 55 W', 'txm')
end()
dot(X30, Y31, 'gnd')
# Steuerstromkreis: 30 - 86 - Spule - 85 - Q25 - 31, Freilaufdiode ueber der Spule
wire([(X86, 404), (X86, 436)], '', 'n-85'); dot(X86, 428)
diode_v('D21', XDI, 428, YP, '1N4007', side=1)
wire([(XDI, YP), (XDI, (428+YP)/2-11)], 'plus')
wire([(XDI, 428), (X86, 428)])
npn('Q25', X86, 461)
wire([(X86, 486), (X86, Y31)], 'gnd'); dot(X86, Y31, 'gnd')
t = flag_r(96, 461, 'RELAIS', 'sig')
res_h('R38', 215, 461, '100 Ω', t, 300, 'sig'); dot(300, 461, 'sig')
wire([(300, 461), (X86-40, 461)], 'sig')
res_v('R31', 300, 461, Y31, '4,7 kΩ', '', side=-1, cy=493); dot(300, Y31, 'gnd')
end()

# ---------------------------------------------------------------- Stecker X21 und Verriegelung
grp('stecker-X21-verriegelung')
txt(72, 566, 'X21 · 2×5 WIE J5 · 1, 2, 7, 8 FREI · VERRIEGELUNG', 'kick')
add('<rect class="stk" x="80" y="590" width="96" height="388" rx="8"/>')
def pin(nr, name, y):
    txt(92, y+5, str(nr), 'bz'); txt(124, y+5, name, 'pn')
    wire([(176, y), (181.5, y)], 'gnd fein'); add(f'<circle class="k" cx="188" cy="{y:g}" r="6.5"/>')
def stufe(y, pinnr, name, rpd, rs, q, rb, andere, aus):
    """Eingang mit Widerstand nach Masse, Schutzwiderstand und Verriegelungstransistor."""
    pin(pinnr, name, y)
    wire([(194.5, y), (226, y)], 'sig'); dot(226, y, 'sig')
    res_v(rpd, 226, y, y+78, '10 kΩ', '', side=1, cy=y+42); gnd(226, y+78)
    res_h(rs, 330, y, '1 kΩ', 226, 470, 'sig'); dot(470, y, 'sig')
    wire([(470, y), (540, y)], 'sig', f'n-{aus}'); flag_r(540, y, aus, 'sig')
    wire([(470, y), (470, y+27)])
    npn(q, 470, y+52)
    wire([(470, y+77), (470, y+83)], 'gnd'); gnd(470, y+83)
    t = flag_r(348-fw(andere)-12, y+52, andere, 'sig')
    res_h(rb, 386, y+52, '10 kΩ', t, 430, 'sig')
stufe(618, 3, 'D4', 'R29', 'R34', 'Q26', 'R36', 'D5', 'RE')
stufe(748, 4, 'D5', 'R30', 'R35', 'Q27', 'R37', 'D4', 'LI')
pin(5, 'D6', 872)
res_h('R40', 262, 872, '1 kΩ', 194.5, 320, 'sig'); dot(320, 872, 'sig')
wire([(320, 872), (340, 872)], 'sig'); flag_l(340, 872, 'RÜCK', 'sig')
pin(6, 'D7', 902); wire([(194.5, 902), (208, 902)], 'sig'); flag_r(208, 902, 'RELAIS', 'sig')
pin(10, '3V3', 932); wire([(194.5, 932), (320, 932)], '', 'n-3V3')
res_v('R39', 320, 872, 932, '10 kΩ', '', side=1, cy=902)
pin(9, 'GND', 962)
# Masseschutz: Die Bezugsader X21/9 liegt ueber F22 an der Masse der Platine. Der Laststrom fliesst ueber J22 - zurueck.
ptc_h('F22', 262, 962, 'PTC 0,1 A', 194.5, 344, 'gnd',
      teilwert='Haltestrom 0,1 A, Auslösestrom 0,2 A, mind. 30 V, z. B. Bourns MF-R010; in der Bezugsader X21 Pin 9 (Vorschlag)')
wire([(344, 962), (344, 968)], 'gnd'); gnd(344, 968)
txt(366, 967, 'Bezug · kein Laststrom', 'txm')
end()

# ---------------------------------------------------------------- Halbbruecke
def halbbruecke(name, m, n, sig_a, sig_b):
    """m = +1 links (A), m = -1 rechts gespiegelt (B). sig_a an IN A (oberer Transistor), sig_b an IN B."""
    X = (lambda x: x) if m > 0 else (lambda x: 2*XM - x)
    netz = 'a' if m > 0 else 'b'
    a_in, a_out = ('start', 'end') if m > 0 else ('end', 'start')
    grp(f'halbbruecke-{name}')
    txt(X(XI1), 222, f'HALBBRÜCKE {name}', 'h2', a_in)
    # Treiber
    teil(n['U'], 'MOSFET-Treiber', 'TC4428, DIP-8')
    add(f'<rect class="ic" x="{min(X(XI1), X(XI2)):g}" y="330" width="{XI2-XI1:g}" height="460" rx="8"/>')
    txt(X(XC), 552, 'TC4428', 'icn', 'middle'); txt(X(XC), 576, n['U'], 'bz', 'middle')
    txt(X(XC), 600, 'Pin 1, 8 frei', 'nr', 'middle')
    for nm, nr, y in (('IN A', 2, YH), ('IN B', 4, YL)):
        txt(X(XI1+10), y+5, nm, 'pn', a_in); txt(X(XI1-8), y-8, str(nr), 'nr', a_out)
    for nm, nr, y in (('OUT A', 7, YH), ('OUT B', 5, YL)):
        txt(X(XI2-10), y+5, nm, 'pn', a_out); txt(X(XI2+14), y+17, str(nr), 'nr', a_in)
    txt(X(XC), 352, 'VDD', 'pn', 'middle'); txt(X(XC+8), 322, '6', 'nr', a_in)
    txt(X(XC), 780, 'GND', 'pn', 'middle'); txt(X(XC+8), 808, '3', 'nr', a_in)
    end()
    # Versorgung des Treibers
    wire([(X(XC), 330), (X(XC), YP)], 'plus'); dot(X(XC), YP, 'plus')
    if m > 0: dot(XV, YP, 'plus')
    cap_v(n['Cv'], X(XV), YP, YP+70, '100 nF', '', side=-m, cy=YP+36); gnd(X(XV), YP+70)
    wire([(X(XC), 790), (X(XC), YG)], 'gnd')
    # Eingaenge
    for y, s in ((YH, sig_a), (YL, sig_b)):
        if m > 0:
            t = flag_r(XI1-22-fw(s)-12, y, s, 'sig'); wire([(t, y), (XI1, y)], 'sig')
        else:
            wire([(X(XI1), y), (X(XI1)+22, y)], 'sig'); flag_l(X(XI1)+22, y, s, 'sig')
    # oberer Transistor, P-Kanal: Ausgang A des Treibers invertiert
    add(f'<circle class="k" cx="{X(XI2+5):g}" cy="{YH}" r="5"/>')
    wire([(X(XI2+10), YH), (X(XG-30), YH)], '', f'n-G-{n["Qh"]}')
    res_h(n['Rgh'], X(XG), YH, '33 Ω', X(XG-30), X(XR)); dot(X(XR), YH)
    wire([(X(XR), YH), (X(XQ-60), YH)])
    res_v(n['Rsh'], X(XR), YP, YH, '10 kΩ', '', side=m, cy=(YP+YH)/2); dot(X(XR), YP, 'plus')
    mosfet(n['Qh'], X(XQ), YH, m, 'P', 'IRF4905')
    wire([(X(XQ), YH-50), (X(XQ), YP)], 'plus'); dot(X(XQ), YP, 'plus')
    # unterer Transistor, N-Kanal
    wire([(X(XI2), YL), (X(XG-30), YL)], '', f'n-G-{n["Ql"]}')
    res_h(n['Rgl'], X(XG), YL, '33 Ω', X(XG-30), X(XR)); dot(X(XR), YL)
    wire([(X(XR), YL), (X(XQ-60), YL)])
    res_v(n['Rsl'], X(XR), YL, YG, '10 kΩ', '', side=m, cy=775)
    mosfet(n['Ql'], X(XQ), YL, m, 'N', 'IRLZ44N')
    wire([(X(XQ), YL+50), (X(XQ), YG)], 'gnd')
    # Strang und Ausgang
    wire([(X(XQ), YH+50), (X(XQ), YL-50)], netz); dot(X(XQ), YA, netz)
    wire([(X(XQ), YA), (X(XT), YA)], netz, f'n-Ausgang-{name}')
    term(X(XT), YA, name, netz)
    end()

halbbruecke('A', +1, dict(U='U21', Cv='C21', Rgh='R21', Rsh='R25', Rgl='R22', Rsl='R26', Qh='Q21', Ql='Q22'), 'RE', 'LI')
halbbruecke('B', -1, dict(U='U22', Cv='C22', Rgh='R23', Rsh='R27', Rgl='R24', Rsl='R28', Qh='Q23', Ql='Q24'), 'LI', 'RE')

# ---------------------------------------------------------------- Schienen und Klemmen
grp('schienen')
txt(XM, YP-14, '+12 V', 'rail plus', 'middle')
wire([(XC, YG), (2*XM-XC, YG)], 'gnd', 'n-GND-schiene')
for x in (XR, XQ, XD, 1205, 1300, 2*XM-XQ, 2*XM-XR, XM): dot(x, YG, 'gnd')
# Massesymbol der Bruecke unter der Schienenmitte, Beschriftung daneben
wire([(XM, YG), (XM, YG+12)], 'gnd'); gnd(XM, YG+12)
txt(XM+22, YG+26, 'GND', 'rail gnd')
end()

# ---------------------------------------------------------------- Last
grp('last')
wire([(XT+8, YA), (XM-30, YA)], 'ext'); wire([(XM+30, YA), (2*XM-XT-8, YA)], 'ext')
add(f'<circle class="k ext" cx="{XM}" cy="{YA}" r="30"/>'); txt(XM, YA+7, 'M', 'tm gnd', 'middle')
txt(XM, YA-76, 'J22 bis 8 A Dauerlast · Brücke + H4', 'bz', 'middle')
txt(XM, YA-54, 'J23: Motor, LED-Streifen über D22 oder 21-W-Lampe', 'txm', 'middle')
teil('D22', 'Schottky-Diode', '1N5819, in Reihe am LED-Streifen: Anode an J23-A, Kathode an Streifen +'); end()
end()

# ---------------------------------------------------------------- Ruecklesung
# Q28 schaltet ab etwa 3,1 V am Ausgang A durch und zieht RUECK nach Masse (invertiert).
XQ8, XC8 = 1300, 1205
grp('ruecklesung')
dot(XD, YA, 'a')
res_v('R32', XD, YA, YR, '56 kΩ', 'sig', side=-1, cy=(YA+YR)/2)
dot(XD, YR, 'sig')
res_v('R33', XD, YR, YG, '15 kΩ', 'sig', side=-1, cy=750)
wire([(XD, YR), (XQ8-40, YR)], 'sig', 'n-Q28-Basis'); dot(XC8, YR, 'sig')
cap_v('C24', XC8, YR, YG, '100 nF', 'sig', side=1, cy=750)
npn('Q28', XQ8, YR)
wire([(XQ8, YR+25), (XQ8, YG)], 'gnd')
wire([(XQ8, YR-25), (XQ8, 620), (XQ8+20, 620)], 'sig', 'n-RUECK'); flag_r(XQ8+20, 620, 'RÜCK', 'sig')
end()

# ---------------------------------------------------------------- Legende
grp('legende')
for x, cls, s in ((640, 'plus', '+12 V · Klemme 30'), (860, 'gnd', 'GND · Klemme 31'), (1070, 'a', 'Ausgang A'), (1230, 'b', 'Ausgang B'), (1390, 'sig', 'Steuersignal')):
    wire([(x, 950), (x+36, 950)], cls); txt(x+46, 955, s, 'txm')
end()
end()  # schaltung

# ---------------------------------------------------------------- Lasten
def tabelle(x0, y0, cols, kopf, zeilen, x1):
    for x, s in zip(cols, kopf): txt(x, y0, s, 'th')
    raw(f'M{x0:g} {y0+9:g} L{x1:g} {y0+9:g}', 'gnd fein')
    for r, row in enumerate(zeilen):
        for x, s in zip(cols, row): txt(x, y0+32+r*25, s, 'td')
add('<rect class="karte" x="48" y="1016" width="592" height="238" rx="18"/>')
grp('lasten')
txt(76, 1052, 'LASTEN', 'h2')
tabelle(76, 1084, (76, 300, 456), ('Last', 'Anschluss', 'Signal'),
        (('Motor 2619 S 012 SR', 'J23: A und B', 'RECHTS/LINKS, PWM'),
         ('LED-Streifen über D22', 'J23: A + und B −', 'RECHTS, PWM'),
         ('Lampe 21 W', 'J23: A und B', 'RECHTS, PWM'),
         ('H4, 55 W', 'J24: 87, Masse', 'RELAIS')), 612)
txt(76, 1218, 'An J23 nur eine Last. D22 1N5819 sperrt den Streifen bei LINKS.', 'txm')
txt(76, 1238, 'J22 höchstens 8 A, mit U14 voll nur 6,7 A: Brücke 3,4 bzw. 2,1 A.', 'txm')
end()

# ---------------------------------------------------------------- Zustaende
add('<rect class="karte" x="656" y="1016" width="560" height="238" rx="18"/>')
grp('zustaende')
txt(684, 1052, 'ZUSTÄNDE DER BRÜCKE', 'h2')
tabelle(684, 1084, (684, 764, 834, 944, 1054), ('RECHTS', 'LINKS', 'Ausgang A', 'Ausgang B', 'Wirkung'),
        (('0', '0', 'hochohmig', 'hochohmig', 'alles aus'),
         ('1', '0', '+12 V', 'Masse', 'Rechtslauf'),
         ('0', '1', 'Masse', '+12 V', 'Linkslauf'),
         ('1', '1', 'hochohmig', 'hochohmig', 'verriegelt: aus')), 1188)
txt(684, 1218, 'PWM an RECHTS oder LINKS: 0 bis 100 %, auch Dauer-Plus.', 'txm')
txt(684, 1238, 'Aus ist hochohmig: Der Motor läuft aus. Keine Bremse.', 'txm')
end()

# ---------------------------------------------------------------- Hinweise
add('<rect class="karte" x="1232" y="1016" width="640" height="238" rx="18"/>')
grp('hinweise')
txt(1260, 1052, 'HINWEISE', 'h2')
hin = ('RECHTS schaltet Q21 und Q24, LINKS schaltet Q23 und Q22.',
       'Q26 und Q27 verriegeln: beide Signale zugleich ergibt aus.',
       'Ohne Knoten halten R29, R30 und R31 alles aus.',
       'Richtungswechsel: erst aus, kurze Pause, dann umschalten.',
       'TC4428: OUT A (Pin 7) invertiert, OUT B (Pin 5) nicht (Beleg).',
       'K21 schaltet nur die H4. Die Brücke hängt direkt an +12 V.',
       'Last nur über J22. X21 führt nur Steuerung und Daten (F22).')
for k, s in enumerate(hin):
    y = 1086 + k*25
    add(f'<rect class="marke" x="1260" y="{y-10:g}" width="7" height="7"/>'); txt(1278, y, s, 'tx')
end()

Y3 = 1270
add(f'<rect class="karte" x="48" y="{Y3}" width="852" height="262" rx="18"/>')
grp('akku-bms', ort='außerhalb der Platine', plan='CAN-Lernpruefstand-Akku-BMS-Schaltplan.svg')
txt(76, Y3+36, 'VERSORGUNG · AKKU UND BMS IM EIGENEN PLAN', 'h2')
YA, YB = Y3+96, Y3+168                 # Plus- und Minuszweig
add(f'<rect class="ic" x="90" y="{Y3+66}" width="150" height="132" rx="8"/>')
txt(165, Y3+124, 'Akku 3S', 'icn klein', 'middle'); txt(165, Y3+146, '3 × INR18650-35E', 'nr', 'middle')
txt(165, Y3+162, '9,0 bis 12,6 V', 'nr', 'middle')
wire([(240, YA), (330, YA)], 'plus', 'n-P-plus'); txt(285, YA-10, 'P+', 'pn', 'middle')
add(f'<rect class="k plus" x="330" y="{YA-10}" width="64" height="20"/>'); wire([(330, YA), (394, YA)], 'plus dd')
txt(362, YA-18, 'F21 · 10 A', 'bz', 'middle')
wire([(394, YA), (470, YA)], 'plus', 'n-P-plus-gesichert')
add(f'<rect class="block" x="470" y="{YA-26}" width="180" height="52" rx="8"/>')
txt(560, YA-2, 'Strommessung', 'bz', 'middle'); txt(560, YA+16, 'J41 · Shunt R43 · J42', 'nr', 'middle')
wire([(650, YA), (760.5, YA)], 'plus')
wire([(240, YB), (310, YB)], '', 'n-B-minus'); txt(275, YB-10, 'B−', 'pn', 'middle')
add(f'<rect class="ic" x="310" y="{YB-26}" width="280" height="52" rx="8"/>')
txt(450, YB-1, 'JBD SP04S010A 3S 20 A', 'icn klein', 'middle'); txt(450, YB+17, 'trennt im Minuszweig', 'nr', 'middle')
wire([(590, YB), (760.5, YB)], 'gnd', 'n-P-minus'); txt(675, YB-10, 'P−', 'pn', 'middle')
term(768, YA, 'J22 +', 'plus'); term(768, YB, 'J22 −', 'gnd')
txt(788, YA+5, 'Klemme 30', 'txm'); txt(788, YB+5, 'Klemme 31', 'txm')
txt(76, Y3+224, 'Einzelheiten: CAN-Lernpruefstand-Akku-BMS-Schaltplan.svg', 'tx')
txt(76, Y3+248, 'Masse der Platine ist P−, nie B−. Das BMS schaltet bei 3,0 V je Zelle ab, also bei etwa 9,0 V.', 'txm')
end()

add(f'<rect class="karte" x="916" y="{Y3}" width="956" height="262" rx="18"/>')
grp('akkuzustaende')
txt(944, Y3+36, 'PRÜFUNG BEI DREI AKKUZUSTÄNDEN', 'h2')
tabelle(944, Y3+66, (944, 1210, 1425, 1640), ('Prüfpunkt', 'voll · 12,6 V', 'Nenn · 10,8 V', 'vor BMS-Aus · 9,0 V'),
        (('Relais K21, Spule', '146 mA', '125 mA', '105 mA, Anzug 8 V gem.'),
         ('Q25, Strom/Basisstrom', '26', '22', '19'),
         ('TC4428, 4,5 bis 18 V', 'arbeitet', 'arbeitet', 'arbeitet'),
         ('Gates Q21 bis Q24', 'voll durch', 'voll durch', 'RDS(on) leicht höher'),
         ('Rücklesung ab 3,1 V', 'meldet', 'meldet', 'meldet'),
         ('Motor, Leerlauf', '6200 min⁻¹', '5300 min⁻¹', '4400 min⁻¹'),
         ('LED-Streifen, Lampen', 'wie im Kfz', 'dunkler', 'deutlich dunkler')), 1844)
end()

grp('fuss')
txt(64, H-18, 'Funktionsschaltbild · keine Pinlage auf der Platine · Typen und Werte bis zum Beleg in Stufe 1 Annahme', 'txm')
txt(1856, H-18, f'21.11.2026 · {W} × {H} · SVG', 'txm', 'end')
end()
add('</svg>')

meta = {
  'titel': 'CAN-Lernprüfstand · Aktorplatine · Schaltplan', 'datum': '2026-11-21', 'status': 'entwurf',
  'zeichnung': 'Funktionsschaltbild, natives SVG mit editierbarem Text, erzeugt von gen_aktor_schaltplan.py',
  'netze': {
    '+12 V (Klemme 30)': 'J22 + (vom Akku über F21 und den Shunt R43 der Strommessung am BMS-Knoten), C23, K21 Klemme 30 und 86, Kathode D21, Source Q21, Source Q23, VDD U21, VDD U22, C21, C22, R25, R27, Klemme +12 V',
    '87': 'K21 Klemme 87, Klemme 87 für die H4',
    '85': 'K21 Klemme 85, Anode D21, Kollektor Q25',
    'GND (Klemme 31)': 'J22 −, C23, Source Q22, Source Q24, GND U21, GND U22, Emitter Q25 bis Q27, F22, Klemme GND',
    'Bezug (X21 Pin 9)': 'X21 Pin 9 (GND des Aktorknotens über J5 Pin 9), F22; über F22 an GND (Klemme 31)',
    'Ausgang A': 'Drain Q21, Drain Q22, R32, Klemme A',
    'Ausgang B': 'Drain Q23, Drain Q24, Klemme B',
    'D4 (RECHTS)': 'X21 Pin 3 (D4, GPIO5), R29 nach GND, R34, über R37 an Basis Q27',
    'D5 (LINKS)': 'X21 Pin 4 (D5, GPIO6), R30 nach GND, R35, über R36 an Basis Q26',
    'RE': 'R34, Kollektor Q26, IN A U21 (Q21), IN B U22 (Q24)',
    'LI': 'R35, Kollektor Q27, IN A U22 (Q23), IN B U21 (Q22)',
    'RELAIS': 'X21 Pin 6 (D7, GPIO44), über R8 (330 Ω, Knotenplatine) und R38 (100 Ω) an Basis Q25, R31 von Basis nach GND',
    'Q28 Basis': 'R32 von Ausgang A, R33 und C24 nach GND',
    'RÜCK': 'Kollektor Q28, R39 an 3V3 (X21 Pin 10), über R40 an X21 Pin 5 (D6, GPIO43); invertiert: Ausgang A an ergibt LOW',
    'P+ / P−': 'P+ direkt vom Akku über F21 (10 A) und den Shunt R43 der Strommessung am BMS-Knoten an J22 +; P− vom BMS (trennt im Minuszweig) an J22 −'},
  'versorgung': 'Akku 3S1P, BMS JBD SP04S010A (3S Li-ion, 20 A, seit 21.11.2026 statt Daly R05J), F21, Ladegerät und UART stehen im Plan CAN-Lernpruefstand-Akku-BMS-Schaltplan.svg; das BMS schaltet bei 3,0 V je Zelle ab (Einstellung per App, Werk 2,8 V), also bei etwa 9,0 V; Packgrenze 8 A für J22 und Eingang U14 zusammen',
  'klemmen': {'J22': 'Akku +12 V, GND: Versorgung und Rückleiter für Brücke und H4, zusammen bis 8 A Dauerlast', 'J23': 'A, B: immer nur eine Last', 'J24': '87, Masse: H4'},
  'lasten': {'Motor Faulhaber 2619 S 012 SR': 'J23 zwischen A und B, RECHTS oder LINKS mit PWM',
             'LED-Streifen, 18 LEDs': 'J23 über D22 (1N5819, Anode an A), A Plus und B Masse, RECHTS mit PWM; bei LINKS sperrt D22',
             'Lampe 21 W': 'J23 zwischen A und B, RECHTS mit PWM', 'H4, 55 W': 'J24, 87 gegen Masse, RELAIS'},
  'X21': 'Wannenstecker 2x5, Belegung 1:1 wie J5 der Knotenplatine V0.2: 1 D0 frei, 2 D1 frei, 3 D4, 4 D5, 5 D6, 6 D7, 7 und 8 frei, 9 GND (auf der Platine über F22 an Masse), 10 3V3',
  'anforderung': {
    'J22': 'Brücke und H4 laufen über J22 + und J22 −, zusammen bis 8 A Dauerlast (Festlegung Nutzer, 21.11.2026)',
    'F21': '10 A, vorher 7,5 A (Festlegung Nutzer, 21.11.2026)',
    'X21': 'führt nur Steuerleitungen und Daten, keinen Laststrom (Festlegung Nutzer, 21.11.2026)'},
  'zustaende': {'aus': 'RECHTS und LINKS beide 0 oder beide 1: alle vier MOSFET sperren, beide Ausgänge sind hochohmig, der Motor läuft aus; einen Bremszustand gibt es nicht, LED-Streifen und Lampe sind dunkel'},
  'masseschutz': {
    'zweck': 'Der Laststrom von Motor, Lampen und H4 fließt über J22 − zurück. X21 Pin 9 ist nur der Bezug der Steuersignale. Löst sich J22 −, begrenzt F22 den Strom über das Flachbandkabel.',
    'F22': 'rückstellende Sicherung (PTC): Haltestrom 0,1 A, Auslösestrom 0,2 A, 60 V, Widerstand 2,5 bis 7,5 Ω, löst bei 0,5 A in höchstens 4 s aus (Vorschlag Bourns MF-R010; Datenblatt MF-R, Recherche Claude im Chat, 21.11.2026, im Projekt nicht abgelegt)',
    'fehlerbild': 'J22 − offen und Last eingeschaltet: F22 löst aus, die Last geht aus; die Masse der Aktorplatine liegt dann bis nahe +12 V über der des Knotens'},
  'offen': ['Summe an J22 einhalten: mit H4 (4,6 A) bleiben der Brücke 3,4 A, bei voll belastetem U14 (Packgrenze) nur 2,1 A; Überwachung über die Strommessung U41 am BMS-Knoten in der Firmware festlegen',
            'Zellen INR18650-35E sind für 8 A dauernd angegeben, in 3S1P für den ganzen Pack: J22 und Eingang U14 zusammen (Klarstellung Nutzer, 21.11.2026); U14 zieht bei voller Last (10,4 W, 90 %, 9,0 V) 1,28 A, für J22 bleiben dann höchstens etwa 6,7 A; die 8 A an J22 betreffen nur den Aktorzweig; F21 mit 10 A schützt die Leitungen, nicht die Zellen',
            'Leitungen hinter F21 für 10 A auslegen: P+ über J41 und J42 bis J22 und der Rückleiter mindestens 1,0 mm², besser 1,5 mm²; die Zuleitung zu U14 sonst mit eigener Sicherung',
            'F21 mit 10 A beschaffen, vorhanden ist nur 7,5 A; in liste.md eingetragen (21.11.2026)',
            'Strommessung: Der INA226 endet bei etwa 9 A; zwischen 9 A und dem Auslösen von F21 misst er nicht mehr richtig',
            'Kühlung Q21 bis Q24 bei 8 A: IRF4905 mit 0,02 Ω gibt 1,28 W, IRLZ44N mit 0,022 Ω gibt 1,41 W (Höchstwerte bei 25 °C); ohne Kühlkörper bei 62 K/W rund 80 bis 90 K Übertemperatur, im warmen Zustand mehr; Kühlkörper vorsehen, die Kühlfahnen liegen auf Drain',
            'Leiterbahnen für 8 A im Layout der Aktorplatine: bei 35 µm Kupfer rund 3,5 mm Breite für 20 K Erwärmung (IPC-2221, Abschätzung), besser Flächen',
            'Rückleiter J22 −: Richtwert höchstens 12 mΩ (0,1 V bei 8 A), zum Beispiel 1,5 mm² bis etwa 0,8 m; ab etwa 31 mΩ kann F22 im Betrieb auslösen',
            'F22: Typ festlegen und Datenblatt im Projekt ablegen (Vorschlag Bourns MF-R010)',
            'Spannung zwischen J22 − und X21 Pin 9 bei Volllast messen: Richtwert unter 0,1 V; ab etwa 0,25 V (0,1 A mal 2,5 Ω) kann F22 im Betrieb auslösen',
            'Fehlerfall prüfen: J22 − abziehen, Last einschalten; F22 löst aus, das Flachbandkabel bleibt kalt',
            'Pegel an X21 bei ausgelöster F22 bewerten: Die Signalleitungen sehen bis etwa 12 V gegen den Knoten, begrenzt durch R34, R35, R38, R40 und die 330 Ω der Knotenplatine (Abschätzung: einige mA je Leitung, zu belegen)'],
  'bauteile': teile}
svg = '\n'.join(o).replace('__META__', '<metadata id="schaltplan-metadaten">' + html.escape(json.dumps(meta, ensure_ascii=False, indent=1), quote=False) + '</metadata>')
svg = add_register(svg, 'aktor')
open(OUT, 'w', encoding='utf-8').write(svg + '\n')
print('geschrieben:', OUT, len(svg), 'Zeichen,', len(teile), 'Bauteile')
