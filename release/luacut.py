"""Lua text as statements and table entries with their places, so that a script can lose some of them and stay byte for byte the same elsewhere. parse(text) -> Node; no Lua is run. Used by one_set.py"""
import re
TOKEN = re.compile(r"(?P<skip>\s+|--\[(?P<e1>=*)\[.*?\](?P=e1)\]|--[^\n]*)|(?P<str>\[(?P<e2>=*)\[.*?\](?P=e2)\]|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*')|(?P<num>0[xX][0-9a-fA-F.]+(?:[pP][+-]?\d+)?|\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)|(?P<name>[A-Za-z_]\w*)|(?P<op>\.\.\.|\.\.|==|~=|<=|>=|<<|>>|//|::|[-+*/%^#&~|<>=(){}\[\];:,.])", re.S)
WORDS = set("and break do else elseif end false for function goto if in local nil not or repeat return then true until while".split())
BINARY = set("+ - * / // % ^ .. < <= > >= == ~= and or & | ~ << >>".split())


class Node:
    """kind: chunk, block, stat, field; a, b: its place in the text; key: a field's name ("" for one without); value: a field's value as (kind, a, b)"""
    def __init__(s, kind, a, up): s.kind, s.a, s.b, s.up, s.kids, s.key, s.word = kind, a, a, up, [], "", ""
    def walk(s):
        yield s
        for k in s.kids: yield from k.walk()


class Parser:
    def __init__(s, text):
        s.text, s.t, s.i, at = text, [], 0, 0
        while at < len(text):
            m = TOKEN.match(text, at); assert m, "not Lua at line %d: %r" % (text.count("\n", 0, at) + 1, text[at:at + 40]); at = m.end()
            if m["skip"] is None: s.t.append((m.lastgroup if m.lastgroup not in ("e1", "e2") else "str", m[0], m.start(), m.end()))
        s.t.append(("end", "", len(text), len(text)))
    def see(s, *w): return s.t[s.i][1] in w and s.t[s.i][0] != "str"
    def next(s): s.i += 1; return s.t[s.i - 1]
    def need(s, w): assert s.see(w), "line %d: %r instead of %r" % (s.text.count("\n", 0, s.t[s.i][2]) + 1, s.t[s.i][1], w); return s.next()
    def open(s, kind): n = Node(kind, s.t[s.i][2], s.up); s.up.kids.append(n); s.up = n; return n
    def close(s, n): n.b = s.t[s.i - 1][3]; s.up = n.up
    def block(s, *ends):
        n = s.open("block")
        while not s.see(*ends) and s.t[s.i][0] != "end": s.stat()
        n.b = max(n.a, s.t[s.i - 1][3]); s.up = n.up
    def stat(s):
        n = s.open("stat"); w = s.t[s.i][1] if s.t[s.i][0] == "name" else ""; n.word = w
        if s.see(";"): s.next()
        elif w == "if":
            s.next(); s.expr(); s.need("then"); s.block("elseif", "else", "end")
            while s.see("elseif"): s.next(); s.expr(); s.need("then"); s.block("elseif", "else", "end")
            if s.see("else"): s.next(); s.block("end")
            s.need("end")
        elif w == "while": s.next(); s.expr(); s.need("do"); s.block("end"); s.need("end")
        elif w == "do": s.next(); s.block("end"); s.need("end")
        elif w == "for":
            s.next(); s.names(); s.next(); s.exprs(); s.need("do"); s.block("end"); s.need("end")
        elif w == "repeat": s.next(); s.block("until"); s.need("until"); s.expr()
        elif w == "function":
            s.next(); s.next()
            while s.see(".", ":"): s.next(); s.next()
            s.body()
        elif w == "local":
            s.next()
            if s.see("function"): s.next(); s.next(); s.body()
            else:
                s.names()
                if s.see("="): s.next(); s.exprs()
        elif w == "return":
            s.next()
            if not s.see("end", "else", "elseif", "until", ";") and s.t[s.i][0] != "end": s.exprs()
        elif w == "break": s.next()
        else:
            s.simple()
            while s.see(","): s.next(); s.simple()
            if s.see("="): s.next(); s.exprs()
        if s.see(";"): s.next()
        s.close(n)
    def names(s):
        s.next()
        while s.see(","): s.next(); s.next()
    def body(s):
        s.need("(")
        while not s.see(")"): s.next()
        s.next(); s.block("end"); s.need("end")
    def exprs(s):
        s.expr()
        while s.see(","): s.next(); s.expr()
    def expr(s):
        while s.see("not", "-", "#", "~"): s.next()
        s.simple()
        while s.t[s.i][0] != "str" and s.t[s.i][1] in BINARY:
            s.next()
            while s.see("not", "-", "#", "~"): s.next()
            s.simple()
    def simple(s):
        k, w = s.t[s.i][:2]
        if k == "str" or k == "num" or w in ("nil", "true", "false", "..."): s.next(); return
        if s.see("function"): s.next(); s.body(); return
        if s.see("{"): s.table(); return
        if s.see("("): s.next(); s.expr(); s.need(")")
        else: assert k == "name" and w not in WORDS, "line %d: %r" % (s.text.count("\n", 0, s.t[s.i][2]) + 1, w); s.next()
        while True:
            if s.see("."): s.next(); s.next()
            elif s.see(":"): s.next(); s.next()
            elif s.see("["): s.next(); s.expr(); s.need("]")
            elif s.see("("):
                s.next()
                if not s.see(")"): s.exprs()
                s.need(")")
            elif s.see("{"): s.table()
            elif s.t[s.i][0] == "str": s.next()
            else: return
    def table(s):
        s.need("{")
        while not s.see("}"):
            n = s.open("field")
            if s.see("["): s.next(); a = s.t[s.i]; s.expr(); s.need("]"); s.need("="); n.key = a[1].strip("\"'")
            elif s.t[s.i][0] == "name" and s.t[s.i + 1][1] == "=" and s.t[s.i + 1][0] == "op": n.key = s.next()[1]; s.next()
            n.word = "{" if s.see("{") else s.t[s.i][1] if s.t[s.i][0] == "str" else ""; s.expr()
            if s.see(",", ";"): s.next()
            s.close(n)
        s.next()


def parse(text):
    p = Parser(text); root = p.up = Node("chunk", 0, None); p.block(); assert p.t[p.i][0] == "end", "line %d" % (text.count("\n", 0, p.t[p.i][2]) + 1); root.b = len(text); return root


def cut(text, nodes):
    """the text without these; what stood alone on its lines takes the lines, and the comment right above it, along"""
    spans = []
    for n in nodes:
        a, b = n.a, n.b; line = text.rfind("\n", 0, a) + 1; m = re.compile(r"[ \t]*(--(?!\[=*\[)[^\n]*)?(\n|$)").match(text, b)
        if not text[line:a].strip() and m:
            a, b = line, m.end()
            if n.kind == "stat":
                while True:
                    up = text.rfind("\n", 0, a - 1) + 1
                    if a and re.match(r"[ \t]*--", text[up:a]): a = up
                    else: break
        spans.append((a, b))
    spans.sort(); out, at = [], 0
    for a, b in spans:
        if b <= at: continue
        out.append(text[at:max(a, at)]); at = b
    return "".join(out) + text[at:]
