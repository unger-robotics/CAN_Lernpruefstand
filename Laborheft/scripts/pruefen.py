#!/usr/bin/env python3
"""Abgleich der SVG-, Markdown-, TeX- und CSV-Quellen mit dem Projektstand."""
from pathlib import Path
import csv
import re
from collections import Counter
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
src = root/'quellen/CAN_Lernpruefstand'
def read(p):
    return p.read_text(encoding='utf-8-sig')

def table(name):
    with (root/'protokolle'/name).open(encoding='utf-8-sig',newline='') as f:
        rows = list(csv.DictReader(f,delimiter=';'))
    assert all(None not in r and None not in r.values() for r in rows),name
    return rows

svg = sorted((root/'images').glob('*/*.svg'))
assert len(svg)==19 and sum(p.parent.name=='grundlagen' for p in svg)==5
for p in svg:
    doc = ET.parse(p).getroot()
    assert doc.get('viewBox')=='0 0 1920 1080' and doc.get('preserveAspectRatio')=='xMidYMid meet', p
    assert 'width' not in doc.attrib and 'height' not in doc.attrib,p
    tags = Counter(e.tag.split('}')[-1] for e in doc.iter())
    ids = [e.get('id') for e in doc.iter() if e.get('id')]
    assert len(set(ids))==len(ids) and tags['text'] and tags['g'],p
    assert not any(tags[k] for k in ('script','image','foreignObject')),p
    assert p.with_suffix('.pdf').exists(),p
for p in (root/'README.md',root/'docs/Lernnotiz-Busprotokolle.md',root/'CAN-Versuchsreihe.md',
          root/'I2C-Probe/README.md',root/'protokolle/README.md',root/'PRUEFUNG.md'):
    for path in re.findall(r'\]\(([^)]+)\)',read(p)):
        if path.startswith(('http://','https://','#','mailto:')):
            continue
        path = path.split('#')[0]
        base = root if path.startswith('images/') else p.parent
        assert (base/path).exists(),(p.name,path)
note = read(root/'docs/Lernnotiz-Busprotokolle.md')
assert len(re.findall(r'\]\(images/grundlagen/.+?\.svg\)\{width=100%\}',note))==5
assert note.count('**KI:**')==1
assert len(re.findall(r'\]\(images/messlabor/.+?\.svg\)',read(root/'CAN-Versuchsreihe.md')))==14
for p in (root/'docs').glob('*.tex'):
    assert '/workspace/' not in read(p) and '/mnt/data/' not in read(p), p

heft = read(root/'docs/CAN-Laborheft.tex')
labels = re.findall(r'\\Messwerte\{(.+?)\}\{(.+?)\}\{(.+?)\}\n',heft)
assert len(labels)==12
expected = {f'V{i:02}':[x.replace('\\DeltaZeichen{}','Δ').replace('\\OhmZeichen{}','Ω') for x in lbl]
            for i,lbl in enumerate(labels,1)}
expected['V06b']=['Bit bei 12,5 µs','Bit bei 13,5 µs','Kennungslänge / Bit']
assert '}{'+'}{'.join(expected['V06b'])+'}' in heft
pages = {f'V{i:02}':i+(3 if i<10 else 4) for i in range(1,13)}
pages['V06b']=17
rows=table('Messprotokoll.csv')
assert len(rows)==65 and len(rows[0])==36
assert Counter(r['Versuch'] for r in rows)==dict(V01=3,V02=3,V03=3,V04=3,V05=6,V06=3,V06b=3,
                                                 V07=3,V08=6,V09=10,V10=6,V11=12,V12=4)
keys=set()
for r in rows:
    v=r['Versuch']
    assert [r[f'Messgröße {i}'] for i in (1,2,3)]==expected[v],v
    assert int(r['Heftseite'])==pages[v]
    assert all(r[k]=='' for k in r if k.startswith('Messwert') or k=='Befund'),v
    keys.add((v,r['Variante'],r['Lauf']))
assert len(keys)==len(rows)
mapping=table('Feldzuordnung.csv')
assert len(mapping)==len({r['PDF-Feld'] for r in mapping})==85
for r in mapping:
    assert all(x in rows[0] for x in r['CSV-Spalte'].split(' | ')),r
    if re.fullmatch(r'V\d{2}b?_[123]',r['PDF-Feld']):
        assert r['Beschriftung']==expected[r['Versuch']][int(r['PDF-Feld'][-1])-1]
    if r['PDF-Feld'].startswith('FD_Erg_'):
        assert r['Beschriftung']==r['CSV-Spalte'] and r['Beschriftung'] in heft
lab=read(src/'firmware/src/can/lab_can.dbc')
vier=read(src/'firmware/can_4k/pruefstand_4k.dbc')
for canid,name in [(0x120,'A_HEARTBEAT'),(0x121,'B_HEARTBEAT'),(0x100,'A_LED_BEFEHL'),(0x113,'B_QUITTUNG')]:
    assert f'BO_ {canid} {name}: 8 ' in lab
bms=vier.split('BO_ 768 BMS_STROM: 8 ')[1].split('BO_')[0]
assert 'spannung : 16|16@1+ (0.001,0)' in bms
mv=int.from_bytes(bytes.fromhex('25 80'),'big')*1.25
assert mv==12000 and int(mv).to_bytes(2,'little')==bytes.fromhex('E0 2E')
pins = read(src/'knoten/scripts/soll/verbindungen_soll.csv')
wires = read(src/'doku/schaltplan/Leitungsverzeichnis.csv')
for i,name in enumerate(('GND','SCK','MOSI','MISO','nCS','INT'),1):
    assert f'{name};J4;{i};' in pins
for i,name in enumerate(('D0','D1','D4','D5'),1):
    assert f'J5 Pin {i} Signal {name} ' in pins
    role,slot=('BMS','X11') if i<3 else ('SEN','X41')
    assert f'{role} J5/{i};{slot}/{i};{role} · '+('SDA' if i%2 else 'SCL') in wires
print('19 SVGs, lokale Verweise, 65 Protokollzeilen, 85 Feldzuordnungen, beide DBC-Dateien, J4 und J5 geprüft.')

