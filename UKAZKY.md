# Ukážky súvetí

Po dve vety z každej šablóny (jedna v jednej doméne, jedna naprieč doménami), náhodne z `data/suvetia_000.jsonl.gz`.


## T01_ak — Ak A, B. (podraďovacie (podmienka))

**Ak databáza neodpovie, databáza nie je dostupná.**  
_jedna doména: it_
```
⟦Γ:Rules⟧
¬it:Odpovie(it:databáza)⇒¬it:Dostupná(it:databáza)
```

**Ak je zákazník mokrý, recept obsahuje žalobu.**  
_domény: biz, gas, law, met_
```
⟦Γ:Rules⟧
met:Mokrá(biz:zákazník)⇒gas:Obsahuje(gas:recept,law:žaloba)
```


## T02_ak_a — Ak A a B, C. (podmienka s konjunkciou)

**Ak jedlo nie je pikantné a kuchár nepripraví recept, kuchár pripraví jedlo.**  
_jedna doména: gas_
```
⟦Γ:Rules⟧
¬gas:Pikantné(gas:jedlo)∧¬gas:Pripraví(gas:kuchár,gas:recept)⇒gas:Pripraví(gas:kuchár,gas:jedlo)
```

**Ak kuchár nedostane zľavu a študent neodpovie, hráč nie je unavený.**  
_domény: biz, edu, gas, it, spo_
```
⟦Γ:Rules⟧
¬biz:Zľava(gas:kuchár)∧¬it:Odpovie(edu:študent)⇒¬spo:Unavený(spo:hráč)
```


## T03_ak_alebo — Ak A alebo B, C. (podmienka s disjunkciou)

**Ak učiteľ učí študenta alebo študent je pripravený, skúška je pripravená.**  
_jedna doména: edu_
```
⟦Γ:Rules⟧
edu:Učí(edu:učiteľ,edu:študent)∨edu:Pripravený(edu:študent)⇒edu:Pripravený(edu:skúška)
```

**Ak objednávka obsahuje recept alebo kuchár učí hráča, používateľ podpíše objednávku.**  
_domény: biz, edu, gas, it, law, spo_
```
⟦Γ:Rules⟧
gas:Obsahuje(biz:objednávka,gas:recept)∨edu:Učí(gas:kuchár,spo:hráč)⇒law:Podpíše(it:používateľ,biz:objednávka)
```


## T04_inak — Ak A, B; inak C. (match 2 (ak–inak))

**Ak je učiteľ hodnotený, študent je hodnotený; inak učiteľ nie je pripravený.**  
_jedna doména: edu_
```
⟦Γ:Match⟧
edu:Hodnotený(edu:učiteľ)⇒edu:Hodnotený(edu:študent)
¬edu:Hodnotený(edu:učiteľ)⇒¬edu:Pripravený(edu:učiteľ)
```

**Ak databáza obsahuje liek, žaloba nie je zaplatená; inak používateľ učí hráča.**  
_domény: biz, edu, gas, it, law, med, spo_
```
⟦Γ:Match⟧
gas:Obsahuje(it:databáza,med:liek)⇒¬biz:Zaplatená(law:žaloba)
¬gas:Obsahuje(it:databáza,med:liek)⇒edu:Učí(it:používateľ,spo:hráč)
```


## T05_match3 — Ak A, X; ak B, Y; inak Z. (match 3 (ak–ak–inak))

**Ak skúška nie je hodnotená, študent je pripravený; ak je skúška pripravená, študent neučí učiteľa; inak učiteľ je pripravený.**  
_jedna doména: edu_
```
⟦Γ:Match⟧
¬edu:Hodnotený(edu:skúška)⇒edu:Pripravený(edu:študent)
edu:Hodnotený(edu:skúška)∧edu:Pripravený(edu:skúška)⇒¬edu:Učí(edu:študent,edu:učiteľ)
edu:Hodnotený(edu:skúška)∧¬edu:Pripravený(edu:skúška)⇒edu:Pripravený(edu:učiteľ)
```

**Ak hráč pripraví recept, študent je unavený; ak je pacient unavený, kuchár nie je pripravený; inak študent je diagnostikovaný.**  
_domény: edu, gas, med, spo_
```
⟦Γ:Match⟧
gas:Pripraví(spo:hráč,gas:recept)⇒spo:Unavený(edu:študent)
¬gas:Pripraví(spo:hráč,gas:recept)∧spo:Unavený(med:pacient)⇒¬edu:Pripravený(gas:kuchár)
¬gas:Pripraví(spo:hráč,gas:recept)∧¬spo:Unavený(med:pacient)⇒med:Diagnostikovaný(edu:študent)
```


## T13_ak_ak — Ak A, B; ak nie-A, C. (match 2 (ak–ak nie, s elipsou))

**Ak tím skóruje, hráč nevyhrá zápas; ak neskóruje, hráč je unavený.**  
_jedna doména: spo_
```
⟦Γ:Match⟧
spo:Skóruje(spo:tím)⇒¬spo:Vyhrá(spo:hráč,spo:zápas)
¬spo:Skóruje(spo:tím)⇒spo:Unavený(spo:hráč)
```

**Ak server neobsahuje liek, auto je preplnené; ak obsahuje, študent nepripraví jedlo.**  
_domény: edu, gas, it, med, tra_
```
⟦Γ:Match⟧
¬gas:Obsahuje(it:server,med:liek)⇒tra:Preplnená(tra:auto)
gas:Obsahuje(it:server,med:liek)⇒¬gas:Pripraví(edu:študent,gas:jedlo)
```


## T06_a — A a B. (priraďovacie zlučovacie)

**Server nebeží a používateľ odpovie.**  
_jedna doména: it_
```
⟦Γ:Rules⟧
¬it:Beží(it:server)∧it:Odpovie(it:používateľ)
```

**Učiteľ pripraví liek a kuchár zamietne recept.**  
_domény: edu, gas, law, med_
```
⟦Γ:Rules⟧
gas:Pripraví(edu:učiteľ,med:liek)∧law:Zamietne(gas:kuchár,gas:recept)
```


## T07_alebo — A alebo B. (priraďovacie vylučovacie)

**Databáza nebeží alebo používateľ neodpovie.**  
_jedna doména: it_
```
⟦Γ:Rules⟧
¬it:Beží(it:databáza)∨¬it:Odpovie(it:používateľ)
```

**Server je dostupný alebo strom sa zlomí.**  
_domény: it, nat, tra_
```
⟦Γ:Rules⟧
it:Dostupná(it:server)∨tra:Zlomí(nat:strom)
```


## T08_ale — A, ale B. (priraďovacie odporovacie)

**Sudca nepodpíše žalobu, ale žaloba je platná.**  
_jedna doména: law_
```
⟦Γ:Rules⟧
¬law:Podpíše(law:sudca,law:žaloba)∧law:Platná(law:žaloba)
```

**Používateľ vyhrá žalobu, ale pacient učí zákazníka.**  
_domény: biz, edu, it, law, med, spo_
```
⟦Γ:Rules⟧
spo:Vyhrá(it:používateľ,law:žaloba)∧edu:Učí(med:pacient,biz:zákazník)
```


## T09_retaz — Ak A, B, a ak B, C. (reťaz implikácií)

**Ak je skúška hodnotená, učiteľ je pripravený, a ak je učiteľ pripravený, učiteľ je hodnotený.**  
_jedna doména: edu_
```
⟦Γ:Rules⟧
edu:Hodnotený(edu:skúška)⇒edu:Pripravený(edu:učiteľ)
edu:Pripravený(edu:učiteľ)⇒edu:Hodnotený(edu:učiteľ)
```

**Ak hráč učí učiteľa, pacient zamietne objednávku, a ak pacient zamietne objednávku, pacient neučí kuchára.**  
_domény: biz, edu, gas, law, med, spo_
```
⟦Γ:Rules⟧
edu:Učí(spo:hráč,edu:učiteľ)⇒law:Zamietne(med:pacient,biz:objednávka)
law:Zamietne(med:pacient,biz:objednávka)⇒¬edu:Učí(med:pacient,gas:kuchár)
```


## T10_ak_za — B, ak A. (podmienka za hlavnou vetou)

**Strom sa ohne, ak strom vysychá.**  
_jedna doména: nat_
```
⟦Γ:Rules⟧
nat:Vysychá(nat:strom)⇒nat:Ohne(nat:strom)
```

**Sudca zamietne zmluvu, ak je tím unavený.**  
_domény: law, spo_
```
⟦Γ:Rules⟧
spo:Unavený(spo:tím)⇒law:Zamietne(law:sudca,law:zmluva)
```


## T11_iba_ak — B, iba ak A. (nutná podmienka)

**Databáza odpovie, iba ak databáza nebeží.**  
_jedna doména: it_
```
⟦Γ:Rules⟧
it:Odpovie(it:databáza)⇒¬it:Beží(it:databáza)
```

**Vlak beží, iba ak sudca beží.**  
_domény: it, law, tra_
```
⟦Γ:Rules⟧
it:Beží(tra:vlak)⇒it:Beží(law:sudca)
```


## T12_ak_oboje — Ak A, B a C. (podmienka s dvoma následkami)

**Ak je študent pripravený, študent neučí učiteľa a učiteľ je hodnotený.**  
_jedna doména: edu_
```
⟦Γ:Rules⟧
edu:Pripravený(edu:študent)⇒¬edu:Učí(edu:študent,edu:učiteľ)∧edu:Hodnotený(edu:učiteľ)
```

**Ak zákazník učí hráča, kuchár zamietne zmluvu a zmluva neobsahuje recept.**  
_domény: biz, edu, gas, law, spo_
```
⟦Γ:Rules⟧
edu:Učí(biz:zákazník,spo:hráč)⇒law:Zamietne(gas:kuchár,law:zmluva)∧¬gas:Obsahuje(law:zmluva,gas:recept)
```

# Ukážky negatívnych testov


**⊘-arity** (pokazený AISP)  
veta: Študent podpíše objednávku, ale zákazník vyhrá zápas.
```
správne: law:Podpíše(edu:študent,biz:objednávka)∧spo:Vyhrá(biz:zákazník,spo:zápas)
pokazené: law:Podpíše(edu:študent,biz:objednávka)∧spo:Vyhrá(biz:zákazník)
```


**⊘-sort** (pokazený AISP)  
veta: Študent podpíše objednávku, ale zákazník vyhrá zápas.
```
správne: law:Podpíše(edu:študent,biz:objednávka)∧spo:Vyhrá(biz:zákazník,spo:zápas)
pokazené: law:Podpíše(nat:strom,biz:objednávka)∧spo:Vyhrá(biz:zákazník,spo:zápas)
```


**⊘-lex** (pokazený AISP)  
veta: Študent podpíše objednávku, ale zákazník vyhrá zápas.
```
správne: law:Podpíše(edu:študent,biz:objednávka)∧spo:Vyhrá(biz:zákazník,spo:zápas)
pokazené: law:Podpíše(edu:študent,biz:objednávka)∧spo:Vyhrá(biz:zákazník,spo:bicykel)
```


**⊘-impl** (pokazený AISP)  
veta: Ak zákazník zamietne zmluvu a učiteľ nepodpíše faktúru, vlak nie je preplnený.
```
správne: law:Zamietne(biz:zákazník,law:zmluva)∧¬law:Podpíše(edu:učiteľ,biz:faktúra)⇒¬tra:Preplnená(tra:vlak)
pokazené: ¬tra:Preplnená(tra:vlak)⇒law:Zamietne(biz:zákazník,law:zmluva)∧¬law:Podpíše(edu:učiteľ,biz:faktúra)
```


**⊘-neg** (pokazený AISP)  
veta: Študent podpíše objednávku, ale zákazník vyhrá zápas.
```
správne: law:Podpíše(edu:študent,biz:objednávka)∧spo:Vyhrá(biz:zákazník,spo:zápas)
pokazené: law:Podpíše(edu:študent,biz:objednávka)∧¬spo:Vyhrá(biz:zákazník,spo:zápas)
```


**⊘-exh** (pokazený AISP)  
veta: Ak cesta nie je preplnená, auto stojí; ak je preplnená, auto je preplnené.
```
správne: ¬tra:Preplnená(tra:cesta)⇒tra:Stojí(tra:auto) ; tra:Preplnená(tra:cesta)⇒tra:Preplnená(tra:auto)
pokazené: ¬tra:Preplnená(tra:cesta)⇒tra:Stojí(tra:auto)
```


**⊘-disj** (pokazený AISP)  
veta: Ak je žaloba platná, sudca podpíše žalobu; ak sudca zamietne žalobu, sudca podpíše zmluvu; inak zmluva nie je platná.
```
správne: law:Platná(law:žaloba)⇒law:Podpíše(law:sudca,law:žaloba) ; ¬law:Platná(law:žaloba)∧law:Zamietne(law:sudca,law:žaloba)⇒law:Podpíše(law:sudca,law:zmluva) ; ¬law:Platná(law:žaloba)∧¬law:Zamietne(law:sudca,law:žaloba)⇒¬law:Platná(law:zmluva)
pokazené: law:Platná(law:žaloba)⇒law:Podpíše(law:sudca,law:žaloba) ; law:Zamietne(law:sudca,law:žaloba)⇒law:Podpíše(law:sudca,law:zmluva) ; ¬law:Platná(law:žaloba)∧¬law:Zamietne(law:sudca,law:žaloba)⇒¬law:Platná(law:zmluva)
```


**⊘-map** (pokazený AISP)  
veta: Študent podpíše objednávku, ale zákazník vyhrá zápas.
```
správne: law:Podpíše(edu:študent,biz:objednávka)∧spo:Vyhrá(biz:zákazník,spo:zápas)
pokazené: law:Podpíše(it:používateľ,biz:objednávka)∧spo:Vyhrá(biz:zákazník,spo:zápas)
```


**⊘-zhoda** (pokazená veta)  
správne: Hráč učí pacienta, ale učiteľ je unavený.  
pokazené: **Hráč učí pacienta, ale učiteľ je unavené.**


**⊘-sort** (pokazená veta)  
správne: Študent podpíše objednávku, ale zákazník vyhrá zápas.  
pokazené: **Študent podpíše vlak, ale zákazník vyhrá zápas.**


**⊘-lex** (pokazená veta)  
správne: Študent podpíše objednávku, ale zákazník vyhrá zápas.  
pokazené: **Študent podpíše objednávku, ale počítač vyhrá zápas.**


**⊘-arity** (pokazená veta)  
správne: Študent podpíše objednávku, ale zákazník vyhrá zápas.  
pokazené: **Študent podpíše objednávku, ale zákazník vyhrá.**
