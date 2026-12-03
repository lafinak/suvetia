# AISP 30×30 findings

Empirický test nástrojov `aisp-converter` v0.1.0 a `aisp-validator` v0.3.0 (z projektu [aisp-open-core](https://github.com/bar181/aisp-open-core)) na 30 zložených súvetiach z 10 domén.

- **[FINDINGS.md](FINDINGS.md)** — výsledky a odporúčania pre ADR‑002
- `sentences_30.md` — 30 viet s ručne písaným expected AISP
- `subjects_30.txt`, `predicates_30.txt`, `domains_10.txt` — slovník
- `results/` — výstupy convertera, `metrics.csv`, before/after/broken + výstupy validatora
- `dataset.py`, `run_measurements.py` — reprodukcia

```bash
npm i aisp-converter aisp-validator
python3 run_measurements.py .
```
