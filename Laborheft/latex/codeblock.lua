-- codeblock.lua — Codeblöcke nicht vom Text davor trennen und kurze nicht zerreißen
--
-- Vor jeden Codeblock der obersten Ebene setzt der Filter \AmrBrauchtPlatz{…}
-- (amr-notes-style.tex). Mitgezählt und mitgenommen werden direkt davor stehende
-- Überschriften und ein Einleitungsabsatz, der auf „:“ endet („Aufruf im
-- Terminal:“). Passt das alles nicht mehr auf die Seite, beginnt es auf der
-- nächsten.
--   * kurze Blöcke (bis LANG Zeilen): ganz zusammenhalten
--   * lange Blöcke: dürfen umbrechen; zusammen bleiben Überschrift, Einleitung
--     und die ersten KOPF Zeilen
-- Die Zeilenzahl ist eine Schätzung (umbrochene lange Zeilen zählen mehrfach).
-- Codezeilen zählen in \AmrCodeZeile (Zeilenabstand des Codes, Style), der Rest
-- in \baselineskip des Fließtexts. Bis 07.12.2026 zählte auch der Code in
-- \baselineskip; der Filter verlangte so rund 20 % zu viel Platz, und vor
-- kurzen Blöcken blieb bis zu einer halben Seite leer.
-- Läuft vor mdcode.lua, das ```markdown-Blöcke in RawBlocks umwandelt.

if not FORMAT:match("latex") then return {} end

local LANG = 20                    -- Zeilen, bis zu denen ein Block ganz bleibt
local KOPF = 6                     -- Zeilen, die bei langen Blöcken mitgehen
local ZEICHEN_JE_CODEZEILE = 70    -- JetBrains Mono 0.9 auf 150 mm Satzbreite
local ZEICHEN_JE_TEXTZEILE = 95    -- Pagella 11pt
local UEBERSCHRIFT = 3             -- Zeilen je Überschrift inkl. Abstand
local RAHMEN = 1.5                 -- Abstand über/unter dem Codeblock

local function laenge(s)
  return utf8.len(s) or #s
end

local function codezeilen(text)
  local n = 0
  for zeile in (text .. "\n"):gmatch("(.-)\n") do
    n = n + math.max(1, math.ceil(laenge(zeile) / ZEICHEN_JE_CODEZEILE))
  end
  return n
end

local function ist_einleitung(b)
  return (b.t == "Para" or b.t == "Plain")
     and pandoc.utils.stringify(b):match(":%s*$") ~= nil
end

function Pandoc(doc)
  local neu = pandoc.List()
  for _, b in ipairs(doc.blocks) do
    if b.t ~= "CodeBlock" then
      neu:insert(b)
    else
      local n = codezeilen(b.text)
      local zeilen = (n > LANG) and KOPF or n
      local bedarf = RAHMEN
      -- rückwärts: höchstens ein Einleitungsabsatz direkt davor, dann Überschriften
      local mit = pandoc.List()
      while #neu > 0 do
        local v = neu[#neu]
        if v.t == "Header" then
          bedarf = bedarf + UEBERSCHRIFT
        elseif #mit == 0 and ist_einleitung(v) then
          bedarf = bedarf + math.ceil(
            laenge(pandoc.utils.stringify(v)) / ZEICHEN_JE_TEXTZEILE) + 0.5
        else
          break
        end
        mit:insert(1, neu:remove())
      end
      neu:insert(pandoc.RawBlock("latex", string.format(
        "\\AmrBrauchtPlatz{\\dimexpr%d\\AmrCodeZeile+%.1f\\baselineskip\\relax}",
        zeilen, bedarf)))
      neu:extend(mit)
      neu:insert(b)
    end
  end
  doc.blocks = neu
  return doc
end
