"""Schaltplan Akku und BMS (außerhalb der Platinen) als SVG (1920 × 1800 zuzüglich Leitungsverzeichnis, natives SVG, editierbarer Text).
Aufruf: python3 gen_akku_bms_schaltplan.py <ausgabe.svg>
Stil und Hilfsfunktionen wie gen_sensor_schaltplan.py. Bezeichner ab 11, F21 bleibt; J6, D1 und JP4 sitzen auf der Knotenplatine V0.2.
Strommessung U41, R43, J41, J42 seit 21.11.2026 hier statt im Sensorplan, Bezeichner von dort behalten.
BMS-Platine mit X11 (2x5, 1:1 zu J5) und X12 (UART zum JBD) wie X41 am Sensor und X21 am Aktor. Entwurf.
Seit 21.11.2026 nach bms/CAN_Akku_BMS_Bauteile_und_Links.md: U11 JBD SP04S010A (Datenblatt Li-ion A01,
Abschnitte 3.2 und 7), X15 DEUTSCH DTM (Kalitec KALI-1402), U14 Pololu D30V30MAS, Ladegeraet ENERpower FY1261000
ueber Adapter DC5521 auf XT60 an X13 (Bezeichner X13 Vorschlag Claude). Packgrenze 8 A = J22 + Eingang U14.
Seit 21.11.2026 (Nutzer): BMS-Platine ist eine Europlatine (Lochraster, Module geloetet und geschraubt) mit S11
(Kippschalter Mini On-Off 12 V/8 A) und U14 (Ausschnitt Leistung oben, Messung und UART unten). F21 sitzt im fliegenden
Halter im Kabel BT3+ -> J41 dicht am Akku; J41 P_FUSED ein, J11 0V_P, J12 CHG+, J13 5 V aus (Nutzer, 21.11.2026).
"""
from leitungen import add_register
import sys, json, html
OUT = sys.argv[1]
W, H = 1920, 1800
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

# ---------------------------------------------------------------- Zusaetzliche Symbole
def zelle(i, xa, xb, y):
    """Zelle zwischen xa (Minus) und xb (Plus)."""
    teil(i, 'Li-Ionen-Zelle', 'Samsung INR18650-35E')
    xm = (xa+xb)/2
    wire([(xa, y), (xm-6, y)]); wire([(xm+6, y), (xb, y)])
    add(f'<path class="d" style="stroke-width:6" d="M{xm-6:g} {y-9:g} L{xm-6:g} {y+9:g}"/>')
    raw(f'M{xm+6:g} {y-18:g} L{xm+6:g} {y+18:g}')
    txt(xm+18, y-22, '+', 'wt', 'middle'); txt(xm, y+42, i, 'bz', 'middle'); end()
def jumper_h(i, x1, x2, y, cls='v5'):
    """Steckbrücke: 2-polige Stiftleiste mit gestecktem Jumper."""
    teil(i, 'Steckbrücke auf der Knotenplatine V0.2', '2-polige Stiftleiste mit Jumper zwischen D1 und dem 5V-Netz; gezogen, solange USB steckt; viermal')
    cx = (x1+x2)/2
    wire([(x1, y), (cx-15, y)], cls); wire([(cx+15, y), (x2, y)], cls)
    add(f'<circle class="k" cx="{cx-10:g}" cy="{y:g}" r="4.5"/><circle class="k" cx="{cx+10:g}" cy="{y:g}" r="4.5"/>')
    add(f'<rect x="{cx-18:g}" y="{y-16:g}" width="36" height="9" rx="3" fill="#C25E0F"/>')
    txt(cx, y+26, i, 'bz', 'middle'); end()
def kontakt_h(x, y, cls):
    """Steckkontakt, gesteckt: Buchse links (speisende Seite), Stift rechts."""
    raw(f'M{x+1:g} {y-8:g} A8 8 0 0 0 {x+1:g} {y+8:g}', cls)
    add(f'<rect class="p {cls}" x="{x-3:g}" y="{y-3.5:g}" width="15" height="7" rx="1.5"/>')
def fl_links(xnode, y, s, cls):
    """Fahne links vom Knoten, Spitze zeigt zum Knoten; Leitung bis xnode."""
    t = flag_r(xnode-20-fw(s)-12, y, s, cls); wire([(t, y), (xnode, y)], cls)
def block(x, y, w, h):
    add(f'<rect class="block" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>')

# ---------------------------------------------------------------- Kopf
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="titel beschreibung" version="1.1" style="display:block;width:100%;height:auto;max-width:100%">')
add('<title id="titel">CAN-Lernprüfstand: Schaltplan Akku und BMS außerhalb der Platinen</title>')
add('<desc id="beschreibung">Funktionsschaltbild, Entwurf vom 21.11.2026. Drei Zellen Samsung INR18650-35E in Reihe (3S1P), JBD SP04S010A (3S Li-ion, 20 A, UART) mit gemeinsamem Lade- und Entladeanschluss C−. Das BMS trennt im Minuszweig zwischen B− und C−; C− heißt im Projekt P− (0V_P). Plus geht vom Akku über F21 mit 10 A (fliegender Halter im Kabel, dicht am Akku) an J41 der BMS-Platine (P+, P_FUSED). P+ führt auf der BMS-Platine über den Shunt R43 und J42 zur Aktorplatine, P− ist die Masse aller Platinen. Der INA226 (U41) misst Strom und Spannung des Aktorzweigs an J22. Er sitzt mit S11, U14, R43, J41, J42, J11 bis J13, der UART-Trennstufe U12, U13 und dem UART-Stecker X12 auf der BMS-Platine an Knoten 1, einer Europlatine mit gelöteten und geschraubten Modulen. Diese hängt über X11 (2×5, Flachband 1:1) an J5 des BMS-Knotens: I²C an Pin 1 (D0, SDA) und 2 (D1, SCL), UART an Pin 3 (D4, TX) und 4 (D5, RX); JP2 und JP3 am BMS-Knoten gezogen. Das Ladegerät ENERpower FY1261000 (12,6 V, 1 A) steckt über einen Adapter DC5521 auf XT60 an der Ladebuchse X13; Plus über J12 hinter F21 (CHG+), Minus an P−. Hinter F21 und dem Schalter S11 erzeugt der einstellbare Wandler U14 (Pololu D30V30MAS) auf der BMS-Platine die 5,2 V für die vier Knoten; ein Kabelbaum führt sie von J13 über je eine Steckverbindung DEUTSCH DTM (X15) an J6 jedes Knotens, dort speisen die Schottky-Diode D1 (1N5817) und die Steckbrücke JP4 das 5V-Netz (5V-Pin des XIAO, VCC des CAN-Moduls). Die Masse der BMS-Platine (U14 GND, Rückleiter des Kabelbaums an J13) geht über J11 an P−. USB bleibt zum Flashen; vorher wird am Knoten JP4 gezogen. Die Zellen sind für 8 A dauernd angegeben; in 3S1P gilt das für den ganzen Pack, also für J22 und den Eingangsstrom von U14 zusammen. UART des JBD an J4 (HY2.0-4P): 1 GND, 2 RXD, 3 TxD, 4 VDD; GND ist B−, daher nur über die Trennstufe an den XIAO. Funktionsweg: TxD an J5/4 (D5/RX), J5/3 (D4/TX) an RXD. Pegel, VDD und Beschaltung der Trennstufe sind offen. VDD bleibt unbeschaltet. Die Tabelle nennt den UART J4, der Hinweis darunter „J5-UART“. Für J1 ist die Brücke J1/3 und J1/4 an B2 eine Deutung aus Abschnitt 7.2. Erstaktivierung nach revisionsbezogener Lieferantenanleitung. Das Bluetooth-Modul steckt nur zum Einstellen an J4, statt der UART-Leitung.</desc>')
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
add('<style> .d.haupt{stroke-width:4.4} .d.v5{stroke:#C25E0F} .p.v5{fill:#C25E0F} .f.v5{fill:#C25E0F} .k.v5{stroke:#C25E0F} .tm.v5{fill:#C25E0F} </style>')
add(f'<rect class="bg" x="0" y="0" width="{W}" height="{H}"/>')
grp('kopf')
add('<rect class="marke" x="64" y="38" width="46" height="5" rx="2.5"/>')
txt(124, 47, 'SCHALTPLAN · ENTWURF', 'kick')
txt(64, 106, 'CAN-Lernprüfstand · Akku und BMS', 'h1')
txt(64, 142, 'Außerhalb der Platinen · 3S INR18650-35E · JBD SP04S010A 3S 20 A · Absicherung, Laden, 5 V, BMS-Platine', 'sub')
add('<rect class="karte" x="1548" y="46" width="324" height="78" rx="14"/>')
txt(1710, 79, 'ENTWURF · NICHT FREIGEGEBEN', 'kick', 'middle'); txt(1710, 105, 'J1 (3S) und Trennstufe offen', 'txm', 'middle')
end()
add('<rect class="karte" x="48" y="168" width="1824" height="1148" rx="18"/>')
grp('schaltung')

# ---------------------------------------------------------------- Akku
YC = 300
XN = (200, 340, 480, 620)            # B−, B1, B2, B+
grp('akku')
txt(76, 214, 'AKKU 3S · BMS', 'h2')
txt(410, 252, '3 × INR18650-35E · mind. 3,35 Ah · 7,95 bis 12,6 V', 'wt', 'middle')
for k, nm in enumerate(('BT1', 'BT2', 'BT3')):
    zelle(nm, XN[k], XN[k+1], YC)
for x in XN: dot(x, YC)
end()

# ---------------------------------------------------------------- BMS
XB0, YB0, WB, HB = 120, 430, 620, 170
YM = 700                              # P−-Schiene
teil('U11', 'Batterieschutz 3S', 'JBD SP04S010A, 3S Li-ion (4,20 V je Zelle), 20 A, UART; gemeinsamer Lade- und Entladeanschluss C− (im Projekt P−); Datenblatt Li-ion A01')
add(f'<rect class="ic" x="{XB0}" y="{YB0}" width="{WB}" height="{HB}" rx="8"/>')
txt(150, 452, 'B−', 'pn', 'middle')
for x, s in zip(XN, ('1', '2', '3+4', '5')): txt(x, 452, s, 'pn', 'middle')
txt(410, 474, 'J1 · 3S: Brücke 3/4 an B2? Revision prüfen', 'nr', 'middle')
txt(430, 522, 'JBD SP04S010A · 3S 20 A', 'icn', 'middle')
txt(430, 546, 'U11 · Li-ion · Common Port C−', 'bz', 'middle')
txt(430, 568, 'trennt im Minuszweig zwischen B− und C− (P−)', 'nr', 'middle')
txt(220, 590, 'RT2', 'pn', 'middle'); txt(560, 590, 'J4', 'pn', 'middle'); txt(680, 590, 'C−', 'pn', 'middle')
end()
wire([(XN[0], YC), (150, YC), (150, YB0)], 'haupt', 'n-B-minus')
for x in XN: wire([(x, YC), (x, YB0)], 'fein')
for x, s in zip(XN, ('B0', 'B1', 'B2', 'B3')): txt(x+6, 400, s, 'nr')
txt(146, 360, 'B−', 'bz', 'end'); txt(146, 377, '1,5 mm²', 'wt', 'end')

# ---------------------------------------------------------------- NTC des BMS
ntc_v('RT11', 220, YB0+HB, 720, 'JBD-Fühler', side=-1, cy=650)
wire([(220, 720), (280, 720), (280, YB0+HB)])
txt(300, 666, 'am Zellpaket anlegen,', 'txm'); txt(300, 684, 'RT2 · HY2.0-2P', 'txm')

# ---------------------------------------------------------------- Plus, F21, P+
XT0, YT0, XT1, YT1 = 800, 236, 1150, 650   # Ausschnitt Leistung der BMS-Platine
grp('bms-platine-leistung')
block(XT0, YT0, XT1-XT0, YT1-YT0)
txt(XT0+14, YT0+24, 'BMS-PLATINE · LEISTUNG', 'h2')
txt(XT0+12, 585, 'Europlatine, Lochraster', 'nr'); txt(XT0+12, 600, 'unten: Messung, UART', 'nr')
end()
wire([(XN[3], YC), (668, YC)], 'plus haupt', 'n-B-plus')
teil('F21', 'Sicherung', 'Kfz-Flachsicherung 10 A (ATO/FKS) im fliegenden Halter (vorhanden), im Kabel BT3 + → J41 dicht am Akku; Leitungsschutz')
add(f'<rect class="k plus" x="668" y="{YC-10}" width="64" height="20"/>')
raw(f'M668 {YC} L732 {YC}', 'plus dd')
txt(700, YC-18, 'F21 · 10 A', 'bz', 'middle'); txt(700, YC+28, 'im Kabel, fliegend', 'nr', 'middle'); end()
wire([(732, YC), (XT0-7.5, YC)], 'plus haupt', 'n-P-plus-Kabel')
teil('J41', 'Leiterplattenklemme, mind. 10 A', 'auf der BMS-Platine: P_FUSED ein, von F21 im Kabel am Akku')
add(f'<circle class="k plus" cx="{XT0}" cy="{YC}" r="7.5"/>'); txt(XT0+12, YC+28, 'J41', 'bz'); end()
YP = 1010                             # Messzweig U41
wire([(XT0+7.5, YC), (XT1-7.5, YC)], 'plus haupt', 'n-P-plus')
txt(900, YC-14, 'P_FUSED', 'pn', 'middle')
dot(1130, YC, 'plus'); wire([(1130, YC), (1130, 330)], 'plus'); fl_links(1130, 330, 'P_FUSED', 'plus')
txt(1059, 362, '→ R43 · U41 IN+', 'nr', 'middle')
teil('J12', 'Leiterplattenklemme', 'auf der BMS-Platine: CHG+ hinter F21 an die Ladebuchse X13 +')
add(f'<circle class="k plus" cx="{XT1}" cy="{YC}" r="7.5"/>'); txt(XT1, YC-18, 'J12', 'bz', 'middle'); end()
txt(1380, YC-14, 'CHG+ · P_FUSED · 1,5 mm²', 'rail plus', 'middle')

# ---------------------------------------------------------------- P−
wire([(680, YB0+HB), (680, YM), (1800.5, YM)], 'gnd haupt', 'n-P-minus')
txt(835, YM-14, '0V_P · P− (JBD C−) · 1,5 mm²', 'rail gnd', 'middle')
term(1808, YM, 'P−', 'gnd')
txt(1808, YM+26, 'zur Aktorplatine J22 −', 'txm', 'end')

# ---------------------------------------------------------------- 5 V fuer die Knoten: S11, U14, Kabelbaum, J6, D1
grp('versorgung-5V')
Y5 = 500
txt(1180, 396, 'VERSORGUNG DER KNOTEN · 5 V', 'h2')
dot(990, YC, 'plus')
teil('S11', 'Kippschalter', 'Mini On-Off, 1-polig, 12 V/8 A (Nutzer, 21.11.2026); auf der BMS-Platine, schaltet nur die Zuleitung zu U14; Gleichstrombemessung und 12,6 V im Datenblatt prüfen')
wire([(990, YC), (990, 350)], 'plus')
add('<circle class="k plus" cx="990" cy="354" r="4"/><circle class="k plus" cx="990" cy="398" r="4"/>')
raw('M990 394 L972 358', 'plus')
wire([(990, 402), (990, 440)], 'plus')
txt(962, 372, 'S11', 'bz', 'end'); txt(962, 389, 'P_SW an U14', 'wt', 'end'); txt(962, 405, 'Kipp On-Off 12 V/8 A', 'nr', 'end')
end()
teil('U14', 'DC/DC-Wandler', 'Pololu D30V30MAS, Art. 4875, einstellbar 4,2 bis 15 V (Eingang bis 45 V laut Pololu); auf der BMS-Platine; auf 5,2 V stellen, gefordert 2,0 A Last (10,4 W); vor dem Anschließen der Knoten einstellen und den Trimmer sichern; EN und PG frei; ein fester Wandler mit 5,0 V reicht in der WLAN-Spitze nicht sicher')
add('<rect class="ic" x="880" y="440" width="220" height="120" rx="8"/>')
txt(990, 456, 'IN', 'pn', 'middle'); txt(990, 554, 'GND', 'pn', 'middle'); txt(1090, Y5+5, 'OUT', 'pn', 'end')
txt(975, 486, 'U14 · D30V30MAS', 'icn klein', 'middle'); txt(975, 508, 'U_Akku → 5,2 V', 'bz', 'middle'); txt(975, 526, 'Pololu 4875 · 2 A Last', 'nr', 'middle')
end()
wire([(990, 560), (990, YT1-7.5)], 'gnd', 'n-0V-BMS-Platine')
wire([(XT1-7.5, Y5+80), (1120, Y5+80), (1120, 615), (990, 615)], 'gnd'); dot(990, 615, 'gnd')
teil('J11', 'Leiterplattenklemme', 'auf der BMS-Platine: Masse der Platine (0V_P) an JBD C− (P−); führt U14 GND und die Rückleiter des Kabelbaums; ')
add(f'<circle class="k gnd" cx="990" cy="{YT1}" r="7.5"/>'); txt(1002, 640, 'J11', 'bz'); end()
wire([(990, YT1+7.5), (990, YM)], 'gnd'); dot(990, YM, 'gnd')
XS = 1212                             # Steckverbindung X15 in der Zuleitung zu J6
wire([(1100, Y5), (XT1-7.5, Y5)], 'v5', 'n-5V-U14')
teil('J13', 'Leiterplattenklemme 8-polig', 'auf der BMS-Platine: 5-V-Abgang, je Knoten ein Paar (1/2 BMS, 3/4 Sensor, 5/6 Aktor, 7/8 Dashboard; ungerade 5V_EXT, gerade 0V_P)')
add(f'<circle class="k v5" cx="{XT1}" cy="{Y5}" r="7.5"/><circle class="k gnd" cx="{XT1}" cy="{Y5+80}" r="7.5"/>')
txt(XT1, Y5-18, 'J13', 'bz', 'middle'); txt(XT1, Y5+104, 'J13', 'bz', 'middle'); end()
wire([(XT1+7.5, Y5), (XS-7, Y5)], 'v5', 'n-5V-Kabelbaum'); wire([(XS+12, Y5), (1250.5, Y5)], 'v5')
txt(1196, Y5-16, '5V_EXT', 'pn', 'middle')
teil('X15', 'Steckverbindung DEUTSCH DTM, 2-polig (Kalitec KALI-1402)', 'in der Zuleitung zu J6, vier Sets für 0,75 mm²: Buchsenkontakte am speisenden Kabelbaum, Stiftkontakte am Anschlussstück des Knotens; Kammer 1 +5,2 V an J6/1, Kammer 2 Rückleiter an J6/2; nur für 5 V, beide Hälften mit 5 V beschriften')
kontakt_h(XS, Y5, 'v5'); kontakt_h(XS, Y5+80, 'gnd')
txt(XS+2, Y5+37, 'X15', 'bz', 'middle'); txt(XS+2, Y5+54, 'DTM', 'wt', 'middle')
end()
# Knoten, viermal gleich
add('<rect class="block" x="1300" y="410" width="280" height="210" rx="8"/>')
txt(1314, 434, 'JE KNOTEN · 4 ×', 'kick'); txt(1314, 452, 'BMS · Sensor · Aktor · Dashboard', 'nr')
teil('J6', 'Klemme auf der Knotenplatine V0.2', '2-polig: 1 5V_EXT, 2 GND; viermal')
term(1258, Y5, 'J6', 'v5'); txt(1258, Y5+24, '1', 'nr', 'middle')
add(f'<circle class="k gnd" cx="1258" cy="{Y5+80}" r="7.5"/>'); txt(1258, Y5+104, '2', 'nr', 'middle')
end()
wire([(1265.5, Y5), (1314, Y5)], 'v5')
diode_h('D1', 1314, 1400, Y5, '1N5817', 'v5')
jumper_h('JP4', 1400, 1480, Y5)
wire([(1480, Y5), (1488, Y5)], 'v5'); flag_r(1488, Y5, '5V', 'v5')
txt(1470, Y5+44, 'XIAO 5V-Pin', 'pn'); txt(1470, Y5+62, 'CAN-Modul VCC', 'pn')
txt(1470, Y5+86, 'USB nur bei', 'nr'); txt(1470, Y5+100, 'gezogener JP4', 'nr')
wire([(1265.5, Y5+80), (1330, Y5+80), (1330, Y5+86)], 'gnd'); gnd(1330, Y5+86)
txt(1352, Y5+91, 'Knoten-GND', 'pn')
wire([(1250.5, Y5+80), (XS+12, Y5+80)], 'gnd')
wire([(XS-7, Y5+80), (XT1+7.5, Y5+80)], 'gnd', 'n-Kabelbaum-minus')
end()

# ---------------------------------------------------------------- Ladegeraet
grp('laden')
XL, YL1, YL2 = 1610, 450, 520          # Ladezweig: Leitung bei XL, X13 an YL1 (+) und YL2 (−)
wire([(XT1+7.5, YC), (XL, YC), (XL, YL1), (1618, YL1)], 'plus', 'n-CHG-plus')
wire([(1618, YL2), (XL, YL2), (XL, YM)], 'gnd', 'n-CHG-minus'); dot(XL, YM, 'gnd')
txt(XL+8, 372, 'CHG+', 'nr')
teil('X13', 'Ladebuchse XT60-Female (vorhanden)', 'geschützter Ladeanschluss: + über J12 hinter F21 (CHG+), − an P− (JBD C−); nur zum Laden, nie für 5 V')
kontakt_h(1625, YL1, 'plus'); kontakt_h(1625, YL2, 'gnd')
txt(1633, YL1-20, 'X13', 'bz', 'middle'); txt(1633, YL2+28, 'XT60', 'wt', 'middle')
end()
wire([(1637, YL1), (1665, YL1)], 'plus'); wire([(1637, YL2), (1665, YL2)], 'gnd')
teil('LG', 'Ladegerät mit Adapter', 'ENERpower FY1261000 Wall, 3S Li-ion, 12,6 V / 1 A, fest eingestellt, DC 5,5 × 2,1 mm; Adapter DC5521-Buchse auf XT60-Male, Polung vor dem Anstecken messen')
add('<rect class="ic" x="1665" y="420" width="172" height="130" rx="8"/>')
txt(1751, 448, 'Ladegerät', 'icn klein', 'middle'); txt(1751, 472, 'FY1261000', 'bz', 'middle')
txt(1751, 494, '3S · 12,6 V · 1 A', 'nr', 'middle'); txt(1751, 512, 'Adapter DC5521', 'nr', 'middle')
txt(1751, 530, '→ XT60-Stecker', 'nr', 'middle'); end()
txt(1677, YL1+5, '+', 'bz'); txt(1677, YL2+5, '−', 'bz')
end()

# ---------------------------------------------------------------- BMS-Platine: X12, Trennstufe, X11 (Strommessung folgt)
grp('bms-platine')
YU = 835
block(630, 742, 1205, 523)
txt(650, 762, 'BMS-PLATINE · MESSUNG, UART · AN J5 VON KNOTEN 1', 'h2')
YU = 842                              # Einfuehrung der UART-Leitung in X12
wire([(560, YB0+HB), (560, YU), (650, YU)], 'sig', 'n-UART')
raw(f'M592 {YU+8} L604 {YU-8}', 'sig fein'); txt(598, YU-12, '4', 'nr', 'middle')
txt(548, 632, 'J4 laut Tabelle · Buchse prüfen', 'nr', 'end'); txt(548, 647, 'HY2.0-4P, 4-adrig', 'nr', 'end'); txt(548, 662, 'GND = B−', 'nr', 'end')
teil('BT-Modul', 'JBD-Bluetooth-Modul', 'Xiaoxiang-App, nur zum Einstellen; steckt statt der UART-Leitung an J4; Lieferumfang der Variante prüfen')
block(370, 742, 150, 56)
txt(445, 765, 'Bluetooth-Modul', 'bz', 'middle'); txt(445, 786, 'statt X12 an J4', 'nr', 'middle'); end()
wire([(520, 770), (560, 770)], 'ext'); dot(560, 770, 'sig')
teil('X12', 'Steckverbinder UART, 4-polig', 'auf der BMS-Platine, Gegenstück zur JBD-UART-Leitung von J4 (HY2.0-4P): 1 GND (= B−), 2 RXD, 3 TxD, 4 VDD laut Datenblatt A01 Abschnitt 7.1; Steckertyp nach der gelieferten Leitung')
add('<rect class="stk" x="650" y="788" width="92" height="104" rx="8"/>')
for k, (nr, name) in enumerate((('1', 'GND'), ('2', 'RXD'), ('3', 'TxD'), ('4', 'VDD'))):
    y = 806 + k*24
    txt(658, y+5, nr, 'bz'); txt(678, y+5, name, 'pn'); add(f'<circle class="k" cx="750" cy="{y}" r="6.5"/>')
txt(696, 910, 'X12 · J4 1:1', 'bz', 'middle'); end()
for k, cls in enumerate(('gnd fein', 'sig', 'sig')):
    wire([(756.5, 806+k*24), (790, 806+k*24)], cls)
wire([(756.5, 878), (766, 878)], 'fein')
txt(770, 882, 'NC', 'nr')
teil('U12-U13', 'Optokoppler', 'Trennstufe zwischen B−-Seite (JBD J4) und P−-Seite (XIAO), PC817 als Entwurfsoption; Vorwiderstände, Pull-ups, Versorgung beider Seiten und Eignung für 9600 Bd offen')
block(790, 780, 195, 150)
txt(887, 803, 'U12, U13 · Trennstufe', 'bz', 'middle')
txt(887, 824, 'PC817 als Option', 'txm', 'middle'); txt(887, 844, 'Beschaltung offen', 'nr', 'middle')
raw('M887 856 L887 924', 'mech'); txt(838, 895, 'B−-Seite', 'nr', 'middle'); txt(936, 895, 'P−-Seite', 'nr', 'middle')
end()
XK, YK0, DK = 1075, 815, 40           # X11: linke Kante, erste Zeile, Raster
wire([(985, YK0), (XK-14.5, YK0)], 'sig', 'n-RX'); txt(1023, YK0-10, 'TxD → D5', 'nr', 'middle')
wire([(985, YK0+DK), (XK-14.5, YK0+DK)], 'sig', 'n-TX'); txt(1023, YK0+DK-10, 'D4 → RXD', 'nr', 'middle')
txt(XK, 785, 'X11 · 2×5, 1:1 ZU J5', 'kick')
teil('X11', 'Wannenstecker 2×5', 'Belegung 1:1 wie J5 V0.2: 1 D0 SDA, 2 D1 SCL, 3 D4 TX, 4 D5 RX, 5 bis 8 frei, 9 GND, 10 3V3; Flachband zum BMS-Knoten, dort JP2 und JP3 gezogen')
add(f'<rect class="stk" x="{XK}" y="{YK0-22}" width="110" height="{6*DK+4}" rx="8"/>')
for k, (nr, name, seite) in enumerate(((4, 'D5 RX', 'l'), (3, 'D4 TX', 'l'), (1, 'D0 SDA', 'r'), (2, 'D1 SCL', 'r'), (10, '3V3', 'r'), (9, 'GND', 'r'))):
    y = YK0 + k*DK
    txt(XK+12, y+5, str(nr), 'bz'); txt(XK+40, y+5, name, 'pn')
    xc = XK-8 if seite == 'l' else XK+118
    add(f'<circle class="k" cx="{xc}" cy="{y}" r="6.5"/>')
end()
YR = YK0 + 2*DK                       # erste Zeile rechts
for k, (s_, cls) in enumerate((('SDA', 'sig'), ('SCL', 'sig'), ('3V3', 'v3'))):
    y = YR + k*DK
    wire([(XK+124.5, y), (XK+140, y)], cls); flag_r(XK+140, y, s_, cls)
wire([(XK+124.5, YR+3*DK), (XK+140, YR+3*DK), (XK+140, YR+3*DK+6)], 'gnd'); gnd(XK+140, YR+3*DK+6)
txt(XK, YK0+6*DK+18, 'Pin 5 bis 8 frei', 'txm'); txt(XK, YK0+6*DK+36, 'Flachband zum BMS-Knoten,', 'txm')
txt(XK, YK0+6*DK+54, 'dort JP2, JP3 gezogen', 'txm')
end()

# ---------------------------------------------------------------- Strom und Spannung · INA226 (vorher Sensorplan)
grp('strommessung')
txt(1320, 962, 'STROM UND SPANNUNG · INA226', 'h2')
flag_l(1730, YP, 'P_FUSED', 'plus'); txt(1781, YP+32, 'von J41', 'txm', 'middle')
wire([(1730, YP), (1670, YP)], 'plus')
res_h('R43', 1640, YP, '10 mΩ · mind. 1 W', 1610, 1670, 'plus')
wire([(1610, YP), (1387.5, YP)], 'plus', 'n-zur-Aktorplatine')
term(1380, YP, 'J42', 'plus', dy=-16); txt(1380, YP+30, 'P_LOAD', 'txm', 'middle'); txt(1380, YP+48, 'zur Aktorplatine J22 +', 'txm', 'middle')
YS = YP+38
teil('RS41', 'Shunt auf U41', '0,1 Ω, auf dem Modul')
wire([(1720, YS), (1670, YS)], 'ext'); wire([(1610, YS), (1560, YS)], 'ext')
add(f'<rect class="k ext" x="1610" y="{YS-9}" width="60" height="18"/>')
txt(1640, YS+26, 'RS 0,1 Ω (U41)', 'wt', 'middle'); end()
dot(1720, YS, 'plus'); dot(1560, YS, 'plus')
txt(1380, YP+76, 'R43 parallel zu RS:', 'txm', 'middle'); txt(1380, YP+94, 'zusammen ≈ 9,1 mΩ', 'txm', 'middle')
YU1 = YP+86                           # Oberkante U41
modul('U41', 'Strom- und Spannungsmesser', 'INA226-Modul, Adresse 0x40', 1470, YU1, 300, 150, 'INA226', 'U41 · 0x40')
for x, s in ((1720, 'IN+'), (1560, 'IN−'), (1510, 'VBUS')):
    wire([(x, YP), (x, YU1)], 'plus'); dot(x, YP, 'plus'); txt(x, YU1+20, s, 'pn', 'middle')
for y, s in ((YU1+45, 'VS'), (YU1+75, 'GND'), (YU1+105, 'SCL'), (YU1+135, 'SDA')):
    txt(1482, y+5, s, 'pn')
fl_links(1470, YU1+45, '3V3', 'v3')
wire([(1470, YU1+75), (1434, YU1+75), (1434, YU1+81)], 'gnd'); gnd(1434, YU1+81)
fl_links(1470, YU1+105, 'SCL', 'sig'); fl_links(1470, YU1+135, 'SDA', 'sig')
for y, s in ((YU1+70, 'A0'), (YU1+100, 'A1')):
    txt(1758, y+5, s, 'pn', 'end'); wire([(1770, y), (1800, y)], 'gnd')
wire([(1800, YU1+70), (1800, YU1+106)], 'gnd'); gnd(1800, YU1+106); dot(1800, YU1+100, 'gnd')
txt(1758, YU1+140, 'ALERT frei', 'nr', 'end')
end()
grp('hinweis-strommessung')
txt(76, 1000, 'STROMMESSUNG · NUR AKTORZWEIG J22', 'kick')
for k, s in enumerate(('U41 misst Strom und Spannung der Aktorplatine.',
                       'S11, U14, Ladegerät hängen vor R43, zählen nicht.',
                       'Packstrom = J22 + Eingang U14, U41 sieht nur J22.',
                       'R43 ∥ RS ≈ 9,1 mΩ: 6,7 A geben 61 mV, kalibrieren.',
                       'Messbereich bis etwa 9 A (81,92 mV am INA226).',
                       'R43 fest anschließen, sonst fließt alles über RS.',
                       'Pull-ups auf U41 prüfen, sonst 4,7 kΩ an 3V3.',
                       'GND der BMS-Platine über J11 an P−, X11/9 zum Knoten.')):
    txt(76, 1026+k*22, s, 'tx')
end()

# ---------------------------------------------------------------- Hinweis und Legende
grp('masse-hinweis')
txt(76, 836, 'MASSE', 'kick')
for k, s in enumerate(('Das BMS trennt zwischen B− und C− (P−).', 'Abgeschaltet hängt P− frei gegen B−.',
                       'Deshalb liegen alle Platinen auf P−.', 'An B− hängen nur BMS und J4/1 (GND).',
                       'J4/1 nie mit P− verbinden: überbrückt U11.')):
    txt(76, 862+k*22, s, 'tx')
end()
grp('legende')
for x, cls, s in ((76, 'plus haupt', 'B+ vor F21'), (236, 'haupt', 'B− · nur BMS'), (426, 'gnd haupt', 'P− · Masse'),
                  (606, 'v5', '5 V · Knoten'), (786, 'fein', 'Abgriffe'), (936, 'sig', 'UART, I²C'), (1096, 'v3', '3V3'), (1206, 'ext', 'nur bei Bedarf')):
    wire([(x, 1290), (x+36, 1290)], cls); txt(x+46, 1295, s, 'txm')
end()
end()

# ---------------------------------------------------------------- Karten unten
def tabelle(x0, y0, cols, kopf, zeilen, x1, dz=22):
    for x, s in zip(cols, kopf): txt(x, y0, s, 'th')
    raw(f'M{x0:g} {y0+9:g} L{x1:g} {y0+9:g}', 'gnd fein')
    for r, row in enumerate(zeilen):
        for x, s in zip(cols, row): txt(x, y0+30+r*dz, s, 'td')
Y0, HK = 1332, 420
add(f'<rect class="karte" x="48" y="{Y0}" width="600" height="{HK}" rx="18"/>')
grp('bms-daten')
txt(76, Y0+36, 'JBD SP04S010A · 20-A-AUSFÜHRUNG', 'h2')
tabelle(76, Y0+64, (76, 290), ('Größe', 'Wert (typisch)'),
        (('Dauerstrom', '20 A Laden und Entladen'), ('Überstrom Entladen', '30 ± 5 A/10 s · 87 ± 17 A/0,64 s'),
         ('Kurzschluss', '325 ± 65 A, 400 µs'), ('Überladung je Zelle', '4,25 V, zurück 4,15 V'),
         ('Unterspannung je Zelle', '2,8 V, zurück 3,0 V'), ('Balancing', 'ab 4,0 V · 15 mV · 60 mA'),
         ('UART J4', '9600 8N1 · GND = B−')), 620)
txt(76, Y0+252, 'Datenblatt Li-ion A01, Abschnitte 3 und 7. Li-ion-Profil bestätigen.', 'txm')
txt(76, Y0+292, 'PACK · 8 A DAUER', 'h2')
for k, s in enumerate(('3S1P: 8 A je Zelle (Samsung 3.8) gelten für den ganzen Pack.',
                       'U14 bei 10,4 W, 90 %, 9,0 V am Eingang: 1,28 A.',
                       'Für J22 (Brücke und H4) bleiben höchstens 6,7 A dauernd.',
                       'Die 8 A an J22 betreffen nur den Aktorzweig.',
                       'BMS (20 A) und F21 (10 A) schützen die Zellen nicht.')):
    txt(76, Y0+316+k*20, s, 'txm')
end()
add(f'<rect class="karte" x="664" y="{Y0}" width="620" height="{HK}" rx="18"/>')
grp('inbetriebnahme')
txt(692, Y0+36, 'INBETRIEBNAHME · REIHENFOLGE', 'h2')
schritte = ('Zellen einzeln messen, Spannungen etwa gleich.',
            'JBD-UART J4 für die Inbetriebnahme vom XIAO getrennt lassen.',
            'Erst B− am BMS, dann J1 (3S-Belegung der Revision geklärt).',
            'Erstaktivierung nur nach Anleitung der gelieferten Revision.',
            'Prüfen: P+ gegen P− gleich B+ gegen B−.',
            'App: Li-ion-Profil, Unterspannung 3,0 V je Zelle.',
            'Adapter am Fluke: +12,6 V an XT60-Plus, erst dann laden.',
            'F21 stecken. U14 ohne Knoten auf 5,2 V einstellen.',
            'Jeden X15 messen: Plus in Kammer 1, Durchgang bis J6-1 und J6-2.',
            'Knoten anstecken: an J6 5,05 bis 5,25 V, am CAN-Modul mind. 4,5 V.',
            'Zuletzt U41 prüfen, dann Aktorplatine an J42 und P−.')
for k, s in enumerate(schritte):
    y = Y0+68+k*26
    txt(692, y, f'{k+1}', 'bz'); txt(716, y, s, 'tx')
end()
add(f'<rect class="karte" x="1300" y="{Y0}" width="572" height="{HK}" rx="18"/>')
grp('akkuzustaende')
txt(1328, Y0+36, 'AKKUZUSTÄNDE', 'h2')
tabelle(1328, Y0+64, (1328, 1580, 1720), ('Zustand', 'Akku', 'je Zelle'),
        (('voll', '12,6 V', '4,2 V'), ('Nenn', '10,8 V', '3,6 V'), ('BMS aus, eingestellt', '9,0 V', '3,0 V'),
         ('BMS aus, Werk (JBD)', '8,4 V', '2,8 V'), ('Datenblatt-Ende', '7,95 V', '2,65 V')), 1844)
txt(1328, Y0+210, 'Mit 3,0 V schaltet das BMS vor dem Datenblatt-Ende ab.', 'txm')
end()
grp('daten-5V')
txt(1328, Y0+250, '5 V FÜR DIE KNOTEN', 'h2')
for k, s in enumerate(('U14 D30V30MAS auf der BMS-Platine: 5,2 V, 2 A, hinter S11.',
                       'Ohne Knoten einstellen (11-Gang-Trimmer), dann sichern.',
                       'Je Knoten etwa 0,13 A, in der WLAN-Spitze 0,45 A.',
                       'Eingang U14 bei 2 A Last: 1,28 A bei 9,0 V, 0,92 A bei 12,6 V.',
                       'D1 ist ein 1N5817: am CAN-Modul auch in der Spitze über 4,5 V.',
                       'USB nur bei gezogener JP4. X15: DTM, nur 5 V. XT60 nur an X13.')):
    txt(1328, Y0+274+k*19, s, 'txm')
end()
grp('fuss')
txt(64, H-18, 'Funktionsschaltbild · Bezeichner ab 11, F21 wie im Aktorplan · BMS-Platine (Europlatine) an Knoten 1: S11, U14, X11, X12, U12, U13, U41, R43, J11–J13, J41, J42 · J6, D1, JP4 auf der Knotenplatine · JBD-Datenblatt A01', 'txm')
txt(1856, H-18, f'21.11.2026 · {W} × {H} · SVG', 'txm', 'end')
end()
add('</svg>')

meta = {'titel': 'CAN-Lernprüfstand · Akku und BMS · Schaltplan', 'datum': '2026-11-21', 'status': 'entwurf',
  'zeichnung': 'Funktionsschaltbild, natives SVG mit editierbarem Text, erzeugt von gen_akku_bms_schaltplan.py',
  'quellen': {'Bauteile': 'bms/CAN_Akku_BMS_Bauteile_und_Links.md (Stand 21.11.2026)',
              'U11': 'JBD SP04S010A, Product specification Li-ion, Version A01 (2021-11-05), Abschnitte 3.1, 3.2, 7.1, 7.2',
              'U14': 'Pololu, Produktseite 4875 (D30V30MAS)', 'Zellen': 'Samsung INR18650-35E, Abschnitt 3.8: 8 A Dauerentladestrom'},
  'netze': {'B−': 'Minuspol BT1, Hauptleitung B− an das Pad B− des JBD, J1/1 (B0) und J4/1 (GND des UART); sonst nichts',
            'B1, B2': 'Zellverbinder, J1/2 (B1) und J1/3 (B2); J1/4 laut Abschnitt 7.2 für 3S an J1/3 gebrückt (Deutung von „Short BC2-BC3“, mit der gelieferten Revision prüfen)',
            'B+ vor F21': 'Pluspol BT3, J1/5 (B3), über F21 (10 A, fliegender Halter im Kabel dicht am Akku) an J41 der BMS-Platine',
            'P+ gesichert': 'von F21 im Kabel an J41; auf der BMS-Platine: S11 und U14 IN, R43 (IN+ von U41), über R43 und J42 an Aktorplatine J22 +; über J12 an X13 + (Ladebuchse, CHG+)',
            'P_LOAD': 'hinter R43: J42 an Aktorplatine J22 +; R43 Shunt 10 mΩ parallel zu RS 0,1 Ω auf U41 (zusammen etwa 9,1 mΩ, in der Firmware kalibrieren); IN+ vor, IN− und VBUS hinter dem Shunt',
            'P−': 'JBD C− (im Projekt P−, 0V_P), X13 − (Ladebuchse), über J11 die Masse der BMS-Platine (U14 GND, Minus des 5-V-Kabelbaums an J13, über X15, Kammer 2, an J6 Pin 2 der vier Knoten), Aktorplatine J22 −',
            'SDA, SCL': 'X11/1 SDA und X11/2 SCL der BMS-Platine (1:1 J5/1 D0, GPIO1 und J5/2 D1, GPIO2 des BMS-Knotens) an U41; JP2 und JP3 am BMS-Knoten gezogen; U41 VS an 3V3 (X11/10), GND an X11/9',
            '5 V Kabelbaum': 'U14 OUT (Sollwert 5,2 V) auf der BMS-Platine an J13 (je Knoten ein Paar, ungerade 5V_EXT, gerade 0V_P), über X15 (DEUTSCH DTM, Kammer 1) an J6 Pin 1 der vier Knoten; hinter D1 (1N5817, Anode an J6) und der Steckbrücke JP4 das 5V-Netz des Knotens: 5V-Pin des XIAO und VCC des CAN-Moduls',
            'UART': 'JBD J4 (HY2.0-4P: 1 GND = B−, 2 RXD, 3 TxD, 4 VDD) über die UART-Leitung an X12 und die Trennstufe U12, U13 an X11: TxD → X11/4 (J5/4 D5/RX); X11/3 (J5/3 D4/TX) → RXD; 9600 Bd, 8N1. Pegel, VDD und Beschaltung der Trennstufe offen.'},
  'strom': {'Pack': 'Zellen 8 A dauernd (Samsung 3.8), in 3S1P für den ganzen Pack: J22 und Eingang U14 zusammen',
            'U14 Eingang': '5,2 V × 2,0 A = 10,4 W; bei angenommenen 90 % und 9,0 V am Eingang 1,28 A (bei 12,6 V 0,92 A)',
            'J22': 'die 8 A aus der Festlegung J22 gelten nur für den Aktorzweig; mit U14 voll belastet bleiben für J22 höchstens etwa 6,7 A dauernd, weitere Verbraucher verringern das',
            'Schutz': 'JBD 20 A (Überstrom 30 ± 5 A) und F21 10 A schützen Leitungen und BMS, nicht die Zellen vor Überlast im Bereich 8 bis 10 A',
            'U41': 'misst nur den Aktorzweig an J22, nicht U14 und nicht den Ladestrom'},
  'bms_platine': 'An Knoten 1 (BMS-Knoten). Europlatine, Lochraster, Module gelötet und geschraubt (Nutzer, 21.11.2026). Leistung: J41 P_FUSED ein (F21 im Kabel am Akku), S11 Kippschalter Mini On-Off 12 V/8 A, U14 D30V30MAS, J11 0V_P an JBD C−, J12 CHG+ zu X13, J13 5 V aus (Anschlüsse: Nutzer, 21.11.2026). Messung und UART: X11 Wannenstecker 2x5, Belegung 1:1 wie J5 V0.2, Flachband zum BMS-Knoten; X12 UART-Stecker 4-polig zum JBD J4; U12, U13 Trennstufe (Option); U41 INA226 mit R43, gespeist über J41 (P_FUSED); J42 P_LOAD aus. Wie X41 am Sensor und X21 am Aktor.',
  'offen': ['3S-Belegung von J1 (HY2.0-5P) mit der gelieferten Revision und einem passenden Kabelsatz klären; das Datenblatt A01 nennt in 7.2 nur „Short BC2-BC3“',
            'UART-Buchse an der gelieferten Platine bestimmen: die Anschlusstabelle nennt J4 (HY2.0-4P), der Hinweis darunter „J5-UART“',
            'GND von J4 ist laut Datenblatt B−: ohne Akku den Widerstand J4/1 gegen B− und gegen C− messen, nie mit P− verbinden',
            'TX-Ausgangspegel und VDD-Spannung bezogen auf UART-GND sowie RX-Eingangsgrenzen, VDD-Funktion und Belastbarkeit revisionsbezogen klären. VDD vorerst unbeschaltet lassen',
            'Beschaltung der Optokoppler: Vorwiderstände, Pull-ups, Versorgung beider Seiten und Eignung für 9600 Bd fehlen noch',
            'Lieferumfang der JBD-Variante bestätigen: Li-ion-Profil, Zellmesskabel 3S, Temperaturfühler an RT2, Bluetooth-Modul, UART-Leitung mit offenen Enden und Belegungszeichnung',
            'Aktivierung des BMS nach dem Anschließen mit dem Lieferanten klären; das Datenblatt A01 nennt sie nicht',
            'Unterspannung 3,0 V je Zelle ist eine Projekteinstellung über die App; Werkseinstellung laut Datenblatt 2,8 V, Rückkehr 3,0 V',
            'Polung des Ladeadapters DC5521 auf XT60 vor dem ersten Anstecken mit dem Fluke prüfen',
            'U14 vor dem Anschließen der Knoten auf 5,2 V stellen, an J6 sind 5,05 bis 5,25 V zulässig; Dauerstrom von U14 bei 9 bis 12,6 V Eingang und 5,2 V Ausgang an der Pololu-Kennlinie prüfen (Pololu: typisch 1 bis 4 A je nach Spannungen)',
            'USB-Kabel nur bei gezogener JP4 am Knoten',
            'S11 schaltet nur U14, die Aktorplatine bleibt am Akku: Abschaltung der Lastseite offen',
            'F21 im fliegenden Halter so dicht wie möglich an BT3 +: vor F21 schaltet der JBD nur einen Schluss gegen P− ab, gegen B− schützt nichts; fliegenden Halter für 10 A und die Bauform der Sicherung prüfen',
            'S11 Kippschalter Mini On-Off 12 V/8 A: Gleichstrombemessung und Eignung für 12,6 V (voll geladen) im Datenblatt prüfen; Befestigung an der Europlatine oder im Gehäuse mit Leitung',
            'U14 auf der Europlatine: Befestigung des Pololu-Moduls (Stiftleisten im Raster 2,54 mm), Strombelastbarkeit der Anschlüsse (1,3 A Eingang, 2 A Ausgang), Zugang zum Trimmer und Abstand zu R43 prüfen',
            'Strombelastbarkeit auf der Europlatine: P_FUSED von J41 über R43 an J42 bis 10 A nicht über Lochrasterpunkte, sondern mit Draht oder Schiene mind. 1,5 mm² führen; Klemmen J41, J42 mind. 10 A',
            'doku/liste.md (S11, U14 und Ladegerät vor J41) und bms/CAN_Akku_BMS_Bauteile_und_Links.md (S11, J11 bis J13, Europlatine) nach den Festlegungen vom 21.11.2026 nachziehen',
            'Packgrenze 8 A: J22 höchstens etwa 6,7 A, solange U14 voll belastet sein kann; eine Abschaltschwelle in der Firmware müsste den Eingangsstrom von U14 einrechnen',
            'am aufgebauten Knoten VCC des CAN-Moduls messen: mindestens 4,5 V hinter D1 und JP4',
            'an jedem X15 messen, bevor der Knoten zum ersten Mal angesteckt wird: Spannung an der Hälfte am Kabelbaum mit Plus in Kammer 1, Durchgang am Anschlussstück von Kammer 1 nach J6-1 und von Kammer 2 nach J6-2',
            'X15 ist ein DEUTSCH DTM 2-polig und nur für 5 V da; XT60 nur an der Ladebuchse X13, nie an 5 V; beide Hälften jedes X15 mit 5 V beschriften',
            'doku/Anforderungen.md (Versorgung, X15) nennt noch AMP Superseal 1.5; die Bauteilliste wählt DEUTSCH DTM: Festlegung mit dem Nutzer nachziehen'],
  'adressen': {'U41 INA226': '0x40, A0 und A1 an GND'},
  'bauteile': teile}

svg = '\n'.join(o).replace('__META__', '<metadata id="schaltplan-metadaten">' + html.escape(json.dumps(meta, ensure_ascii=False, indent=1), quote=False) + '</metadata>')
svg = add_register(svg, 'akku')
open(OUT, 'w', encoding='utf-8').write(svg + '\n')
print('geschrieben:', OUT, len(svg), 'Zeichen,', len(teile), 'Bauteile')
