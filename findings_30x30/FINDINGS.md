# Zistenia — 30×30 test `aisp-converter` + `aisp-validator`

Dátum: 2026-12-03 · `aisp-converter` v0.1.0 · `aisp-validator` v0.3.0 · režim `--no-llm` (API kľúč nie je k dispozícii)

Každá z 30 slovenských viet bola preložená do angličtiny (converter je len anglický) a spustená v dvoch režimoch:
- **auto** — predvolený režim, presne podľa misie (`npx aisp-converter "<EN>"`) → `results/converter_XX.aisp`
- **full** — vynútený plný dokument (`aisp-converter full "<EN>"`) → `results/converter_full_XX.aisp`

Všetky čísla sú v `results/metrics.csv`. Reprodukcia: `python3 testdata/run_measurements.py <priečinok s node_modules>`.

## Súhrn

| Metrika | auto | full |
|---|---|---|
| Converter uspel (aspoň jedno `⇒` z vety, bez zvyškov angličtiny) | **0/30** | **0/30** |
| Priemerná dôvera convertera | 5,8 % (9× presne 0 %, max 18,1 %) | rovnaké |
| Nepreložené anglické slová vo výstupe (priemer / spolu) | 12,3 / 368 | 12,3 / 369 |
| Výstup obsahuje `⇒` zo samotnej vety | 0/30 | 0/30 |
| Šablónový riadok v `⟦Γ:Rules⟧` (nezávislý od vstupu) | — | 30/30 |
| Doménový prefix (`biz:`, `med:` …) | 0/30 | 0/30 |
| Validator: VALID | 0/30 (27× Reject, 3× Bronze) | **30/30 (22× Gold, 8× Platinum)** |
| Validator odhalil sémantickú chybu | **0/30** | **0/30** |
| Validator odhalil zámernú chybu arity (05, 09, 17, 19, 27) | 0/5 | 0/5 (05 = Platinum) |
| `match` vety splnili disjoint ∧ exhaustive | 0/10 | 0/10 |

**Najčastejšia chyba:** converter vetu „If A, B“ vôbec nepreloží na pravidlo. Anglickú vetu doslova vloží do `⟦Λ:Funcs⟧`, nanajvýš v nej nahradí jednotlivé slová symbolmi (`and→∧`, `not→¬`, `otherwise→∨`, `valid→⊤`, `gets→≔`). Logickú štruktúru (podmienka ⇒ následok) nevytvorí ani raz.

## Kategorizácia zlyhaní (full režim, 30 viet)

| Typ zlyhania | Počet | Príklad |
|---|---|---|
| Nepreložené EN slovo | 30/30 (369 slov) | 25: `If the patient takes the medicine, the patient is treated; …` ostalo celé |
| Šablónový / generický riadok v Rules | 30/30 | `∀x:T:⊤` (24×), `∀x:T:valid(x)⇒accept(x)` (4×), `∀x∈S:P(x)` (2×) |
| Šablónový typ v Types | 30/30 | `T≜⟨value:Any⟩` (27×), `ℕ≜natural_numbers` (2×), `User≜⟨id:ℕ,name:𝕊⟩` (1×) |
| Chýbajúce `⇒` | 30/30 | aj 21 (`match 3`) ostal ako `If it rains, take an umbrella; …;∨go out as you are.` |
| Nesprávny disjoint | 10/10 match viet | 22: `…the customer≔30%; if the customer is regular, 10%;∨0%.` |
| Nesprávny exhaustive | 10/10 match viet | `otherwise` → `∨` (disjunkcia), nie doplnok `¬A∧¬B` |
| Chybné mapovanie slova na symbol | 6/30 | `valid→⊤`, `invalid→⊥` (16), `gets→≔` (01, 11, 22), `not→¬` vložené do prózy (`does ¬ sign`) |
| Chyba arity neodhalená | 5/5 | 05 `the medicine is allergic` → Platinum |
| Doménový prefix / kolízia domén | 30/30 bez prefixu | converter netvorí predikáty, takže kolíziu `biz:VIP` vs. `med:VIP` nie je na čom testovať |
| Príslovkové určenie ako podmet | n/a | sada neobsahuje vety s PU (pozri Obmedzenia) |
| Evidence blok napevno tvrdí `τ≜◊⁺⁺` | 30/30 | `⟦Ε⟧⟨δ≜0.82;φ≜100;τ≜◊⁺⁺;⊢valid;∎⟩` v každom full výstupe |

Pozn.: `∧` sa objavilo vo všetkých 10 vetách typu `∧⇒` a `¬` v 7 z 8 `match 2` viet. Ide však len o náhradu slova v próze (`the invoice is paid∧the order…`), nie o logickú konjunkciu predikátov. Preto sa to neráta ako úspech.

### Čo určuje tier (Gold vs. Platinum)

Platinum dostali vety 01, 05, 06, 11, 15, 16, 22, 26 (δ 0,76–0,79), ostatné Gold (δ 0,73). Rozdiel nespôsobuje kvalita prekladu. Spôsobuje ho, či vstup obsahoval slovo, ktoré spustí iný šablónový riadok (`valid` → `valid(x)⇒accept(x)`), alebo náhodnú náhradu (`gets→≔`). **Veta 05 so zámernou chybou arity tak dostala vyšší tier ako bezchybná veta 07.**

## Doplnkové testy validatora

| Vstup | Výsledok |
|---|---|
| Správny ručný AISP, v `⟦Ε⟧` prepísané `τ≜◊⁻; δ≜0.10` | Platinum, δ 1,000 → tvrdenie v `⟦Ε⟧` ignoruje (OK) |
| Správny ručný AISP bez `⟦Ε⟧` | INVALID → štruktúru kontroluje (OK) |
| Dokument len z náhodných symbolov (`∀∃⇒⇔¬∧∨⊤⊥`, `⊥≜⊤`) | **VALID, Gold, δ 0,70** |

## Najhoršie prípady (before / after / broken)

Výber podľa misie: 30/30 má šablónový riadok a 0/30 má `⇒`, takže rozhodol počet nepreložených EN slov. Vybrané boli vety 25, 28 (20 slov), 30 (18), 23, 26 (17). Doplnkovo pribudli 05 (chyba arity → F4b) a 22 (`match 3` → F3).

- `before_XX.aisp` = výstup convertera (full)
- `after_XX.aisp` = ručne napísaný správny AISP
- `broken_XX.aisp` = **syntakticky rovnako dobrý AISP so zámernou sémantickou chybou** (popis v `results/broken_README.txt`)
- `validate_XX.txt` = výstup validatora pre všetky tri

| # | before | after (správne) | broken (zle) | Chyba v broken |
|---|---|---|---|---|
| 25 | Gold 0,73 | Platinum 1,000 | **Platinum 1,000** | obe vetvy prevrátené |
| 28 | Gold 0,73 | Platinum 1,000 | **Platinum 1,000** | chýba negácia v 2. vetve |
| 30 | Gold 0,73 | Platinum 1,000 | **Platinum 1,000** | otočený smer implikácie |
| 23 | Gold 0,73 | Platinum 1,000 | **Platinum 1,000** | chýba negácia v 2. vetve |
| 26 | Platinum 0,76 | Platinum 1,000 | **Platinum 1,000** | podpis ⇒ neplatná |
| 05 | Platinum 0,76 | Platinum 1,000 | **Platinum 0,970** | `Alergický` deklarovaný /2, použitý /1 |
| 22 | Platinum 0,76 | Platinum 1,000 | **Platinum 1,000** | nie je disjoint ani exhaustive |

**Záver:** validator nerozlíši správny a sémanticky pokazený dokument (7/7 broken = Platinum). Zle preložený výstup convertera (before) dostane Gold až Platinum.

**Najilustratívnejší príklad pre ADR‑002 — veta 26:**

```
SK:     Ak sudca podpíše zmluvu, zmluva je platná; ak nepodpíše, nie je platná.
before: ⟦Λ:Funcs⟧{ If the judge signs the contract, the contract is ⊤; if the judge does ¬ sign, the contract is ¬ ⊤. }
        → Platinum (δ 0,76)
after:  ∀s∈Sudca,∀z∈Zmluva:Podpíše(s,z)⇒Platná(z)
        ∀s∈Sudca,∀z∈Zmluva:¬Podpíše(s,z)⇒¬Platná(z)      → Platinum (δ 1,000)
broken: ∀s∈Sudca,∀z∈Zmluva:Podpíše(s,z)⇒¬Platná(z)
        ∀s∈Sudca,∀z∈Zmluva:¬Podpíše(s,z)⇒Platná(z)       → Platinum (δ 1,000)
```

## Odporúčania pre ADR‑002

1. **F2 musí byť deterministická** pre mapovanie podmet→term, prísudok→predikát s aritou. Dnešný converter predikáty netvorí vôbec (0/30), nahrádza len jednotlivé slová.
2. **F4b (sémantická validácia) je nevyhnutná.** Validator meria hustotu symbolov a štruktúru blokov. Arita (0/5), negácia, smer implikácie ani disjoint/exhaustive (0/7 broken) nekontroluje. Aj náhodné symboly dostanú Gold.
3. **F3 (match → disjoint ∧ exhaustive):** `otherwise` sa dnes mapuje na `∨`. Treba ho mapovať na doplnok predchádzajúcich podmienok (`¬A∧¬B`).
4. **Chybné mapovania slov sú nebezpečnejšie ako chýbajúce:** `valid→⊤`, `gets→≔` menia význam a zároveň zvyšujú δ, teda aj tier.
5. **Converter by nemal napevno písať `τ≜◊⁺⁺`** do `⟦Ε⟧`. Tvrdí Platinum aj pri 0 % dôvere.
6. **Doménový prefix:** dnes sa nedá otestovať (nie sú predikáty). Test zopakovať, keď F2 bude tvoriť predikáty.
7. **LLM režim** (`--llm`) treba otestovať samostatne, mimo tejto misie.

## Obmedzenia tejto meracej sady

- **Kombinácia domén:** z 30 viet kombinujú dve rôzne domény len 02, 11, 12 a 21. Ostatné sú v rámci jednej domény (`biz+biz` …), na rozdiel od pôvodného plánu „každá veta 2 domény“. Na výsledok to nemá vplyv, lebo converter domény nerozlišuje vôbec. Pri ďalšom kole po F2 to treba opraviť.
- **Veta 11:** doména zmenená z `biz+biz` na `biz+law`, lebo `je platná` patrí do `law`.
- **Príslovkové určenia, `∨` a reťazové `P₁⇒P₂⇒P₃`** zo základnej misie v sade nie sú (doménový plán ich nahradil typmi `⇒`, `∧⇒`, `match`).
- **Heuristiky v metrics.csv:** `zostalo_EN_slov` = slová zo vstupnej vety, ktoré ostali vo výstupe. `disjoint/exhaustive` = „áno“ len ak výstup má aspoň N pravidiel `⇒` a negáciu. Všetkých 60 výstupov bolo navyše skontrolovaných ručne. Šablónové riadky boli identifikované zo všetkých výstupov.
- Expected AISP a after/broken súbory sú ručne napísané. Nie sú overené žiadnym formálnym nástrojom, lebo taký v repe nie je.
