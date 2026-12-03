"""Negatívne testy: zámerne pokazené AISP a slovenské vety s očakávaným chybovým kódom.

python3 -m suvetia.negativne --zdroj data/suvetia_000.jsonl.gz --na_kod 10000 --vystup data/negativne.jsonl.gz
"""
import argparse
import gzip
import json
import random
import re

from .lexikon import PODMETY, PRISUDOK, KONCOVKA, ma_sortu, povolene_podmety
from .sablony import klauza_sk, velke
from . import logika as L

AISP_KODY = ("⊘-arity", "⊘-sort", "⊘-lex", "⊘-impl", "⊘-neg", "⊘-exh", "⊘-disj", "⊘-map")
SK_KODY = ("⊘-zhoda", "⊘-sort", "⊘-lex", "⊘-arity", "⊘-pad", "⊘-cislo")
NEZNAME = ["kocúr", "drak", "bicykel", "hrad", "počítač", "telefón"]


def _formuly(rec):
    return [L.parse_aisp(r) for r in rec["aisp"]]


def _atomy(fs):
    return sorted(set().union(*(L.atomy(f) for f in fs)))


def _zapis(fs):
    return [L.aisp(f) for f in fs]


# ---------- pokazenie AISP (veta ostáva správna) ----------

def m_arity(rec, rnd):
    fs = _formuly(rec)
    kand = [a for a in _atomy(fs) if len(a[2]) >= 1]
    if not kand:
        return None
    at = rnd.choice(kand)
    args = at[2][:-1] if len(at[2]) == 2 else at[2] + (rnd.choice(PODMETY).kluc,)
    return [L.nahrad(f, at, L.atom(at[1], args)) for f in fs]


def m_sort(rec, rnd):
    fs = _formuly(rec)
    kand = [a for a in _atomy(fs) if len(a[2]) >= 1]
    if not kand:
        return None
    at = rnd.choice(kand)
    i = rnd.randrange(len(at[2]))
    povolene = PRISUDOK[at[1]].argumenty[i]
    zle = [p.kluc for p in PODMETY if not ma_sortu(p.kluc, povolene)]
    args = list(at[2])
    args[i] = rnd.choice(zle)
    return [L.nahrad(f, at, L.atom(at[1], args)) for f in fs]


def m_lex(rec, rnd):
    fs = _formuly(rec)
    at = rnd.choice(_atomy(fs))
    if at[2] and rnd.random() < 0.5:
        args = list(at[2])
        i = rnd.randrange(len(args))
        args[i] = args[i].split(":")[0] + ":" + rnd.choice(NEZNAME)
        nove = L.atom(at[1], args)
    else:
        nove = L.atom(at[1] + "X", at[2])
    return [L.nahrad(f, at, nove) for f in fs]


def m_impl(rec, rnd):
    if rec["sablona"] not in ("T01_ak", "T10_ak_za", "T11_iba_ak", "T02_ak_a", "T12_ak_oboje"):
        return None
    f = _formuly(rec)[0]
    return [L.impl(f[2], f[1])]


def m_neg(rec, rnd):
    fs = _formuly(rec)
    at = rnd.choice(_atomy(fs))
    return [L.nahrad(f, at, L.neg(at)) for f in fs]


def m_exh(rec, rnd):
    if rec["blok"] != "Match":
        return None
    return _formuly(rec)[:-1]


def m_disj(rec, rnd):
    if rec["sablona"] != "T05_match3":
        return None
    fs = _formuly(rec)
    prem = fs[1][1]           # ¬A∧B
    return [fs[0], L.impl(prem[2], fs[1][2]), fs[2]]


def m_map(rec, rnd):
    fs = _formuly(rec)
    ats = _atomy(fs)
    kand = [a for a in ats if a[2]]
    rnd.shuffle(kand)
    for at in kand:
        i = rnd.randrange(len(at[2]))
        ine = [x for x in povolene_podmety(PRISUDOK[at[1]].argumenty[i]) if x not in at[2]]
        rnd.shuffle(ine)
        for x in ine:
            args = list(at[2])
            args[i] = x
            nove = L.atom(at[1], args)
            if nove not in ats:
                return [L.nahrad(f, at, nove) for f in fs]
    return None


AISP_MUT = {"⊘-arity": m_arity, "⊘-sort": m_sort, "⊘-lex": m_lex, "⊘-impl": m_impl,
            "⊘-neg": m_neg, "⊘-exh": m_exh, "⊘-disj": m_disj, "⊘-map": m_map}


# ---------- pokazenie slovenskej vety ----------

def s_zhoda(rec, rnd):
    for pred, args, kladna in rec["klauzy"]:
        r = PRISUDOK[pred]
        if r.druh == "adj":
            dobre = r.tvar + KONCOVKA[next(p for p in PODMETY if p.kluc == args[0]).rod]
            zle = r.tvar + rnd.choice([k for k in KONCOVKA.values() if r.tvar + k != dobre])
            if re.search(rf"\b{dobre}\b", rec["sk"]):
                return re.sub(rf"\b{dobre}\b", zle, rec["sk"], count=1)
    return None


def s_sort(rec, rnd):
    """Jednu klauzu nahradíme typovo nesprávnou (napr. 'server je pikantný')."""
    kl = [tuple([p, tuple(a), k]) for p, a, k in rec["klauzy"]]
    i = rnd.randrange(len(kl))
    pred, args, kladna = kl[i]
    if not args:
        return None
    r = PRISUDOK[pred]
    j = rnd.randrange(len(args))
    zle = [p.kluc for p in PODMETY if not ma_sortu(p.kluc, r.argumenty[j]) and p.kluc not in args]
    nove = list(args)
    nove[j] = rnd.choice(zle)
    stara = klauza_sk(kl[i], True), klauza_sk(kl[i], False)
    nova = klauza_sk((pred, tuple(nove), kladna), True), klauza_sk((pred, tuple(nove), kladna), False)
    sk = rec["sk"]
    for s, n in ((stara[0], nova[0]), (stara[1], nova[1]), (velke(stara[1]), velke(nova[1]))):
        if s in sk:
            return sk.replace(s, n, 1)
    return None


def s_lex(rec, rnd):
    slova = [p.nom for p in PODMETY if re.search(rf"\b{p.nom}\b", rec["sk"].lower())]
    if not slova:
        return None
    w = rnd.choice(slova)
    return re.sub(rf"\b{w}\b", rnd.choice(NEZNAME), rec["sk"], count=1, flags=re.I)


def s_arity(rec, rnd):
    for pred, args, kladna in rec["klauzy"]:
        r = PRISUDOK[pred]
        if r.druh == "sloveso" and r.arita == 2:
            for ak in (True, False):
                cela = klauza_sk((pred, tuple(args), kladna), ak)
                if cela in rec["sk"]:
                    bez = cela.rsplit(" ", 1)[0]
                    return rec["sk"].replace(cela, bez, 1)
    return None


def _vsetky_citania(tvar):
    return [(c, k) for p in PODMETY for (c, k), v in p.tvary.items() if v == tvar]


def s_pad(rec, rnd):
    """Predmet v zlom páde: 'sudca podpíše zmluve' (3./6. pád namiesto 4.)."""
    for pred, args, kladna in rec["klauzy"]:
        r = PRISUDOK[pred]
        if r.arita != 2 or r.druh not in ("sloveso", "adj"):
            continue
        for ak in (True, False):
            cela = klauza_sk((pred, tuple(args), kladna), ak)
            if cela not in rec["sk"]:
                continue
            obj = next(p for p in PODMETY if p.kluc == args[1])
            zle = sorted({v for (c, k), v in obj.tvary.items()
                          if c == "sg" and k != 4 and all(kk != 4 for _, kk in _vsetky_citania(v))})
            if not zle:
                return None
            nova = cela.rsplit(" ", 1)[0] + " " + rnd.choice(zle)
            return rec["sk"].replace(cela, nova, 1)
    return None


def s_cislo(rec, rnd):
    """Podmet v množnom čísle so slovesom v jednotnom: 'sudcovia podpíše zmluvu'."""
    for pred, args, kladna in rec["klauzy"]:
        if not args:
            continue
        p = next(x for x in PODMETY if x.kluc == args[0])
        if re.search(rf"\b{p.nom}\b", rec["sk"], flags=re.I):
            pl = p.tvary[("pl", 1)]
            return re.sub(rf"\b{p.nom}\b", lambda m: pl[0].upper() + pl[1:] if m.group(0)[0].isupper() else pl,
                          rec["sk"], count=1, flags=re.I)
    return None


SK_MUT = {"⊘-zhoda": s_zhoda, "⊘-sort": s_sort, "⊘-lex": s_lex, "⊘-arity": s_arity,
          "⊘-pad": s_pad, "⊘-cislo": s_cislo}


def generuj(zdroj, na_kod, seed=7):
    rnd = random.Random(seed)
    zaznamy = [json.loads(l) for l in gzip.open(zdroj, "rt", encoding="utf-8")]
    rnd.shuffle(zaznamy)
    out, n = [], 0
    for druh, mut in (("aisp", AISP_MUT), ("sk", SK_MUT)):
        for kod, fn in mut.items():
            hotovo = 0
            for rec in zaznamy:
                if hotovo >= na_kod:
                    break
                vysl = fn(rec, rnd)
                if vysl is None:
                    continue
                n += 1
                hotovo += 1
                if druh == "aisp":
                    out.append({"id": f"N{n:07d}", "druh": "aisp", "ocakavane": kod, "zdroj": rec["id"],
                                "sk": rec["sk"], "aisp": _zapis(vysl),
                                "blok": rec["blok"], "aisp_spravne": rec["aisp"]})
                else:
                    out.append({"id": f"N{n:07d}", "druh": "sk", "ocakavane": kod, "zdroj": rec["id"],
                                "sk": vysl, "sk_spravne": rec["sk"]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zdroj", default="data/suvetia_000.jsonl.gz")
    ap.add_argument("--na_kod", type=int, default=10_000)
    ap.add_argument("--vystup", default="data/negativne.jsonl.gz")
    a = ap.parse_args()
    out = generuj(a.zdroj, a.na_kod)
    with gzip.open(a.vystup, "wt", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    from collections import Counter
    print(len(out), Counter((r["druh"], r["ocakavane"]) for r in out))


if __name__ == "__main__":
    main()
