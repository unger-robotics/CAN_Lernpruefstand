# Labor Seeed Studio XIAO ESP32S3 -- rote LED an D0, Taster an D1, Dashboard ueber
# WLAN; ab Stufe 2 dazu CAN ueber den MCP2518FD, ab Stufe 3 FD-faehig (knoten_a_fd, knoten_b_fd).
#
# Zielversion GNU Make 3.81 (macOS-Bordversion): kein $(file), kein .ONESHELL.
# Grundregel wie in Code/Makefile: kein `|| true`, kein vorangestelltes `-`.
#
# `flashen` greift auf Hardware zu und laeuft deshalb NIE automatisch mit --
# dieselbe Klasse wie `esp32-flash` im Lernpfad. Immer mit `-e`: ohne flasht
# `pio run -t upload` jede Umgebung der platformio.ini nacheinander.
#
# ENV waehlt die Umgebung der platformio.ini. `:=` statt `?=`: eine
# Umgebungsvariable ENV -- POSIX-Shells lesen daraus ihre Startdatei -- soll
# nicht wirken; `make bauen ENV=...` auf der Kommandozeile gilt trotzdem.
#
# cantools (Signalkatalog src/can/lab_can.dbc) laeuft nur in .venv/, einem
# eigenen Python-Kontext aus requirements-can.txt (`make can-venv`). Der
# generierte Code ist versioniert: `make bauen` braucht cantools nicht,
# `make test` schon -- es prueft den Katalog mit (T-L04).

PIO    ?= $(HOME)/.local/bin/pio
NODE   ?= node
PYTHON ?= python3
CAN_PY := .venv/bin/python
ENV    := solo
PORT   ?=

ifneq ($(PORT),)
UPLOAD_PORT  := --upload-port '$(PORT)'
MONITOR_PORT := --port '$(PORT)'
endif

# Welche Netzvariante gebaut wird, entscheidet allein, ob src/zugang.h existiert
# (main.cpp: __has_include). Die Zeile dient nur der Orientierung vor dem Bau.
ifeq ($(wildcard src/zugang.h),)
ZUGANG := ohne src/zugang.h -- WLAN aus, Bedienung seriell
else
ZUGANG := mit src/zugang.h -- Heimnetz laut WLAN_SSID, Access Point nur mit AP_PASSWORT
endif

.DEFAULT_GOAL := hilfe
.PHONY: hilfe pio-vorhanden bauen test dashboard flashen monitor ports clean zugang \
        can-vorhanden can-venv can can-pruefen can-4k can-4k-pruefen

hilfe:
	@printf 'Labor XIAO ESP32S3 -- LED an D0, Taster an D1, beide aktiv LOW\n\n'
	@printf '  make bauen        nur uebersetzen (Umgebung ENV), baut das Dashboard mit\n'
	@printf '  make test         Host-Tests: Signalkatalog, Kerne (Unity, native), Dashboard (node) -- ohne Board\n'
	@printf '  make dashboard    src/dashboard.html aus web/src bauen, ohne Firmware\n'
	@printf '  make can          src/can/generiert/ und docs/entwurf/signalkatalog.md aus src/can/lab_can.dbc\n'
	@printf '  make can-pruefen  Signalkatalog in zehn Schritten pruefen (tools/can_dbc_check.py)\n'
	@printf '  make can-4k       can_4k/generiert/ aus can_4k/pruefstand_4k.dbc (Vier-Knoten-Aufbau)\n'
	@printf '  make can-4k-pruefen  Katalog des Vier-Knoten-Aufbaus in neun Schritten pruefen (tools/can_4k.py)\n'
	@printf '  make can-venv     .venv/ mit cantools aus requirements-can.txt anlegen -- einmal, braucht Netz\n'
	@printf '  make flashen      auf das Board spielen -- nie automatisch; vorher make ports\n'
	@printf '  make monitor      serielle Ausgabe lesen, Ende mit Strg-C\n'
	@printf '  make ports        je /dev/cu.usbmodem* die USB-Seriennummer (MAC) -- ohne Reset\n'
	@printf '  make zugang       src/zugang.h aus der Vorlage anlegen -- ueberschreibt nie\n'
	@printf '  make clean        .pio/ entfernen (src/zugang.h und .venv/ bleiben)\n\n'
	@printf 'Dashboard -- die Adresse steht seriell in der Zeile WLAN (Befehl s):\n'
	@printf '  Heimnetz       http://amr-esp32s3.local/ (solo), amr-knoten-a.local/, amr-knoten-b.local/\n'
	@printf '                 oder die IP aus dieser Zeile\n'
	@printf '  Access Point   WLAN AMR-ESP32S3, AMR-KNOTEN-A oder AMR-KNOTEN-B, dann http://192.168.4.1/\n'
	@printf '  Bauvariante    %s\n\n' '$(ZUGANG)'
	@printf 'Schalter:\n'
	@printf '  ENV=solo                    Umgebung: solo, knoten_a, knoten_b, knoten_a_fd oder knoten_b_fd (Vorgabe: %s)\n' '$(ENV)'
	@printf '  PORT=/dev/cu.usbmodem1101   Port vorgeben (Vorgabe: PlatformIO sucht)\n'
	@printf '  PIO=<pfad>                  PlatformIO (Vorgabe: %s)\n' '$(PIO)'
	@printf '  CAN_PY=<pfad>               Python mit cantools (Vorgabe: %s)\n' '$(CAN_PY)'

pio-vorhanden:
	@test -x '$(PIO)' || { \
	  printf 'FEHLER: PlatformIO nicht gefunden: %s\n' '$(PIO)'; \
	  printf '  Abhilfe: pipx install platformio\n'; \
	  exit 1; }

can-vorhanden:
	@test -x '$(CAN_PY)' || { \
	  printf 'FEHLER: Python mit cantools nicht gefunden: %s\n' '$(CAN_PY)'; \
	  printf '  Abhilfe: make can-venv\n'; \
	  exit 1; }

bauen: pio-vorhanden
	@printf 'Bau %s, %s\n' '$(ENV)' '$(ZUGANG)'
	'$(PIO)' run -e $(ENV)

# Erst die Signalkataloge (can_dbc_check, zehn Schritte; can_4k, neun Schritte), dann die Kerne ohne
# Arduino.h auf dem Rechner (platform native; pio laedt sie beim ersten Lauf nach
# ~/.platformio), dann das Dashboard. Den Glob loest node selbst auf -- ein
# Verzeichnis nimmt `node --test` in Node 24 nicht an.
test: pio-vorhanden can-pruefen can-4k-pruefen
	'$(PIO)' test -e native
	'$(NODE)' --test "web/test/*.test.js"

# Seite aus den Modulquellen (web/manifest.txt); nur Standardbibliothek, das
# System-Python genuegt. `make bauen` erledigt das ueber tools/pio_vorbau.py mit.
dashboard:
	'$(PYTHON)' tools/dashboard_bauen.py

# Legt .venv/ an, falls es fehlt, und installiert die gepinnten Pakete. Ein
# zweiter Lauf ist harmlos: pip laesst erfuellte Pins stehen.
can-venv:
	test -x .venv/bin/python || '$(PYTHON)' -m venv .venv
	.venv/bin/python -m pip install --disable-pip-version-check -r requirements-can.txt

# Schreibt eine Datei nur, wenn sich mehr als die Datumszeile von cantools
# aendert (tools/dbc_generieren.sh).
can: can-vorhanden
	CAN_PY='$(CAN_PY)' sh tools/dbc_generieren.sh

can-pruefen: can-vorhanden
	'$(CAN_PY)' tools/can_dbc_check.py

# Vier-Knoten-Aufbau (doku/Anforderungen.md, Festlegung A6): eigener Katalog ausserhalb
# von src/, damit die Laborfirmware ihn nicht mit uebersetzt.
can-4k: can-vorhanden
	'$(CAN_PY)' tools/can_4k.py erzeugen

can-4k-pruefen: can-vorhanden
	'$(CAN_PY)' tools/can_4k.py pruefen

flashen: pio-vorhanden
	@printf 'Bau %s, %s\n' '$(ENV)' '$(ZUGANG)'
	'$(PIO)' run -e $(ENV) -t upload $(UPLOAD_PORT)

# Legt src/zugang.h aus der Vorlage an und ueberschreibt eine bestehende nie.
# Die Datei ist gitignoriert (.gitignore, Abschnitt 6).
zugang:
	@test ! -e src/zugang.h || { \
	  printf 'src/zugang.h besteht schon -- nichts ueberschrieben\n'; \
	  exit 1; }
	cp src/konfig/zugang_vorlage.h src/zugang.h
	@printf 'src/zugang.h angelegt -- Platzhalter ersetzen, dann bauen und flashen.\n'

monitor: pio-vorhanden
	'$(PIO)' device monitor -e $(ENV) $(MONITOR_PORT)

# Welcher Port welches Board ist, steht in der IORegistry: unter jedem USB-Geraet die
# Seriennummer (beim XIAO ESP32S3 die MAC), tiefer bei IOSerialBSDClient der Port.
# ioreg oeffnet den Port nicht -- anders als esptool oder ein Monitor startet das
# Board also nicht neu. `-p IOUSB` zeigte nur die Seriennummer, keinen Port
# (docs/entwurf/stufe-2b.md, 7). Die Rolle eines Boards nennt die README.
ports:
	@test -x /usr/sbin/ioreg || { printf 'FEHLER: /usr/sbin/ioreg fehlt -- make ports gibt es nur unter macOS\n'; exit 1; }
	@/usr/sbin/ioreg -r -c IOUSBHostDevice -l -w0 | awk -F' = ' ' \
	  /\+-o .*<class IOUSBHostDevice/ { nummer = "-"; produkt = "" } \
	  /"USB Serial Number"/ { nummer = $$2; gsub(/"/, "", nummer) } \
	  /"USB Product Name"/ { produkt = $$2; gsub(/"/, "", produkt) } \
	  /"IOCalloutDevice"/ && /usbmodem/ { port = $$2; gsub(/"/, "", port); \
	    printf "%-24s %-20s %s\n", port, nummer, produkt; n++ } \
	  END { if (n == 0) print "kein /dev/cu.usbmodem* -- Board angesteckt? Datenkabel pruefen" }'

clean:
	rm -rf .pio
