"""Ergänzt das gezeichnete Zweiknoten-Original um das Leitungsverzeichnis."""
import sys
from pathlib import Path
from leitungen import ROOT, add_register

base = next((ROOT/'vorlagen').glob('*.svg')).read_text(encoding='utf-8')
base = base.replace('>CANH ↔ CANH<', '>CAN_H · Weiß<').replace('>CANL ↔ CANL<', '>CAN_L · Blau<')
Path(sys.argv[1]).write_text(add_register(base, 'zwei') + '\n', encoding='utf-8')
