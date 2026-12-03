# Výsledky — milión zložených súvetí

Dátum: 2026-12-03 · seed 42 · celé overenie trvá ~50 s na 4 jadrách (`python3 -m suvetia.overenie`)

## Súhrn

| Čo | Výsledok |
|---|---|
| Vygenerovaných súvetí | **1 000 000** (všetky rôzne) |
| Z lexikónu | 30 podmetov × 30 prísudkov, 10 domén, 12 typov → **501** typovo správnych klauz (podmet + prísudok [+ predmet]) |
| Šablón | 13, každá presne 1/13 (76 923–76 924 viet) |
| **F2 parser: veta → AISP presne ako generátor** | **1 000 000 / 1 000 000** |
| **F4b: falošné poplachy na správnych vetách** | **0 / 1 000 000** |
| **F4b / F2: pokazené vstupy odhalené so správnym kódom** | **137 692 / 137 692** |
| Oficiálny validator (Rust crate `aisp`) na správnych dokumentoch | 1 000 000 × Platinum (δ 0,82–0,91) |
| **Oficiálny validator na sémanticky pokazených dokumentoch** | **77 692 / 77 692 × Platinum**, teda ani jeden neodhalil |
| 30 ručne písaných viet z prvého testu (mimo generátora) | **14 / 30** preložených, zvyšných 16 s presným chybovým kódom |

## Negatívne testy (matica)

Každý riadok: zámerne pokazený vstup → kód, ktorý vrátila F4b/F2.

| Pokazené | Ako | Počet | Odhalené správne |
|---|---|---|---|
| AISP `⊘-arity` | predikátu uberieme alebo pridáme argument | 10 000 | 10 000 |
| AISP `⊘-sort` | argument zlého typu (`law:Podpíše(law:sudca,tra:auto)`) | 10 000 | 10 000 |
| AISP `⊘-lex` | neznámy predikát / term | 10 000 | 10 000 |
| AISP `⊘-impl` | otočená implikácia oproti vete | 10 000 | 10 000 |
| AISP `⊘-neg` | jeden atóm znegovaný oproti vete | 10 000 | 10 000 |
| AISP `⊘-exh` | v `⟦Γ:Match⟧` chýba posledná vetva | 10 000 | 10 000 |
| AISP `⊘-disj` | v `match 3` chýba `¬A` v druhej vetve | 7 692 | 7 692 |
| AISP `⊘-map` | iný (typovo správny) argument, než hovorí veta | 10 000 | 10 000 |
| SK `⊘-zhoda` | zlý rod prídavného mena („cesta je mokrý“) | 10 000 | 10 000 |
| SK `⊘-sort` | typovo nezmyselná klauza („server je pikantný“) | 10 000 | 10 000 |
| SK `⊘-lex` | neznáme slovo | 10 000 | 10 000 |
| SK `⊘-arity` | chýbajúci predmet („sudca podpíše“) | 10 000 | 10 000 |
| SK `⊘-pad` | predmet v zlom páde („sudca podpíše zmluve“, „vyhrá zápasu“) | 10 000 | 10 000 |
| SK `⊘-cislo` | podmet v množnom čísle („Študenti podpíše objednávku“) | 10 000 | 10 000 |

`⊘-disj` má menej prípadov, lebo sa dá vyrobiť len zo šablóny `T05_match3`, ktorá má v zdrojovom súbore 7 692 viet.

**Oficiálny validator** dostal všetkých 77 692 pokazených AISP dokumentov a každý ohodnotil Platinum.
To potvrdzuje zistenie z `FINDINGS.md` (aisp-open-core) na 10 000-krát väčšej vzorke: validator meria
hustotu symbolov a štruktúru blokov, nie význam. Rust crate `aisp` 0.1.0 má ten istý algoritmus ako npm
`aisp-validator` (`δ = 0,4 × bloky + 0,6 × väzby`). Overené na zdrojovom kóde aj zhodným δ na rovnakom dokumente.

## Skloňovanie

Každé z 30 podstatných mien má vzor (chlap, hrdina, dub, stroj, žena, mesto) a z neho sa generuje
všetkých 12 tvarov (6 pádov × 2 čísla) = **360 tvarov**. Ručne sú zapísané len výnimky, ktoré pravidlo
vzoru nevytvorí: 23 tvarov, napr. `zmlúv`, `vetiev`, `áut`, `vetra`, `servera`, `snehu`, `zákazníci`.
Rytmický zákon (`faktúram`, ale `cestám`) a pravopis mäkkých spoluhlások (`daždi`, `učitelia`) rieši
generátor. Žiadne dva rôzne lemy nemajú spoločný tvar. Tabuľka všetkých tvarov: [TVARY.md](TVARY.md).

Parser vďaka tomu rozpozná slovo v ľubovoľnom páde a čísle. Ak je v zlom páde, povie ktorý tvar čakal:

```
Sudca podpíše zmluve.          ⊘-pad: 'zmluve' je 3. alebo 6. pád j. č. od 'zmluva'; predmet má byť v 4. páde: 'zmluvu'
Pacient je alergický na lieku. ⊘-pad: 'lieku' je 2. alebo 3. alebo 6. pád j. č. od 'liek'; predmet má byť v 4. páde: 'liek'
Sudca podpíše zmluvy.          ⊘-cislo: 'zmluvy' je 2. pád j. č. / 1. alebo 4. pád mn. č. od 'zmluva'; …
```

Milión súvetí sa tým nezmenil: vygenerované 4. pády sú zhodné s pôvodnými ručne zapísanými
(overené porovnaním obsahu všetkých súborov).

## 30 referenčných viet (mimo generátora)

Toto je jediný test na texte, ktorý nevznikol z lexikónu a šablón. Je preto najúprimnejším meradlom toho,
ako ďaleko je kontrolovaný jazyk od bežnej slovenčiny.

| Výsledok | Počet | Vety |
|---|---|---|
| OK | 14 | 02, 03, 04, 06, 07, 08, 10, 11, 14, 20, 26, 27, 28, 30 |
| `⊘-lex` (slovo mimo lexikónu) | 10 | 01, 22 (`30 %`), 12, 21 (`sneží`, `vezmi si`), 15 (`neistá`), 16 (`neplatná`), 17 (`spokojný`), 18 (`korenie`), 24 (`ide`), 25 (`liečený`) |
| `⊘-arity` | 6 | **05, 09, 19 = zámerné chyby arity z pôvodnej sady** · 13, 23 (`učiteľ učí` bez predmetu) · 29 (`tím vyhrá` bez predmetu) |

- Elipsa podmetu pomohla 4 vetám (26, 27, 28, 30), napr. „…; **ak nepodpíše, nie je platná**“. Pred jej doplnením prešlo 10/30.
- Zo zámerných chýb arity pôvodnej sady (05, 09, 17, 19, 27) sú 05, 09 a 19 odhalené ako `⊘-arity`.
  Veta 17 skončí skôr na `⊘-lex` (spokojný). Veta 27 je v tomto lexikóne správna, lebo `Odpovie` tu má aritu 1.
- `učí` a `vyhrá` sa v slovenčine bežne používajú aj bez predmetu. Lexikón by mohol mať dve varianty
  (`Učí/1` aj `Učí/2`). To je rozhodnutie o lexikóne, nie chyba parsera.

## Rozloženie

**Šablóny:** po 76 923 (T01 má 76 924).

**V jednej doméne vs. naprieč doménami:** 106 530 (10,7 %) vs. 893 470.
Cieľ bol 50/50, ale v jednej doméne je len 3–9 typovo správnych klauz (napr. `med`: iba
`Berie(pacient,liek)`, `Alergický(pacient,liek)`, `Diagnostikovaný(pacient)`). Pre 12 z 13 šablón
generátor **vyčerpal všetky možné vety v jednej doméne**. Viac sa dá len rozšírením lexikónu
(viac podmetov alebo prísudkov na doménu). Pri voľbe medzi vyváženými šablónami a pomerom 50/50
v doménach vyhrali šablóny, inak by `T05_match3` tvorila 40 % sady.

| Počet domén vo vete | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Viet | 106 530 | 23 910 | 164 734 | 323 790 | 254 040 | 101 007 | 22 454 | 3 141 | 382 | 12 |

**Výskyt domén** (veta sa počíta pri každej doméne, ktorú obsahuje): gas 673 572 · law 641 696 · edu 577 539 ·
biz 515 623 · med 487 621 · it 429 752 · spo 380 998 · tra 129 207 · met 90 461 · nat 79 349.
Domény `met`, `nat` a `tra` sú zriedkavejšie, lebo ich prísudky prijímajú málo typov
(`Rastie`, `Ohne` len Rastlina, `Prší` žiadny argument).

## Čo tieto čísla znamenajú a čo nie

- **1 000 000 / 1 000 000 pre F2** znamená, že parser je deterministický a presne inverzný ku generátoru.
  Keďže oba zdieľajú lexikón a šablóny, nemeria to schopnosť rozumieť cudziemu textu. Na to sú
  referenčné vety (14/30).
- **0 falošných poplachov + 137 692 / 137 692 odhalených** je silnejšie tvrdenie: F4b nie je ani
  „všetko zamietni“, ani „všetko prepusť“. Na každý zo 7 typov sémantických chýb z ADR‑002 a na
  6 typov chýb vo vete odpovie presne správnym kódom.
- Pokazené vstupy vznikli **jednou mutáciou** správnej vety. Viac chýb naraz ani chyby, ktoré
  náhodou zachovajú význam, sada netestuje.
- **Typovo správne ≠ zmysluplné:** „Ak strom rastie, faktúra je zaplatená“ je typovo aj logicky v poriadku.
  Typy vylúčia „server je pikantný“, nie náhodné súvislosti.
- `⟦Ε⟧` v dokumentoch sa prepočítava z výsledku F4b (R4 z ADR‑002), nie je napevno.
