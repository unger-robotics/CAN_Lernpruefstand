# Projektvariante von Jan Ungers schreiben_md_pdf (MIT, siehe latex/LICENSE-Vorlage).
# Aufruf im Stammordner. Die editierbaren SVGs sind die Quellen für die Bild-PDFs.
SHELL = /bin/sh
XELATEX ?= xelatex
TEXFLAGS = -no-shell-escape -halt-on-error -file-line-error -interaction=nonstopmode -output-directory=docs
NOTIZ = docs/Lernnotiz-Busprotokolle
HEFT = docs/CAN-Laborheft
TAFELN = $(wildcard images/grundlagen/*.svg)
BILDER = $(TAFELN) $(wildcard images/messlabor/*.svg)
STYLE = latex/amr-notes-style.tex latex/logo-jan-rund-klein.pdf latex/qr-github-unger-robotics.pdf $(wildcard latex/fonts/*.ttf latex/fonts/*.otf)
.PHONY: all notiz laborheft grafik tex pruefen aufraeumen
all: grafik notiz laborheft
grafik: $(BILDER:.svg=.pdf)
notiz: $(NOTIZ).pdf
laborheft: $(HEFT).pdf
images/%.pdf: images/%.svg scripts/svgpdf.py latex/fonts.conf $(STYLE)
	python3 scripts/svgpdf.py "$<" "$@"
$(NOTIZ).tex: $(NOTIZ).md $(TAFELN:.svg=.pdf) scripts/notiz.py latex/can-notiz.latex $(wildcard latex/*.lua latex/*.py) latex/amr-code.theme
	python3 scripts/notiz.py
$(NOTIZ).pdf: $(NOTIZ).tex $(TAFELN:.svg=.pdf) $(STYLE)
	$(XELATEX) $(TEXFLAGS) $(NOTIZ).tex
	$(XELATEX) $(TEXFLAGS) $(NOTIZ).tex
	$(XELATEX) $(TEXFLAGS) $(NOTIZ).tex
$(HEFT).pdf: $(HEFT).tex $(STYLE)
	$(XELATEX) $(TEXFLAGS) $(HEFT).tex
	$(XELATEX) $(TEXFLAGS) $(HEFT).tex
# Beide vorhandenen TeX-Quellen neu setzen. Etwaige manuelle TeX-Änderungen bleiben erhalten.
tex:
	$(XELATEX) $(TEXFLAGS) $(HEFT).tex
	$(XELATEX) $(TEXFLAGS) $(HEFT).tex
	$(XELATEX) $(TEXFLAGS) $(NOTIZ).tex
	$(XELATEX) $(TEXFLAGS) $(NOTIZ).tex
	$(XELATEX) $(TEXFLAGS) $(NOTIZ).tex
pruefen:
	python3 scripts/pruefen.py
	python3 scripts/auswertung.py --test
aufraeumen:
	rm -f docs/*.aux docs/*.log docs/*.toc docs/*.out docs/*.fls docs/*.xdv

# Optionale Referenztests. Bei den Prüfungen wird kein serieller Port geöffnet.
.PHONY: hosttest pdfpruefung
hosttest:
	python3 tests/host.py
pdfpruefung:
	python3 scripts/pdfpruefung.py
