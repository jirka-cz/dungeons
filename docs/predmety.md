# Předměty a kořist

## Jak to funguje teď (v1.5.0)
- **Sloty výbavy:** hlavní ruka, druhá ruka, hlava, krk, plášť, hruď, rukavice, nohy, boty, 2 prsteny (`EQUIP_ORDER` v `js/items.js`).
- **Zbraně:** obouruční zbraň dává ≈ 1,9× útoku jednoruční. Zbraň v druhé ruce dává 70 % útoku (dvě zbraně).
- Třída smí nosit jen své typy zbraní a jen legendárky a sety určené pro ni (`canClassUse`).
- **Od v1.19 má zbroj 4 materiály** (jako WoW): látka < kůže < kroužky < plát. Třída nosí svůj materiál (`armor` v `CLASSES`) a všechny lehčí: **mág a černokněžník jen látku, lovec kůži, druid kroužky, válečník plát.** Kontroluje `canWearArmorType`.
- **Mág a černokněžník (od v1.20.5):** v levé ruce **Kniha kouzel** (jen jedna, jen levá ruka), v pravé **hůl, jednoruční meč nebo palcát** – nebo nic. Hůl je obouruční, ale s knihou jde držet (výjimka v `handsOk`). Kniha má útok jako hůl, ale **platí jen s prázdnou pravou rukou**; se zbraní dává jen sílu dovedností (`heroStats`). Hůlka je vyřazená (nepadá, typ zůstává jen kvůli starým předmětům).
- **Batoh** má 40 míst, **truhla** 60 (sdílená).

### Rarity (`RARITIES`)
| Rarita | Barva | Afixy | Od riftu | Odolnost | Kdo smí nosit |
|---|---|---|---|---|---|
| Běžný | šedá | 0 | 1 | 30 | všichni (zbraně podle třídy) |
| Neobvyklý | zelená | 1 | 1 | 40 | všichni (zbraně podle třídy) |
| Epický | fialová | 2 + hlavní atribut (od v1.19.3) | 4 | 50 | všichni (zbraně podle třídy) |
| Legendární | oranžová | 3 + hlavní atribut + unikátní efekt | 10 | 60 | jen třídy v `cls` |
| Diamantový (set) | tyrkysová | 2 + hlavní atribut | 16 | 60 | jen třídy v `cls` |

### Atributy (`ATTRS`, `ATTR_FX`)
| Atribut | Pro všechny | Navíc pro třídu s tímto hlavním atributem |
|---|---|---|
| Síla | +0,5 obrany za bod | +1 % útoku za bod (válečník) |
| Obratnost | +0,1 % krit. šance za bod | +1 % útoku za bod (lovec, druid) |
| Intelekt | +0,2 % všech odolností za bod | +1 % útoku za bod (mág, černokněžník, druid) |
| Výdrž | +1 % života za bod | – |
| Moudrost | +1,5 % obnovy zdroje za bod (válečník +1 % generování zuřivosti) | – |

- Afix atributu: 3 body × (1 + úroveň/50), strop na úrovni 100 (viz Hody afixů níže). Stejná křivka jako „% útok“, takže hlavní atribut je pro svou třídu o kousek lepší než obecný útok a pro ostatní je slabší.
- Legendárky a sety mají hlavní atribut své třídy vždy jako základní stat (≈ 1,6× afixu). **Epické předměty od v1.19.3 také** (1× afixu, navíc ke svým 2 náhodným vlastnostem), aby lepší rarita na stejné úrovni byla lepší.
- Afix „% života“ (vitalita) z náhodných afixů nahradila Výdrž. Staré předměty s ním fungují dál.

### Odolnosti na předmětech (v1.4, `RES_ITEM_CAP`)
- **Na jednom předmětu je nejvýš 10 % proti jednomu živlu** (všechny odolnosti + konkrétní živel dohromady), i u legendárek a setů. Hlídá to `capItemRes` při vzniku předmětu.
- Zdroje: lehká zbroj a plášť max 3 % všech odolností, afix „všechny odolnosti“ max 4 %, afix jednoho živlu max 6 %, legendárky max 8 %.
- Intelekt +0,2 % všech odolností za bod. Strop postavy zůstává 60 %.
- Orientačně: mág ve fialové výbavě na úrovni 35 ≈ 17 %, v samých legendárkách na úrovni 100 ≈ 50 %.
- Starší předměty se jednou při načtení ořežou na 10 % (migrace `resCap14`).

### Materiál zbroje (`ARMOR_WEIGHT`, `ARMOR_ORDER`, `armor` v `ITEM_TYPES`) – od v1.19
| Materiál | Typy (hlava, hruď, ruce, nohy, boty) | Navíc k základu slotu | Nosí |
|---|---|---|---|
| Látková | kápě / čelenka, róba, látkové rukavice, látkové kalhoty, sandály | všechny odolnosti (1 % + 0,02 % za úroveň, max 3 %) | všichni |
| Kožená | kožená čapka, kožená vesta, kožené rukavice, kožené kalhoty, kožené boty | obrana (0,5 + 0,06 za úroveň) + odolnosti (max 1,5 %) | lovec, druid, válečník |
| Kroužková | kroužková kukla, kroužková zbroj, kroužkové rukavice, kroužkové nohavice, kroužkové boty | obrana (0,8 + 0,1 za úroveň) | druid, válečník |
| Plátová | helma, kyrys, kovové rukavice, nohavice, plátové boty | obrana (1 + 0,12 za úroveň) | válečník |

- Róba a vesta mají na hrudi méně obrany než kyrys (róba nejméně).
- Popisek ukazuje materiál („látková zbroj“ …), u nevhodné postavy červeně, kdo ho nosí a jaký materiál smí ona.
- Plášť, šperky a zbraně váhu nemají.

### Afixy (`AFFIXES`) – 60 druhů + rodiny
Každý afix má `v0` (hodnota na úrovni 1, roste do úrovně 100), `w` (jak často padá, výchozí 1) a případně `slots` (jen na určitých druzích předmětů). Výběr je vážený, atributy padají častěji, speciální bonusy méně.

| Skupina | Afixy |
|---|---|
| Atributy | síla, obratnost, intelekt, výdrž, moudrost |
| Útok | % útok, síla dovedností, rychlost útoku a sesílání, **rychlost sesílání**\*, **rychlost útoku zbraní**\*, krit. šance, krit. poškození, poškození 6 elementů, **poškození elitám a strážcům**, **poškození nemrtvým / šelmám / démonům**, poškození oslabeným (pod 30 %), poškození v čase, ignoruje zbroj, ignoruje odolnosti, šance zaútočit dvakrát, šance omráčit, síla mazlíčků |
| Rodina „zbraň“\* | **+% poškození se sekerou / s mečem / s holí…** (platí, jen když zbraň držíš; na zbrani vždy její typ, chytrá kořist bere zbraně tvé třídy) |
| Rodina „dovednost“ | **+% poškození konkrétní dovednosti** (např. Ohnivá koule); chytrá kořist bere dovednosti tvé třídy včetně talentových |
| Zdroj | **max. zdroj**, **obnova zdroje**, **generování zdroje**, **cena dovedností**\*, přebíjení\*, **zdroj za zabití** |
| Obrana | obrana, vysávání, úhyb, blok, regenerace, léčení, **léčení za zabití**, trny, odolnosti 5 elementů + všechny, **méně poškození od elit**, **od střel**, **z plošných útoků**, **kratší zmrazení a zpomalení**, **rychlost pohybu** (jen boty) |
| Kořist | zlato, lepší kořist, **šance na předmět**, **zkušenosti** |

\* jen na zbraních, levé ruce, rukavicích, šperkech a hlavě (jako v Diablu 3).

Nepřátelé mají druh `fam` v `MONSTERS` a `BOSSES`: nemrtví (zombie, kostlivci, nadutec, Lich, Kostěný král), šelmy (netopýr, pavouk, ledový vlk, Pavoučí královna), démoni (ohnivý skřet, pekelný pes, Pekelný démon), ostatní bez bonusu. Elity a strážci riftu se počítají jako „elity“.

### Legendárky (`LEGENDARIES`) – 17
| Třída | Legendárky |
|---|---|
| Válečník | Sekera Krvavého měsíce, Štít Věčné hlídky, Fénixova zbroj*, Nohavice Kamenné kůže*, Amulet Popravčího* |
| Mág | Kniha věčného ohně, Koruna Mrazivého krále, Kniha Hvězdného prachu, Róba Tisíce run* (nově rychlost sesílání) |
| Černokněžník | Prsten Prázdnoty, Kniha Žnece duší, Plášť Stínochodce*, Róba Tisíce run*, Prsten Vyvolávače* |
| Lovec | Boty Větrného běžce (sandály), Luk Orlího oka, Plášť Stínochodce*, Amulet Popravčího*, Prsten Vyvolávače* |
| Druid | Hůl Srdce dubu, Koruna z parohů, Fénixova zbroj*, Nohavice Kamenné kůže*, Prsten Vyvolávače* |

\* sdílí víc tříd.

### Sety (`SETS`) – 6 dílů, bonusy za 1, 3 a 6
| Set | Třída |
|---|---|
| Zbroj Titána | válečník |
| Odkaz Arcimága | mág |
| Pakt Prázdnoty | černokněžník |
| Stínový lovec | lovec |
| Strážce Hvozdu | druid |

### Chytrá kořist (`makeItem` s parametrem třídy)
- 80 % padajících předmětů je „chytrých“ (pro třídu hráče), obchodník prodává vždy chytré.
- Chytrá legendárka/set: 85 % šance, že je pro tvou třídu (jako Diablo 3). Zbytek jde do truhly pro jinou postavu nebo na prodej.
- Chytrá zbroj: v 70 % nejtěžší materiál, který třída smí, jinak jakýkoli z dovolených – nikdy nic, co nosit nesmí.
- Chytrý předmět s afixy: 40 % šance, že jeden afix nahradí hlavní atribut třídy.
- **Porovnání předmětů** (`itemScore`, `statWeight`) počítá s třídou, drženou zbraní a dovednostmi na liště: hlavní atribut a bonus k držené zbrani nebo dovednosti na liště mají plnou váhu, cizí málo; rychlost sesílání se počítá jen kouzelníkům, rychlost útoku zbraní jen válečníkovi a lovci.

### Zásady balancu (research Diablo 3/4 a WoW, listopad 2026)
- Diablo 3: každý atribut má obranný účinek pro všechny (síla → zbroj, obratnost → úhyb, intelekt → odolnosti, vitalita → život) a hlavní atribut navíc zvyšuje poškození své třídy o 1 % za bod. Převzato, jen obratnost dává krit. šanci místo úhybu.
- WoW: těžká zbroj má víc obrany, látková ji má malou a kouzelníci spoléhají na intelekt. Od v1.19 převzaty všechny 4 materiály (WoW: mág látka, lovec kůže/kroužky, válečník plát); druid tu nosí kroužky.
- Chytrá kořist 85/15 % podle Diabla 3, aby legendárky pro jiné třídy nebyly otravně časté.
- Válečník: síla, výdrž, obrana (plátová zbroj, štít). Kouzelníci: intelekt, odolnosti (látková zbroj), síla elementu, přebíjení, rychlost sesílání, léčení.
- v1.3 (Grim Dawn, D3, WoW): Moudrost (ve WoW a Grim Dawnu „Spirit“) jako ve WoW a Grim Dawnu zrychluje obnovu many. Rychlost sesílání je oddělená od rychlosti útoku (WoW spell haste vs. attack haste, Grim Dawn casting speed). Bonusy k typu zbraně a ke konkrétní dovednosti podle Diabla 3/4, poškození elitám a od elit podle D3, poškození proti druhům nepřátel podle Grim Dawnu, rychlost pohybu jen na botách podle D3.

### Padání kořisti (v1.5)
**Kolik předmětů padá**
- Běžný nepřítel: 8 % × (1 + 0,01 × rift), elita: 45 % × (1 + 0,01 × rift), vynásobeno „šancí na předmět“ z výbavy.
- Strážce riftu (boss): 3–5 předmětů, nikdy šedý, epický a lepší mají dvojnásobnou váhu.
- Za dokončený rift (jen do 100 % postupu + boss) padne zhruba 12 předmětů v riftu 1, 15 v riftu 10–20, 20 v riftu 50 a 24 v riftu 100.

**Jak se losuje rarita** – váhy: šedá 100, zelená 30, fialová 6, oranžová 1, diamantová 0,3. Všechny kromě šedé se násobí (1 + lepší kořist). Lepší kořist = bonus riftu (`riftMf`) + výbava (afix štěstí, člověk +10 %). Fialová padá od riftu 4, oranžová od 10, diamantová od 16.

| Rift | Úr. předmětů | Lepší kořist z riftu | Šedá | Zelená | Fialová | Oranžová | Diamant |
|---|---|---|---|---|---|---|---|
| 1 | 3 | 0 % | 76,9 % | 23,1 % | – | – | – |
| 4 | 9 | +14 % | 70,9 % | 24,2 % | 4,9 % | – | – |
| 10 | 21 | +37 % | 66,4 % | 27,2 % | 5,5 % | 0,9 % | – |
| 16 | 33 | +55 % | 63,4 % | 29,4 % | 5,9 % | 1,0 % | 0,3 % |
| 20 | 41 | +64 % | 62,0 % | 30,6 % | 6,1 % | 1,0 % | 0,3 % |
| 30 | 61 | +84 % | 59,3 % | 32,7 % | 6,6 % | 1,1 % | 0,3 % |
| 50 | 101 | +110 % | 56,1 % | 35,3 % | 7,1 % | 1,2 % | 0,4 % |
| 100 | 201 | +142 % | 52,5 % | 38,2 % | 7,6 % | 1,3 % | 0,4 % |

Boss (od riftu 16): zelená 67 %, fialová 27 %, oranžová 4,5 %, diamant 1,3 %.

**Průměrně za jeden dokončený rift** (bez bonusů z výbavy):

| Rift | Šedé | Zelené | Fialové | Legendární | Diamantové |
|---|---|---|---|---|---|
| 1 | 6,1 | 5,8 | – | – | – |
| 10 | 7,2 | 5,7 | 1,7 | 0,28 (1 za ~3,5 riftu) | – |
| 20 | 7,3 | 6,3 | 1,8 | 0,30 (1 za ~3,3) | 0,09 (1 za ~11) |
| 50 | 8,7 | 8,2 | 2,2 | 0,36 (1 za ~2,8) | 0,11 (1 za ~9) |
| 100 | 10,5 | 10,4 | 2,6 | 0,43 (1 za ~2,3) | 0,13 (1 za ~8) |

Většinu vzácných předmětů dává boss. Čísla jsou spočítaná z herních funkcí (`rollRarity`, `populateRift`); při změně vah je přepočítat.

**Co roste s vyšším riftem:** úroveň předmětů (vyšší základní staty a strop afixů do úrovně 100), šance na předmět (+1 % za úroveň), lepší kořist (`riftMf`, zpomaluje se), odemykání rarit (4 / 10 / 16).

### Hody afixů (v1.5)
- Hodnota = základ × (1 + úroveň/50, strop na úrovni 100 → max 3×) × hod. Nejnižší hod roste s raritou (`AFFIX_FLOOR`, od v1.19.3): šedá a zelená 50 %, fialová 65 %, legendární a diamantová 72 %, mýtická 80 %.
- Hod je vychýlený k nízkým hodnotám (`affixRoll`, `q` v `RARITIES`). Vysoké hodnoty jsou vzácné a nejčastěji je mají legendárky:

| Rarita | Průměrný hod | Šance na hod nad 90 % |
|---|---|---|
| Zelená | 63 % | 7 % |
| Fialová | 76 % | 14 % |
| Legendární, diamantová | 84 % | 29 % |
| Mýtická | 92 % | 63 % |

- Výsledek (simulace, stejná úroveň, vlastní třída): zelený je lepší než fialový jen ve 0–2 % případů (dřív asi 20 %).

- Příklad „% útok“: úroveň 41 průměr 3,4–3,9 %, max 5,5 % (dřív průměr 5,2 %, max 6,1 %); úroveň 100 průměr 5,6–6,5 %, max 9 % (dřív průměr 8,9 %, max 10,5 %).
- Starší předměty si hodnoty nechávají.

### Prodej
- Ručně jen u obchodníka, výkup = čtvrtina nákupní ceny (v1.20.8, podrobně `docs/mesto.md`).

### Automatický prodej
- Nastavuje se po raritách v Nastavení i v okně postavy.
- Ve výchozím stavu je vypnutý pro všechny rarity (rozhodnutí v1.0.3, migrace `sellFix103`).

### Vzhled předmětů (v1.12)
- Ikony jsou hladké bílé symboly z game-icons.net (`js/item-icons.js`), každý typ předmětu má vlastní (meč, dýka, obouruční meč, sekera, palcát, kladivo, hůlka, hůl, luk, štít, kniha kouzel, helma, kápě, čelenka, kyrys, kroužková zbroj, kožená vesta, róba, kovové rukavice, rukavice, nohavice, kalhoty, boty, sandály, plášť, pláštěnka, amulet, talisman, prsten, pečetní prsten).
- **Dlaždice podle rarity** (styl C1): pozadí prosvícené barvou rarity a rámeček v její barvě, legendární a diamantové jemně září.
- **Očarování** (O1): kulatý znak živlu vpravo dole podle nejsilnějšího statu (`ENCHANTS`, `itemEnchant`): oheň, mráz, jed (příroda), stín, magie, zlato (zlato a lepší kořist), krev (vysávání). Šedé předměty očarování nemají. V popisku řádek „Očarování: …“.
- **Sety** (S1): znak setu v jeho barvě vlevo nahoře (`color`, `glyph` v `SETS`): Titán bronzový štít, Arcimág modrá hvězda, Stínový lovec zelená kápě, Pakt Prázdnoty fialový pentagram, Strážce Hvozdu zelený list.
- **Ohnisko** se od v1.12 jmenuje **Kniha kouzel** (starší předměty si název nechávají).
- **v1.19:** lovecké a druidí sety a Boty Větrného běžce jsou kožené (čapka, rukavice, kalhoty, boty). Staré kusy se převedou samy (`syncUniqueType`, migrace `gearRules119`/`uniqFix119`), nevhodné nasazené kusy jdou do batohu.
- **v1.20.5:** Kniha kouzel zpět jen do levé ruky (jedna), kouzelníci k ní smí hůl, jednoruční meč nebo palcát. Knižní legendárky a díly setů jsou levá ruka. Migrace `orbOff1205`: útok knih zpět ×5,7/3, kniha z pravé ruky do levé, druhá kniha do batohu.
- **v1.20.3:** Kniha kouzel jednoruční, smí do obou rukou (vráceno v 1.20.5). Útok se přepočítal ×3/5,7 (migrace `orb1h1203`).
- **v1.18:** Kniha kouzel je obouruční zbraň (dřív levá ruka). Sety upravené: Arcimág, Pakt Prázdnoty, Věčný plamen a Spálený král mají místo hole/hůlky/dýky knihu (Spálený král místo druhé knihy rukavice), Stínový lovec a Rudý měsíc lehké sandály a vestu místo těžkých kusů. Fénixova zbroj je od v1.18.1 kroužková a Nohavice Kamenné kůže kalhoty (sdílí je válečník a druid). Legendárky a sety se změněným typem se při načtení převedou na nový typ, hlavní atribut zůstane (`syncUniqueType`). Migrace `gearRules118`/`gearRules1181`/`orbFix118`/`uniqFix1181`: staré knihy dostanou útok, nevhodné nasazené kusy jdou do batohu a kouzelník, který přišel o zbraň, dostane knihu stejné úrovně (nejvýš epickou).

### Mýtický tier (v1.12)
- Nejvzácnější rarita (`mythic`, barva rudá). Nepadá losem rarity: **jen z bossů od podzemí 150, šance 1 %** na každého poraženého bosse (`MYTHIC_CHANCE`).
- Každý mýtický předmět je díl **mýtického setu své třídy** (5 setů po 6 dílech, `mythic: true` v `SETS`), chytrá kořist 85 % pro vlastní třídu:

| Třída | Set | Bonusy (1 / 3 / 6 dílů) |
|---|---|---|
| Válečník | Pekelný dobyvatel | +15 % útok, +10 % život / -12 % poškození, +25 % trny, +3 % vysávání / +50 % útok, +25 % dvojitý úder, +25 % život |
| Mág | Oko věčného plamene | +20 % síla dovedností, +15 % oheň / -20 % přebíjení, +15 % sesílání, +30 % krit. poškození / +50 % útok, +20 % ignoruje odolnosti, +20 % dvojitý úder |
| Černokněžník | Koruna spáleného krále | +20 % stín, +2 % vysávání / +40 % poškození v čase, +2 s, +5 % odolnosti / +50 % útok, +60 % mazlíčci, +4 % vysávání |
| Lovec | Lov rudého měsíce | +5 % krit., +15 % mazlíčci / +40 % krit. poškození, +12 % rychlost zbraní, +15 % průraz / +50 % útok, poprava, +40 % mazlíčci |
| Druid | Srdce hořícího hvozdu | +20 % příroda, +15 % léčení / regenerace, +12 % sesílání, +5 % odolnosti / +50 % útok, +60 % mazlíčci, +25 % život |

- Statistiky: násobek základu 1,9, 4 afixy s nejlepším hodem (`q` 0,7), hlavní atribut třídy 2,2× afixu, odolnost 80.
- **Vzhled:** bez rámečku, živý ohnivý prstenec (animace SVG) a rudě žhnoucí ikona; na zemi z předmětu stoupají jiskry.
- **Efekty na postavě** (`mythicPieces`): **3 díly = planoucí oči**, **6 dílů = hořící postava**. V inventáři animace na panáčkovi (`startDollFx` v `js/ui.js`), v podzemí oči a plameny kolem hrdiny (`drawHero` v `js/engine.js`). Vidí to i spoluhráči.

## Kde v kódu
- `js/items.js` – data, atributy, váha zbroje, generování předmětů (`makeItem`), třídy předmětů (`itemClasses`, `canClassUse`), popisky statů (`STAT_LABELS`), skóre, ceny;
- `js/classes.js` – `main` (hlavní atribut) a `armor` (preferovaná zbroj) u tříd;
- `js/entities.js` – přepočet atributů a bonusů v `heroStats()`, bonusy proti elitám a druhům nepřátel (`dealDamage`), obrana proti elitám, střelám a plochám (`hurtHero`, projektily, `updateHazards`), padání kořisti;
- `js/skills.js` – rychlost sesílání / útoku zbraní u základního útoku;
- `js/inventory.js` – nasazování, batoh, truhla, prodej, oprava;
- `js/save.js` – migrace `classItems12`;
- `js/ui.js` – okno postavy (atributy), popisek předmětu („Pouze: …“, zvýrazněný hlavní atribut).

## Otevřené nápady
- Žádné zadané.

## Testy
`python3 tests/items.py`, `tests/autosell.py`, `tests/panels.py`.
