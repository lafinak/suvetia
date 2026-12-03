"""Výroková logika nad atómami z lexikónu + AISP zápis a parser.

Formula = tuple:
  ("atom", pred_kluc, (arg_kluc, ...))
  ("not", f)
  ("and", f, g, ...)  ("or", f, g, ...)
  ("impl", f, g)
"""
import itertools
import re


# ---------- konštrukcia ----------

def atom(pred, args=()):
    return ("atom", pred, tuple(args))


def neg(f):
    """Negácia so zjednodušením ¬¬A = A."""
    return f[1] if f[0] == "not" else ("not", f)


def a(*fs):
    return ("and",) + fs


def alebo(*fs):
    return ("or",) + fs


def impl(f, g):
    return ("impl", f, g)


# ---------- AISP zápis ----------

def _atom_str(f):
    _, pred, args = f
    return pred if not args else f"{pred}({','.join(args)})"


def aisp(f, _vnutri=False):
    op = f[0]
    if op == "atom":
        return _atom_str(f)
    if op == "not":
        inner = f[1]
        s = aisp(inner, True)
        return "¬" + (s if inner[0] in ("atom", "not") else f"({aisp(inner)})")
    if op in ("and", "or"):
        sym = "∧" if op == "and" else "∨"
        parts = []
        for g in f[1:]:
            s = aisp(g, True)
            parts.append(f"({s})" if g[0] in ("or", "and", "impl") and g[0] != op else s)
        s = sym.join(parts)
        return s
    if op == "impl":
        l, r = f[1], f[2]
        ls = aisp(l, True)
        rs = aisp(r, True)
        if l[0] == "impl":
            ls = f"({ls})"
        if r[0] == "impl":
            rs = f"({rs})"
        return f"{ls}⇒{rs}"
    raise ValueError(f)


# ---------- AISP parser ----------

_TOK = re.compile(r"\s*(⇒|∧|∨|¬|\(|\)|,|[A-Za-zÀ-ž_][\wÀ-ž]*:[\wÀ-ž]+|\S)")


class AispChyba(ValueError):
    pass


def tokeny(s):
    out, pos = [], 0
    s = s.strip()
    while pos < len(s):
        m = _TOK.match(s, pos)
        if not m:
            raise AispChyba(f"neznámy znak na pozícii {pos}")
        out.append(m.group(1))
        pos = m.end()
    return out


def parse_aisp(s):
    t = tokeny(s)
    i = 0

    def peek():
        return t[i] if i < len(t) else None

    def eat(x=None):
        nonlocal i
        tok = peek()
        if tok is None or (x is not None and tok != x):
            raise AispChyba(f"očakávané {x!r}, je {tok!r}")
        i += 1
        return tok

    def p_impl():
        l = p_or()
        if peek() == "⇒":
            eat()
            return ("impl", l, p_impl())
        return l

    def p_or():
        xs = [p_and()]
        while peek() == "∨":
            eat()
            xs.append(p_and())
        return xs[0] if len(xs) == 1 else ("or",) + tuple(xs)

    def p_and():
        xs = [p_un()]
        while peek() == "∧":
            eat()
            xs.append(p_un())
        return xs[0] if len(xs) == 1 else ("and",) + tuple(xs)

    def p_un():
        tok = peek()
        if tok == "¬":
            eat()
            return ("not", p_un())
        if tok == "(":
            eat()
            f = p_impl()
            eat(")")
            return f
        if tok is None or ":" not in tok:
            raise AispChyba(f"očakávaný predikát, je {tok!r}")
        eat()
        args = []
        if peek() == "(":
            eat()
            args.append(eat())
            while peek() == ",":
                eat()
                args.append(eat())
            eat(")")
        for x in args:
            if ":" not in x:
                raise AispChyba(f"argument bez domény: {x!r}")
        return ("atom", tok, tuple(args))

    f = p_impl()
    if i != len(t):
        raise AispChyba(f"zvyšok za výrazom: {t[i:]}")
    return f


# ---------- sémantika ----------

def atomy(f, acc=None):
    acc = set() if acc is None else acc
    if f[0] == "atom":
        acc.add(f)
    else:
        for g in f[1:]:
            atomy(g, acc)
    return acc


def eval_f(f, v):
    op = f[0]
    if op == "atom":
        return v[f]
    if op == "not":
        return not eval_f(f[1], v)
    if op == "and":
        return all(eval_f(g, v) for g in f[1:])
    if op == "or":
        return any(eval_f(g, v) for g in f[1:])
    if op == "impl":
        return (not eval_f(f[1], v)) or eval_f(f[2], v)
    raise ValueError(f)


def ohodnotenia(ats):
    ats = sorted(ats)
    for bits in itertools.product((False, True), repeat=len(ats)):
        yield dict(zip(ats, bits))


def ekvivalentne(fs, gs):
    """Sú konjunkcie dvoch zoznamov formúl logicky ekvivalentné?"""
    ats = set()
    for f in list(fs) + list(gs):
        atomy(f, ats)
    for v in ohodnotenia(ats):
        if all(eval_f(f, v) for f in fs) != all(eval_f(g, v) for g in gs):
            return False
    return True


def splnitelna(f):
    return any(eval_f(f, v) for v in ohodnotenia(atomy(f)))


def tautologia(f):
    return all(eval_f(f, v) for v in ohodnotenia(atomy(f)))


def nahrad(f, stary, novy):
    """Nahradí každý výskyt atómu `stary` formulou `novy`."""
    if f == stary:
        return novy
    if f[0] == "atom":
        return f
    return (f[0],) + tuple(nahrad(g, stary, novy) for g in f[1:])
