"""F4b: sémantická validácia AISP súvetia.

Vnútorné kontroly (stačí AISP + lexikón):
  ⊘-syntax  riadok sa nedá rozobrať
  ⊘-lex     neznámy predikát alebo term
  ⊘-arity   počet argumentov ≠ arita
  ⊘-sort    argument zlého typu
  ⊘-disj    v bloku Match platia dve premisy naraz
  ⊘-exh     v bloku Match žiadna premisa nepokryje niektorý prípad
Porovnávacie kontroly (treba aj slovenskú vetu, prejde cez F2):
  ⊘-impl    obrátený smer implikácie
  ⊘-neg     chýbajúca / navyše negácia
  ⊘-map     iný predikát alebo argument, než hovorí veta
  ⊘-sem     iný význam (nezaradené vyššie)

python3 -m suvetia.f4b subor.aisp [--sk "veta"]
"""
import argparse
import itertools
import re
import sys

from .lexikon import PODMET, PRISUDOK, ma_sortu
from . import logika as L

VNUTORNE = ("⊘-syntax", "⊘-lex", "⊘-arity", "⊘-sort", "⊘-disj", "⊘-exh")
POROVNAVACIE = ("⊘-impl", "⊘-neg", "⊘-map", "⊘-sem")


def _kontrola_atomu(f, chyby):
    for at in L.atomy(f):
        _, pred, args = at
        if pred not in PRISUDOK:
            chyby.append(("⊘-lex", f"neznámy predikát {pred}"))
            continue
        r = PRISUDOK[pred]
        if len(args) != r.arita:
            chyby.append(("⊘-arity", f"{pred} má aritu {r.arita}, použitý s {len(args)}"))
            continue
        for i, (x, povolene) in enumerate(zip(args, r.argumenty)):
            if x not in PODMET:
                chyby.append(("⊘-lex", f"neznámy term {x}"))
            elif not ma_sortu(x, povolene):
                chyby.append(("⊘-sort", f"{pred}: argument {i + 1} {x} nie je {'∪'.join(povolene)}"))


def kontrola_match(formuly, chyby):
    premisy = []
    for f in formuly:
        if f[0] != "impl":
            chyby.append(("⊘-syntax", "v bloku Match musí byť každý riadok implikácia"))
            return
        premisy.append(f[1])
    for (i, p), (j, q) in itertools.combinations(enumerate(premisy, 1), 2):
        if L.splnitelna(L.a(p, q)):
            chyby.append(("⊘-disj", f"vetvy {i} a {j} môžu platiť naraz"))
    if not L.tautologia(L.alebo(*premisy) if len(premisy) > 1 else premisy[0]):
        chyby.append(("⊘-exh", "vetvy nepokrývajú všetky prípady"))


def vnutorne(riadky, blok="Rules"):
    """→ (formuly, chyby)"""
    chyby, formuly = [], []
    for r in riadky:
        try:
            f = L.parse_aisp(r)
        except L.AispChyba as e:
            chyby.append(("⊘-syntax", f"{r}: {e}"))
            continue
        formuly.append(f)
        _kontrola_atomu(f, chyby)
    if blok == "Match" and formuly and not chyby:
        kontrola_match(formuly, chyby)
    return formuly, chyby


def _otoc_implikacie(fs):
    """Všetky varianty, kde je v jednom riadku otočená implikácia."""
    for i, f in enumerate(fs):
        if f[0] == "impl":
            yield fs[:i] + [L.impl(f[2], f[1])] + fs[i + 1:]


def _zneguj_atom(fs, ats):
    for at in ats:
        yield [L.nahrad(f, at, L.neg(at)) for f in fs]


def porovnavacie(formuly, veta):
    """Porovná AISP s významom slovenskej vety (cez F2)."""
    from .f2_parser import sk_na_formuly, Chyba
    try:
        _, ocak, _ = sk_na_formuly(veta)
    except Chyba as e:
        return [(e.kod, f"veta: {e}")]
    if L.ekvivalentne(formuly, ocak):
        return []
    a_ats = set().union(*(L.atomy(f) for f in formuly)) if formuly else set()
    o_ats = set().union(*(L.atomy(f) for f in ocak))
    if a_ats != o_ats:
        navyse = sorted(L.aisp(x) for x in a_ats - o_ats)
        chyba = sorted(L.aisp(x) for x in o_ats - a_ats)
        return [("⊘-map", f"navyše {navyse}, chýba {chyba}")]
    for var in _otoc_implikacie(formuly):
        if L.ekvivalentne(var, ocak):
            return [("⊘-impl", "obrátený smer implikácie")]
    for var in _zneguj_atom(formuly, sorted(a_ats)):
        if L.ekvivalentne(var, ocak):
            return [("⊘-neg", "chýbajúca alebo navyše negácia")]
    return [("⊘-sem", "význam sa nezhoduje s vetou")]


def skontroluj(riadky, blok="Rules", veta=None):
    formuly, chyby = vnutorne(riadky, blok)
    if veta is not None and not chyby:
        chyby += porovnavacie(formuly, veta)
    return chyby


def evidence(chyby, vety_kontrolovane):
    """R4: ⟦Ε⟧ sa prepočíta z výsledku F4b, nič nie je napevno."""
    kody = VNUTORNE + (POROVNAVACIE if vety_kontrolovane else ())
    zlyhane = {k for k, _ in chyby}
    preslo = sum(k not in zlyhane for k in kody)
    phi = round(100 * preslo / len(kody))
    if chyby:
        return f"⟦Ε⟧⟨φ≜{phi};τ≜⊘;⊢⊥;f4b≜{preslo}/{len(kody)};chyby≜{{{','.join(sorted(zlyhane))}}}⟩"
    return f"⟦Ε⟧⟨φ≜100;τ≜◊⁺⁺;⊢f4b;f4b≜{preslo}/{len(kody)};∎⟩"


# ---------- celý AISP dokument ----------

def dokument(riadky, blok, veta=None, nazov="suvetie", datum="2026-12-03", chyby=None):
    if chyby is None:
        chyby = skontroluj(riadky, blok, veta)
    domeny = sorted({x.split(":")[0] for x in re.findall(r"[a-z]+:[\wÀ-ž]+", " ".join(riadky))})
    telo = "\n".join(f"  {r}" for r in riadky)
    komentar = f";; {veta}\n" if veta else ""
    return f"""𝔸5.1.{nazov}@{datum}
γ≔suvetia.{'+'.join(domeny) or 'nic'}
ρ≔⟨lexikon@0.1.0⟩
{komentar}
⟦Ω:Meta⟧{{
  domain≜{'+'.join(domeny) or 'nic'}
  lex_version≜0.1.0
  ∀D∈AISP:Ambig(D)<0.02
}}

⟦Σ:Types⟧{{
  ;; typy a signatúry predikátov: lexikon/lexikon.aisp
  Lex≜lexikon@0.1.0
}}

⟦Γ:{blok}⟧{{
{telo}
}}

⟦Λ:Funcs⟧{{
  plati≜λv.∀r∈⟦Γ:{blok}⟧:v⊨r
}}

{evidence(chyby, veta is not None)}
"""


_BLOK = re.compile(r"⟦Γ:(\w+)⟧\{(.*?)\n\}", re.S)


def nacitaj_dokument(text):
    m = _BLOK.search(text)
    if not m:
        raise ValueError("dokument nemá blok ⟦Γ:…⟧")
    riadky = [r.strip() for r in m.group(2).splitlines()
              if r.strip() and not r.strip().startswith(";;")]
    return riadky, m.group(1)


def main():
    ap = argparse.ArgumentParser(description="F4b sémantická validácia AISP")
    ap.add_argument("subor", help="AISP dokument ('-' = stdin)")
    ap.add_argument("--sk", help="slovenská veta na porovnanie")
    a = ap.parse_args()
    text = sys.stdin.read() if a.subor == "-" else open(a.subor, encoding="utf-8").read()
    riadky, blok = nacitaj_dokument(text)
    chyby = skontroluj(riadky, blok, a.sk)
    if not chyby:
        print(f"✓ F4b OK ({len(riadky)} pravidiel, blok {blok}{', zhoda s vetou' if a.sk else ''})")
    for k, m in chyby:
        print(f"✗ {k}  {m}")
    print(evidence(chyby, a.sk is not None))
    sys.exit(1 if chyby else 0)


if __name__ == "__main__":
    main()
