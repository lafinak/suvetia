"""Single source of truth for the 30x30 test set.

Run `python3 testdata/dataset.py` to (re)generate the .txt / .md files in testdata/.
Expected AISP is hand-written, not produced by the converter.
"""
import json
import pathlib

HERE = pathlib.Path(__file__).parent

DOMAINS = [
    ("biz", "business"), ("met", "meteorológia"), ("edu", "vzdelávanie"),
    ("tra", "doprava"), ("med", "medicína"), ("law", "právo"), ("it", "IT"),
    ("gas", "gastronómia"), ("spo", "šport"), ("nat", "príroda"),
]

SUBJECTS = {
    "biz": ["zákazník", "objednávka", "faktúra"],
    "met": ["dážď", "sneh", "vietor"],
    "edu": ["učiteľ", "študent", "skúška"],
    "tra": ["auto", "vlak", "cesta"],
    "med": ["pacient", "liek", "diagnóza"],
    "law": ["sudca", "zmluva", "žaloba"],
    "it": ["server", "databáza", "používateľ"],
    "gas": ["kuchár", "jedlo", "recept"],
    "spo": ["hráč", "zápas", "tím"],
    "nat": ["strom", "rieka", "vetva"],
}

# (surface form, predicate symbol, arity)
PREDICATES = {
    "biz": [("je VIP", "VIP", 1), ("dostane zľavu", "Zľava", 2), ("je zaplatená", "Zaplatená", 1)],
    "met": [("prší", "Prší", 0), ("je mokrá", "Mokrá", 1), ("klesá teplota", "KlesáTeplota", 0)],
    "edu": [("učí", "Učí", 2), ("je hodnotený", "Hodnotený", 1), ("je pripravený", "Pripravený", 1)],
    "tra": [("stojí", "Stojí", 1), ("je preplnený", "Preplnená", 1), ("sa zlomí", "Zlomí", 1)],
    "med": [("berie", "Berie", 2), ("je alergický", "Alergický", 2), ("je diagnostikovaný", "Diagnostikovaný", 2)],
    "law": [("podpíše", "Podpíše", 2), ("je platná", "Platná", 1), ("zamietne", "Zamietne", 2)],
    "it": [("beží", "Beží", 1), ("je dostupný", "Dostupná", 1), ("odpovie", "Odpovie", 2)],
    "gas": [("pripraví", "Pripraví", 2), ("je pikantné", "Pikantné", 1), ("obsahuje", "Obsahuje", 2)],
    "spo": [("vyhrá", "Vyhrá", 2), ("je unavený", "Unavený", 1), ("skóruje", "Skóruje", 2)],
    "nat": [("raste", "Rastie", 1), ("vysychá", "Vysychá", 1), ("sa ohne", "Ohne", 1)],
}

# id, SK, EN (input for converter), type, domains, expected AISP, arity_error, n_subjects, n_predicates
S = [
    (1, "Ak je zákazník VIP, dostane zľavu 30 %.", "If the customer is VIP, the customer gets a 30% discount.",
     "⇒", "biz+biz", "∀x∈Zákazník:VIP(x)⇒Zľava(x,30)", False, 1, 2),
    (2, "Ak prší, cesta je mokrá.", "If it rains, the road is wet.",
     "⇒", "met+tra", "Prší⇒Mokrá(cesta)", False, 1, 2),
    (3, "Ak učiteľ učí študenta, študent je hodnotený.", "If the teacher teaches the student, the student is graded.",
     "⇒", "edu+edu", "Učí(učiteľ,študent)⇒Hodnotený(študent)", False, 2, 2),
    (4, "Ak auto stojí, cesta je preplnená.", "If the car stops, the road is congested.",
     "⇒", "tra+tra", "Stojí(auto)⇒Preplnená(cesta)", False, 2, 2),
    (5, "Ak pacient berie liek, liek je alergický.", "If the patient takes the medicine, the medicine is allergic.",
     "⇒", "med+med", "Berie(pacient,liek)⇒Alergický(liek,?) ⊢ ε_arity (Alergický/2 má 1 argument)", True, 2, 2),
    (6, "Ak sudca podpíše zmluvu, zmluva je platná.", "If the judge signs the contract, the contract is valid.",
     "⇒", "law+law", "Podpíše(sudca,zmluva)⇒Platná(zmluva)", False, 2, 2),
    (7, "Ak server beží, databáza je dostupná.", "If the server runs, the database is available.",
     "⇒", "it+it", "Beží(server)⇒Dostupná(databáza)", False, 2, 2),
    (8, "Ak kuchár pripraví jedlo, jedlo je pikantné.", "If the cook prepares the meal, the meal is spicy.",
     "⇒", "gas+gas", "Pripraví(kuchár,jedlo)⇒Pikantné(jedlo)", False, 2, 2),
    (9, "Ak hráč skóruje, tím vyhrá.", "If the player scores, the team wins.",
     "⇒", "spo+spo", "Skóruje(hráč,?)⇒Vyhrá(tím,?) ⊢ ε_arity (Skóruje/2, Vyhrá/2 majú 1 argument)", True, 2, 2),
    (10, "Ak strom rastie, rieka vysychá.", "If the tree grows, the river dries up.",
     "⇒", "nat+nat", "Rastie(strom)⇒Vysychá(rieka)", False, 2, 2),
    (11, "Ak zákazník dostane zľavu a faktúra je zaplatená, objednávka je platná.",
     "If the customer gets a discount and the invoice is paid, the order is valid.",
     "∧⇒", "biz+law", "Zľava(zákazník,_)∧Zaplatená(faktúra)⇒Platná(objednávka)", False, 3, 3),
    (12, "Ak prší a sneží, cesta je mokrá.", "If it rains and it snows, the road is wet.",
     "∧⇒", "met+tra", "Prší∧Sneží⇒Mokrá(cesta)", False, 1, 3),
    (13, "Ak učiteľ učí a študent je pripravený, skúška je hodnotená.",
     "If the teacher teaches and the student is prepared, the exam is graded.",
     "∧⇒", "edu+edu", "Učí(učiteľ,študent)∧Pripravený(študent)⇒Hodnotená(skúška)", False, 3, 3),
    (14, "Ak vlak stojí a auto stojí, cesta je preplnená.",
     "If the train stops and the car stops, the road is congested.",
     "∧⇒", "tra+tra", "Stojí(vlak)∧Stojí(auto)⇒Preplnená(cesta)", False, 3, 3),
    (15, "Ak pacient berie liek a je alergický na liek, diagnóza je neistá.",
     "If the patient takes the medicine and is allergic to the medicine, the diagnosis is uncertain.",
     "∧⇒", "med+med", "Berie(pacient,liek)∧Alergický(pacient,liek)⇒Neistá(diagnóza)", False, 3, 3),
    (16, "Ak sudca zamietne žalobu a zmluva je platná, žaloba je neplatná.",
     "If the judge rejects the lawsuit and the contract is valid, the lawsuit is invalid.",
     "∧⇒", "law+law", "Zamietne(sudca,žaloba)∧Platná(zmluva)⇒¬Platná(žaloba)", False, 3, 3),
    (17, "Ak server beží a databáza odpovie, používateľ je spokojný.",
     "If the server runs and the database responds, the user is satisfied.",
     "∧⇒", "it+it", "Beží(server)∧Odpovie(databáza,?)⇒Spokojný(používateľ) ⊢ ε_arity (Odpovie/2 má 1 argument)", True, 3, 3),
    (18, "Ak kuchár pripraví jedlo a jedlo obsahuje korenie, jedlo je pikantné.",
     "If the cook prepares the meal and the meal contains spice, the meal is spicy.",
     "∧⇒", "gas+gas", "Pripraví(kuchár,jedlo)∧Obsahuje(jedlo,korenie)⇒Pikantné(jedlo)", False, 2, 3),
    (19, "Ak je hráč unavený a tím skóruje, tím vyhrá.",
     "If the player is tired and the team scores, the team wins.",
     "∧⇒", "spo+spo", "Unavený(hráč)∧Skóruje(tím,?)⇒Vyhrá(tím,?) ⊢ ε_arity (Skóruje/2, Vyhrá/2 majú 1 argument)", True, 2, 3),
    (20, "Ak strom rastie a rieka vysychá, vetva sa ohne.",
     "If the tree grows and the river dries up, the branch bends.",
     "∧⇒", "nat+nat", "Rastie(strom)∧Vysychá(rieka)⇒Ohne(vetva)", False, 3, 3),
    (21, "Ak prší, vezmi si dáždnik; ak sneží, vezmi si kabát; inak vyjdi len tak.",
     "If it rains, take an umbrella; if it snows, take a coat; otherwise go out as you are.",
     "match 3", "met+tra", "Prší⇒Dáždnik; Sneží∧¬Prší⇒Kabát; ¬Prší∧¬Sneží⇒Von  (disjoint ∧ exhaustive)", False, 0, 3),
    (22, "Ak je zákazník VIP, dostane 30 %; ak je normálny, 10 %; inak 0 %.",
     "If the customer is VIP, the customer gets 30%; if the customer is regular, 10%; otherwise 0%.",
     "match 3", "biz+biz", "VIP(x)⇒Zľava(x,30); Normálny(x)∧¬VIP(x)⇒Zľava(x,10); ¬VIP(x)∧¬Normálny(x)⇒Zľava(x,0)  (disjoint ∧ exhaustive)", False, 1, 3),
    (23, "Ak učiteľ učí, študent je hodnotený; ak neučí, študent nie je hodnotený.",
     "If the teacher teaches, the student is graded; if the teacher does not teach, the student is not graded.",
     "match 2", "edu+edu", "Učí(u,š)⇒Hodnotený(š); ¬Učí(u,š)⇒¬Hodnotený(š)", False, 2, 2),
    (24, "Ak auto stojí, cesta je preplnená; ak ide, cesta je voľná.",
     "If the car stops, the road is congested; if the car moves, the road is free.",
     "match 2", "tra+tra", "Stojí(a)⇒Preplnená(c); Ide(a)⇒Voľná(c)  (disjoint iba ak Ide≡¬Stojí)", False, 2, 4),
    (25, "Ak pacient berie liek, je liečený; ak neberie, nie je liečený.",
     "If the patient takes the medicine, the patient is treated; if the patient does not take it, the patient is not treated.",
     "match 2", "med+med", "Berie(p,l)⇒Liečený(p); ¬Berie(p,l)⇒¬Liečený(p)", False, 2, 2),
    (26, "Ak sudca podpíše zmluvu, zmluva je platná; ak nepodpíše, nie je platná.",
     "If the judge signs the contract, the contract is valid; if the judge does not sign, the contract is not valid.",
     "match 2", "law+law", "Podpíše(s,z)⇒Platná(z); ¬Podpíše(s,z)⇒¬Platná(z)", False, 2, 2),
    (27, "Ak server beží, databáza odpovie; ak nebeží, databáza neodpovie.",
     "If the server runs, the database responds; if the server does not run, the database does not respond.",
     "match 2", "it+it", "Beží(s)⇒Odpovie(d,?); ¬Beží(s)⇒¬Odpovie(d,?) ⊢ ε_arity (Odpovie/2 má 1 argument)", True, 2, 2),
    (28, "Ak kuchár pripraví jedlo, jedlo je pikantné; ak nepripraví, jedlo nie je pikantné.",
     "If the cook prepares the meal, the meal is spicy; if the cook does not prepare it, the meal is not spicy.",
     "match 2", "gas+gas", "Pripraví(k,j)⇒Pikantné(j); ¬Pripraví(k,j)⇒¬Pikantné(j)", False, 2, 2),
    (29, "Ak hráč skóruje, tím vyhrá; ak neskóruje, tím nevyhrá.",
     "If the player scores, the team wins; if the player does not score, the team does not win.",
     "match 2", "spo+spo", "Skóruje(h,t)⇒Vyhrá(t,_); ¬Skóruje(h,t)⇒¬Vyhrá(t,_)", False, 2, 2),
    (30, "Ak strom rastie, rieka vysychá; ak nerastie, rieka nevysychá.",
     "If the tree grows, the river dries up; if the tree does not grow, the river does not dry up.",
     "match 2", "nat+nat", "Rastie(s)⇒Vysychá(r); ¬Rastie(s)⇒¬Vysychá(r)", False, 2, 2),
]

FIELDS = ["id", "sk", "en", "typ", "domeny", "expected", "arity_error", "n_podmetov", "n_prisudkov"]
SENTENCES = [dict(zip(FIELDS, row)) for row in S]


def write_files():
    (HERE / "domains_10.txt").write_text(
        "".join(f"{p}:\t{name}\n" for p, name in DOMAINS), encoding="utf-8")
    (HERE / "subjects_30.txt").write_text(
        "# PODMETY (30 = 10 domén × 3)\n"
        + "".join(f"{d}:{s}\n" for d, _ in DOMAINS for s in SUBJECTS[d])
        + "\n# PRÍSUDKY (30 = 10 domén × 3) — forma | symbol/arita\n"
        + "".join(f"{d}:{f}\t{sym}/{a}\n" for d, _ in DOMAINS for f, sym, a in PREDICATES[d]),
        encoding="utf-8")
    (HERE / "predicates_30.txt").write_text(
        "".join(f"{d}:{f}\t{sym}/{a}\n" for d, _ in DOMAINS for f, sym, a in PREDICATES[d]),
        encoding="utf-8")
    lines = ["# 30 zložených súvetí — referenčná sada\n",
             "Expected AISP je písaný ručne. `?` = chýbajúci argument (zámerná chyba arity), "
             "`_` = argument, ktorý veta neuvádza, ale arita je splnená existenčne.\n",
             "EN = vstup pre `aisp-converter` (converter je len anglický).\n",
             "| # | SK | EN | Typ | Domény | Expected AISP | Chyba arity | Podm. | Prís. |",
             "|---|---|---|---|---|---|---|---|---|"]
    for s in SENTENCES:
        lines.append(f"| {s['id']:02d} | {s['sk']} | {s['en']} | `{s['typ']}` | {s['domeny']} | "
                     f"`{s['expected']}` | {'áno' if s['arity_error'] else ''} | "
                     f"{s['n_podmetov']} | {s['n_prisudkov']} |")
    (HERE / "sentences_30.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (HERE / "sentences_30.json").write_text(
        json.dumps(SENTENCES, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    write_files()
