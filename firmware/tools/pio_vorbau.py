"""Vorbau fuer PlatformIO -- platformio.ini: extra_scripts = pre:tools/pio_vorbau.py

Laeuft vor jedem Bau der Umgebung, die ihn eintraegt, im Python von PlatformIO
(SCons), und vor board_build.embed_files. Drei Aufgaben:

1. src/dashboard.html entsteht aus web/src (tools/dashboard_bauen.py), bevor
   PlatformIO die Datei als Rohbytes einbindet. Geschrieben wird nur bei
   geaenderten Bytes -- sonst linkte PlatformIO bei jedem Bau neu. Bei Fehlern in
   den Quellen bricht der Bau ab.
2. FLASH_GEBAUT_MB fuer das JSON (konst.flash_gebaut_mb) aus upload.flash_size
   der Board-Definition, etwa "8MB". Die Firmware selbst kennt nur die Flash-ID
   (cores/esp32/Esp.cpp, getFlashChipSize), und die meldet auf dem Labor-Board
   16 MB [gemessen 2026-09-10, README].
3. src/konfig/bau_kennung.h (gitignoriert) mit der Bau-Kennung: Kurzhash von HEAD,
   "+" bei nicht committeten Aenderungen an versionierten Dateien unter Code/esp32s3,
   sonst ein Leerzeichen, dahinter die Bauzeit MMTThhmm -- 16 Zeichen, etwa
   "04f3e51+09162211" (docs/entwurf/stufe-3.md, 2.4). Ohne git "kein git " und die
   Bauzeit. Geschrieben wird nur bei geaenderten Bytes; nur src/konfig/bau.cpp
   bindet die Datei ein.

SCons laedt diese Datei per exec: ein __main__-Block laeuft nicht, und auf
__file__ ist kein Verlass. Den Projektordner liefert env.subst("$PROJECT_DIR").
Die Datei laeuft auch bei `pio run -t upload` und `-t clean` mit.
"""

import subprocess
import sys
import time
from pathlib import Path

Import("env")  # noqa: F821 -- stellt SCons bereit

projekt = Path(env.subst("$PROJECT_DIR"))  # noqa: F821
sys.path.insert(0, str(projekt / "tools"))

import dashboard_bauen  # noqa: E402

try:
    if dashboard_bauen.schreiben_wenn_geaendert(projekt):
        print("Vorbau: %s neu gebaut aus %s" % (dashboard_bauen.ZIEL, dashboard_bauen.QUELLEN))
except dashboard_bauen.BauFehler as fehler:
    print("FEHLER Vorbau: %s" % fehler)
    env.Exit(1)  # noqa: F821



def git(*argumente):
    return subprocess.run(["git", *argumente], cwd=str(projekt), capture_output=True, text=True,
                          check=True, timeout=10).stdout.strip()


try:
    kopf = git("rev-parse", "--short=7", "HEAD")[:7].ljust(7)
    kopf += "+" if git("status", "--porcelain", "--untracked-files=no", "--", ".") else " "
except (OSError, subprocess.SubprocessError):
    kopf = "kein git "[:8]
kennung = kopf + time.strftime("%m%d%H%M")
assert len(kennung) == 16, kennung
kennung_datei = projekt / "src" / "konfig" / "bau_kennung.h"
kennung_text = ("/* Erzeugt von tools/pio_vorbau.py vor jedem Bau -- nicht versioniert, nicht von Hand aendern. */\n"
                "#pragma once\n"
                "#define BAU_KENNUNG \"%s\"\n" % kennung)
if not kennung_datei.exists() or kennung_datei.read_text(encoding="utf-8") != kennung_text:
    kennung_datei.write_text(kennung_text, encoding="utf-8")

groesse = env.BoardConfig().get("upload.flash_size", "")  # noqa: F821
if groesse.upper().endswith("MB") and groesse[:-2].isdigit():
    env.Append(CPPDEFINES=[("FLASH_GEBAUT_MB", int(groesse[:-2]))])  # noqa: F821
else:
    print("Vorbau: upload.flash_size %r nicht lesbar -- flash_gebaut_mb bleibt 0" % groesse)
