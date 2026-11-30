import pathlib, os, asyncio, json
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
GAME = (ROOT / 'index.html').as_uri()
# Pravidla výbavy: materiály zbroje (v1.19), hůlka vyřazena (v1.18), kniha jen v levé ruce + hůl/meč/palcát v pravé (v1.20.5).
JS = r"""(() => { const r = {};
  const mk = (kind, type, rar, ilvl) => { const it = makeItem(ilvl || 30, rar || 'purple', G.save.nextUid++, kind, null); it.type = type; it.slot = kind;
    it.base = rollBase(baseDefsFor(kind, type), it.ilvl, RARITIES[it.rarity].mult); return it; };
  // stará postava mága: plátová zbroj, hůlka v pravé ruce, stará kniha (levá ruka, bez útoku)
  const ch = newChar('Old', 'human', 'mage', G.save); delete ch.gearRules118; delete ch.gearRules119;
  ch.equip = { main: mk('weapon', 'wand'), chest: mk('chest', 'plate'), boots: mk('boots', 'boots'), gloves: mk('gloves', 'gloves'),
    off: { uid: G.save.nextUid++, rarity: 'green', ilvl: 30, slot: 'offhand', type: 'orb', base: { skillPct: 0.1 }, affixes: {}, name: 'Stará kniha' } };
  const ch2 = newChar('Old2', 'human', 'warlock', G.save); delete ch2.gearRules118;
  ch2.equip = { main: mk('weapon', 'staff', 'purple'), head: mk('head', 'helm'), chest: mk('chest', 'vest'), legs: mk('legs', 'pants') }; delete ch2.gearRules119;
  const ch3 = newChar('Old3', 'human', 'warrior', G.save); delete ch3.gearRules118; delete ch3.gearRules119; ch3.equip = { chest: mk('chest', 'plate') };
  // druid (1.18.1): plátová zbroj pryč, kroužková zůstane; stará Fénixova zbroj (plát) se změní na kroužkovou a zůstane nasazená
  const ch4 = newChar('Old4', 'elf', 'druid', G.save); delete ch4.gearRules1181; delete ch4.gearRules119;
  const ph = makeItem(40, 'orange', G.save.nextUid++, 'chest', 'druid'); ph.leg = 'phoenix'; ph.type = 'plate'; ph.base = { def: 99, int: 50 };
  ch4.equip = { chest: ph, head: mk('head', 'helm'), legs: mk('legs', 'pants') };
  const ch5 = newChar('Old5', 'elf', 'druid', G.save); delete ch5.gearRules1181; delete ch5.gearRules119; ch5.equip = { chest: mk('chest', 'mail') };
  const raw = JSON.parse(JSON.stringify(G.save)); raw.chars = [ch, ch2, ch3, ch4, ch5]; delete raw.orbFix118; delete raw.uniqFix119;
  raw.stash = [{ uid: 9999, rarity: 'purple', ilvl: 40, slot: 'offhand', type: 'orb', base: { skillPct: 0.1 }, affixes: {}, name: 'Kniha v truhle' }];
  const s = migrateSave(raw); const m = s.chars[0], w = s.chars[1], wa = s.chars[2];
  r.mage = Object.fromEntries(Object.entries(m.equip).map(([k, v]) => [k, v.type + ':' + v.slot + ':' + (v.base.atk || 0)]));
  r.mageInv = m.inv.map(i => i.type);
  r.warlock = Object.fromEntries(Object.entries(w.equip).map(([k, v]) => [k, v.type + ':' + v.rarity]));
  r.warlockInv = w.inv.map(i => i.type);
  r.warrior = Object.keys(wa.equip); r.stash = s.stash.map(i => i.slot + ':' + (i.base.atk || 0));
  r.notice = s._notice || '';
  r.druid = Object.fromEntries(Object.entries(s.chars[3].equip).map(([k, v]) => [k, v.type + ':' + (v.base.int || 0)])); r.druidInv = s.chars[3].inv.map(i => i.type);
  r.druid2 = Object.keys(s.chars[4].equip);
  // nová pravidla nošení
  r.use = { magePlate: canClassUse(mk('chest', 'plate'), 'mage'), hunterMail: canClassUse(mk('chest', 'mail'), 'hunter'),
    druidPlate: canClassUse(mk('chest', 'plate'), 'druid'), warriorPlate: canClassUse(mk('chest', 'plate'), 'warrior'),
    mageRobe: canClassUse(mk('chest', 'robe'), 'mage'), mageStaff: canClassUse(mk('weapon', 'staff'), 'mage'),
    mageSword: canClassUse(mk('weapon', 'sword'), 'mage'), mageOrb: canClassUse(mk('offhand', 'orb'), 'mage'), mageMace: canClassUse(mk('weapon', 'mace'), 'mage'),
    mageDagger: canClassUse(mk('weapon', 'dagger'), 'mage'), warlockAxe: canClassUse(mk('weapon', 'axe'), 'warlock'), mageShield: canClassUse(mk('offhand', 'shield'), 'mage'),
    druidMail: canClassUse(mk('chest', 'mail'), 'druid'), druidHelm: canClassUse(mk('head', 'helm'), 'druid'), druidHood: canClassUse(mk('head', 'hood'), 'druid'),
    mageVest: canClassUse(mk('chest', 'vest'), 'mage'), hunterVest: canClassUse(mk('chest', 'vest'), 'hunter'), hunterCoif: canClassUse(mk('head', 'coif'), 'hunter'), druidCoif: canClassUse(mk('head', 'coif'), 'druid') };
  let dBad = 0; for (let i = 0; i < 3000; i++) { const it = makeItem(30, 'purple', i, null, 'druid'); if (!canClassUse(it, 'druid')) dBad++; } r.druidBadDrops = dBad;
  // kořist: žádná hůlka, nic, co mág nesmí; knihy jen do levé ruky
  let wand = 0, bad = 0, bookMain = 0;
  for (let i = 0; i < 3000; i++) { const it = makeItem(30, 'purple', i, null, 'mage'); if (it.type === 'wand') wand++; if (!canClassUse(it, 'mage')) bad++; if (it.type === 'orb' && it.slot !== 'offhand') bookMain++; }
  r.drops = { wand, bad, bookMain };
  // nová postava mága začíná s knihou v levé ruce, pravá prázdná
  const nc = newChar('N', 'elf', 'mage', G.save); r.starter = (nc.equip.off ? nc.equip.off.type + ':' + nc.equip.off.slot : '-') + ':' + (nc.equip.main ? 'main' : 'nomain') + ':' + (nc.equip.off && nc.equip.off.base.atk > 0);
  // ruce: hůl + kniha smí, obouruční meč + kniha ne; kniha bez zbraně dává útok, se zbraní ne
  const book = makeItem(10, 'green', G.save.nextUid++, 'offhand', 'mage'), staff = mk('weapon', 'staff'), gs = mk('weapon', 'greatsword');
  r.hands = [handsOk(staff, book, false), handsOk(gs, book, false)];
  G.save.chars.push(nc); G.save.current = G.save.chars.length - 1; playChar(); const a0 = heroStats().atk; G.char.equip.main = mk('weapon', 'sword', 'gray', 1); invalidate(); const a1 = heroStats().atk; r.bookAtkOnlyAlone = [Math.round(a0), Math.round(a1)];
  // v1.20.5: stará uložení z 1.20.3 – kniha z pravé ruky do levé, útok zpět ×1,9 (3 → 6, 6 → 11); druhá kniha do batohu
  const old = JSON.parse(JSON.stringify(G.save)); delete old.orbOff1205;
  const ob = n => ({ uid: G.save.nextUid++, rarity: 'green', ilvl: 5, slot: 'weapon', type: 'orb', base: { atk: n, skillPct: 0.07 }, affixes: {}, name: 'Kniha' });
  old.stash = [ob(3)]; const oc = newChar('O', 'human', 'mage', G.save); oc.equip = { main: ob(6), off: ob(3) }; oc.inv = []; old.chars = [oc];
  const ms = migrateSave(old); r.oldBook = [ms.stash[0].base.atk, ms.chars[0].equip.off.base.atk, !ms.chars[0].equip.main, ms.chars[0].inv.length, ms.chars[0].equip.off.slot];
  return r; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        pg = await b.new_page(viewport={'width': 1280, 'height': 800}); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(GAME); await pg.wait_for_timeout(300)
        r = await pg.evaluate(JS); print(json.dumps(r, ensure_ascii=False, indent=1))
        u = r['use']
        ok = ('main' not in r['mage'] and r['mage'].get('off', '').startswith('orb:offhand:') and r['mage']['off'] != 'orb:offhand:0' and 'chest' not in r['mage'] and 'boots' not in r['mage']
              and 'gloves' in r['mage'] and set(['wand', 'plate', 'boots']) <= set(r['mageInv'])
              and r['warlock'].get('main', '') == 'staff:purple' and 'head' not in r['warlock'] and 'chest' not in r['warlock'] and 'legs' in r['warlock'] and set(['helm', 'vest']) <= set(r['warlockInv'])
              and r['warrior'] == ['chest'] and r['stash'][0].startswith('offhand:') and r['stash'][0] != 'offhand:0' and 'Nová pravidla' in r['notice']
              and r['druid'].get('chest') == 'mail:50' and 'head' not in r['druid'] and 'legs' in r['druid'] and 'helm' in r['druidInv'] and r['druid2'] == ['chest']
              and u['druidMail'] and not u['druidHelm'] and not u['mageVest'] and u['hunterVest'] and not u['hunterCoif'] and u['druidCoif'] and u['druidHood'] and r['druidBadDrops'] == 0
              and not u['magePlate'] and not u['hunterMail'] and not u['druidPlate'] and u['warriorPlate'] and u['mageRobe'] and u['mageStaff'] and u['mageSword'] and u['mageOrb'] and u['mageMace']
              and not u['mageDagger'] and not u['warlockAxe'] and not u['mageShield']
              and r['drops'] == {'wand': 0, 'bad': 0, 'bookMain': 0} and r['starter'] == 'orb:offhand:nomain:true' and r['hands'] == [True, False]
              and r['oldBook'] == [6, 6, True, 1, 'offhand'])
        print('ok', ok, 'errors', errs[:5]); await b.close()
asyncio.run(main())
