#!/usr/bin/env python3
"""C++17-Tests des Sendercodes und beider I²C-Varianten ohne Gerät."""
from pathlib import Path
import tempfile
import os
import subprocess as sp

root = Path(__file__).resolve().parents[1]
src = root/'quellen/CAN_Lernpruefstand/firmware/src'
cxx = [os.getenv('CXX', 'c++'), '-std=c++17', '-Wall', '-Wextra']
with tempfile.TemporaryDirectory() as temp:
    tool = Path(temp)/'test'
    sp.run([*cxx, '-I',src,root/'tests/sendezug.cpp',src/'diag/sendezug.cpp',
            src/'diag/mitschnitt.cpp','-o',tool],check=True)
    sp.run([tool],check=True)
    for ina in (0,1):
        sp.run([*cxx, '-I',root/'tests/i2c','-I',root/'I2C-Probe/src',
                f'-DPROBE_INA={ina}',root/'tests/i2c/test.cpp','-o',tool],check=True)
        res=sp.check_output([tool],text=True)
        assert ('Referenz 5449  passt' if ina else 'Referenz 8583  passt') in res
        assert ('VBUS 12.00000 V' in res) == bool(ina)
        assert 'Lesefehler' in res and 'Zeiger nicht bereit' in res
        print(('INA226' if ina else 'ADS1115') + ' · simulierte Registerantworten und Fehlerpfade geprüft.')
