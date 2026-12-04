# World & Dungeons

2D akční RPG v prohlížeči ve stylu Diabla 3/4: rifty s náhodnými mapami, stovky nepřátel, náhodný strážce na konci, kořist, talenty a aktivní dovednosti. Běží na počítači i mobilu.

## Spuštění
- Lokálně: otevři `index.html` v prohlížeči.
- Online: GitHub Pages (viz níže).

## Nasazení na GitHub Pages
1. Veřejný repozitář `jirka-cz/dungeons` s obsahem této složky.
2. Settings → Pages → Branch `main`, složka `/ (root)` → Save.
3. Hra poběží na `https://jirka-cz.github.io/dungeons/`, kalkulačka talentů na `https://jirka-cz.github.io/dungeons/kalkulacka/`.

## Talenty (v1.1)
Každá třída má **strom třídy** a **dvě specializace**:

| Třída | Strom třídy | Specializace 1 | Specializace 2 |
|---|---|---|---|
| Válečník | Válečník (štít, pokřik) | Zuřivost (dvě zbraně, rozzuření) | Zbraně (obouručka, krvácení, popravy) |
| Mág | Arkána (mana, štít) | Oheň (výbuchy, hoření) | Mráz (zpomalení, zmrazení, tříštění) |
| Černokněžník | Temná magie (pakt, chaos) | Kletby (DoT, nákaza) | Démonologie (skřeti, ohař, proměna) |
| Lovec | Lovec (pasti, jedy) | Lučištník (přesné šípy, popravy) | Pán šelem (smečka, Divoký hněv) |
| Druid | Příroda (léčení, enti) | Rovnováha (měsíc a hvězdy) | Divočina (medvěd, vlk) |

Tvary uzlů jako ve WoW: čtverec = dovednost, malý čtverec s + = zesílení dovednosti, osmiúhelník = volba jedné ze dvou, kruh = pasivka, velký zlatý kruh = klíčová pasivka (v každém stromu smíš mít jen jednu). Řádky se odemykají utracenými body ve stromu (5 / 12 / 20 / 26). Bod za úroveň, na úrovni 60 máš 59 bodů a stromy jedné třídy mají 115 úrovní talentů.

## Ovládání
- **Počítač:** WASD / šipky = pohyb, držení levého tlačítka = základní útok ke kurzoru (pravý klik na 1. slot lišty zapne automatický útok), pravé tlačítko a 1–4 = dovednosti, Q = lektvar, I = postava, K = talenty, M = mapa, T nebo Esc → teleport do města (5 s).
- **Mobil:** joystick vlevo, vpravo velké tlačítko útoku a kolečka dovedností.

## Herní smyčka
Město (obchodník, kovář, truhla, obelisk) → rift zvolené úrovně → plnění postupu → strážce riftu → portál zpět. Vyšší úroveň = silnější nepřátelé, lepší kořist. Výbava se opotřebovává (smrt -10 %), opravuje kovář.

## Struktura
- `js/data.js` – rasy, nepřátelé, elitní afixy, bossové, témata riftů, škálování
- `js/classes.js` – třídy, zdroje, výchozí dovednosti, mazlíčci
- `js/talents.js` – 35 dalších dovedností a talentové stromy (strom třídy + 2 specializace pro každou třídu)
- `js/items.js` – předměty, rarity, sety, legendárky, odolnost
- `js/sprites.js` – pixel art postav, nepřátel a ikon
- `js/world.js` – generátor map (jeskyně, krypty), městečko, kolize, hledání cest
- `js/fx.js` – částice, výbuchy, čísla poškození
- `js/sfx.js` – syntetizované zvuky (WebAudio, bez souborů)
- `js/entities.js` – staty, souboj, AI nepřátel, mazlíčci, projektily, kořist, XP
- `js/skills.js` – sesílání dovedností
- `js/rift.js` – průběh riftu, svatyně, smrt
- `js/bosses.js` – bossové: fáze, mechaniky, útoky a animace
- `js/inventory.js` – výbava, batoh, truhla, obchod, oprava
- `js/ui.js`, `js/hud.js` – rozhraní a HUD
- `js/engine.js` – herní smyčka, ovládání, kamera, vykreslování
- `kalkulacka/` – kalkulačka talentů (používá soubory hry)
- `tests/` – automatické testy
- `PROJEKT.md` a `docs/` – dokumentace pro další vývoj

## Verze
- **1.21.2** – vylepšení obchodníka stojí pevnou cenu podle úrovně obchodníka, ne podle hloubky podzemí: 1. vylepšení 310 zlata, každé další 2× dražší (2. 620, 5. 4 960, 10. 159 000, 20. 163 mil.). Obnovení zboží dál roste s hloubkou (zboží je z hlubšího podzemí).
- **1.21.1** – mana, soustředění a duch rostou s úrovní: maximum i obnova +0,5 % za úroveň, nejvýš +30 % (od úrovně 61). Zuřivost válečníka beze změny.
- **1.21.0** – spoluhráči: klik na hráče ve světě nebo na jeho rámeček otevře nabídku Prozkoumat / Obchodovat. Prozkoumání ukáže výbavu a staty (na jakoukoli vzdálenost, obnovuje se, zavře se jen při odpojení). Obchod jako ve WoW: 6 políček na stranu, předměty klepnutím z batohu, zlato tlačítky ±100 / ±1000 (na počítači i číslem), obchod proběhne až po potvrzení obou, každá změna potvrzení zruší.
- **1.20.10** – bossové: sloupy světla (Prokletí u Xal'Vora), teplý kruh (Absolutní nula) a další místa kolem hráče se v úzké chodbě už neobjeví ve skále nebo za zdí. Když se náhodné místo nenajde, vybere se dlaždice, na kterou se dá dojít (u sloupů světla 4–6 dlaždic cesty).
- **1.20.9** – odpočinek v podzemí: mimo boj (4 s bez útoku) se život obnovuje o **2 % za sekundu** (dřív většina tříd v podzemí neměla žádnou obnovu, „150 %“ z nuly). Nepřátelé za zdí už nezasáhnou zblízka ani výbuchem a za zdí nezačnou útok – obejdou ji, takže tě zbytečně nedrží „v boji“.
- **1.20.8** – výkupní cena snížena na čtvrtinu nákupní ceny (jako WoW).
- **1.20.7** – prodávat jde jen u obchodníka; výkupní cena je polovina nákupní (dřív asi 3 %); tlačítka „Prodat vše fialové“ a „Prodat vše legendární“ se ukážou, jen když takové předměty v batohu máš (potvrzují se druhým klepnutím).
- **1.20.6** – pruh zkušeností v okně postavy i talentů: úroveň, kolik máš XP, kolik je potřeba a kolik chybí do další úrovně.
- **1.20.5** – Kniha kouzel jen v levé ruce a jen jedna. Mág a černokněžník smí do pravé ruky hůl, jednoruční meč nebo palcát; s prázdnou pravou rukou dává útok sama kniha. Knižní legendárky a díly setů patří do levé ruky. Stará uložení: kniha z pravé ruky se přesune do levé, druhá do batohu.
- **1.20.4** – mana a ostatní zdroje znovu omezují: zdroj za zabití výrazně menší (Mana z duší 1 místo 4 za úroveň…) a nejvýš 6 za sekundu, takže plošná kouzla v davu už nedávají nekonečnou manu; kritický zásah vrací zdroj nejvýš 2× za sekundu. Na oplátku rychlejší základní obnova (mág 3/s) a v boji se zdroj obnovuje na 60 % (život dál 25 %), takže na strážce zbude víc kouzel než dřív.
- **1.20.3** – Kniha kouzel je jednoruční: mág a černokněžník ji můžou mít v pravé i levé ruce, tedy i dvě knihy naráz (druhá dává 70 % útoku a plnou sílu dovedností). Útok starých knih se přepočítal na jednoruční.
- **1.20.2** – obelisk: pole „Vybrat podzemí“ (dřív „Libovolné dokončené podzemí“) má při každém otevření předvyplněné **nejvyšší odemčené** podzemí. Dřív tam bylo poslední dokončené, takže žluté tlačítko Vstoupit spouštělo už hotové podzemí a po strážci se nic neodemklo (zjištěno ze záznamu událostí).
- **1.20.1** – záznam v Nastavení obsahuje i **události**: načtení hry, výběr postavy, vstup do podzemí, objevení a smrt strážce, dokončení (nejvyšší podzemí před → po), návrat do města (dokončeno, postup, stav strážce) a selhání uložení. Slouží k dohledání, proč se po strážci neodemyká další podzemí.
- **1.20.0** – Nastavení: nahoře verze hry a jestli je nejnovější (porovná se s webem, případně tlačítko Obnovit hru); dole **Záznam chyb** – hra si pamatuje posledních 20 chyb (čas, verze, místo v kódu, kde ve hře: podzemí, boss, postava), přežije obnovení stránky, tlačítko Zkopírovat záznam a Smazat. Chyba v jednom snímku hru už nezastaví – zapíše se a hra běží dál.
- **1.19.4** – pojistka odemčení dalšího podzemí: po porážce strážce se nejdřív odemkne další úroveň, otevře portál a hra se uloží, teprve potom padá kořist a běží efekty. Když by při smrti strážce cokoli selhalo, odemčení už proběhlo. Strážce, kterému klesne život na nulu a neumře, podzemí stejně dokončí (kontrola jednou za sekundu).
- **1.19.3** – lepší rarita na stejné úrovni je lepší: epické předměty mají vždy navíc hlavní atribut třídy a vyšší rarity mají vyšší nejnižší hod vlastností (fialová od 65 %, legendární a set od 72 %, mýtická od 80 %). Počet vlastností podle rarity zůstává. Platí pro nově padlé předměty.
- **1.19.2** – hra více hráčů: host teď vidí bosse a jeho správný život (boss k hostům docházel jen jako odkaz – neviditelný, život 1); zavření okna návrhu podzemí křížkem / Esc = odmítnutí (navrhovatel = zrušení), opakovaný návrh nahradí starý – už se nezasekne „Už běží jiný návrh“.
- **1.19.1** – talenty na mobilu na šířku: popis vybraného talentu se už nesmáčkne a nepřekrývá tlačítka (pravý panel se místo toho posouvá).
- **1.19.0** – zbroj má 4 materiály jako ve WoW: látková, kožená, kroužková a plátová. Mág a černokněžník nosí jen látku, lovec kůži, druid kroužky, válečník plát (každý i lehčí). Nové kusy: kožená čapka, kroužková kukla, kožené/kroužkové rukavice, kalhoty a boty. Lovecké a druidí sety jsou kožené. Nevhodné nasazené kusy se ve starých uloženích přesunou do batohu.
- **1.18.2** – talenty a dovednosti v jednotkách procent místo desítek (rozpočet v `docs/herni-design.md`): léčení z poškození výrazně slabší (Krvežíznivost 8 % + 5 % místo 30 % + 25 %, Vysátí 15 %, vysávání max. 15 %), klíčové pasivky zhruba poloviční, pasivky 1–3 % za úroveň, slabší buffy (Bojový pokřik, Proměna, Krvavá zuřivost…); nepřátel přibývá jen do podzemí 100 a od podzemí 150 dávají o něco menší poškození, aby se dalo přežít i bez velkého léčení.
- **1.18.1** – druid smí z těžké zbroje nosit jen kroužkovou zbroj (ne plátovou helmu, kyrys, rukavice, nohavice ani boty); Fénixova zbroj je nově kroužková, Nohavice Kamenné kůže jsou kalhoty. Legendárky a sety se změněným typem (hůl → kniha apod.) se ve starých uloženích převedou samy.
- **1.18.0** – pravidla výbavy: těžkou zbroj nosí jen válečník a druid; mág a černokněžník drží jen Knihu kouzel (nově obouruční zbraň s útokem jako hůl); hůlka vyřazena. Staré postavy se převedou samy (nevhodné kusy do batohu, kouzelník bez zbraně dostane knihu).
- **1.17.4** – hra více hráčů: když hostovi spadne spojení (zhasnutá obrazovka, přepnutí aplikace, výpadek Wi-Fi), hra se sama znovu připojí (až 5 pokusů) a vrátí ho do podzemí; v okně Hrát s přáteli je záznam spojení (kdy a proč spadlo).
- **1.17.3** – přenos postav: když je kód v pořádku, ale uložení se nepodaří převést, hra to řekne i s důvodem (dřív se to hlásilo jako neplatný kód).
- **1.17.2** – přenos postav: dlouhý kód se načte i poškozený cestou (chybějící „WD5:“, rozdělení na řádky, mezery místo „+“, neviditelné znaky), u neúplného kódu srozumitelná hláška; nový přenos souborem (Stáhnout soubor / Načíst ze souboru).
- **1.17.1** – oprava hry více hráčů: host se odpojil hned po vstupu do podzemí (knihovna PeerJS odmítá zprávy nad 16 kB a stav podzemí je teď větší) – dlouhé zprávy se posílají po kouscích. Připojování do místnosti ukazuje postup (server → spojení s hostitelem → hostitel) a při neúspěchu konkrétní důvod (špatný kód, nedostupný server, síť blokuje přímé spojení, hostitel neodpovídá); hostitel vidí, že se k němu někdo připojuje.
- **1.17.0** – Přenos postav na jiné zařízení krátkým kódem (⇄ v hlavním menu nebo Nastavení → Přenos postav): na jednom zařízení Odeslat, na druhém zadat 5místný kód. Přenesou se postavy, zlato i truhla, před nahrazením existujících postav se hra zeptá. Dlouhý kód zůstává jako záloha.
- **1.16.0** – obnova života a many v boji jen 25 %, mimo boj 150 % (ukazatel V boji / Odpočinek); v podzemí padají lahvičky many.
- **1.15.0** – Kniha dovedností (P): přiřazení tažením nebo dvěma kliky/klepnutími; lišta má 8 pozic a při zaplnění přibývají další řádky (7–9, Shift + 1–9); na mobilu druhý kruh koleček dovedností.
- **1.14.0** – pomalejší obnova many, soustředění a ducha (mana omezuje víc než přebíjení), pomalejší levelování na začátku a ve středu hry, portál po bossovi se ptá „Do města / Zůstat“.
- **1.13.1** – lišta efektů nahoře: všechny buffy, rysy, které právě působí (arkánní bariéra, krvavý vztek, kostlivci, stín) a postihy (zmrazení, zpomalení, nízká úroveň); najetím myší nebo klepnutím se ukáže popis. V okně postavy jsou rasa a třída štítky s popisem rysu a nová sekce Efekty.
- **1.13.0** – velký rebalanc (research Diablo 3/4, WoW, Grim Dawn, PoE – viz `docs/rebalanc.md`): rasy mají rysy a jinou rychlost pohybu (trpaslík pomalý a odolný, elf rychlý a mrštný) a **vlastní rasový strom** s rasovou dovedností (Lidská vůle, Kamenná podoba, Splynutí se stínem, Krvavá zuřivost, Povstání mrtvých – nemrtví oživují padlé jako kostlivce); třídy mají třídní rysy (válečník -25 % poškození, mág arkánní bariéra, černokněžník se léčí kletbami, lovec silnější na dálku, druid útočí drápy v podobě šelmy); lovec má Palbu za běhu, nové mechaniky talentů (Popravčí, Bouře ocele, Ledová zbroj, mrazivý Teleport, past z Úskoku); nové škálování – čísla už neutíkají do nesmyslu, úroveň hrdiny +1 % útoku a života za úroveň, doporučená úroveň podzemí a postih za nižší úroveň (jako WoW); talentové body vráceny.
- **1.12.0** – nové hladké ikony všech předmětů, dlaždice podle rarity, znaky očarování a setů; nová rarita Mýtický (třídní sety, jen z bossů od podzemí 150, animovaný oheň, planoucí oči a hořící postava); ohnisko je teď Kniha kouzel; trpaslík udrží dvě obouruční zbraně na blízko.
- **1.11.0** – město: okno obchodníka, kováře, truhly a obelisku se otevře samo, když k nim přijdeš (blíž než ~2 dlaždice). Když dál držíš pohyb a odejdeš (dál než 3,5 dlaždice), okno se samo zavře; hra se s oknem objektu ve městě nezastavuje. Po ručním zavření se okno znovu otevře až po odchodu a novém příchodu. Klik na postavu funguje dál.
- **1.10.0** – „jatka“ v podzemí: skupiny běžných nepřátel jsou 3× větší (v podzemí je ~280–370 nepřátel místo ~100–145), někdy se do skupiny přimíchá druhý druh a elity mají s sebou 4–6 běžných nepřátel. Běžní nepřátelé v davu mají 40 % života a 50 % útoku a každý dává jen třetinu zlata, XP, postupu a šance na předmět – za celé podzemí tak vychází zlato, zkušenosti i kořist stejně jako dřív. Elity a strážci beze změny.
- **1.9.0** – obchodník: obnovení zboží za zlato (10 % zlata za jeden běh podzemí, každé další o 5 % dráž, po dokončeném podzemí znovu od 10 %) a vylepšení obchodníka (úroveň n stojí n běhů, max. 20; každá úroveň +0,5 % epické, +0,3 % legendární, +0,1 % diamantové zboží). Zboží se ukládá a nové je zdarma jen po dokončeném podzemí (ne po teleportu do města nebo znovunačtení).
- **1.8.1** – hra více hráčů: když se místnost nepodaří založit nebo se k ní nepřipojit (síť, špatný kód), hra to po 15–20 s oznámí místo nekonečného čekání.
- **1.8.0** – hra více hráčů (2–4): v menu „Hrát s přáteli“ se založí místnost s kódem nebo se k ní připojí; společné město, výběr podzemí s potvrzením ostatních (30 s), společné podzemí po internetu (u hostitele běží hra, každý si odnese své XP, zlato a kořist), rámečky spoluhráčů, oživení spoluhráče u těla, návrat do rozehraného podzemí.
- **1.7.2** – rifty se ve hře jmenují „Podzemí“ (obelisk, HUD, okna, talenty, kalkulačka).
- **1.7.1** – oprava: Ledová koule konečně rozstřikuje ledové úlomky; louže po dechu Pekelného démona a Gorgula (a další zóny vzniklé během jiných útoků) se už neztrácejí.
- **1.7.0** – příprava na hru více hráčů: jádro hry počítá s více hrdiny v riftu (zatím jen interně, hraje se dál sám), každý další hráč přidá +10 % nepřátel, jejich života a poškození; obelisk nabízí nejvyšší odemčený, poslední dokončený nebo libovolný dokončený rift.
- **1.6.1** – oprava: na malých mapách bylo občas málo nepřátel na 100 % postupu a boss se neobjevil; teď se nepřátelé vždy rozmístí a když přesto dojdou, boss se objeví i tak.
- **1.6.0** – předělaní bossové: 3 fáze, velké útoky s varováním (část poškození v % života), vyčerpání (+50 % poškození), přerušitelná kouzla, běsnění po 2 minutách; každý boss má vlastní mechaniku a animace (kamenný štít, fylakterie, pekelné brány, vajíčka, garda, ledové přeludy, hák, tma a prokletí); 3 noví bossové: Ledová vědma Ysolda, Hnilobný Gorgul a Xal'Vor, Pán stínů; stejný boss se neopakuje 3 rifty po sobě.
- **1.5.0** – vysoké hodnoty afixů jsou vzácné (legendárky mají nejlepší šanci), procenta celkově menší; vzácné rarity vzácnější; bonus riftu ke kořisti roste se zpomalením místo bez omezení.
- **1.4.0** – atribut Duch přejmenován na Moudrost; rebalanc odolností: nejvýš 10 % proti jednomu živlu na předmět (i u legendárek), nižší odolnosti z lehké zbroje, plášťů a afixů, intelekt +0,2 % za bod; starší předměty se při načtení upraví.
- **1.3.0** – atribut Duch (obnova many a zdroje), rychlost sesílání a rychlost útoku zbraní, velká sada náhodných bonusů (poškození se zbraní, dovednosti, proti elitám, nemrtvým, šelmám a démonům, cena a obnova zdroje, obrana proti střelám a plošným útokům…), přehled zdroje v okně postavy.
- **1.2.0** – atributy Síla, Obratnost, Intelekt a Výdrž; těžká zbroj dává obranu, lehká odolnosti; legendárky a sety jen pro určité třídy (+ 6 nových legendárek, sety pro černokněžníka a druida); chytrá kořist podle třídy.
- **1.1.7** – na mobilu po zapnutí celé obrazovky hra vyplní celý displej (bez prázdného pruhu dole).
- **1.1.6** – celá obrazovka (tlačítko, klávesa F, automaticky na mobilu), instalace na plochu, talenty na mobilu na šířku ve dvou sloupcích.
- **1.1.5** – talenty přes tlačítka + a −, potvrzení vybraných talentů.
- **1.1.4** – stručnější detail talentu, volby rozdělené na dva menší uzly.
- **1.1.3** – dovednosti na klávesách 1–4 fungují i s českou klávesnicí.
- **1.1.2** – klíčová pasivka: jedna v každém stromu.
- **1.1.1** – nové ikony (game-icons.net), zvýraznění cest ve stromu, bez stropu úrovně.
- **1.1.0** – nové talentové stromy (strom třídy + 2 specializace, volby, zesílení, klíčové pasivky), 35 nových dovedností, podmíněné bonusy (dvě zbraně, obouručka, štít, podoby), body se vrátily.
- **1.0.1–1.0.4** – WASD, automatický útok, teleport do města, přebíjení kouzel, těžší rifty, boss u hráče, automatický prodej vypnutý, omezení rasa/třída.
- **1.0.0** – nový způsob hry: rifty jako v Diablu 3, volný pohyb, aktivní dovednosti, bossové, město, postavy s úrovněmi, odolnost předmětů.
- 0.1–0.5 – idle verze (patra, perky, automatický souboj).

## Licence ikon
Ikony dovedností a talentů pocházejí z [game-icons.net](https://game-icons.net) (autoři Lorc, Delapouite a další), licence [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
