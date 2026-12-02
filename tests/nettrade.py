# Spoluhráči: klik na hráče ve světě → nabídka, prozkoumání výbavy (i na dálku, obnova, zavření při odpojení),
# obchod předměty a zlatem (host ↔ hostitel i host ↔ host přes hostitele), reset potvrzení při změně,
# zrušení zavřením okna, kontrola místa v batohu. Snímky nettrade_*.png (počítač i mobil).
# Předpoklady jako tests/net.py (Node.js + npm install peer).  Spuštění: python3 tests/nettrade.py
import pathlib, os, asyncio, sys, subprocess, time, json
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = os.environ.get('WD_SHOTS', '/tmp/wd-shots'); os.makedirs(SHOTS, exist_ok=True)
HTTP, PEER = 8128, 9005
URL = f'http://127.0.0.1:{HTTP}/index.html?peer=127.0.0.1:{PEER}'

SETUP = """(n) => { const s = G.save; const c = newChar(n.name, n.race, n.cls, s); s.chars.push(c); s.current = s.chars.length - 1;
  s.gold = n.gold; playChar();
  for (let i = 0; i < n.items; i++) G.char.inv.push(makeItem(10, ['green','purple','orange'][i % 3], s.nextUid++, null, G.char.cls));
  persist(); return G.char.inv.map(it => it.uid); }"""

async def main():
    procs = [subprocess.Popen(['node', str(ROOT / 'tests' / 'peer_server.js'), str(PEER)], stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT),
             subprocess.Popen([sys.executable, '-m', 'http.server', str(HTTP), '--bind', '127.0.0.1'], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)]
    time.sleep(1.5)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); errs = []
            A = await (await b.new_context(viewport={'width': 1280, 'height': 800})).new_page()
            B = await (await b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True)).new_page()
            C = await (await b.new_context(viewport={'width': 1280, 'height': 800})).new_page()
            for n, pg in (('A', A), ('B', B), ('C', C)):
                pg.on('pageerror', lambda e, n=n: errs.append(n + ':' + (e.stack or str(e))[:300]))
                await pg.goto(URL); await pg.wait_for_timeout(400)
            await A.evaluate(SETUP, {'name': 'Táta', 'race': 'human', 'cls': 'warrior', 'gold': 5000, 'items': 4})
            await B.evaluate(SETUP, {'name': 'Syn', 'race': 'elf', 'cls': 'hunter', 'gold': 300, 'items': 3})
            await C.evaluate(SETUP, {'name': 'Třetí', 'race': 'orc', 'cls': 'mage', 'gold': 2000, 'items': 2})
            await A.evaluate("netCreate()"); await A.wait_for_function("Net.role === 'host'", timeout=15000); code = await A.evaluate("Net.code")
            for pg in (B, C): await pg.evaluate(f"netJoin('{code}')")
            for pg in (A, B, C): await pg.wait_for_function("Net.members.length === 3", timeout=15000)
            ids = await A.evaluate("Object.fromEntries(Net.members.map(m => [m.name, m.id]))")
            # 1) klik na hráče ve světě (hostitel klikne na hosta B ve městě)
            await A.evaluate("(()=>{ G.me.x = G.world.spawn.x; G.me.y = G.world.spawn.y; })()")
            await B.evaluate("(()=>{ G.me.x = G.world.spawn.x + 40; G.me.y = G.world.spawn.y; })()")
            await A.wait_for_timeout(900)
            pos = await A.evaluate("(()=>{ const g = G.heroes.find(h => h.ghost && h.name === 'Syn'); return g ? [(g.x - G.cam.x) * G.cssScale, (g.y - 8 - G.cam.y) * G.cssScale] : null; })()")
            await A.mouse.click(pos[0], pos[1]); await A.wait_for_timeout(200)
            print('1) klik na hráče:', await A.evaluate("UI.modalKind"), '|', (await A.evaluate("$('modal-box').innerText"))[:60].replace('\n', ' | '))
            await A.screenshot(path=SHOTS + '/nettrade_menu.png')
            # 2) prozkoumání: B (mobil) prozkoumá hostitele přes rámeček vlevo, hostitel pak změní výbavu
            await B.click(f'#party .pf[data-id="{ids["Táta"]}"]'); await B.wait_for_timeout(200)
            await B.click('text=Prozkoumat výbavu'); await B.wait_for_timeout(800)
            main1 = await B.evaluate("UI.insp && UI.insp.char && UI.insp.char.equip.main ? UI.insp.char.equip.main.name : null")
            await B.click('#modal-box .cell.rar[data-src^="ieq:"]'); await B.wait_for_timeout(200)
            detail = await B.evaluate("!!document.querySelector('#modal-box .detail-box .item')")
            await B.screenshot(path=SHOTS + '/nettrade_inspect_mobile.png')
            await A.evaluate("unequip('main')")   # hostitel sundá zbraň – B ji má do pár sekund vidět jako prázdnou
            await B.wait_for_timeout(3500)
            main2 = await B.evaluate("UI.insp && UI.insp.char && UI.insp.char.equip.main ? UI.insp.char.equip.main.name : null")
            print('2) prozkoumání:', main1, '→ po sundání:', main2, '| detail předmětu:', detail)
            await B.evaluate("closeMenu()")
            # 3) obchod B (mobil) ↔ A: B nabídne 1 předmět a 200 zlata (tlačítka), A 2 předměty a 1000 zlata
            invA0, invB0 = await A.evaluate("G.char.inv.map(x => x.name)"), await B.evaluate("G.char.inv.map(x => x.name)")
            await B.evaluate(f"tradeRequest('{ids['Táta']}')")
            await A.wait_for_function("UI.modalKind === 'tradeReq'", timeout=5000); await A.click('text=Přijmout')
            await B.wait_for_function("UI.modalKind === 'trade'", timeout=5000)
            await B.click('.tr-bag .cell[data-src^="inv:"]'); await B.click('text=+100'); await B.click('text=+100')
            await A.click('.tr-bag .cell[data-src^="inv:"] >> nth=0'); await A.wait_for_timeout(150); await A.click('.tr-bag .cell[data-src^="inv:"]:not([data-intrade]) >> nth=0')
            await A.fill('.tr-gin', '1000'); await A.press('.tr-gin', 'Enter')
            await A.wait_for_timeout(500)
            await B.click('text=Obchodovat'); await A.wait_for_timeout(300)
            accA = await A.evaluate("UI.trade.their.acc")
            await A.click('.tr-bag .cell[data-src^="inv:"]:not([data-intrade]) >> nth=0'); await A.wait_for_timeout(400)   # změna = reset potvrzení
            reset = await B.evaluate("[UI.trade.my.acc, UI.trade.their.items.length]")
            await A.click('.tr-slots .cell[data-src="tmy:2"]'); await A.wait_for_timeout(400)                       # vrátit třetí předmět
            await B.screenshot(path=SHOTS + '/nettrade_trade_mobile.png'); await A.screenshot(path=SHOTS + '/nettrade_trade_pc.png')
            await B.click('text=Obchodovat'); await A.click('text=Obchodovat')
            await A.wait_for_function("!UI.trade", timeout=5000); await B.wait_for_function("!UI.trade", timeout=5000)
            ga, gb = await A.evaluate("G.save.gold"), await B.evaluate("G.save.gold")
            invA1, invB1 = await A.evaluate("G.char.inv.length"), await B.evaluate("G.char.inv.length")
            savedB = await B.evaluate("(()=>{ const s = JSON.parse(localStorage.getItem('wd_save')); return [s.gold, s.chars[s.current].inv.length]; })()")
            print(f'3) obchod: B potvrdil → A vidí {accA}; po změně u A: B potvrzení {reset[0]}, A nabízí {reset[1]} předm.')
            print(f'   zlato A 5000 → {ga} (−1000 +200), B 300 → {gb} (−200 +1000); batoh A {len(invA0)} → {invA1}, B {len(invB0)} → {invB1}; uloženo B {savedB}')
            print('   hláška B:', await B.evaluate("$('toast').textContent"))
            # 4) obchod host ↔ host (C ↔ B přes hostitele), C zavře okno křížkem = zrušení
            await C.evaluate(f"tradeRequest('{ids['Syn']}')")
            await B.wait_for_function("UI.modalKind === 'tradeReq'", timeout=5000); await B.click('text=Přijmout')
            await C.wait_for_function("UI.modalKind === 'trade'", timeout=5000)
            await C.click('.tr-bag .cell[data-src^="inv:"] >> nth=0'); await B.wait_for_timeout(500)
            seen = await B.evaluate("UI.trade && UI.trade.their.items.length")
            await C.click('.modal-x'); await B.wait_for_function("!UI.trade", timeout=5000)
            print('4) host ↔ host: B vidí nabídku C:', seen, '| C zavřel křížkem → B:', await B.evaluate("$('toast').textContent"))
            # 5) málo místa: B má plný batoh, A nabídne předmět → B nemůže potvrdit
            await B.evaluate("(()=>{ while (G.char.inv.length < INV_MAX) G.char.inv.push(makeItem(5, 'gray', G.save.nextUid++)); })()")
            await A.evaluate(f"tradeRequest('{ids['Syn']}')")
            await B.wait_for_function("UI.modalKind === 'tradeReq'", timeout=5000); await B.click('text=Přijmout')
            await A.wait_for_function("UI.modalKind === 'trade'", timeout=5000)
            await A.click('.tr-bag .cell[data-src^="inv:"] >> nth=0'); await B.wait_for_timeout(400)
            await B.click('text=Obchodovat'); await B.wait_for_timeout(200)
            print('5) plný batoh: B potvrdil?', await B.evaluate("UI.trade.my.acc"), '|', await B.evaluate("$('toast').textContent"))
            # 6) odpojení během obchodu a prozkoumání
            await C.evaluate(f"showInspect('{ids['Syn']}')"); await C.wait_for_timeout(600)
            await B.close()
            await A.wait_for_function("!UI.trade", timeout=30000); await C.wait_for_function("!UI.insp", timeout=30000)
            print('6) odpojení: A obchod →', await A.evaluate("$('toast').textContent"), '| C prozkoumání →', await C.evaluate("$('toast').textContent"))
            print('errors', errs); await b.close()
    finally:
        for pr in procs: pr.terminate()
asyncio.run(main())
