-- AMR-Filter: Obsidian-Callouts  > [!typ] Titel ...  -> gestylte Box (Farbe je Typ)
-- (Wikilinks werden separat via prewiki.py vorverarbeitet.)
local colormap = {
  note = "amrcyan", info = "amrcyan", abstract = "amrcyan", question = "amrcyan",
  tip = "amrgreen",
  warning = "amrorange", caution = "amrorange",
  danger = "amrred",
}

local function tex_escape(s)
  s = s:gsub("\\", "\\textbackslash{}")
  s = s:gsub("([&%%%$#_{}])", "\\%1")
  s = s:gsub("~", "\\textasciitilde{}")
  s = s:gsub("%^", "\\textasciicircum{}")
  return s
end

function BlockQuote(el)
  local first = el.content[1]
  if not first or first.t ~= "Para" then return nil end
  local inlines = first.content
  if #inlines == 0 or inlines[1].t ~= "Str" then return nil end
  -- [!typ]- und [!typ]+ sind Obsidian-Faltkästen; im PDF wie ein normaler Kasten.
  local typ = inlines[1].text:match("^%[!(%w+)%][-+]?$")
  if not typ then return nil end
  local color = colormap[typ:lower()] or "amrcyan"

  local title = {}
  for i = 2, #inlines do title[#title + 1] = inlines[i] end
  while #title > 0 and title[1].t == "Space" do table.remove(title, 1) end
  local title_str = tex_escape(pandoc.utils.stringify(title))
  if title_str == "" then title_str = typ:sub(1,1):upper() .. typ:sub(2) end

  local out = {}
  out[#out+1] = pandoc.RawBlock("latex",
    "\\begin{callout}{" .. color .. "}{" .. title_str .. "}")
  for i = 2, #el.content do out[#out+1] = el.content[i] end
  out[#out+1] = pandoc.RawBlock("latex", "\\end{callout}")
  return out
end

-- KI-Kopfzeile (BUILD-HINWEISE §18): kisymbol.lua liegt neben diesem Filter und
-- wird hier mitgeladen, damit das Makefile keinen eigenen Eintrag braucht.
-- Seit 07.12.2026 arbeitet es auf dem ganzen Dokument (Zeile in den Titelblock);
-- pandoc ruft Pandoc nach BlockQuote auf.
local ki = dofile(pandoc.path.join({ pandoc.path.directory(PANDOC_SCRIPT_FILE), "kisymbol.lua" }))
Pandoc = ki[1].Pandoc
