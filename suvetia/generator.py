"""Generátor zložených súvetí.

python3 -m suvetia.generator --pocet 1000000 --seed 42 --vystup data/

Každé súvetie: slovenská veta + AISP riadky vzniknuté konštrukciou.
Každá z 12 šablón má rovnaký podiel. V rámci šablóny sa strieda veta v jednej doméne
(všetky prísudky aj podmety z jednej domény) a veta naprieč doménami, kým v jednej doméne
nedôjdu nové kombinácie. Typy (sorty) zaručujú, že klauzy sú typovo správne.
"""
import argparse
import gzip
import itertools
import json
import pathlib
import random
from collections import Counter

from .lexikon import PRISUDKY, povolene_podmety
from .sablony import SABLONY, postav, domeny_klauz


def vsetky_atomy():
    """Všetky typovo správne (predikát, argumenty). Rovnaký argument dvakrát nepovolíme."""
    out = []
    for r in PRISUDKY:
        moznosti = [povolene_podmety(a) for a in r.argumenty]
        for args in itertools.product(*moznosti):
            if len(set(args)) == len(args):
                out.append((r.kluc, args))
    return out


def domeny_atomu(at):
    return {at[0].split(":")[0]} | {x.split(":")[0] for x in at[1]}


class Generator:
    def __init__(self, seed=42):
        self.rnd = random.Random(seed)
        self.atomy = vsetky_atomy()
        self.podla_domeny = {}
        for at in self.atomy:
            d = domeny_atomu(at)
            if len(d) == 1:
                self.podla_domeny.setdefault(next(iter(d)), []).append(at)
        self.sablony = list(SABLONY)

    def _klauzy(self, pool, n):
        ats = self.rnd.sample(pool, n)
        return [(p, a, self.rnd.random() < 0.65) for p, a in ats]  # 65 % kladných klauz

    def jedna(self, sab, jedna_domena):
        n = SABLONY[sab]["n"]
        elipsa = sab == "T13_ak_ak"            # 3. klauza = negácia 1. (vynechaný podmet)
        m = n - 1 if elipsa else n
        while True:
            if jedna_domena:
                dom = self.rnd.choice([d for d, p in self.podla_domeny.items() if len(p) >= m])
                kl = self._klauzy(self.podla_domeny[dom], m)
            else:
                kl = self._klauzy(self.atomy, m)
            if elipsa:
                p, a, k = kl[0]
                kl = [kl[0], kl[1], (p, a, not k), kl[2]]
                # elipsa sa doplní z 1. klauzy len ak B nemá rovnaký prísudok
                if kl[1][0] == p:
                    continue
            if jedna_domena or len(domeny_klauz(kl)) > 1:
                return kl

    def generuj(self, pocet, max_pokusov=200):
        """Šablóny idú dookola (každá má 1/12). V rámci šablóny sa striedajú vety v jednej doméne
        a naprieč doménami; keď v jednej doméne pre šablónu nové kombinácie dôjdu
        (max_pokusov opakovaní za sebou), zvyšok šablóny sa doplní naprieč doménami."""
        videne = set()
        vycerpane = set()
        for i in range(pocet):
            sab = self.sablony[i % len(self.sablony)]
            jedna = (i // len(self.sablony)) % 2 == 0 and sab not in vycerpane
            while True:
                pokusy = max_pokusov if jedna else 10**9
                for _ in range(pokusy):
                    kl = self.jedna(sab, jedna)
                    sk, riadky, blok = postav(sab, kl)
                    if sk not in videne:
                        break
                else:
                    vycerpane.add(sab)
                    jedna = False
                    continue
                break
            videne.add(sk)
            yield {
                "id": f"S{i + 1:07d}", "sk": sk, "aisp": riadky, "blok": blok, "sablona": sab,
                "domeny": domeny_klauz(kl), "jedna_domena": jedna,
                "klauzy": [[p, list(a), k] for p, a, k in kl],
            }
        self.vycerpane = sorted(vycerpane)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pocet", type=int, default=1_000_000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--na_subor", type=int, default=100_000)
    ap.add_argument("--vystup", default="data")
    args = ap.parse_args()

    out = pathlib.Path(args.vystup)
    out.mkdir(parents=True, exist_ok=True)
    g = Generator(args.seed)
    stat = {"sablona": Counter(), "jedna_domena": Counter(), "pocet_domen": Counter(), "domena": Counter()}
    f = None
    for i, rec in enumerate(g.generuj(args.pocet)):
        if i % args.na_subor == 0:
            if f:
                f.close()
            f = gzip.open(out / f"suvetia_{i // args.na_subor:03d}.jsonl.gz", "wt", encoding="utf-8")
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        stat["sablona"][rec["sablona"]] += 1
        stat["jedna_domena"][str(rec["jedna_domena"])] += 1
        stat["pocet_domen"][len(rec["domeny"])] += 1
        for d in rec["domeny"]:
            stat["domena"][d] += 1
    f.close()
    meta = {"pocet": args.pocet, "seed": args.seed, "typovo_spravnych_atomov": len(g.atomy),
            "jedna_domena_vycerpana_pre": g.vycerpane,
            "atomov_v_jednej_domene": {d: len(p) for d, p in sorted(g.podla_domeny.items())},
            **{k: dict(sorted(v.items(), key=lambda x: str(x[0]))) for k, v in stat.items()}}
    (out / "statistika.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
