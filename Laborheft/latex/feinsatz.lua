-- feinsatz.lua — Feinheiten des Satzes, die kein anderer Filter abdeckt
-- (BUILD-HINWEISE §19). Läuft als letzter Filter, nach querformat.lua.
--
--   1. H1 = Titel: Steht als erste Überschrift eine H1 mit demselben Text wie
--      `titel`, entfällt sie (der Titelblock zeigt den Titel schon). Die
--      Überschriften darunter rücken bis zur nächsten H1 eine Ebene auf, damit
--      die oberste Gliederungsebene \section ist (Kopfzeile rechts). Spätere
--      H1 wie „# Quellen“ bleiben samt ihren Unterpunkten, wie sie sind.
--   2. Zusammenhalt vor Zitat und Kasten (§14): Ein Absatz, der auf „:“ endet,
--      bleibt mit dem Anfang des folgenden Zitats oder Callouts auf einer Seite;
--      Überschriften direkt davor gehen mit. Code, Tabellen und Grafiken regeln
--      codeblock.lua, tabellenumbruch.lua und querformat.lua.
--   3. Abgesetzte Formeln: Ein Absatz, der nur aus $$…$$ besteht, wird an den
--      Absatz davor gehängt. Sonst begänne die Formel einen eigenen Absatz mit
--      leerer erster Zeile, und über ihr stünde fast doppelt so viel Luft wie
--      darunter. In der Notiz bleibt die Leerzeile vor $$ erlaubt.
--   4. Literaturverzeichnis: Absätze unter einer Überschrift „Literaturverzeichnis“,
--      „Literatur“ oder „Quellen“ bekommen einen hängenden Einzug (AmrLiteratur).
--   5. Inline-Code: Umbruchstellen ohne Trennstrich nach „/“ und „_“, bei mehr
--      als 20 Zeichen auch nach „-“. Nie nach „.“: die Dateiendung stünde sonst
--      allein am Zeilenanfang („logo.“ / „svg“). Kurze Bezeichner (hallo.py) bleiben
--      ganz. Die Mono-Schrift trennt selbst nie (HyphenChar=None im Style).
--      Nicht in Überschriften: \allowbreak hätte in Lesezeichen nichts zu suchen.

if not FORMAT:match("latex") then return {} end

local LANG = 20                  -- ab so vielen Zeichen auch nach „-“ (nie nach „.“, siehe 5.)
local UEBERSCHRIFT = 3           -- \baselineskip je Überschrift (wie §14)
local ZEICHEN_JE_TEXTZEILE = 95  -- Pagella 11pt
local KASTENANFANG = 4.5         -- Abstand, Innenrand und drei Zeilen des Kastens

local function laenge(s) return utf8.len(s) or #s end

-- 1. H1 = Titel -------------------------------------------------------------
local function titel_h1(doc)
  local titel = doc.meta.title and pandoc.utils.stringify(doc.meta.title) or ""
  if titel == "" then return end
  for i, b in ipairs(doc.blocks) do
    if b.t == "Header" then
      if b.level ~= 1 or pandoc.utils.stringify(b) ~= titel then return end
      doc.blocks:remove(i)
      for j = i, #doc.blocks do
        local c = doc.blocks[j]
        if c.t == "Header" then
          if c.level == 1 then return end
          c.level = c.level - 1
        end
      end
      return
    end
  end
end

-- 2. Zusammenhalt vor Zitat und Kasten -------------------------------------
local function ist_kasten(b)
  return b.t == "BlockQuote"
     or (b.t == "RawBlock" and b.format == "latex"
         and b.text:match("^\\begin{callout}") ~= nil)
end

local function ist_einleitung(b)
  return (b.t == "Para" or b.t == "Plain")
     and pandoc.utils.stringify(b):match(":%s*$") ~= nil
end

local function zusammenhalt(blocks)
  local neu = pandoc.List()
  for _, b in ipairs(blocks) do
    if ist_kasten(b) and #neu > 0 and ist_einleitung(neu[#neu]) then
      local mit = pandoc.List({ neu:remove() })
      local bedarf = KASTENANFANG + math.ceil(
        laenge(pandoc.utils.stringify(mit[1])) / ZEICHEN_JE_TEXTZEILE) + 0.5
      while #neu > 0 and neu[#neu].t == "Header" do
        mit:insert(1, neu:remove())
        bedarf = bedarf + UEBERSCHRIFT
      end
      neu:insert(pandoc.RawBlock("latex",
        string.format("\\AmrBrauchtPlatz{%.1f\\baselineskip}", bedarf)))
      neu:extend(mit)
    end
    neu:insert(b)
  end
  return neu
end

-- 3. Abgesetzte Formeln -----------------------------------------------------
local function nur_formel(b)
  if b.t ~= "Para" then return false end
  local formel = false
  for _, il in ipairs(b.content) do
    if il.t == "Math" and il.mathtype == "DisplayMath" then formel = true
    elseif il.t ~= "Space" and il.t ~= "SoftBreak" then return false end
  end
  return formel
end

local function formeln(blocks)
  local neu = pandoc.List()
  for _, b in ipairs(blocks) do
    local v = neu[#neu]
    if nur_formel(b) and v and v.t == "Para" then
      v.content:insert(pandoc.SoftBreak())
      v.content:extend(b.content)
    else
      neu:insert(b)
    end
  end
  return neu
end

-- 4. Literaturverzeichnis ---------------------------------------------------
local LITERATUR = { ["Literaturverzeichnis"] = true, ["Literatur"] = true,
                    ["Quellen"] = true, ["Quellenverzeichnis"] = true }

local function literatur(blocks)
  local neu, ebene = pandoc.List(), nil
  local function schliessen()
    if ebene then
      neu:insert(pandoc.RawBlock("latex", "\\end{AmrLiteratur}"))
      ebene = nil
    end
  end
  for _, b in ipairs(blocks) do
    if b.t == "Header" and ebene and b.level <= ebene then schliessen() end
    neu:insert(b)
    if b.t == "Header" and not ebene and LITERATUR[pandoc.utils.stringify(b)] then
      ebene = b.level
      neu:insert(pandoc.RawBlock("latex", "\\begin{AmrLiteratur}"))
    end
  end
  schliessen()
  return neu
end

-- 5. Inline-Code ------------------------------------------------------------
local function code(el)
  local tex = pandoc.write(pandoc.Pandoc({ pandoc.Plain({ el }) }), "latex")
  tex = tex:gsub("%s+$", "")
  local lang = laenge(el.text) > LANG
  tex = tex:gsub("\\/", "\1")                 -- pandocs -\/- schützen
  tex = tex:gsub("/", "/\\allowbreak{}")
  tex = tex:gsub("\\_", "\\_\\allowbreak{}")
  if lang then
    tex = tex:gsub("%-", "-\\allowbreak{}")   -- nie nach „.“ (Dateiendung)
  end
  tex = tex:gsub("\1", "\\/")
  tex = tex:gsub("\\allowbreak{}}$", "}")   -- nicht hinter dem letzten Zeichen
  return pandoc.RawInline("latex", tex)
end

function Pandoc(doc)
  titel_h1(doc)
  doc.blocks = zusammenhalt(formeln(literatur(doc.blocks)))
  doc = doc:walk({
    traverse = "topdown",
    Header = function(h) return h, false end,
    Code = code,
  })
  return doc
end
