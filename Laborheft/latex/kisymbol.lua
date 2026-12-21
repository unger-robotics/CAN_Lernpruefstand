-- kisymbol.lua — Pandoc-Lua-Filter
-- Kopfzeile einer Notiz, einmal direkt unter der H1:
--   **KI:** Claude Opus 5.5, überarbeitet von Claude Fable 5.2, von Jan Unger
--   gepromptet und korrigiert · **Version:** 2026-11-27
-- Seit 07.12.2026 steht die Zeile im PDF nicht mehr im Text, sondern im
-- Titelblock unter der Datumszeile (amr-notes-style.tex, \AmrKIBlock): Der
-- Filter nimmt den Absatz heraus, teilt ihn am „·“ vor „Version:“ und hängt
-- \AmrKISetzen{Modelltext}{Version} vor das Datum. Passt die Zeile nicht in
-- eine Zeile, setzt der Style „Version: …“ ohne Trennpunkt in eine eigene.
-- Die frühere Schreibweise „**KI-Nutzung:**“ wird genauso behandelt. In
-- Obsidian bleibt die Zeile, wie sie ist.
-- Geladen wird der Filter von callouts.lua (letzte Zeilen dort), das Makefile
-- braucht deshalb keinen eigenen Eintrag. Siehe BUILD-HINWEISE §18.
local marken = { ['KI:'] = true, ['KI-Nutzung:'] = true }

local function ist_kizeile(b)
  local erstes = b.t == 'Para' and b.content[1]
  return erstes and erstes.t == 'Strong'
     and marken[pandoc.utils.stringify(erstes)] or false
end

local function trimmen(il)
  while il[1] and (il[1].t == 'Space' or il[1].t == 'SoftBreak') do il:remove(1) end
  while il[#il] and (il[#il].t == 'Space' or il[#il].t == 'SoftBreak') do il:remove() end
  return il
end

local function latex(il)
  if #il == 0 then return '' end
  return (pandoc.write(pandoc.Pandoc({ pandoc.Plain(il) }), 'latex'):gsub('%s+$', ''))
end

local function Pandoc(doc)
  if not FORMAT:match('latex') then return nil end
  for i, b in ipairs(doc.blocks) do
    if ist_kizeile(b) then
      local inhalt = pandoc.List(b.content)
      inhalt:remove(1)
      -- Trennpunkt „·“ vor der Version suchen
      local text, version = inhalt, pandoc.List()
      for j = 1, #inhalt do
        if inhalt[j].t == 'Str' and inhalt[j].text == '·' then
          text = pandoc.List({ table.unpack(inhalt, 1, j - 1) })
          version = pandoc.List({ table.unpack(inhalt, j + 1) })
          break
        end
      end
      local setzen = pandoc.RawInline('latex', '\\AmrKISetzen{'
        .. latex(trimmen(text)) .. '}{' .. latex(trimmen(version)) .. '}')
      local datum = doc.meta.date and pandoc.utils.stringify(doc.meta.date) or ''
      local neu = pandoc.Inlines({ setzen })
      neu:extend(pandoc.Inlines(datum))
      doc.meta.date = pandoc.MetaInlines(neu)
      doc.blocks:remove(i)
      return doc
    end
  end
end

return { { Pandoc = Pandoc } }
