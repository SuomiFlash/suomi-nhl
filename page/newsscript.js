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
dash.draw('newslist', (el) => {
  let rows = dash.data('news').data.filter((r) => r.kind === 'news');
  if (NW.newsTab !== 'all') rows = rows.filter((r) => r.tag === NW.newsTab || (NW.newsTab === 'fi' && r.lang === 'fi'));
  if (NW.newsTab === 'fi') rows = dash.data('news').data.filter((r) => r.kind === 'news' && r.lang === 'fi');
  if (!rows.length) { el.replaceChildren(mk('p', 'fn-note', tr('nonews', 'Nothing in this category in the last few days.'))); return; }
  el.replaceChildren(...rows.slice(0, 18).map((r) => { const a = mk('a', 'nw-item'); if (/^https:\/\//.test(r.url)) { a.href = r.url; a.target = '_blank'; a.rel = 'noopener'; }
    const top = mk('div', 'nw-top'); if (r.tag !== 'news') top.append(mk('span', 'nw-chip ' + (r.tag === 'rumor' ? 'rm' : 'tr'), r.tag === 'rumor' ? tr('rumor', 'Rumour') : tr('movetag', 'Transaction')));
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
    c.append(mk('div', 'td-when', live ? tr('live', 'LIVE') : done ? tr('final', 'Final') : when));
    for (const side of ['away', 'home']) { const row = mk('div', 'td-row'); row.append(mk('b', null, r[side]));
      if ((live || done) && r[side === 'away' ? 'as' : 'hs'] != null) row.append(mk('span', 'td-score', String(r[side === 'away' ? 'as' : 'hs'])));
      c.append(row); const f = r['finns_' + side]; if (f) c.append(mk('div', 'td-fin', f)); }
    if (r.venue) c.append(mk('div', 'nw-meta', r.venue));
    return c; }));
});
