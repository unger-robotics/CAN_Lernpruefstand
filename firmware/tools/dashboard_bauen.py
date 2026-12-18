#!/usr/bin/env python3
"""Baut src/dashboard.html aus den Modulquellen unter web/src.

Mechanismus
-----------
web/src/index.html ist das Geruest der Seite. Zwei Markerzeilen, jede genau
einmal und allein auf ihrer Zeile, werden ersetzt:

    <!-- @stile -->     ->  <style> mit allen .css aus web/manifest.txt
    <!-- @skripte -->   ->  <script> mit allen .js aus web/manifest.txt

jeweils in der Reihenfolge des Manifests, Dateien durch eine Leerzeile
getrennt. Das Manifest ist die einzige Quelle der Reihenfolge; steht eine .css
oder .js unter web/src nicht darin, oder fehlt eine Datei, die darin steht,
bricht der Bau ab. Heraus kommt wie bisher eine einzige Datei mit einem <style>
und einem <script> -- die Firmware linkt sie als Rohbytes
(platformio.ini: board_build.embed_files). Ihr Pfad bleibt src/dashboard.html,
denn aus ihm leitet PlatformIO den Symbolnamen _binary_src_dashboard_html_start ab.

Aufruf
------
    python3 tools/dashboard_bauen.py             schreibt src/dashboard.html,
                                                 nur wenn sich Bytes aendern
    python3 tools/dashboard_bauen.py --pruefen   Exit 1, wenn src/dashboard.html
                                                 nicht zu web/src passt
Exit 2 bei Fehlern in den Quellen.

Als Modul (etwa aus einer SCons-Huelle mit env.subst("$PROJECT_DIR")):
    bauen(projekt) -> bytes
    schreiben_wenn_geaendert(projekt) -> bool   True, wenn geschrieben
    aktuell(projekt) -> bool
Fehler in den Quellen kommen als BauFehler.

Nur Standardbibliothek, Python >= 3.8 -- laeuft auch im Python von PlatformIO.
"""

import argparse
import os
import sys
import tempfile
from pathlib import Path

ZIEL = Path('src') / 'dashboard.html'
QUELLEN = Path('web') / 'src'
MANIFEST = Path('web') / 'manifest.txt'
GERUEST = 'index.html'
MARKER_STILE = '<!-- @stile -->'
MARKER_SKRIPTE = '<!-- @skripte -->'
ENDUNGEN = ('.css', '.js')


class BauFehler(Exception):
    """Die Quellen passen nicht zusammen -- Meldung fuer den Menschen."""


def manifest_lesen(projekt):
    """Eintraege des Manifests in ihrer Reihenfolge, relativ zu web/src."""
    pfad = projekt / MANIFEST
    if not pfad.is_file():
        raise BauFehler('%s fehlt' % MANIFEST)
    eintraege = []
    for nr, zeile in enumerate(pfad.read_text(encoding='utf-8').splitlines(), 1):
        text = zeile.strip()
        if not text or text.startswith('#'):
            continue
        ort = '%s:%d: %s' % (MANIFEST, nr, text)
        teile = Path(text).parts
        if Path(text).is_absolute() or '..' in teile or '\\' in text:
            raise BauFehler(ort + ' -- nur Pfade relativ zu %s' % QUELLEN)
        if not text.endswith(ENDUNGEN):
            raise BauFehler(ort + ' -- nur .css und .js')
        if text in eintraege:
            raise BauFehler(ort + ' -- steht doppelt')
        eintraege.append(text)
    return eintraege


def quellen_pruefen(projekt, eintraege):
    wurzel = projekt / QUELLEN
    for eintrag in eintraege:
        if not (wurzel / eintrag).is_file():
            raise BauFehler('%s nennt %s, die Datei fehlt unter %s' % (MANIFEST, eintrag, QUELLEN))
    vorhanden = sorted(p.relative_to(wurzel).as_posix() for p in wurzel.rglob('*')
                       if p.is_file() and p.suffix in ENDUNGEN)
    fehlen = [p for p in vorhanden if p not in eintraege]
    if fehlen:
        raise BauFehler('nicht in %s eingetragen: %s' % (MANIFEST, ', '.join(fehlen)))


def einlesen(pfad):
    text = pfad.read_text(encoding='utf-8')
    if '\r' in text:
        raise BauFehler('%s: Zeilenenden mit CR -- nur LF' % pfad)
    return text.rstrip('\n')


def marker_ersetzen(zeilen, marker, block):
    treffer = [i for i, zeile in enumerate(zeilen) if zeile.strip() == marker]
    if len(treffer) != 1:
        raise BauFehler('%s/%s: Marker %s steht %d-mal, erwartet genau einmal'
                        % (QUELLEN, GERUEST, marker, len(treffer)))
    i = treffer[0]
    return zeilen[:i] + block + zeilen[i + 1:]


def bauen(projekt):
    """Die fertige Seite als Bytes (UTF-8, LF)."""
    projekt = Path(projekt)
    eintraege = manifest_lesen(projekt)
    quellen_pruefen(projekt, eintraege)
    wurzel = projekt / QUELLEN

    css = '\n\n'.join(einlesen(wurzel / e) for e in eintraege if e.endswith('.css'))
    js = '\n\n'.join(einlesen(wurzel / e) for e in eintraege if e.endswith('.js'))
    if '</style' in css.lower():
        raise BauFehler('eine .css enthaelt </style -- das beendete den Block vorzeitig')
    if '</script' in js.lower():
        raise BauFehler('eine .js enthaelt </script -- das beendete den Block vorzeitig')

    geruest = wurzel / GERUEST
    if not geruest.is_file():
        raise BauFehler('%s/%s fehlt' % (QUELLEN, GERUEST))
    zeilen = einlesen(geruest).split('\n')
    zeilen = marker_ersetzen(zeilen, MARKER_STILE, ['<style>'] + css.split('\n') + ['</style>'])
    zeilen = marker_ersetzen(zeilen, MARKER_SKRIPTE, ['<script>'] + js.split('\n') + ['</script>'])
    return ('\n'.join(zeilen) + '\n').encode('utf-8')


def aktuell(projekt):
    ziel = Path(projekt) / ZIEL
    return ziel.is_file() and ziel.read_bytes() == bauen(projekt)


def schreiben_wenn_geaendert(projekt):
    """Schreibt src/dashboard.html atomar, aber nur bei geaenderten Bytes --
    sonst bliebe der Zeitstempel stehen und PlatformIO linkt nicht neu."""
    projekt = Path(projekt)
    neu = bauen(projekt)
    ziel = projekt / ZIEL
    if ziel.is_file() and ziel.read_bytes() == neu:
        return False
    fd, zwischen = tempfile.mkstemp(prefix='.dashboard.', suffix='.tmp', dir=str(ziel.parent))
    try:
        with os.fdopen(fd, 'wb') as datei:
            datei.write(neu)
        os.chmod(zwischen, 0o644)
        os.replace(zwischen, str(ziel))
    except BaseException:
        if os.path.exists(zwischen):
            os.unlink(zwischen)
        raise
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description='Baut src/dashboard.html aus web/src.')
    parser.add_argument('--pruefen', action='store_true',
                        help='nichts schreiben; Exit 1, wenn src/dashboard.html nicht passt')
    parser.add_argument('--projekt', default=str(Path(__file__).resolve().parent.parent),
                        help='Projektordner mit web/ und src/ (Vorgabe: Elternordner von tools/)')
    args = parser.parse_args(argv)
    projekt = Path(args.projekt)
    try:
        if args.pruefen:
            if aktuell(projekt):
                print('%s passt zu %s' % (ZIEL, QUELLEN))
                return 0
            print('FEHLER: %s passt nicht zu %s -- neu bauen: python3 tools/dashboard_bauen.py'
                  % (ZIEL, QUELLEN))
            return 1
        if schreiben_wenn_geaendert(projekt):
            print('%s geschrieben (%d Byte)' % (ZIEL, (projekt / ZIEL).stat().st_size))
        else:
            print('%s unveraendert' % ZIEL)
        return 0
    except BauFehler as fehler:
        print('FEHLER: %s' % fehler)
        return 2


if __name__ == '__main__':
    sys.exit(main())
