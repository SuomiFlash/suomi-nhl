(function () {
  const GT = window.GD_T || {};
  const t = (k, d) => GT[k] || d;
  const mk = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const fi = document.documentElement.lang === 'fi';
  const loc = fi ? 'fi-FI' : 'en-US';
  const perLbl = (p) => p === 'OT' ? t('OT', 'OT') : p === 'SO' ? t('SO', 'SO') : fi ? p + '. erä' : ({ 1: '1st', 2: '2nd', 3: '3rd' }[p] || p + 'th') + ' period';
  const perShort = (p) => p === 'OT' ? t('OT', 'OT') : p === 'SO' ? t('SO', 'SO') : String(p);
  const finIds = () => { const s = new Set(); (dash.data('skaters').data || []).forEach((r) => { if (r.fin !== false) s.add(r.player_id); }); (dash.data('goalies').data || []).forEach((r) => s.add(r.player_id)); return s; };
  const status = (g) => {
    if (g.state === 'LIVE' || g.state === 'CRIT') return t('live', 'LIVE') + ' · ' + (g.intermission ? t('int', 'Intermission') : perShort(g.per > 3 ? (g.end === 'SO' ? 'SO' : 'OT') : String(g.per)) + (g.clock ? ' ' + g.clock : ''));
    return g.end === 'OT' ? t('fot', 'Final/OT') : g.end === 'SO' ? t('fso', 'Final/SO') : t('final', 'Final');
  };

  // ---------- game sheet overlay
  let back = null;
  const close = () => { if (!back) return; back.remove(); back = null; document.body.style.overflow = ''; if (/^#g\d+$/.test(location.hash)) history.replaceState(null, '', location.pathname + location.search); };
  window.openGame = (gid) => {
    const g = (dash.data('gamedetail').data || []).find((x) => String(x.gid) === String(gid));
    if (!g) { window.open('https://www.nhl.com/gamecenter/' + gid, '_blank', 'noopener'); return; }
    close();
    const F = finIds(); const isFin = (id, flag) => flag || F.has(id);
    back = mk('div', 'gd-back'); back.setAttribute('role', 'dialog'); back.setAttribute('aria-modal', 'true');
    const box = mk('div', 'gd-box'); back.append(box);
    back.addEventListener('click', (e) => { if (e.target === back) close(); });
    const x = mk('button', 'gd-x', '×'); x.setAttribute('aria-label', t('close', 'Close')); x.onclick = close; box.append(x);

    // header
    const hd = mk('div', 'gd-hd');
    const team = (ab, sc, win) => { const d = mk('div', 'gd-tm' + (win ? ' win' : '')); d.append(mk('b', 'gd-ab', ab), mk('span', 'gd-sc', String(sc ?? '–'))); return d; };
    const live = g.state === 'LIVE' || g.state === 'CRIT';
    hd.append(team(g.away, g.as, !live && g.as > g.hs), mk('div', 'gd-at', '@'), team(g.home, g.hs, !live && g.hs > g.as));
    box.append(mk('div', 'gd-st' + (live ? ' live' : ''), status(g)), hd);
    const d = g.date ? new Date(g.date + 'T12:00:00Z').toLocaleDateString(loc, { weekday: 'short', day: 'numeric', month: 'short' }) : '';
    box.append(mk('div', 'gd-sub', [d, g.venue].filter(Boolean).join(' · ')));

    // score and shots by period
    if (g.periods && g.periods.length) {
      const tb = mk('table', 'gd-ls'); const th = mk('tr'); th.append(mk('th', 'l', ''), ...g.periods.map((p) => mk('th', null, perShort(p.p))), mk('th', null, t('tot', 'T')));
      const rows = [[g.away, 'a', 'sa', g.as], [g.home, 'h', 'sh', g.hs]];
      const body = rows.map(([ab, k, s, tot]) => { const tr = mk('tr'); tr.append(mk('td', 'l', ab), ...g.periods.map((p) => { const c = mk('td'); c.append(mk('b', null, String(p[k] ?? 0))); if (p[s] != null) c.append(mk('small', null, ' (' + p[s] + ')')); return c; }), mk('td', 'tot', String(tot))); return tr; });
      tb.append(th, ...body);
      const w = mk('div', 'gd-sec'); w.append(mk('h3', null, t('byper', 'Goals by period (shots)')), tb); box.append(w);
    }

    // team stats
    const SL = [['sog', t('sog', 'Shots on goal')], ['faceoffWinningPctg', t('fo', 'Faceoff %')], ['powerPlay', t('pp', 'Power play')], ['pim', t('pim', 'Penalty minutes')], ['hits', t('hits', 'Hits')], ['blockedShots', t('blk', 'Blocked shots')], ['giveaways', t('gv', 'Giveaways')], ['takeaways', t('tk', 'Takeaways')]];
    const st = Object.fromEntries((g.stats || []).map((s) => [s.k, s]));
    if (SL.some(([k]) => st[k])) {
      const w = mk('div', 'gd-sec'); w.append(mk('h3', null, t('tstats', 'Team stats')));
      const head = mk('div', 'gd-srow head'); head.append(mk('b', null, g.away), mk('span'), mk('b', 'r', g.home)); w.append(head);
      SL.filter(([k]) => st[k]).forEach(([k, lbl]) => {
        const s = st[k]; const num = (v) => typeof v === 'string' ? (+v.split('/')[0] || 0) : (v || 0);
        const fmt = (v) => k === 'faceoffWinningPctg' ? Math.round((v || 0) * 100) + '%' : String(v);
        const a = num(s.a), h = num(s.h), tot = a + h || 1;
        const r = mk('div', 'gd-srow'); r.append(mk('b', null, fmt(s.a)), mk('span', 'c', lbl), mk('b', 'r', fmt(s.h)));
        const bar = mk('div', 'gd-bar'); const ba = mk('i', 'a'); ba.style.width = (a / tot * 100) + '%'; const bh = mk('i', 'h'); bh.style.width = (h / tot * 100) + '%'; bar.append(ba, bh);
        w.append(r, bar);
      });
      box.append(w);
    }

    // goals
    const gw = mk('div', 'gd-sec'); gw.append(mk('h3', null, t('goals', 'Goals and assists')));
    if (!g.goals || !g.goals.length) gw.append(mk('p', 'fn-note', live ? t('nogoalyet', 'No goals yet.') : t('nogoal', 'No goals.')));
    let lastP = null;
    (g.goals || []).forEach((x) => {
      if (x.per !== lastP) { gw.append(mk('div', 'gd-per', perLbl(x.per))); lastP = x.per; }
      const row = mk('div', 'gd-goal' + (isFin(x.id) || x.ast.some((a) => isFin(a.id)) ? ' fin' : ''));
      const left = mk('div', 'gd-gl'); left.append(mk('span', 'gd-time', x.t || ''), mk('span', 'gd-team', x.team));
      const mid = mk('div', 'gd-gm');
      const sc = mk('div', 'gd-scorer'); const sn = mk('span', isFin(x.id) ? 'fn-fin' : null, x.n + (x.td ? ' (' + x.td + ')' : '')); sc.append(sn);
      if (x.str && x.str !== 'EV') sc.append(mk('span', 'gd-chip ' + x.str.toLowerCase(), t(x.str, x.str)));
      if (x.en) sc.append(mk('span', 'gd-chip en', t('EN', 'EN')));
      const as = mk('div', 'gd-ast');
      if (!x.ast.length) as.textContent = t('unast', 'Unassisted');
      else { as.append(document.createTextNode(t('ast', 'Assists') + ': ')); x.ast.forEach((a, i) => { if (i) as.append(document.createTextNode(', ')); as.append(mk('span', isFin(a.id) ? 'fn-fin' : null, a.n + (a.td ? ' (' + a.td + ')' : ''))); }); }
      mid.append(sc, as); if (x.shot) mid.append(mk('div', 'gd-shot', t(x.shot, x.shot)));
      row.append(left, mid, mk('span', 'gd-after', x.score)); gw.append(row);
    });
    box.append(gw);

    // three stars
    if (g.stars && g.stars.length) {
      const w = mk('div', 'gd-sec'); w.append(mk('h3', null, t('stars', 'Three stars')));
      const l = mk('div', 'gd-stars'); g.stars.forEach((s) => { const c = mk('div', 'gd-star' + (isFin(s.id) ? ' fin' : '')); c.append(mk('span', 'n', '★'.repeat(s.star)), mk('b', null, s.n), mk('small', null, s.team || '')); l.append(c); });
      w.append(l); box.append(w);
    }

    // players with points (and every Finn / tracked player)
    if (g.players && g.players.length) {
      const w = mk('div', 'gd-sec'); w.append(mk('h3', null, t('pts', 'Skaters with points + Finns')));
      const wrap = mk('div', 'fn-tablewrap'); const tb = mk('table', 'gd-tab'); const h = mk('tr');
      [[t('player', 'Player'), 'l'], [t('team', 'Team'), 'l'], [t('g', 'G')], [t('a', 'A')], [t('p', 'P')], ['+/−'], [t('s', 'S')], [t('toi', 'TOI')]].forEach(([x2, c]) => h.append(mk('th', c, x2)));
      tb.append(h);
      g.players.forEach((r) => { const tr = mk('tr', isFin(r.id, r.fin) ? 'fin' : null); tr.append(mk('td', 'l', r.n), mk('td', 'l', r.team), mk('td', null, String(r.g)), mk('td', null, String(r.a)), mk('td', null, String(r.p)), mk('td', null, (r.pm > 0 ? '+' : '') + r.pm), mk('td', null, String(r.s)), mk('td', null, r.toi || '')); tb.append(tr); });
      wrap.append(tb); w.append(wrap); box.append(w);
    }
    if (g.goalies && g.goalies.length) {
      const w = mk('div', 'gd-sec'); w.append(mk('h3', null, t('gk', 'Goalies')));
      const wrap = mk('div', 'fn-tablewrap'); const tb = mk('table', 'gd-tab'); const h = mk('tr');
      [[t('goalie', 'Goalie'), 'l'], [t('team', 'Team'), 'l'], [t('svsa', 'Saves')], [t('svp', 'SV%')], [t('ga', 'GA')], [t('toi', 'TOI')], [t('dec', 'Dec')]].forEach(([x2, c]) => h.append(mk('th', c, x2)));
      tb.append(h);
      const DEC = { W: t('W', 'W'), L: t('L', 'L'), O: t('O', 'OTL') };
      g.goalies.forEach((r) => { const tr = mk('tr', isFin(r.id, r.fin) ? 'fin' : null); tr.append(mk('td', 'l', r.n), mk('td', 'l', r.team), mk('td', null, r.sv + '/' + r.sa), mk('td', null, r.svp != null ? r.svp.toFixed(3).replace(/^0/, '') : '—'), mk('td', null, String(r.ga)), mk('td', null, r.toi || ''), mk('td', null, DEC[r.dec] || '')); tb.append(tr); });
      wrap.append(tb); w.append(wrap); box.append(w);
    }
    const a = mk('a', 'gd-link', t('nhlcom', 'Full game centre on NHL.com →')); a.href = 'https://www.nhl.com/gamecenter/' + g.gid; a.target = '_blank'; a.rel = 'noopener';
    box.append(mk('p', 'fn-note', t('gold', 'Finns in gold. Numbers in brackets = season total so far.')), a);

    (document.querySelector('.fn') || document.body).append(back); document.body.style.overflow = 'hidden'; x.focus();
    history.replaceState(null, '', '#g' + g.gid);
  };
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
  window.addEventListener('load', () => { const m = /^#g(\d+)$/.exec(location.hash); if (m) setTimeout(() => window.openGame(m[1]), 300); });

  // while a game with Finns is live, reload the page every 10 minutes to pick up the newest update
  setInterval(() => {
    const live = (dash.data('news').data || []).some((r) => r.kind === 'today' && (r.state === 'LIVE' || r.state === 'CRIT'));
    if (live && !back && document.visibilityState === 'visible') location.reload();
  }, 10 * 60 * 1000);

  // ---------- "updated" stamp
  dash.draw('updated', (el) => {
    if (!window.__GEN) return; const d = new Date(window.__GEN);
    el.textContent = t('upd', 'Updated') + ' ' + d.toLocaleString(loc, { day: 'numeric', month: 'numeric', hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Helsinki', hour12: false }) + ' ' + t('fitime', 'Finland time');
  });

  // ---------- full league standings
  let view = 'div';
  document.querySelectorAll('.lg-tabs button').forEach((b) => b.addEventListener('click', () => { view = b.dataset.v; document.querySelectorAll('.lg-tabs button').forEach((x2) => x2.classList.toggle('on', x2 === b)); dash.draw('league'); }));
  const DIVS = { Atlantic: t('Atlantic', 'Atlantic'), Metropolitan: t('Metropolitan', 'Metropolitan'), Central: t('Central', 'Central'), Pacific: t('Pacific', 'Pacific'), Eastern: t('Eastern', 'Eastern Conference'), Western: t('Western', 'Western Conference') };
  const table = (title, rows, rankKey, cut) => {
    const w = mk('div', 'lg-block'); if (title) w.append(mk('h3', null, title));
    const wrap = mk('div', 'fn-tablewrap'); const tb = mk('table', 'lg-tab'); const h = mk('tr');
    [['#'], [t('team', 'Team'), 'l'], [t('gp', 'GP')], [t('w', 'W')], [t('l', 'L')], [t('otl', 'OTL')], [t('pts2', 'PTS')], [t('pct', 'P%')], [t('rw', 'RW')], [t('gf', 'GF')], [t('ga2', 'GA')], [t('diff', 'DIFF')], [t('l10', 'L10'), 'l'], [t('strk', 'STRK'), 'l'], [t('finns', 'Finns'), 'l']].forEach(([x2, c]) => h.append(mk('th', c, x2)));
    tb.append(h);
    rows.forEach((r, i) => {
      const tr = mk('tr', (r.finns ? 'fin' : '') + (cut && i === cut - 1 ? ' cut' : ''));
      const nm = mk('td', 'l'); nm.append(mk('b', null, r.team), mk('span', 'lg-nm', ' ' + (r.name || '')));
      const fins = mk('td', 'l lg-fins'); if (r.finns) { fins.textContent = '🇫🇮 ' + r.finns.split(', ').map((n) => n.split(' ').slice(1).join(' ')).join(', '); fins.title = r.finns; }
      const df = mk('td', r.diff > 0 ? 'pos' : r.diff < 0 ? 'neg' : null, (r.diff > 0 ? '+' : '') + r.diff);
      tr.append(mk('td', 'rk', String(typeof rankKey === 'function' ? rankKey(r, i) : r[rankKey])), nm, mk('td', null, String(r.gp)), mk('td', null, String(r.w)), mk('td', null, String(r.l)), mk('td', null, String(r.otl)),
        mk('td', 'pts', String(r.pts)), mk('td', null, r.pct != null ? r.pct.toFixed(3).replace(/^0/, '') : ''), mk('td', null, String(r.rw ?? '')), mk('td', null, String(r.gf)), mk('td', null, String(r.ga)), df,
        mk('td', 'l', r.l10), mk('td', 'l', fi ? r.streak.replace(/^OT/, 'JA').replace(/^W/, 'V').replace(/^L/, 'T') : r.streak), fins);
      tb.append(tr);
    });
    wrap.append(tb); w.append(wrap); return w;
  };
  dash.draw('league', (el) => {
    const L = (dash.data('league').data || []).slice();
    if (!L.length) { el.replaceChildren(mk('p', 'fn-note', t('nolg', 'Standings not available.'))); return; }
    const out = [];
    if (view === 'league') out.push(table(null, L.sort((a, b) => a.league_rank - b.league_rank), 'league_rank'));
    else for (const conf of ['Eastern', 'Western']) {
      const C = L.filter((r) => r.conf === conf); if (!C.length) continue;
      const divs = [...new Set(C.map((r) => r.div))].sort();
      if (view === 'div') { const g = mk('div', 'lg-conf'); g.append(mk('h3', 'lg-ch', DIVS[conf] || conf)); divs.forEach((dv) => g.append(table(DIVS[dv] || dv, C.filter((r) => r.div === dv).sort((a, b) => a.div_rank - b.div_rank), 'div_rank'))); out.push(g); }
      else {
        const g = mk('div', 'lg-conf'); g.append(mk('h3', 'lg-ch', DIVS[conf] || conf));
        divs.forEach((dv) => g.append(table(DIVS[dv] || dv, C.filter((r) => r.div === dv && r.div_rank <= 3).sort((a, b) => a.div_rank - b.div_rank), 'div_rank')));
        g.append(table(t('wc', 'Wild card'), C.filter((r) => r.div_rank > 3).sort((a, b) => (a.wc || 99) - (b.wc || 99) || a.conf_rank - b.conf_rank), (r, i) => 'WC' + (i + 1), 2));
        out.push(g);
      }
    }
    el.replaceChildren(...out);
  });
})();
