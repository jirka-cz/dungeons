import pathlib, asyncio, json
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
GAME = (ROOT / 'index.html').as_uri()
# v1.20.7: prodej jen u obchodníka, výkup = čtvrtina nákupní ceny (v1.20.8), tlačítka hromadného prodeje podle rarit v batohu
JS = r"""(async () => { const r = {}, wait = ms => new Promise(f => setTimeout(f, ms));
  const ch = newChar('P', 'human', 'mage', G.save); G.save.chars.push(ch); G.save.current = G.save.chars.length - 1; playChar();
  const add = rar => { const it = makeItem(20, rar, G.save.nextUid++, 'ring', 'mage'); G.char.inv.push(it); return it; };
  const g = add('gray'), gr = add('green'), p1 = add('purple'), p2 = add('purple');
  r.half = ['green', 'purple', 'orange', 'diamond'].every(k => { const it = makeItem(20, k, 1, 'ring', 'mage'); return Math.abs(sellValue(it) - buyPrice(it) / 4) <= buyPrice(it) * 0.01 + 1; });
  // okno postavy: žádné prodejní tlačítko ani zóna; pokus o prodej mimo obchodníka nic neudělá
  showCharacter(); await wait(100);
  r.charHtml = { sellBtn: /Prodat/.test($('modal-box').innerHTML), zone: !!document.querySelector('#modal-box [data-drop="sell"]') };
  const gold0 = G.save.gold; sellItem('inv', g.uid); dropItemTo('inv:' + gr.uid, 'sell'); bulkSell('gray');
  r.blocked = G.save.gold === gold0 && G.char.inv.length === 4;
  // obchodník: tlačítka podle toho, co je v batohu
  showVendor(); await wait(100);
  const btns = () => [...document.querySelectorAll('#modal-box .bag-actions button')].map(b => b.textContent.trim()).filter(t => t.startsWith('Prodat'));
  r.vendorBtns = btns();
  bulkSell('purple', true); r.afterFirstClick = G.char.inv.filter(i => i.rarity === 'purple').length;
  bulkSell('purple', true); r.afterSecondClick = G.char.inv.filter(i => i.rarity === 'purple').length;
  r.goldGained = G.save.gold - gold0 === sellValue(p1) + sellValue(p2);
  showVendor(); await wait(50); r.vendorBtns2 = btns();
  add('orange'); showVendor(); await wait(50); r.vendorBtns3 = btns();
  return r; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        pg = await b.new_page(viewport={'width': 1280, 'height': 800}); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(GAME); await pg.wait_for_timeout(300)
        r = await pg.evaluate(JS); print(json.dumps(r, ensure_ascii=False))
        ok = (r['half'] and r['charHtml'] == {'sellBtn': False, 'zone': False} and r['blocked']
              and r['vendorBtns'] == ['Prodat šedé', 'Prodat šedé a zelené', 'Prodat vše fialové']
              and r['afterFirstClick'] == 2 and r['afterSecondClick'] == 0 and r['goldGained']
              and r['vendorBtns2'] == ['Prodat šedé', 'Prodat šedé a zelené'] and r['vendorBtns3'][-1] == 'Prodat vše legendární')
        print('ok', ok, 'errors', errs[:5]); await b.close()
asyncio.run(main())
