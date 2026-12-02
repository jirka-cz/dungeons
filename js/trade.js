// Spoluhráči: nabídka po kliknutí (Prozkoumat / Obchodovat), prozkoumání výbavy, obchod předměty a zlatem (jako ve WoW).
// Funguje na jakoukoli vzdálenost; zavře se jen při odpojení hráče. Zprávy jdou přes hostitele (typ 'pl').

const TRADE_SLOTS = 6;          // předmětů na každé straně
const INSPECT_REFRESH = 2000;   // ms – obnova výbavy při otevřeném prozkoumání

// ---------- Posílání mezi hráči (přes hostitele) ----------
function plSend(to, msg) {
  msg.t = 'pl';
  if (netIsHost()) {
    if (to === Net.myId) return;
    msg.from = Net.myId; netSendTo(to, msg);
  } else { msg.to = to; netSend(msg); }
}
// Hostitel: zpráva od hosta – pro hostitele ji zpracuje, jinak přepošle
function plHostRoute(fromId, d) {
  if (d.k === 'inspReq') {   // výbavu zná hostitel u všech, odpoví sám
    const ch = d.to === Net.myId ? netCharFor(G.char) : (Net.mem[d.to] || {}).char;
    netSendTo(fromId, { t: 'pl', k: 'inspData', from: d.to, char: ch || null });
    return;
  }
  const to = d.to; delete d.to; d.from = fromId;
  if (to === Net.myId) plMsg(d); else if (Net.mem[to]) netSendTo(to, d);
  else netSendTo(fromId, { t: 'pl', k: 'gone', from: to });
}

// jméno si pamatujeme, aby šlo napsat i po odpojení
const plNames = {};
function plName(id) { const m = Net.members.find(x => x.id === id); if (m) plNames[id] = m.name; return m ? m.name : plNames[id] || 'Hráč'; }
function plPresent(id) { return !!Net.role && Net.members.some(m => m.id === id); }

// ---------- Nabídka po kliknutí na hráče ----------
function playerAt(wx, wy) {
  return G.heroes.find(h => h !== G.me && h.netId && Math.hypot(h.x - wx, h.y - 8 - wy) < 14) || null;
}
function showPlayerMenu(id) {
  if (!plPresent(id) || id === Net.myId) return;
  const m = Net.members.find(x => x.id === id), C = CLASSES[m.cls], R = RACES[m.race];
  showModal(`<h2>${m.name}</h2>
    <p class="muted small">${R ? R.name : ''} ${C ? C.name : ''} · úroveň ${m.level} · ${m.scene === 'rift' ? 'v podzemí' : 've městě'}</p>
    <div class="pl-menu"><button class="primary" onclick="showInspect('${id}')">🔍 Prozkoumat výbavu</button>
      <button class="primary" onclick="tradeRequest('${id}')">🤝 Obchodovat</button></div>
    <div class="actions"><button onclick="closeMenu()">Zavřít</button></div>`, false, 'pmenu');
}

// ---------- Prozkoumání ----------
function showInspect(id) {
  if (id) { UI.insp = { id, char: null, sel: null }; plInspectReq(); }
  const I = UI.insp;
  if (!I) return;
  if (!plPresent(I.id)) { inspectClose(`${plName(I.id)} se odpojil`); return; }
  const ch = I.char;
  let body = '<p class="muted">Načítám výbavu…</p>';
  if (ch) {
    const st = inspectStats(ch), R = RACES[ch.race], C = CLASSES[ch.cls];
    body = `<p class="muted small">${R.name} ${C.name} · úroveň ${ch.level} · nejvyšší podzemí ${ch.maxRift}</p>
      <div class="char insp">
        <div>${dollHtml(I.sel, ch, 'ieq')}</div>
        <div class="cstats"><div class="big3"><div><span>Útok</span><b>${fmt(st.atk)}</b></div><div><span>Obrana</span><b>${fmt(st.def)}</b></div><div><span>Život</span><b>${fmt(st.maxHp)}</b></div></div>
          <div class="attrs">${ATTR_ORDER.map(k => `<div class="${C.main.includes(k) ? 'main' : ''}"><span>${ATTRS[k].name}${C.main.includes(k) ? ' ★' : ''}</span><b>${Math.round(st.attrs[k])}</b></div>`).join('')}</div>
          ${statRows([['Kritická šance', P(st.crit)], ['Kritické poškození', `×${st.critMult.toFixed(2)}`], ['Rychlost pohybu', P(st.moveSpeed / 64)]])}</div>
      </div>
      <div class="detail-box">${I.sel && itemBySrc(I.sel) ? itemHtml(itemBySrc(I.sel)) : '<p class="muted small">Klepni na předmět pro podrobnosti (na počítači stačí najet myší).</p>'}</div>`;
  }
  showModal(`<h2>Výbava: ${plName(I.id)}</h2>${body}
    <div class="actions"><button onclick="tradeRequest('${I.id}')">🤝 Obchodovat</button><button onclick="closeMenu()">Zavřít</button></div>`, true, 'inspect');
}
function plInspectReq() {
  const I = UI.insp;
  if (!I) return;
  if (netIsHost()) { const mb = Net.mem[I.id]; if (mb) { I.char = mb.char; } return; }
  netSend({ t: 'pl', k: 'inspReq', to: I.id });
}
// Staty cizí postavy (bez vlivu na vlastní uložené staty)
function inspectStats(ch) {
  const keep = G.mods;
  try { return heroStats(Object.assign({}, ch, { inv: [] })); } finally { G.mods = keep; }
}
function inspectClose(msg) { UI.insp = null; if (UI.modalKind === 'inspect') hideModal(); if (msg) toast(msg); }
setInterval(() => {   // obnova výbavy, dokud je okno otevřené
  if (UI.modalKind !== 'inspect' || !UI.insp) return;
  if (!plPresent(UI.insp.id)) { inspectClose(`${plName(UI.insp.id)} se odpojil`); return; }
  const before = JSON.stringify(UI.insp.char && UI.insp.char.equip);
  plInspectReq();
  if (netIsHost() && JSON.stringify(UI.insp.char && UI.insp.char.equip) !== before) showInspect();
}, INSPECT_REFRESH);

// ---------- Obchod ----------
// UI.trade = { id, init, my: { items, gold, acc, seq }, their: { … }, sel, busy }
function tradeRequest(id) {
  if (!plPresent(id)) return;
  if (UI.trade) { toast('Už obchoduješ'); return; }
  UI.tradeAsk = id;
  plSend(id, { k: 'req', name: G.char.name });
  showModal(`<h2>Obchod</h2><p>Čekám, až <b>${plName(id)}</b> obchod přijme…</p><div class="actions"><button onclick="tradeAskCancel()">Zrušit</button></div>`, false, 'tradeAsk');
}
function tradeAskCancel() { const id = UI.tradeAsk; UI.tradeAsk = null; if (id) plSend(id, { k: 'reqCancel' }); hideModal(); }

function tradeOpen(id, init) {
  UI.tradeAsk = null; UI.tradeReq = null;
  UI.trade = { id, init, my: { items: [], gold: 0, acc: false, seq: 0 }, their: { items: [], gold: 0, acc: false, seq: 0 }, sel: null };
  showTrade();
}
function tradeEnd(msg, notify) {
  const T = UI.trade;
  if (!T) return;
  UI.trade = null;
  if (notify) plSend(T.id, { k: 'cancel' });
  if (UI.modalKind === 'trade') hideModal();
  if (msg) toast(msg);
}
function tradeCancel() { tradeEnd('Obchod zrušen', true); }
function tradeSendOffer() {
  const T = UI.trade, M = T.my;
  M.seq++; M.acc = false; T.their.acc = false;
  plSend(T.id, { k: 'offer', items: M.items, gold: M.gold, seq: M.seq });
  showTrade();
}
function tradeAdd(uid) {
  const T = UI.trade, it = G.char.inv.find(x => x.uid === uid);
  if (!T || !it || T.my.items.some(x => x.uid === uid)) return;
  if (T.my.items.length >= TRADE_SLOTS) { toast(`Do obchodu jde naráz ${TRADE_SLOTS} předmětů`); return; }
  T.my.items.push(it); tradeSendOffer();
}
function tradeRemove(i) { const T = UI.trade; if (!T || !T.my.items[i]) return; T.my.items.splice(i, 1); tradeSendOffer(); }
function tradeGold(v) {
  const T = UI.trade;
  if (!T) return;
  v = Math.max(0, Math.min(G.save.gold, Math.floor(+v || 0)));
  if (v === T.my.gold) { showTrade(); return; }
  T.my.gold = v; tradeSendOffer();
}
// Kolik volných míst v batohu bude po obchodu
function tradeSpaceOk() { const T = UI.trade; return G.char.inv.length - T.my.items.length + T.their.items.length <= INV_MAX; }
function tradeAccept() {
  const T = UI.trade;
  if (!T) return;
  if (!tradeSpaceOk()) { toast('Nemáš v batohu místo na všechny předměty'); return; }
  if (T.my.gold > G.save.gold) { toast('Nemáš tolik zlata'); return; }
  if (!T.my.items.length && !T.their.items.length && !T.my.gold && !T.their.gold) { toast('Obchod je prázdný'); return; }
  T.my.acc = true;
  plSend(T.id, { k: 'acc', seq: T.my.seq, their: T.their.seq });
  tradeTryDo();
  showTrade();
}
// Když oba potvrdili, zakladatel obchodu ho provede: druhý ho provede první a potvrdí, pak zakladatel
function tradeTryDo() {
  const T = UI.trade;
  if (T && T.init && T.my.acc && T.their.acc && !T.busy) { T.busy = true; plSend(T.id, { k: 'do', a: T.my.seq, b: T.their.seq }); }
}
function tradeApply() {
  const T = UI.trade, ch = G.char;
  T.my.items.forEach(it => { const i = ch.inv.findIndex(x => x.uid === it.uid); if (i >= 0) ch.inv.splice(i, 1); });
  G.save.gold = Math.max(0, G.save.gold - T.my.gold) + T.their.gold;
  T.their.items.forEach(src => {
    const it = JSON.parse(JSON.stringify(src)); it.uid = G.save.nextUid++;
    if (ch.inv.length < INV_MAX) ch.inv.push(it);
    else if (G.save.stash.length < STASH_MAX) { G.save.stash.push(it); toast(`${it.name}: batoh je plný, předmět jde do truhly`); }
    else ch.inv.push(it);   // krajní případ – nic se neztratí
  });
  persist();
  const got = T.their.items.length, gave = T.my.items.length;
  tradeEnd(`Obchod s ${plName(T.id)} dokončen${got || T.their.gold ? ` – dostal jsi ${got ? got + ' předm.' : ''}${got && T.their.gold ? ' a ' : ''}${T.their.gold ? fmt(T.their.gold) + ' zlata' : ''}` : ''}`);
  return gave;
}

// Zprávy od ostatních hráčů
function plMsg(d) {
  const from = d.from, T = UI.trade;
  switch (d.k) {
    case 'inspData': if (UI.insp && UI.insp.id === from) { const ch = d.char, changed = JSON.stringify(ch && ch.equip) !== JSON.stringify(UI.insp.char && UI.insp.char.equip); UI.insp.char = ch; if (changed && UI.modalKind === 'inspect') showInspect(); } return;
    case 'gone': if (UI.insp && UI.insp.id === from) inspectClose(`${plName(from)} se odpojil`); if (T && T.id === from) tradeEnd(`${plName(from)} se odpojil`); return;
    case 'req':
      if (UI.trade || UI.tradeReq || UI.tradeAsk) { plSend(from, { k: 'busy' }); return; }
      UI.tradeReq = from;
      showModal(`<h2>Obchod</h2><p><b>${d.name}</b> s tebou chce obchodovat.</p>
        <div class="actions"><button class="primary" onclick="tradeReqAnswer(true)">Přijmout</button><button class="danger" onclick="tradeReqAnswer(false)">Odmítnout</button></div>`, false, 'tradeReq');
      return;
    case 'reqCancel': if (UI.tradeReq === from) { UI.tradeReq = null; if (UI.modalKind === 'tradeReq') hideModal(); toast(`${plName(from)} žádost o obchod zrušil`); } return;
    case 'busy': if (UI.tradeAsk === from) { UI.tradeAsk = null; if (UI.modalKind === 'tradeAsk') hideModal(); toast(`${plName(from)} teď obchodovat nemůže`); } return;
    case 'no': if (UI.tradeAsk === from) { UI.tradeAsk = null; if (UI.modalKind === 'tradeAsk') hideModal(); toast(`${plName(from)} obchod odmítl`); } return;
    case 'yes': if (UI.tradeAsk === from) tradeOpen(from, true); return;
    case 'cancel': if (T && T.id === from) tradeEnd(`${plName(from)} obchod zrušil`); return;
    case 'offer':
      if (!T || T.id !== from) return;
      T.their.items = d.items || []; T.their.gold = d.gold || 0; T.their.seq = d.seq; T.their.acc = false; T.my.acc = false; T.busy = false;
      showTrade(); return;
    case 'acc':
      if (!T || T.id !== from) return;
      if (d.seq === T.their.seq && d.their === T.my.seq) { T.their.acc = true; tradeTryDo(); showTrade(); }
      return;
    case 'do':
      if (!T || T.id !== from) return;
      if (T.my.acc && T.their.acc && d.a === T.their.seq && d.b === T.my.seq && tradeSpaceOk() && T.my.gold <= G.save.gold) { tradeApply(); plSend(from, { k: 'done' }); }
      else { T.my.acc = T.their.acc = false; T.busy = false; plSend(from, { k: 'reset' }); showTrade(); }
      return;
    case 'done': if (T && T.id === from && T.busy) tradeApply(); return;
    case 'reset': if (T && T.id === from) { T.my.acc = T.their.acc = false; T.busy = false; toast('Nabídka se změnila – potvrďte znovu'); showTrade(); } return;
  }
}
function tradeReqAnswer(yes) {
  const id = UI.tradeReq;
  UI.tradeReq = null;
  if (!id || !plPresent(id)) { hideModal(); return; }
  plSend(id, { k: yes ? 'yes' : 'no' });
  if (yes) tradeOpen(id, false); else hideModal();
}

function tradeCell(it, src, sel) { return it ? iconCell(it, '', src, sel === src) : `<div class="cell bag-empty"></div>`; }
function showTrade() {
  const T = UI.trade;
  if (!T) return;
  if (!plPresent(T.id)) { tradeEnd(`${plName(T.id)} se odpojil`); return; }
  const side = (S, mine) => {
    const cells = []; for (let i = 0; i < TRADE_SLOTS; i++) cells.push(tradeCell(S.items[i], `${mine ? 'tmy' : 'tth'}:${i}`, T.sel));
    const gold = mine ? `<div class="tr-gold"><span>Zlato: <b class="gold">${fmt(S.gold)} ●</b></span>
        <div class="tr-gbtn"><button onclick="tradeGold(UI.trade.my.gold-1000)">−1000</button><button onclick="tradeGold(UI.trade.my.gold-100)">−100</button><button onclick="tradeGold(UI.trade.my.gold+100)">+100</button><button onclick="tradeGold(UI.trade.my.gold+1000)">+1000</button></div>
        ${G.touch ? '' : `<input type="number" min="0" max="${G.save.gold}" value="${S.gold}" onchange="tradeGold(this.value)" class="tr-gin" title="Napiš částku a potvrď Enterem">`}
        <span class="muted small">Máš ${fmt(G.save.gold)} zlata</span></div>`
      : `<div class="tr-gold"><span>Zlato: <b class="gold">${fmt(S.gold)} ●</b></span></div>`;
    return `<div class="tr-side ${S.acc ? 'acc' : ''}"><h4>${mine ? 'Ty nabízíš' : `${plName(T.id)} nabízí`}</h4>
      <div class="tr-slots">${cells.join('')}</div>${gold}
      <div class="tr-state">${S.acc ? '✓ Potvrzeno' : 'Nepotvrzeno'}</div></div>`;
  };
  const offered = new Set(T.my.items.map(x => x.uid));
  const L = G.char.inv.slice().sort((a, b) => RARITY_ORDER.indexOf(b.rarity) - RARITY_ORDER.indexOf(a.rarity) || b.ilvl - a.ilvl);
  const bag = []; for (let i = 0; i < INV_MAX; i++) { const it = L[i]; bag.push(it ? iconCell(it, '', `inv:${it.uid}`, false, '', offered.has(it.uid) ? 'data-intrade="1"' : '') : '<div class="cell bag-empty"></div>'); }
  const selIt = T.sel && itemBySrc(T.sel);
  showModal(`<h2>Obchod s ${plName(T.id)}</h2>
    <div class="trade">${side(T.my, true)}${side(T.their, false)}</div>
    <div class="bag-head"><b>Tvůj batoh</b> <span class="muted small">klepni na předmět a přidá se do obchodu; klepnutím v nabídce ho vrátíš</span></div>
    <div class="bag tr-bag">${bag.join('')}</div>
    ${selIt ? `<div class="detail-box">${itemHtml(selIt)}</div>` : ''}
    ${!tradeSpaceOk() ? '<p class="warn small">Po obchodu by se ti předměty nevešly do batohu.</p>' : ''}
    <div class="actions"><button class="primary" ${T.my.acc ? 'disabled' : ''} onclick="tradeAccept()">${T.my.acc ? 'Čekám na druhého…' : 'Obchodovat'}</button><button onclick="tradeCancel()">Zrušit</button></div>`, true, 'trade');
}
// Klepnutí na políčko v obchodu / prozkoumání (volá initDrag místo výběru a přetahování)
function plCellTap(src) {
  const [w, id] = src.split(':');
  if (UI.modalKind === 'trade' || UI.modalKind === 'inspect') $('itip').hidden = true;   // detail je v okně, bublina by překážela
  if (UI.modalKind === 'trade' && UI.trade) {
    if (w === 'inv') { if (UI.trade.my.items.some(x => x.uid === +id)) tradeRemove(UI.trade.my.items.findIndex(x => x.uid === +id)); else tradeAdd(+id); }
    else if (w === 'tmy') tradeRemove(+id);
    else if (w === 'tth') { UI.trade.sel = UI.trade.sel === src ? null : src; showTrade(); }
    return true;
  }
  if (UI.modalKind === 'inspect' && UI.insp) { UI.insp.sel = UI.insp.sel === src ? null : src; showInspect(); return true; }
  return false;
}
// Kontrola při změně členů místnosti / opuštění místnosti
function plCheckPresence() {
  if (UI.trade && !plPresent(UI.trade.id)) tradeEnd(`${plName(UI.trade.id)} se odpojil`);
  if (UI.insp && !plPresent(UI.insp.id)) inspectClose(`${plName(UI.insp.id)} se odpojil`);
  if (UI.tradeAsk && !plPresent(UI.tradeAsk)) { UI.tradeAsk = null; if (UI.modalKind === 'tradeAsk') hideModal(); }
  if (UI.tradeReq && !plPresent(UI.tradeReq)) { UI.tradeReq = null; if (UI.modalKind === 'tradeReq') hideModal(); }
}

// Zavření / nahrazení okna: obchod se zruší, žádost odvolá / odmítne, prozkoumání skončí
function plModalLeaving(old, nw) {
  if (old === 'trade' && UI.trade) tradeEnd('Obchod zrušen', true);
  if (old === 'tradeAsk' && UI.tradeAsk) { const id = UI.tradeAsk; UI.tradeAsk = null; plSend(id, { k: 'reqCancel' }); }
  if (old === 'tradeReq' && UI.tradeReq) { const id = UI.tradeReq; UI.tradeReq = null; plSend(id, { k: 'no' }); }
  if (old === 'inspect' && nw !== 'inspect') UI.insp = null;
}
