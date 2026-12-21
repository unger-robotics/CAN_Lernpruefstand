#!/usr/bin/env python3
"""Übersetzt die Lernnotiz im Projektstamm mit den Filtern aus schreiben_md_pdf."""
from pathlib import Path
import subprocess as sp
import sys
import re

base = Path('docs/Lernnotiz-Busprotokolle')
md = base.with_suffix('.md').read_text(encoding='utf-8')
def out(args, data):
    return sp.run(args, input=data, text=True, encoding='utf-8', stdout=sp.PIPE, check=True).stdout

def meta(key):
    return re.search(r'^'+key+r': *"([^"]+)" *$',md,flags=re.M).group(1)

tags = out([sys.executable,'latex/tags.py'], md).strip()
data = out([sys.executable,'latex/prewiki.py'], md)
filters = 'callouts tabellenkopf linkfussnoten codeblock tabellenumbruch mdcode loesungen querformat feinsatz'.split()
# Pandoc 3.1 kennt die ältere Schreibweise. Im Repo gilt ab 3.10 --syntax-highlighting.
option = '--syntax-highlighting' if '--syntax-highlighting' in out(['pandoc','--help'],'') else '--highlight-style'
args = ['pandoc','-f','markdown+tex_math_single_backslash','-t','latex','-s',
        '--template=latex/can-notiz.latex','--wrap=none','--toc','--toc-depth=1',
        '--resource-path=.',option+'=latex/amr-code.theme',
        '-M','title='+meta('titel'),'-M','subtitle='+meta('untertitel'),
        '-M','lang=de-DE','-V','amrtags='+tags]
args += ['--lua-filter=latex/'+f+'.lua' for f in filters]
tex = out(args,data)
# querformat.lua kennt den absoluten Pfad. Eine Projektkopie braucht relative Pfade.
tex = tex.replace(Path.cwd().as_posix()+'/images/','images/')
# Pandoc 3.1 schreibt columnwidth. Der AMR-Tabellenstil reduziert linewidth
# um den Außenabstand der beiden Randspalten.
tex = tex.replace(r'(\columnwidth - ', r'(\linewidth - ')
if 'AmrKISetzen' not in tex or tex.count('images/grundlagen/') != 5 or str(Path.cwd()) in tex:
    raise SystemExit('Titel, Pfade oder Anzahl der Abbildungen prüfen.')
base.with_suffix('.tex').write_text(tex,encoding='utf-8')
