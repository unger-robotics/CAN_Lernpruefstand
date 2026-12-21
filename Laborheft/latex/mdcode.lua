-- ============================================================
-- mdcode.lua — ```markdown-Codeblöcke wie ```bash behandeln
--
-- skylighting (pandocs Highlighter) kennt in Markdown-Blöcken keine
-- Kommentare: Zeilen wie "#fable #notiz" sind dort weder Header (kein
-- Leerzeichen nach #) noch Kommentar -> alles \NormalTok (Fließtextfarbe).
-- Dieser Filter setzt ```markdown-/```md-Blöcke selbst: Zeilen, die mit #
-- beginnen, als \CommentTok (warmer Akzent, wie bash-Kommentare), alle
-- anderen als \NormalTok. Shaded/Highlighting und die Token-Makros sichert
-- amr-notes-style.tex per \AtBeginDocument-Fallback ab, damit auch
-- Dokumente OHNE weitere Codeblöcke kompilieren.
-- ============================================================

-- Nur \ { } sind in der Highlighting-Umgebung speziell
-- (fancyvrb, commandchars=\\\{\}); alles andere bleibt verbatim.
local function tex_escape(s)
  s = s:gsub('\\', '\1')             -- Platzhalter, damit die Ersatz-
  s = s:gsub('([{}])', '\\%1')       -- Klammern nicht mit-escapet werden
  s = s:gsub('\1', '\\textbackslash{}')
  return s
end

function CodeBlock(el)
  if not FORMAT:match('latex') then return nil end
  local lang = el.classes[1]
  if lang ~= 'markdown' and lang ~= 'md' then return nil end

  local out = { '\\begin{Shaded}', '\\begin{Highlighting}[]' }
  for line in (el.text .. '\n'):gmatch('(.-)\n') do
    if line:match('^%s*#') then
      out[#out + 1] = '\\CommentTok{' .. tex_escape(line) .. '}'
    elseif line:match('^%s*$') then
      out[#out + 1] = ''
    else
      out[#out + 1] = '\\NormalTok{' .. tex_escape(line) .. '}'
    end
  end
  out[#out + 1] = '\\end{Highlighting}'
  out[#out + 1] = '\\end{Shaded}'
  return pandoc.RawBlock('latex', table.concat(out, '\n'))
end
