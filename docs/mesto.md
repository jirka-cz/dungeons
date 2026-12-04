# Město

## Jak to funguje teď (v1.11.0)
Mapa 40 × 28 dlaždic, obklopená lesem, s cestami a pochodněmi (`genTown()` v `js/world.js`).

| Místo | Co dělá | Okno |
|---|---|---|
| Obchodník (dům „Obchod“) | prodej a nákup předmětů pro tvoji třídu, prodej všeho do zvolené rarity, obnovení zboží a vylepšení obchodníka za zlato | `showVendor` |
| Kovář (dům „Kovárna“, kovadlina) | oprava předmětů (jednotlivě nebo vše) | `showSmith` |
| Truhla | sdílené úložiště všech postav (60 míst) | `showStash` |
| Obelisk riftů | volba úrovně riftu (jakákoli už dosažená) | `showRiftSelect` |
| Studna, dva domy bez funkce | dekorace, místo pro budoucí obsah | – |

### Otevírání oken objektů (v1.11.0)
- **Přiblížení otevře okno samo** (jako klik): blíž než 28 px (~2 dlaždice) od obchodníka, kováře, truhly nebo obelisku (`npcProximity`, `NPC_OPEN_R` v `js/engine.js`). Otevře se jen při vstupu do blízkosti a jen když není otevřené jiné okno.
- **Odchod okno zavře:** dál než 56 px (~3,5 dlaždice, `NPC_CLOSE_R`). Rozdíl obou vzdáleností brání blikání okna na hranici.
- Ve městě se hra s otevřeným oknem objektu nezastavuje (`npcWinShown` v hlavní smyčce), takže držený pohyb (klávesy i joystick) pokračuje. Jiná okna (postava, talenty, potvrzení) hru dál zastaví a odchodem se nezavřou.
- Po ručním zavření (✕, Esc) se okno znovu otevře až po odchodu a novém příchodu. Při příchodu do města (spawn) se nic neotevře – spawn je od obelisku 44 px.
- Klik na postavu z dálky funguje jako dřív (dojde a otevře); cestou se okna jiných objektů neotvírají.
- Okno obelisku má druh `obelisk` (`showModal(..., 'obelisk')`), aby se poznalo, ke kterému objektu patří (`UI.npcWin`).

- Do města se jde portálem po zabití strážce, nebo teleportem: Esc/T → „Teleport do města“, sesílá se 5 s a přeruší ho pohyb nebo útok.
- Ve městě jde resetovat potvrzené talenty.

### Odolnost předmětů
- Každý předmět má odolnost podle rarity (30–60).
- Smrt v riftu vezme 10 % maximální odolnosti nasazených předmětů (`RIFT.deathDurability`).
- Opravu dělá kovář za zlato (`repairCost`, `repairAll` v `js/inventory.js`).

### Obchod (v1.9.0)
- Nabídka 10 kusů podle nejvyššího odemčeného podzemí a třídy (`vendorStock`). Ceny podle rarity a úrovně předmětu (`buyPrice`, `sellValue` v `js/items.js`).
- **Prodávat jde jen u obchodníka** (od v1.20.7): v okně postavy prodej není (ani tlačítko, ani přetažení). Výjimkou je automatický prodej sebraných předmětů (nastavení).
- **Výkupní cena = čtvrtina nákupní ceny** jako ve WoW (od v1.20.8; v1.20.7 polovina, dřív asi 3 %; šedé 1, mýtické 1 250 × násobek úrovně). Nižší výkup (WoW 25 %, Terraria 20 %) brání tomu, aby zlato přetékalo.
- Hromadný prodej (`bulkSellButtons`): tlačítka jen pro rarity, které v batohu jsou – „Prodat šedé“, „Prodat šedé a zelené“, „Prodat vše fialové“, „Prodat vše legendární“. Fialové a legendární se potvrzují druhým klepnutím. Diamantové a mýtické se hromadně neprodávají.
- **Stav obchodníka je u každé postavy** a ukládá se (`ch.vendor = { lvl, rolls, stock }`): úroveň obchodníka, počet placených obnovení, aktuální zboží. Zboží tedy nezmizí znovunačtením stránky ani teleportem do města.
- **Nové zboží zdarma jen po dokončeném podzemí** (zabitý strážce, `vendorRiftDone`; ve hře více hráčů to hostitel pošle i spoluhráčům). Dřív se zboží měnilo při každém návratu do města – i teleportem.

**Ekonomika – měřítkem je „jeden běh“** (`riftRunGold(L)` v `js/data.js`): odhad zlata za dokončené podzemí bez bonusů z výbavy = zlato z nepřátel potřebných na 100 % postupu + strážce + prodej kořisti. Bere se nejvyšší odemčené podzemí postavy. Ceny se zaokrouhlují na 3 platné číslice (`niceGold`).

| Podzemí | 1 běh | 1. obnovení | zelená / fialová / oranžová / diamant u obchodníka |
|---|---|---|---|
| 1 | ≈ 310 | 31 | 180 / – / – / – |
| 10 | ≈ 1 100 | 113 | 510 / 2 000 / 6 800 / – |
| 20 | ≈ 4 500 | 453 | 1 600 / 6 500 / 22 000 / 33 000 |
| 30 | ≈ 17 000 | 1 740 | 5 200 / 21 000 / 70 000 / 105 000 |
| 50 | ≈ 240 000 | 23 800 | 54 000 / 216 000 / 720 000 / 1,1 mil. |

- **Obnovení zboží za zlato** (`vendorReroll`): 10 % běhu, každé další o 5 % běhu dražší (10, 15, 20, 25 % …). Po dokončeném podzemí začíná znovu od 10 %.
- **Vylepšení obchodníka** (`vendorUpgrade`, od 1.21.2): cena závisí **jen na úrovni obchodníka**, ne na hloubce podzemí. 1. vylepšení stojí 310 zlata (běh podzemí 1), každé další 2× víc (`VENDOR.upBase`, `upMul`): 310, 620, 1 240, 2 480, 4 960, 9 920, 19 800, 39 700, 79 400, 159 000 (10.) … 163 mil. (20.), nejvýš úroveň 20. Dřív stála úroveň n n běhů nejvyššího podzemí, takže cena rostla s postupem, i když se obchodník nevylepšil. Po vylepšení se hned ukáže nové zboží.
- Každá úroveň přidá šanci na kus zboží: **+0,5 % epické, +0,3 % legendární, +0,1 % diamantové** (diamantové jen od úrovně 1 obchodníka a od podzemí 16, `VENDOR` v `js/data.js`). Skutečné šance (hody se překrývají, `vendorChances`) ukazuje okno obchodníka:

| Úroveň obchodníka | Epické | Legendární | Diamantové |
|---|---|---|---|
| 0 | 32,2 % | 8,0 % | – |
| 10 | 35,2 % | 10,9 % | 1,0 % |
| 20 | 37,9 % | 13,7 % | 2,0 % |

- Diamantový předmět stojí 1,5× legendárku (`RARITIES.diamond.price = 3000`); v podzemí 20 ≈ 7 běhů. V podzemí padá diamant zhruba jednou za 11 běhů, takže obchodník je pohodlnější cesta jen pro toho, kdo do něj hodně investoval.

## Kde v kódu
- `js/world.js` – `genTown` (rozložení, NPC, dekorace);
- `js/rift.js` – `enterTown`;
- `js/inventory.js` – obchod, oprava, truhla;
- `js/ui.js` – okna;
- `js/engine.js` – interakce s NPC (klik, přiblížení a odchod: `interactNpc`, `npcProximity`) a recall.

## Otevřené nápady
- Dva prázdné domy a studna se dají využít (např. další obchodník, crafting) – jen pokud to Jirka zadá.

## Testy
`python3 tests/npcwin.py` (okna objektů: přiblížení otevře, odchod zavře, Esc, klik, mobilní joystick), `python3 tests/vendor.py` (obnovení a vylepšení obchodníka, uložení zboží, snímky počítač/mobil), `python3 tests/panels.py` (okna obchodu, kováře, truhly), `tests/flows.py`, `tests/mobauto.py` (město na mobilu).
