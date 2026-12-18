"""Gemeinsame Kabelbaumtabelle für die SVG-Schaltbilder. Nur Python-Standardbibliothek."""
from collections import defaultdict
import csv
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
FIELDS = ('Funktion', 'Aderfarbe', 'Querschnitt', 'Start', 'Ziel', 'Beschriftung')
NOTES = {
    'akku': ['B_MINUS liegt auf der Zellseite. Der gemeinsame Rückleiter der Verbraucher ist 0V_P an P−. S11 schaltet nur den Wandler U14.',
             'X15 ist ein 2-poliger DEUTSCH DTM (KALI-1402). Beide Hälften tragen dieselbe Knotenkennung. Kammer 1 führt 5V_EXT, Kammer 2 den Rückleiter. XT60 nur an der Ladebuchse X13.',
             'U14 Sollwert 5,2 V. U11 JBD SP04S010A: J1 3S-Belegung (7.2) mit der gelieferten Revision prüfen. J4/1 GND ist B−, nur über die Trennstufe. J5/4 = D5/RX, J5/3 = D4/TX.',
             'F21 hat 10 A. Der Pack trägt 8 A dauernd: J22 und Eingang U14 zusammen. Mit U14 voll belastet (1,28 A) bleiben für J22 höchstens 6,7 A.',
             'BMS-Platine an Knoten 1: X11 ↔ J5 ist ein 10-poliges Flachbandkabel, Pin 1 am Dreieck, JP2 und JP3 gezogen.',
             'BMS-Platine (Europlatine): S11, U14, R43, U41, U12, U13, X11, X12, J11 bis J13, J41, J42. F21 sitzt im fliegenden Halter dicht am Akku.'],
    'aktor': ['X21 ↔ J5 ist ein 10-poliges Flachbandkabel. Pin 1 am Dreieck ausrichten. Freie Positionen führen keine externe Funktion.',
              'J22 + liegt hinter F21 und R43. An J23 wechselt die Polarität mit der Richtung. Für den LED-Streifen liegt D22 in Reihe mit Ausgang A.',
              'J24 ist der eigene H4-Zweig. Klemme 87 führt geschaltetes Lastplus.',
              'Brücke und H4 laufen über J22 + und J22 −, zusammen bis 8 A Dauerlast. Packgrenze 8 A mit U14: bei voll belastetem U14 J22 höchstens 6,7 A. F21 hat 10 A.',
              'X21 führt nur Steuerleitungen und Daten; X21/9 liegt auf der Aktorplatine über F22 (PTC 0,1 A) an Masse.'],
    'sensor': ['X41 ↔ J5 ist ein 10-poliges Flachbandkabel. Pin 1 am Dreieck ausrichten. Die JP2- und JP3-Brücken am Sensorknoten sind offen.',
               'Die Strommessung (U41, R43, J41, J42) sitzt am BMS-Knoten, siehe Plan Akku und BMS. J43/1 = NTC_RAUM (U42/A0), J43/2 = NTC_0V (GND). J45 ist ein späterer Ausbau.',
               'Prüfwert zwischen J43/1 und J43/2 bei 3,3 V und R44 = RT41 = 10 kΩ: 1,65 V. Beim Erwärmen sinkt die Spannung.'],
    'knoten': ['J5 ist rollenabhängig. Die Tabellen zeigen die Flachbandkabel zur BMS-Platine, zum Sensor und zum Aktor. Das Dashboard hat keine Platine an J5.',
               'J3/1 und J3/2 sind GND. Projektwahl: an Zwischenknoten Eingang über J3/1, Ausgang über J3/2. CAN_H und CAN_L liegen am Modul-K3.',
               'J4 ist eine Messleiste: 1 GND · 2 SCK · 3 MOSI · 4 MISO · 5 nCS · 6 INT. J1/J2, J4 und TP1 gehören zur Platine.'],
    'vier': ['Allein: JP2 und JP3 gesteckt, LED1 an D0, Taster S1 an D1, J5 frei. Mit Platine an J5: JP2 und JP3 gezogen, an der Aktorplatine gesteckt (D0, D1 frei).',
             'Reihenfolge BMS → SEN → AKT → DASH. CAN_H und CAN_L abschnittsweise miteinander verdrillen. Busmasse separat über J3 führen.',
             'BMS-UART: J5/4 (D5/RX) empfängt, J5/3 (D4/TX) sendet. JBD J4: GND = B−, Pegel und Trennstufe offen.',
             'Das Dashboard hat keine Platine an J5: Es zeigt und bedient alle Knoten über eine WLAN-Webseite auf Handy, Tablet oder Mac. Flachbandkabel zur BMS-Platine siehe Plan Akku und BMS.'],
    'zwei': ['Zweiknoten-Lernaufbau mit Einzeladern. Jede lokale Leitung trägt A oder B am Etikett. Die 5-V-Versorgung bleibt je Knoten lokal.',
             'Nur CAN_H, CAN_L und CAN_GND verbinden die Knoten. Die beiden CAN-Datenadern verdrillen, Abschluss JP1 an beiden Enden schließen.']
}
TITLE = {'vier':'Vier Knoten', 'akku':'Akku und BMS', 'knoten':'Knotenplatine V0.2',
         'sensor':'Sensorknoten', 'aktor':'Aktorplatine', 'zwei':'Zwei Knoten'}
COLS = (78, 380, 585, 730, 1090, 1480)

def sections(plan):
    groups = defaultdict(list)
    with (ROOT/'Leitungsverzeichnis.csv').open(encoding='utf-8-sig', newline='') as file:
        for row in csv.DictReader(file, delimiter=';'):
            if plan in row['Plan'].split():
                groups[row['Abschnitt']].append(row)
    return groups

def text(x, y, value, size=19, color='#19334A', bold=False, mono=False):
    family = 'DejaVu Sans Mono,monospace' if mono else 'DejaVu Sans,Arial,sans-serif'
    weight = 700 if bold else 400
    return (f'<text x="{x}" y="{y}" style="font-family:{family};font-size:{size}px;'
            f'font-weight:{weight};fill:{color}">{escape(value)}</text>')

def table_content(plan, groups):
    parts = [text(78, 50, TITLE[plan].upper()+'   /   KABELBAUM',18,'#087379',True),
             text(78, 104, 'Leitungsverzeichnis',42,bold=True),
             text(78, 145, 'Farbwahl für den Eigenbau · Linienfarben im Schaltbild zeigen die Netze · beide Aderenden gleich beschriften',21)]
    y = 185
    for note in NOTES[plan]:
        parts.append(text(78,y,note,18)); y += 28
    y += 14
    for section, rows in groups.items():
        parts.append(f'<rect x="64" y="{y}" width="1792" height="45" rx="5" fill="#DCEBEC"/>')
        parts.append(text(78,y+30,section,23,'#12595C',True))
        y += 48
        for x, field in zip(COLS,FIELDS):
            parts.append(text(x,y+27,field,18,'#4E6273',True))
        y += 39
        for i,row in enumerate(rows):
            if i%2==0:
                parts.append(f'<rect x="64" y="{y}" width="1792" height="37" fill="#F0F4F7"/>')
            for j,(x,field) in enumerate(zip(COLS,FIELDS)):
                parts.append(text(x,y+25,row[field],18,bold=j==5,mono=j==5))
            y += 37
        y += 23
    for s in ['Farben sind Projektfestlegungen. CAN Weiß/Blau folgt dem Kabelbeispiel Beckhoff ZB5200. Grün-Gelb bleibt dem Schutzleiter vorbehalten.',
              '¹ Bei Herstelleradern gilt die tatsächliche Belegung.',
              'Flachband: graue Adern, roter Rand an Pin 1 als Projektwahl. NC = unbeschaltet. Quellen und Geltungsbereich stehen in links.md.',
              'Querschnitt: Lastpfad 1,5 mm² (mindestens 1,0 für 10 A), Kabelbaum 5 V 0,75 mm² (Kontakte X15), CAN 0,5 mm² (Aderendhülsen Modul-K3).',
              'Flachband 0,08 mm² am vorhandenen Kabel prüfen. 0,25 mm² für Signale ist ein Vorschlag. Hersteller = Originalader, Querschnitt laut Lieferung.']:
        parts.append(text(78,y+14,s,17,'#4E6273')); y+=26
    return ''.join(parts), y+28

def add_register(svg,plan):
    root=ET.fromstring(svg)
    width,oldheight=map(int,root.get('viewBox').split()[2:])
    content,height=table_content(plan,sections(plan))
    root.set('viewBox',f'0 0 {width} {oldheight+height}')
    root.set('data-schaltbild-hoehe',str(oldheight))
    desc=root.find(f'{{{NS}}}desc')
    if desc is not None:
        desc.text=(desc.text or '')+' Das Leitungsverzeichnis folgt unter dem Schaltbild.'
    group=ET.fromstring(f'<g xmlns="{NS}" id="leitungsverzeichnis" transform="translate(0 {oldheight})"><rect width="{width}" height="{height}" fill="white"/>{content}</g>')
    root.append(group)
    return ET.tostring(root,encoding='unicode')
