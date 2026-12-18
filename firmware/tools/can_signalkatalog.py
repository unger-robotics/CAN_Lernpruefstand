#!/usr/bin/env python3
"""Signalkatalog als Markdown aus src/can/lab_can.dbc, auf stdout.

tools/dbc_generieren.sh schreibt die Ausgabe nach docs/entwurf/signalkatalog.md.
Sie haengt nur von der DBC ab -- kein Datum, Reihenfolge nach Kennung --, damit
`dbc_generieren.sh --pruefen` sie Byte fuer Byte vergleichen kann.

Nachbau nach scripts/can_signalkatalog.py im amr-projekt (K2); das Original lag
nicht vor (docs/entwurf/stufe-2a.md, Abschnitt 1). Umlaute der Ausgabe stehen
als Escapes, der Quelltext bleibt ASCII.

Aufruf:  .venv/bin/python tools/can_signalkatalog.py > docs/entwurf/signalkatalog.md
"""

import sys

import can_modell as cm

AE = '\u00e4'
OE = '\u00f6'
UE = '\u00fc'
STRICH = '\u2013'
PFEIL = '\u2192'


def zelle(wert):
    return str(wert).replace('|', '\\|').replace('\n', ' ')


def zeile(*zellen):
    return '| ' + ' | '.join(zelle(z) for z in zellen) + ' |'


def trenner(anzahl):
    return '|' + '---|' * anzahl


def kennung(frame_id):
    return '0x%03X' % frame_id


def zahl(wert):
    """Ganze Zahlen mit Leerzeichen als Tausendertrenner, wie in der README."""
    if isinstance(wert, float) and wert.is_integer():
        wert = int(wert)
    if isinstance(wert, int):
        return '{:,}'.format(wert).replace(',', ' ')
    return ('%.1f' % wert).replace('.', ',')


def prozent(anteil):
    return ('%.1f %%' % (anteil * 100)).replace('.', ',')


def kopf(db):
    return [
        '# Signalkatalog `lab_can.dbc`',
        '',
        'Erzeugt aus `src/can/lab_can.dbc` mit `tools/can_signalkatalog.py` (`make -C firmware can`) '
        + STRICH + ' nicht von Hand ' + AE + 'ndern. Pr' + UE + 'fung: `make -C firmware can-pruefen`. '
        'Entwurf: `docs/entwurf/stufe-2a.md`, Abschnitt 6, und `docs/entwurf/stufe-3.md`; Auftrag: '
        '`docs/plan/auftrag-lab-can.md`, Abschnitt 6.',
        '',
        ('Die Spalte Format nennt das Format der DBC. Die FD-f' + AE + 'higen Builds (Stufe 3, `knoten_a_fd` und '
         '`knoten_b_fd`) laufen nominal mit %s bit/s, auch im Format Classic; im Format FD gehen alle Nachrichten '
         'als CAN FD mit Bitratenumschaltung, Datenphase %d mal so schnell. Die Diagnose gibt es nur dort. Die '
         'Kennungen %s tr' + AE + 'gt dort der Sende-Zug der Befehle `z` und `k`; sie stehen nicht im Katalog.')
        % (zahl(cm.FD_BAUDRATE), cm.DATENFAKTOR, ' und '.join('0x%03X' % z for z in cm.ZUG_KENNUNGEN)),
        '',
        'Bus %s mit %s bit/s (`knoten_a`, `knoten_b`). Byteordnung Intel, alle Signale ohne Vorzeichen, '
        'Faktor 1, Versatz 0.'
        % (cm.db_attribut(db, 'BusType'), zahl(cm.db_attribut(db, 'Baudrate'))),
        '',
        '## Knoten',
        '',
        zeile('Knoten', 'Rolle'),
        trenner(2),
    ] + [zeile('`%s`' % knoten.name, knoten.comment or '') for knoten in db.nodes]


def nachrichten(db):
    zeilen = [
        '',
        '## Nachrichten',
        '',
        zeile('Kennung', 'Nachricht', 'Sender ' + PFEIL + ' Empf' + AE + 'nger', 'DLC', 'Format',
              'Sendeart', 'Zyklus', 'Versatz', 'Mindestabstand'),
        trenner(9),
    ]
    for message in sorted(db.messages, key=lambda m: m.frame_id):
        zyklisch = bool(message.cycle_time)
        abstand = cm.attribut(db, message, 'GenMsgDelayTime')
        zeilen.append(zeile(
            kennung(message.frame_id),
            '`%s`' % message.name,
            '%s %s %s' % (', '.join(message.senders), PFEIL, ', '.join(cm.empfaenger(message))),
            message.length,
            'CAN FD' if message.is_fd else 'Classic',
            cm.attribut(db, message, 'GenMsgSendType'),
            '%d ms' % message.cycle_time if zyklisch else STRICH,
            '%d ms' % cm.attribut(db, message, 'GenMsgStartDelayTime') if zyklisch else STRICH,
            '%d ms' % abstand if abstand else STRICH))
    return zeilen


def schleife():
    zeilen = [
        '',
        '## Schleife: eigene Kennung gilt als Kennung des Partners',
        '',
        'Auftrag Abschnitt 3, Entwurf Abschnitt 6.1. Die Abbildung sitzt in `src/can/signale.cpp`, nicht im '
        'Adapter; die Diagnose kommt nur im Format FD vor.',
        '',
        zeile('Art', 'A sendet', 'gelesen als', 'B sendet', 'gelesen als'),
        trenner(5),
    ]
    for art, id_a, id_b in cm.ARTEN:
        zeilen.append(zeile(art, kennung(id_a), kennung(id_b), kennung(id_b), kennung(id_a)))
    return zeilen


def buslast(db):
    baudrate = cm.db_attribut(db, 'Baudrate')
    zeilen = [
        '',
        '## Buslast [abgeleitet]',
        '',
        'Ein Classic-Datenrahmen mit 11-Bit-Kennung und n Datenbyte ist h' + OE + 'chstens '
        '47 + 8n + \u230a(33 + 8n)/4\u230b Bit lang, Stopfbits und Zwischenraum eingeschlossen (Davis u. a., '
        'Real-Time Systems 35, 2007) ' + STRICH + ' bei n = 8 sind das %d Bit. Zyklische Nachrichten aus '
        '`GenMsgCycleTime`, Pongs so oft wie die Pings des Partners, Quittungen ohne Tastendruck 0, '
        'Flut %d Heartbeats je Sekunde.' % (cm.rahmen_bits(8), cm.FLUT_HZ),
        '',
        zeile('Betrieb', 'Frames/s', 'Bit/s', 'Anteil an %s bit/s' % zahl(baudrate)),
        trenner(4),
    ]
    for name, rollen, flut in cm.BETRIEBE:
        frames, bits, anteil = cm.buslast(db, rollen, flut)
        zeilen.append(zeile(name, zahl(round(frames)), zahl(round(bits)), prozent(anteil)))
    nominal8, daten8 = cm.fd_rahmen_bits(8)
    nominal64, daten64 = cm.fd_rahmen_bits(64)
    zeilen += [
        '',
        '### Format FD (Stufe 3)',
        '',
        ('Alle Nachrichten als FD mit Bitratenumschaltung, die Diagnose eingeschlossen, mit %s bit/s nominal und '
         '%s bit/s in der Datenphase. Ein Rahmen belegt h' + OE + 'chstens %d Bit nominal und %d Bit in der '
         'Datenphase bei 8 Byte, %d und %d bei 64 Byte (`tools/can_modell.py`, `fd_rahmen_bits`; Feldbreiten nach '
         'ISO 11898-1:2015, nicht am Normtext gepr' + UE + 'ft). Der Anteil ist die belegte Zeit je Sekunde.')
        % (zahl(cm.FD_BAUDRATE), zahl(cm.FD_BAUDRATE * cm.DATENFAKTOR), nominal8, daten8, nominal64, daten64),
        '',
        zeile('Betrieb', 'Frames/s', 'Anteil der Zeit'),
        trenner(3),
    ]
    for name, rollen, flut in cm.BETRIEBE:
        frames, anteil = cm.buslast_fd(db, rollen, flut)
        zeilen.append(zeile(name, zahl(round(frames)), prozent(anteil)))
    return zeilen


def signale(db):
    zeilen = ['', '## Signale']
    for message in sorted(db.messages, key=lambda m: m.frame_id):
        zeilen += ['', '### %s `%s`' % (kennung(message.frame_id), message.name), '']
        if message.comment:
            zeilen += [message.comment, '']
        zeilen += [zeile('Signal', 'Startbit', 'L' + AE + 'nge', 'Bereich', 'Einheit', 'Werte', 'Bedeutung'),
                   trenner(7)]
        for signal in sorted(message.signals, key=lambda s: s.start):
            werte = ', '.join('%d = %s' % (wert, name)
                              for wert, name in sorted((signal.choices or {}).items()))
            zeilen.append(zeile(
                '`%s`' % signal.name,
                signal.start,
                signal.length,
                '%s %s %s' % (zahl(signal.minimum), STRICH, zahl(signal.maximum)),
                signal.unit or '',
                werte,
                signal.comment or ''))
    return zeilen


def main():
    db = cm.laden()
    text = '\n'.join(kopf(db) + nachrichten(db) + schleife() + buslast(db) + signale(db)) + '\n'
    sys.stdout.buffer.write(text.encode('utf-8'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
