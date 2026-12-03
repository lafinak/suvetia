"""Klauza (podmet + prísudok = jednoduchá veta) a šablóny zložených súvetí.

Klauza = (pred_kluc, (arg_kluc, ...), kladna: bool)
Každá šablóna vie z klauz urobiť slovenskú vetu aj AISP formuly,
takže očakávaný AISP vzniká konštrukciou, nie ručne.
"""
from .lexikon import PODMET, PRISUDOK, adj_tvar
from . import logika as L


# ---------- klauza → slovenčina ----------

def klauza_sk(kl, ak=False):
    """ak=True: klauza stojí za spojkou 'ak' → kladná spona sa invertuje ('ak je cesta mokrá')."""
    pred, args, kladna = kl
    r = PRISUDOK[pred]
    if r.druh == "nulove":
        return r.tvar if kladna else "ne" + r.tvar
    s = PODMET[args[0]]
    if r.druh in ("spona", "adj"):
        hodnota = r.tvar if r.druh == "spona" else adj_tvar(r.tvar, s.rod)
        if r.doplnok:
            hodnota += f" {r.doplnok} {PODMET[args[1]].akuz}"
        if not kladna:
            return f"{s.nom} nie je {hodnota}"
        return f"je {s.nom} {hodnota}" if ak else f"{s.nom} je {hodnota}"
    # sloveso
    sloveso = r.tvar if kladna else "ne" + r.tvar
    casti = [s.nom]
    if r.zvratne:
        casti.append("sa")
    casti.append(sloveso)
    if r.doplnok:
        casti.append(r.doplnok)
    if r.arita == 2:
        casti.append(PODMET[args[1]].akuz)
    return " ".join(casti)


def klauza_elipsa(kl):
    """Klauza bez podmetu a predmetu, ktoré sa doplnia z predchádzajúcej klauzy s rovnakým
    prísudkom: 'ak nepodpíše', 'ak nie je platná', 'ak neprší'."""
    pred, args, kladna = kl
    r = PRISUDOK[pred]
    if r.druh == "nulove":
        return r.tvar if kladna else "ne" + r.tvar
    if r.druh in ("spona", "adj"):
        hodnota = r.tvar if r.druh == "spona" else adj_tvar(r.tvar, PODMET[args[0]].rod)
        return f"je {hodnota}" if kladna else f"nie je {hodnota}"
    sloveso = r.tvar if kladna else "ne" + r.tvar
    casti = (["sa"] if r.zvratne else []) + [sloveso] + ([r.doplnok] if r.doplnok else [])
    return " ".join(casti)


def klauza_f(kl):
    pred, args, kladna = kl
    f = L.atom(pred, args)
    return f if kladna else L.neg(f)


def velke(s):
    return s[0].upper() + s[1:]


# ---------- šablóny ----------
# n = počet rôznych klauz; sk(k) → veta; f(F) → zoznam formúl (F = formuly klauz); blok = AISP blok

def _sk(k, i, ak=False):
    return klauza_sk(k[i], ak)


SABLONY = {
    "T01_ak": dict(
        n=2, typ="podraďovacie (podmienka)", vzor="Ak A, B.",
        sk=lambda k: f"Ak {_sk(k,0,1)}, {_sk(k,1)}.",
        f=lambda F: [L.impl(F[0], F[1])], blok="Rules"),
    "T02_ak_a": dict(
        n=3, typ="podmienka s konjunkciou", vzor="Ak A a B, C.",
        sk=lambda k: f"Ak {_sk(k,0,1)} a {_sk(k,1)}, {_sk(k,2)}.",
        f=lambda F: [L.impl(L.a(F[0], F[1]), F[2])], blok="Rules"),
    "T03_ak_alebo": dict(
        n=3, typ="podmienka s disjunkciou", vzor="Ak A alebo B, C.",
        sk=lambda k: f"Ak {_sk(k,0,1)} alebo {_sk(k,1)}, {_sk(k,2)}.",
        f=lambda F: [L.impl(L.alebo(F[0], F[1]), F[2])], blok="Rules"),
    "T04_inak": dict(
        n=3, typ="match 2 (ak–inak)", vzor="Ak A, B; inak C.",
        sk=lambda k: f"Ak {_sk(k,0,1)}, {_sk(k,1)}; inak {_sk(k,2)}.",
        f=lambda F: [L.impl(F[0], F[1]), L.impl(L.neg(F[0]), F[2])], blok="Match"),
    "T05_match3": dict(
        n=5, typ="match 3 (ak–ak–inak)", vzor="Ak A, X; ak B, Y; inak Z.",
        sk=lambda k: f"Ak {_sk(k,0,1)}, {_sk(k,1)}; ak {_sk(k,2,1)}, {_sk(k,3)}; inak {_sk(k,4)}.",
        f=lambda F: [L.impl(F[0], F[1]),
                     L.impl(L.a(L.neg(F[0]), F[2]), F[3]),
                     L.impl(L.a(L.neg(F[0]), L.neg(F[2])), F[4])], blok="Match"),
    "T13_ak_ak": dict(
        n=4, typ="match 2 (ak–ak nie, s elipsou)", vzor="Ak A, B; ak nie-A, C.",
        sk=lambda k: f"Ak {_sk(k,0,1)}, {_sk(k,1)}; ak {klauza_elipsa(k[2])}, {_sk(k,3)}.",
        f=lambda F: [L.impl(F[0], F[1]), L.impl(F[2], F[3])], blok="Match"),
    "T06_a": dict(
        n=2, typ="priraďovacie zlučovacie", vzor="A a B.",
        sk=lambda k: f"{velke(_sk(k,0))} a {_sk(k,1)}.",
        f=lambda F: [L.a(F[0], F[1])], blok="Rules"),
    "T07_alebo": dict(
        n=2, typ="priraďovacie vylučovacie", vzor="A alebo B.",
        sk=lambda k: f"{velke(_sk(k,0))} alebo {_sk(k,1)}.",
        f=lambda F: [L.alebo(F[0], F[1])], blok="Rules"),
    "T08_ale": dict(
        n=2, typ="priraďovacie odporovacie", vzor="A, ale B.",
        sk=lambda k: f"{velke(_sk(k,0))}, ale {_sk(k,1)}.",
        f=lambda F: [L.a(F[0], F[1])], blok="Rules"),
    "T09_retaz": dict(
        n=3, typ="reťaz implikácií", vzor="Ak A, B, a ak B, C.",
        sk=lambda k: f"Ak {_sk(k,0,1)}, {_sk(k,1)}, a ak {_sk(k,1,1)}, {_sk(k,2)}.",
        f=lambda F: [L.impl(F[0], F[1]), L.impl(F[1], F[2])], blok="Rules"),
    "T10_ak_za": dict(
        n=2, typ="podmienka za hlavnou vetou", vzor="B, ak A.",
        sk=lambda k: f"{velke(_sk(k,1))}, ak {_sk(k,0,1)}.",
        f=lambda F: [L.impl(F[0], F[1])], blok="Rules"),
    "T11_iba_ak": dict(
        n=2, typ="nutná podmienka", vzor="B, iba ak A.",
        sk=lambda k: f"{velke(_sk(k,1))}, iba ak {_sk(k,0,1)}.",
        f=lambda F: [L.impl(F[1], F[0])], blok="Rules"),
    "T12_ak_oboje": dict(
        n=3, typ="podmienka s dvoma následkami", vzor="Ak A, B a C.",
        sk=lambda k: f"Ak {_sk(k,0,1)}, {_sk(k,1)} a {_sk(k,2)}.",
        f=lambda F: [L.impl(F[0], L.a(F[1], F[2]))], blok="Rules"),
}


def postav(sablona, klauzy):
    """→ (slovenská veta, [AISP riadky], blok)"""
    s = SABLONY[sablona]
    F = [klauza_f(k) for k in klauzy]
    return s["sk"](klauzy), [L.aisp(f) for f in s["f"](F)], s["blok"]


def domeny_klauz(klauzy):
    d = set()
    for pred, args, _ in klauzy:
        d.add(pred.split(":")[0])
        d.update(x.split(":")[0] for x in args)
    return sorted(d)
