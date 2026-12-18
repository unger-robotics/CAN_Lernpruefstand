"""Schaltplan des Sensorknotens als SVG (1920 x 1280, natives SVG, editierbarer Text).
Aufruf: python3 gen_sensor_schaltplan.py <ausgabe.svg>
Stil und Hilfsfunktionen wie gen_aktor_schaltplan.py. Bezeichner ab 41. Entwurf, Werte sind Annahmen.
"""
from leitungen import add_register
import sys, json, html
OUT = sys.argv[1]
W, H = 1920, 1280
FH = "Oswald, 'DejaVu Sans Condensed', 'Arial Narrow', sans-serif"
FM = "'JetBrains Mono', 'DejaVu Sans Mono', Consolas, monospace"
FT = "'DejaVu Sans', Arial, sans-serif"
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



# ---------------------------------------------------------------- Zusaetzliche Symbole
def ntc_v(i, x, y1, y2, wert, side=1, cy=None):
    teil(i, 'NTC', wert)
    cy = cy if cy is not None else (y1+y2)/2
    wire([(x, y1), (x, cy-25)]); wire([(x, cy+25), (x, y2)])
    add(f'<rect class="k" x="{x-11:g}" y="{cy-25:g}" width="22" height="50"/>')
    raw(f'M{x-20:g} {cy+22:g} L{x-12:g} {cy+22:g} L{x+16:g} {cy-22:g}', 'fein')
    txt(x-24, cy+38, '−ϑ', 'wt', 'middle')
    a = 'start' if side > 0 else 'end'
    txt(x+18*side, cy-2, i, 'bz', a); txt(x+18*side, cy+15, wert, 'wt', a); end()
def ldr_v(i, x, y1, y2, wert, side=1, cy=None):
    teil(i, 'Fotowiderstand', wert)
    cy = cy if cy is not None else (y1+y2)/2
    wire([(x, y1), (x, cy-25)]); wire([(x, cy+25), (x, y2)])
    add(f'<rect class="k" x="{x-11:g}" y="{cy-25:g}" width="22" height="50"/>')
    for dy in (-14, 2):
        raw(f'M{x-42:g} {cy+dy-14:g} L{x-18:g} {cy+dy:g}', 'fein')
        add(f'<path class="pf" d="M{x-16:g} {cy+dy+1:g} L{x-25:g} {cy+dy-1:g} L{x-21:g} {cy+dy-7:g} Z"/>')
    a = 'start' if side > 0 else 'end'
    txt(x+18*side, cy-2, i, 'bz', a); txt(x+18*side, cy+15, wert, 'wt', a); end()
def trimmer_v(i, x, y1, y2, wert, side=1, cy=None):
    teil(i, 'Trimmer', wert)
    cy = cy if cy is not None else (y1+y2)/2
    wire([(x, y1), (x, cy-25)]); wire([(x, cy+25), (x, y2)])
    add(f'<rect class="k" x="{x-11:g}" y="{cy-25:g}" width="22" height="50"/>')
    raw(f'M{x-20:g} {cy+22:g} L{x+18:g} {cy-20:g}', 'fein')
    add(f'<path class="pf" d="M{x+22:g} {cy-24:g} L{x+11:g} {cy-21:g} L{x+17:g} {cy-14:g} Z"/>')
    a = 'start' if side > 0 else 'end'
    txt(x+24*side, cy-2, i, 'bz', a); txt(x+24*side, cy+15, wert, 'wt', a); end()
def modul(i, typ, wert, x, y, w, h, titel, unter):
    teil(i, typ, wert)
    add(f'<rect class="ic" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>')
    txt(x+w/2, y+h/2+4, titel, 'icn', 'middle'); txt(x+w/2, y+h/2+28, unter, 'bz', 'middle')
    end()
def stecker(i, x, y0, pins, titel, dy=36):
    """Senkrechte Steckerleiste; pins: Liste (nr, name). Liefert y je Pin."""
    teil(i, 'Steckverbinder', titel)
    add(f'<rect class="stk" x="{x}" y="{y0-22}" width="96" height="{len(pins)*dy+8}" rx="8"/>')
    ys = []
    for k, (nr, name) in enumerate(pins):
        y = y0 + k*dy; ys.append(y)
        txt(x+12, y+5, str(nr), 'bz'); txt(x+40, y+5, name, 'pn')
        wire([(x+96, y), (x+101.5, y)], 'gnd fein'); add(f'<circle class="k" cx="{x+108}" cy="{y}" r="6.5"/>')
    end(); return ys
def v3(x, y, rechts=True):
    """Kleine Fahne 3V3 als Versorgungsanschluss."""
    if rechts: return flag_r(x, y, '3V3', 'v3')
    flag_l(x, y, '3V3', 'v3')

# ---------------------------------------------------------------- Kopf
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="titel beschreibung" version="1.1" style="display:block;width:100%;height:auto;max-width:100%">')
add('<title id="titel">CAN-Lernprüfstand: Schaltplan des Sensorknotens</title>')
add('<desc id="beschreibung">Funktionsschaltbild, Entwurf vom 21.11.2026. Sensorplatine an J5 des Sensorknotens, Stecker X41 1:1 zu J5. I²C an D4 (SDA) und D5 (SCL) mit ADS1115 für NTC-Spannungsteiler, Versorgungsspannung, LDR-Spannung und Schwellenspannung. Die Strommessung mit INA226 sitzt am BMS-Knoten (Plan Akku und BMS). Ultraschallmodul HC-SR04P an D0 (TRIG) und D1 (ECHO). LDR-Messbrücke mit Komparator LM393 und Hysterese meldet dunkel an D6 (aktiv LOW). Drehzahlgeber an D7. Alle Typen und Werte sind Annahmen.</desc>')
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
add(f"""<style>
  .d.v3{{stroke:#6B4FA0}} .p.v3{{fill:#6B4FA0}} .f.v3{{fill:#6B4FA0}} .d.fein{{stroke-width:1.6}}
  .stk{{fill:#F2F6FA;stroke:#C9D5E2;stroke-width:1.5}}
</style>""")
add(f'<rect class="bg" x="0" y="0" width="{W}" height="{H}"/>')
grp('kopf')
add('<rect class="marke" x="64" y="38" width="46" height="5" rx="2.5"/>')
txt(124, 47, 'SCHALTPLAN · ENTWURF', 'kick')
txt(64, 106, 'CAN-Lernprüfstand · Sensorknoten', 'h1')
txt(64, 142, 'Raumtemperatur, Helligkeit mit Messbrücke und Komparator, Drehzahl, Abstand', 'sub')
add('<rect class="karte" x="1548" y="46" width="324" height="78" rx="14"/>')
txt(1710, 79, 'ENTWURF · NICHT FREIGEGEBEN', 'kick', 'middle'); txt(1710, 105, 'Typen und Werte sind Annahmen', 'txm', 'middle')
end()
add('<rect class="karte" x="48" y="168" width="1824" height="832" rx="18"/>')
grp('schaltung')

def fl_links(xnode, y, s, cls):
    """Fahne links vom Knoten, Spitze zeigt zum Knoten; Leitung bis xnode."""
    t = flag_r(xnode-20-fw(s)-12, y, s, cls); wire([(t, y), (xnode, y)], cls)

# ---------------------------------------------------------------- X41
grp('stecker-X41')
txt(72, 208, 'X41 · 2×5, 1:1 ZU J5', 'kick')
y1, y2, y7, y8, y3, y4, y5, y6 = stecker('X41', 80, 250, [(10, '3V3'), (9, 'GND'), (1, 'D0'), (2, 'D1'), (3, 'D4'), (4, 'D5'), (5, 'D6'), (6, 'D7')], 'Wannenstecker 2×5, Belegung wie J5', dy=40)
wire([(194.5, y7), (210, y7)], 'sig'); flag_r(210, y7, 'TRIG', 'sig')
wire([(194.5, y8), (210, y8)], 'sig'); flag_r(210, y8, 'ECHO', 'sig')
wire([(194.5, y1), (210, y1)], 'v3'); v3(210, y1)
wire([(194.5, y2), (232, y2), (232, y2+6)], 'gnd'); gnd(232, y2+6)
wire([(194.5, y3), (210, y3)], 'sig'); flag_r(210, y3, 'SDA', 'sig')
wire([(194.5, y4), (210, y4)], 'sig'); flag_r(210, y4, 'SCL', 'sig')
res_h('R50', 270, y5, '1 kΩ', 194.5, 380, 'sig'); flag_l(380, y5, 'DUNKEL', 'sig')
res_h('R51', 350, y6, '1 kΩ', 194.5, 400, 'sig'); flag_l(400, y6, 'IMPULS', 'sig')
txt(80, 584, 'Pin 7, 8 frei · JP2, JP3 offen', 'txm')
end()

# ---------------------------------------------------------------- I2C Pull-ups
grp('i2c-pullup')
txt(72, 626, 'I²C · PULL-UP', 'kick')
for k, (rn, sg) in enumerate((('R41', 'SDA'), ('R42', 'SCL'))):
    x = 150 + k*150
    fl_links(x, 662, '3V3', 'v3'); dot(x, 662, 'v3')
    res_v(rn, x, 662, 762, '4,7 kΩ', '', side=1, cy=712)
    wire([(x, 762), (x, 778), (x+12, 778)], 'sig'); flag_r(x+12, 778, sg, 'sig')
txt(72, 822, 'Hat U42 eigene Pull-ups,', 'txm'); txt(72, 840, 'entfallen R41 und R42.', 'txm')
end()

# ---------------------------------------------------------------- ADS1115 und NTC
# Seit 21.11.2026 obere Reihe: der INA226 (U41) sitzt am BMS-Knoten, Plan Akku und BMS.
OY = -382
grp('ads1115-ntc')
txt(470, 590+OY, 'AD-WANDLER · RAUMTEMPERATUR', 'h2')
modul('U42', 'AD-Wandler 16 bit', 'ADS1115-Modul, Adresse 0x48', 560, 640+OY, 220, 240, 'ADS1115', 'U42 · 0x48')
for y, s in ((670, 'VDD'), (710, 'GND'), (750, 'SCL'), (790, 'SDA'), (830, 'ADDR')):
    txt(572, y+OY+5, s, 'pn')
fl_links(560, 670+OY, '3V3', 'v3')
wire([(560, 710+OY), (528, 710+OY), (528, 716+OY)], 'gnd'); gnd(528, 716+OY)
fl_links(560, 750+OY, 'SCL', 'sig'); fl_links(560, 790+OY, 'SDA', 'sig')
wire([(560, 830+OY), (528, 830+OY), (528, 836+OY)], 'gnd'); gnd(528, 836+OY)
for y, s in ((670, 'A0'), (760, 'A1'), (800, 'A2'), (840, 'A3')):
    txt(768, y+OY+5, s, 'pn', 'end')
XN = 940
wire([(780, 670+OY), (XN, 670+OY)], 'sig', 'n-NTC'); dot(XN, 670+OY, 'sig')
res_v('R44', XN, 610+OY, 670+OY, '10 kΩ', '', side=1, cy=636+OY)
wire([(XN, 611+OY), (XN, 600+OY), (XN+12, 600+OY)], 'v3'); v3(XN+12, 600+OY)
ntc_v('RT41', XN, 670+OY, 800+OY, '10 kΩ, B 3988', side=1, cy=735+OY)
gnd(XN, 800+OY)
teil('J43', 'Leiterplattenklemme 2-polig', 'Raumfühler RT41 extern, Pin 1 NTC_RAUM, Pin 2 NTC_0V')
for y, pin, net in ((688, 1, 'NTC_RAUM'), (783, 2, 'NTC_0V')):
    add(f'<circle class="k" cx="{XN}" cy="{y+OY}" r="5"/>')
    txt(XN+12, y+OY+4, f'J43/{pin}', 'bz')
    txt(XN+12, y+OY+19, net, 'nr')
end()
dot(880, 670+OY, 'sig'); cap_v('C41', 880, 670+OY, 740+OY, '100 nF', '', side=-1, cy=702+OY); gnd(880, 740+OY)
wire([(780, 760+OY), (796, 760+OY)], 'v3'); flag_r(796, 760+OY, '3V3', 'v3')
wire([(780, 800+OY), (796, 800+OY)], 'sig'); flag_l(796, 800+OY, 'LDR', 'sig')
wire([(780, 840+OY), (796, 840+OY)], 'sig'); flag_l(796, 840+OY, 'REF', 'sig')
txt(560, 530, 'RT41 · externer Raumfühler,', 'txm'); txt(560, 548, 'NTC ungepolt', 'txm')
end()

# ---------------------------------------------------------------- LDR-Bruecke und Komparator
grp('lichtsensor')
txt(1080, 208, 'NACHTLICHT · LDR-MESSBRÜCKE MIT KOMPARATOR', 'h2')
YT, YM, YR, YB = 262, 380, 420, 560
XR, XL = 1150, 1320                  # Referenzzweig, Messzweig
XCL, XCR = 1470, 1570                # Komparator links, rechts
fl_links(XR, YT, '3V3', 'v3')
wire([(XR, YT), (1700, YT)], 'v3', 'n-3V3-bruecke')
for x in (XR, XL, 1700): dot(x, YT, 'v3')
res_v('R45', XR, YT, YR, '22 kΩ', '', side=-1, cy=330)
dot(XR, YR, 'sig')
trimmer_v('RV41', XR, YR, YB, '10 kΩ, Schwelle', side=-1, cy=490)
ldr_v('LDR41', XL, YT, YM, 'Fotowiderstand', side=1, cy=315)
dot(XL, YM, 'sig')
res_v('R46', XL, YM, YB, '4,7 kΩ', '', side=1, cy=480)
wire([(XR, YB), (XL, YB)], 'gnd'); dot(XR, YB, 'gnd'); dot(XL, YB, 'gnd'); gnd((XR+XL)/2, YB)
wire([(XL, YM), (XCL, YM)], 'sig', 'n-M')
wire([(XR, YR), (XCL, YR)], 'sig', 'n-REF')
# Komparator U43A
teil('U43', 'Komparator', 'LM393, DIP-8')
add(f'<path class="k" d="M{XCL} {YM-40} L{XCL} {YR+40} L{XCR} {(YM+YR)/2} Z"/>')
txt(XCL+10, YM+5, '+', 'bz'); txt(XCL+10, YR+5, '−', 'bz')
txt(XCL+44, (YM+YR)/2+5, 'U43', 'bz', 'middle')
end()
YO = (YM+YR)/2
wire([(XCR, YO), (1700, YO)], 'sig', 'n-DUNKEL'); dot(1620, YO, 'sig'); dot(1700, YO, 'sig')
res_v('R47', 1700, YT, YO, '10 kΩ', '', side=1, cy=(YT+YO)/2)
wire([(1700, YO), (1730, YO)], 'sig'); flag_r(1730, YO, 'DUNKEL', 'sig')
# Hysterese
wire([(1620, YO), (1620, 338), (1560, 338)], 'sig')
res_h('R48', 1530, 338, '470 kΩ', 1500, 1560, 'sig')
wire([(1500, 338), (1420, 338), (1420, YM)], 'sig'); dot(1420, YM, 'sig')
# Abgriffe fuer den AD-Wandler
wire([(1420, YM), (1420, YM)], 'sig')
dot(1240, YR, 'sig'); wire([(1240, YR), (1240, 486)], 'sig'); flag_r(1252, 486, 'REF', 'sig'); wire([(1240, 486), (1252, 486)], 'sig')
dot(1400, YM, 'sig'); wire([(1400, YM), (1400, 486)], 'sig'); flag_r(1412, 486, 'LDR', 'sig'); wire([(1400, 486), (1412, 486)], 'sig')
# Versorgung und zweiter Komparator
txt(1470, 512, 'U43 LM393: Pin 3 +, Pin 2 −, Pin 1 Ausgang,', 'txm')
txt(1470, 530, 'Pin 8 an 3V3, Pin 4 an GND, C42 100 nF.', 'txm')
txt(1470, 548, 'Zweiter Komparator: Pin 5 an GND, Pin 6 an REF.', 'txm')
teil('C42', 'Kondensator', '100 nF an U43'); end()
end()

# ---------------------------------------------------------------- Drehzahl und Ultraschall
grp('drehzahl')
txt(1080, 620, 'J45 · DREHZAHL · SPÄTER', 'h2')
ya, yb, yc = stecker('J45', 1080, 676, [(1, '3V3'), (2, 'GND'), (3, 'SIG')], 'Geber 3-polig', dy=40)
wire([(1194.5, ya), (1210, ya)], 'v3'); v3(1210, ya)
wire([(1194.5, yb), (1232, yb), (1232, yb+6)], 'gnd'); gnd(1232, yb+6)
wire([(1194.5, yc), (1330, yc)], 'sig', 'n-IMPULS'); dot(1300, yc, 'sig')
res_v('R49', 1300, 650, yc, '10 kΩ', '', side=1, cy=(650+yc)/2+6)
wire([(1300, 650), (1300, 640)], 'v3'); v3(1312, 640); wire([(1300, 640), (1312, 640)], 'v3')
wire([(1330, yc), (1342, yc)], 'sig'); flag_r(1342, yc, 'IMPULS', 'sig')
txt(1080, 820, 'Gabellichtschranke oder Hall-Schalter,', 'txm'); txt(1080, 838, 'Ausgang Open-Drain, an der Abtriebswelle', 'txm')
end()
grp('ultraschall')
txt(1500, 620, 'J46 · ABSTAND · ULTRASCHALL', 'h2')
yy = stecker('J46', 1500, 676, [(1, 'VCC'), (2, 'TRIG'), (3, 'ECHO'), (4, 'GND')], 'HC-SR04P, 4-polig', dy=40)
wire([(1614.5, yy[0]), (1630, yy[0])], 'v3'); v3(1630, yy[0])
wire([(1614.5, yy[1]), (1630, yy[1])], 'sig'); flag_r(1630, yy[1], 'TRIG', 'sig')
wire([(1614.5, yy[2]), (1630, yy[2])], 'sig'); flag_r(1630, yy[2], 'ECHO', 'sig')
wire([(1614.5, yy[3]), (1652, yy[3]), (1652, yy[3]+6)], 'gnd'); gnd(1652, yy[3]+6)
txt(1500, 860, 'HC-SR04P an 3V3 · TRIG an D0, ECHO an D1', 'txm')
txt(1500, 878, 'Echo-Pegel 3,3 V, kein Pegelwandler', 'txm')
end()

# ---------------------------------------------------------------- Legende
grp('legende')
for x, cls, s in ((470, 'v3', '3V3 vom XIAO'), (670, 'gnd', 'GND'), (790, 'sig', 'Signal')):
    wire([(x, 960), (x+36, 960)], cls); txt(x+46, 965, s, 'txm')
end()
end()

# ---------------------------------------------------------------- Tabellen
def tabelle(x0, y0, cols, kopf, zeilen, x1, dz=25):
    for x, s in zip(cols, kopf): txt(x, y0, s, 'th')
    raw(f'M{x0:g} {y0+9:g} L{x1:g} {y0+9:g}', 'gnd fein')
    for r, row in enumerate(zeilen):
        for x, s in zip(cols, row): txt(x, y0+32+r*dz, s, 'td')
add('<rect class="karte" x="48" y="1016" width="592" height="218" rx="18"/>')
grp('kanaele')
txt(76, 1052, 'ADS1115 · KANÄLE', 'h2')
tabelle(76, 1084, (76, 136, 330), ('Kanal', 'Messgröße', 'Zweck'),
        (('A0', 'U_Sensor am NTC', 'Raumtemperatur'), ('A1', 'U0 = 3V3', 'Bezug für R_NTC'),
         ('A2', 'Spannung M am LDR', 'Helligkeit'), ('A3', 'Schwelle REF', 'Anzeige der Schwelle')), 612)
txt(76, 1220, 'R_NTC = U_A0 · R44 / (U_A1 − U_A0)', 'tx')
end()
add('<rect class="karte" x="656" y="1016" width="560" height="218" rx="18"/>')
grp('signale')
txt(684, 1052, 'SIGNALE AN J5', 'h2')
tabelle(684, 1084, (684, 766, 892), ('Pin', 'Signal', 'Bedeutung'),
        (('D0, D1', 'TRIG, ECHO', 'Ultraschall HC-SR04P'), ('D4, D5', 'SDA, SCL', 'I²C: U42'),
         ('D6', 'DUNKEL', 'LOW = dunkel'), ('D7', 'IMPULS', 'Drehzahl, später')), 1188, dz=24)
txt(684, 1220, 'JP2, JP3 auf dem Knoten offen · D6 sendet beim Booten', 'txm')
end()
add('<rect class="karte" x="1232" y="1016" width="640" height="218" rx="18"/>')
grp('hinweise')
txt(1260, 1052, 'HINWEISE', 'h2')
hin = ('Dunkel: M sinkt unter REF, U43 zieht DUNKEL auf LOW.',
       'R48 gibt Hysterese, gegen Flackern in der Dämmerung.',
       'LM393 an 3,3 V: REF höchstens 1,03 V, Grenze 1,3 V (belegt).',
       'ADS1115: PGA auf ±4,096 V (001b), sonst fehlt A1.',
       'Strom und Spannung an J22 misst U41 am BMS-Knoten.',
       'NTC-Prüfwert an J43 bei 25 °C: 1,65 V.')
for k, s in enumerate(hin):
    y = 1086 + k*25
    add(f'<rect class="marke" x="1260" y="{y-10:g}" width="7" height="7"/>'); txt(1278, y, s, 'tx')
end()
grp('fuss')
txt(64, H-18, 'Funktionsschaltbild · keine Pinlage auf der Platine · Bezeichner ab 41 · Typen und Werte bis zum Beleg in Stufe 1 Annahme', 'txm')
txt(1856, H-18, f'21.11.2026 · {W} × {H} · SVG', 'txm', 'end')
end()
add('</svg>')

meta = {'titel': 'CAN-Lernprüfstand · Sensorknoten · Schaltplan', 'datum': '2026-11-21', 'status': 'entwurf',
  'J43': {'1': 'NTC_RAUM · Messknoten R44 / U42 A0', '2': 'NTC_0V · GND (0V_P)'},
  'X41': 'Wannenstecker 2x5, Belegung 1:1 wie J5 V0.2: 1 D0 TRIG, 2 D1 ECHO, 3 D4, 4 D5, 5 D6, 6 D7, 7 und 8 frei, 9 GND, 10 3V3; JP2 und JP3 auf dem Sensorknoten offen',
  'netze': {'SDA': 'X41 Pin 3 (D4, GPIO5), R41, U42', 'SCL': 'X41 Pin 4 (D5, GPIO6), R42, U42',
            'TRIG': 'X41 Pin 1 (D0, GPIO1), J46 Pin 2', 'ECHO': 'X41 Pin 2 (D1, GPIO2), J46 Pin 3; Echo-Pegel gleich VCC 3,3 V',
            'DUNKEL': 'Ausgang U43 (Pin 1), R47 an 3V3, R48 zum Plus-Eingang, über R50 an X41 Pin 5 (D6, GPIO43); LOW = dunkel',
            'IMPULS': 'J45 Pin 3, R49 an 3V3, über R51 an X41 Pin 6 (D7, GPIO44)',
            'M': 'LDR41 und R46, Plus-Eingang U43, R48, ADS1115 A2', 'REF': 'R45 und RV41, Minus-Eingang U43, ADS1115 A3',
            'NTC': 'R44 und RT41, C41, ADS1115 A0'},
  'strommessung': 'INA226 (U41), R43, J41 und J42 seit 21.11.2026 am BMS-Knoten, siehe CAN-Lernpruefstand-Akku-BMS-Schaltplan.svg',
  'adressen': {'U42 ADS1115': '0x48, ADDR an GND', 'J46 HC-SR04P': 'kein I2C, TRIG an D0, ECHO an D1'},
  'bauteile': teile}
svg = '\n'.join(o).replace('__META__', '<metadata id="schaltplan-metadaten">' + html.escape(json.dumps(meta, ensure_ascii=False, indent=1), quote=False) + '</metadata>')
svg = add_register(svg, 'sensor')
open(OUT, 'w', encoding='utf-8').write(svg + '\n')
print('geschrieben:', OUT, len(svg), 'Zeichen,', len(teile), 'Bauteile')
