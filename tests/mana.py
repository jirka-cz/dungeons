"""Spotřeba many: mág (úroveň 30, celý strom třídy) 60 s spamuje Arkánní střely a kouli – na nesmrtelného strážce a do davu, který umírá.
Vypíše počet seslání za minutu a kolik času měl pod 20 many (cíl: mana omezuje, viz docs/herni-design.md kap. 4b)."""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright
JS = r"""(kill) => {
  G.headless = true;
  G.save.chars.push(newChar('M','human','mage',G.save)); G.save.current=G.save.chars.length-1; playChar(); G.char.level = 30;
  const ids = talentNodes(talentKey(G.char)); G.char.talents = {};
  for (const n of ids) if (n.tree === 'core' && n.type !== 'base') G.char.talents[n.id] = n.type === 'choice' ? 1 : n.max;
  invalidate(); startRift(10); G.st = heroStats(); const h = G.hero;
  G.monsters.forEach(m => m.dead = true); G.monsters = [];
  const bar = ['amissiles', 'aorb', 'blink'].filter(id => knownSkills(G.char).includes(id));
  let casts = 0, low = 0, n = 0, t = 0;
  for (let i = 0; i < 30 * 60; i++) {
    if (G.monsters.filter(m => !m.dead).length < 8) for (let k = 0; k < 8; k++) { const p = nearestFree(G.world, h.x + 60 + rand(-20, 20), h.y + rand(-30, 30), 5); const m = spawnMonster('zombie', p.x, p.y); if (!kill) m.hp = m.maxHp = 1e12; else m.hp = m.maxHp = G.st.atk * 1.5; m.aggro = false; m.stunT = 999; }
    const tg = G.monsters.find(m => !m.dead);
    for (const id of bar) if (id !== 'blink' && !skillBlocked(id)) { if (castSkill(id, tg.x, tg.y - 6, tg)) casts++; }
    G.input.atk = false; update(1/30); n++; if (h.res < 20) low++;
  }
  return JSON.stringify({ bar, casts, perMin: casts, lowPct: Math.round(100 * low / n), regen: G.st.resRegen.toFixed(2), killRes: G.st.mods.killRes });
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto(pathlib.Path('index.html').resolve().as_uri()); await pg.wait_for_timeout(300)
        print('boss (nic neumírá):', await pg.evaluate(JS, False))
        await pg.goto(pathlib.Path('index.html').resolve().as_uri()); await pg.wait_for_timeout(300)
        print('dav (vše umírá):  ', await pg.evaluate(JS, True))
        await b.close()
asyncio.run(main())
