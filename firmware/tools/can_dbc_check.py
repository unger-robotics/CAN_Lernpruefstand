#!/usr/bin/env python3
"""can_dbc_check -- prueft src/can/lab_can.dbc in zehn Schritten (T-L04).

Nachbau des K2-Tests T-09 can_dbc_check (amr-projekt, transfer/auswertung-k2.md,
Abschnitt 3.2), ohne pytest: je Schritt eine Tabellenzeile, Exit 0 nur, wenn
alle zehn bestehen. Die Erwartungen stehen hier und folgen dem Auftrag
(docs/plan/auftrag-lab-can.md, Abschnitt 6) und dem Entwurf
(docs/entwurf/stufe-2a.md, Abschnitte 5.7, 6 und 10.3) -- die DBC muss zu beiden
passen.

Aufruf:  make -C firmware can-pruefen
         .venv/bin/python tools/can_dbc_check.py
"""

import os
import random
import subprocess
import sys

import can_modell as cm

# Bitbreiten je Art -- Auftrag Abschnitt 6; Bau_Kennung als zwei 64-Bit-Signale
# (Entwurf Abschnitt 11); flut im Heartbeat seit Stufe 2b (docs/entwurf/stufe-2b.md, 2.2).
BREITEN = {
    'PING': {'zeitstempel_us': 32, 'folge': 8},
    'PONG': {'echo_zeitstempel_us': 32, 'folge': 8, 'intern_us': 16},
    'LED_BEFEHL': {'soll': 1, 'zaehler': 8, 'zeitstempel_us': 32},
    'TASTER': {'gedrueckt': 1, 'betaetigungen': 16, 'rohflanken': 16, 'druckdauer_ms': 16},
    'LED_STATUS': {'soll': 1, 'blinkt': 1, 'hell_prozent': 7, 'hz_stufe': 2, 'quelle': 3,
                   'seit_ms': 16},
    'QUITTUNG': {'zaehler': 8, 'echo_zeitstempel_us': 32, 'intern_us': 16},
    'HEARTBEAT': {'alive': 8, 'laufzeit_s': 24, 'zustand': 3, 'fd': 1, 'stufe': 2, 'flut': 1},
    'FEHLER': {'tec': 8, 'rec': 8, 'bus_off': 1, 'rx_ueberlauf': 8, 'deadline_verfehlt': 16,
               'partner_timeout': 8},
    'DIAGNOSE': {'heap_frei': 32, 'heap_min': 32, 'tick_max_us': 32, 'http_max_us': 32,
                 'rtt_p50_us': 16, 'rtt_p95_us': 16, 'rtt_max_us': 16, 'bau_kennung_1': 64,
                 'bau_kennung_2': 64},
}

# Sendeart, Zyklus und Versatz -- Auftrag Abschnitt 6, Entwurf Abschnitt 5.7.
SENDEART = {
    'PING': 'cyclic', 'PONG': 'event', 'LED_BEFEHL': 'cyclicAndEvent', 'TASTER': 'cyclicAndEvent',
    'LED_STATUS': 'cyclicAndEvent', 'QUITTUNG': 'event', 'HEARTBEAT': 'cyclic',
    'FEHLER': 'cyclicAndEvent', 'DIAGNOSE': 'cyclic',
}
ZYKLUS_MS = {'PING': 100, 'LED_BEFEHL': 100, 'TASTER': 100, 'LED_STATUS': 100, 'HEARTBEAT': 100,
             'FEHLER': 1000, 'DIAGNOSE': 1000}
VERSATZ_MS = {'PING': 0, 'LED_BEFEHL': 10, 'TASTER': 20, 'LED_STATUS': 30, 'HEARTBEAT': 40,
              'FEHLER': 50, 'DIAGNOSE': 60}
MINDESTABSTAND_MS = 10

# Wertetabellen -- Quelle und Hz-Stufe nach Auftrag Abschnitte 6 und 12.2,
# zustand = OPMOD des MCP2518FD (Entwurf Abschnitt 6).
WERTE = {
    ('LED_STATUS', 'quelle'): {0: 'start', 1: 'taster', 2: 'befehl', 3: 'dashboard', 4: 'blinktest',
                               5: 'can'},
    ('LED_STATUS', 'hz_stufe'): {0: 'hz_100', 1: 'hz_1000', 2: 'hz_5000'},
    ('HEARTBEAT', 'zustand'): {0: 'normal_fd', 1: 'sleep', 2: 'schleife_intern', 3: 'nur_hoeren',
                               4: 'konfiguration', 5: 'schleife_extern', 6: 'normal_classic',
                               7: 'eingeschraenkt'},
}

BUSLAST_NORMAL_MAX = 0.05
BUSLAST_FLUT_MAX = 0.30

ZUFALL_SEED = 20260912
ZUFALL_ANZAHL = 1000


class Befund(Exception):
    """Eine Pruefung ist nicht bestanden -- der Text steht in der Tabelle."""


def verlange(bedingung, text):
    if not bedingung:
        raise Befund(text)


def s1_laden(k):
    k['db'] = cm.laden(strict=True)
    return '%d Nachrichten, %d Knoten' % (len(k['db'].messages), len(k['db'].nodes))


def s2_kennungen(k):
    db = k['db']
    knoten = sorted(n.name for n in db.nodes)
    verlange(knoten == sorted(cm.KNOTEN.values()), 'Knoten %s' % knoten)
    erwartet = {}
    for art, id_a, id_b in cm.ARTEN:
        erwartet[id_a] = 'A_' + art
        erwartet[id_b] = 'B_' + art
    kennungen = [m.frame_id for m in db.messages]
    verlange(len(kennungen) == len(set(kennungen)), 'Kennung doppelt')
    ist = {m.frame_id: m.name for m in db.messages}
    abweichung = sorted(set(ist.items()) ^ set(erwartet.items()))
    verlange(not abweichung, 'Kennung und Name weichen ab: %s' % abweichung)
    for m in db.messages:
        verlange(not m.is_extended_frame and m.frame_id <= 0x7FF, '%s nicht 11 Bit' % m.name)
    for zug in cm.ZUG_KENNUNGEN:  # Sende-Zug z und k, docs/entwurf/stufe-3.md 18.6
        verlange(zug <= 0x7FF and zug not in kennungen, 'Zug-Kennung 0x%03X belegt' % zug)
    return '%d Kennungen wie Auftrag Abschnitt 6, alle 11 Bit; Zug %s frei' % (
        len(kennungen), '/'.join('0x%03X' % z for z in cm.ZUG_KENNUNGEN))


def s3_dlc(k):
    for m in k['db'].messages:
        art, _ = cm.art_und_rolle(m.name)
        fd = art in cm.FD_ARTEN
        verlange(m.is_fd == fd, '%s: FD %s, erwartet %s' % (m.name, m.is_fd, fd))
        verlange(m.length == (64 if fd else 8), '%s: DLC %d' % (m.name, m.length))
    return 'Classic 8 Byte; FD 64 Byte nur 0x140 und 0x141'


def s4_signale(k):
    anzahl = 0
    for m in k['db'].messages:
        art, _ = cm.art_und_rolle(m.name)
        ist = {s.name: s.length for s in m.signals}
        verlange(ist == BREITEN[art], '%s: %s' % (m.name, ist))
        belegt = set()
        for s in m.signals:
            ort = '%s.%s' % (m.name, s.name)
            verlange(s.byte_order == 'little_endian', ort + ' nicht Intel')
            verlange(not s.is_signed, ort + ' mit Vorzeichen')
            verlange(s.scale == 1 and s.offset == 0, ort + ' skaliert')
            bits = set(range(s.start, s.start + s.length))
            verlange(not bits & belegt, ort + ' ueberlappt')
            verlange(max(bits) < 8 * m.length, ort + ' ragt aus dem Rahmen')
            verlange(s.minimum == 0 and s.maximum is not None and 0 < s.maximum <= 2 ** s.length - 1,
                     ort + ' Grenzen %s..%s' % (s.minimum, s.maximum))
            belegt |= bits
            anzahl += 1
    return '%d Signale mit den Breiten des Auftrags, Intel, ohne Vorzeichen, ohne Ueberlappung' % anzahl


def s5_attribute(k):
    db = k['db']
    versaetze = set()
    for m in db.messages:
        art, rolle = cm.art_und_rolle(m.name)
        verlange(m.senders == [cm.KNOTEN[rolle]], '%s: Sender %s' % (m.name, m.senders))
        verlange(cm.empfaenger(m) == [cm.KNOTEN[cm.PARTNER[rolle]]],
                 '%s: Empfaenger %s' % (m.name, cm.empfaenger(m)))
        sendeart = cm.attribut(db, m, 'GenMsgSendType')
        verlange(sendeart == SENDEART[art], '%s: GenMsgSendType %s' % (m.name, sendeart))
        zyklus = m.cycle_time or 0
        verlange(zyklus == ZYKLUS_MS.get(art, 0), '%s: GenMsgCycleTime %s' % (m.name, zyklus))
        versatz = cm.attribut(db, m, 'GenMsgStartDelayTime')
        verlange(versatz == VERSATZ_MS.get(art, 0), '%s: GenMsgStartDelayTime %s' % (m.name, versatz))
        abstand = cm.attribut(db, m, 'GenMsgDelayTime')
        soll = MINDESTABSTAND_MS if sendeart == 'cyclicAndEvent' else 0
        verlange(abstand == soll, '%s: GenMsgDelayTime %s, erwartet %s' % (m.name, abstand, soll))
        if zyklus and not m.is_fd and rolle == 'A':
            verlange(versatz not in versaetze, '%s: Versatz %s doppelt' % (m.name, versatz))
            versaetze.add(versatz)
    return ('Sender und Empfaenger, Sendeart, Zyklus, Versatz je Slot verschieden, '
            'Mindestabstand %d ms' % MINDESTABSTAND_MS)


def layout(message):
    return sorted((s.name, s.start, s.length, s.minimum, s.maximum, s.unit or '',
                   tuple(sorted((wert, str(name)) for wert, name in (s.choices or {}).items())))
                  for s in message.signals)


def s6_symmetrie(k):
    db = k['db']
    for art, _, _ in cm.ARTEN:
        a = cm.nachricht(db, art, 'A')
        b = cm.nachricht(db, art, 'B')
        verlange(layout(a) == layout(b), '%s: Layout von A und B verschieden' % art)
        verlange(a.cycle_time == b.cycle_time and a.is_fd == b.is_fd and a.length == b.length,
                 '%s: Zyklus, Format oder DLC verschieden' % art)
        for name in ('GenMsgSendType', 'GenMsgStartDelayTime', 'GenMsgDelayTime'):
            verlange(cm.attribut(db, a, name) == cm.attribut(db, b, name), '%s: %s verschieden' % (art, name))
    return '%d Arten, A und B spiegelbildlich' % len(cm.ARTEN)


def s7_roundtrip(k):
    zufall = random.Random(ZUFALL_SEED)
    faelle = 0
    for m in k['db'].messages:
        grenzen = [(s.name, int(s.minimum), int(s.maximum)) for s in m.signals]
        proben = [
            {name: unten for name, unten, _ in grenzen},
            {name: oben for name, _, oben in grenzen},
            {name: (unten + oben) // 2 for name, unten, oben in grenzen},
        ]
        proben += [{name: zufall.randint(unten, oben) for name, unten, oben in grenzen}
                   for _ in range(ZUFALL_ANZAHL)]
        for probe in proben:
            daten = m.encode(probe, scaling=False, strict=True)
            verlange(len(daten) == m.length, '%s: %d Byte gepackt' % (m.name, len(daten)))
            zurueck = {name: int(wert)
                       for name, wert in m.decode(daten, decode_choices=False, scaling=False).items()}
            verlange(zurueck == probe, '%s: %s -> %s' % (m.name, probe, zurueck))
            faelle += 1
    return '%d Faelle: min, max, Mitte und %d Zufallswerte je Nachricht (Seed %d)' % (
        faelle, ZUFALL_ANZAHL, ZUFALL_SEED)


def s8_werte(k):
    for m in k['db'].messages:
        art, _ = cm.art_und_rolle(m.name)
        for s in m.signals:
            ist = {wert: str(name) for wert, name in (s.choices or {}).items()} or None
            soll = WERTE.get((art, s.name))
            verlange(ist == soll, '%s.%s: %s' % (m.name, s.name, ist))
    return 'quelle 0-5, hz_stufe 0-2, zustand (OPMOD) 0-7 je A und B; sonst keine'


def s9_generat(k):
    del k
    umgebung = dict(os.environ, CAN_PY=sys.executable)
    lauf = subprocess.run(['sh', str(cm.PROJEKT / 'tools' / 'dbc_generieren.sh'), '--pruefen'],
                          cwd=str(cm.PROJEKT), env=umgebung, capture_output=True, text=True,
                          check=False)
    zeilen = (lauf.stdout + lauf.stderr).strip().splitlines()
    fehler = [z for z in zeilen if 'FEHLER' in z]
    verlange(lauf.returncode == 0, '; '.join(fehler) or 'dbc_generieren.sh Exit %d' % lauf.returncode)
    return 'lab_can.h, lab_can.c und signalkatalog.md passen zur DBC (ohne Datumszeile)'


def s10_buslast(k):
    """Classic nach Bit je Sekunde, Format FD nach belegter Zeit (docs/entwurf/stufe-3.md, 6.2 und 18.7) --
    alle gegen dieselben Grenzen. Classic mit der Baudrate der DBC (knoten_a/_b); im FD-faehigen Build
    Format FD mit 1/5 Mbit/s und Format Classic mit 1 Mbit/s."""
    db = k['db']
    teile = []
    for name, rollen, flut in cm.BETRIEBE:
        grenze = BUSLAST_FLUT_MAX if flut else BUSLAST_NORMAL_MAX
        _, _, anteil = cm.buslast(db, rollen, flut)
        _, anteil_fd = cm.buslast_fd(db, rollen, flut)
        _, _, anteil_fd_classic = cm.buslast(db, rollen, flut, cm.FD_BAUDRATE)
        for format_name, wert in (('Classic', anteil), ('FD', anteil_fd), ('Classic im FD-Build', anteil_fd_classic)):
            verlange(wert < grenze, '%s, %s: %.1f %% nicht unter %.0f %%' % (name, format_name, wert * 100,
                                                                             grenze * 100))
        teile.append('%s %.1f %% (FD %.2f %%, Classic im FD-Build %.1f %%)' % (name, anteil * 100, anteil_fd * 100,
                                                                                anteil_fd_classic * 100))
    return '; '.join(teile)


SCHRITTE = (
    (1, 'strict laden', s1_laden),
    (2, 'Knoten und Kennungen', s2_kennungen),
    (3, 'DLC und Format', s3_dlc),
    (4, 'Signale', s4_signale),
    (5, 'Attribute', s5_attribute),
    (6, 'Symmetrie A/B', s6_symmetrie),
    (7, 'Roundtrip', s7_roundtrip),
    (8, 'Wertetabellen', s8_werte),
    (9, 'Generat diff-frei', s9_generat),
    (10, 'Buslast', s10_buslast),
)


def main():
    print('can_dbc_check -- %s' % cm.DBC.relative_to(cm.PROJEKT))
    print()
    print('| # | Pruefung | Ergebnis | Befund |')
    print('|---|---|---|---|')
    kontext = {}
    bestanden = 0
    for nr, titel, schritt in SCHRITTE:
        if nr > 1 and 'db' not in kontext:
            ergebnis, befund = 'nicht gelaufen', 'DBC nicht geladen'
        else:
            try:
                befund = schritt(kontext)
                ergebnis = 'ok'
                bestanden += 1
            except Befund as fehler:
                ergebnis, befund = 'FEHLER', str(fehler)
            except Exception as fehler:  # jede andere Ausnahme ist ebenfalls ein Befund
                ergebnis, befund = 'FEHLER', '%s: %s' % (type(fehler).__name__, fehler)
        print('| %d | %s | %s | %s |' % (nr, titel, ergebnis, befund))
    print()
    print('Ergebnis: %d von %d bestanden' % (bestanden, len(SCHRITTE)))
    return 0 if bestanden == len(SCHRITTE) else 1


if __name__ == '__main__':
    sys.exit(main())
