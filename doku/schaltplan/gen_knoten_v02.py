"""Schaltplan der Knotenplatine V0.2 als SVG (1920 x 1460, natives SVG, editierbarer Text).
Aufruf: python3 gen_knoten_v02.py <ausgabe.svg>
Stil und Hilfsfunktionen wie gen_aktor_schaltplan.py. Bezeichner seit V0.2: R3 bis R8, JP2 bis JP4, J6, D1. Funktionsschaltbild; verbindlich ist der KiCad-Schaltplan in knoten/.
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



H = 1460
ORANGE = '#C25E0F'
def jumper_h(i, x1, x2, y, cls='sig'):
    teil(i, 'Steckbrücke', '2-polige Stiftleiste mit Jumper')
    cx = (x1+x2)/2
    wire([(x1, y), (cx-15, y)], cls); wire([(cx+15, y), (x2, y)], cls)
    add(f'<circle class="k" cx="{cx-10}" cy="{y}" r="4.5"/><circle class="k" cx="{cx+10}" cy="{y}" r="4.5"/>')
    add(f'<rect x="{cx-18}" y="{y-16}" width="36" height="9" rx="3" fill="{ORANGE}"/>')
    txt(cx, y+26, i, 'bz', 'middle'); end()
def led_v(i, x, ya, yk, wert, side=1):
    teil(i, 'LED', wert)
    cy = (ya+yk)/2
    wire([(x, ya), (x, cy-11)]); wire([(x, cy+11), (x, yk)])
    # Wunsch Nutzer 21.11.2026: LED ohne Lichtpfeile, Dreieck rot gefuellt; uebrige Symbole nach DIN EN 60617
    add(f'<path class="k" style="fill:#C21E3C" d="M{x-11} {cy-11} L{x+11} {cy-11} L{x} {cy+11} Z"/>'); raw(f'M{x-11} {cy+11} L{x+11} {cy+11}', 'pl')
    a = 'start' if side > 0 else 'end'
    txt(x+24*side, cy-2, i, 'bz', a); txt(x+24*side, cy+15, wert, 'wt', a); end()
def taster_v(i, x, y1, y2, wert, side=1):
    teil(i, 'Taster', wert)
    cy = (y1+y2)/2
    wire([(x, y1), (x, cy-14)]); wire([(x, cy+14), (x, y2)])
    add(f'<circle class="k" cx="{x}" cy="{cy-14}" r="4"/><circle class="k" cx="{x}" cy="{cy+14}" r="4"/>')
    raw(f'M{x} {cy+10} L{x-16} {cy-10}'); raw(f'M{x-8} {cy-5} L{x-20} {cy-5}', 'fein')
    a = 'start' if side > 0 else 'end'
    txt(x+18*side, cy-2, i, 'bz', a); txt(x+18*side, cy+15, wert, 'wt', a); end()
def nflag_l(xpin, y, s, cls='sig'):
    t = flag_r(xpin-16-fw(s)-12, y, s, cls); wire([(t, y), (xpin, y)], cls)
def nflag_r(xpin, y, s, cls='sig'):
    wire([(xpin, y), (xpin+16, y)], cls); flag_l(xpin+16, y, s, cls)
def gnd_r(x, y):
    wire([(x, y), (x+32, y), (x+32, y+6)], 'gnd'); gnd(x+32, y+6)


add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="titel beschreibung" version="1.1" style="display:block;width:100%;height:auto;max-width:100%">')
add('<title id="titel">CAN-Lernprüfstand: Knotenplatine V0.2</title>')
add('<desc id="beschreibung">Funktionsschaltbild der Knotenplatine V0.2 (Stufen 1 bis 5 freigegeben bis 21.11.2026, Fertigungsfreigabe 21.11.2026) mit den Änderungen gegenüber V0.1 vom 14.11.2026: J5 als Wannenstecker 2x5 mit D0, D1, D4, D5, D6, D7 über je 330 Ohm, Pin 7 und 8 frei, Pin 9 GND, Pin 10 3V3; Steckbrücke JP2 zwischen der Kathode von LED1 und D0, JP3 zwischen dem Knoten R2/S1 und D1 (gezogen hängt auch R2 nicht mehr an D1); Klemme J6 mit Schottky-Diode D1 (1N5817) und Steckbrücke JP4 für 5,2 V von außen an das 5V-Netz (5V-Pin des XIAO, VCC des CAN-Moduls); JP4 liegt zwischen der Kathode von D1 und dem 5V-Netz und wird gezogen, bevor ein USB-Kabel gesteckt wird, weil der 5V-Pin des XIAO ohne Diode an der USB-Buchse hängt. XIAO, CAN-Modul, J3, J4, TP1 unverändert. Befestigung: Die Abstandshülse an Modul-H2 ist optional und sitzt mit einer Unterlegscheibe Ø 7 mm in der Sperrfläche von 3,50 mm; Modul-H1 bleibt frei.</desc>')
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
  .d.v3{{stroke:#6B4FA0}} .p.v3{{fill:#6B4FA0}} .f.v3{{fill:#6B4FA0}} .d.fein{{stroke-width:1.6}} .f.v5{{fill:#C21E3C}} .d.v5{{stroke:#C21E3C}}
  .stk{{fill:#F2F6FA;stroke:#C9D5E2;stroke-width:1.5}}
</style>""")
add(f'<rect class="bg" x="0" y="0" width="{W}" height="{H}"/>')
grp('kopf')
add('<rect class="marke" x="64" y="38" width="46" height="5" rx="2.5"/>')
txt(124, 47, 'FUNKTIONSSCHALTBILD · KNOTENPLATINE V0.2', 'kick')
txt(64, 106, 'CAN-Lernprüfstand · Knotenplatine V0.2', 'h1')
txt(64, 142, 'J5 als Wannenstecker 2×5 · Steckbrücken für LED und Taster · 330 Ω je Signalleitung · J6 mit D1 und JP4 für 5,2 V von außen', 'sub')
add('<rect class="karte" x="1548" y="46" width="324" height="78" rx="14"/>')
txt(1710, 79, 'FERTIGUNG FREIGEGEBEN', 'kick', 'middle'); txt(1710, 105, '21.11.2026 · ZIP 4109d840…a910', 'txm', 'middle')
end()
add('<rect class="karte" x="48" y="168" width="1824" height="772" rx="18"/>')
grp('schaltung')

# ---------------------------------------------------------------- LED und Taster
grp('led-taster')
txt(72, 208, 'LED UND TASTER', 'h2')
XL = 170
nflag_l(XL, 250, '3V3', 'v3'); dot(XL, 250, 'v3')
res_v('R1', XL, 250, 350, '3,9 kΩ', '', side=1, cy=300)
led_v('LED1', XL, 350, 430, 'rot, aktiv LOW', side=1)
wire([(XL, 430), (XL, 470), (200, 470)])
jumper_h('JP2', 200, 300, 470)
wire([(300, 470), (316, 470)], 'sig'); flag_l(316, 470, 'D0', 'sig')
nflag_l(XL, 560, '3V3', 'v3'); dot(XL, 560, 'v3')
res_v('R2', XL, 560, 660, '10 kΩ', '', side=1, cy=610)
dot(XL, 690); wire([(XL, 660), (XL, 690)])
taster_v('S1', XL, 690, 790, 'B3F-1002', side=1)
wire([(XL, 790), (XL, 800)], 'gnd'); gnd(XL, 800)
wire([(XL, 690), (200, 690)])
jumper_h('JP3', 200, 300, 690)
wire([(300, 690), (316, 690)], 'sig'); flag_l(316, 690, 'D1', 'sig')
txt(72, 862, 'Jumper gesteckt: wie V0.1.', 'txm')
txt(72, 882, 'Jumper gezogen: D0 und D1 frei an J5.', 'txm')
txt(72, 902, 'Ersatz: Nutzer-LED (GPIO21), BOOT-Taster (GPIO0).', 'txm')
end()

# ---------------------------------------------------------------- J1 XIAO
grp('J1-xiao')
txt(560, 208, 'J1 · XIAO ESP32-S3', 'h2')
teil('J1', 'Buchsenleiste', '2× MPE 094-1-007, Aufnahme XIAO')
add('<rect class="ic" x="560" y="240" width="220" height="370" rx="10"/>')
txt(670, 420, 'XIAO', 'icn', 'middle'); txt(670, 446, 'ESP32-S3', 'bz', 'middle'); end()
for k, (pin, net) in enumerate((('D0', 'D0'), ('D1', 'D1'), ('D2', 'INT'), ('D3', 'nCS'), ('D4', 'D4'), ('D5', 'D5'), ('D6', 'D6'))):
    y = 270 + k*50; txt(574, y+5, pin, 'pn'); txt(552, y-8, str(k+1), 'nr', 'end'); nflag_l(560, y, net)
for k, (pin, net) in enumerate((('5V', '5V'), ('GND', 'GND'), ('3V3', '3V3'), ('D10', 'MOSI'), ('D9', 'MISO'), ('D8', 'SCK'), ('D7', 'D7'))):
    y = 270 + k*50; txt(766, y+5, pin, 'pn', 'end'); txt(788, y-8, str(14-k), 'nr')
    if net == 'GND': gnd_r(780, y)
    elif net == '3V3': nflag_r(780, y, '3V3', 'v3')
    elif net == '5V': nflag_r(780, y, '5V', 'v5')
    else: nflag_r(780, y, net)
end()
end()
o.append('<g id="schaltung-teil2">')

# ---------------------------------------------------------------- J2 CAN-Modul
grp('J2-can-modul')
txt(560, 668, 'J2 · CAN-MODUL · UNVERÄNDERT', 'h2')
teil('J2', 'Buchsenleiste', '2× MPE 094-1-006, Aufnahme DEBO CAN MCP2518')
add('<rect class="ic" x="560" y="696" width="220" height="200" rx="10"/>')
txt(670, 830, 'MCP2518', 'icn', 'middle'); end()
for k, (pin, net) in enumerate((('SCK', 'SCK'), ('SDO', 'MISO'), ('SDI', 'MOSI'), ('NCS', 'nCS'))):
    y = 726 + k*44; txt(574, y+5, pin, 'pn'); nflag_l(560, y, net)
for k, (pin, net) in enumerate((('VCC', '5V'), ('GND', 'GND'), ('INT', 'INT'))):
    y = 726 + k*44; txt(766, y+5, pin, 'pn', 'end')
    if net == 'GND': gnd_r(780, y)
    elif net == '5V': nflag_r(780, y, '5V', 'v5')
    else: nflag_r(780, y, net)
txt(670, 922, 'CANH, CANL an Modul-K3 · JP1 nur am Busende', 'nr', 'middle')
end()

# ---------------------------------------------------------------- J5
grp('J5-block')
txt(1000, 208, 'J5 · ERWEITERUNG · WANNENSTECKER 2×5', 'h2')
teil('J5', 'Wannenstecker', '2×5, Raster 2,54 mm, für Flachbandkabel')
XP = 1440                                  # Pinkreise
add(f'<rect class="stk" x="{XP+8}" y="246" width="110" height="{10*46+8}" rx="8"/>'); end()
belegung = [(1, 'D0', 'R3'), (2, 'D1', 'R4'), (3, 'D4', 'R5'), (4, 'D5', 'R6'), (5, 'D6', 'R7'), (6, 'D7', 'R8'),
            (7, 'frei', None), (8, 'frei', None), (9, 'GND', None), (10, '3V3', None)]
for k, (nr, net, r) in enumerate(belegung):
    y = 270 + k*46
    add(f'<circle class="k" cx="{XP}" cy="{y}" r="6.5"/>'); wire([(XP+6.5, y), (XP+14, y)], 'gnd fein')
    txt(XP+22, y+5, str(nr), 'bz'); txt(XP+56, y+5, net, 'pn')
    if r:
        nflag_l(1120, y, net)
        res_h(r, 1250, y, '330 Ω', 1120, XP-6.5, 'sig')
    elif net == 'GND':
        wire([(XP-6.5, y), (1360, y), (1360, y+6)], 'gnd'); gnd(1360, y+6)
    elif net == '3V3':
        nflag_l(XP-6.5, y, '3V3', 'v3')
    else:
        txt(XP-20, y+5, 'nicht verbunden', 'wt', 'end')
end()
# Steckerbild
grp('J5-steckerbild')
txt(1640, 266, 'STECKERBILD', 'kick')
add('<rect x="1660" y="290" width="150" height="300" rx="8" fill="#FFFFFF" stroke="#1A2430" stroke-width="2.4"/>')
add('<rect x="1654" y="410" width="8" height="60" fill="#FFFFFF" stroke="#1A2430" stroke-width="2"/>')
for row in range(5):
    for col in range(2):
        nr = row*2 + col + 1
        x = 1710 + col*50; y = 330 + row*55
        fill = '#C25E0F' if nr in (1, 2, 3, 4, 5, 6) else ('#5C6E82' if nr == 9 else ('#6B4FA0' if nr == 10 else '#C9D5E2'))
        add(f'<rect x="{x-9}" y="{y-9}" width="18" height="18" rx="2" fill="{fill}"/>')
        txt(x+(-22 if col == 0 else 22), y+5, str(nr), 'nr', 'end' if col == 0 else 'start')
add('<path class="pf" d="M1672 316 L1684 322 L1672 328 Z"/>')
txt(1735, 612, 'Pin 1 mit Dreieck', 'txm', 'middle'); txt(1735, 630, '9 GND und 10 3V3 am Ende', 'txm', 'middle')
end()
# ---------------------------------------------------------------- J6 Einspeisung 5 V
grp('J6-einspeisung')
txt(1640, 700, 'J6 · 5,2 V VON AUSSEN', 'kick')
teil('J6', 'Klemme', '2-polig: 1 5V_EXT vom Wandler U14, 2 GND'); end()
XJ = 1582                                  # Pins von J6
add(f'<circle class="k" cx="{XJ}" cy="782" r="6.5"/>'); txt(XJ-14, 787, '1', 'bz', 'end')
diode_h('D1', XJ+6.5, 1682, 782, '1N5817', 'v5')
jumper_h('JP4', 1682, 1772, 782, 'v5')
nflag_r(1772, 782, '5V', 'v5')
txt(XJ+8, 808, '5V_EXT', 'nr'); txt(1668, 808, '5V_D1', 'nr')
add(f'<circle class="k" cx="{XJ}" cy="838" r="6.5"/>'); txt(XJ-14, 843, '2', 'bz', 'end')
wire([(XJ+6.5, 838), (XJ+52, 838), (XJ+52, 844)], 'gnd'); gnd(XJ+52, 844)
txt(XJ+78, 843, 'GND', 'pn')
end()
txt(1702, 888, 'D1 sperrt in Richtung J6', 'txm', 'middle')
txt(1702, 906, 'USB nur bei gezogener JP4', 'txm', 'middle')
txt(1702, 924, 'BAT-Pads bleiben frei', 'txm', 'middle')
grp('unveraendert')
txt(1000, 790, 'UNVERÄNDERT', 'kick')
txt(1000, 816, 'J3 GND-Klemme · J4 Messleiste · TP1 Messöse · H1 bis H4', 'txm')
txt(1000, 836, 'R1, R2, LED1, S1 wie V0.1 · Verbindung XIAO zu CAN-Modul wie V0.1', 'txm')
txt(1000, 870, '330 Ω: Kurzschluss an J5 begrenzt auf etwa 10 mA', 'txm')
txt(1000, 890, 'I2C mit 4,7 kΩ: LOW etwa 0,2 V', 'txm')
end()
o.append('</g>')

# ---------------------------------------------------------------- Pintabelle
def tabelle(x0, y0, cols, kopf, zeilen, x1, dy=20):
    for x, s in zip(cols, kopf): txt(x, y0, s, 'th')
    raw(f'M{x0:g} {y0+9:g} L{x1:g} {y0+9:g}', 'gnd fein')
    for r, row in enumerate(zeilen):
        for x, s in zip(cols, row): txt(x, y0+30+r*dy, s, 'td')
add('<rect class="karte" x="48" y="956" width="1100" height="304" rx="18"/>')
grp('pintabelle')
txt(76, 990, 'PINS DES XIAO IN V0.2', 'h2')
tabelle(76, 1018, (76, 146, 246, 316, 386, 760), ('Pin', 'GPIO', 'ADC', 'PWM', 'Belegung', 'Hinweis'),
        (('D0', '1', 'A0', 'ja', 'LED1 über JP2 · J5 Pin 1', ''),
         ('D1', '2', 'A1', 'ja', 'S1 über JP3 · J5 Pin 2', ''),
         ('D2', '3', 'A2', 'ja', 'INT vom CAN-Modul', 'fest'),
         ('D3', '4', 'A3', 'ja', 'nCS zum CAN-Modul', 'fest'),
         ('D4', '5', 'A4', 'ja', 'J5 Pin 3 · SDA', ''),
         ('D5', '6', 'A5', 'ja', 'J5 Pin 4 · SCL', ''),
         ('D6', '43', '–', 'ja', 'J5 Pin 5 · TX', 'sendet beim Booten'),
         ('D7', '44', '–', 'ja', 'J5 Pin 6 · RX', ''),
         ('D8', '7', 'A8', 'ja', 'SCK', 'fest'),
         ('D9', '8', 'A9', 'ja', 'MISO', 'fest'),
         ('D10', '9', 'A10', 'ja', 'MOSI', 'fest')), 1120)
end()
add('<rect class="karte" x="1164" y="956" width="708" height="304" rx="18"/>')
grp('aenderungen')
txt(1192, 990, 'ÄNDERUNGEN GEGENÜBER V0.1', 'h2')
for k, s in enumerate(('J5: 1×6-Buchse wird Wannenstecker 2×5.',
                       'J5: 1 D0, 2 D1, 3 D4, 4 D5, 5 D6, 6 D7, 7 und 8 frei, 9 GND, 10 3V3.',
                       'R3 bis R8: 330 Ω in jeder Signalleitung von J5.',
                       'JP2 zwischen LED1 und D0, JP3 zwischen S1/R2 und D1.',
                       'J6, D1 (1N5817) und JP4: 5,2 V vom Wandler an das 5V-Netz.',
                       'USB nur bei gezogener JP4. BAT-Pads bleiben frei.',
                       'PWM: LEDC mit 8 Kanälen an jedem Ausgangspin.',
                       'Zählen: Impulszähler (PCNT) an jedem Eingangspin.',
                       'Analog frei an D0, D1, D4 und D5 (ADC1, geht mit WLAN).',
                       'D6 nur als Eingang oder nach dem Booten schalten.')):
    y = 1020 + k*21
    add(f'<rect class="marke" x="1192" y="{y-10:g}" width="7" height="7"/>'); txt(1210, y, s, 'tx')
end()
# ---------------------------------------------------------------- Befestigung, Huelse an Modul-H2
# Abstaende von der Lochmitte: an der Platine knoten/CAN_Lernpruefstand.kicad_pcb gemessen (21.11.2026).
# Die Werte 1,90/2,40/2,46/3,28 mm aus der Chat-Pruefung gehoeren zu Modul-H1, nicht zu Modul-H2.
ROT = '#C21E3C'
YB = 1276
add(f'<rect class="karte" x="48" y="{YB}" width="1824" height="150" rx="18"/>')
grp('befestigung')
txt(76, YB+34, 'BEFESTIGUNG', 'h2')
def loch(x, name, zweck, marke=False):
    y = YB+76
    if marke:
        add(f'<circle cx="{x}" cy="{y}" r="21" fill="none" stroke="{ROT}" stroke-width="2.6" stroke-dasharray="6 4"/>')
    add(f'<circle class="k gnd" cx="{x}" cy="{y}" r="12"/>')
    txt(x, y+40, name, 'bz', 'middle'); txt(x, y+56, zweck, 'nr', 'middle')
for x in (94, 134, 174, 214):
    add(f'<circle class="k gnd" cx="{x}" cy="{YB+76}" r="12"/>')
txt(154, YB+116, 'H1 bis H4', 'bz', 'middle'); txt(154, YB+132, 'M3 · Füße', 'nr', 'middle')
loch(330, 'Modul-H1', 'bleibt frei')
loch(470, 'Modul-H2', 'Hülse optional')
for k, s in enumerate(('Modul-H2: Abstandshülse optional (F5): Hülse DI 10MM, Unterlegscheibe M3 1,0 mm, Ø 7 mm, zwischen Hülse und Platine.',
                       'Sperrfläche um Modul-H2 mit 3,50 mm Radius auf beiden Lagen, passend zur Scheibe Ø 7 mm.',
                       'Gemessen ab Lochmitte: unten GND-Fläche ab 3,50 mm, nächste Bahn 5,6 mm; oben nächstes Kupfer 7,0 mm (Pad J4/6).',
                       'Modul-H1 bleibt frei: kein Platz für Hülse und Scheibe, Kupfer liegt dort ab 1,90 mm (Anforderungen F5).',
                       'H1 bis H4: Füße M3, Freiraum 2,89 mm auf beiden Lagen, unten beginnt dort die GND-Fläche.',
                       'Offen: Unterlegscheibe mit belegter Dicke 1,0 mm (Bezug), Höhe der Modul-Stiftleiste (D6).')):
    y = YB+30 + k*21
    add(f'<rect class="marke" x="600" y="{y-10:g}" width="7" height="7"/>'); txt(618, y, s, 'tx')
end()
grp('fuss')
txt(64, H-14, 'Funktionsschaltbild · keine Pinlage · verbindlich: KiCad-Schaltplan V0.2 in knoten/', 'txm')
txt(1856, H-14, f'21.11.2026 · {W} × {H} · SVG', 'txm', 'end')
end()
add('</svg>')
meta = {'titel': 'CAN-Lernprüfstand · Knotenplatine V0.2', 'datum': '2026-11-21', 'status': 'Stufen 1 bis 5 freigegeben (17. bis 21.11.2026), Fertigungsfreigabe vom Nutzer am 21.11.2026 für ZIP-SHA-256 4109d840…a910 (A4, A5, A6, V1, Z6 bestanden)',
  'J5': {'1': 'D0 über R3', '2': 'D1 über R4', '3': 'D4 über R5', '4': 'D5 über R6', '5': 'D6 über R7', '6': 'D7 über R8', '7': 'frei', '8': 'frei', '9': 'GND', '10': '3V3'},
  'J6': {'1': '5V_EXT vom Wandler U14 (5,05 bis 5,25 V, Sollwert am Wandler 5,2 V), über D1 1N5817 (Anode an J6) und JP4 an das 5V-Netz', '2': 'GND'},
  'JP4': 'Steckbrücke zwischen der Kathode von D1 (5V_D1) und dem 5V-Netz; gezogen ist der Knoten von J6 getrennt, USB steckt nur bei gezogener JP4',
  'seit_V02': ['J5 Wannenstecker 2x5', 'R3 bis R8 330 Ohm', 'JP2 LED1 zu D0', 'JP3 S1/R2 zu D1', 'J6 Klemme für 5,2 V von außen', 'D1 1N5817 von J6 über JP4 an das 5V-Netz', 'JP4 zwischen D1 und dem 5V-Netz'],
  'befestigung': {
    'H1 bis H4': 'Füße M3; Freiraum 2,89 mm auf beiden Lagen (Hülsenecke DI 10MM), unten beginnt dort die GND-Fläche',
    'Modul-H1': 'bleibt frei, keine Hülse (Anforderungen F5); Kupfer ab 1,90 mm (GND-Fläche unten), 2,40 mm (3V3 unten), 2,46 mm (LED oben)',
    'Modul-H2': 'Abstandshülse optional (F5): Hülse DI 10MM, Unterlegscheibe M3 1,0 mm dick, Ø 7 mm, zwischen Hülse und Trägerplatine, 2 Schrauben M3 x 6 mm; Sperrfläche 3,50 mm Radius auf beiden Lagen',
    'Abstände an Modul-H2 von der Lochmitte': 'unten GND-Fläche ab 3,50 mm, nächste Bahn (INT) 5,6 mm; oben nächstes Kupfer 7,0 mm (Pad J4/6); gemessen an knoten/CAN_Lernpruefstand.kicad_pcb am 21.11.2026. Die Werte der Chat-Prüfung (1,90/2,40/2,46/3,28 mm) gehören zu Modul-H1',
    'offen': 'Unterlegscheibe M3 mit belegter Dicke 1,0 mm (Bezug offen, Anforderungen); Höhe der Modul-Stiftleiste (D6)'},
  'bauteile': teile}
svg = '\n'.join(o).replace('__META__', '<metadata id="schaltplan-metadaten">' + html.escape(json.dumps(meta, ensure_ascii=False, indent=1), quote=False) + '</metadata>')
svg = add_register(svg, 'knoten')
open(OUT, 'w', encoding='utf-8').write(svg + '\n')
print('geschrieben:', OUT, len(teile), 'Bauteile')
