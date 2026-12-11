const NW = window.FN;
const NT = window.NEWS_T || {};
const tr = (k, d) => NT[k] || d;
const ago = (iso) => { const h = Math.max(0, Math.round((Date.now() - new Date(iso).getTime()) / 36e5)); return h < 1 ? tr('now', 'just now') : h < 24 ? h + tr('h', ' h ago') : Math.round(h / 24) + tr('d', ' d ago'); };
const mk = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
NW.newsTab = 'all';
document.querySelectorAll('.nw-tabs button').forEach((b) => b.addEventListener('click', () => { NW.newsTab = b.dataset.tab; document.querySelectorAll('.nw-tabs button').forEach((x) => x.classList.toggle('on', x === b)); dash.draw('newslist'); }));
dash.draw('injlist', (el) => {
  const d = dash.data('news'); const rows = d.data.filter((r) => r.kind === 'injury').sort((a, b) => (b.date || '').localeCompare(a.date || ''));
  if (!rows.length) { el.replaceChildren(mk('p', 'fn-note', tr('noinj', 'No Finnish players on the injury report.'))); return; }
  el.replaceChildren(...rows.map((r) => { const c = mk('div', 'nw-inj');
    const top = mk('div', 'nw-top'); top.append(mk('b', null, r.player), mk('span', 'nw-team', r.team), mk('span', 'nw-chip ' + (/day/i.test(r.status) ? 'dtd' : 'ir'), tr(r.status, r.status)));
    const meta = mk('div', 'nw-meta', [r.detail && tr(r.detail, r.detail), r.ret && tr('ret', 'Expected back') + ' ' + NW.dshort(new Date(r.ret + 'T00:00:00Z'))].filter(Boolean).join(' · '));
    c.append(top, meta, mk('div', 'nw-txt', r.title)); return c; }));
});
dash.draw('movelist', (el) => {
  const rows = dash.data('news').data.filter((r) => r.kind === 'move').sort((a, b) => b.date.localeCompare(a.date));
  if (!rows.length) { el.replaceChildren(mk('p', 'fn-note', tr('nomoves', 'No roster changes yet — moves are detected from day to day, so this fills in after the next updates.'))); return; }
  el.replaceChildren(...rows.map((r) => { const c = mk('div', 'nw-inj');
    const txt = r.move === 'team' ? r.from + ' → ' + r.team : r.move === 'added' ? tr('added', 'Added to NHL roster') + ' (' + r.team + ')' : tr('removed', 'Off NHL roster (AHL, waivers or injury)') + ' (' + r.team + ')';
    const top = mk('div', 'nw-top'); top.append(mk('b', null, r.player), mk('span', 'nw-chip ' + (r.move === 'team' ? 'tr' : 'mv'), r.move === 'team' ? tr('trade', 'Trade / move') : r.move === 'added' ? tr('callup', 'Call-up') : tr('down', 'Sent down')));
    c.append(top, mk('div', 'nw-meta', txt + ' · ' + NW.dshort(new Date(r.date + 'T00:00:00Z')))); return c; }));
});
// ----- known player blade profiles (checked by hand: forums, retailers, ProSharp, NS News). Not published by the NHL or teams.
const PROFILES = [
  ['Elias Pettersson', 'ProSharp Quad Zero', 'ProSharp video, reported by NS News', 3, 'https://www.nsnews.com/sports/pass-it-to-bulis/a-change-in-skate-profile-could-make-elias-pettersson-even-harder-to-handle-next-season-1.23911267'],
  ['Connor Bedard', 'Ellipse', 'ProSharp Bauer Instagram; K&K: nothing official from the player', 2, 'https://www.instagram.com/prosharpbauer/'],
  ['Datsyuk, Zetterberg', "9' / 10'", 'Stickers on game-used skates sold on eBay (ModSquad, 2014)', 2, ''],
  ['Joe Pavelski', "12' / 13'", 'Same eBay skate stickers (ModSquad, 2014)', 2, ''],
  ['Peter Forsberg', "13'", 'Same eBay skate stickers (ModSquad, 2014)', 2, ''],
  ['Crosby, Malkin, Makar, MacKinnon, Q. Hughes, Pietrangelo, Kessel, J. Staal', 'Cag flat spot (mm): Crosby 30-60, Malkin 40-80, Makar 15-30, MacKinnon 35-65, Hughes 35-55, Pietrangelo 35-65, Kessel 30-55, Staal 30-60', 'K&K retailer page, which itself calls the table old and a small sample', 2, 'https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling'],
  ['Auston Matthews', "9'-10' dual radius", 'K&K retailer page (no source)', 1, 'https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling'],
  ['Marner, Marchand, Anders Lee, Barzal', 'Zuperior', 'K&K retailer page (no source)', 1, 'https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling'],
  ['Quinn Hughes, John Tavares', 'Quad', 'K&K retailer page (no source)', 1, 'https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling'],
  ['Brock Nelson, Torey Krug', 'Quad 0', 'Reddit user, no source', 1, ''],
  ['Matthews (maybe McDavid)', '9.5 / 10.5 duo', 'Reddit user, no source', 1, ''],
  ['Jordan Staal', 'Custom Ultrasonic steel, pivot moved ~23 mm', 'Reddit user ("IIRC")', 1, ''],
  ['Carl Hagelin', 'Zuperior M', 'Sports2k forum', 1, ''],
  ['Connor McDavid', "Unknown: 10', triple radius and others claimed", 'Reddit, retailer blog — all disputed, nothing published', 0, ''],
];
function profileTable() {
  const wrap = mk('div', 'pf'); wrap.append(mk('h3', 'tx-h', tr('pfh', 'Player blade profiles — what is known')));
  const tw = mk('div', 'fn-tablewrap'); const t = mk('table', 'pf-tab'); const h = mk('tr');
  [tr('pfp', 'Player'), tr('pfr', 'Claimed profile'), tr('pfs', 'Source'), tr('pfq', 'Reliability')].forEach((x) => h.append(mk('th', null, x)));
  t.append(h);
  const REL = [[tr('rel0', 'Unknown'), 'r0'], [tr('rel1', 'Weak'), 'r1'], [tr('rel2', 'Medium'), 'r2'], [tr('rel3', 'Strong'), 'r3']];
  for (const [p, prof, src, rel, url] of PROFILES) { const r = mk('tr');
    const sc = mk('td'); if (url) { const a = mk('a', null, src); a.href = url; a.target = '_blank'; a.rel = 'noopener'; sc.append(a); } else sc.textContent = src;
    const q = mk('td'); q.append(mk('span', 'pf-q ' + REL[rel][1], REL[rel][0]));
    r.append(mk('td', 'pf-pl', p), mk('td', null, prof), sc, q); t.append(r); }
  tw.append(t); wrap.append(tw, mk('p', 'fn-note', tr('pfnote', 'Profiles are private equipment details: only Pettersson has said his on camera. Searched: news, Reddit, HFBoards, ModSquad, Sports2k, SabreSpace, retailer blogs, ProSharp. Nothing indexed on X.')));
  wrap.append(mk('h3', 'tx-h tx-h2', tr('pfart', 'Articles: skates, blades and new tech')));
  return wrap;
}
dash.draw('newslist', (el) => {
  let rows = dash.data('news').data.filter((r) => r.kind === 'news' && (r.tag !== 'tech' || NW.newsTab === 'gear'));
  if (NW.newsTab !== 'all') rows = rows.filter((r) => r.tag === NW.newsTab || (NW.newsTab === 'gear' && r.tag === 'tech') || (NW.newsTab === 'fi' && r.lang === 'fi'));
  if (NW.newsTab === 'gear') rows.sort((a, b) => (a.tag === 'gear' ? 0 : 1) - (b.tag === 'gear' ? 0 : 1) || b.date.localeCompare(a.date));
  if (NW.newsTab === 'fi') rows = dash.data('news').data.filter((r) => r.kind === 'news' && r.lang === 'fi');
  if (NW.newsTab === 'move') {
    // every NHL trade and waiver claim (ESPN), Finns highlighted, then transaction headlines about Finns
    const T = dash.data('news').data.filter((r) => r.kind === 'trade' && (!NW.finOnly || r.fin)).sort((a, b) => b.date.localeCompare(a.date));
    const head = mk('div', 'tx-head'); head.append(mk('h3', 'tx-h', tr('txh', 'NHL trades and waiver claims — last 60 days')));
    const fb = mk('button', 'tx-tog' + (NW.finOnly ? ' on' : ''), tr('txfin', 'Only Finns')); fb.onclick = () => { NW.finOnly = !NW.finOnly; dash.draw('newslist'); }; head.append(fb);
    const list = T.length ? T.slice(0, 60).map((r) => { const c = mk('div', 'tx-item' + (r.fin ? ' fin' : ''));
      const top = mk('div', 'nw-top'); top.append(mk('span', 'nw-chip ' + (r.claim ? 'mv' : 'tr'), r.claim ? tr('claim', 'Waiver claim') : tr('tradetag', 'Trade')), mk('b', 'tx-team', r.team), mk('span', 'nw-meta', NW.dshort(new Date(r.date + 'T12:00:00Z'))));
      c.append(top, mk('div', 'tx-txt', r.title)); if (r.player) c.append(mk('div', 'nw-who', '🇫🇮 ' + r.player)); return c; }) : [mk('p', 'fn-note', tr('notx', 'No trades in the last 60 days.'))];
    const out = [head, ...list];
    if (rows.length) out.push(mk('h3', 'tx-h tx-h2', tr('txnews', 'Transaction headlines about Finns')));
    out.push(...rows.slice(0, 12).map((r) => { const a = mk('a', 'nw-item'); if (/^https:\/\//.test(r.url)) { a.href = r.url; a.target = '_blank'; a.rel = 'noopener'; }
      const top = mk('div', 'nw-top'); top.append(mk('span', 'nw-chip tr', tr('movetag', 'Transaction')), mk('span', 'nw-meta', r.source + ' · ' + ago(r.date)));
      a.append(top, mk('div', 'nw-title', r.title), mk('div', 'nw-who', r.player)); return a; }));
    out.push(mk('p', 'fn-note', tr('txsrc', 'Trades: ESPN transactions feed. Each trade is listed once, from one team\'s side.')));
    el.replaceChildren(...out); return;
  }
  if (NW.newsTab === 'gear') {
    const items = rows.slice(0, 18).map((r) => { const a = mk('a', 'nw-item'); if (/^https:\/\//.test(r.url)) { a.href = r.url; a.target = '_blank'; a.rel = 'noopener'; }
      const top = mk('div', 'nw-top'); top.append(mk('span', 'nw-chip ' + (r.tag === 'gear' ? 'gr' : 'tc'), r.tag === 'gear' ? tr('gear', 'Skates') : tr('tech', 'New tech')), mk('span', 'nw-meta', r.source + ' · ' + ago(r.date)));
      a.append(top, mk('div', 'nw-title', r.title), mk('div', 'nw-who', r.player)); return a; });
    el.replaceChildren(profileTable(), ...(items.length ? items : [mk('p', 'fn-note', tr('nogear', 'No new articles right now.'))])); return;
  }
  if (!rows.length) { el.replaceChildren(mk('p', 'fn-note', NW.newsTab === 'gear' ? tr('nogear', 'No articles about skates or blades right now: player stories (Finns and NHL top scorers, last 90 days) are rare, and new skate and blade tech is shown from the last 60 days.') : tr('nonews', 'Nothing in this category in the last few days.'))); return; }
  el.replaceChildren(...rows.slice(0, 18).map((r) => { const a = mk('a', 'nw-item'); if (/^https:\/\//.test(r.url)) { a.href = r.url; a.target = '_blank'; a.rel = 'noopener'; }
    const top = mk('div', 'nw-top'); if (r.tag !== 'news') top.append(mk('span', 'nw-chip ' + (r.tag === 'rumor' ? 'rm' : r.tag === 'gear' ? 'gr' : r.tag === 'tech' ? 'tc' : 'tr'), r.tag === 'rumor' ? tr('rumor', 'Rumour') : r.tag === 'gear' ? tr('gear', 'Skates') : r.tag === 'tech' ? tr('tech', 'New tech') : tr('movetag', 'Transaction')));
    top.append(mk('span', 'nw-meta', r.source + ' · ' + ago(r.date)));
    a.append(top, mk('div', 'nw-title', r.title), mk('div', 'nw-who', r.player)); return a; }));
});

dash.draw('todaylist', (el) => {
  const rows = dash.data('news').data.filter((r) => r.kind === 'today');
  if (!rows.length) { el.replaceChildren(mk('p', 'fn-note', tr('notoday', 'No Finnish players scheduled today.'))); return; }
  const loc = document.documentElement.lang === 'fi' ? 'fi-FI' : undefined;
  el.replaceChildren(...rows.map((r) => { const c = mk('div', 'td-card');
    const t = r.start ? new Date(r.start) : null;
    const fmt = (tz) => t.toLocaleDateString(loc || 'en-US', { weekday: 'short', timeZone: tz }) + ' ' + t.toLocaleTimeString(loc || 'en-US', { hour: '2-digit', minute: '2-digit', timeZone: tz, hour12: !loc });
    const when = t ? fmt('America/New_York') + ' ' + tr('et', 'ET') + '  ·  ' + fmt('Europe/Helsinki') + ' ' + tr('fit', 'Finland') : '';
    const live = r.state === 'LIVE' || r.state === 'CRIT', done = r.state === 'OFF' || r.state === 'FINAL';
    const pl = r.intermission ? tr('int', 'Intermission') : (r.ptype === 'OT' ? 'OT' : r.ptype === 'SO' ? tr('so', 'SO') : r.per ? r.per + '.' : '') + (r.clock ? ' ' + r.clock : '');
    c.append(mk('div', 'td-when' + (live ? ' live' : ''), live ? tr('live', 'LIVE') + (pl.trim() ? ' · ' + pl : '') : done ? tr('final', 'Final') + (r.ptype === 'OT' ? ' (' + tr('ot', 'OT') + ')' : r.ptype === 'SO' ? ' (' + tr('so', 'SO') + ')' : '') : when));
    if ((live || done) && r.gid && window.openGame) { c.classList.add('click'); c.tabIndex = 0; c.setAttribute('role', 'button'); c.onclick = () => window.openGame(r.gid); c.onkeydown = (e) => { if (e.key === 'Enter') window.openGame(r.gid); }; }
    for (const side of ['away', 'home']) { const row = mk('div', 'td-row'); row.append(mk('b', null, r[side]));
      if ((live || done) && r[side === 'away' ? 'as' : 'hs'] != null) row.append(mk('span', 'td-score', String(r[side === 'away' ? 'as' : 'hs'])));
      c.append(row); const f = r['finns_' + side]; if (f) c.append(mk('div', 'td-fin', f)); }
    if (r.venue) c.append(mk('div', 'nw-meta', r.venue));
    if ((live || done) && r.gid) c.append(mk('div', 'td-more', tr('sheet', 'Goals & stats →')));
    return c; }));
});

const ISO2 = { CAN: 'CA', USA: 'US', SWE: 'SE', FIN: 'FI', RUS: 'RU', DEU: 'DE', CZE: 'CZ', SVK: 'SK', CHE: 'CH', AUT: 'AT', DNK: 'DK', NOR: 'NO', LVA: 'LV', BLR: 'BY', SVN: 'SI', FRA: 'FR', GBR: 'GB', AUS: 'AU', KAZ: 'KZ', UKR: 'UA', NLD: 'NL', ITA: 'IT', POL: 'PL', JPN: 'JP', LTU: 'LT', EST: 'EE', HUN: 'HU', KOR: 'KR' };
const flag = (c) => { const t = ISO2[c]; return t ? String.fromCodePoint(...[...t].map((ch) => 127397 + ch.charCodeAt(0))) : ''; };
dash.draw('leaders', (el) => {
  const rows = dash.data('news').data.filter((r) => r.kind === 'leader');
  if (!rows.length) { el.replaceChildren(mk('p', 'fn-note', tr('noleaders', 'Leaders not available.'))); return; }
  const cats = [['points', tr('lpts', 'Points')], ['goals', tr('lg', 'Goals')], ['assists', tr('la', 'Assists')], ['plusMinus', '+/−'], ['wins', tr('lw', 'Goalie wins')], ['savePctg', tr('lsv', 'Save %')], ['goalsAgainstAverage', tr('lgaa', 'Goals-against avg')]];
  el.replaceChildren(...cats.filter(([k]) => rows.some((r) => r.cat === k)).map(([k, lbl]) => { const c = mk('div', 'ld-card'); c.append(mk('h3', 'ld-h', lbl));
    rows.filter((r) => r.cat === k).sort((a, b) => a.rank - b.rank).forEach((r) => { const row = mk('div', 'ld-row' + (r.country === 'FIN' ? ' fin' : ''));
      const v = k === 'savePctg' ? NW.f3(r.value) : k === 'goalsAgainstAverage' ? NW.f2(r.value) : (k === 'plusMinus' && r.value > 0 ? '+' : '') + r.value;
      row.append(mk('span', 'ld-rk', r.rank + '.'), mk('span', 'ld-fl', flag(r.country)), mk('span', 'ld-nm', r.player), mk('span', 'ld-tm', r.team + (r.country ? ' · ' + r.country : '')), mk('b', 'ld-v', v)); c.append(row); });
    return c; }));
});
