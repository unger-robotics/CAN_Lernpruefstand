#!/usr/bin/env python3
# Formatiert ein ISO-Datum als deutsches "Monat Jahr" bzw. "Tag. Monat Jahr".
#   2026-07     -> Juli 2026
#   2026-07-07  -> 7. Juli 2026
# Nicht-ISO-Werte (z. B. bereits ausgeschriebene oder Zeiträume) werden
# unverändert durchgereicht; leere Eingabe ergibt leere Ausgabe.
import sys, re

sys.stdout.reconfigure(encoding="utf-8")  # unabhängig von der System-Locale

MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni",
          "Juli", "August", "September", "Oktober", "November", "Dezember"]

raw = (sys.argv[1] if len(sys.argv) > 1 else "").strip()

m = re.fullmatch(r"(\d{4})-(\d{1,2})(?:-(\d{1,2}))?", raw)
if m and 1 <= int(m.group(2)) <= 12:
    jahr, monat, tag = m.group(1), MONATE[int(m.group(2)) - 1], m.group(3)
    sys.stdout.write(f"{int(tag)}. {monat} {jahr}" if tag else f"{monat} {jahr}")
else:
    sys.stdout.write(raw)  # unverändert (inkl. leer)
