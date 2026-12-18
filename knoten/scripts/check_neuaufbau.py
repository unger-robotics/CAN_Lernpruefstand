#!/usr/bin/env python3
"""Stufe 5 Teil A CAN-Lernprüfstand: Neuaufbau aller erzeugten Dateien in einem leeren Ordner und Vergleich
mit dem freigegebenen Stand.

Ablauf:
  1. leerer Ordner (mktemp oder --ziel, muss leer sein); darin ein Klon dieses Repositorys, ausgecheckt auf den
     freigegebenen Commit (Standard: 3da8b96, „knoten: V0.2 Stufe 4 freigegeben (Routing)“; bis 21.11.2026
     9b47d73, V0.1)
  2. alle erzeugten Dateien löschen (Liste ERZEUGT: Projektdatei, Schaltplan, Platine, Bibliotheken,
     Bibliothekstabellen, alle Berichte, die ein Skript schreibt). Es bleiben nur Quellen: Skripte, Sollwerte,
     Herstellerunterlagen, Vorgaben, NETZLISTE_VERGLEICH.md und ABNAHME.md (von Hand), reports/freerouting/
     (SES-Bezugsstand mit Eingabe-DSN; Freerouting läuft im Neuaufbau nicht, wie in build_routing.sh) und die
     Ergebnisse von Stufe 5 (STUFE5_REL; im Commit 3da8b96 noch Stand V0.1, export_fertigung.sh ist nicht Teil
     des Neuaufbaus)
  3. Bauen in dieser Reihenfolge: gen_lib.py, check_netzliste_reihenfolge.sh, build_schaltplan.sh,
     build_routing.sh (ruft build_platine.sh), gen_auflegeprobe.py, gen_auflegeprobe_j5.py (seit V0.2), check_dsn.py,
     export_schaltplan_pdf.sh (seit Stufe 5 V0.2, nur wenn der geprüfte Commit das Skript enthält; ERZEUGT_AB)
  4. jede erzeugte Datei gegen `git show <Commit>:<Pfad>` vergleichen: bitgleich, oder gleich nach Ausblenden der
     Zeilen mit Erstellungsdatum und mit dem absoluten Schaltplanpfad (Regeln in DATUM, Zahl der ausgeblendeten
     Zeilen muss auf beiden Seiten gleich sein; PDF: alle Datenströme entpackt verglichen)
     alles andere ist eine Abweichung
  5. Prüfergebnisse aus den neu erzeugten Berichten lesen (ERC, Schaltplan-/Netzlistenprüfung, Bibliothek,
     DRC Platzierung und Routing, Platzierung, Bauteile, Routing)

Ordner: Seit 15.11.2026 liegt das KiCad-Projekt in knoten/ und die Vorgaben in doku/vorgaben/, vorher in kicad/ und
vorgaben/. Im Klon gilt der Aufbau des geprüften Commits (ordner()); die Eingaben des Arbeitsverzeichnisses
(immer der neue Aufbau) werden Datei für Datei über diese Zuordnung mit dem Commit verglichen.

Ausgabe: knoten/reports/NEUAUFBAU.md (im Arbeitsverzeichnis, nicht im Klon).
Aufruf aus dem Projektwurzelverzeichnis: python3 knoten/scripts/check_neuaufbau.py [--commit C] [--ziel ORDNER]
Exit 0 = alle Builds bestanden und alles gleich, 1 = Abweichung, 3 = Werkzeug/Eingabe fehlt.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zlib

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(os.path.dirname(HIER))
BERICHT = os.path.join(WURZEL, "knoten", "reports", "NEUAUFBAU.md")
K_NEU, V_NEU = "knoten", "doku/vorgaben"      # Aufbau des Arbeitsverzeichnisses
K_ALT, V_ALT = "kicad", "vorgaben"            # Aufbau bis 15.11.2026 (z. B. im Freigabe-Commit 9b47d73)
FREIGABE = "3da8b96"   # V0.2 Stufe 4 freigegeben (21.11.2026); V0.1: 9b47d73

# Erzeugte Dateien (CLAUDE.md, Regel 3) relativ zum KiCad-Ordner; Ordner = alles darin
ERZEUGT_REL = [
    "CAN_Lernpruefstand.kicad_pro", "CAN_Lernpruefstand.kicad_sch", "CAN_Lernpruefstand.kicad_pcb",
    "CAN_Lernpruefstand.kicad_sym", "fp-lib-table", "sym-lib-table",
    "CAN_Lernpruefstand.pretty/", "Connector_CAN_Lernpruefstand.pretty/",
    "TerminalBlock_CAN_Lernpruefstand.pretty/",
    "reports/Auflegeprobe_J1_J2_1zu1.pdf", "reports/Auflegeprobe_J1_J2_1zu1.svg",
    "reports/Auflegeprobe_J5_1zu1.pdf", "reports/Auflegeprobe_J5_1zu1.svg",
    "reports/BAUTEILPRUEFUNG.md", "reports/CAN_Lernpruefstand_Platzierung_1zu1.pdf",
    "reports/CAN_Lernpruefstand_Routing_1zu1.pdf", "reports/CAN_Lernpruefstand_Schaltplan.pdf",
    "reports/DSN_BEZUG.md", "reports/DSN_PRUEFUNG.md", "reports/LIBPRUEFUNG.md",
    "reports/NETZLISTE_REIHENFOLGE.md", "reports/PLATZIERUNG.md", "reports/ROUTING.md",
    "reports/SCHALTPLANPRUEFUNG.md", "reports/drc.json", "reports/drc.txt",
    "reports/drc_routing.json", "reports/drc_routing.txt", "reports/erc.json",
    "reports/erc.txt", "reports/netlist.net", "reports/platzierung.json",
]

# Seit Stufe 5 V0.2 (Entscheidung Nutzer, 21.11.2026): fertigung/CAN_Lernpruefstand_Schaltplan.pdf erzeugt
# export_schaltplan_pdf.sh aus dem Schaltplan; vorher von Hand abgelegte Kopie (Stand V0.1). Erzeugt und verglichen
# wird sie nur, wenn der geprüfte Commit das Skript enthält; in älteren Commits (z. B. 3da8b96) bleibt sie im Klon
# unverändert und wird nicht verglichen. (Skript relativ zum KiCad-Ordner, erzeugte Dateien, Anzeige)
ERZEUGT_AB = [("scripts/export_schaltplan_pdf.sh", ["fertigung/CAN_Lernpruefstand_Schaltplan.pdf"],
               "export_schaltplan_pdf.sh")]

# Von Hand geschrieben (CLAUDE.md, Regel 3): bleiben im Klon, gehören nicht zu den erzeugten Dateien
HAND_REL = ["reports/NETZLISTE_VERGLEICH.md", "reports/ABNAHME.md"]
# Ergebnisse von Stufe 5 (export_fertigung.sh, check_neuaufbau.py): nicht Teil des Neuaufbaus; im Freigabe-Commit
# von Stufe 4 V0.2 (3da8b96) stehen sie noch auf dem Stand V0.1. Sie bleiben im Klon und werden nicht verglichen.
STUFE5_REL = ["reports/FERTIGUNG.md", "reports/NEUAUFBAU.md", "reports/Fertigung_Gerber_rueckgelesen.pdf",
              "reports/drc_fertigung.json", "reports/fertigung_flaechen.json", "reports/fertigung_bilder/"]

SCHRITTE_REL = [  # (Anzeige, Interpreter, Skript relativ zum KiCad-Ordner)
    ("gen_lib.py", "python3", "scripts/gen_lib.py"),
    ("check_netzliste_reihenfolge.sh", "bash", "scripts/check_netzliste_reihenfolge.sh"),
    ("build_schaltplan.sh", "bash", "scripts/build_schaltplan.sh"),
    ("build_routing.sh (mit build_platine.sh)", "bash", "scripts/build_routing.sh"),
    ("gen_auflegeprobe.py", "python3", "scripts/gen_auflegeprobe.py"),
    ("gen_auflegeprobe_j5.py", "python3", "scripts/gen_auflegeprobe_j5.py"),   # seit V0.2 (Stufe 1)
    ("check_dsn.py", "python3", "scripts/check_dsn.py"),
]

# Zeilen mit Erstellungsdatum/-zeit, die ein Neuaufbau zwangsläufig ändert (Muster auf Bytes)
DATUM = [
    (rb'^\s*\(date "[^"]*"\)\s*$', "Netzliste: (date …)"),
    (rb'^\s*"date": "[^"]*",?\s*$', "JSON: \"date\""),
    (rb'^ERC report \(.*\)\s*$', "ERC-Text: Kopfzeile mit Datum"),
    (rb'^\*\* Created on .*\*\*\s*$', "DRC-Text: „Created on …“"),
    (rb'/CreationDate \(D:[^)]*\)', "PDF: /CreationDate"),
    (rb'/ModDate \(D:[^)]*\)', "PDF: /ModDate"),
    # Pfad statt Datum: kicad-cli schreibt den absoluten Pfad des Schaltplans in die Netzliste; im Klon liegt er
    # zwangsläufig woanders. Daraus folgt die Prüfsumme in NETZLISTE_REIHENFOLGE.md (Netzliste ohne Datumszeile).
    (rb'^\s*\(source "[^"]*"\)\s*$', "Netzliste: (source …) absoluter Pfad"),
    (rb'^Netzliste A: SHA-256 ohne Datumszeile .*$', "Prüfsumme der Netzliste (enthält den Pfad aus (source …))"),
]


def pdf_stroeme(daten):
    """Alle Datenströme einer PDF-Datei, entpackt (zlib) wo möglich. cairo legt das Erstellungsdatum in einen
    komprimierten Objektstrom; ändert sich dessen Länge, verschieben sich auch Längenangaben und xref-Tabelle.
    Verglichen wird deshalb der Inhalt aller Ströme außer dem Querverweisstrom (/Type /XRef), der nur Offsets
    enthält."""
    erg = []
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", daten, re.S):
        kopf = daten[daten.rfind(b" obj", 0, m.start()):m.start()]
        if b"/XRef" in kopf:        # Querverweisstrom: nur Byte-Offsets, folgt aus den Längen der übrigen Ströme
            continue
        try:
            erg.append(zlib.decompress(m.group(1)))
        except zlib.error:
            erg.append(m.group(1))
    return erg


def ordner(commit):
    """KiCad- und Vorgabenordner im Commit: neuer Aufbau, wenn knoten/ dort existiert, sonst der alte."""
    r = subprocess.run(["git", "cat-file", "-e", "%s:%s" % (commit, K_NEU)], cwd=WURZEL, capture_output=True)
    return (K_NEU, V_NEU) if r.returncode == 0 else (K_ALT, V_ALT)


def eingaben_vergleichen(commit, k, v):
    """Eingaben (Skripte, Herstellerunterlagen, Vorgaben, SES, NETZLISTE_VERGLEICH.md) im Arbeitsverzeichnis
    gegen den Commit. Pfade im Commit (Ordner k, v) werden auf den neuen Aufbau abgebildet. Rückgabe
    (geaendert, nicht_versioniert) mit Pfaden des Arbeitsverzeichnisses; geändert = Inhalt anders, im Commit
    fehlend (versioniert, neu) oder im Arbeitsverzeichnis fehlend."""
    paare = [(k + "/scripts", K_NEU + "/scripts"), (k + "/referenzen", K_NEU + "/referenzen"), (v, V_NEU),
             (k + "/reports/freerouting", K_NEU + "/reports/freerouting"),
             (k + "/reports/NETZLISTE_VERGLEICH.md", K_NEU + "/reports/NETZLISTE_VERGLEICH.md")]
    im_commit = {}
    for alt, neu in paare:
        for p in git("ls-tree", "-r", "--name-only", commit, "--", alt).split("\n"):
            if p:
                im_commit[neu + p[len(alt):]] = p
    neu_pfade = [neu for _, neu in paare]
    versioniert = [p for p in git("ls-files", "--", *neu_pfade).split("\n") if p]
    geaendert = set(p for p in versioniert if p not in im_commit)
    for p, p_commit in im_commit.items():
        pfad = os.path.join(WURZEL, p)
        if not os.path.isfile(pfad) or open(pfad, "rb").read() != git("show", "%s:%s" % (commit, p_commit), binaer=True):
            geaendert.add(p)
    nicht_versioniert = [p for p in git("ls-files", "--others", "--exclude-standard", "--", *neu_pfade).split("\n")
                         if p]
    return sorted(geaendert), nicht_versioniert


def git(*args, cwd=WURZEL, binaer=False):
    r = subprocess.run(["git"] + list(args), cwd=cwd, capture_output=True, check=True)
    return r.stdout if binaer else r.stdout.decode("utf-8")


def dateien(basis, eintrag):
    p = os.path.join(basis, eintrag)
    if eintrag.endswith("/"):
        if not os.path.isdir(p):
            return []
        return sorted(os.path.relpath(os.path.join(d, f), basis) for d, _, fs in os.walk(p) for f in fs)
    return [eintrag] if os.path.exists(p) else []


def maskieren(daten):
    """Datumsangaben ersetzen; Rückgabe (Bytes, {Regel: Anzahl})."""
    zaehler = {}
    for muster, name in DATUM:
        daten, n = re.subn(muster, b"<DATUM>", daten, flags=re.M)
        if n:
            zaehler[name] = n
    return daten, zaehler


def vergleichen(klon, commit, pfad):
    try:
        alt = git("show", "%s:%s" % (commit, pfad), binaer=True)
    except subprocess.CalledProcessError:
        return "neu (nicht im freigegebenen Stand)", False
    neu_pfad = os.path.join(klon, pfad)
    if not os.path.exists(neu_pfad):
        return "**fehlt nach dem Neuaufbau**", False
    neu = open(neu_pfad, "rb").read()
    if alt == neu:
        return "bitgleich", True
    a, za = maskieren(alt)
    b, zb = maskieren(neu)
    if a == b and za == zb:
        return "gleich bis auf %s" % ", ".join("%s: %d" % kv for kv in sorted(za.items())), True
    if pfad.endswith(".pdf"):
        sa, sb = pdf_stroeme(alt), pdf_stroeme(neu)
        ma = [maskieren(s) for s in sa]
        mb = [maskieren(s) for s in sb]
        if len(sa) == len(sb) and ma == mb:
            z = {}
            for _, zz in ma:
                for k, n in zz.items():
                    z[k] = z.get(k, 0) + n
            return ("Inhalt gleich: alle %d Datenströme (ohne Querverweisstrom) entpackt gleich bis auf %s (Längen "
                    "und Offsets verschieben sich dadurch)" % (len(sa), ", ".join("%s: %d" % kv for kv in sorted(z.items())))), True
    # erste abweichende Zeile zur Diagnose
    la, lb = a.split(b"\n"), b.split(b"\n")
    for i, (x, y) in enumerate(zip(la, lb)):
        if x != y:
            return "**ABWEICHUNG** ab Zeile %d (%d/%d Zeilen)" % (i + 1, len(la), len(lb)), False
    return "**ABWEICHUNG** (Länge %d/%d Zeilen)" % (len(la), len(lb)), False


def json_lesen(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def ergebnis_zeile(p, muster):
    if not os.path.exists(p):
        return "– (Datei fehlt)"
    with open(p, encoding="utf-8") as fh:
        for z in fh:
            if re.search(muster, z):
                return z.strip().replace("|", "\\|")
    return "– (Ergebniszeile nicht gefunden)"


def drc_zahlen(p):
    d = json_lesen(p)
    return (len(d.get("violations", [])), len(d.get("unconnected_items", [])),
            len(d.get("schematic_parity", [])), len(d.get("ignored_checks", [])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", default=FREIGABE)
    ap.add_argument("--ziel")
    a = ap.parse_args()
    try:
        commit = git("rev-parse", "--verify", a.commit + "^{commit}").strip()
        kommentar = git("log", "-1", "--format=%s", commit).strip()
    except subprocess.CalledProcessError:
        print("FEHLER: Commit unbekannt:", a.commit)
        return 3
    ziel = a.ziel or tempfile.mkdtemp(prefix="neuaufbau_")
    os.makedirs(ziel, exist_ok=True)
    if os.listdir(ziel):
        print("FEHLER: Zielordner ist nicht leer:", ziel)
        return 3
    leer_vorher = len(os.listdir(ziel))
    t0 = time.time()
    subprocess.run(["git", "clone", "-q", "--no-hardlinks", "--no-checkout", WURZEL, ziel], check=True)
    subprocess.run(["git", "-C", ziel, "checkout", "-q", "--detach", commit], check=True)
    k, v = ordner(commit)
    ab_aktiv, ab_inaktiv = [], []      # ERZEUGT_AB: Skript im Commit vorhanden bzw. nicht
    for skript, ausgaben, name in ERZEUGT_AB:
        drin = subprocess.run(["git", "cat-file", "-e", "%s:%s/%s" % (commit, k, skript)], cwd=WURZEL,
                              capture_output=True).returncode == 0
        (ab_aktiv if drin else ab_inaktiv).append((skript, ausgaben, name))
    ERZEUGT = [k + "/" + e for e in ERZEUGT_REL] + [k + "/" + e for _, aus, _ in ab_aktiv for e in aus]
    SCHRITTE = [(name, [prog, k + "/" + skript]) for name, prog, skript in SCHRITTE_REL] + \
        [(name, ["bash", k + "/" + skript]) for skript, _, name in ab_aktiv]

    # erzeugte Dateien löschen
    geloescht = []
    for e in ERZEUGT:
        for f in dateien(ziel, e):
            os.remove(os.path.join(ziel, f))
            geloescht.append(f)
        if e.endswith("/") and os.path.isdir(os.path.join(ziel, e)):
            shutil.rmtree(os.path.join(ziel, e))
    versioniert = set(git("ls-files", cwd=ziel).split("\n")) - {""}
    rest = sorted(f for f in versioniert if os.path.exists(os.path.join(ziel, f)))
    hand = [k + "/" + e for e in HAND_REL]
    stufe5 = [k + "/" + e for e in STUFE5_REL]
    stufe5_rest = [f for f in rest if any(f == e or (e.endswith("/") and f.startswith(e)) for e in stufe5)]
    erzeugt_rest = [f for f in rest if (re.search(r"\.kicad_(pcb|sch|pro|sym|mod)$|lib-table$", f)
                                        and not f.startswith(k + "/referenzen/")    # Herstellerunterlagen (Nr. 3e/3f)
                                        and not f.startswith(v + "/"))   # Vorgaben, z. B. Soldered-Modul in datenblaetter/
                    or (f.startswith(k + "/reports/") and not f.startswith(k + "/reports/freerouting/")
                        and f not in hand and f not in stufe5_rest)]

    # Eingaben des Arbeitsverzeichnisses gegen den Commit (Skripte, Sollwerte, Quellen, SES)
    geaendert, nicht_versioniert = eingaben_vergleichen(commit, k, v)

    # bauen
    protokoll = []
    for name, cmd in SCHRITTE:
        s = time.time()
        r = subprocess.run(cmd, cwd=ziel, capture_output=True, text=True)
        letzte = [z for z in (r.stdout + r.stderr).strip().split("\n")
                  if z and "Fontconfig" not in z and "traits" not in z and "wxApp" not in z]
        protokoll.append((name, r.returncode, time.time() - s, letzte[-1] if letzte else ""))
        print("%-45s Exit %d  %s" % (name, r.returncode, letzte[-1] if letzte else ""))

    # vergleichen
    soll = sorted(set(geloescht))
    neu_erzeugt = sorted(set(f for e in ERZEUGT for f in dateien(ziel, e)))
    zeilen, abw = [], 0
    for f in sorted(set(soll) | set(neu_erzeugt)):
        text, ok = vergleichen(ziel, commit, f)
        abw += 0 if ok else 1
        zeilen.append((f, text))
    status = git("status", "--porcelain", "--untracked-files=all", cwd=ziel).split("\n")
    fremd = sorted(z[3:] for z in status if z and z[3:] not in soll and not z[3:].endswith(".kicad_prl")
                   and "__pycache__" not in z and "fp-info-cache" not in z)

    # Prüfergebnisse
    R = os.path.join(ziel, k, "reports")
    erc = json_lesen(os.path.join(R, "erc.json"))
    erc_n = sum(len(s.get("violations", [])) for s in erc.get("sheets", []))
    erc_ign = len(erc.get("ignored_checks", []))
    drc_p = drc_zahlen(os.path.join(R, "drc.json"))
    drc_r = drc_zahlen(os.path.join(R, "drc_routing.json"))
    pruef = [
        ("Bibliothek (check_lib.py)", "LIBPRUEFUNG.md", r"^\*\*Ergebnis"),
        ("Schaltplan und Netzliste gegen Soll (check_schaltplan.py)", "SCHALTPLANPRUEFUNG.md", r"^\*\*Ergebnis"),
        ("Netzliste unabhängig von der Build-Reihenfolge", "NETZLISTE_REIHENFOLGE.md", r"ohne Exportdatum identisch"),
        ("Platzierung (check_platzierung.py)", "PLATZIERUNG.md", r"^\*\*Ergebnis"),
        ("Bauteile J3/J6/TP1 (check_bauteile.py)", "BAUTEILPRUEFUNG.md", r"^\*\*Ergebnis"),
        ("DSN-Regeln (check_dsn.py)", "DSN_PRUEFUNG.md", r"^\*\*Ergebnis"),
        ("DSN gegen Bezugslauf (check_dsn_bezug.py)", "DSN_BEZUG.md", r"^\*\*Ergebnis"),
        ("Routing (check_routing.py)", "ROUTING.md", r"^\*\*Ergebnis"),
    ]
    build_ok = all(rc == 0 for _, rc, _, _ in protokoll)
    gesamt_ok = build_ok and abw == 0 and not fremd and not erzeugt_rest and erc_n == 0 and erc_ign == 0 \
        and drc_r == (0, 0, 0, 0) and drc_p[0] == 0 and drc_p[2] == 0 and drc_p[3] == 0
    dauer = time.time() - t0

    L = []
    L.append("# Neuaufbau aus den Skripten (Stufe 5, Teil A)")
    L.append("")
    L.append("Erzeugt von `knoten/scripts/check_neuaufbau.py`. Alle erzeugten Dateien werden in einem leeren Ordner aus "
             "den Skripten neu gebaut und Datei für Datei mit dem freigegebenen Stand verglichen.")
    L.append("")
    L.append("**Ergebnis: %s** – %d Builds, %d erzeugte Dateien verglichen, %d Abweichungen."
             % ("BESTANDEN" if gesamt_ok else "NICHT BESTANDEN", len(protokoll), len(zeilen), abw))
    L.append("")
    L.append("## Ausgangslage")
    L.append("")
    L.append("| | |")
    L.append("|---|---|")
    L.append("| freigegebener Stand | Commit `%s` („%s“) |" % (commit[:7], kommentar))
    L.append("| Ausgabeordner | temporär (`mktemp`), vor dem Klonen leer (%d Einträge), nach dem Lauf gelöscht |" % leer_vorher
             if not a.ziel else "| Ausgabeordner | `%s`, vor dem Klonen leer |" % a.ziel)
    L.append("| Inhalt | `git clone --no-hardlinks` dieses Repositorys, ausgecheckt auf `%s`; Ordner dort `%s/`, `%s/` |"
             % (commit[:7], k, v))
    L.append("| gelöschte erzeugte Dateien | %d (Liste `ERZEUGT` im Skript) |" % len(soll))
    L.append("| verbliebene versionierte Dateien (Quellen) | %d |" % len(rest))
    L.append("| davon nach Dateityp erzeugt (ohne Herstellerunterlagen in `referenzen/` und Vorgaben in `%s/`) | %d %s |"
             % (v, len(erzeugt_rest), ", ".join(erzeugt_rest) or ""))
    L.append("| davon von Hand geschrieben | %s |" % (", ".join("`%s`" % f for f in rest if f in hand) or "keine"))
    L.append("| davon Ergebnisse von Stufe 5 (nicht neu gebaut, nicht verglichen) | %d |" % len(stufe5_rest))
    for skript, aus, _ in ab_inaktiv:
        L.append("| erzeugt erst ab einem Commit mit `%s` (in `%s` nicht enthalten: nicht neu gebaut, nicht verglichen) "
                 "| %s |" % (skript, commit[:7], ", ".join("`%s/%s`" % (k, e) for e in aus)))
    L.append("| Eingaben im Arbeitsverzeichnis gegenüber `%s` geändert (Skripte, Quellen, Vorgaben, SES) | %s |"
             % (commit[:7], ", ".join("`%s`" % g for g in geaendert) or "keine"))
    L.append("| neue, noch nicht versionierte Dateien dort | %s |"
             % (", ".join("`%s`" % g for g in nicht_versioniert) or "keine"))
    L.append("| Werkzeuge | KiCad %s, %s |" % (
        subprocess.run(["/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli", "version"], capture_output=True,
                       text=True).stdout.strip(), subprocess.run(["python3", "--version"], capture_output=True,
                                                                 text=True).stdout.strip()))
    L.append("| Dauer | %.0f s |" % dauer)
    L.append("")
    L.append("Quellen sind Skripte, Sollwerte (`scripts/soll/`), Herstellerunterlagen (`referenzen/`), Vorgaben, "
             "`reports/NETZLISTE_VERGLEICH.md` und `reports/ABNAHME.md` (von Hand) und `reports/freerouting/` "
             "(SES-Bezugsstand und Eingabe-DSN des Bezugslaufs, `reports/freerouting/BEZUG.txt`). Freerouting läuft im Neuaufbau nicht; `build_routing.sh` importiert die abgelegte SES-Datei, "
             "wie im freigegebenen Ablauf. Die Skripte der Stufe 5 (`export_fertigung.sh` und folgende) sind am "
             "Neuaufbau nicht beteiligt, ihre Ergebnisse im Commit werden weder gelöscht noch verglichen.")
    L.append("")
    L.append("## Builds")
    L.append("")
    L.append("| Schritt | Exit | Dauer | letzte Ausgabe |")
    L.append("|---|---|---|---|")
    for name, rc, d, z in protokoll:
        L.append("| %s | %d | %.0f s | %s |" % (name, rc, d, z.replace("|", "\\|")))
    L.append("")
    L.append("## Prüfungen im Neuaufbau")
    L.append("")
    L.append("| Prüfung | Ergebnis |")
    L.append("|---|---|")
    L.append("| ERC (`--severity-all`) | %d Meldungen, %d ausgeblendete Prüfungen |" % (erc_n, erc_ign))
    L.append("| DRC Platzierung (`--schematic-parity --severity-all`) | %d Verstöße, %d unverbunden (vor dem Routing "
             "erwartet), %d Abweichungen Schaltplan–Platine, %d ausgeblendete Prüfungen |" % drc_p)
    L.append("| DRC Routing (`--schematic-parity --severity-all`) | %d Verstöße, %d unverbunden, %d Abweichungen "
             "Schaltplan–Platine, %d ausgeblendete Prüfungen |" % drc_r)
    for name, datei, muster in pruef:
        L.append("| %s | %s |" % (name, ergebnis_zeile(os.path.join(R, datei), muster)))
    L.append("")
    L.append("Die Netzliste gegen die Verbindungstabelle prüft `check_schaltplan.py` (gegen `soll/verbindungen_soll.csv`, "
             "von Hand aus der Tabelle „Verbindungen je Knoten“ abgeschrieben); der Zeilenvergleich von Hand steht in "
             "`reports/NETZLISTE_VERGLEICH.md`.")
    L.append("")
    L.append("## Vergleich mit dem freigegebenen Stand")
    L.append("")
    L.append("Jede erzeugte Datei gegen `git show %s:<Pfad>`. Ausgeblendet werden nur Zeilen mit Erstellungsdatum "
             "und Zeilen mit dem absoluten Pfad des Schaltplans (Muster `DATUM` im Skript); deren Zahl muss auf beiden Seiten gleich sein. PDF-Dateien werden zusätzlich Datenstrom für Datenstrom entpackt verglichen, ohne den Querverweisstrom (nur Byte-Offsets)." % commit[:7])
    L.append("")
    L.append("| Datei | Ergebnis |")
    L.append("|---|---|")
    for f, t in zeilen:
        L.append("| `%s` | %s |" % (f, t))
    L.append("")
    L.append("Weitere Änderungen im Klon außerhalb der erzeugten Dateien: %s" % (", ".join("`%s`" % f for f in fremd) or "keine"))
    L.append("")
    with open(BERICHT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    if not a.ziel:
        shutil.rmtree(ziel, ignore_errors=True)
    print("Bericht:", os.path.relpath(BERICHT, WURZEL), "–", "BESTANDEN" if gesamt_ok else "NICHT BESTANDEN",
          "(%d Abweichungen)" % abw)
    return 0 if gesamt_ok else 1


if __name__ == "__main__":
    sys.exit(main())
