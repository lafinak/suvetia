"""Overenie celej sady.

python3 -m suvetia.overenie --data data --rust rust_validator/target/release/aisp-hromadne

Pre každé súvetie:
  1. F2: slovenská veta → AISP sa musí presne zhodovať s AISP z generátora
  2. F4b: vnútorné + porovnávacie kontroly nesmú nájsť chybu
  3. oficiálny validator (Rust crate `aisp`) na celom AISP dokumente
Pre každý negatívny test: F4b / F2 musí vrátiť presne očakávaný kód.
Oficiálny validator dostane aj pokazené dokumenty (s neutrálnym ⟦Ε⟧),
aby bolo vidno, koľko z nich by prepustil.
"""
import argparse
import gzip
import json
import pathlib
import subprocess
import time
from collections import Counter
from multiprocessing import Pool

from .f2_parser import sk_na_aisp, Chyba
from .f4b import skontroluj, dokument

RUST = None


def _rust(docs):
    p = subprocess.run([RUST], input="\0".join(docs).encode(), capture_output=True, check=True)
    return json.loads(p.stdout)


def _zluc_rust(vysl):
    out = {"dokumentov": 0, "valid": 0, "tier": Counter(), "chyby": Counter(), "delta_min": 9, "delta_max": -9, "_dsum": 0}
    for r in vysl:
        out["dokumentov"] += r["dokumentov"]
        out["valid"] += r["valid"]
        out["tier"].update(r["tier"])
        out["chyby"].update(r["chyby"])
        if r["dokumentov"]:
            out["delta_min"] = min(out["delta_min"], r["delta_min"])
            out["delta_max"] = max(out["delta_max"], r["delta_max"])
            out["_dsum"] += r["delta_avg"] * r["dokumentov"]
    out["delta_avg"] = round(out.pop("_dsum") / max(out["dokumentov"], 1), 3)
    out["tier"], out["chyby"] = dict(out["tier"]), dict(out["chyby"])
    return out


def over_shard(cesta):
    c = Counter()
    zlyhania = []
    docs, rust = [], []
    for line in gzip.open(cesta, "rt", encoding="utf-8"):
        r = json.loads(line)
        c["vety"] += 1
        try:
            sab, riadky, blok = sk_na_aisp(r["sk"])
            if riadky != r["aisp"] or blok != r["blok"] or sab != r["sablona"]:
                c["f2_nezhoda"] += 1
                zlyhania.append({"id": r["id"], "sk": r["sk"], "f2": riadky, "ocakavane": r["aisp"]})
            else:
                c["f2_ok"] += 1
        except Chyba as e:
            c["f2_chyba"] += 1
            zlyhania.append({"id": r["id"], "sk": r["sk"], "f2_chyba": str(e)})
        ch = skontroluj(r["aisp"], r["blok"], r["sk"])
        if ch:
            c["f4b_falosny_poplach"] += 1
            zlyhania.append({"id": r["id"], "sk": r["sk"], "f4b": ch})
        else:
            c["f4b_ok"] += 1
        docs.append(dokument(r["aisp"], r["blok"], r["sk"], nazov=r["id"], chyby=[]))
        if len(docs) >= 20000:
            rust.append(_rust(docs))
            docs = []
    if docs:
        rust.append(_rust(docs))
    return cesta.name, dict(c), zlyhania[:50], rust


def over_negativne(cesta):
    matica = Counter()
    zle = []
    docs_ok_vety, docs_zle = [], []
    for line in gzip.open(cesta, "rt", encoding="utf-8"):
        r = json.loads(line)
        if r["druh"] == "aisp":
            ch = skontroluj(r["aisp"], r["blok"], r["sk"])
            got = ch[0][0] if ch else "OK"
            # pokazený dokument, ale s „neutrálnym“ ⟦Ε⟧ — ako by ho videl oficiálny validator
            docs_zle.append(dokument(r["aisp"], r["blok"], r["sk"], nazov=r["id"], chyby=[]))
        else:
            try:
                sk_na_aisp(r["sk"])
                got = "OK"
            except Chyba as e:
                got = e.kod
        matica[f'{r["druh"]} {r["ocakavane"]} → {got}'] += 1
        if got != r["ocakavane"] and len(zle) < 50:
            zle.append({**r, "dostal": got})
    rust = []
    for i in range(0, len(docs_zle), 20000):
        rust.append(_rust(docs_zle[i:i + 20000]))
    return dict(sorted(matica.items())), zle, rust


def over_referencne(cesta):
    """30 ručne písaných viet z prvého testu (aisp-open-core/testdata) — nie sú z generátora."""
    out = []
    for r in json.loads(pathlib.Path(cesta).read_text(encoding="utf-8")):
        try:
            sab, riadky, blok = sk_na_aisp(r["sk"])
            out.append({"id": r["id"], "sk": r["sk"], "vysledok": "OK", "sablona": sab, "aisp": riadky})
        except Chyba as e:
            out.append({"id": r["id"], "sk": r["sk"], "vysledok": e.kod, "sprava": str(e)})
    return out


def _init(rust):
    global RUST
    RUST = rust


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    ap.add_argument("--rust", default="rust_validator/target/release/aisp-hromadne")
    ap.add_argument("--referencne", default="referencne/sentences_30.json")
    ap.add_argument("--vystup", default="vysledky/overenie.json")
    ap.add_argument("--procesy", type=int, default=4)
    a = ap.parse_args()
    t0 = time.time()
    data = pathlib.Path(a.data)
    shardy = sorted(data.glob("suvetia_*.jsonl.gz"))
    rust = str(pathlib.Path(a.rust).resolve())
    with Pool(a.procesy, initializer=_init, initargs=(rust,)) as pool:
        neg = pool.apply_async(over_negativne, (data / "negativne.jsonl.gz",))
        pozit = pool.map(over_shard, shardy)
        neg_matica, neg_zle, neg_rust = neg.get()
    spolu = Counter()
    zlyhania, rust_pozit = [], []
    for nazov, c, z, r in pozit:
        spolu.update(c)
        zlyhania += z
        rust_pozit += r
    vysl = {
        "trvanie_s": round(time.time() - t0, 1),
        "pozitivne": dict(spolu),
        "pozitivne_zlyhania_ukazka": zlyhania[:50],
        "oficialny_validator_pozitivne": _zluc_rust(rust_pozit),
        "negativne_matica": neg_matica,
        "negativne_zle_ukazka": neg_zle,
        "oficialny_validator_pokazene_aisp": _zluc_rust(neg_rust),
    }
    if pathlib.Path(a.referencne).exists():
        _init(rust)
        ref = over_referencne(a.referencne)
        vysl["referencne_30"] = {"ok": sum(r["vysledok"] == "OK" for r in ref),
                                 "kody": dict(Counter(r["vysledok"] for r in ref)), "vety": ref}
    out = pathlib.Path(a.vystup)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(vysl, ensure_ascii=False, indent=1), encoding="utf-8")
    zhrnutie = {k: v for k, v in vysl.items() if not k.endswith("ukazka") and k != "referencne_30"}
    if "referencne_30" in vysl:
        zhrnutie["referencne_30"] = {k: vysl["referencne_30"][k] for k in ("ok", "kody")}
    print(json.dumps(zhrnutie, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
