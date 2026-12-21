-- AMR-Filter: <details><summary>Lösung</summary> … </details>
--
-- In Obsidian klappt der Block auf und zu. Im PDF gibt es kein Klappen (siehe
-- latex/BUILD-HINWEISE.md §12): Der Filter zieht deshalb jeden details-Block
-- aus dem Fließtext heraus, hinterlässt bei der Aufgabe eine klickbare
-- Sprungmarke und hängt alle Lösungen als Anhang „Lösungen" ans Dokument.
-- Rücksprung über einen Link zurück zur Aufgabe.
--
-- Ohne details-Blöcke im Dokument ist der Filter wirkungslos (kein Anhang).

local zaehler = 0
local sammlung = {}          -- {id, ziel, titel, titel_il, label, bloecke}

local function tex_escape(s)
  s = s:gsub("\\", "\\textbackslash{}")
  s = s:gsub("([&%%%$#_{}])", "\\%1")
  s = s:gsub("~", "\\textasciitilde{}")
  s = s:gsub("%^", "\\textasciicircum{}")
  return s
end

local function ist_start(b)
  return b.t == "RawBlock" and b.format == "html"
     and b.text:lower():match("^%s*<details")
end

local function ist_ende(b)
  return b.t == "RawBlock" and b.format == "html"
     and b.text:lower():match("^%s*</details%s*>")
end

-- <summary> als RawInline im Absatz (pandoc 2 und frühe 3er)
local function ist_summary(b)
  if not b or (b.t ~= "Para" and b.t ~= "Plain") then return false end
  local erst = b.content[1]
  return erst ~= nil and erst.t == "RawInline" and erst.format == "html"
     and erst.text:lower():match("^<summary")
end

-- <summary> als eigener RawBlock (pandoc 3.10), Text steht in Folgeblöcken
local function ist_summary_start(b)
  return b ~= nil and b.t == "RawBlock" and b.format == "html"
     and b.text:lower():match("^%s*<summary")
end

local function ist_summary_ende(b)
  return b ~= nil and b.t == "RawBlock" and b.format == "html"
     and b.text:lower():match("^%s*</summary%s*>")
end

-- Text eines Summary-Absatzes ohne die HTML-Tags
local function summary_text(b)
  local rein = {}
  for _, il in ipairs(b.content) do
    if il.t ~= "RawInline" then rein[#rein + 1] = il end
  end
  return pandoc.utils.stringify(rein)
end

-- „Aufgabe A1.1 — Kühlmitteltemperaturanzeige" -> „A1.1"; sonst laufende Nummer
local function kurzlabel(titel, nr)
  local m = titel:match("^%s*Aufgabe%s+([%w%.]+)")
  if m then return (m:gsub("%.+$", "")) end
  return tostring(nr)
end

-- Knopf-Optik, hin wie zurück dieselbe Grundform
local function knopfbox(inneres)
  return "\\colorbox{amrpanel}{\\small\\textcolor{amrcyan}{\\textbf{"
      .. inneres .. "}}}"
end

function Pandoc(doc)
  local aus = {}
  local i = 1
  local bl = doc.blocks
  local ueberschrift = ""      -- Titel der zuletzt gesehenen Überschrift
  local ueberschrift_il = {}   -- deren Inlines (für die Anhang-Überschrift)

  while i <= #bl do
    local b = bl[i]

    if b.t == "Header" then
      ueberschrift = pandoc.utils.stringify(b.content)
      ueberschrift_il = b.content
      aus[#aus + 1] = b
      i = i + 1

    elseif ist_start(b) then
      zaehler = zaehler + 1
      local id = "loesung-" .. tostring(zaehler)
      local label = kurzlabel(ueberschrift, zaehler)
      local knopf = "Lösung"
      i = i + 1

      -- Beschriftung aus <summary> ziehen. pandoc zerlegt den Tag je nach
      -- Version verschieden (siehe latex/BUILD-HINWEISE.md §12) -- beide Formen
      -- müssen erkannt werden, sonst rutscht das Wort „Lösung" als nackter
      -- Absatz in den Anhang.
      local start_sum = b.text:match("<[sS][uU][mM][mM][aA][rR][yY][^>]*>(.-)</")
      if start_sum and start_sum:match("%S") then
        -- Sonderfall: <details><summary>…</summary> steckt in einem RawBlock
        knopf = start_sum
      elseif ist_summary(bl[i]) then
        local t = summary_text(bl[i])
        if t ~= "" then knopf = t end
        i = i + 1
      elseif ist_summary_start(bl[i]) then
        i = i + 1
        local teile = {}
        while i <= #bl and not ist_summary_ende(bl[i]) do
          if bl[i].t ~= "RawBlock" then teile[#teile + 1] = bl[i] end
          i = i + 1
        end
        if i <= #bl then i = i + 1 end   -- schließendes </summary> überspringen
        local t = pandoc.utils.stringify(pandoc.Div(teile))
        t = t:gsub("^%s+", ""):gsub("%s+$", "")
        if t ~= "" then knopf = t end
      end

      local inhalt = {}
      while i <= #bl and not ist_ende(bl[i]) do
        inhalt[#inhalt + 1] = bl[i]
        i = i + 1
      end
      if i <= #bl then i = i + 1 end   -- schließendes </details> überspringen

      -- Eigener ASCII-Anker an der Aufgabe. Die von pandoc erzeugten
      -- Überschriften-Identifier enthalten Umlaute; hyperref-Marken bleiben
      -- damit besser reines ASCII und unabhängig von der pandoc-Version.
      local anker = "aufgabe-marke-" .. tostring(zaehler)

      sammlung[#sammlung + 1] = {
        id = id, ziel = anker, titel = ueberschrift,
        titel_il = ueberschrift_il, label = label, bloecke = inhalt,
      }

      local beschriftung = knopf
      if label ~= "" then beschriftung = knopf .. " " .. label end

      -- Hinsprung über \hyperref[…] (Label), NICHT über \hyperlink:
      -- Der Anker der Anhang-Überschrift stammt von pandoc, und die
      -- LaTeX-Ausgabe hat sich dort zwischen den pandoc-Generationen geändert
      -- (früher \hypertarget{id}{…}, heute nur noch \label{id}). \label
      -- schreiben beide -- siehe latex/BUILD-HINWEISE.md §12.
      aus[#aus + 1] = pandoc.RawBlock("latex",
        "\\hypertarget{" .. anker .. "}{}%\n"
        .. "\\noindent\\hyperref[" .. id .. "]{"
        .. knopfbox(tex_escape(beschriftung) .. "\\,$\\rightarrow$")
        .. "}\\par\\vspace{0.3\\baselineskip}")

    else
      aus[#aus + 1] = b
      i = i + 1
    end
  end

  if #sammlung == 0 then return nil end

  -- Ist die letzte Hauptüberschrift ein Literaturverzeichnis („Literatur…“,
  -- „Quellen…“), kommt der Anhang davor: Das Verzeichnis bleibt am Ende.
  local schluss = {}
  for j = #aus, 1, -1 do
    local h = aus[j]
    if h.t == "Header" and h.level == 1 then
      local t = pandoc.utils.stringify(h.content)
      if t:match("^Literatur") or t:match("^Quellen") then
        for k = j, #aus do schluss[#schluss + 1] = aus[k] end
        for k = #aus, j, -1 do aus[k] = nil end
      end
      break
    end
  end

  aus[#aus + 1] = pandoc.RawBlock("latex", "\\clearpage")
  aus[#aus + 1] = pandoc.Header(1, pandoc.Str("Lösungen"), pandoc.Attr("loesungen"))

  for _, s in ipairs(sammlung) do
    local titel = s.titel_il
    if #titel == 0 then titel = { pandoc.Str("Lösung " .. s.label) } end
    aus[#aus + 1] = pandoc.Header(2, titel, pandoc.Attr(s.id))
    for _, blk in ipairs(s.bloecke) do aus[#aus + 1] = blk end
    aus[#aus + 1] = pandoc.RawBlock("latex",
      "\\noindent{\\small\\hyperlink{" .. s.ziel
      .. "}{\\textcolor{amrmut}{$\\hookleftarrow$\\,zurück zur Aufgabe}}}"
      .. "\\par\\vspace{0.5\\baselineskip}")
  end

  for _, blk in ipairs(schluss) do aus[#aus + 1] = blk end
  return pandoc.Pandoc(aus, doc.meta)
end
