import pytest

from suvetia import logika as L
from suvetia.f2_parser import sk_na_aisp, Chyba
from suvetia.f4b import skontroluj
from suvetia.generator import Generator
from suvetia.lexikon import PODMETY, PRISUDKY
from suvetia.sablony import SABLONY


def test_lexikon_30x30():
    assert len(PODMETY) == 30 and len(PRISUDKY) == 30
    assert len({p.domena for p in PODMETY}) == 10


@pytest.mark.parametrize("veta,aisp", [
    ("Ak prší, cesta je mokrá.", ["met:Prší⇒met:Mokrá(tra:cesta)"]),
    ("Ak sudca podpíše zmluvu, zmluva je platná.",
     ["law:Podpíše(law:sudca,law:zmluva)⇒law:Platná(law:zmluva)"]),
    ("Zmluva je platná, iba ak sudca podpíše zmluvu.",
     ["law:Platná(law:zmluva)⇒law:Podpíše(law:sudca,law:zmluva)"]),
    ("Ak je pacient VIP, pacient dostane zľavu; inak pacient nie je alergický na liek.",
     ["biz:VIP(med:pacient)⇒biz:Zľava(med:pacient)",
      "¬biz:VIP(med:pacient)⇒¬med:Alergický(med:pacient,med:liek)"]),
])
def test_f2(veta, aisp):
    assert sk_na_aisp(veta)[1] == aisp


def test_f2_elipsa():
    assert sk_na_aisp("Ak sudca podpíše zmluvu, zmluva je platná; ak nepodpíše, nie je platná.")[1] == [
        "law:Podpíše(law:sudca,law:zmluva)⇒law:Platná(law:zmluva)",
        "¬law:Podpíše(law:sudca,law:zmluva)⇒¬law:Platná(law:zmluva)"]
    assert sk_na_aisp("Ak je zákazník VIP, dostane zľavu.")[1] == ["biz:VIP(biz:zákazník)⇒biz:Zľava(biz:zákazník)"]


def test_t13_zla_vetva():
    v = "Ak prší, cesta je mokrá; ak auto stojí, cesta nie je mokrá."
    sab, riadky, blok = sk_na_aisp(v)
    kody = {k for k, _ in skontroluj(riadky, blok, v)}
    assert kody == {"⊘-disj", "⊘-exh"}


@pytest.mark.parametrize("veta,kod", [
    ("Ak prší, cesta je mokrý.", "⊘-zhoda"),
    ("Server je pikantný.", "⊘-sort"),
    ("Ak pacient berie, liek je dostupný.", "⊘-arity"),
    ("Ak kocúr spí, cesta je mokrá.", "⊘-lex"),
    ("Sudca podpíše zmluve.", "⊘-pad"),
    ("Sudcu podpíše zmluvu.", "⊘-pad"),
    ("Pacient je alergický na lieku.", "⊘-pad"),
    ("Sudcovia podpíšu zmluvu.", "⊘-cislo"),
    ("Sudca podpíše zmluvy.", "⊘-cislo"),
    ("Ak sú cesty mokré, auto stojí.", "⊘-cislo"),
])
def test_f2_chyby(veta, kod):
    with pytest.raises(Chyba) as e:
        sk_na_aisp(veta)
    assert e.value.kod == kod


VETA = "Ak sudca podpíše zmluvu, zmluva je platná."


@pytest.mark.parametrize("riadky,blok,veta,kod", [
    (["law:Platná(law:zmluva)⇒law:Podpíše(law:sudca,law:zmluva)"], "Rules", VETA, "⊘-impl"),
    (["law:Podpíše(law:sudca,law:zmluva)⇒¬law:Platná(law:zmluva)"], "Rules", VETA, "⊘-neg"),
    (["law:Podpíše(law:sudca,law:žaloba)⇒law:Platná(law:žaloba)"], "Rules", VETA, "⊘-map"),
    (["law:Podpíše(law:sudca)⇒law:Platná(law:zmluva)"], "Rules", None, "⊘-arity"),
    (["law:Podpíše(law:sudca,tra:auto)⇒law:Platná(law:zmluva)"], "Rules", None, "⊘-sort"),
    (["law:Podpísal(law:sudca,law:zmluva)⇒law:Platná(law:zmluva)"], "Rules", None, "⊘-lex"),
    (["met:Prší⇒met:Mokrá(tra:cesta)"], "Match", None, "⊘-exh"),
    (["met:Prší⇒met:Mokrá(tra:cesta)", "met:KlesáTeplota⇒met:Mokrá(nat:rieka)",
      "¬met:Prší∧¬met:KlesáTeplota⇒tra:Stojí(tra:auto)"], "Match", None, "⊘-disj"),
])
def test_f4b_chyby(riadky, blok, veta, kod):
    assert kod in [k for k, _ in skontroluj(riadky, blok, veta)]


def test_generator_round_trip():
    g = Generator(seed=1)
    for rec in g.generuj(3000):
        sab, riadky, blok = sk_na_aisp(rec["sk"])
        assert (sab, riadky, blok) == (rec["sablona"], rec["aisp"], rec["blok"]), rec["sk"]
        assert skontroluj(rec["aisp"], rec["blok"], rec["sk"]) == []


def test_match_sablony_su_disjoint_a_exhaustive():
    from suvetia.f4b import kontrola_match
    for k, s in SABLONY.items():
        if s["blok"] == "Match":
            F = [L.atom(f"x:A{i}") for i in range(s["n"])]
            if k == "T13_ak_ak":
                F[2] = L.neg(F[0])
            chyby = []
            kontrola_match(s["f"](F), chyby)
            assert chyby == [], k


@pytest.mark.parametrize("nom,ocak", [
    ("zmluva", "zmluva zmluvy zmluve zmluvu zmluve zmluvou | zmluvy zmlúv zmluvám zmluvy zmluvách zmluvami"),
    ("sudca", "sudca sudcu sudcovi sudcu sudcovi sudcom | sudcovia sudcov sudcom sudcov sudcoch sudcami"),
    ("učiteľ", "učiteľ učiteľa učiteľovi učiteľa učiteľovi učiteľom | učitelia učiteľov učiteľom učiteľov učiteľoch učiteľmi"),
    ("dážď", "dážď dažďa dažďu dážď daždi dažďom | dažde dažďov dažďom dažde dažďoch dažďami"),
    ("vietor", "vietor vetra vetru vietor vetri vetrom | vetry vetrov vetrom vetry vetroch vetrami"),
    ("faktúra", "faktúra faktúry faktúre faktúru faktúre faktúrou | faktúry faktúr faktúram faktúry faktúrach faktúrami"),
    ("auto", "auto auta autu auto aute autom | autá áut autám autá autách autami"),
])
def test_sklonovanie(nom, ocak):
    from suvetia.lexikon import PODMETY
    from suvetia.tvary import PADY
    p = next(x for x in PODMETY if x.nom == nom)
    t = p.tvary
    assert " ".join(t[("sg", k)] for k in PADY) + " | " + " ".join(t[("pl", k)] for k in PADY) == ocak


def test_tvary_su_jednoznacne_medzi_slovami():
    from suvetia.f2_parser import FORMY
    assert all(len({p.nom for p, _, _ in v}) == 1 for v in FORMY.values())
