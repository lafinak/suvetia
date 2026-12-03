"""F2: deterministický parser kontrolovanej slovenčiny → AISP.

Klauzu rozoberá po slovách cez lexikón (pád, rod, negácia predponou ne-, „nie je“),
kontroluje zhodu rodu, aritu a typy. Súvetie rozpozná podľa spojok (šablón).
Neznáme slovo → ⊘-lex, zlý rod prídavného mena → ⊘-zhoda, chýbajúci/navyše
argument → ⊘-arity, argument zlého typu → ⊘-sort, nerozpoznaná štruktúra → ⊘-syntax.
"""
import re

from .lexikon import PODMET, PODMETY, PRISUDKY, KONCOVKA, ma_sortu
from . import logika as L


class Chyba(ValueError):
    def __init__(self, kod, sprava):
        super().__init__(f"{kod}: {sprava}")
        self.kod = kod


# ---------- indexy lexikónu ----------

NOM = {p.nom: p for p in PODMETY}
AKUZ = {p.akuz: p for p in PODMETY}
ROD_PODLA_KONCOVKY = {v: k for k, v in KONCOVKA.items()}

SLOVESA = {}          # tvar → (prisudok, kladna)
ADJ = {}              # kmeň → prisudok
SPONA = {}            # "VIP" → prisudok
NULOVE = {}           # "prší" → (prisudok, kladna)
for r in PRISUDKY:
    if r.druh == "sloveso":
        SLOVESA[r.tvar] = (r, True)
        SLOVESA["ne" + r.tvar] = (r, False)
    elif r.druh == "adj":
        ADJ[r.tvar] = r
    elif r.druh == "spona":
        SPONA[r.tvar] = r
    else:
        NULOVE[r.tvar] = (r, True)
        NULOVE["ne" + r.tvar] = (r, False)


def _adj(slovo):
    """'mokrá' → (prisudok, rod) alebo None"""
    for kmen, r in ADJ.items():
        if slovo.startswith(kmen) and slovo[len(kmen):] in ROD_PODLA_KONCOVKY:
            return r, ROD_PODLA_KONCOVKY[slovo[len(kmen):]]
    return None


def _over(r, args):
    if len(args) != r.arita:
        raise Chyba("⊘-arity", f"{r.kluc} má aritu {r.arita}, dostal {len(args)} argument(y)")
    for i, (x, povolene) in enumerate(zip(args, r.argumenty)):
        if not ma_sortu(x.kluc, povolene):
            raise Chyba("⊘-sort", f"{r.kluc}: argument {i + 1} '{x.nom}' ({'/'.join(x.sorty)}) nie je {'∪'.join(povolene)}")


# ---------- klauza ----------

def _elipsa(r, kontext):
    """Vynechaný podmet (a predmet): najprv z poslednej klauzy s rovnakým prísudkom,
    inak podmet poslednej klauzy, ktorá nejaký má. → (argumenty, z_rovnakeho_prisudku)"""
    for kl in reversed(kontext or []):
        if kl[0] == r.kluc and kl[1]:
            return [PODMET[x] for x in kl[1]], True
    for kl in reversed(kontext or []):
        if kl[1]:
            return [PODMET[kl[1][0]]], False
    raise Chyba("⊘-arity", f"chýba podmet pri '{r.kluc}' a nie je ho odkiaľ doplniť")


def parse_klauza(text, kontext=None):
    """→ (pred_kluc, (arg_kluc, ...), kladna). kontext = predchádzajúce klauzy (pre elipsu)."""
    t = text.strip().lower().split()
    if not t:
        raise Chyba("⊘-syntax", "prázdna klauza")
    cela = " ".join(t)
    if cela in NULOVE:
        r, k = NULOVE[cela]
        return r.kluc, (), k

    # spona / prídavné meno: "X je P", "je X P", "X nie je P" (+ "na Y")
    if "je" in t:
        j = t.index("je")
        kladna = not (j > 0 and t[j - 1] == "nie")
        pred_je = t[:j - 1] if not kladna else t[:j]
        za_je = t[j + 1:]
        elipsa = None
        if not pred_je:                       # inverzia "je X P" alebo elipsa "je P" / "nie je P"
            if not za_je:
                raise Chyba("⊘-syntax", f"'{text}'")
            if za_je[0] in NOM:
                podmet_slovo, zvysok = za_je[0], za_je[1:]
            else:
                podmet_slovo, zvysok, elipsa = None, za_je, True
        elif len(pred_je) == 1:
            podmet_slovo, zvysok = pred_je[0], za_je
        else:
            raise Chyba("⊘-syntax", f"nečakané slová pred 'je': {' '.join(pred_je)}")
        if podmet_slovo is not None and podmet_slovo not in NOM:
            raise Chyba("⊘-lex", f"neznámy podmet '{podmet_slovo}'")
        s = NOM[podmet_slovo] if podmet_slovo else None
        if not zvysok:
            raise Chyba("⊘-syntax", f"chýba prísudok v '{text}'")
        hodnota, zvysok = zvysok[0], zvysok[1:]
        rod = None
        if hodnota.upper() in SPONA:
            r = SPONA[hodnota.upper()]
        else:
            a = _adj(hodnota)
            if not a:
                raise Chyba("⊘-lex", f"neznámy prísudok '{hodnota}'")
            r, rod = a
        doplnene = []
        if elipsa:
            doplnene, rovnaky = _elipsa(r, kontext)
            s = doplnene[0]
            doplnene = doplnene[1:] if rovnaky else []
        if rod is not None:
            if rod != s.rod:
                spravne = r.tvar + KONCOVKA[s.rod]
                raise Chyba("⊘-zhoda", f"'{s.nom}' je rodu {s.rod}, má byť '{spravne}', nie '{hodnota}'")
        args = [s]
        if not zvysok and doplnene:
            args += doplnene
        if zvysok:
            if r.doplnok and zvysok[0] == r.doplnok and len(zvysok) == 2:
                if zvysok[1] not in AKUZ:
                    raise Chyba("⊘-lex", f"neznámy predmet '{zvysok[1]}'")
                args.append(AKUZ[zvysok[1]])
            else:
                raise Chyba("⊘-arity" if r.arita == 1 else "⊘-syntax", f"nadbytočné slová: {' '.join(zvysok)}")
        _over(r, args)
        return r.kluc, tuple(x.kluc for x in args), kladna

    # sloveso: "X [sa] V [doplnok] [Y]"
    idx = [i for i, w in enumerate(t) if w in SLOVESA]
    if len(idx) != 1:
        nezname = [w for w in t if w not in NOM and w not in AKUZ and w != "sa"]
        raise Chyba("⊘-lex", f"nenašiel som jedno známe sloveso v '{text}' (neznáme: {', '.join(nezname) or '—'})")
    i = idx[0]
    r, kladna = SLOVESA[t[i]]
    pred = t[:i]
    za = t[i + 1:]
    if pred and pred[-1] == "sa":
        pred = pred[:-1]
        if not r.zvratne:
            raise Chyba("⊘-syntax", f"'{t[i]}' nie je zvratné")
    elif r.zvratne:
        raise Chyba("⊘-syntax", f"chýba 'sa' pri '{t[i]}'")
    if len(pred) > 1:
        raise Chyba("⊘-syntax", f"očakávaný jeden podmet pred '{t[i]}'")
    if pred and pred[0] not in NOM:
        raise Chyba("⊘-lex", f"neznámy podmet '{pred[0]}'")
    if r.doplnok:
        if za and za[0] == r.doplnok:
            za = za[1:]
        elif pred or not kontext:
            raise Chyba("⊘-syntax", f"očakávané '{r.doplnok}' za '{t[i]}'")
    predmety = []
    for w in za:
        if w not in AKUZ:
            raise Chyba("⊘-lex", f"neznámy predmet '{w}'")
        predmety.append(AKUZ[w])
    if pred:
        args = [NOM[pred[0]]] + predmety
    else:                                   # elipsa: "ak nepodpíše", "dostane zľavu"
        doplnene, rovnaky = _elipsa(r, kontext)
        args = doplnene if (rovnaky and not predmety) else [doplnene[0]] + predmety
    _over(r, args)
    return r.kluc, tuple(x.kluc for x in args), kladna


# ---------- súvetie ----------

K = r"([^,;.]+?)"          # klauza: bez čiarky/bodkočiarky
_TAK = r"(?:tak )?"
SABLONY_RE = [
    ("T05_match3", rf"^ak {K}, {_TAK}{K}; ak {K}, {_TAK}{K}; inak {K}$", (0, 1, 2, 3, 4)),
    ("T09_retaz", rf"^ak {K}, {_TAK}{K}, a ak {K}, {_TAK}{K}$", None),
    ("T04_inak", rf"^ak {K}, {_TAK}{K}; inak {K}$", (0, 1, 2)),
    ("T13_ak_ak", rf"^ak {K}, {_TAK}{K}; ak {K}, {_TAK}{K}$", (0, 1, 2, 3)),
    ("T02_ak_a", rf"^ak {K} a {K}, {_TAK}{K}$", (0, 1, 2)),
    ("T03_ak_alebo", rf"^ak {K} alebo {K}, {_TAK}{K}$", (0, 1, 2)),
    ("T12_ak_oboje", rf"^ak {K}, {_TAK}{K} a {K}$", (0, 1, 2)),
    ("T01_ak", rf"^ak {K}, {_TAK}{K}$", (0, 1)),
    ("T11_iba_ak", rf"^{K}, iba ak {K}$", (1, 0)),
    ("T10_ak_za", rf"^{K}, ak {K}$", (1, 0)),
    ("T08_ale", rf"^{K}, ale {K}$", (0, 1)),
    ("T07_alebo", rf"^{K} alebo {K}$", (0, 1)),
    ("T06_a", rf"^{K} a {K}$", (0, 1)),
]
SABLONY_RE = [(n, re.compile(p), o) for n, p, o in SABLONY_RE]


def normalizuj(veta):
    v = " ".join(veta.strip().split())
    v = v.rstrip(".!")
    return v[0].lower() + v[1:] if v else v


def parse_veta(veta):
    """→ (sablona, [klauzy]) ; klauzy v poradí, ako ich očakáva sablony.SABLONY"""
    v = normalizuj(veta)
    posledna = None
    for nazov, rx, poradie in SABLONY_RE:
        m = rx.match(v)
        if not m:
            continue
        casti = m.groups()
        try:
            kl = []
            for c in casti:
                kl.append(parse_klauza(c, kl))
        except Chyba as e:
            posledna = posledna or e      # chyba z prvej (najšpecifickejšej) šablóny, ktorá sedí
            continue
        if nazov == "T09_retaz":
            if kl[1][:2] != kl[2][:2] or kl[1][2] != kl[2][2]:
                posledna = posledna or Chyba("⊘-syntax", "v reťazi sa stredná klauza musí opakovať")
                continue
            kl = [kl[0], kl[1], kl[3]]
        else:
            kl = [kl[i] for i in poradie]
        return nazov, kl
    if posledna:
        raise posledna
    # jednoduchá veta (podmet + prísudok)
    try:
        return "T00_jednoducha", [parse_klauza(v)]
    except Chyba as e:
        if e.kod == "⊘-lex" and any(s in v for s in (",", ";")):
            raise Chyba("⊘-syntax", f"nerozpoznaná štruktúra súvetia: '{veta}'")
        raise


def sk_na_formuly(veta):
    """→ (sablona, [formuly], blok)"""
    from .sablony import SABLONY, klauza_f
    sab, kl = parse_veta(veta)
    F = [klauza_f(k) for k in kl]
    if sab == "T00_jednoducha":
        return sab, F, "Rules"
    s = SABLONY[sab]
    return sab, s["f"](F), s["blok"]


def sk_na_aisp(veta):
    sab, fs, blok = sk_na_formuly(veta)
    return sab, [L.aisp(f) for f in fs], blok
