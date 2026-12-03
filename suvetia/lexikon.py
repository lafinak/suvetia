"""Typovaný lexikón: 30 podmetov × 30 prísudkov v 10 doménach.

Jediný zdroj pravdy. `python3 -m suvetia.lexikon` z neho vygeneruje
`lexikon/lexikon.aisp` (AISP ⟦Σ:Types⟧) a `lexikon/lexikon.json`.
"""
from dataclasses import dataclass, field
import json
import pathlib

DOMENY = {
    "biz": "business", "met": "meteorológia", "edu": "vzdelávanie", "tra": "doprava",
    "med": "medicína", "law": "právo", "it": "IT", "gas": "gastronómia",
    "spo": "šport", "nat": "príroda",
}


@dataclass(frozen=True)
class Podmet:
    domena: str
    nom: str          # 1. pád (kto? čo?)
    akuz: str         # 4. pád (koho? čo?)
    rod: str          # "m" | "ž" | "s"
    sorty: tuple      # typy, do ktorých patrí

    @property
    def kluc(self):
        return f"{self.domena}:{self.nom}"


@dataclass(frozen=True)
class Prisudok:
    domena: str
    symbol: str       # AISP predikát
    druh: str         # "adj" | "spona" | "sloveso" | "nulove"
    tvar: str         # adj: kmeň (mokr); spona: "VIP"; sloveso: "podpíše"; nulove: "prší"
    argumenty: tuple = ()     # pre každý argument tuple povolených sort
    zvratne: bool = False     # "sa zlomí"
    doplnok: str = ""         # sloveso: pevný objekt ("zľavu"); adj: predložka pred 2. arg ("na")

    @property
    def kluc(self):
        return f"{self.domena}:{self.symbol}"

    @property
    def arita(self):
        return len(self.argumenty)


SORTY = ["Osoba", "Dokument", "Počasie", "Vozidlo", "Miesto", "Liek", "Systém",
         "Jedlo", "Udalosť", "Skupina", "Rastlina", "Súťaž"]

P = Podmet
PODMETY = [
    P("biz", "zákazník", "zákazníka", "m", ("Osoba",)),
    P("biz", "objednávka", "objednávku", "ž", ("Dokument",)),
    P("biz", "faktúra", "faktúru", "ž", ("Dokument",)),
    P("met", "dážď", "dážď", "m", ("Počasie",)),
    P("met", "sneh", "sneh", "m", ("Počasie",)),
    P("met", "vietor", "vietor", "m", ("Počasie",)),
    P("edu", "učiteľ", "učiteľa", "m", ("Osoba",)),
    P("edu", "študent", "študenta", "m", ("Osoba",)),
    P("edu", "skúška", "skúšku", "ž", ("Udalosť",)),
    P("tra", "auto", "auto", "s", ("Vozidlo",)),
    P("tra", "vlak", "vlak", "m", ("Vozidlo",)),
    P("tra", "cesta", "cestu", "ž", ("Miesto",)),
    P("med", "pacient", "pacienta", "m", ("Osoba",)),
    P("med", "liek", "liek", "m", ("Liek",)),
    P("med", "diagnóza", "diagnózu", "ž", ("Dokument",)),
    P("law", "sudca", "sudcu", "m", ("Osoba",)),
    P("law", "zmluva", "zmluvu", "ž", ("Dokument",)),
    P("law", "žaloba", "žalobu", "ž", ("Dokument", "Súťaž")),
    P("it", "server", "server", "m", ("Systém",)),
    P("it", "databáza", "databázu", "ž", ("Systém",)),
    P("it", "používateľ", "používateľa", "m", ("Osoba",)),
    P("gas", "kuchár", "kuchára", "m", ("Osoba",)),
    P("gas", "jedlo", "jedlo", "s", ("Jedlo",)),
    P("gas", "recept", "recept", "m", ("Dokument",)),
    P("spo", "hráč", "hráča", "m", ("Osoba",)),
    P("spo", "zápas", "zápas", "m", ("Udalosť", "Súťaž")),
    P("spo", "tím", "tím", "m", ("Skupina",)),
    P("nat", "strom", "strom", "m", ("Rastlina",)),
    P("nat", "rieka", "rieku", "ž", ("Miesto",)),
    P("nat", "vetva", "vetvu", "ž", ("Rastlina",)),
]

R = Prisudok
OSOBA = ("Osoba",)
PRISUDKY = [
    R("biz", "VIP", "spona", "VIP", (OSOBA,)),
    R("biz", "Zľava", "sloveso", "dostane", (OSOBA,), doplnok="zľavu"),
    R("biz", "Zaplatená", "adj", "zaplaten", (("Dokument",),)),
    R("met", "Prší", "nulove", "prší"),
    R("met", "Mokrá", "adj", "mokr", (("Miesto", "Vozidlo", "Rastlina", "Počasie", "Osoba"),)),
    R("met", "KlesáTeplota", "nulove", "klesá teplota"),
    R("edu", "Učí", "sloveso", "učí", (OSOBA, OSOBA)),
    R("edu", "Hodnotený", "adj", "hodnoten", (("Osoba", "Udalosť"),)),
    R("edu", "Pripravený", "adj", "pripraven", (("Osoba", "Jedlo", "Udalosť", "Systém", "Vozidlo", "Skupina"),)),
    R("tra", "Stojí", "sloveso", "stojí", (("Vozidlo", "Osoba", "Systém"),)),
    R("tra", "Preplnená", "adj", "preplnen", (("Miesto", "Vozidlo", "Systém"),)),
    R("tra", "Zlomí", "sloveso", "zlomí", (("Rastlina",),), zvratne=True),
    R("med", "Berie", "sloveso", "berie", (OSOBA, ("Liek",))),
    R("med", "Alergický", "adj", "alergick", (OSOBA, ("Liek", "Jedlo")), doplnok="na"),
    R("med", "Diagnostikovaný", "adj", "diagnostikovan", (OSOBA,)),
    R("law", "Podpíše", "sloveso", "podpíše", (OSOBA, ("Dokument",))),
    R("law", "Platná", "adj", "platn", (("Dokument",),)),
    R("law", "Zamietne", "sloveso", "zamietne", (OSOBA, ("Dokument",))),
    R("it", "Beží", "sloveso", "beží", (("Systém", "Vozidlo", "Osoba"),)),
    R("it", "Dostupná", "adj", "dostupn", (("Systém", "Osoba", "Liek", "Jedlo"),)),
    R("it", "Odpovie", "sloveso", "odpovie", (("Systém", "Osoba"),)),
    R("gas", "Pripraví", "sloveso", "pripraví", (OSOBA, ("Jedlo", "Udalosť", "Dokument", "Liek"))),
    R("gas", "Pikantné", "adj", "pikantn", (("Jedlo",),)),
    R("gas", "Obsahuje", "sloveso", "obsahuje", (("Jedlo", "Dokument", "Systém"), ("Liek", "Jedlo", "Dokument"))),
    R("spo", "Vyhrá", "sloveso", "vyhrá", (("Osoba", "Skupina"), ("Súťaž",))),
    R("spo", "Unavený", "adj", "unaven", (("Osoba", "Skupina"),)),
    R("spo", "Skóruje", "sloveso", "skóruje", (("Osoba", "Skupina"),)),
    R("nat", "Rastie", "sloveso", "rastie", (("Rastlina",),)),
    R("nat", "Vysychá", "sloveso", "vysychá", (("Miesto", "Rastlina"),)),
    R("nat", "Ohne", "sloveso", "ohne", (("Rastlina",),), zvratne=True),
]

PODMET = {p.kluc: p for p in PODMETY}
PRISUDOK = {r.kluc: r for r in PRISUDKY}
KONCOVKA = {"m": "ý", "ž": "á", "s": "é"}
# kmene končiace na -ck- majú v m. rode -ý → "alergický" (rovnaké pravidlo, len pre úplnosť)

assert len(PODMETY) == 30 and len(PRISUDKY) == 30
assert len(PODMET) == 30 and len(PRISUDOK) == 30


def ma_sortu(podmet_kluc, povolene):
    return any(s in povolene for s in PODMET[podmet_kluc].sorty)


def povolene_podmety(povolene):
    return [p.kluc for p in PODMETY if any(s in povolene for s in p.sorty)]


def adj_tvar(kmen, rod):
    return kmen + KONCOVKA[rod]


# ---------- export ----------

def _sorta_aisp(povolene):
    return povolene[0] if len(povolene) == 1 else "(" + "∪".join(povolene) + ")"


def lexikon_aisp(datum="2026-12-03"):
    sorty = []
    for s in SORTY:
        cleny = [p.kluc for p in PODMETY if s in p.sorty]
        sorty.append(f"  {s}≜{{{','.join(cleny)}}}")
    pred = []
    for r in PRISUDKY:
        if r.arita == 0:
            sig = "𝔹"
        else:
            sig = "×".join(_sorta_aisp(a) for a in r.argumenty) + "→𝔹"
        pred.append(f"  {r.kluc}:{sig}")
    return f"""𝔸5.1.lexikon@{datum}
γ≔lex.suvetia
ρ≔⟨lexikon,typy,predikaty⟩

⟦Ω:Meta⟧{{
  domain≜lex
  lex_version≜0.1.0
  ∀p∈Predikáty:arita(p)≡|argumenty(p)|
  ∀D∈AISP:Ambig(D)<0.02
}}

⟦Σ:Types⟧{{
{chr(10).join(sorty)}
{chr(10).join(pred)}
}}

⟦Γ:Rules⟧{{
  ∀p∈Predikáty,∀i∈1..arita(p):arg(p,i)∈sorta(p,i)
}}

⟦Λ:Funcs⟧{{
  arita≜λp.|argumenty(p)|
}}

⟦Ε⟧⟨δ≜0.80;φ≜100;τ≜◊⁺⁺;⊢valid;∎⟩
"""


def lexikon_json():
    return {
        "verzia": "0.1.0",
        "domeny": DOMENY,
        "sorty": SORTY,
        "podmety": [dict(kluc=p.kluc, domena=p.domena, nom=p.nom, akuz=p.akuz, rod=p.rod, sorty=list(p.sorty))
                    for p in PODMETY],
        "prisudky": [dict(kluc=r.kluc, domena=r.domena, symbol=r.symbol, druh=r.druh, tvar=r.tvar,
                          arita=r.arita, argumenty=[list(a) for a in r.argumenty],
                          zvratne=r.zvratne, doplnok=r.doplnok) for r in PRISUDKY],
    }


if __name__ == "__main__":
    out = pathlib.Path(__file__).resolve().parent.parent / "lexikon"
    out.mkdir(exist_ok=True)
    (out / "lexikon.aisp").write_text(lexikon_aisp(), encoding="utf-8")
    (out / "lexikon.json").write_text(json.dumps(lexikon_json(), ensure_ascii=False, indent=1), encoding="utf-8")
    print("lexikon zapísaný do", out)
