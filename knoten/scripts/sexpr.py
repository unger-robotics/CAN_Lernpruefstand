# -*- coding: utf-8 -*-
"""Minimaler S-Expression-Parser und -Writer für KiCad-Dateien (nur stdlib, Python >= 3.9).

Knoten sind Python-Listen. Atome sind `str` (ohne Anführungszeichen) oder `Q` (in Anführungszeichen).
"""
import re

_TOKEN = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+', re.S)
_UNESC = re.compile(r'\\(.)', re.S)
_ESC = {"n": "\n", "t": "\t", "r": "\r"}


class Q(str):
    """String, der in Anführungszeichen geschrieben wird."""
    __slots__ = ()


def parse(text):
    stack = [[]]
    for tok in _TOKEN.findall(text):
        if tok == "(":
            stack.append([])
        elif tok == ")":
            node = stack.pop()
            stack[-1].append(node)
        elif tok[0] == '"':
            stack[-1].append(Q(_UNESC.sub(lambda m: _ESC.get(m.group(1), m.group(1)), tok[1:-1])))
        else:
            stack[-1].append(tok)
    if len(stack) != 1 or len(stack[0]) != 1:
        raise ValueError("unausgeglichene Klammern oder mehrere Wurzeln")
    return stack[0][0]


def _atom(a):
    if isinstance(a, Q):
        return '"' + a.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    return str(a)


def dumps(node, level=0):
    ind = "\t" * level
    if not isinstance(node, list):
        return ind + _atom(node)
    k = 0
    while k < len(node) and not isinstance(node[k], list):
        k += 1
    kopf = " ".join(_atom(a) for a in node[:k])
    rest = node[k:]
    if not rest:
        return ind + "(" + kopf + ")"
    if kopf == "pts" and all(c and c[0] == "xy" for c in rest):
        return ind + "(pts " + " ".join(dumps(c) for c in rest) + ")"
    return "\n".join([ind + "(" + kopf] + [dumps(c, level + 1) for c in rest] + [ind + ")"])


def find(node, name):
    for ch in node[1:]:
        if isinstance(ch, list) and ch and ch[0] == name:
            return ch
    return None


def find_all(node, name):
    return [ch for ch in node[1:] if isinstance(ch, list) and ch and ch[0] == name]
