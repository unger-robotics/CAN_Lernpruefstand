#!/usr/bin/env python3
# Listet alle per ![alt](datei.svg) eingebundenen SVG-Pfade einer Notiz (stdin),
# einen pro Zeile, dedupliziert. Das Makefile macht daraus die images/*.pdf-
# Prerequisites. Als Skript ausgelagert, weil Make die Klammern einer solchen
# Regex innerhalb von $(shell ...) mitzaehlt und der Ausdruck dort zerfaellt.
import sys, re

# ![...](pfad.svg)  bzw. ![...](<pfad mit leerzeichen.svg> "Titel")
MUSTER = re.compile(r'!\[[^\]]*\]\(\s*<?([^)<>"]+?\.svg)>?(?:\s+"[^"]*")?\s*\)', re.I)

gesehen = []
for pfad in MUSTER.findall(sys.stdin.read()):
    pfad = pfad.strip()
    # Externe Bilder laedt das Makefile nicht -- die muss pandoc selbst holen.
    if pfad.startswith(('http://', 'https://')) or pfad in gesehen:
        continue
    gesehen.append(pfad)

print('\n'.join(gesehen))
