const Q = window.FN; Q.game = null;
const r1 = (v) => v == null || !isFinite(v) ? null : Math.round(v * 10) / 10;
dash.calc('season_avg', { inputs: ['skaters', 'advanced', 'goalies'],
  fn: (skaters, advanced, goalies) => [
    ...skaters.map((s) => { const a = advanced.find((x) => x.player === s.player) || {}; const gp = s.gp || 1;
      return { player: s.player, g: r1(s.g / gp), a: r1(s.a / gp), p: r1(s.p / gp), sog: r1(s.sog / gp), pm: r1(s.pm / gp), hits: r1((a.hits ?? NaN) / gp), blk: r1((a.blk ?? NaN) / gp), tk: r1((a.tkn ?? NaN) / gp), gv: r1((a.gvn ?? NaN) / gp), toi: r1(s.toi_min) }; }),
    ...goalies.map((g) => ({ player: g.player, sa: r1(g.sa / (g.gp || 1)), ga: r1((g.sa - (g.sa * g.svp)) / (g.gp || 1)), svp: g.svp }))] });
dash.calc('goalie_pct', { inputs: ['goalies'],
  fn: (goalies) => goalies.map((g) => ({ player: g.player, svp: g.svp_pctile == null ? null : Math.round(g.svp_pctile * 100), gaa: g.gaa_pctile == null ? null : Math.round(g.gaa_pctile * 100),
    hdsv: g.hd_svp_pctile == null ? null : Math.round(g.hd_svp_pctile * 100), gsax: g.gsax_p ?? null })) });

const isGoalie = (name) => dash.data('goalies').data.some((x) => x.player === name);
function showFor(name) {
  const gk = isGoalie(name);
  document.querySelectorAll('#player-card, #ovr-chart, #log-h, #log-chart').forEach((e) => { const box = e.closest('.fn-two2') || e; box.hidden = gk; });
  document.querySelectorAll('#log-h').forEach((e) => { const lg = e.nextElementSibling; if (lg) lg.hidden = gk; });
  document.querySelectorAll('#player .fn-two2 + .fn-note').forEach((e) => { e.hidden = gk; });
  document.querySelectorAll('#goalie-card').forEach((e) => { e.hidden = !gk; });
}
dash.draw('playerpick2', (sel) => {
  const sk = dash.data('skaters').data.slice().sort((a, b) => b.p - a.p), gk = dash.data('goalies').data.slice().sort((a, b) => b.gp - a.gp);
  if (!Q.sel && sk.length) Q.sel = sk[0].player;
  const og1 = document.createElement('optgroup'); og1.label = 'Skaters'; og1.append(...sk.map((r) => new Option(r.player + ' — ' + r.team + ' · ' + r.p + ' P', r.player)));
  const og2 = document.createElement('optgroup'); og2.label = 'Goalies'; og2.append(...gk.map((r) => new Option(r.player + ' — ' + r.team + ' · ' + r.gp + ' GP', r.player)));
  sel.replaceChildren(og1, og2); sel.value = Q.sel || '';
  sel.onchange = () => { Q.sel = sel.value; Q.game = null; showFor(Q.sel); ['pcard2', 'gcard', 'ovrline', 'odfline', 'logbars', 'gamepick', 'gameline'].forEach((n) => dash.draw(n)); };
});

dash.draw('gcard', (el) => {
  const r = dash.data('goalies').data.find((x) => x.player === Q.sel); if (!r) { el.textContent = '—'; return; }
  const p = dash.data('goalie_pct').data.find((x) => x.player === r.player);
  const sp = (t, tag) => { const s = document.createElement(tag || 'span'); s.textContent = t; return s; };
  const top = document.createElement('div'); top.className = 'pc-top';
  const num = document.createElement('div'); num.className = 'pc-num'; num.append(sp('#' + r.num, 'b'), sp(r.team));
  const mid = document.createElement('div'); const nm = sp(r.player, 'div'); nm.className = 'pc-name';
  const info = document.createElement('dl'); info.className = 'pc-info';
  const add = (k, t) => { const dt = document.createElement('dt'); dt.textContent = k; const dd = document.createElement('dd'); dd.textContent = t; info.append(dt, dd); };
  add('Pos', 'G'); add('Age', String(r.age)); add('Born', r.birthplace); add('Record', r.w + '-' + r.l + '-' + r.otl);
  mid.append(nm, info);
  const big = document.createElement('div'); big.className = 'pc-big'; const gs = p ? p.gsax : null; big.style.background = gs == null ? '#3b4c66' : Q.heat(gs / 100);
  big.append(sp('GSAx %ile', 'small'), sp(gs == null ? '—' : String(gs), 'b'));
  top.append(num, mid, big);
  const tiles = document.createElement('div'); tiles.className = 'pc-tiles';
  [['Save %', 'svp'], ['GAA', 'gaa'], ['High-danger SV%', 'hdsv'], ['GSAx', 'gsax']].forEach(([lbl, f]) => {
    const t = document.createElement('div'); t.className = 'pc-t'; const v = p ? p[f] : null;
    const b = sp(v == null ? '—' : String(v), 'b'); b.style.background = v == null ? '#3b4c66' : Q.heat(v / 100); t.append(sp(lbl, 'small'), b); tiles.append(t); });
  const st = document.createElement('div'); st.className = 'pc-stats';
  const box = (l, v) => { const dv = document.createElement('div'); dv.append(sp(v, 'b'), document.createTextNode(l)); st.append(dv); };
  box('GP', String(r.gp)); box('GAA', Q.f2(r.gaa)); box('SV%', Q.f3(r.svp)); box('GSAx', sgn(r.gsax, 2));
  box('HD GSAx', sgn(r.hd_gsax, 2)); box('5v5 GSAx', sgn(r.ev_gsax, 2)); box('SO', String(r.so)); box('L5 SV%', Q.f3(r.last5_svp));
  const note = document.createElement('p'); note.className = 'fn-note'; note.textContent = 'Tiles = percentile vs NHL goalies this season (50 = average). GSAx = goals saved above expected (MoneyPuck); others from NHL EDGE.';
  el.replaceChildren(top, tiles, st, note);
});

function gamesFor(name) { return dash.data('game_lines').data.filter((r) => r.player === name).sort((a, b) => b.date.localeCompare(a.date)); }
dash.draw('gamepick', (sel) => {
  const rows = gamesFor(Q.sel);
  if (!Q.game || !rows.some((r) => r.date === Q.game)) Q.game = rows[0] ? rows[0].date : null;
  sel.replaceChildren(...rows.map((r, i) => new Option((i === 0 ? 'Last game · ' : '') + r.game + ' · ' + r.result + ' ' + r.score, r.date)));
  sel.value = Q.game || ''; sel.disabled = !rows.length;
  sel.onchange = () => { Q.game = sel.value; dash.draw('gameline'); };
});
dash.draw('gameline', (el) => {
  const g = gamesFor(Q.sel).find((r) => r.date === Q.game); if (!g) { el.textContent = 'No games this season.'; return; }
  const a = dash.data('season_avg').data.find((x) => x.player === g.player);
  const sp = (t, tag) => { const s = document.createElement(tag || 'span'); s.textContent = t; return s; };
  const head = document.createElement('div'); head.className = 'gl-head';
  const res = sp(g.result + ' ' + g.score); res.className = 'gl-res ' + g.result;
  const sub = sp(g.game + (g.goalie ? ' · decision ' + g.decision : '')); sub.className = 'gl-sub';
  head.append(res, sub);
  const tiles = document.createElement('div'); tiles.className = 'gl-tiles';
  const tile = (lbl, f, txt, avf, avtxt, better) => {
    const t = document.createElement('div'); t.className = 'gl-t'; t.append(sp(lbl, 'small'), sp(txt, 'b'));
    if (a && avf && a[avf] != null) { t.append(sp('avg ' + (avtxt ?? String(a[avf])), 'i'));
      const v = g[f], m = a[avf]; if (v != null && v !== m) t.classList.add((better === 'low' ? v < m : v > m) ? 'up' : 'dn'); }
    tiles.append(t); };
  if (g.goalie) {
    tile('Saves', 'sv', String(g.sv)); tile('Shots against', 'sa', String(g.sa), 'sa');
    tile('Goals against', 'ga', String(g.ga), 'ga', null, 'low'); tile('SV%', 'svp', Q.f3(g.svp), 'svp', Q.f3(a && a.svp));
    tile('TOI', 'toi', Q.mins(g.toi));
  } else {
    tile('G', 'g', String(g.g), 'g'); tile('A', 'a', String(g.a), 'a'); tile('P', 'p', String(g.p), 'p'); tile('+/−', 'pm', (g.pm > 0 ? '+' : '') + g.pm, 'pm');
    tile('Shots', 'sog', String(g.sog), 'sog'); tile('Hits', 'hits', String(g.hits), 'hits'); tile('Blocks', 'blk', String(g.blk), 'blk');
    tile('Takeaways', 'tk', String(g.tk), 'tk'); tile('Giveaways', 'gv', String(g.gv), 'gv', null, 'low');
    tile('TOI', 'toi', Q.mins(g.toi), 'toi', a && Q.mins(a.toi)); tile('Shifts', 'shifts', String(g.shifts)); tile('PIM', 'pim', String(g.pim));
    if (g.fo_pct != null) tile('Faceoff %', 'fo_pct', String(g.fo_pct));
  }
  el.replaceChildren(head, tiles);
});
