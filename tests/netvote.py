# Hlasování o podzemí: zavření okna křížkem / Esc = odmítnutí (hlasující) nebo zrušení (navrhovatel),
# opakovaný návrh téhož hráče nahradí starý, a nový návrh pak nesmí hlásit „Už běží jiný návrh“.
# Navíc život bosse u hosta = u hostitele. Předpoklady jako tests/net.py.  Spuštění: python3 tests/netvote.py
import pathlib, asyncio, sys, subprocess, time
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
HTTP, PEER = 8127, 9004
URL = f'http://127.0.0.1:{HTTP}/index.html?peer=127.0.0.1:{PEER}'

async def main():
    procs = [subprocess.Popen(['node', str(ROOT / 'tests' / 'peer_server.js'), str(PEER)], stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT),
             subprocess.Popen([sys.executable, '-m', 'http.server', str(HTTP), '--bind', '127.0.0.1'], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)]
    time.sleep(1.5)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); errs = []
            A = await (await b.new_context()).new_page(); B = await (await b.new_context()).new_page()
            for n, pg in (('A', A), ('B', B)):
                pg.on('pageerror', lambda e, n=n: errs.append(n + ':' + str(e)))
                await pg.goto(URL); await pg.wait_for_timeout(400)
            await A.evaluate("(()=>{ G.save.chars.push(newChar('Táta','human','warrior',G.save)); G.save.current=G.save.chars.length-1; G.char = G.save.chars[G.save.current]; G.char.maxRift = 5; playChar(); })()")
            await B.evaluate("(()=>{ G.save.chars.push(newChar('Syn','elf','hunter',G.save)); G.save.current=G.save.chars.length-1; G.char = G.save.chars[G.save.current]; G.char.maxRift = 5; playChar(); })()")
            await A.evaluate("netCreate()"); await A.wait_for_function("Net.role === 'host'", timeout=15000); code = await A.evaluate("Net.code")
            await B.evaluate(f"netJoin('{code}')"); await B.wait_for_function("Net.role === 'guest' && Net.members.length === 2", timeout=15000)
            toast = lambda pg: pg.evaluate("$('toast').textContent")
            # 1) host navrhne, hostitel zavře okno křížkem → odmítnuto
            await B.evaluate("netPropose(2)"); await A.wait_for_function("UI.modalKind === 'vote'", timeout=5000)
            await A.click('.modal-x'); await B.wait_for_function("UI.modalKind !== 'vote'", timeout=5000)
            print('1) křížek u hlasujícího:', await toast(B), '| návrh u hostitele:', await A.evaluate("!!Net.prop"))
            # 2) hostitel navrhne a zavře své čekací okno Esc → zrušeno, host okno zavře
            await A.evaluate("netPropose(3)"); await B.wait_for_function("UI.modalKind === 'vote'", timeout=5000)
            await A.keyboard.press('Escape'); await B.wait_for_function("UI.modalKind !== 'vote'", timeout=5000)
            print('2) Esc u navrhovatele:', await toast(B), '| návrh:', await A.evaluate("!!Net.prop"))
            # 3) host navrhne, pak navrhne jiné (nahradí), hostitel přijme to druhé
            await B.evaluate("netPropose(2)"); await A.wait_for_function("UI.modalKind === 'vote'", timeout=5000)
            await B.evaluate("hideModal(); netPropose(4)"); await A.wait_for_timeout(600)
            lvl = await A.evaluate("UI.vote && UI.vote.level")
            await A.evaluate("netVote(true)"); await B.wait_for_function("Net.clientRift", timeout=10000)
            print('3) opakovaný návrh:', 'hlasování o úrovni', lvl, '→ podzemí', await B.evaluate("G.rift.level"), '| hláška hosta:', await toast(B))
            # 4) život bosse u hosta
            await A.evaluate("(()=>{ const gh = G.heroes[1]; spawnBoss('colossus'); const bs = G.rift.boss; bs.x = gh.x + 40; bs.y = gh.y; bs.hp = Math.round(bs.maxHp * 0.6); G.heroes.forEach(h => h.invuln = 99); })()")
            await B.wait_for_timeout(1500)
            h = await A.evaluate("[Math.round(G.rift.boss.hp), G.rift.boss.maxHp]"); g = await B.evaluate("G.rift.boss ? [Math.round(G.rift.boss.hp), G.rift.boss.maxHp] : null")
            print('4) život bosse hostitel / host:', h, '/', g)
            print('errors', errs); await b.close()
    finally:
        for pr in procs: pr.terminate()
asyncio.run(main())
