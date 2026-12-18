"""Alle SVGs, den Drucksatz und die PDF-Lesezeichen aus den Projektquellen erzeugen."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from leitungen import ROOT, NS, TITLE, sections, table_content

PLANS = [
 ('vier','gen_vier_knoten.py','CAN_Lernpruefstand_4x_Knoten_16x9.svg'),
 ('akku','gen_akku_bms_schaltplan.py','CAN-Lernpruefstand-Akku-BMS-Schaltplan.svg'),
 ('knoten','gen_knoten_v02.py','CAN-Lernpruefstand-Knotenplatine-V02-Schaltplan.svg'),
 ('sensor','gen_sensor_schaltplan.py','CAN-Lernpruefstand-Sensorknoten-Schaltplan.svg'),
 ('aktor','gen_aktor_schaltplan.py','CAN-Lernpruefstand-Aktorplatine-Schaltplan.svg'),
 ('zwei','gen_zwei_knoten.py','CAN_Lernpruefstand_2x_XIAO_2x_MCP2518_16x9.svg'),
]

def register_pages(plan):
    # Abschnitte möglichst zusammenhalten, lange Tabellen mit neuem Kopf fortsetzen.
    page = {}
    for heading, original in sections(plan).items():
        left=list(original)
        while left:
            if len(left)<=16 and page and table_content(plan,{**page,heading:left})[1]>1310:
                yield page
                page={}
            n=len(left)
            while n and table_content(plan,{**page,heading:left[:n]})[1]>1310:
                n-=1
            if n:
                page[heading]=left[:n]
                left=left[n:]
            if left:
                yield page
                page={}
                heading=heading.split(' (Fortsetzung)')[0]+' (Fortsetzung)'
    if page:
        yield page

def create_pdf():
    import pymupdf
    with TemporaryDirectory() as d:
        tmp=Path(d)
        out=pymupdf.open()
        toc=[]
        def insert(svg, title, level):
            (tmp/'blatt.svg').write_text(svg,encoding='utf-8')
            subprocess.run(['inkscape',str(tmp/'blatt.svg'),
                            '--export-filename='+str(tmp/'blatt.pdf')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
            with pymupdf.open(tmp/'blatt.pdf') as src:
                page=out.new_page(width=1190.55,height=841.89) # A3 quer
                box=pymupdf.Rect(16,16,page.rect.width-16,page.rect.height-16)
                page.show_pdf_page(box,src,0)
            toc.append([level,title,len(out)])
        for key,_,name in PLANS:
            r=ET.parse(ROOT/name).getroot()
            h=int(r.attrib.pop('data-schaltbild-hoehe'))
            r.set('viewBox',f'0 0 1920 {h}')
            r.set('width','1920');r.set('height',str(h))
            # Die skalierbaren SVGs haben im Browser eine flexible Breite.
            r.attrib.pop('style',None)
            r.remove(r.find(f'{{{NS}}}g[@id="leitungsverzeichnis"]'))
            insert(ET.tostring(r,encoding='unicode'),TITLE[key],1)
            for i,groups in enumerate(register_pages(key),1):
                content,h=table_content(key,groups)
                svg=f'<svg xmlns="{NS}" width="1920" height="1358" viewBox="0 0 1920 1358"><rect width="1920" height="1358" fill="white"/>{content}</svg>'
                insert(svg,f'{TITLE[key]} · Leitungsverzeichnis {i}',2)
        with pymupdf.open(ROOT/'vorlagen'/'Knoten_V02_KiCad.pdf') as src:
            out.insert_pdf(src)
        toc.append([1,'Knotenplatine V0.2 · KiCad-Originalblatt',len(out)])
        out.set_toc(toc)
        out.set_metadata({'title':'CAN-Lernprüfstand · Schaltpläne und Leitungsverzeichnisse','author':'CAN-Lernprüfstand'})
        target=ROOT/'CAN_Lernpruefstand_Schaltplan.pdf'
        staging=tmp/'satz.pdf'
        out.save(staging,garbage=4,deflate=True)
        out.close()
        target.write_bytes(staging.read_bytes())

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nur-svg',action='store_true',help='ohne Inkscape und PyMuPDF')
    args=parser.parse_args()
    for _,script,name in PLANS:
        subprocess.run([sys.executable,str(ROOT/script),str(ROOT/name)],check=True)
    if not args.nur_svg:
        create_pdf()
