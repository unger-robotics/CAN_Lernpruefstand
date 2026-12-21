# Build-Hinweise und bekannte Stolpersteine

Diese Datei sammelt Probleme beim PDF-Build (`make` im Root → `pandoc` + `xelatex`)
und zeigt, wie Style (`amr-notes-style.tex`), Filter (`latex/*.lua`) und Helfer
(`latex/*.py`) sie lösen. Die Schreibregeln für Notizen stehen in der Root-`README.md`
unter „Schreibregeln für Notizen, die der Build verlangt“.

Die Notizen liegen eine Ebene tief in Themenordnern `docs/<ordner>/` (projekt,
hardware, messungen, lernen, buecher, leitfaeden), ihre PDFs entstehen daneben.
Das Makefile findet jeden Unterordner von `docs/` selbst; `make liste` zeigt die
gefundenen Notizen. `make` läuft trotzdem im Root: Style, Filter und Schriften
werden über `latex/…` geladen, und Bildpfade in den Notizen sind relativ zum Root
(`images/<ordner>/datei.svg`, nicht `../../images/…`). Eine einzelne Notiz baut
`make docs/<ordner>/<notiz>.pdf`.

**Grundsatz:** Ein PDF unter `docs/` mit gleichnamiger `.md` ist ein Artefakt; `make
clean` löscht es. Ausnahme ist die Aufgabenstellung `docs/projekt/RC-Servo-Roboterarm.pdf`
ohne `.md`. Nach jeder Änderung an Style oder Filter erst neu bauen
(`make -B docs/<ordner>/<notiz>.pdf`), dann Fehler suchen.

**Abschnittsnummern sind fest.** Filter, Style und `README.md` verweisen darauf
(z. B. `loesungen.lua` → §12, `querformat.lua` → §10). Neue Themen bekommen die
nächste freie Nummer am Ende.

Jeder Abschnitt folgt demselben Aufbau: **Symptom**, **Ursache**, **Fix** (mit Ort)
und, wo möglich, **Prüfen**.

## Übersicht

| §  | Thema                                   | Erscheinung              | Fix in                                         |
|---:|:----------------------------------------|:-------------------------|:-----------------------------------------------|
| 1  | `\hypersetup` undefiniert               | Abbruch                  | Style                                          |
| 2  | Symbol fehlt in der Schrift             | Warnung                  | Style                                          |
| 3  | Code läuft über den Rand                | stiller Fehler           | Style                                          |
| 4  | `@` in Makronamen                       | Abbruch                  | Style                                          |
| 5  | Mathe-Schrift, Checkboxen               | Erklärung                | Style                                          |
| 6  | Farbpalette                             | Regel                    | Style                                          |
| 7  | Callout schluckt seinen Inhalt          | stiller Fehler           | Markdown                                       |
| 8  | Code-Farben, Token-Fallbacks            | Abbruch ohne Fallback    | Style, `amr-code.theme`, `mdcode.lua`          |
| 9  | `siunitx.sty` fehlt                     | Abbruch                  | TeX Live                                       |
| 10 | SVG-Grafiken                            | Abbruch / falscher Satz  | Makefile, `querformat.lua`, `svgrefs.py`       |
| 11 | Zeichen aus Formeln fallen aus          | Warnung                  | Markdown                                       |
| 12 | `<details>`-Lösungen                    | stiller Fehler           | `loesungen.lua`                                |
| 13 | Code-Ligaturen                          | stiller Fehler           | Style                                          |
| 14 | Seitenumbruch vor Code und Grafik       | Layout                   | `codeblock.lua`, `querformat.lua`, Style       |
| 15 | Logo und QR-Code beim Druck             | Druck                    | Style                                          |
| 16 | Seitenumbruch vor Tabellen              | Layout                   | `tabellenumbruch.lua`, Style                   |
| 17 | `%` oder `#` in einer Web-URL           | Abbruch                  | `linkfussnoten.lua`                            |
| 18 | KI-Zeile im Titelblock                  | Regel                    | `kisymbol.lua`, `callouts.lua`, Style          |
| 19 | Satz-Feinheiten (Titel, Formel, Literatur, Inline-Code, Kasten) | Layout | `feinsatz.lua`, Style                  |

„Stiller Fehler“ heißt: kein Abbruch, keine Warnung, der Fehler zeigt sich nur
im PDF.

## Prüfliste nach Änderungen an Style oder Filter

Eine eigene Testnotiz gibt es in diesem Projekt nicht. Geprüft wird an
`docs/projekt/rc-servo-plaene.md`: Sie enthält Tabellen, Listen, Code, Callout, Wikilinks,
Quellenverzeichnis und sechs SVG-Grafiken als Querformatseiten. Nicht abgedeckt
sind SVG-Grafiken im Text (`{width=70%}`, §10, §14) und `<details>`-Lösungen
(§12); sie kommen in keiner Notiz vor. Nach jeder Änderung erst alle Notizen,
dann die Plan-Notiz prüfen. Im Design-Ordner `logo3` gibt es die Testnotiz
`notizen/testnotiz.md`; sie deckt zusätzlich Grafiken im Text (`{.hoch}`), einen
`::: quer`-Block (§10), Gefahr-Kasten, KI-Zeile (§18) und Literaturverzeichnis
(§19) ab. Dort `N=notizen/testnotiz` setzen.

```bash
make -B > build.log 2>&1
grep -n '^\[WARNING\]' build.log                    # §2, §11: muss leer bleiben
N=docs/projekt/rc-servo-plaene
pdftotext -layout $N.pdf - > text.txt
grep -n 'qty\|textbackslash' text.txt              # §7: muss leer bleiben
grep -n '\^[:<>+&/=-]' text.txt                    # §13: muss leer bleiben
grep -c 'zurück zur Aufgabe' text.txt              # §12: = Zahl der <details>-Blöcke (0)
qpdf --json=2 --json-key=qpdf $N.pdf \
  | python3 latex/linkziele.py                     # §12: Exit 0, kein „fehlt:“
pdffonts $N.pdf                                    # Spalte emb überall „yes“
python3 latex/prewiki.py < $N.md | pandoc - -f markdown -t latex \
  --lua-filter=latex/tabellenumbruch.lua \
  | grep -c 'AmrBrauchtPlatz'                       # §16: = Zahl der Tabellen (8)
```

`grep 'WARN'` ohne `^\[` träfe auch die Rezeptzeile mit der Titelbild-Warnung,
die `make` vor jeder Notiz ausgibt. Danach die Seiten ansehen
(`pdftoppm -r 60 -png docs/projekt/rc-servo-plaene.pdf s`), besonders Seitenumbrüche
(§14, §16), die Querformatseiten (§10) und Seite 1 (§15).

## 1. `Undefined control sequence \hypersetup`

**Symptom:** Abbruch beim ersten PDF:
`! Undefined control sequence. l.… \hypersetup`.

**Ursache:** Seit pandoc 3.10 steht der `-H`-Header in der Präambel **vor**
`\usepackage{hyperref}`. Ein direktes `\hypersetup` trifft auf ein noch nicht
geladenes Paket.

**Fix (Style):** `\hypersetup` nur in `\AtBeginDocument{…}`. Dort überschreiben
die AMR-Farben auch pandocs Vorgabe; `pdfstartview=Fit` steht ebenfalls dort.

Gegenstück: `pdfpagemode=UseNone` (Lesezeichen-Leiste zu) steht als
`\PassOptionsToPackage{…}{hyperref}` ganz oben. Im `\AtBeginDocument` würde das
danach geladene Paket `bookmark` es wieder auf `UseOutlines` setzen. Die beiden
Stellen nicht zusammenlegen.

## 2. `Missing character: There is no ✓ (U+2713)`

**Symptom:** Warnung ohne Abbruch:
`[WARNING] Missing character: There is no … in font …`. Im PDF fehlt das Zeichen.

**Ursache:** Pagella und DejaVu Serif enthalten viele Symbole nicht.

**Fix (Style):** Je Zeichen eine Zeile im Glyphen-Fallback-Block, Codepoint
hexadezimal:

```latex
\newunicodechar{✓}{{\dvsansfb\symbol{"2713}}}
```

Für Indizes und griechische Buchstaben in Formeln gilt §11.

## 3. Code läuft über den rechten Rand

**Symptom:** Lange Zeilen in Codeblöcken mit Sprachangabe (```` ```bash ```` u. ä.)
sind rechts abgeschnitten.

**Ursache:** Blöcke mit Sprache setzt pandoc in die Umgebung `Highlighting`
(fancyvrb), und fancyvrb bricht nicht um.

**Fix (Style):** `fvextra` und eine eigene `\DefineVerbatimEnvironment{Highlighting}`
mit `breaklines, breakanywhere` und `↪` als Fortsetzungsmarke. Der `-H`-Header
steht hinter pandocs Definition, deshalb gewinnt diese Fassung. Blöcke ohne
Sprache laufen über `verbatim` + `mdframed` und sind davon nicht betroffen.

## 4. `Missing \begin{document}` durch `@` in Makronamen

**Symptom:** Jedes PDF bricht ab mit `! LaTeX Error: Missing \begin{document}`,
oft mit dem Folgefehler `Illegal pream-token`.

**Ursache:** Der Style landet in der Präambel des Dokuments, nicht in einer
`.sty`-Datei. Dort ist `@` kein Buchstabe; `\amr@x` zerfällt in `\amr` und Text.

**Regel (Style):** Eigene Makros ohne `@` benennen (`\amrOldLongtable`, `\amrZelle`,
`\AmrBrauchtPlatz`). Kernel-Interna wie `\insert@column`, `\@title` oder
`\verbatim@font` nur innerhalb von `\makeatletter … \makeatother`.

`\rowcolors` funktioniert, obwohl pandoc `xcolor` ohne die Option `table` lädt,
weil der Style danach `colortbl` lädt. `\usepackage[table]{xcolor}` im Style
gäbe einen Options-Clash. Kopfbalken, Streifen und Randbreite der `longtable`
sind im Style kommentiert; vor Änderungen dort lesen.

## 5. Mathe-Schrift und Task-List-Checkboxen

**Mathe (Style):** `unicode-math` mit `texgyrepagella-math.otf` aus `latex/fonts/`.
Das Paket kommt nach pandocs `amsmath`/`amssymb`; Meldungen „redefined“ im Log
sind harmlos.

**Checkboxen (Style):** pandoc setzt `- [ ]` und `- [x]` als `\square` und
`\boxtimes`. Der Style ersetzt beide durch DejaVu-Glyphen: ☐ für offen, für
erledigt nur ein ✓ in `amrgreen` `#0B8A3E` (erledigt = positiv, seit 07.12.2026; vorher Rot), ohne Kästchen. Ein unsichtbares Kästchen
(`\phantom`, per `\ooalign` unterlegt) hält die Breite, der Text beider
Zustände steht in einer Flucht. Drei Teile sind nötig:

- `\AtBeginDocument`: Erst nach `unicode-math`/`amssymb` sind die Symbole definiert.
- `\ifdefined`: Dokumente ohne Checkboxen bleiben unberührt.
- `\mbox`: holt die Glyphen aus dem Mathemodus in den Text (`\dvsansfb`).

## 6. Farbpalette

**Regel (Style):** Alle Farben stammen aus `AMR-Dashboard-Farbdesign.tex`, für
hellen Grund abgedunkelt. Die gedämpften Akzente sind Absicht und nicht zu
„korrigieren“. Neue Farben nur aus dieser Palette ableiten.

Seit 07.12.2026 gibt es nur noch ein Rot: `amrred` = `#C1121F`, das
Flächenrot der Palette (Logo-Rot). Es färbt nur Tag-Chips und Gefahr-Kästen.
`amrwarm` bleibt als Alias (`\colorlet{amrwarm}{amrred}`), damit ältere
Verweise weiter bauen; nicht wieder zu einer eigenen Farbe machen. Das frühere
`amrred` `#C21E3C` und `amrcheckred` `#FF3B5C` entfallen. Das Linienrot
`#EE4451` der Palette ist für dunklen Grund und kommt in den Notizen nicht vor.

Abgeleitet für das Code-Panel `#F2F6FA` (§8): `amrcodegreen` `#0A813A` und
`amrcodeorange` `#B1560E`. `amrgreen` und `amrorange` erreichen dort nur 4,1:1
und 3,95:1, die Ableger 4,6:1 (WCAG 2, eigene Rechnung).

Werte und Herkunft stehen bei den `\definecolor`-Zeilen im Style.

## 7. Callout schluckt seinen Inhalt: rohes `\qty{…}` im PDF

**Symptom:** Build ohne Fehler und Warnung. Im Kasten klebt der ganze Text fett
in der Titelzeile, dazu Rohcode wie `\{}qty{12}{\{}volt}`.

**Ursache:** `callouts.lua` nimmt den ersten Absatz des Blockzitats als Titel und
gibt ihn als escapten Rohtext aus. Fehlt nach `> [!typ] Titel` die Leerzeile `>`,
ist der ganze Kasten ein Absatz und landet im Titel.

**Regel (Markdown, nicht im Filter):**

- Nach der Titelzeile folgt eine Zeile `>`.
- Im Titel weder Mathe noch `\qty` noch Wikilinks.
- Im Kasten echte Listen (`> 1.`, `> -`), sonst laufen Zeilen zu einem Absatz
  zusammen.

Siehe Root-`README.md`, Punkt „Callouts“.

**Prüfen:**

```bash
awk '/^> \[!/{t=NR; titel=$0; getline; if ($0 != ">") print FILENAME":"t": "titel}' docs/*/*.md
pdftotext -layout docs/<ordner>/<notiz>.pdf - | grep "qty\|textbackslash"   # muss leer bleiben
```

## 8. Code-Farben und Token-Fallbacks

**Regel (Style, `amr-code.theme`):** Kein Rot im Code. Das Makefile übergibt
`--syntax-highlighting=latex/amr-code.theme` (pandoc ≥ 3.8, ersetzt
`--highlight-style`). Das Theme nimmt nur Palettenfarben: Kommentare `amrmut`
`#5C6E82` kursiv, Schlüsselwörter und Präprozessor `amrcyan` `#007A99` fett,
Zeichenketten `amrcodegreen` `#0A813A`, Zahlen und Konstanten `amrcodeorange`
`#B1560E`, alles andere `amrtxt`. Der Code steht in einem Panel
(`amrcode`-Stil von tcolorbox: `amrpanel`, Rahmen `amrline`, umbrechbar). Die
Trennlinie unter dem Titel ist `amrcyan`.

**Symptom ohne Fallback:** Abbruch bei Dokumenten ohne Code oder nur mit
```` ```markdown ````-Blöcken (`\CommentTok` bzw. `Shaded` undefiniert).

**Ursache:** pandoc definiert `\CommentTok`, `\NormalTok` u. a. und die Umgebung
`Shaded` nur, wenn das Dokument eigenes Highlighting enthält.

**Fix (Style, nicht entfernen):** In `\AtBeginDocument` steht je ein
`\providecommand`-Fallback (`CommentTok`, `DocumentationTok`, `CommentVarTok`
in `amrmut` kursiv, `NormalTok`) und eine leere `Shaded`-Umgebung, falls keine
existiert; danach wird `Shaded` auf das Panel umdefiniert.

**`mdcode.lua`:** skylighting kennt in Markdown keine Kommentare. Der Filter setzt
```` ```markdown ````- und ```` ```md ````-Blöcke selbst: Zeilen mit `#` als
`\CommentTok`, den Rest als `\NormalTok`.

## 9. `File 'siunitx.sty' not found`

**Symptom:** Abbruch in der Präambel mit
`! LaTeX Error: File 'siunitx.sty' not found.` (minimales TeX Live, z. B. in
einer Linux-Sandbox). Dasselbe gilt für `pdflscape.sty` (§10).

**Fix (TeX Live):**

- Debian/Ubuntu: `sudo apt-get install texlive-science` (siunitx liegt nicht in
  `texlive-latex-extra`).
- Ohne Root: `tlmgr init-usertree`, dann
  `tlmgr --usermode install siunitx pdflscape`. Bei älterem TeX Live mit
  `--repository` auf das historische Repository desselben Jahrgangs
  (`tlmgr --version`).

**Prüfen:** `kpsewhich siunitx.sty pdflscape.sty` liefert zwei Pfade.

**Binärpräfixe (Style):** siunitx kennt KiB, MiB und GiB nicht. Der Style
erklärt `\kibibyte`, `\mebibyte` und `\gibibyte` (`\DeclareSIUnit`); in der
Notiz `\unit{\mebibyte}` bzw. `\qty{8,0}{\mebibyte}`. `\kilo\byte` bleibt
für dezimale Kilobyte.

## 10. SVG-Grafiken (`images/`, `rsvg-convert`, `querformat.lua`)

**Einbinden (Markdown):** Als eigener Absatz mit Klammer-Syntax; der Alt-Text wird
zur Bildunterschrift. Die Attribute wählen die Art, dieselbe Angabe wirkt in
Obsidian:

```markdown
![Blatt 1, Übersichtsschaltplan …](images/plaene/rc-servo-uebersichtsplan.svg){width=100%}
![Bildunterschrift …](images/datei.svg){width=70%}
```

| Angabe in der Notiz                                       | Ergebnis im PDF                                                                 |
|:----------------------------------------------------------|:--------------------------------------------------------------------------------|
| ohne `width`, `{width=100%}`, `{.quer}`                   | eigene Querformatseite, Breite `\linewidth`, Höhe höchstens `0.8\textheight`    |
| `{width=70%}` (unter 100 %), `{width=8cm}`, `{.hoch}`     | im Hochformat an Ort und Stelle, Höhe höchstens `0.7\textheight`                |
| Block in `::: quer` … `:::` (Tabelle, Code)               | eigene Querformatseite mit den Überschriften direkt davor                       |
| Block in `::: {.quer .eng}` … `:::`                       | wie `::: quer`, dazu `\tabcolsep` 3pt für Tabellen mit sehr vielen Spalten     |

Querformat nur für Inhalt, der im Hochformat nicht passt (Entscheidung
07.12.2026): breite Schaltpläne, Tabellen mit vielen Spalten. Eine Grafik, die
im Hochformat lesbar bleibt, bekommt `{.hoch}` oder eine Breite. Die Kopfzeile
der Querformatseite zeigt den laufenden Abschnitt (pdflscape verliert sonst
die Marke; der Style setzt sie in `\LS@rot` neu).

Absolute Breiten gehen in `cm`, `mm`, `in` und `pt`; `{.hoch}` ohne `width` heißt
volle Breite.

**SVG skalierbar anlegen:**

- Wurzelelement nur mit `viewBox` und `preserveAspectRatio="xMidYMid meet"`,
  ohne feste `width`/`height`. Dann füllt die Grafik in Obsidian die angegebene
  Breite. `rsvg-convert` nimmt die viewBox als Größe, eine Einheit gilt als
  $1\,\mathrm{px} = 0{,}75\,\mathrm{pt}$.
- Schriftgrößen in viewBox-Einheiten wählen. Bei relativer Breite $w$, Satzbreite
  $b_\mathrm{Satz} = 210\,\mathrm{mm} - 2 \cdot 30\,\mathrm{mm} = 150\,\mathrm{mm}$
  und viewBox-Breite $b_\mathrm{vB}$ wird aus der SVG-Schriftgröße $s_\mathrm{SVG}$
  im PDF

$$
s_\mathrm{PDF} = s_\mathrm{SVG} \cdot \frac{w \cdot b_\mathrm{Satz}}{b_\mathrm{vB}}
= 22 \cdot \frac{0{,}7 \cdot 150\,\mathrm{mm}}{800} \approx 2{,}9\,\mathrm{mm} \approx 8\,\mathrm{pt}.
$$

- Text mit Leerzeichen am Anfang eines `<tspan>` braucht `xml:space="preserve"`,
  sonst fasst rsvg sie weg (`$python3` statt `$ python3`).
- Schriften: `font-family="TeX Gyre Pagella"` für Beschriftungen,
  `"JetBrains Mono"` für Namen und Code. Das Makefile ruft `rsvg-convert` mit
  `FONTCONFIG_FILE=latex/fonts.conf` und `PANGOCAIRO_BACKEND=fc` auf; so kommen
  die Schriften aus `latex/fonts/`. Ohne `PANGOCAIRO_BACKEND=fc` nimmt pango auf
  macOS CoreText, ignoriert fontconfig und setzt Menlo oder Helvetica.
- Ligaturen in SVG: librsvg ignoriert `font-feature-settings` und
  `font-variant-ligatures`. JetBrains Mono macht aus `++` sonst eine Ligatur;
  das zweite Zeichen in ein eigenes `<tspan dx="0">` setzen
  (`g+<tspan dx="0">+</tspan>`).
- Farben nur aus der Palette, kein Rot außer `#C1121F`.

**Ablauf:**

1. **Makefile**, Regel `images/%.pdf: images/%.svg`: `rsvg-convert -f pdf` legt
   neben jede SVG ein Vektor-PDF. `make` baut die PDFs aller `images/*.svg` und `images/*/*.svg` mit
   (`all: $(SVGPDF) $(PDF)`), `make clean` löscht sie. Die PDFs in `images/` sind
   Build-Artefakte. Die Regel steht vor `%.pdf: %.md`, weil GNU Make 3.81 die
   erste passende Musterregel nimmt.
2. **`querformat.lua`**: Jede Abbildung mit genau einem `.svg`-Bild wird zu
   `\includegraphics{….pdf}` mit `\captionof{figure}{…}`. Kein Float: Die Grafik
   steht an ihrer Stelle im Text. Die Endung wird nur getauscht, das PDF muss
   also schon existieren.
   - *Querformat:* `\begin{landscape}` (pdflscape), davor und danach ein
     Seitenwechsel. Überschriften direkt vor der Grafik wandern mit auf die
     Querformatseite (Höhe dann höchstens `0.7\textheight`). Sonst stünde die
     Überschrift allein unten auf der Seite davor.
   - *Im Text:* Bild und Unterschrift in einer `minipage`. Das Bild wird vorab in
     `\AmrBildBox` gemessen; `\AmrBrauchtPlatz` vor Überschrift und
     Einleitungsabsatz hält beides mit der Grafik zusammen (§14).
3. **`svgrefs.py`** liest die Notiz und listet die eingebundenen SVGs. Das
   Makefile trägt deren PDFs (`svgpdfs`) als Voraussetzungen der Notiz ein. Eine
   geänderte Grafik baut so Grafik-PDF und Notiz-PDF neu, und
   `make docs/<ordner>/<notiz>.pdf` baut fehlende Grafik-PDFs vorher mit.
   - Den Pfad der Notiz leitet die Regel aus dem Ziel ab (`$$(basename $$@).md`),
     nicht aus `$$*`. Bei `docs/projekt/x.pdf` enthält `$$*` in der zweiten Expansion nur
     `x`. Symptom: `make -n docs/projekt/x.pdf` meldet `sed: x.md: No such file`, die
     Grafik-PDFs fehlen in den Voraussetzungen, und `querformat.lua` bindet ein
     nicht vorhandenes PDF ein.
   - `$$(@:.pdf=.md)` geht nicht: Den Doppelpunkt liest Make als Regeltrenner
     (`multiple target patterns`).

**Voraussetzung:** `rsvg-convert` im `PATH` (macOS: `brew install librsvg`,
Debian: `apt-get install librsvg2-bin`) und `pdflscape` im TeX Live. Fehlt
`rsvg-convert`, bricht `make` bei `images/….pdf` ab.

**Fehlerbild „keine Bildunterschrift, falsche Größe“:** Das Bild steht nicht
allein im Absatz oder hat keinen Alt-Text. Dann entsteht keine Figure, pandoc
setzt `\includesvg` und wandelt die SVG selbst um.

**Warnung:** Nie `![[images/bild.svg]]` schreiben. `prewiki.py` macht aus jedem
`[[…]]` ein `\wikiref{…}`, das `!` bleibt als Text stehen, und `svgrefs.py` findet
die Grafik nicht.

**Warum `svgrefs.py`:** Ein `$(shell grep -o -E '!\[…\]\(…\.svg\)' …)` im Makefile
scheitert, weil Make die Klammern der Regex mitzählt. Symptom:
`unexpected EOF while looking for matching ''`, danach
`Nothing to be done for 'all'`.

## 11. Zeichen aus Formeln fallen aus

**Symptom:** `[WARNING] Missing character: There is no ₃ (U+2083)` oder dieselbe
Meldung für U+1D6FA (mathematisches Omega) in `texgyrepagella-regular`. In der
Ausgabe von `pdftotext` steht an der Stelle ein Ersatzkasten (U+25AF).

**11a Tiefgestellte Ziffern** (`C₃H₂F₄` als Unicode):

- **Ursache:** Pagella hat keine tiefgestellten Ziffern. Nur `₁`, `₂` und `ₙ`
  biegt der Style per `\newunicodechar` auf `\textsubscript` um.
- **Fix (Markdown):** `$\mathrm{C_3H_2F_4}$` schreiben, das ergibt
  $\mathrm{C_3H_2F_4}$. Nur wo kein Mathemodus geht (Überschrift), eine weitere
  `\newunicodechar`-Zeile wie in §2.

**11b Griechisch in `\mathrm{}`** (`\mathrm{k\Omega}`):

- **Ursache:** `\mathrm` schaltet auf die Textschrift, dort fehlt der Codepoint.
  §2 hilft hier nicht, weil das Zeichen erst beim Satz entsteht.
- **Fix (Markdown):** `\mathrm{k}\Omega` schreiben, das ergibt
  $4{,}7\,\mathrm{k}\Omega$.

**Prüfen:** `make` baut nur Geändertes, die Warnung erscheint also nur einmal.
Voll bauen und die Warnungen der Notiz zuordnen:

```bash
make -B > build.log 2>&1
awk '/-o "[^"]*\.pdf"/ { match($0, /-o "[^"]*\.pdf"/); f=substr($0, RSTART+4, RLENGTH-5) }
     /Missing character/ { print f" | "$0 }' build.log | sort -u
```

## 12. `<details>`-Lösungen im PDF

**Symptom:** Ohne Filter stünde die Lösung offen im PDF, nur mit einer nackten
Zeile „Lösung“ darüber. Kein Fehler, keine Warnung.

**Ursache:** pandoc liest `<details>` und `<summary>` als HTML-Rohblöcke. Die
fallen im LaTeX weg, der Inhalt dazwischen wird gesetzt. PDF-Ebenen (`ocgx2`)
hängen vom Betrachter ab und lassen ein Loch im Umbruch, deshalb gibt es kein
Aufklappen.

**Fix (`loesungen.lua`):** Jeder `<details>`-Block wandert in einen Anhang
„Lösungen“. An der Aufgabe bleibt ein Sprungknopf, im Anhang steht ein
Rücksprunglink. In Obsidian bleibt der Block aufklappbar. Nicht offensichtlich:

- `<summary>` kommt je nach pandoc-Version als RawInline im Absatz, als eigener
  RawBlock oder zusammen mit `<details>` in einem RawBlock. Der Filter erkennt
  alle drei Formen; fehlt eine, steht „Lösung“ als nackter Absatz im Anhang.
- Eigene ASCII-Anker `aufgabe-marke-N`, weil pandocs Identifier Umlaute enthalten.
- Hinsprung über `\hyperref[loesung-N]`, nicht `\hyperlink`: pandoc 3 schreibt an
  Überschriften nur `\label{id}`, kein `\hypertarget`. Ein `\hyperlink` sähe aus
  wie ein Link und spränge nirgendwohin.
- Ohne `<details>` gibt der Filter `nil` zurück, es entsteht kein leerer Anhang.
- Das Kurzlabel des Knopfs kommt aus der letzten Überschrift `Aufgabe <Kennung>`,
  sonst aus einer laufenden Nummer.

**Prüfen:**

```bash
pdftotext -layout <notiz>.pdf - | grep -c "zurück zur Aufgabe"   # = Zahl der <details>
qpdf --json=2 --json-key=qpdf <notiz>.pdf | python3 latex/linkziele.py
```

Die erste Zeile zählt nur die Rücksprünge. Ob die Knöpfe auch springen, zeigt
`linkziele.py`: Es gleicht jedes interne Linkziel mit den benannten Zielen des
PDF ab, meldet fehlende mit `fehlt: …` und endet dann mit Exit-Code 1.

## 13. Code-Ligaturen in JetBrains Mono

**Symptom:** Kein Fehler, keine Warnung. Im PDF steht `->` als Pfeil, `==` als
langes Gleichheitszeichen und `<<` als `≪`. Kopiert oder per `pdftotext` gelesen
wird daraus `^>`, `std^:cout ^<` oder `g^+`.

**Ursache:** JetBrains Mono setzt Code-Ligaturen über das OpenType-Feature
`calt`. `\defaultfontfeatures{}` schaltet nur die TeX-Ligaturen ab.

**Fix (Style):** `RawFeature=-calt` in `\setmonofont`. Dazu `HyphenChar=None`:
Code wird nie mit Trennstrich getrennt; Umbruchstellen im Inline-Code setzt
`feinsatz.lua` (§19). In SVG-Grafiken hilft `calt` nicht, siehe §10.

**Prüfen:** `pdftotext -layout <notiz>.pdf - | grep '\^[:<>+&/=-]'` muss leer
bleiben.

## 14. Seitenumbruch vor Code und Grafik (`codeblock.lua`, `\AmrBrauchtPlatz`)

**Symptom:** Eine Überschrift oder ein Einleitungssatz („Aufruf im Terminal:“)
steht allein unten auf der Seite, der Codeblock oder die Grafik erst auf der
nächsten. Kurze Codeblöcke reißen über zwei Seiten.

**Ursache:** LaTeX darf zwischen Absatz und Codeblock umbrechen und trennt
`Highlighting` an jeder Zeile. Eine Grafik in einer `minipage` wandert als Ganzes
weiter und lässt Überschrift und Einleitung zurück.

**Fix (Style):** `\AmrBrauchtPlatz{<Länge>}` ist ein Nachbau von `needspace` ohne
zusätzliches Paket und ohne `@` (§4). Mit $g$ = `\pagegoal` (nutzbare Höhe der
Seite) und $t$ = `\pagetotal` (schon belegt) beginnt eine neue Seite, wenn

$$
\text{Länge} > g - t .
$$

`\penalty-100` vorab stößt den Seitenumbruch an, damit $t$ aktuell ist; `\vfil`
verhindert gestreckte Absätze auf der verlassenen Seite.

**Fix (`codeblock.lua`):** Der Filter setzt `\AmrBrauchtPlatz` vor jeden
Codeblock der obersten Ebene. Direkt davor stehende Überschriften und ein Absatz,
der auf „:“ endet, gehen mit. Bei Zeilenlängen $\ell_i$ (Zeichen) schätzt der
Filter die Codezeilen auf

$$
n = \sum_i \max\!\left(1,\ \left\lceil \frac{\ell_i}{70} \right\rceil\right)
$$

und verlangt

$$
b = k \cdot \texttt{\textbackslash AmrCodeZeile}
\; + \; (1{,}5 + 3\,h + e) \cdot \texttt{\textbackslash baselineskip},
\qquad
k = \begin{cases} n & \text{für } n \le 20 \\ 6 & \text{für } n > 20 \end{cases},
\qquad
e = \left\lceil \frac{z}{95} \right\rceil + 0{,}5 .
$$

`\AmrCodeZeile` ist der Zeilenabstand des Codes (`\footnotesize`), im Style
einmal gemessen. Bis 07.12.2026 zählte der Filter Codezeilen in
`\baselineskip` des Fließtexts und verlangte etwa 20 % zu viel; ein Block, der
noch passte, sprang auf die nächste Seite und ließ unten ein Drittel leer.

Dabei ist $h$ die Zahl der mitgenommenen Überschriften und $z$ die Zeichenzahl
des Einleitungsabsatzes ($e = 0$ ohne Einleitung). Blöcke bis 20 Zeilen bleiben
also ganz; längere dürfen umbrechen, nur Überschrift, Einleitung und die ersten
6 Zeilen bleiben zusammen. Der Fließtext-Zeilenabstand ist größer als eine
Codezeile; deshalb die eigene Einheit `\AmrCodeZeile`.

`codeblock.lua` läuft vor `mdcode.lua`, weil dieses ```` ```markdown ````-Blöcke in
RawBlocks umwandelt.

**Grafiken im Text (`querformat.lua`, §10):** Gleiches Prinzip, aber mit der
gemessenen Höhe statt einer Schätzung:
`\AmrBrauchtPlatz{\dimexpr\ht\AmrBildBox + (3 + 3h + e)\baselineskip}`.

**Zitate und Callouts (`feinsatz.lua`, §19):** Ein Absatz auf „:“ direkt vor
einem Zitat oder Callout bleibt mit dessen Anfang zusammen, samt Überschriften
davor: `\AmrBrauchtPlatz{(4{,}5 + e + 3h)\baselineskip}`.

**Grenze:** Die Filter wirken nur auf der obersten Blockebene. In Callouts
(tcolorbox) und Listen gibt es keinen Zusammenhalt.

**Preis:** Auf der verlassenen Seite bleibt unten mehr Weißraum.

## 15. Logo und QR-Code beim Druck

**Symptom:** In tatsächlicher Größe (100 %, ohne „An Seite anpassen“) gedruckt,
fehlt am Logokreis oben und links ein Streifen, und der QR-Code ist nicht mehr
lesbar.

**Ursache:** Drucker lassen am Papierrand 3 bis 5 mm unbedruckt, Tintenstrahler
unten oft mehr. Mit $1\,\mathrm{pt} = \tfrac{25{,}4}{72}\,\mathrm{mm} \approx
0{,}353\,\mathrm{mm}$ lag der frühere Abstand von $8\,\mathrm{pt} \approx
2{,}8\,\mathrm{mm}$ außerhalb des Druckbereichs; die QR-Module begannen schon
bei $4{,}6\,\mathrm{mm}$.

**Fix (Style):** Die QR-Module beginnen $7{,}7\,\mathrm{mm}$ vom rechten und
unteren Papierrand. Nicht wieder näher an den Rand rücken. Der Satzspiegel
beginnt bei $30\,\mathrm{mm}$ (`geometry:margin=3cm`), Seite 1 hat keine
Fußzeile; das QR-Bild endet bei $6{,}1 + 13{,}2 \approx 19\,\mathrm{mm}$ und
berührt den Text nicht.

**QR-Code (seit 07.12.2026 Vektor):** `latex/qr-github-unger-robotics.svg`
und `.pdf` erzeugt `skripte/qr_github.py` (segno, PDF über `rsvg-convert`, weil
xdvipdfmx segnos PDF ablehnt). Die URL steht in Großbuchstaben
(`HTTPS://GITHUB.COM/UNGER-ROBOTICS`): Im alphanumerischen Modus reicht
Version 2 mit 25 × 25 Modulen statt Version 3 mit 29, Fehlerkorrektur M. Die
Ruhezone von 4 Modulen steckt im Bild, also 33 Module Bildbreite. Der Style
rechnet

$$
m = \texttt{\textbackslash AmrQRModul} = 0{,}40\,\mathrm{mm},\qquad
\texttt{\textbackslash AmrQRBreite} = 33\,m = 13{,}2\,\mathrm{mm},\qquad
\texttt{\textbackslash AmrBrandRand} = 7{,}7\,\mathrm{mm} - 4\,m = 6{,}1\,\mathrm{mm}.
$$

Der Code selbst ist $25\,m = 10{,}0\,\mathrm{mm}$ breit wie zuvor, die Module
aber $0{,}40$ statt $0{,}34\,\mathrm{mm}$ groß. GitHub leitet die
Großschreibung auf das Profil weiter; der Link im PDF (`\AmrBrandURL`) bleibt
klein geschrieben. Schwarz lassen: Ein grauer Code wird auf Laserdruckern
gerastert und scannt schlechter. Scannt ein Ausdruck nicht, `\AmrQRModul` auf
$0{,}5\,\mathrm{mm}$ setzen. Geprüft mit OpenCV bei 300 und 200 dpi, kein
Druckversuch.

**Logo:** Es steht nicht mehr in der Ecke, sondern hängt links vor der ersten
Titelzeile (`\AmrTitelLogo` im Titel-Block), `\AmrLogoBreite`
$= 30\,\mathrm{pt} \approx 10{,}6\,\mathrm{mm}$ (vorher 56, dann 42 pt),
`\AmrLogoAbstand` $= 9\,\mathrm{pt}$ zum Titel. Seine linke Kante liegt
$16\,\mathrm{mm}$ vom Papierrand, der Druckbereich ist kein Thema mehr. In
dieser Größe ist es ein Signet wie das KI-Symbol vor seiner Zeile. Seit Logo
v04 zeigt es Piktogramme statt Text; alle vier bleiben in dieser Größe
unterscheidbar. Seit 07.12.2026 steht hier die Kleinform
`latex/logo-jan-rund-klein.pdf` (Vektor, ohne Code-Streifen); Seite 1 enthält
kein Rasterbild mehr. Größer: `\AmrLogoBreite` auf $42\,\mathrm{pt}$ setzen.

**Prüfen:** Seite 1 in tatsächlicher Größe drucken, den QR-Code mit dem Handy
scannen. Dazu Seite 1 mit 300 dpi rendern (A4 = 2481 × 3508 px) und einen
5-mm-Rahmen einzeichnen, $5\,\mathrm{mm} \cdot \tfrac{300}{25{,}4\,\mathrm{mm}}
\approx 59\,\mathrm{px}$. Logo und QR-Code müssen ganz innerhalb liegen:

```bash
pdftoppm -r 300 -f 1 -l 1 -png <notiz>.pdf s1
magick s1-1.png -fill none -stroke red -strokewidth 3 \
  -draw "rectangle 59,59 2422,3449" s1-rand.png
```

## 16. Seitenumbruch vor Tabellen (`tabellenumbruch.lua`)

**Symptom:** Eine Überschrift oder ein Einleitungssatz („Zahlenwerte stehen
rechtsbündig:“) steht allein unten auf der Seite, die Tabelle beginnt erst auf
der nächsten. Kurze Tabellen reißen über zwei Seiten.

**Ursache:** `longtable` beginnt mit `\penalty0`. Direkt vor der Tabelle darf
LaTeX also umbrechen, auch nach einer Überschrift. Passen Kopfzeile und erste
Reihe nicht mehr auf die Seite, wandert die Tabelle weiter und lässt Überschrift
und Einleitung zurück.

**Fix (`tabellenumbruch.lua`):** Der Filter setzt `\AmrBrauchtPlatz` (§14) vor
jede Tabelle der obersten Ebene. Direkt davor stehende Überschriften und ein
Absatz, der auf „:“ endet, gehen mit. Die Höhe schätzt er aus Zeichenzahl und
Spaltenbreite. Eine Zelle mit $z$ Zeichen in einer Spalte der relativen Breite
$w$ braucht

$$
n = \left\lceil \frac{z}{\lfloor 0{,}8 \cdot (100\,w - 3) \rfloor} \right\rceil
$$

Textzeilen. Der Faktor $0{,}8$ steht für den Flattersatz, der die Spalte nicht
ganz füllt. Eine Reihe zählt mit ihrer längsten Zelle, in Einheiten von
`\baselineskip` also

$$
r = 0{,}9 \cdot \max n + 0{,}5 .
$$

Mit der Kopfzeile $r_\mathrm{Kopf}$, den Rumpfreihen $r_1 \ldots r_m$ und
$c = 1{,}5$ für eine Beschriftung (sonst $c = 0$) verlangt der Filter

$$
b = 1 + r_\mathrm{Kopf} + 0{,}6 + c + \sum_{i=1}^{k} r_i + 3\,h + e ,
\qquad
k = \begin{cases} m & \text{für die ganze Tabelle bis } 15 \\ 2 & \text{sonst} \end{cases}
$$

und höchstens $b = 30$. Dabei sind $h$ und $e$ Überschriften und Einleitung wie
in §14. Tabellen bis 15 Zeilenabstände bleiben also ganz; längere dürfen
umbrechen, nur Überschrift, Einleitung, Beschriftung, Kopfzeile und die ersten
zwei Reihen bleiben zusammen. Spalten ohne Breitenangabe gelten als einzeilig.

Der Filter läuft nach `codeblock.lua`. Dessen `\AmrBrauchtPlatz`-Blöcke beenden
die Rückwärtssuche, eine Überschrift gehört also nie zu zwei Blöcken.

**Grenze:** Der Filter wirkt nur auf der obersten Blockebene. Lange Tabellen
brechen weiter an jeder Reihe um, auch vor der letzten; eine einzelne Reihe mit
wiederholtem Kopf auf der Folgeseite bleibt möglich. Die Schätzung liegt eher
zu hoch: An der Kfz-Tabelle der Normen-Notiz ergab sie $23{,}6$ Zeilenabstände,
gesetzt waren es rund $19$.

**Preis:** Auf der verlassenen Seite bleibt unten mehr Weißraum.

**Prüfen:**

```bash
python3 latex/prewiki.py < <notiz>.md | pandoc - -f markdown -t latex \
  --lua-filter=latex/tabellenumbruch.lua | grep -c 'AmrBrauchtPlatz'
```

Die Zahl ist die der Tabellen auf der obersten Ebene. Danach die Seiten ansehen
(`pdftoppm -r 60 -png <notiz>.pdf s`).

## 17. `%` oder `#` in einer Web-URL (`linkfussnoten.lua`)

**Symptom:** Abbruch mit `! File ended while scanning use of \@footnotetext.`
(URL mit `%`, etwa `%C3%BC` oder `%2B`) oder
`! Illegal parameter number in definition of \Hy@tempa.` (URL mit `#page=62`).

**Ursache:** `linkfussnoten.lua` setzt jede Web-URL als `\url{…}` in eine
Fußnote. Als Argument von `\footnote` liest TeX den Text vorab: `%` beginnt einen
Kommentar und schluckt den Rest der Zeile, `#` gilt als Parameterzeichen.

**Fix (`linkfussnoten.lua`):** Der Filter schreibt `%` als `\%` und `#` als `\#`
in das `\url`-Argument. `url`/hyperref geben beide unverändert in den Link
weiter. In der Notiz bleibt die URL so, wie der Browser sie anzeigt.

**Prüfen:**

```bash
qpdf --json=2 --json-key=qpdf <notiz>.pdf | grep -o '"/URI": "[^"]*%[^"]*"'
```

Die Links enthalten `%C3%BC` usw. wie in der Notiz.

## 18. KI-Zeile im Titelblock (`kisymbol.lua`, `\kisymbol`)

**Regel:** Die Kopfzeile steht in der Notiz einmal direkt unter der H1:

```markdown
**KI:** Claude Opus 5.5, von Jan Unger gepromptet und korrigiert · **Version:** 2026-11-27
```

Genannt wird nur das zuletzt beteiligte Modell (seit 07.12.2026, vorher mit
„überarbeitet von <Modell>“). Der Zusatz „von Jan Unger gepromptet und
korrigiert“ steht nur, wenn er zutrifft; ohne ihn lautet die Zeile
`**KI:** Claude Opus 5.5 · **Version:** 2026-11-27`. Die Version ersetzt das
Datum: Ohne `datum:`/`erstellt:` im YAML-Kopf ist `\@date` nur die KI-Zeile,
und der Titelblock hat keine eigene Datumszeile.

**Umsetzung (seit 07.12.2026):** Die Zeile steht im PDF nicht mehr im Text,
sondern im Titelblock unter dem Datum. `kisymbol.lua` nimmt den Absatz heraus,
teilt ihn am „·“ und setzt `\AmrKISetzen{Text}{Version}` vor das Datum
(`meta.date`; `-V header-includes` im Makefile würde Metadaten-Includes
überschreiben). Der Style (`\AmrKIBlock`) setzt die Zeile `\small` in `amrmut`
mit dem Symbol `\kisymbol` davor. Passt alles in eine Zeile, steht
„Text · Version“; sonst hängt der Text unter dem Symbol ein, und „Version: …“
bekommt eine eigene Zeile ohne Trennpunkt.

`kisymbol.lua` steht nicht im Makefile; `callouts.lua` lädt es in seinen letzten
Zeilen mit. Das Makefile führt die Datei aber unter den Abhängigkeiten. Die
frühere Schreibweise `**KI-Nutzung:**` wird genauso behandelt. In Obsidian
bleibt „KI:“ als Text stehen. Die Zeile wird nur erkannt, wenn `**KI:**` das
erste Element des Absatzes ist und der Doppelpunkt innerhalb der Sternchen
steht. Größe des Symbols: im Style bei `\kisymbol`.

**Prüfen:**

```bash
pdftotext -layout <notiz>.pdf - | grep -n 'KI-Nutzung\|KI:'   # muss leer bleiben
pdftotext -layout <notiz>.pdf - | grep -n '^ *KI '             # die Kopfzeile
```

## 19. Satz-Feinheiten (`feinsatz.lua`)

`feinsatz.lua` läuft als letzter Filter, nach `querformat.lua`, und regelt, was
kein anderer Filter abdeckt:

1. **Titel doppelt:** Ist die erste Überschrift eine H1 mit dem Text des
   Titels, entfällt sie; der Titelblock zeigt ihn schon. Die Überschriften
   darunter rücken bis zur nächsten H1 eine Ebene auf, damit `\section` die
   oberste Ebene ist und die Kopfzeile rechts füllt. Eine spätere H1 wie
   `# Quellen` bleibt samt Unterpunkten, wie sie ist. Ohne das Aufrücken
   stünde bei `# Titel` / `## Abschnitte` / `# Quellen` in der Kopfzeile bis
   zu den Quellen nur „Inhaltsverzeichnis“. Der Titel im YAML-Kopf und die H1
   müssen dafür wörtlich gleich sein. Ein gerades `"` am Ende eines Titels
   schneidet das `sed` im Makefile ab: typografische Anführungszeichen „…“
   verwenden.
2. **Zitat und Kasten:** Zusammenhalt mit dem Einleitungsabsatz (§14).
3. **Abgesetzte Formeln:** Ein Absatz, der nur aus `$$…$$` besteht, wird an den
   Absatz davor gehängt. Sonst stünde über der Formel fast doppelt so viel Luft
   wie darunter. Der Style setzt außerdem `\abovedisplayshortskip` gleich
   `\abovedisplayskip`: Nach einer kurzen Zeile klebte die Formel sonst am Text.
4. **Literaturverzeichnis:** Absätze unter „Literaturverzeichnis“, „Literatur“,
   „Quellen“ oder „Quellenverzeichnis“ bekommen einen hängenden Einzug
   (`AmrLiteratur` im Style).
5. **Inline-Code:** Umbruchstellen ohne Trennstrich nach `/` und `_`, bei mehr
   als 20 Zeichen auch nach `-`. Kurze Bezeichner bleiben ganz. Nicht in
   Überschriften (Lesezeichen). **Nie nach dem Punkt:** sonst steht die
   Dateiendung allein am Zeilenanfang (`master/logo-jan-quadrat.` / `svg`,
   gesehen in der Farb-Doku v06; geändert 08.12.2026 in `logo3`).

Die Kopfzeile rechts zeigt den ersten Abschnitt, der auf der Seite beginnt
(LaTeX-Standard `\rightmark`), sonst den laufenden. Unterabschnitte ändern sie
nicht.

**Prüfen:** Titel erscheint auf Seite 1 einmal
(`pdftotext -l 1 <notiz>.pdf - | grep -c '<Titelanfang>'`), Formeln stehen mit
gleichem Abstand über und unter, Literatureinträge hängen ein. Keine Zeile beginnt
mit einer Dateiendung: `pdftotext -layout <notiz>.pdf - | grep -nE '^ *(svg|png|pdf|md|py|tex|lua|sh)\b'`
muss leer bleiben.
