"""Skloňovanie podstatných mien, tvary prídavných mien a slovies (3. osoba).

Podstatné mená: tvar = kmeň + koncovka vzoru, s pravopisom mäkkých spoluhlások
(ď, ť, ň, ľ + e/i → de, di …), rytmickým krátením (faktúr-am, nie faktúr-ám)
a výnimkami uloženými pri slove v lexikóne (2. pád pl. „zmlúv“, „vetiev“ …).

Pády: 1 N · 2 G · 3 D · 4 A · 6 L · 7 I (5. pád/vokatív sa v súčasnej slovenčine nepočíta).
"""
PADY = (1, 2, 3, 4, 6, 7)
NAZOV_PADU = {1: "1. (kto? čo?)", 2: "2. (koho? čoho?)", 3: "3. (komu? čomu?)",
              4: "4. (koho? čo?)", 6: "6. (o kom? o čom?)", 7: "7. (s kým? s čím?)"}

# koncovky v poradí pádov 1 2 3 4 6 7
VZORY = {
    # mužský rod životný
    "chlap":  {"sg": ("", "a", "ovi", "a", "ovi", "om"),  "pl": ("i", "ov", "om", "ov", "och", "mi")},
    "hrdina": {"sg": ("a", "u", "ovi", "u", "ovi", "om"), "pl": ("ovia", "ov", "om", "ov", "och", "ami")},
    # mužský rod neživotný
    "dub":    {"sg": ("", "u", "u", "", "e", "om"),       "pl": ("y", "ov", "om", "y", "och", "ami")},
    "stroj":  {"sg": ("", "a", "u", "", "i", "om"),       "pl": ("e", "ov", "om", "e", "och", "ami")},
    # ženský rod
    "žena":   {"sg": ("a", "y", "e", "u", "e", "ou"),     "pl": ("y", "", "ám", "y", "ách", "ami")},
    # stredný rod
    "mesto":  {"sg": ("o", "a", "u", "o", "e", "om"),     "pl": ("á", "", "ám", "á", "ách", "ami")},
}
ROD_VZORU = {"chlap": "m", "hrdina": "m", "dub": "m", "stroj": "m", "žena": "ž", "mesto": "s"}
ZIVOTNY_VZOR = {"chlap", "hrdina"}

DLHE = ("á", "é", "í", "ó", "ú", "ý", "ô", "ie", "ia", "iu")
SAMOHLASKY = set("aáäeéiíoóôuúyý")
MAKKE = {"ď": "d", "ť": "t", "ň": "n", "ľ": "l"}
KRATENIE = {"á": "a", "é": "e", "í": "i", "ú": "u", "ý": "y"}


def _posledna_slabika_dlha(kmen):
    """Rytmický zákon: je posledná samohláska (dvojhláska) kmeňa dlhá?"""
    i = len(kmen) - 1
    while i >= 0 and kmen[i] not in SAMOHLASKY:
        i -= 1
    if i < 0:
        return False
    if kmen[i] in "áéíóúýô":
        return True
    return i > 0 and kmen[i - 1:i + 1] in ("ie", "ia", "iu")


def spoj(kmen, koncovka):
    """Pravopis: ď/ť/ň/ľ pred e, i sa píše bez mäkčeňa (dažď+i → daždi, učiteľ+ia → učitelia)."""
    if kmen and kmen[-1] in MAKKE and koncovka[:1] in ("e", "i"):
        kmen = kmen[:-1] + MAKKE[kmen[-1]]
    return kmen + koncovka


def sklonuj(podmet):
    """→ {("sg"|"pl", pád): tvar}"""
    vzor = VZORY[podmet.vzor]
    kmen = podmet.kmen
    out = {}
    for cislo in ("sg", "pl"):
        for pad, konc in zip(PADY, vzor[cislo]):
            if _posledna_slabika_dlha(kmen) and konc[:1] in KRATENIE:
                konc = KRATENIE[konc[0]] + konc[1:]
            out[(cislo, pad)] = spoj(kmen, konc)
    out[("sg", 1)] = podmet.nom
    if podmet.vzor in ("dub", "stroj"):          # neživotné: 4. pád sg = 1. pád
        out[("sg", 4)] = podmet.nom
    for k, v in podmet.vynimky:
        cislo, pad = k.split(".")
        out[(cislo, int(pad))] = v
    return out


# ---------- prídavné mená (vzor pekný, len 1. pád — v prísudku „je mokrá / sú mokré“) ----------

def adj_tvary(kmen):
    """→ {(rod, cislo, zivotny): tvar} pre 1. pád. V pl. má mužský životný rod -í, ostatné -é."""
    dlhe = _posledna_slabika_dlha(kmen)
    k = (lambda s: KRATENIE.get(s[0], s[0]) + s[1:]) if dlhe else (lambda s: s)
    return {
        ("m", "sg", None): kmen + k("ý"), ("ž", "sg", None): kmen + k("á"), ("s", "sg", None): kmen + k("é"),
        ("m", "pl", True): kmen + k("í"), ("m", "pl", False): kmen + k("é"),
        ("ž", "pl", None): kmen + k("é"), ("s", "pl", None): kmen + k("é"),
    }


def adj_tvar(kmen, rod, cislo="sg", zivotny=None):
    t = adj_tvary(kmen)
    if cislo == "pl" and rod == "m":
        return t[("m", "pl", bool(zivotny))]
    return t[(rod, cislo, None)]
