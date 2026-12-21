#!/usr/bin/env python3
# Wandelt Obsidian-Wikilinks [[Ziel#Abschnitt|Alias]] in raw-LaTeX \wikiref{...} um.
# Nur im Dokumentkörper (YAML-Frontmatter bleibt unangetastet).
import sys, re

def esc(s):
    s = s.replace('\\', r'\textbackslash{}')
    for ch in ['&', '%', '$', '#', '_', '{', '}']:
        s = s.replace(ch, '\\' + ch)
    s = s.replace('~', r'\textasciitilde{}')
    s = s.replace('^', r'\textasciicircum{}')
    return s

def repl(m):
    inner = m.group(1)
    if '|' in inner:
        display = inner.split('|', 1)[1]
    else:
        display = inner.split('#', 1)[0]
    return '`\\wikiref{' + esc(display.strip()) + '}`{=latex}'

text = sys.stdin.read()
head = ''
body = text
if text.startswith('---\n'):
    end = text.find('\n---\n', 4)
    if end != -1:
        head = text[:end + 5]
        body = text[end + 5:]
body = re.sub(r'\[\[([^\]]+)\]\]', repl, body)
sys.stdout.write(head + body)
