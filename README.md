# Súvetia — 30 podmetov × 30 prísudkov → milión zložených súvetí v AISP

Kontrolovaná slovenčina → [AISP](https://github.com/bar181/aisp-open-core) s deterministickým parserom (F2)
a sémantickou validáciou (F4b) podľa ADR‑002.

**Podmet + prísudok = jednoduchá veta (klauza).** Dve až päť klauz spojených spojkami = **zložené súvetie**.
Každé súvetie má svoj AISP zápis, ktorý vzniká **konštrukciou** z rovnakých klauz. Nepíše ho človek ani AI,
preto je sada použiteľná ako golden set.

Výsledky merania: **[VYSLEDKY.md](VYSLEDKY.md)** · Ukážky viet: **[UKAZKY.md](UKAZKY.md)** · Všetky tvary slov: **[TVARY.md](TVARY.md)**

## Čo je v repe

| Cesta | Obsah |
|---|---|
| `lexikon/lexikon.aisp` | lexikón ako AISP dokument: 12 typov (sort), 30 podmetov, 30 predikátov s aritou a typmi argumentov |
| `lexikon/lexikon.json` | to isté + slovenské tvary (1. a 4. pád, rod) |
| `data/suvetia_000…009.jsonl.gz` | **1 000 000 súvetí** (10 × 100 000, 13 šablón po ~76 900), každé so slovenskou vetou a AISP |
| `data/negativne.jsonl.gz` | 137 692 zámerne pokazených AISP a viet s očakávaným chybovým kódom |
| `data/statistika.json` | rozdelenie podľa šablón a domén |
| `suvetia/` | Python balík: lexikón, šablóny, generátor, F2 parser, F4b, overenie |
| `rust_validator/` | hromadná validácia oficiálnym Rust crate [`aisp`](https://crates.io/crates/aisp) |
| `referencne/sentences_30.json` | 30 ručne písaných viet z prvého testu (aisp-open-core) |
| `vysledky/overenie.json` | úplné výsledky overenia |
| `findings_30x30/` | prvý test oficiálnych nástrojov `aisp-converter` a `aisp-validator` ([FINDINGS.md](findings_30x30/FINDINGS.md)) |

## Rýchly štart (bez inštalácie, stačí Python 3.10+)

Preložiť vetu do AISP a skontrolovať ju:

```bash
python3 -m suvetia "Ak sudca podpíše zmluvu, zmluva je platná; inak zmluva nie je platná."
```

```
✓ Ak sudca podpíše zmluvu, zmluva je platná; inak zmluva nie je platná.
  šablóna: T04_inak · blok ⟦Γ:Match⟧
  law:Podpíše(law:sudca,law:zmluva)⇒law:Platná(law:zmluva)
  ¬law:Podpíše(law:sudca,law:zmluva)⇒¬law:Platná(law:zmluva)
  ⟦Ε⟧⟨φ≜100;τ≜◊⁺⁺;⊢f4b;f4b≜10/10;∎⟩
```

Celý AISP dokument (ten prejde aj oficiálnym validatorom):

```bash
python3 -m suvetia --dokument "Ak prší, cesta je mokrá."
```

Čo parser pozná (podmety, prísudky, šablóny):

```bash
python3 -m suvetia --slovnik
```

Viac viet naraz, jedna na riadok:

```bash
printf 'Ak prší, cesta je mokrá.\nServer beží, ale databáza neodpovie.\n' | python3 -m suvetia
```

## Chybové kódy

Parser a F4b chybu nielen odhalia, ale aj povedia, čo je zle:

```bash
python3 -m suvetia "Ak prší, cesta je mokrý."
# ✗ ⊘-zhoda: 'cesta' je rodu ž, má byť 'mokrá', nie 'mokrý'
python3 -m suvetia "Server je pikantný."
# ✗ ⊘-sort: gas:Pikantné: argument 1 'server' (Systém) nie je Jedlo
python3 -m suvetia "Ak pacient berie, liek je dostupný."
# ✗ ⊘-arity: med:Berie má aritu 2, dostal 1 argument(y)
```

| Kód | Kde | Význam |
|---|---|---|
| `⊘-lex` | F2, F4b | neznáme slovo / predikát / term |
| `⊘-zhoda` | F2 | prídavné meno nesedí s rodom podmetu |
| `⊘-pad` | F2 | známe slovo v zlom páde („sudca podpíše **zmluve**“ → má byť `zmluvu`) |
| `⊘-cislo` | F2 | množné číslo („**sudcovia** podpíšu“): parser ho rozpozná, ale AISP mapovanie zatiaľ nie je dohodnuté |
| `⊘-arity` | F2, F4b | zlý počet argumentov |
| `⊘-sort` | F2, F4b | argument zlého typu („server je pikantný“) |
| `⊘-syntax` | F2, F4b | štruktúra, ktorú nepoznáme |
| `⊘-disj` | F4b (vnútorná) | v `⟦Γ:Match⟧` môžu platiť dve vetvy naraz |
| `⊘-exh` | F4b (vnútorná) | v `⟦Γ:Match⟧` nie je pokrytý každý prípad |
| `⊘-impl` | F4b (porovnávacia) | AISP má obrátený smer implikácie oproti vete |
| `⊘-neg` | F4b (porovnávacia) | AISP má chybnú / chýbajúcu negáciu oproti vete |
| `⊘-map` | F4b (porovnávacia) | AISP hovorí o inom predikáte alebo terme než veta |
| `⊘-sem` | F4b (porovnávacia) | iný význam, nezaradené vyššie |

**Vnútorné** kontroly potrebujú len AISP a lexikón. **Porovnávacie** potrebujú aj slovenskú vetu,
lebo zo samotného `B⇒A` sa nedá zistiť, že veta hovorila `A⇒B`.

Skontrolovať existujúci AISP dokument:

```bash
python3 -m suvetia --dokument "Ak prší, cesta je mokrá." > veta.aisp
python3 -m suvetia.f4b veta.aisp --sk "Ak prší, cesta je mokrá."
```

## Šablóny súvetí

| Šablóna | Vzor | AISP |
|---|---|---|
| T01_ak | Ak A, B. | `A⇒B` |
| T02_ak_a | Ak A a B, C. | `A∧B⇒C` |
| T03_ak_alebo | Ak A alebo B, C. | `A∨B⇒C` |
| T04_inak | Ak A, B; inak C. | `⟦Γ:Match⟧ A⇒B; ¬A⇒C` |
| T05_match3 | Ak A, X; ak B, Y; inak Z. | `⟦Γ:Match⟧ A⇒X; ¬A∧B⇒Y; ¬A∧¬B⇒Z` |
| T06_a | A a B. | `A∧B` |
| T07_alebo | A alebo B. | `A∨B` |
| T08_ale | A, ale B. | `A∧B` |
| T09_retaz | Ak A, B, a ak B, C. | `A⇒B; B⇒C` |
| T10_ak_za | B, ak A. | `A⇒B` |
| T11_iba_ak | B, iba ak A. | `B⇒A` |
| T12_ak_oboje | Ak A, B a C. | `A⇒B∧C` |
| T13_ak_ak | Ak A, B; ak nie-A, C. | `⟦Γ:Match⟧ A⇒B; ¬A⇒C` (s vynechaným podmetom: „ak nepodpíše“) |

`inak` sa prekladá ako doplnok predchádzajúcich podmienok (`¬A∧¬B`), nie ako `∨`.
Preto sú vetvy v `⟦Γ:Match⟧` disjunktné a úplné už z konštrukcie.

**Elipsa (vynechaný podmet):** ak klauza nemá podmet, parser ho doplní z poslednej klauzy s rovnakým
prísudkom (aj s predmetom), inak z podmetu predchádzajúcej klauzy:

```
Ak sudca podpíše zmluvu, zmluva je platná; ak nepodpíše, nie je platná.
  law:Podpíše(law:sudca,law:zmluva)⇒law:Platná(law:zmluva)
  ¬law:Podpíše(law:sudca,law:zmluva)⇒¬law:Platná(law:zmluva)
Ak je zákazník VIP, dostane zľavu.
  biz:VIP(biz:zákazník)⇒biz:Zľava(biz:zákazník)
```

Ak druhá vetva v T13 nie je negáciou prvej, F4b to nahlási:

```
python3 -m suvetia "Ak prší, cesta je mokrá; ak auto stojí, cesta nie je mokrá."
✗ … ⊘-disj: vetvy 1 a 2 môžu platiť naraz · ⊘-exh: vetvy nepokrývajú všetky prípady
```

## Pridať nové slovo

Všetko je v `suvetia/lexikon.py`. Nový podmet sa zapíše **vzorom** a kmeňom. Všetkých 12 tvarov
(6 pádov × 2 čísla) potom vytvorí `suvetia/tvary.py`. Tvary, ktoré pravidlo vzoru nevytvorí, sa
zapíšu ako výnimky:

```python
#  doména  1. pád   vzor     kmeň    typy          výnimky
P("med", "lekár", "chlap", "lekár", ("Osoba",)),
P("law", "listina", "žena", "listin", ("Dokument",), (("pl.2", "listín"),)),  # 2. pád mn. č. sa predlžuje
P("nat", "jazero", "mesto", "jazer", ("Miesto",), (("pl.2", "jazier"),)),
```

Vzory: `chlap`, `hrdina` (mužský životný), `dub`, `stroj` (mužský neživotný), `žena` (ženský),
`mesto` (stredný). Zatiaľ chýbajú `dedo`, `kuli`, `ulica`, `dlaň`, `kosť`, `srdce`, `vysvedčenie`
a `dievča`, lebo ich žiadne zo súčasných 30 slov nepotrebuje. Výsledok skontroluj v `TVARY.md`.

Nový prísudok (`je zdravý`, 1 argument typu Osoba):

```python
R("med", "Zdravý", "adj", "zdrav", (("Osoba",),)),
```

Potom `python3 -m suvetia.lexikon` pregeneruje `lexikon/lexikon.aisp`. Parser, generátor aj F4b
nové slová použijú automaticky. (Kontrola `len == 30` v `lexikon.py` je len pre túto 30×30 sadu, pri rozšírení ju zmeň.)

## Reprodukcia celej sady

```bash
python3 -m suvetia.generator --pocet 1000000 --seed 42 --vystup data
python3 -m suvetia.negativne --zdroj data/suvetia_000.jsonl.gz --na_kod 10000 --vystup data/negativne.jsonl.gz
(cd rust_validator && cargo build --release)
python3 -m suvetia.overenie --data data --rust rust_validator/target/release/aisp-hromadne
python3 -m pytest -q tests
```

Rovnaký `--seed` dá rovnaké vety.

## Formát záznamu

```json
{"id": "S0000001", "sk": "Ak sudca podpíše zmluvu, zmluva je platná.",
 "aisp": ["law:Podpíše(law:sudca,law:zmluva)⇒law:Platná(law:zmluva)"],
 "blok": "Rules", "sablona": "T01_ak", "domeny": ["law"], "jedna_domena": true,
 "klauzy": [["law:Podpíše", ["law:sudca", "law:zmluva"], true], ["law:Platná", ["law:zmluva"], true]]}
```

## Obmedzenia (čo to nie je)

- **Kontrolovaný jazyk, nie voľná slovenčina.** Parser pozná len 30 + 30 slov, 13 šablón, poradie
  „podmet – prísudok – predmet“ a vynechaný podmet. Iné poradie slov, čísla („zľava 30 %“), zámená
  ani rozkazovací spôsob nezvláda. Pozri test na 30 referenčných vetách vo `VYSLEDKY.md`.
- **Typovo správne ≠ zmysluplné.** „Ak strom rastie, faktúra je zaplatená“ je typovo aj logicky v poriadku,
  ale príčinne nezmyselná. Typy zabránia nezmyslom ako „server je pikantný“, nie náhodným súvislostiam.
- **Parser a generátor zdieľajú lexikón**, takže 100 % zhoda na miliónovej sade overuje konzistenciu
  a determinizmus, nie robustnosť na cudzom texte. Na to slúžia referenčné vety a negatívne testy.
- Iba prítomný čas, 3. osoba jednotného čísla.
