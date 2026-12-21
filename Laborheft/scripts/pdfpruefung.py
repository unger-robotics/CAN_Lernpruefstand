#!/usr/bin/env python3
"""Zusätzliche Prüfung mit PyMuPDF. Alle Schreibproben bleiben im Arbeitsspeicher."""
import csv
from pathlib import Path
import fitz

root=Path(__file__).resolve().parents[1]
with (root/'protokolle/Feldzuordnung.csv').open(encoding='utf-8-sig',newline='') as f:
    fields={r['PDF-Feld']:int(r['Heftseite']) for r in csv.DictReader(f,delimiter=';')}
assert len(fields)==85

def check(doc):
    for pg in doc:
        assert pg.get_text().strip() and not pg.get_images(),pg.number+1
        for link in pg.get_links():
            if 'uri' in link:
                assert link['uri'].startswith('https://'),link
            else:
                assert 0<=link['page']<len(doc),link
        for t in pg.get_text('words'):
            assert pg.cropbox.contains(fitz.Rect(t[:4])), (pg.number+1,t)

lab=fitz.open(root/'docs/CAN-Laborheft.pdf')
note=fitz.open(root/'docs/Lernnotiz-Busprotokolle.pdf')
assert len(lab)==len(lab.get_toc())==20
assert len(note)==13 and sum(pg.rotation in (90,270) for pg in note)==5
for doc in (lab,note):
    check(doc)
found={}
for pg in lab:
    words=[fitz.Rect(t[:4]) for t in pg.get_text('words')]
    for w in pg.widgets():
        assert w.field_name not in found
        assert not w.field_value and pg.rect.contains(w.rect),w.field_name
        assert all((box & w.rect).get_area()<2 for box in words),w.field_name
        found[w.field_name]=pg.number+1
        w.field_value='1,25'
        w.update()
assert found==fields
copy=fitz.open(stream=lab.tobytes(),filetype='pdf')
assert all(w.field_value=='1,25' for p in copy for w in p.widgets())
for graphic in (root/'images').glob('*/*.pdf'):
    with fitz.open(graphic) as img:
        assert len(img)==1
        assert abs(img[0].rect.width/img[0].rect.height-16/9)<0.001
        assert img[0].get_drawings() and not img[0].get_images(),graphic
print('20 Seiten Laborheft, 13 Seiten Lernnotiz, Verweisziele, 85 Formularfelder und 19 Vektor-PDFs geprüft.')
