-- tabellenkopf.lua — Pandoc-Lua-Filter
-- Setzt alle Zellen der Tabellen-KOPFzeile fett, damit Spaltentitel klar vom
-- Rumpf abgesetzt sind (bessere Lesbarkeit; ergänzt die Zebra-Streifen aus
-- amr-notes-style.tex). Läuft auf pandocs neuem Table-AST (>= 2.10).

-- Inhalt einer Kopfzeilen-Zelle (Liste von Blocks) fett machen.
local function embolden(blocks)
  local wrapped = pandoc.walk_block(pandoc.Div(blocks), {
    Plain = function(p) return pandoc.Plain({ pandoc.Strong(p.content) }) end,
    Para  = function(p) return pandoc.Para({ pandoc.Strong(p.content) }) end,
  })
  return wrapped.content
end

function Table(tbl)
  for _, row in ipairs(tbl.head.rows) do
    for _, cell in ipairs(row.cells) do
      cell.contents = embolden(cell.contents)
    end
  end
  return tbl
end
