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
    nom: str          # 1. pád jednotného čísla (lemma)
    vzor: str         # chlap | hrdina | dub | stroj | žena | mesto
    kmen: str         # kmeň pre ostatné tvary (vietor → vetr-, dážď → dažď-)
    sorty: tuple      # typy, do ktorých patrí
    vynimky: tuple = ()   # (("pl.2", "zmlúv"), ...) tvary, ktoré nesedia na vzor

    @property
    def kluc(self):
        return f"{self.domena}:{self.nom}"

    @property
    def rod(self):
        from .tvary import ROD_VZORU
        return ROD_VZORU[self.vzor]

    @property
    def zivotny(self):
        from .tvary import ZIVOTNY_VZOR
        return self.vzor in ZIVOTNY_VZOR

    @property
    def tvary(self):
        from .tvary import sklonuj
        return sklonuj(self)

    @property
    def akuz(self):
        return self.tvary[("sg", 4)]


@dataclass(frozen=True)
class Prisudok:
    domena: str
    symbol: str       # AISP predikát
    druh: str         # "adj" | "spona" | "sloveso" | "nulove"
    tvar: str         # adj: kmeň (mokr); spona: "VIP"; sloveso: "podpíše"; nulove: "prší"
    argumenty: tuple = ()     # pre každý argument tuple povolených sort
    zvratne: bool = False     # "sa zlomí"
    doplnok: str = ""         # sloveso: pevný objekt ("zľavu"); adj: predložka pred 2. arg ("na")
    tvar_pl: str = ""         # sloveso v 3. os. množného čísla ("podpíšu"); spona/adj: "sú"

    @property
    def kluc(self):
        return f"{self.domena}:{self.symbol}"

    @property
    def arita(self):
        return len(self.argumenty)


SORTY = ["Osoba", "Dokument", "Počasie", "Vozidlo", "Miesto", "Liek", "Systém",
         "Jedlo", "Udalosť", "Skupina", "Rastlina", "Súťaž"]

P = Podmet
# vzory podľa slovenskej gramatiky; výnimky = tvary, ktoré pravidlo vzoru nevytvorí
PODMETY = [
    P("biz", "zákazník", "chlap", "zákazník", ("Osoba",), (("pl.1", "zákazníci"),)),
    P("biz", "objednávka", "žena", "objednávk", ("Dokument",), (("pl.2", "objednávok"),)),
    P("biz", "faktúra", "žena", "faktúr", ("Dokument",)),
    P("met", "dážď", "stroj", "dažď", ("Počasie",)),
    P("met", "sneh", "dub", "sneh", ("Počasie",), (("sg.6", "snehu"), ("pl.7", "snehmi"))),
    P("met", "vietor", "dub", "vetr", ("Počasie",), (("sg.2", "vetra"), ("sg.6", "vetri"))),
    P("edu", "učiteľ", "chlap", "učiteľ", ("Osoba",), (("pl.1", "učitelia"),)),
    P("edu", "študent", "chlap", "študent", ("Osoba",)),
    P("edu", "skúška", "žena", "skúšk", ("Udalosť",), (("pl.2", "skúšok"),)),
    P("tra", "auto", "mesto", "aut", ("Vozidlo",), (("pl.2", "áut"),)),
    P("tra", "vlak", "dub", "vlak", ("Vozidlo",), (("sg.6", "vlaku"), ("pl.7", "vlakmi"))),
    P("tra", "cesta", "žena", "cest", ("Miesto",), (("pl.2", "ciest"),)),
    P("med", "pacient", "chlap", "pacient", ("Osoba",)),
    P("med", "liek", "dub", "liek", ("Liek",), (("sg.6", "lieku"), ("pl.7", "liekmi"))),
    P("med", "diagnóza", "žena", "diagnóz", ("Dokument",)),
    P("law", "sudca", "hrdina", "sudc", ("Osoba",)),
    P("law", "zmluva", "žena", "zmluv", ("Dokument",), (("pl.2", "zmlúv"),)),
    P("law", "žaloba", "žena", "žalob", ("Dokument", "Súťaž"), (("pl.2", "žalôb"),)),
    P("it", "server", "dub", "server", ("Systém",), (("sg.2", "servera"), ("sg.6", "serveri"), ("pl.7", "servermi"))),
    P("it", "databáza", "žena", "databáz", ("Systém",)),
    P("it", "používateľ", "chlap", "používateľ", ("Osoba",), (("pl.1", "používatelia"),)),
    P("gas", "kuchár", "chlap", "kuchár", ("Osoba",)),
    P("gas", "jedlo", "mesto", "jedl", ("Jedlo",), (("pl.2", "jedál"),)),
    P("gas", "recept", "dub", "recept", ("Dokument",)),
    P("spo", "hráč", "chlap", "hráč", ("Osoba",)),
    P("spo", "zápas", "dub", "zápas", ("Udalosť", "Súťaž"), (("pl.7", "zápasmi"),)),
    P("spo", "tím", "dub", "tím", ("Skupina",)),
    P("nat", "strom", "dub", "strom", ("Rastlina",)),
    P("nat", "rieka", "žena", "riek", ("Miesto",)),
    P("nat", "vetva", "žena", "vetv", ("Rastlina",), (("pl.2", "vetiev"),)),
]

R = Prisudok
OSOBA = ("Osoba",)
PRISUDKY = [
    R("biz", "VIP", "spona", "VIP", (OSOBA,), tvar_pl="sú"),
    R("biz", "Zľava", "sloveso", "dostane", (OSOBA,), doplnok="zľavu", tvar_pl="dostanú"),
    R("biz", "Zaplatená", "adj", "zaplaten", (("Dokument",),), tvar_pl="sú"),
    R("met", "Prší", "nulove", "prší"),

    R("met", "Mokrá", "adj", "mokr", (("Miesto", "Vozidlo", "Rastlina", "Počasie", "Osoba"),), tvar_pl="sú"),
    R("met", "KlesáTeplota", "nulove", "klesá teplota"),

    R("edu", "Učí", "sloveso", "učí", (OSOBA, OSOBA), tvar_pl="učia"),
    R("edu", "Hodnotený", "adj", "hodnoten", (("Osoba", "Udalosť"),), tvar_pl="sú"),
    R("edu", "Pripravený", "adj", "pripraven", (("Osoba", "Jedlo", "Udalosť", "Systém", "Vozidlo", "Skupina"),), tvar_pl="sú"),
    R("tra", "Stojí", "sloveso", "stojí", (("Vozidlo", "Osoba", "Systém"),), tvar_pl="stoja"),
    R("tra", "Preplnená", "adj", "preplnen", (("Miesto", "Vozidlo", "Systém"),), tvar_pl="sú"),
    R("tra", "Zlomí", "sloveso", "zlomí", (("Rastlina",),), zvratne=True, tvar_pl="zlomia"),
    R("med", "Berie", "sloveso", "berie", (OSOBA, ("Liek",)), tvar_pl="berú"),
    R("med", "Alergický", "adj", "alergick", (OSOBA, ("Liek", "Jedlo")), doplnok="na", tvar_pl="sú"),
    R("med", "Diagnostikovaný", "adj", "diagnostikovan", (OSOBA,), tvar_pl="sú"),
    R("law", "Podpíše", "sloveso", "podpíše", (OSOBA, ("Dokument",)), tvar_pl="podpíšu"),
    R("law", "Platná", "adj", "platn", (("Dokument",),), tvar_pl="sú"),
    R("law", "Zamietne", "sloveso", "zamietne", (OSOBA, ("Dokument",)), tvar_pl="zamietnu"),
    R("it", "Beží", "sloveso", "beží", (("Systém", "Vozidlo", "Osoba"),), tvar_pl="bežia"),
    R("it", "Dostupná", "adj", "dostupn", (("Systém", "Osoba", "Liek", "Jedlo"),), tvar_pl="sú"),
    R("it", "Odpovie", "sloveso", "odpovie", (("Systém", "Osoba"),), tvar_pl="odpovedia"),
    R("gas", "Pripraví", "sloveso", "pripraví", (OSOBA, ("Jedlo", "Udalosť", "Dokument", "Liek")), tvar_pl="pripravia"),
    R("gas", "Pikantné", "adj", "pikantn", (("Jedlo",),), tvar_pl="sú"),
    R("gas", "Obsahuje", "sloveso", "obsahuje", (("Jedlo", "Dokument", "Systém"), ("Liek", "Jedlo", "Dokument")), tvar_pl="obsahujú"),
    R("spo", "Vyhrá", "sloveso", "vyhrá", (("Osoba", "Skupina"), ("Súťaž",)), tvar_pl="vyhrajú"),
    R("spo", "Unavený", "adj", "unaven", (("Osoba", "Skupina"),), tvar_pl="sú"),
    R("spo", "Skóruje", "sloveso", "skóruje", (("Osoba", "Skupina"),), tvar_pl="skórujú"),
    R("nat", "Rastie", "sloveso", "rastie", (("Rastlina",),), tvar_pl="rastú"),
    R("nat", "Vysychá", "sloveso", "vysychá", (("Miesto", "Rastlina"),), tvar_pl="vysychajú"),
    R("nat", "Ohne", "sloveso", "ohne", (("Rastlina",),), zvratne=True, tvar_pl="ohnú"),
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


def adj_tvar(kmen, rod, cislo="sg", zivotny=None):
    from .tvary import adj_tvar as _a
    return _a(kmen, rod, cislo, zivotny)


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
        "podmety": [dict(kluc=p.kluc, domena=p.domena, nom=p.nom, akuz=p.akuz, rod=p.rod, zivotny=p.zivotny,
                         vzor=p.vzor, sorty=list(p.sorty),
                         tvary={f"{c}.{pad}": v for (c, pad), v in p.tvary.items()})
                    for p in PODMETY],
        "prisudky": [dict(kluc=r.kluc, domena=r.domena, symbol=r.symbol, druh=r.druh, tvar=r.tvar,
                          arita=r.arita, argumenty=[list(a) for a in r.argumenty],
                          zvratne=r.zvratne, doplnok=r.doplnok, tvar_pl=r.tvar_pl) for r in PRISUDKY],
    }


if __name__ == "__main__":
    out = pathlib.Path(__file__).resolve().parent.parent / "lexikon"
    out.mkdir(exist_ok=True)
    (out / "lexikon.aisp").write_text(lexikon_aisp(), encoding="utf-8")
    (out / "lexikon.json").write_text(json.dumps(lexikon_json(), ensure_ascii=False, indent=1), encoding="utf-8")
    print("lexikon zapísaný do", out)
