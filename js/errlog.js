// Záznam chyb: posledních 20 chyb hry (čas, verze, kde ve hře), uložený zvlášť v prohlížeči (přežije obnovení stránky).
// Hráč ho najde v Nastavení → Záznam chyb a zkopíruje ho do chatu s Claudem. Načítá se jako první skript.

const ERRLOG_KEY = 'wd_errlog', ERRLOG_MAX = 20;
let ErrLog = [];
try { ErrLog = JSON.parse(localStorage.getItem(ERRLOG_KEY) || '[]') || []; } catch (e) { ErrLog = []; }
// Události (od 1.20.1): průběh podzemí a ukládání – aby šlo dohledat i potíže, které nejsou chybou kódu
const EVLOG_KEY = 'wd_evlog', EVLOG_MAX = 40;
let EvLog = [];
try { EvLog = JSON.parse(localStorage.getItem(EVLOG_KEY) || '[]') || []; } catch (e) { EvLog = []; }
function errLogEvent(msg) {
  try {
    const d = new Date(), t = d.toLocaleDateString('cs-CZ') + ' ' + d.toLocaleTimeString('cs-CZ');
    EvLog.unshift({ t, msg: String(msg).slice(0, 300) }); EvLog.length = Math.min(EvLog.length, EVLOG_MAX);
    localStorage.setItem(EVLOG_KEY, JSON.stringify(EvLog));
  } catch (e) {}
}
// Krátký popis postavy pro události: jméno, nejvyšší podzemí a jestli je postava opravdu ta v uložení
function evChar() {
  try {
    const c = G.char; if (!c) return 'bez postavy';
    const inSave = G.save && G.save.chars && G.save.chars[G.save.current] === c;
    return `${c.name} úr. ${c.level}, nejvyšší podzemí ${c.maxRift}${inSave ? '' : ' (POSTAVA NENÍ V ULOŽENÍ)'}`;
  } catch (e) { return '?'; }
}

// Kde ve hře se chyba stala (scéna, podzemí, boss, postava)
function errContext() {
  try {
    if (typeof G === 'undefined' || !G) return '';
    const p = [G.scene || '?'];
    if (G.scene === 'rift' && G.rift) {
      p.push('podzemí ' + G.rift.level);
      if (G.rift.bossName) p.push('boss ' + G.rift.bossName + (G.rift.done ? ' (poražen)' : G.rift.boss ? ' ' + Math.round(G.rift.boss.hp / G.rift.boss.maxHp * 100) + ' %' : ''));
      p.push('postup ' + Math.round(G.rift.progress || 0) + ' %');
    }
    if (G.char) p.push(G.char.race + ' ' + G.char.cls + ' úr. ' + G.char.level + ', nejvyšší podzemí ' + G.char.maxRift);
    if (typeof Net !== 'undefined' && Net && Net.role) p.push('družina: ' + Net.role);
    return p.join(', ');
  } catch (e) { return ''; }
}

// Zkrácený výpis místa v kódu: jen název souboru a řádek (bez dlouhých adres)
function errStack(err) {
  const s = err && err.stack ? String(err.stack) : '';
  return s.split('\n').slice(1, 5).map(l => l.trim().replace(/\(?(?:https?|file):\/\/[^)\s]*\/([^/)\s]+)\)?/g, '$1')).filter(Boolean).join(' ← ');
}

function errLogAdd(msg, err, where) {
  try {
    const now = new Date();
    const e = {
      t: now.toLocaleString('cs-CZ'),
      v: typeof GAME_VERSION !== 'undefined' ? GAME_VERSION : '?',
      msg: String(msg || (err && err.message) || err || 'neznámá chyba').slice(0, 300),
      at: (where || errStack(err)).slice(0, 400),
      ctx: errContext(), n: 1
    };
    const last = ErrLog[0];
    // stejná chyba znovu (např. každý snímek) → jen se zvýší počet
    if (last && last.msg === e.msg && last.at === e.at) { last.n++; last.t = e.t; last.ctx = e.ctx; }
    else { ErrLog.unshift(e); ErrLog.length = Math.min(ErrLog.length, ERRLOG_MAX); }
    localStorage.setItem(ERRLOG_KEY, JSON.stringify(ErrLog));
  } catch (x) { /* záznam nesmí nikdy shodit hru */ }
}

function errLogText() {
  const ua = typeof navigator !== 'undefined' ? navigator.userAgent : '';
  const errs = ErrLog.length ? ErrLog.map((e, i) => `${i + 1}) ${e.t} · verze ${e.v}${e.n > 1 ? ` · ${e.n}×` : ''}\n   ${e.msg}\n   kde: ${e.at || '?'}\n   ve hře: ${e.ctx || '?'}`).join('\n\n') : '(žádné chyby)';
  const evs = EvLog.length ? EvLog.map(e => `${e.t}  ${e.msg}`).join('\n') : '(žádné události)';
  return `World & Dungeons – záznam, verze ${typeof GAME_VERSION !== 'undefined' ? GAME_VERSION : '?'}\n${ua}\n\nCHYBY (${ErrLog.length})\n${errs}\n\nUDÁLOSTI (nejnovější nahoře)\n${evs}`;
}
function errLogClear() { ErrLog = []; EvLog = []; try { localStorage.removeItem(ERRLOG_KEY); localStorage.removeItem(EVLOG_KEY); } catch (e) {} }

window.addEventListener('error', ev => {
  const where = ev.error ? errStack(ev.error) : (ev.filename ? String(ev.filename).split('/').pop() + ':' + ev.lineno + ':' + ev.colno : '');
  errLogAdd(ev.message, ev.error, where);
});
window.addEventListener('unhandledrejection', ev => { const r = ev.reason; errLogAdd(r && r.message ? r.message : String(r), r); });
// chyby, které hra sama zachytí a vypíše (console.error), se zaznamenají taky
(function () {
  const orig = console.error.bind(console);
  console.error = function (...a) {
    try { const err = a.find(x => x instanceof Error); errLogAdd(a.map(x => x instanceof Error ? x.message : typeof x === 'string' ? x : JSON.stringify(x)).join(' '), err); } catch (e) {}
    orig(...a);
  };
})();
