"""Runs aisp-converter + aisp-validator on the 30 sentences and writes testdata/results/.

Usage: python3 testdata/run_measurements.py <dir containing node_modules/.bin>
Both tools are run with --no-llm (no API key in this environment).
"""
import csv
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from dataset import SENTENCES, write_files  # noqa: E402

BIN = pathlib.Path(sys.argv[1]) / "node_modules" / ".bin"
RES = HERE / "results"
RES.mkdir(exist_ok=True)

# Rule/type lines the converter emits regardless of input (found by inspecting all 60 outputs)
TEMPLATE_RULES = ("∀x∈S:P(x)", "∀x:T:⊤", "∀x:T:valid(x)⇒accept(x)", "∀u∈User:u.admin≡⊤⇒allow(u)")
GENERIC = re.compile("|".join(re.escape(x) for x in TEMPLATE_RULES))
TEMPLATE_TYPE = re.compile(r"User≜⟨id:ℕ,name:𝕊⟩")
# Words that belong to the AISP block skeleton, not to the sentence
SKELETON = {"meta", "types", "rules", "funcs", "domain", "version", "aisp", "ambig", "valid"}


def run(args):
    p = subprocess.run(args, capture_output=True, text=True, timeout=120)
    return p.stdout


def convert(tier, en):
    args = [str(BIN / "aisp-converter"), "--no-llm"] + ([tier] if tier != "auto" else []) + [en]
    text = run(args)
    meta = json.loads(run(args[:2] + ["--json"] + args[2:]))
    return text, meta


def validate(path):
    out = run([str(BIN / "aisp-validator"), "validate", str(path), "--json"])
    return json.loads(out)


def body(aisp):
    return "\n".join(l for l in aisp.splitlines() if not l.lstrip().startswith("#"))


def leftover_en(aisp, en):
    src = {w.lower() for w in re.findall(r"[A-Za-z]{2,}", en)}
    toks = [w for w in re.findall(r"[A-Za-z]{2,}", body(aisp)) if w.lower() not in SKELETON]
    return sum(1 for w in toks if w.lower() in src)


def strip_templates(aisp):
    b = body(aisp)
    for tpl in TEMPLATE_RULES:
        b = b.replace(tpl, "")
    return b


def rule_count(aisp):
    """Number of ⇒ that come from the sentence (template rule lines excluded)."""
    return strip_templates(aisp).count("⇒")


def content_symbols(aisp):
    """AISP symbols the converter put into the sentence itself (templates excluded)."""
    b = re.sub(r"⟦Ε⟧⟨[^⟩]*⟩", "", strip_templates(aisp))
    b = re.sub(r"⟦Ω:Meta⟧\{[^}]*\}", "", b)
    return "".join(re.findall(r"[⇒⇔∧∨¬∀∃≔≜⊤⊥∈]", "\n".join(
        l for l in b.splitlines() if not re.match(r"\s*(𝔸|γ≔|ρ≔|T≜|ℕ≜|User≜)", l))))


def match_check(s, aisp):
    """disjoint/exhaustive only make sense for match sentences."""
    if not s["typ"].startswith("match"):
        return "n/a", "n/a"
    need = int(s["typ"].split()[1])
    b = body(aisp)
    has_neg = "¬" in strip_templates(aisp)
    rules = rule_count(aisp)
    ok = rules >= need and has_neg
    return ("áno" if ok else "nie"), ("áno" if ok else "nie")


def main():
    write_files()
    rows = []
    for s in SENTENCES:
        sid = f"{s['id']:02d}"
        row = {"id": sid, "SK": s["sk"], "EN": s["en"], "typ": s["typ"], "domeny": s["domeny"],
               "expected_aisp": s["expected"], "arity_error_expected": "áno" if s["arity_error"] else "nie"}
        for tier, fname in (("auto", f"converter_{sid}.aisp"), ("full", f"converter_full_{sid}.aisp")):
            text, meta = convert(tier, s["en"])
            path = RES / fname
            path.write_text(text, encoding="utf-8")
            v = validate(path)
            p = "" if tier == "auto" else "full_"
            disj, exh = match_check(s, text)
            row.update({
                f"{p}tier_converter": meta.get("tier"),
                f"{p}confidence": round(meta.get("confidence", 0) * 100, 1),
                f"{p}unmapped": len(meta.get("unmapped") or []),
                f"{p}converter_aisp": body(text).strip().replace("\n", " ⏎ "),
                f"{p}zostalo_EN_slov": leftover_en(text, s["en"]),
                f"{p}genericky_riadok": "áno" if GENERIC.search(text) else "nie",
                f"{p}sablonovy_typ_User": "áno" if TEMPLATE_TYPE.search(text) else "nie",
                f"{p}vytvoril_⇒": "áno" if rule_count(text) > 0 else "nie",
                f"{p}pocet_⇒": rule_count(text),
                f"{p}symboly_z_vety": content_symbols(text),
                f"{p}evidence_tvrdi_platinum": "áno" if "τ≜◊⁺⁺" in text else "nie",
                f"{p}disjoint": disj,
                f"{p}exhaustive": exh,
                f"{p}domenovy_prefix": "áno" if re.search(r"\b(biz|met|edu|tra|med|law|it|gas|spo|nat):", text) else "nie",
                f"{p}valid": "áno" if v.get("valid") else "nie",
                f"{p}tier": f"{v.get('tier')} {v.get('tierName')}",
                f"{p}δ": v.get("delta"),
                f"{p}ambiguity": v.get("ambiguity"),
            })
        rows.append(row)
        print(sid, row["tier"], row["full_tier"], row["full_zostalo_EN_slov"], flush=True)

    with open(RES / "metrics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (RES / "metrics.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
