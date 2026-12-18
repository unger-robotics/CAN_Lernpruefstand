#!/usr/bin/env python3
"""can_4k -- Katalog des Vier-Knoten-Aufbaus (can_4k/pruefstand_4k.dbc) pruefen und erzeugen.

Aufruf:  make -C firmware can-4k-pruefen      .venv/bin/python tools/can_4k.py pruefen
         make -C firmware can-4k              .venv/bin/python tools/can_4k.py erzeugen

pruefen   neun Schritte, je Schritt eine Tabellenzeile; Exit 0 nur, wenn alle bestehen.
erzeugen  schreibt can_4k/generiert/pruefstand_4k.{h,c} mit cantools, nur wenn sich mehr
          als die Datumszeile aendert (wie tools/dbc_generieren.sh fuer lab_can).

Die Sollwerte (SOLL, RESERVIERT) sind von Hand aus doku/Anforderungen.md, Festlegung A6
(Nutzer, 21.11.2026) abgeschrieben, nicht aus der DBC abgeleitet. Signale und Bitlage
sind ein Vorschlag und werden nur auf Form geprueft (Zaehler, Fehlerbit, Roundtrip).
Der Code liegt ausserhalb von src/, damit die Laborfirmware ihn nicht mit uebersetzt.
Braucht cantools (make can-venv).
"""

import atexit
import os
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cantools

PROJEKT = Path(__file__).resolve().parent.parent
DBC = PROJEKT / 'can_4k' / 'pruefstand_4k.dbc'
LAB = PROJEKT / 'src' / 'can' / 'lab_can.dbc'
GEN = PROJEKT / 'can_4k' / 'generiert'
NAME = 'pruefstand_4k'

BITRATE = 500000
BYTE = 8
# Kennung: (Sender, Takt in ms, auch bei Aenderung) -- Anforderungen, Festlegung A6
SOLL = {
    0x040: ('DASHBOARD', 100, True),
    0x180: ('BMS', 100, False),
    0x200: ('DASHBOARD', 100, False),
    0x280: ('AKTOR', 100, False),
    0x300: ('BMS', 100, False),       # INA226 am BMS-Knoten (Nutzer, 21.11.2026), vorher SENSOR
    0x310: ('SENSOR', 100, False),
    0x701: ('BMS', 1000, True),
    0x702: ('SENSOR', 1000, True),
    0x703: ('AKTOR', 1000, True),
    0x704: ('DASHBOARD', 1000, True),
}
# nicht im Katalog: Diagnose nach UDS (A6) und Sende-Zug des Labors
RESERVIERT = set(range(0x7E1, 0x7E5)) | set(range(0x7E9, 0x7ED)) | {0x7AA, 0x7AB}
# vom Aktor ueberwacht (300 ms): Quelle muss einen Zaehler tragen (A6)
UEBERWACHT = (0x040, 0x200, 0x300)
ZAEHLER = ('alive', 'zaehler')
# Grund der Abschaltung in 0x280 (Moeglichkeit A, Nutzer, 21.11.2026)
FEHLERBITS = ('stopp_fehlt', 'soll_fehlt', 'strommessung_fehlt', 'ueberstrom')
BUSLAST_GRENZE_PROZENT = 5.0
SEED = 20261121


class Fehler(Exception):
    pass


def verlange(bedingung, text):
    if not bedingung:
        raise Fehler(text)


def s1_laden(k):
    k['db'] = cantools.database.load_file(str(DBC), strict=True)
    return '%d Botschaften, Knoten %s' % (len(k['db'].messages), ' '.join(n.name for n in k['db'].nodes))


def s2_kennungen(k):
    ist = {m.frame_id: m for m in k['db'].messages}
    verlange(set(ist) == set(SOLL), 'Kennungen %s statt %s' % (
        sorted(hex(i) for i in ist), sorted(hex(i) for i in SOLL)))
    for fid, (sender, takt, ereignis) in SOLL.items():
        m = ist[fid]
        verlange(m.senders == [sender], '%s: Sender %s statt %s' % (hex(fid), m.senders, sender))
        verlange(m.cycle_time == takt, '%s: Takt %s statt %d ms' % (hex(fid), m.cycle_time, takt))
        art = m.send_type
        verlange((art == 'cyclicAndEvent') == ereignis, '%s: Sendeart %s' % (hex(fid), art))
    return '%d Kennungen, Sender, Takte und Sendeart wie Festlegung A6' % len(SOLL)


def s3_format(k):
    for m in k['db'].messages:
        verlange(not m.is_extended_frame and m.frame_id < 0x800, '%s nicht 11 Bit' % m.name)
        verlange(not m.is_fd and m.length == BYTE, '%s: %d Byte oder FD' % (m.name, m.length))
    return 'Classic, 11 Bit, 8 Byte'


def s4_abgrenzung(k):
    lab = {m.frame_id for m in cantools.database.load_file(str(LAB)).messages}
    eigene = {m.frame_id for m in k['db'].messages}
    verlange(not eigene & lab, 'Kennungen im Laborkatalog: %s' % sorted(hex(i) for i in eigene & lab))
    verlange(not eigene & RESERVIERT, 'reservierte Kennungen belegt: %s' % sorted(hex(i) for i in eigene & RESERVIERT))
    return 'frei von lab_can.dbc (%d Kennungen), Diagnose 0x7E1-0x7E4/0x7E9-0x7EC, Zug 0x7AA/0x7AB' % len(lab)


def s5_ueberwachung(k):
    signale = {m.frame_id: {s.name for s in m.signals} for m in k['db'].messages}
    befunde = []
    for fid in UEBERWACHT:
        if fid not in signale:
            befunde.append('%s fehlt' % hex(fid))
        elif not signale[fid] & set(ZAEHLER):
            befunde.append('%s ohne Zaehler' % hex(fid))
    fehlt = [b for b in FEHLERBITS if b not in signale.get(0x280, set())]
    if fehlt:
        befunde.append('0x280 ohne %s' % ', '.join(fehlt))
    verlange(not befunde, '; '.join(befunde))
    return 'Zaehler in 0x040, 0x200, 0x300; Fehlerbits in 0x280 inkl. strommessung_fehlt'


def grenzwerte(signal):
    roh_min = -(1 << (signal.length - 1)) if signal.is_signed else 0
    roh_max = (1 << (signal.length - 1)) - 1 if signal.is_signed else (1 << signal.length) - 1
    lo = signal.minimum if signal.minimum is not None else roh_min * signal.scale + signal.offset
    hi = signal.maximum if signal.maximum is not None else roh_max * signal.scale + signal.offset
    return lo, hi


def s6_roundtrip(k):
    rnd = random.Random(SEED)
    faelle = 0
    for m in k['db'].messages:
        for wahl in ['min', 'max', 'mitte'] + ['zufall'] * 200:
            werte = {}
            for s in m.signals:
                lo, hi = grenzwerte(s)
                schritte = round((hi - lo) / s.scale)
                n = {'min': 0, 'max': schritte, 'mitte': schritte // 2}.get(wahl)
                if n is None:
                    n = rnd.randint(0, schritte)
                werte[s.name] = lo + n * s.scale
            daten = m.encode(werte, strict=True)
            zurueck = m.decode(daten, decode_choices=False)
            for s in m.signals:
                verlange(abs(zurueck[s.name] - werte[s.name]) <= s.scale / 2,
                         '%s.%s: %s -> %s' % (m.name, s.name, werte[s.name], zurueck[s.name]))
            faelle += 1
    return '%d Faelle (min, max, Mitte, 200 Zufall je Botschaft, Seed %d)' % (faelle, SEED)


def s7_attribute(k):
    starts = {}
    for m in k['db'].messages:
        attr = m.dbc.attributes
        start = attr['GenMsgStartDelayTime'].value if 'GenMsgStartDelayTime' in attr else 0
        verlange(start not in starts, '%s und %s mit gleichem Versatz %d ms' % (m.name, starts.get(start), start))
        starts[start] = m.name
        if m.send_type == 'cyclicAndEvent':
            verlange('GenMsgDelayTime' in attr and attr['GenMsgDelayTime'].value == 10,
                     '%s: Mindestabstand nicht 10 ms' % m.name)
    return 'Versatz je Botschaft verschieden, Mindestabstand 10 ms bei Ereignis'


def s8_buslast(k):
    # Standardrahmen mit 8 Byte: 108 Bit + 3 Bit Pause, hoechstens 24 Stopfbits (Abschaetzung)
    bit_rahmen = 108 + 3 + (34 + 8 * BYTE - 1) // 4
    rahmen = sum(1000.0 / m.cycle_time for m in k['db'].messages)
    last = 100.0 * rahmen * bit_rahmen / BITRATE
    verlange(last <= BUSLAST_GRENZE_PROZENT, 'Buslast %.2f %% ueber %.1f %%' % (last, BUSLAST_GRENZE_PROZENT))
    return '%.0f Rahmen/s zu hoechstens %d Bit: %.2f %% bei %d kbit/s (Grenze %.0f %%)' % (
        rahmen, bit_rahmen, last, BITRATE // 1000, BUSLAST_GRENZE_PROZENT)


def generieren(ziel):
    subprocess.run([sys.executable, '-m', 'cantools', 'generate_c_source', '--database-name', NAME,
                    '--no-floating-point-numbers', '-o', str(ziel), str(DBC)],
                   check=True, stdout=subprocess.DEVNULL)


def ohne_datum(pfad):
    return [z for z in pfad.read_text(encoding='utf-8').splitlines() if 'generated by cantools version' not in z]


def vergleich():
    """Liefert je Datei (Ziel, neu erzeugt, gleich?)."""
    tmp = Path(tempfile.mkdtemp(prefix='pruefstand_4k.'))
    atexit.register(shutil.rmtree, tmp, True)
    generieren(tmp)
    paare = []
    for endung in ('h', 'c'):
        ziel, neu = GEN / ('%s.%s' % (NAME, endung)), tmp / ('%s.%s' % (NAME, endung))
        paare.append((ziel, neu, ziel.exists() and ohne_datum(ziel) == ohne_datum(neu)))
    return paare


def s9_generat(k):
    falsch = [str(z.relative_to(PROJEKT)) for z, _, gleich in vergleich() if not gleich]
    verlange(not falsch, 'passt nicht zur DBC: %s -- make can-4k' % ', '.join(falsch))
    return '%s.h und .c passen zur DBC (ohne Datumszeile)' % NAME


SCHRITTE = [
    ('strict laden', s1_laden), ('Kennungen, Sender, Takte', s2_kennungen), ('Format', s3_format),
    ('Abgrenzung', s4_abgrenzung), ('Zeitueberwachung', s5_ueberwachung), ('Roundtrip', s6_roundtrip),
    ('Attribute', s7_attribute), ('Buslast', s8_buslast), ('Generat diff-frei', s9_generat),
]


def pruefen():
    print('can_4k pruefen -- %s' % DBC.relative_to(PROJEKT))
    print()
    print('| # | Pruefung | Ergebnis | Befund |')
    print('|---|---|---|---|')
    k, bestanden = {}, 0
    for nr, (titel, schritt) in enumerate(SCHRITTE, 1):
        try:
            befund, ergebnis = schritt(k), 'ok'
            bestanden += 1
        except Exception as fehler:  # jeder Fehler wird als Befund gemeldet
            befund, ergebnis = str(fehler), 'FEHLER'
            if 'db' not in k:
                print('| %d | %s | %s | %s |' % (nr, titel, ergebnis, befund))
                break
        print('| %d | %s | %s | %s |' % (nr, titel, ergebnis, befund))
    print()
    print('Ergebnis: %d von %d bestanden' % (bestanden, len(SCHRITTE)))
    return 0 if bestanden == len(SCHRITTE) else 1


def erzeugen():
    GEN.mkdir(parents=True, exist_ok=True)
    for ziel, neu, gleich in vergleich():
        if gleich:
            print('%s passt zu %s' % (ziel.relative_to(PROJEKT), DBC.relative_to(PROJEKT)))
        else:
            ziel.write_bytes(neu.read_bytes())
            print('%s geschrieben' % ziel.relative_to(PROJEKT))
    return 0


if __name__ == '__main__':
    os.chdir(PROJEKT)
    befehl = sys.argv[1] if len(sys.argv) > 1 else 'pruefen'
    if befehl not in ('pruefen', 'erzeugen'):
        print('Aufruf: tools/can_4k.py [pruefen|erzeugen]', file=sys.stderr)
        sys.exit(2)
    sys.exit(pruefen() if befehl == 'pruefen' else erzeugen())
