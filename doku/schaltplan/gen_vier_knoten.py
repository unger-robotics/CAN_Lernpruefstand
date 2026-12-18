"""CAN-Lernpruefstand mit vier Knoten als SVG (1920 x 1080), im Stil von
CAN_Lernpruefstand_2x_XIAO_2x_MCP2518_16x9.svg. Aufruf: python3 gen_vier_knoten.py <ausgabe.svg>"""
from leitungen import add_register
import sys, html, json
OUT = sys.argv[1]
W, H = 1920, 1230
F = "DejaVu Sans, Arial, sans-serif"; FM = "DejaVu Sans Mono, Consolas, monospace"
TXT, MUT, TEAL, LINE = '#19334A', '#586E7E', '#007D80', '#D5E0E7'
CANH, CANL, GND, V5 = '#C87814', '#008C9B', '#667481', '#B34E37'
o = []
def e(s): return html.escape(str(s), quote=True)
def t(x, y, s, size=16, fill=TXT, w=400, a='start', fam=F, extra=''):
    o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}" font-family="{fam}"{extra}>{e(s)}</text>')
def p(d, stroke=TXT, sw=3.5, extra=''):
    o.append(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{extra}/>')
def r(x, y, w, h, rx=0, fill='#FFFFFF', stroke=LINE, sw=1.5):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def c(x, y, rr=4.5, fill='#FFFFFF', stroke=TXT, sw=2.5):
    o.append(f'<circle cx="{x}" cy="{y}" r="{rr}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

KN = [  # Reihenfolge entlang der Leitung; Enden mit Abschluss. J5 nach Knotenplatine V0.2 (2x5).
  dict(id='bms', nr=1, name='BMS', sub='Akku überwachen', ende=True, platine='BMS-PLATINE', jp=False,
       j5=[('D0', 'SDA ↔ INA226 U41'), ('D1', 'SCL → INA226 U41'), ('D4', 'J5/3 TX → BMS_RX'),
           ('D5', 'J5/4 RX ← BMS_TX'), ('D6', 'frei'), ('D7', 'frei')],
       info=['UART zum JBD J4 (Trennstufe offen)', 'INA226 U41: Strom und Spannung an J22',
             'sendet Akku (0x180), Strom J22 (0x300)']),
  dict(id='sensor', nr=2, name='SENSOR', sub='Messen', ende=False, platine='SENSORPLATINE', jp=False,
       j5=[('D0', 'TRIG → HC-SR04P'), ('D1', 'ECHO ← HC-SR04P'), ('D4', 'SDA: ADS1115'),
           ('D5', 'SCL'), ('D6', 'dunkel ← LM393, LDR-Brücke'), ('D7', 'Drehzahlgeber (später)')],
       info=['ADS1115: NTC Raum, LDR analog', 'sendet Temperatur, Helligkeit,', 'Abstand, Drehzahl']),
  dict(id='aktor', nr=3, name='AKTOR', sub='Schalten', ende=False, platine='AKTORPLATINE', jp=True,
       j5=[('D0', 'frei'), ('D1', 'frei'), ('D4', 'RECHTS → H-Brücke'), ('D5', 'LINKS → H-Brücke'),
           ('D6', 'RÜCK ← Ausgang A'), ('D7', 'RELAIS → K21, H4')],
       info=['Aktorplatine: IRF4905, IRLZ44N, TC4428', 'empfängt Befehle, schaltet Lasten', 'sendet Rückmeldung']),
  dict(id='dashboard', nr=4, name='DASHBOARD', sub='Anzeigen, bedienen', ende=True, platine='WLAN-DASHBOARD', jp=True,
       j5=[('D0', 'frei'), ('D1', 'frei'), ('D4', 'frei'), ('D5', 'frei'), ('D6', 'frei'), ('D7', 'frei')],
       wlan=['keine Platine an J5 · J5 frei',
             'Webseite über WLAN im Browser:',
             'Handy, Tablet oder Mac',
             'zeigt alle Knoten: 0x180, 0x280,',
             '0x300, 0x310, Lebenszeichen 0x700+n',
             'bedient: Stopp 0x040, Sollwerte 0x200,',
             'Diagnose 0x7E0+n an jeden Knoten'],
       info=[]),
]
DY = 70                             # Platz für die Betriebsart „allein“ je Knoten
YH, YL, YG = 742+DY, 772+DY, 802+DY # Busleitungen CANH, CANL, GND

o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="title description" version="1.1" style="display:block;width:100%;height:auto;max-width:100%;background:#F4F7FA">')
o.append('<title id="title">CAN-Lernprüfstand: vier Knoten BMS, Sensor, Aktor und Dashboard</title>')
o.append('<desc id="description">Skalierbare Vektorgrafik, Entwurf vom 21.11.2026. Vier gleiche Knotenplatinen mit je XIAO ESP32-S3 und DEBO CAN MCP2518, Verbindung zum Modul unverändert wie bei Knoten A und B. Reihenfolge entlang der Busleitung: BMS, Sensor, Aktor, Dashboard. JP1 und damit der 120-Ohm-Abschluss nur an den beiden Enden BMS und Dashboard geschlossen, bei Sensor und Aktor offen. Knotenplatine V0.2: J5 als Wannenstecker 2x5 mit D0, D1, D4 bis D7. Jeder Knoten arbeitet allein mit LED1 an D0 und Taster S1 an D1 (JP2 und JP3 gesteckt, J5 frei, nur über CAN vernetzt) oder mit seiner Platine an J5: BMS-Platine (X11), Sensorplatine (X41) oder Aktorplatine (X21). Belegt die Platine D0 und D1, werden JP2 und JP3 gezogen; an der Aktorplatine sind D0 und D1 frei, JP2 und JP3 bleiben gesteckt. Das Dashboard bekommt keine Platine: J5 bleibt frei, JP2 und JP3 gesteckt, und es stellt über WLAN eine Webseite bereit, die auf Handy, Tablet oder Mac alle Knoten anzeigt und bedient. Botschaften und Kennungen sind ein Vorschlag.</desc>')
meta = {'title': 'CAN-Lernprüfstand · vier Knoten', 'date': '2026-11-21', 'status': 'entwurf',
        'bus_order': [k['name'] for k in KN], 'termination': {k['name']: ('JP1 zu, 120 Ω' if k['ende'] else 'JP1 offen') for k in KN},
        'j5': {k['name']: dict(k['j5']) for k in KN},
        'betriebsart': {'allein': 'JP2 und JP3 gesteckt: LED1 an D0, Taster S1 an D1, J5 frei, nur CAN (Festlegung A5, F11)',
                        'mit_platine': {'BMS': 'BMS-Platine an J5 über X11, JP2 und JP3 gezogen (D0, D1 an J5)',
                                        'SENSOR': 'Sensorplatine an J5 über X41, JP2 und JP3 gezogen (D0, D1 an J5)',
                                        'AKTOR': 'Aktorplatine an J5 über X21, JP2 und JP3 bleiben gesteckt (D0, D1 frei)',
                                        'DASHBOARD': 'keine Platine, J5 frei, JP2 und JP3 gesteckt; WLAN-Webseite für Handy, Tablet oder Mac zeigt alle Knoten (0x180, 0x280, 0x300, 0x310, 0x700+n) und bedient sie (0x040, 0x200, Diagnose 0x7E0+n)'}},
        'can': {'festlegung': 'Kennungen, Takte und Zeitüberwachung: Festlegung A6 (Nutzer, 21.11.2026) in doku/Anforderungen.md; Signale und Lage im Rahmen: Vorschlag in firmware/can_4k/pruefstand_4k.dbc',
                'bitrate': 'Classic CAN 500 kbit/s wie lab_can.dbc (Festlegung A6)',
                'kennungen': 'getrennt vom Laborkatalog lab_can.dbc (0x080-0x083, 0x100-0x103, 0x110-0x113, 0x120/0x121, 0x130/0x131, 0x140/0x141, 0x7AA/0x7AB): früher 0x080 Stopp und 0x100 BMS, das kollidierte mit A_PING und A_LED_BEFEHL',
                'stopp': '0x040 trägt einen Zustand (Stopp an/aus), zyklisch 100 ms und bei Änderung sofort; fehlt 0x040, 0x200 oder 0x300 länger als 300 ms, schaltet der Aktor alle Ausgänge ab und meldet den Grund in 0x280 (stopp_fehlt, soll_fehlt, strommessung_fehlt; Möglichkeit A, Nutzer, 21.11.2026)',
                'strom': 'Aktor liest den Strom an J22 aus 0x300 (Sender BMS-Knoten mit INA226, Nutzer 21.11.2026) und schaltet über 8 A selbst ab (Grenze aus der Festlegung J22, 21.11.2026); Raumtemperatur in 0x310',
                'abstand': '0x310 mit 100 ms statt 50 ms: der HC-SR04 braucht üblich mindestens 60 ms je Messung (allgemeine Herstellerangabe, Datenblatt HC-SR04P nicht im Projekt)',
                'taster': 'Taster S1 in 0x700+n: bei Änderung sofort, sonst jede Sekunde',
                'diagnose': 'UDS-Konvention: Anfrage 0x7E0+n, Antwort 0x7E8+n; n = 1 BMS, 2 Sensor, 3 Aktor, 4 Dashboard',
                'dashboard': 'ein Knoten gilt nach drei fehlenden Lebenszeichen (3 s) als abwesend',
                'buslast': '64 Rahmen je Sekunde zu höchstens 135 Bit, 1,73 % bei 500 kbit/s (make -C firmware can-4k-pruefen)'}, 'node_board': 'Knotenplatine V0.2, J5 2x5: 1 D0, 2 D1, 3 D4, 4 D5, 5 D6, 6 D7, 9 GND, 10 3V3'}
o.append('<metadata id="schematic-metadata">' + html.escape(json.dumps(meta, ensure_ascii=False, indent=1), quote=False) + '</metadata>')
r(0, 0, W, H, fill='#F4F7FA', stroke='none', sw=0)
o.append(f'<rect x="64" y="37" width="46" height="5" rx="2.5" fill="{TEAL}"/>')
t(125, 46, 'VERDRAHTUNG & AUFGABEN · ENTWURF', 16, MUT, 700, extra=' letter-spacing="1.7"')
t(64, 106, 'CAN-Lernprüfstand · vier Knoten', 48, TXT, 700)
t(64, 147, 'Vier gleiche Knotenplatinen V0.2 · allein mit LED und Taster oder mit Platine an J5 · Dashboard über WLAN', 24, MUT)
r(1510, 44, 346, 82, 16)
t(1683, 78, '4 × XIAO + 4 × CAN', 25, TXT, 700, 'middle'); t(1683, 106, 'Abschluss nur an den Enden', 16, MUT, a='middle')

for i, k in enumerate(KN):
    x = 48 + i*460; w = 444; mx = x + 330
    o.append(f'<g id="knoten-{k["id"]}" data-rolle="{e(k["name"])}" data-abschluss="{"JP1 zu" if k["ende"] else "JP1 offen"}">')
    r(x, 180, w, 500+DY, 21)
    o.append(f'<rect x="{x+20}" y="200" width="34" height="29" rx="7" fill="{TEAL}"/>')
    t(x+37, 221, k['nr'], 19, '#FFFFFF', 700, 'middle')
    t(x+68, 222, k['name'], 22, TXT, 700); t(x+w-20, 222, k['sub'], 16, MUT, a='end')
    def chip(xr, y, s, zu):
        bw = 8*len(s)+18
        o.append(f'<rect x="{xr-bw}" y="{y-17}" width="{bw}" height="23" rx="7" fill="{"#DFEEE7" if zu else "#F1E6D6"}"/>')
        t(xr-bw/2, y, s, 13, '#256E51' if zu else '#95601D', 700, 'middle')
    # Betriebsart 1: allein, nur CAN
    o.append(f'<rect x="{x+20}" y="244" width="{w-40}" height="64" rx="12" fill="#F4F7FA" stroke="{LINE}" stroke-width="1.2"/>')
    t(x+36, 270, '① ALLEIN · NUR CAN', 15, TEAL, 700); chip(x+w-32, 270, 'JP2/3 gesteckt', True)
    t(x+36, 294, 'LED1 an D0, Taster S1 an D1, J5 frei', 14, TXT)
    # Betriebsart 2: Platine an J5
    o.append(f'<rect x="{x+20}" y="318" width="{w-40}" height="222" rx="12" fill="#F4F7FA" stroke="{LINE}" stroke-width="1.2"/>')
    t(x+36, 344, f'② {k["platine"]}', 15, TEAL, 700)
    chip(x+w-32, 344, 'JP2/3 gesteckt' if k['jp'] else 'JP2/3 gezogen', k['jp'])
    if k.get('wlan'):
        for j, s in enumerate(k['wlan']):
            t(x+36, 372 + j*22, s, 15, MUT if j == 0 else TXT)
    else:
        for j, (pin, s) in enumerate(k['j5']):
            y = 370 + j*21
            t(x+36, y, pin, 16, TEAL, 700, fam=FM); t(x+76, y, s, 15, TXT if s != 'frei' else MUT, fam=FM)
    for j, s in enumerate(k['info']):
        t(x+36, 497 + j*17, s, 14, MUT)
    # XIAO und Modul
    YX = 490+DY
    r(x+20, YX, 170, 110, 15, '#EAF4F3', '#A9CBC8', 2); r(x+254, YX, 170, 110, 15, '#EDF2F8', '#B9C9DA', 2)
    t(x+105, YX+42, 'XIAO', 24, TEAL, 700, 'middle'); t(x+105, YX+70, 'ESP32-S3', 19, TXT, 700, 'middle')
    t(x+339, YX+42, 'DEBO CAN', 19, TXT, 700, 'middle'); t(x+339, YX+70, 'MCP2518', 21, TXT, 700, 'middle')
    p(f'M{x+190} {YX+38} L{x+254} {YX+38}', '#28679D', 3); p(f'M{x+190} {YX+72} L{x+254} {YX+72}', '#28679D', 3)
    t(x+222, YX+25, 'SPI', 13, MUT, 700, 'middle'); t(x+222, YX+95, '+INT', 13, MUT, 700, 'middle')
    t(x+105, YX+100, 'LED1 D0 · S1 D1 · JP2/3', 12, MUT, a='middle')
    # Abzweige zum Bus
    xh, xl, xg = mx-34, mx+6, mx+46
    p(f'M{xh} {600+DY} L{xh} {YH}', CANH, 3.5); p(f'M{xl} {600+DY} L{xl} {YL}', CANL, 3.5); p(f'M{xg} {600+DY} L{xg} {YG}', GND, 3)
    for xx, yy, col in ((xh, YH, CANH), (xl, YL, CANL), (xg, YG, GND)):
        o.append(f'<circle cx="{xx}" cy="{yy}" r="5" fill="{col}"/>')
    if k['ende']:
        p(f'M{xh} {640+DY} L{xh-0} {640+DY}', TXT, 2.5)
        p(f'M{xh} {642+DY} L{xh-26} {642+DY} L{xh-26} {652+DY} M{xh-26} {690+DY} L{xh-26} {700+DY} L{xl} {700+DY}', TXT, 2.5)
        r(xh-36, 652+DY, 20, 38, 0, '#FFFFFF', TXT, 2.5)
        o.append(f'<circle cx="{xh}" cy="{642+DY}" r="4" fill="{CANH}"/><circle cx="{xl}" cy="{700+DY}" r="4" fill="{CANL}"/>')
        t(xh-46, 668+DY, '120 Ω', 15, TXT, 700, 'end')
        o.append(f'<rect x="{xh-112}" y="{676+DY}" width="66" height="24" rx="7" fill="#DFEEE7"/>')
        t(xh-79, 693+DY, 'JP1 zu', 14, '#256E51', 700, 'middle')
    else:
        o.append(f'<rect x="{xh-112}" y="{650+DY}" width="78" height="24" rx="7" fill="#F1E6D6"/>')
        t(xh-73, 667+DY, 'JP1 offen', 14, '#95601D', 700, 'middle')
    o.append('</g>')

o.append('<g id="can-bus">')
p(f'M70 {YH} L1850 {YH}', CANH, 4, ' id="CANH"'); p(f'M70 {YL} L1850 {YL}', CANL, 4, ' id="CANL"'); p(f'M70 {YG} L1850 {YG}', GND, 3.5, ' id="GND"')
t(64, YH-8, 'CAN_H · Weiß', 15, CANH, 700); t(64, YL-8, 'CAN_L · Blau', 15, CANL, 700); t(64, YG-8, 'CAN_GND · Schwarz', 15, GND, 700)
t(960, 834+DY, 'Linienstruktur mit kurzen Stichleitungen · CANH und CANL verdrillt · GND mitführen · Kreuzungen ohne Punkt ohne Kontakt', 16, MUT, a='middle')
o.append('</g>')

# Botschaften
o.append('<g id="botschaften">')
r(64, 852+DY, 1000, 262, 18)
t(88, 882+DY, 'BOTSCHAFTEN · FESTGELEGT A6 · CLASSIC 500 KBIT/S', 17, TEAL, 700, extra=' letter-spacing="1"')
cols = (88, 170, 320, 900)
for x, s in zip(cols, ('ID', 'Sender', 'Inhalt', 'Takt')): t(x, 908+DY, s, 14, MUT, 700, fam=FM)
p(f'M88 {916+DY} L1040 {916+DY}', LINE, 1.2)
# Kennungen getrennt vom Laborkatalog firmware/src/can/lab_can.dbc (0x080-0x083, 0x100-0x141, 0x7AA/0x7AB),
# damit Laborfirmware und Vier-Knoten-Firmware am selben Bus laufen koennen (Pruefung CAN-Botschaften, 21.11.2026).
# Diagnose nach UDS-Konvention je Knoten ein Paar: Anfrage 0x7E0+n, Antwort 0x7E8+n, n = KN[...]['nr'].
rows = (('0x040', 'Dashboard', 'Stoppanforderung (Zustand), Klemme 15', '100 ms + sofort'),
        ('0x180', 'BMS', 'Spannung, Strom, Ladezustand, Fehler', '100 ms'),
        ('0x200', 'Dashboard', 'Sollwerte Aktor: Richtung, PWM, Relais', '100 ms'),
        ('0x280', 'Aktor', 'Istzustand: Ausgänge, Relais, RÜCK, Fehler', '100 ms'),
        ('0x300', 'BMS', 'Strom J22, Spannung (INA226)', '100 ms'),
        ('0x310', 'Sensor', 'dunkel, Helligkeit, Abstand, Drehzahl, Temperatur', '100 ms'),
        ('0x700+n', 'jeder', 'Lebenszeichen, Softwarestand, Taster S1', '1 s + Änderung'),
        ('0x7E0+n', 'Dashboard', 'Diagnoseanfrage an Knoten n', 'auf Anfrage'),
        ('0x7E8+n', 'Knoten n', 'Diagnoseantwort: Fehlerspeicher', 'auf Anfrage'))
for j, row in enumerate(rows):
    for x, s in zip(cols, row): t(x, 938+DY + j*20, s, 14, TXT, fam=FM)
o.append('</g>')

o.append('<g id="hinweise">')
r(1080, 852+DY, 776, 262, 18)
t(1104, 882+DY, 'HINWEISE', 17, TEAL, 700, extra=' letter-spacing="1"')
for j, s in enumerate(('Allein: JP2, JP3 gesteckt; Platine an D0/D1: gezogen.',
                       'JP1 nur am BMS und am Dashboard geschlossen.',
                       'Prüfung ohne Spannung: CANH gegen CANL misst 60 Ω.',
                       'Kleinere ID gewinnt: Stoppanforderung vor BMS.',
                       'Fehlt 0x040, 0x200 oder 0x300 > 300 ms: Aktor schaltet ab.',
                       'Aktor liest 0x300: über 8 A an J22 schaltet er ab; Grund in 0x280.',
                       'n = 1 BMS, 2 Sensor, 3 Aktor, 4 Dashboard.',
                       'Getrennt von lab_can.dbc (0x080–0x141, 0x7AA/0x7AB).',
                       'Sensor und Aktor: zwei Adern je K3, Zwillings-Aderendhülsen.',
                       '5 V vom Wandler über J6, D1 und JP4; USB nur bei gezogener JP4.')):
    y = 910+DY + j*20
    o.append(f'<rect x="1104" y="{y-10}" width="7" height="7" fill="{TEAL}"/>'); t(1120, y, s, 15)
o.append('</g>')
t(64, H-17, 'Funktionsschaltbild · keine physische Pinlage · Kennungen und Takte: Festlegung A6 (21.11.2026) · Katalog firmware/can_4k/pruefstand_4k.dbc', 14, MUT)
t(1856, H-17, f'21.11.2026 · {W} × {H} · SVG', 14, MUT, a='end')
o.append('</svg>')
svg = add_register('\n'.join(o), 'vier')
open(OUT, 'w', encoding='utf-8').write(svg + '\n')
print('geschrieben', OUT)
