#!/usr/bin/env python3
"""Leere Ergebnisfelder V07/V08 aus einer Arbeitskopie ergänzen. Keine Datei überschreiben."""
import argparse
import csv
from decimal import Decimal as D, InvalidOperation
from pathlib import Path
import tempfile

L, K = 'FD lang · 7 Abstände / µs', 'FD kurz · 7 Abstände / µs'
CL, CK = 'Controller lang · 7 Abstände / µs', 'Controller kurz · 7 Abstände / µs'
DL, DK = 'Differenz lang je Abstand / µs', 'Differenz kurz je Abstand / µs'
M1, M2, M3 = ('Messwert '+str(i) for i in range(1,4))

def number(row, field):
    s = row[field].strip().replace(',', '.')
    if not s:
        return None
    try:
        x = D(s)
    except InvalidOperation as e:
        raise ValueError(f'{field} erwartet eine Zahl ohne Einheit.') from e
    if not x.is_finite() or x <= 0:
        raise ValueError(f'{field} muss endlich und positiv sein.')
    return x

def german(x, places=6):
    txt = format(x, f'.{places}f').rstrip('0').rstrip('.').replace('.', ',')
    return '0' if txt == '-0' else txt

def calculate(row):
    """Ergebnisfelder aus den Originaldauern, vor der Berechnung nicht runden."""
    result = {}
    if row['Versuch']=='V07':
        head, data = number(row,M1), number(row,M2)
        if head and data:
            result[M3] = german((head/4)/(data/10))
    if row['Versuch']=='V08':
        a, b = number(row,L), number(row,K)
        for total, controller, dest in [(a,CL,DL),(b,CK,DK)]:
            stamp = number(row,controller)
            if total and stamp:
                result[dest] = german((stamp-total)/7)
        if a:
            result[M1] = german(a/7)
        if b:
            result[M2] = german(b/7)
        if a and b:
            td = (a-b)/(7*453)
            tn = (b/7-97*td)/29
            if min(tn,td) <= 0:
                raise ValueError('Kein gültiges Messpaar. Zuordnung, Einheiten und Rahmenfolge prüfen.')
            result[M3] = german(td*1000,3)+' / '+german(tn*1000,3)
    return result

def convert(src,dest):
    with src.open(encoding='utf-8-sig',newline='') as f:
        reader = csv.DictReader(f,delimiter=';')
        names = reader.fieldnames or []
        if not set(['Versuch',M1,M2,M3,L,K,CL,CK,DL,DK]).issubset(names):
            raise ValueError('Spalten des aktuellen Messprotokolls fehlen.')
        rows = list(reader)
    count = 0
    for i, row in enumerate(rows,2):
        if None in row or None in row.values():
            raise ValueError(f'Zeile {i} hat eine abweichende Spaltenzahl.')
        try:
            values = calculate(row)
        except ValueError as e:
            raise ValueError(f'Zeile {i} · {e}') from e
        for key, value in values.items():
            if not row[key].strip():
                row[key] = value
                count += 1
            elif row[key].strip() != value:
                print(f'Zeile {i} · {key} beibehalten. Rechenwert {value}.')
    with dest.open('x',encoding='utf-8-sig',newline='') as f:
        w = csv.DictWriter(f, fieldnames=names, delimiter=';')
        w.writeheader()
        w.writerows(rows)
    return count

def tests():
    assert calculate({'Versuch':'V07',M1:'4,0',M2:'2'}) == {M3:'5'}
    p = {'Versuch':'V08',L:'973,0',K:'338.8',CL:'974',CK:'340'}
    assert calculate(p)=={M1:'139',M2:'48,4',M3:'200 / 1000',DL:'0,142857',DK:'0,171429'}
    assert calculate({**p,L:'',K:''})=={}
    assert calculate({**p,K:''})=={M1:'139',DL:'0,142857'}
    for bad in ['0','-1','abc','NaN','inf','100','4000']:
        try:
            calculate({**p,L:bad})
        except ValueError:
            continue
        raise AssertionError(bad)
    assert calculate({'Versuch':'V09'})=={}
    src = Path(__file__).resolve().parents[1]/'protokolle/Messprotokoll.csv'
    with tempfile.TemporaryDirectory() as t:
        a = Path(t)/'test.csv'
        assert convert(src,a)==0 and a.read_bytes()==src.read_bytes()
        try:
            convert(src,a)
        except FileExistsError:
            pass
        else:
            raise AssertionError('Zieldatei wurde überschrieben.')
    print('V07, V08, fehlende Daten, ungültige Zeiten und Schreibschutz geprüft.')

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('quelle',nargs='?',type=Path)
    parser.add_argument('ziel',nargs='?',type=Path)
    parser.add_argument('--test',action='store_true')
    args=parser.parse_args()
    if args.test:
        tests()
    elif not (args.quelle and args.ziel):
        parser.error('Quelldatei und neue Zieldatei angeben.')
    else:
        try:
            print(convert(args.quelle,args.ziel),'Ergebnisfelder ergänzt.')
        except (ValueError,OSError) as exc:
            parser.error(str(exc))
