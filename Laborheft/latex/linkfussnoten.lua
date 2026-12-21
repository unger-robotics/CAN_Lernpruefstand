-- linkfussnoten.lua — Pandoc-Lua-Filter
-- Verlagert Web-URLs aus dem Fließtext in FUSSNOTEN. Lange URLs liefen sonst
-- über den rechten Rand (fancyvrb/Code ist separat gelöst; dies betrifft Links
-- im normalen Text). Verhalten:
--   * beschrifteter Link  [Text](url)  -> "Text" bleibt sichtbar (als reiner
--     Text, nicht mehr als Link), die url wandert in eine Fußnote.
--   * nackter Autolink    <url>         -> nur die Fußnote (kein langer url-Text
--     mehr im Satz), z. B. "Kurs-Login:^1".
--   * interne Anker (#…) und E-Mail (mailto:) bleiben unangetastet.
-- In der Fußnote steht die url als \url{} — via hyperref klickbar UND an
-- url-Zeichen umbrechbar, kann also im Fußnotenbereich nicht überlaufen.

function Link(el)
  local url = el.target
  -- interne Anker und E-Mail-Adressen nicht anfassen
  if url:sub(1, 1) == "#" or url:match("^mailto:") then
    return nil
  end
  -- nur echte Web-URLs behandeln (http/https); alles andere unverändert lassen
  if not url:match("^https?://") then
    return nil
  end

  -- In der Fußnote ist \url{} Argument von \footnote: % und # wären dort schon
  -- als Kommentar- bzw. Parameterzeichen gelesen (Abbruch, BUILD-HINWEISE §17).
  -- \% und \# gibt url/hyperref als % und # in den Link weiter.
  local texurl = (url:gsub("([%%#])", "\\%1"))
  local note = pandoc.Note({
    pandoc.Plain({ pandoc.RawInline("latex", "\\url{" .. texurl .. "}") })
  })

  local text = pandoc.utils.stringify(el.content)
  if text == "" or text == url then
    -- nackter Autolink: nur die Fußnote setzen
    return { note }
  end
  -- beschrifteter Link: sichtbaren Text behalten, Fußnote anhängen
  local out = pandoc.List(el.content)
  out:insert(note)
  return out
end
