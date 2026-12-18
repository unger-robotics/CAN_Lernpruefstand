"""Gemeinsames Modell der CAN-Werkzeuge -- DBC laden, Attribute, Arten, Buslast.

Genutzt von tools/can_dbc_check.py und tools/can_signalkatalog.py. Nachbau nach
dem Muster von scripts/can_model.py im amr-projekt (K2, beschrieben in
transfer/auswertung-k2.md). Das Original liegt nur auf dem Pi 5, weder lokal
noch auf GitHub (docs/entwurf/stufe-2a.md, Abschnitt 1).

Braucht cantools, laeuft also nur in firmware/.venv (make can-venv).
"""

from pathlib import Path

import cantools

PROJEKT = Path(__file__).resolve().parent.parent
DBC = PROJEKT / 'src' / 'can' / 'lab_can.dbc'

# Art, Kennung von Knoten A, Kennung von Knoten B -- Auftrag Abschnitt 6. In der
# Schleife liest ein Knoten seine eigene Kennung als die des Partners derselben
# Art (Auftrag Abschnitt 3, Entwurf Abschnitt 6.1).
ARTEN = (
    ('PING', 0x080, 0x082),
    ('PONG', 0x083, 0x081),
    ('LED_BEFEHL', 0x100, 0x110),
    ('TASTER', 0x101, 0x111),
    ('LED_STATUS', 0x102, 0x112),
    ('QUITTUNG', 0x103, 0x113),
    ('HEARTBEAT', 0x120, 0x121),
    ('FEHLER', 0x130, 0x131),
    ('DIAGNOSE', 0x140, 0x141),
)
FD_ARTEN = ('DIAGNOSE',)
KNOTEN = {'A': 'KNOTEN_A', 'B': 'KNOTEN_B'}
PARTNER = {'A': 'B', 'B': 'A'}

# Flut-Test f: so viele X_HEARTBEAT je Sekunde (Auftrag LNFA-05 und -12).
FLUT_HZ = 500

# FD-faehige Builds (Stufe 3): nominal 1 Mbit/s, auch im Format Classic, Datenphase 5-mal so schnell
# (konfig/parameter.h CAN_FD_BITRATE und CAN_FD_DATENFAKTOR; Entscheidung Jan 2026-09-18, bis dahin
# 500 kbit/s und x4 nach Auftrag E3). Die Baudrate der DBC, 500 kbit/s, gilt fuer knoten_a/_b.
FD_BAUDRATE = 1000000
DATENFAKTOR = 5

# Sende-Zug der Befehle z und k (src/diag/sendezug.h): nur in den FD-faehigen Builds, nicht im Katalog.
ZUG_KENNUNGEN = (0x7AA, 0x7AB)

# Antworten ohne eigenen Zyklus kommen so oft wie ihr Ausloeser beim Partner.
# QUITTUNG folgt nur einem Tastendruck und zaehlt in der Buslast nicht.
AUSLOESER = {'PONG': 'PING'}

# Betriebsarten der Buslast: Name, sendende Rollen, Flut eines Knotens.
BETRIEBE = (
    ('zwei Knoten, normal', ('A', 'B'), False),
    ('ein Knoten, Schleife', ('A',), False),
    ('ein Knoten, Schleife, Flut', ('A',), True),
    ('zwei Knoten, Flut eines Knotens', ('A', 'B'), True),
)


def laden(strict=True):
    """Die DBC als cantools-Datenbank; strict prueft Ueberlappung und Grenzen."""
    return cantools.database.load_file(str(DBC), strict=strict)


def art_und_rolle(name):
    """'A_LED_BEFEHL' -> ('LED_BEFEHL', 'A'); fremde Namen -> (None, None)."""
    if len(name) > 2 and name[0] in KNOTEN and name[1] == '_':
        return name[2:], name[0]
    return None, None


def nachricht(db, art, rolle):
    return db.get_message_by_name('%s_%s' % (rolle, art))


def _als_text(definition, wert):
    """ENUM-Attribute speichert cantools als Index, ihre Vorgabe als Text."""
    if definition is not None and definition.type_name == 'ENUM' and isinstance(wert, int):
        return definition.choices[wert]
    return wert


def attribut(db, message, name):
    """Attribut einer Nachricht, sonst dessen Vorgabewert; None ohne Definition."""
    definition = db.dbc.attribute_definitions.get(name)
    werte = message.dbc.attributes if message.dbc is not None else {}
    if name in werte:
        return _als_text(definition, werte[name].value)
    return None if definition is None else _als_text(definition, definition.default_value)


def db_attribut(db, name):
    """Attribut der Datenbank, sonst dessen Vorgabewert."""
    definition = db.dbc.attribute_definitions.get(name)
    if name in db.dbc.attributes:
        return _als_text(definition, db.dbc.attributes[name].value)
    return None if definition is None else _als_text(definition, definition.default_value)


def empfaenger(message):
    """Empfaenger aller Signale einer Nachricht, sortiert."""
    namen = set()
    for signal in message.signals:
        namen.update(signal.receivers)
    return sorted(namen)


def rahmen_bits(dlc):
    """Hoechstlaenge eines Classic-Datenrahmens mit 11-Bit-Kennung in Bit, samt
    Stopfbits und Zwischenraum: 34 + 8 dlc Bit unterliegen dem Stopfen, 13 Bit
    nicht, dazu hoechstens floor((34 + 8 dlc - 1) / 4) Stopfbits (Davis u. a.,
    Real-Time Systems 35, 2007). Bei 8 Datenbyte 135 Bit."""
    gestopft = 34 + 8 * dlc
    return gestopft + 13 + (gestopft - 1) // 4


def fd_rahmen_bits(dlc):
    """(nominal, Daten): Hoechstlaenge eines FD-Rahmens mit Bitratenumschaltung und
    11-Bit-Kennung in Bit je Phase. Nominal: SOF bis BRS 17 Bit, CRC-Begrenzer bis
    Zwischenraum 13 Bit. Daten: ESI und DLC 5, 8 dlc, Stuff-Count 4, CRC 17 (dlc <= 16)
    oder 21 mit 6 oder 7 festen Stopfbits. Dynamische Stopfbits von SOF bis Ende der Daten
    hoechstens floor((22 + 8 dlc - 1) / 4), davon hoechstens 4 in der nominalen Phase.
    Bei 8 Byte 34 und 113 Bit, bei 64 Byte 34 und 678 Bit (docs/entwurf/stufe-3.md, 6.2;
    Feldbreiten nach ISO 11898-1:2015 nicht am Normtext geprueft)."""
    crc, fest = (17, 6) if dlc <= 16 else (21, 7)
    stopf = (22 + 8 * dlc - 1) // 4
    stopf_nominal = (17 - 1) // 4
    return 17 + 13 + stopf_nominal, 5 + 8 * dlc + 4 + crc + fest + stopf - stopf_nominal


def fd_rahmen_sekunden(dlc):
    """Dauer eines FD-Rahmens mit BRS in Sekunden im FD-faehigen Build, obere Schranke."""
    nominal, daten = fd_rahmen_bits(dlc)
    return nominal / FD_BAUDRATE + daten / (FD_BAUDRATE * DATENFAKTOR)


def frames_je_sekunde(db, message):
    """Zyklische Nachrichten aus GenMsgCycleTime, Antworten wie ihr Ausloeser."""
    art, rolle = art_und_rolle(message.name)
    if art in AUSLOESER:
        message = nachricht(db, AUSLOESER[art], PARTNER[rolle])
    zyklus = message.cycle_time
    return 1000.0 / zyklus if zyklus else 0.0


def buslast(db, rollen=('A', 'B'), flut=False, baudrate=None):
    """(Frames/s, Bit/s, Anteil an der Bitrate) aller Classic-Nachrichten der
    Rollen; flut: dazu FLUT_HZ Heartbeats der ersten Rolle. In der Schleife
    (rollen=('A',)) antworten die Pongs auf die eigenen Pings -- die Rate ist
    dieselbe wie auf die Pings des Partners. FD-Nachrichten gehen im Format
    Classic nicht auf den Bus und zaehlen nicht. baudrate: Vorgabe die der DBC
    (knoten_a/_b); FD_BAUDRATE fuer das Format Classic im FD-faehigen Build."""
    frames = 0.0
    bits = 0.0
    for message in db.messages:
        _, rolle = art_und_rolle(message.name)
        if message.is_fd or rolle not in rollen:
            continue
        rate = frames_je_sekunde(db, message)
        frames += rate
        bits += rate * rahmen_bits(message.length)
    if flut:
        heartbeat = nachricht(db, 'HEARTBEAT', rollen[0])
        frames += FLUT_HZ
        bits += FLUT_HZ * rahmen_bits(heartbeat.length)
    return frames, bits, bits / (baudrate or db_attribut(db, 'Baudrate'))


def buslast_fd(db, rollen=('A', 'B'), flut=False):
    """(Frames/s, Anteil der belegten Zeit) im Format FD (Stufe 3): alle Nachrichten der
    Rollen als FD mit Bitratenumschaltung, die Diagnose eingeschlossen; flut wie buslast()."""
    frames = 0.0
    sekunden = 0.0
    for message in db.messages:
        _, rolle = art_und_rolle(message.name)
        if rolle not in rollen:
            continue
        rate = frames_je_sekunde(db, message)
        frames += rate
        sekunden += rate * fd_rahmen_sekunden(message.length)
    if flut:
        heartbeat = nachricht(db, 'HEARTBEAT', rollen[0])
        frames += FLUT_HZ
        sekunden += FLUT_HZ * fd_rahmen_sekunden(heartbeat.length)
    return frames, sekunden
