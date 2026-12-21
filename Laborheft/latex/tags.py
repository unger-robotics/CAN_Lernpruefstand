#!/usr/bin/env python3
# Liest die Tags aus dem YAML-Frontmatter (Block- ODER Inline-Liste) und gibt
# sie kommagetrennt (ohne Leerzeichen) fuer \forcsvlist aus. Sonderzeichen
# werden LaTeX-escaped, da die Ausgabe direkt in \def\AmrTags{...} landet.
# Kein tags-Schluessel / leere Liste -> leere Ausgabe (Tag-Zeile entfaellt).
import sys, re

def esc(s):
    s = s.replace('\\', r'\textbackslash{}')
    for ch in ['&', '%', '$', '#', '_', '{', '}']:
        s = s.replace(ch, '\\' + ch)
    s = s.replace('~', r'\textasciitilde{}')
    s = s.replace('^', r'\textasciicircum{}')
    return s

def main():
    text = sys.stdin.read()
    if not text.startswith('---\n'):
        return
    end = text.find('\n---\n', 4)
    fm = text[:end] if end != -1 else text
    lines = fm.splitlines()

    tags = []
    for i, line in enumerate(lines):
        m = re.match(r'^tags:\s*(.*)$', line)
        if not m:
            continue
        rest = m.group(1).strip()
        if rest.startswith('['):                     # Inline-Klammer: tags: [a, b, c]
            inner = rest.strip('[]')
            tags = [t.strip().strip('\'"') for t in inner.split(',')]
        elif rest:                                    # Inline-Kommaliste: tags: a, b, c
            tags = [t.strip().strip('\'"') for t in rest.split(',')]
        else:                                         # Block:  tags:\n  - a\n  - b
            for l in lines[i + 1:]:
                bm = re.match(r'^\s*-\s*(.*)$', l)
                if not bm:
                    break
                tags.append(bm.group(1).strip().strip('\'"'))
        break

    tags = [esc(t) for t in tags if t]
    sys.stdout.write(','.join(tags))

main()
