"""Slovenská veta → AISP + F4b.

python3 -m suvetia "Ak je zákazník VIP, zákazník dostane zľavu."
python3 -m suvetia --dokument "Ak prší, cesta je mokrá."     # celý AISP dokument
python3 -m suvetia --slovnik                                  # vypíše slovník (podmety, prísudky, šablóny)
"""
import argparse
import sys

from .f2_parser import sk_na_aisp, Chyba
from .f4b import skontroluj, dokument, evidence
from .lexikon import PODMETY, PRISUDKY, adj_tvar
from .sablony import SABLONY


def slovnik():
    print("PODMETY (1. pád / 4. pád, rod, typ):")
    for p in PODMETY:
        print(f"  {p.kluc:18} {p.nom} / {p.akuz}  [{p.rod}]  {'/'.join(p.sorty)}")
    print("\nPRÍSUDKY (arita, typy argumentov):")
    for r in PRISUDKY:
        if r.druh == "adj":
            tvar = f"je {adj_tvar(r.tvar, 'm')}/{adj_tvar(r.tvar, 'ž')}/{adj_tvar(r.tvar, 's')}"
            if r.doplnok:
                tvar += f" {r.doplnok} …"
        elif r.druh == "spona":
            tvar = f"je {r.tvar}"
        elif r.druh == "nulove":
            tvar = r.tvar
        else:
            tvar = ("sa " if r.zvratne else "") + r.tvar + (f" {r.doplnok}" if r.doplnok else "") + (" …" if r.arita == 2 else "")
        typy = " × ".join("∪".join(a) for a in r.argumenty) or "—"
        print(f"  {r.kluc:22} /{r.arita}  {tvar:32} {typy}")
    print("\nŠABLÓNY SÚVETÍ:")
    for k, s in SABLONY.items():
        print(f"  {k:14} {s['vzor']:28} {s['typ']}")


def main():
    ap = argparse.ArgumentParser(description="Slovenská veta → AISP (F2) + sémantická kontrola (F4b)")
    ap.add_argument("veta", nargs="*")
    ap.add_argument("--dokument", action="store_true", help="vypíš celý AISP dokument")
    ap.add_argument("--slovnik", action="store_true", help="vypíš podmety, prísudky a šablóny")
    a = ap.parse_args()
    if a.slovnik:
        slovnik()
        return
    vety = [" ".join(a.veta)] if a.veta else [l.strip() for l in sys.stdin if l.strip()]
    chyba = False
    for v in vety:
        try:
            sab, riadky, blok = sk_na_aisp(v)
        except Chyba as e:
            print(f"✗ {v}\n  {e}\n")
            chyba = True
            continue
        ch = skontroluj(riadky, blok, v)
        if a.dokument:
            print(dokument(riadky, blok, v, chyby=ch))
            continue
        print(f"{'✗' if ch else '✓'} {v}\n  šablóna: {sab} · blok ⟦Γ:{blok}⟧")
        for k, m in ch:
            print(f"  {k}: {m}")
        for r in riadky:
            print(f"  {r}")
        print(f"  {evidence(ch, True)}\n")
        chyba |= bool(ch)
    sys.exit(1 if chyba else 0)


if __name__ == "__main__":
    main()
