# Bossové a jejich objekty u hosta (hra více hráčů): každý boss se spawne vedle hosta a host ho musí mít
# celý (vzhled, život, poloha) – do 1.19.1 dorazil jen jako odkaz a nebyl vidět. Snímek netboss_guest.png.
# Předpoklady jako tests/net.py (Node.js + npm install peer).  Spuštění: python3 tests/netboss.py
import asyncio, subprocess, sys, time, json, pathlib, os
from playwright.async_api import async_playwright
ROOT = str(pathlib.Path(__file__).resolve().parent.parent)
SHOTS = os.environ.get('WD_SHOTS', '/tmp/wd-shots'); os.makedirs(SHOTS, exist_ok=True)
URL = 'http://127.0.0.1:8126/index.html?peer=127.0.0.1:9003'
async def main():
    ps=[subprocess.Popen(['node',ROOT+'/tests/peer_server.js','9003'],stdout=subprocess.DEVNULL),subprocess.Popen([sys.executable,'-m','http.server','8126','--bind','127.0.0.1'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)]
    time.sleep(1.5)
    try:
      async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        A=await (await b.new_context(viewport={'width':1280,'height':720})).new_page()
        B=await (await b.new_context(viewport={'width':1280,'height':720})).new_page()
        for n,pg in (('A',A),('B',B)):
            pg.on('pageerror', lambda e, n=n: errs.append(n+':'+(e.stack or str(e))[:300])); pg.on('console', lambda m, n=n: errs.append(n+':'+m.text[:200]) if m.type in ('error','warning') else None)
            await pg.goto(URL); await pg.wait_for_timeout(400)
        await A.evaluate("(()=>{ G.save.chars.push(newChar('Táta','human','warrior',G.save)); G.save.current=G.save.chars.length-1; playChar(); })()")
        await B.evaluate("(()=>{ G.save.chars.push(newChar('Syn','elf','hunter',G.save)); G.save.current=G.save.chars.length-1; playChar(); })()")
        await A.evaluate("netCreate()"); await A.wait_for_function("Net.role==='host'"); code=await A.evaluate("Net.code")
        await B.evaluate(f"netJoin('{code}')"); await B.wait_for_function("Net.role==='guest' && Net.members.length===2")
        await A.evaluate("netPropose(1)"); await B.wait_for_function("UI.modalKind==='vote'"); await B.evaluate("netVote(true)")
        await B.wait_for_function("Net.clientRift", timeout=10000)
        bosses = await A.evaluate("Object.keys(BOSSES)")
        for bid in bosses:
            await A.evaluate(f"(()=>{{ G.monsters.forEach(m => {{ if (m.boss || m.obj) m.dead = true; }}); G.monsters = G.monsters.filter(m => !m.dead); G.offstage = []; G.rift.boss = null; const gh = G.heroes[1]; G.me.x = gh.x; G.me.y = gh.y; spawnBoss('{bid}'); const b = G.rift.boss; b.x = gh.x + 40; b.y = gh.y; b.introT = 0; G.heroes.forEach(h => h.invuln = 99); }})()")
            await B.wait_for_timeout(1800)
            # nech bosse chvíli bojovat (fáze, objekty) a porovnej objekty u hostitele a u hosta
            await A.evaluate("(()=>{ const b = G.rift.boss; if (b) { b.hp = b.maxHp * 0.3; } })()")
            hmax = gmax = 0
            for _ in range(8):
                await B.wait_for_timeout(700)
                hmax = max(hmax, await A.evaluate("G.monsters.filter(x => x.obj && !x.dead).length"))
                gmax = max(gmax, await B.evaluate("G.monsters.filter(x => x.obj && x.sprite !== undefined || x.obj && x.def).length"))
            r = await B.evaluate("""(()=>{ const m = G.monsters.find(x => x.boss) || G.offstage.find(x => x.boss); if (!m) return 'žádný boss u hosta';
              const bad = ['x','y','scale','sq','r','sprite','pal','face','hp','maxHp','bob'].filter(k => typeof m[k] === 'number' ? !isFinite(m[k]) : m[k] === undefined);
              const objs = G.monsters.filter(x => x.obj).length;
              return { boss: m.boss, objs, hidden: !!m.hidden, off: G.offstage.includes(m), intro: m.introT, def: !!m.def, missing: bad, d: Math.round(dist(m, G.me)) }; })()""")
            print(bid, json.dumps(r, ensure_ascii=False), f'| objekty hostitel/host: {hmax}/{gmax}')
            if bid == bosses[0]: await B.screenshot(path=SHOTS + '/netboss_guest.png')
        print('errs', errs[:6]); await b.close()
    finally:
        for x in ps: x.terminate()
asyncio.run(main())
