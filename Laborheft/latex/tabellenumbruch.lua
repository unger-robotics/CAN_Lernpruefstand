-- tabellenumbruch.lua — Tabellen nicht vom Text davor trennen und kurze nicht zerreißen
--
-- Vor jede Tabelle der obersten Ebene setzt der Filter \AmrBrauchtPlatz{…}
-- (amr-notes-style.tex, BUILD-HINWEISE §16). Mitgezählt und mitgenommen werden
-- direkt davor stehende Überschriften und ein Einleitungsabsatz, der auf „:“
-- endet („Zahlenwerte stehen rechtsbündig:“). Passt das alles nicht mehr auf
-- die Seite, beginnt es auf der nächsten.
--   * kurze Tabellen (geschätzt bis GANZ Zeilenabstände): ganz zusammenhalten
--   * lange Tabellen: dürfen umbrechen, longtable wiederholt die Kopfzeile;
--     zusammen bleiben Überschrift, Einleitung, Beschriftung, Kopfzeile und
--     die ersten ANFANG Rumpfzeilen
-- Die Höhe ist eine Schätzung aus Zeichenzahl und Spaltenbreite. Flattersatz
-- und lange Wörter brechen früher um, deshalb rechnet der Filter nur mit dem
-- Anteil FUELLGRAD der Spaltenbreite: Er verlangt eher zu viel Platz als zu
-- wenig. Spalten ohne Breitenangabe gelten als einzeilig.
-- Läuft nach codeblock.lua; dessen \AmrBrauchtPlatz-Blöcke beenden die
-- Rückwärtssuche, eine Überschrift gehört also nie zu zwei Blöcken.

if not FORMAT:match("latex") then return {} end

local GANZ = 15                       -- Höhe in \baselineskip, bis zu der eine Tabelle ganz bleibt
local ANFANG = 2                      -- Rumpfzeilen, die bei langen Tabellen mitgehen
local HOECHSTENS = 30                 -- Obergrenze der Forderung in \baselineskip
local ZEICHEN_JE_TABELLENZEILE = 100  -- Pagella \small auf 150 mm Satzbreite
local ZEICHEN_JE_TEXTZEILE = 95       -- Pagella 11pt
local RAND = 3                        -- Zeichen, die \tabcolsep je Spalte kostet
local FUELLGRAD = 0.8                 -- Flattersatz nutzt die Spalte nicht ganz
local TEXTZEILE = 0.9                 -- Zeile in \small, gemessen in \baselineskip
local REIHE = 0.5                     -- Zuschlag je Tabellenreihe (\arraystretch)
local KOPFLUFT = 0.6                  -- Zuschlag für den Kopfbalken (\minrowclearance)
local BESCHRIFTUNG = 1.5              -- Beschriftung über der Tabelle
local UEBERSCHRIFT = 3                -- Zeilen je Überschrift inkl. Abstand
local RAHMEN = 1                      -- Abstand über der Tabelle

local function laenge(s)
  return utf8.len(s) or #s
end

local function text(bloecke)
  return pandoc.utils.stringify(pandoc.Div(bloecke))
end

-- Zeichen je Zeile in den Spalten von..von+spanne-1; nil = keine Breitenangabe.
local function zeichen(tbl, von, spanne)
  local anteil = 0
  for i = von, von + spanne - 1 do
    local spec = tbl.colspecs[i]
    local w = spec and spec[2]
    if type(w) ~= "number" or w <= 0 then return nil end
    anteil = anteil + w
  end
  return math.max(6, math.floor(
    (anteil * ZEICHEN_JE_TABELLENZEILE - RAND * spanne) * FUELLGRAD))
end

-- Textzeilen einer Tabellenreihe = längste Zelle.
local function textzeilen(tbl, reihe)
  local n, spalte = 1, 1
  for _, zelle in ipairs(reihe.cells) do
    local spanne = zelle.col_span or 1
    local z = zeichen(tbl, spalte, spanne)
    if z then
      n = math.max(n, math.ceil(laenge(text(zelle.contents)) / z))
    end
    spalte = spalte + spanne
  end
  return n
end

-- Höhe der ersten `bis` Reihen (alle, wenn bis = nil) in \baselineskip.
local function hoehe(tbl, reihen, bis)
  local h = 0
  for i, reihe in ipairs(reihen) do
    if bis and i > bis then break end
    h = h + textzeilen(tbl, reihe) * TEXTZEILE + REIHE
  end
  return h
end

local function bedarf_tabelle(tbl)
  local rumpf = pandoc.List()
  for _, teil in ipairs(tbl.bodies) do
    rumpf:extend(teil.head)
    rumpf:extend(teil.body)
  end
  rumpf:extend(tbl.foot.rows)

  local fest = RAHMEN
  if #tbl.head.rows > 0 then
    fest = fest + hoehe(tbl, tbl.head.rows) + KOPFLUFT
  end
  if #tbl.caption.long > 0 then
    fest = fest + BESCHRIFTUNG
  end

  local ganz = fest + hoehe(tbl, rumpf)
  if ganz <= GANZ then return ganz end
  return fest + hoehe(tbl, rumpf, ANFANG)
end

local function ist_einleitung(b)
  return (b.t == "Para" or b.t == "Plain")
     and pandoc.utils.stringify(b):match(":%s*$") ~= nil
end

function Pandoc(doc)
  local neu = pandoc.List()
  for _, b in ipairs(doc.blocks) do
    if b.t ~= "Table" then
      neu:insert(b)
    else
      local bedarf = bedarf_tabelle(b)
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
      neu:insert(pandoc.RawBlock("latex",
        string.format("\\AmrBrauchtPlatz{%.1f\\baselineskip}",
          math.min(bedarf, HOECHSTENS))))
      neu:extend(mit)
      neu:insert(b)
    end
  end
  doc.blocks = neu
  return doc
end
