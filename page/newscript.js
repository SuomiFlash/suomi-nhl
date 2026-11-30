const H = window.FN, K = window.FN.C;
H.asort = 'ovr_p';
document.querySelectorAll('#fn-sort').forEach((s) => s.addEventListener('change', () => dash.draw('skaters2')));
document.querySelectorAll('#fn-asort').forEach((s) => s.addEventListener('change', () => { H.asort = s.value; dash.draw('advtable'); }));
function msg(el, st, what) { if (st === 'error') { el.replaceChildren(); el.textContent = what + ' failed to load.'; return false; } if (st !== 'ok') { el.replaceChildren(); return false; } return true; }
function tbl(tb, rows, cols) {
  tb.replaceChildren(...rows.map((r) => { const tr = document.createElement('tr');
    cols.forEach((c) => { const td = document.createElement('td'); const v = c.f ? c.f(r) : r[c.k]; td.textContent = v == null || v === '' ? '—' : v;
      if (c.l) td.className = 'l'; if (c.cls) td.className += ' ' + c.cls(r);
      if (c.heat) { const p = c.heat(r); if (p != null) { td.classList.add('hc'); td.style.background = H.heat(p / 100); } } tr.append(td); });
    return tr; }));
}
const sgn = (v, d) => v == null ? null : (v > 0 ? '+' : '') + d3.format('.' + d + 'f')(v);
const mm = (v) => v == null ? null : H.mins(v);

dash.draw('skaters2', (tb) => {
  const d = dash.data('skaters'); if (d.status !== 'ok') { tb.replaceChildren(); return; }
  const k = H.sort; const rows = d.data.slice().sort((a, b) => (b[k] ?? -1) - (a[k] ?? -1) || b.p - a.p);
  tbl(tb, rows, [{ k: 'player' }, { k: 'team', l: 1 }, { k: 'pos', l: 1 }, { k: 'gp' }, { k: 'g' }, { k: 'a' }, { k: 'p' },
    { k: 'p_per_gp', f: (r) => H.f2(r.p_per_gp) }, { k: 'pm', f: (r) => (r.pm > 0 ? '+' : '') + r.pm, cls: (r) => r.pm > 0 ? 'fn-good' : r.pm < 0 ? 'fn-bad' : '' }, { k: 'ppg' }, { k: 'sog' },
    { k: 'sh_pct', f: (r) => H.f1(r.sh_pct * 100) }, { k: 'toi_min', f: (r) => mm(r.toi_min) }, { k: 'last5_p' },
    { k: 'pt_streak', f: (r) => r.pt_streak ? r.pt_streak + ' gm' : null, cls: (r) => r.pt_streak >= 3 ? 'fn-good' : '' }]);
});

dash.draw('advtable', (tb) => {
  const d = dash.data('advanced');
  if (d.status !== 'ok') { tb.replaceChildren(); return; }
  const k = H.asort; const rows = d.data.slice().sort((a, b) => (b[k] ?? -999) - (a[k] ?? -999));
  tbl(tb, rows, [{ k: 'player' }, { k: 'team', l: 1 }, { k: 'pos', l: 1 }, { k: 'toi_all', f: (r) => mm(r.toi_all) }, { k: 'toi_ev', f: (r) => mm(r.toi_ev) },
    { k: 'toi_pp', f: (r) => mm(r.toi_pp), heat: (r) => r.pp_p }, { k: 'toi_pk', f: (r) => mm(r.toi_pk), heat: (r) => r.pk_p },
    { k: 'ixg_tot', f: (r) => H.f2(r.ixg_tot), heat: (r) => r.ixg_p }, { k: 'g_tot' }, { k: 'gax', f: (r) => sgn(r.gax, 2), heat: (r) => r.fin_p }, { k: 'hdx', f: (r) => H.f2(r.hdx) },
    { k: 'xgf', f: (r) => H.f1(r.xgf), heat: (r) => r.xgf_p }, { k: 'cf', f: (r) => H.f1(r.cf) },
    { k: 'tkn', heat: (r) => r.tk_p }, { k: 'gvn', heat: (r) => r.gv_p }, { k: 'dzgv' }, { k: 'hits', heat: (r) => r.hit_p }, { k: 'blk' },
    { k: 'pend', heat: (r) => r.pen_p }, { k: 'pent' }, { k: 'ozs', f: (r) => H.f1(r.ozs) }, { k: 'ovr_p', heat: (r) => r.ovr_p }]);
});

dash.draw('pcard2', (el) => {
  const d = dash.data('skaters'), a = dash.data('advanced');
  if (!msg(el, d.status, 'Player data')) { el.textContent = '—'; return; }
  const r = d.data.find((x) => x.player === H.sel) || d.data[0]; if (!r) { el.textContent = '—'; return; }
  const x = a.status === 'ok' ? a.data.find((q) => q.player === r.player) : null;
  const sp = (t, tag) => { const s = document.createElement(tag || 'span'); s.textContent = t; return s; };
  const top = document.createElement('div'); top.className = 'pc-top';
  const num = document.createElement('div'); num.className = 'pc-num'; num.append(sp('#' + r.num, 'b'), sp(r.team));
  const mid = document.createElement('div'); const nm = sp(r.player, 'div'); nm.className = 'pc-name';
  const info = document.createElement('dl'); info.className = 'pc-info';
  const add = (k, t) => { const dt = document.createElement('dt'); dt.textContent = k; const dd = document.createElement('dd'); dd.textContent = t; info.append(dt, dd); };
  add('Pos', r.pos); add('Age', String(r.age));
  if (x) { add('TOI', mm(x.toi_all)); add('EV·PP·PK', mm(x.toi_ev) + ' · ' + mm(x.toi_pp) + ' · ' + mm(x.toi_pk)); }
  mid.append(nm, info);
  const big = document.createElement('div'); big.className = 'pc-big'; const ov = x ? x.ovr_p : null; big.style.background = ov == null ? '#3b4c66' : H.heat(ov / 100);
  big.append(sp('Overall %ile', 'small'), sp(ov == null ? '—' : String(ov), 'b'));
  top.append(num, mid, big);
  const tiles = document.createElement('div'); tiles.className = 'pc-tiles t12';
  [['EV Offence', 'evo_p'], ['EV Defence', 'evd_p'], ['xGF%', 'xgf_p'], ['PP', 'pp_p'], ['PK', 'pk_p'], ['Finishing', 'fin_p'],
   ['ixG / 60', 'ixg_p'], ['1st Assists', 'a1_p'], ['Penalties', 'pen_p'], ['Takeaways', 'tk_p'], ['Giveaways', 'gv_p'], ['Hits', 'hit_p']].forEach(([lbl, f]) => {
    const t = document.createElement('div'); t.className = 'pc-t'; const v = x ? x[f] : null;
    const b = sp(v == null ? '—' : String(v), 'b'); b.style.background = v == null ? '#3b4c66' : H.heat(v / 100); t.append(sp(lbl, 'small'), b); tiles.append(t); });
  const st = document.createElement('div'); st.className = 'pc-stats';
  const box = (l, v) => { const dv = document.createElement('div'); dv.append(sp(v, 'b'), document.createTextNode(l)); st.append(dv); };
  box('GP', String(r.gp)); box('G', String(r.g)); box('A', String(r.a)); box('P', String(r.p));
  if (x) { box('ixG', H.f2(x.ixg_tot)); box('G−xG', sgn(x.gax, 2)); box('xGF%', H.f1(x.xgf)); box('CF%', H.f1(x.cf));
    box('TK', String(x.tkn)); box('GV', String(x.gvn)); box('D-zone GV', String(x.dzgv)); box('OZ start%', H.f1(x.ozs)); }
  const note = document.createElement('p'); note.className = 'fn-note';
  note.textContent = x && !x.eligible ? 'Under 150 minutes this season — too small a sample to rank.' : 'Tiles = percentile vs NHL players at his position this season (50 = league average, blue good, red poor). Expected goals: MoneyPuck.';
  el.replaceChildren(top, tiles, st, note);
});

function trendRows() { const t = dash.data('trend'); return t.status === 'ok' ? t.data.filter((r) => r.player === H.sel) : []; }
function lineChart(el, rows, series, label) {
  const W = el.clientWidth, Ht = 170, m = { t: 12, r: 14, b: 24, l: 34 };
  const x = d3.scalePoint().domain([...new Set(dash.data('trend').data.map((r) => r.season))].sort()).range([m.l, W - m.r]).padding(0.3); const y = d3.scaleLinear().domain([0, 100]).range([Ht - m.b, m.t]);
  const svg = d3.create('svg').attr('viewBox', `0 0 ${W} ${Ht}`).attr('height', Ht).attr('role', 'img').attr('aria-label', label);
  svg.append('g').attr('transform', `translate(${m.l},0)`).call(d3.axisLeft(y).tickValues([0, 25, 50, 75, 100]).tickFormat((v) => v + '%').tickSize(-(W - m.l - m.r))).call((g) => g.selectAll('line').style('stroke', K.grid)).call((g) => g.select('.domain').remove());
  svg.append('g').attr('transform', `translate(0,${Ht - m.b})`).call(d3.axisBottom(x).tickSize(0)).call((g) => g.select('.domain').remove()).selectAll('text').attr('dy', '1em');
  const tip = H.tip(el); el.replaceChildren(svg.node(), tip);
  for (const [f, col, name] of series) {
    const pts = rows.filter((r) => r[f] != null).sort((a, b) => a.season.localeCompare(b.season));
    svg.append('path').datum(pts).attr('d', d3.line().x((r) => x(r.season)).y((r) => y(r[f]))).style('fill', 'none').style('stroke', col).style('stroke-width', 2.5);
    svg.append('g').selectAll('circle').data(pts).join('circle').attr('cx', (r) => x(r.season)).attr('cy', (r) => y(r[f])).attr('r', 4.5).style('fill', col).style('stroke', '#0b1626')
      .on('pointermove', (ev, r) => H.showTip(el, tip, ev, [r.season + ' · ' + name, r[f] + 'th percentile', r.gp + ' games'])).on('pointerleave', () => { tip.hidden = true; });
  }
  return { svg, x, y };
}
dash.draw('ovrline', (el) => {
  const rows = trendRows().filter((r) => r.overall_p != null);
  if (!rows.length) { el.textContent = 'Not enough ice time to rank in these seasons.'; return; }
  const { svg, x, y } = lineChart(el, rows, [['overall_p', '#e8eef6', 'Overall']], 'Overall percentile by season for ' + H.sel);
  svg.append('g').selectAll('text').data(rows).join('text').attr('x', (r) => x(r.season)).attr('y', (r) => y(r.overall_p) - 9).attr('text-anchor', 'middle').style('fill', '#e8eef6').style('font-weight', 700).text((r) => r.overall_p);
});
dash.draw('odfline', (el) => {
  const rows = trendRows().filter((r) => r.offence_p != null);
  if (!rows.length) { el.textContent = 'Not enough ice time to rank in these seasons.'; return; }
  lineChart(el, rows, [['offence_p', K.blue, 'Offence'], ['defence_p', K.red, 'Defence'], ['finishing_p', K.gold, 'Finishing']], 'Offence, defence and finishing percentiles by season for ' + H.sel);
});
document.querySelectorAll('#fn-player').forEach((s) => s.addEventListener('change', () => { H.sel = s.value; ['pcard2', 'ovrline', 'odfline', 'logbars'].forEach((n) => dash.draw(n)); }));

dash.draw('quad', (el) => {
  const d = dash.data('advanced'); if (!msg(el, d.status, 'Advanced stats')) return;
  const rows = d.data.filter((r) => r.eligible && r.evo_p != null && r.evd_p != null);
  const W = el.clientWidth, Ht = Math.max(300, Math.min(460, W * 0.55)), m = { t: 30, r: 16, b: 46, l: 40 };
  const x = d3.scaleLinear().domain([0, 100]).range([m.l, W - m.r]), y = d3.scaleLinear().domain([0, 100]).range([Ht - m.b, m.t]);
  const sz = d3.scaleSqrt().domain(d3.extent(rows, (r) => r.toi_all)).range([4, 10]);
  const svg = d3.create('svg').attr('viewBox', `0 0 ${W} ${Ht}`).attr('height', Ht).attr('role', 'img').attr('aria-label', 'Finnish skaters by 5-on-5 offence and defence percentile');
  svg.append('rect').attr('x', x(50)).attr('y', y(100)).attr('width', x(100) - x(50)).attr('height', y(50) - y(100)).style('fill', 'rgba(31,143,224,.10)');
  svg.append('rect').attr('x', x(0)).attr('y', y(50)).attr('width', x(50) - x(0)).attr('height', y(0) - y(50)).style('fill', 'rgba(192,49,61,.10)');
  svg.append('g').attr('transform', `translate(0,${Ht - m.b})`).call(d3.axisBottom(x).tickValues([0, 25, 50, 75, 100])).call((g) => g.selectAll('line,path').style('stroke', '#34496b'));
  svg.append('g').attr('transform', `translate(${m.l},0)`).call(d3.axisLeft(y).tickValues([0, 25, 50, 75, 100])).call((g) => g.selectAll('line,path').style('stroke', '#34496b'));
  svg.append('line').attr('x1', x(50)).attr('x2', x(50)).attr('y1', m.t).attr('y2', Ht - m.b).style('stroke', K.ref).style('stroke-dasharray', '4 3').style('opacity', .6);
  svg.append('line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y(50)).attr('y2', y(50)).style('stroke', K.ref).style('stroke-dasharray', '4 3').style('opacity', .6);
  svg.append('text').attr('x', W - m.r - 4).attr('y', m.t + 12).attr('text-anchor', 'end').style('fill', '#7fc3f5').text('Dominant both ways');
  svg.append('text').attr('x', m.l + 4).attr('y', Ht - m.b - 6).style('fill', '#ff9aa3').text('Out-chanced');
  svg.append('text').attr('x', W - m.r).attr('y', Ht - 4).attr('text-anchor', 'end').text('EV offence percentile →');
  svg.append('text').attr('x', 4).attr('y', 12).text('↑ EV defence percentile');
  const tip = H.tip(el); el.replaceChildren(svg.node(), tip);
  svg.append('g').selectAll('circle').data(rows).join('circle').attr('cx', (r) => x(r.evo_p)).attr('cy', (r) => y(r.evd_p)).attr('r', (r) => sz(r.toi_all))
    .style('fill', (r) => r.group === 'D' ? K.gold : K.blue).style('stroke', '#0b1626').style('stroke-width', 1.5)
    .on('pointermove', (ev, r) => H.showTip(el, tip, ev, [r.player + ' (' + r.team + ', ' + r.pos + ')', 'EV offence ' + r.evo_p + 'th · EV defence ' + r.evd_p + 'th', 'xGF% ' + H.f1(r.xgf) + ' · TOI ' + H.mins(r.toi_all)]))
    .on('pointerleave', () => { tip.hidden = true; });
  const lg = svg.append('g'), boxes = [], sr = svg.node().getBoundingClientRect(), sc = sr.width ? W / sr.width : 1;
  svg.selectAll('text').each(function () { const b = this.getBoundingClientRect(); boxes.push({ x0: (b.left - sr.left) * sc - 2, x1: (b.right - sr.left) * sc + 2, y0: (b.top - sr.top) * sc - 2, y1: (b.bottom - sr.top) * sc + 2 }); });
  rows.slice().sort((a, b) => b.toi_all - a.toi_all).forEach((r) => {
    const t = lg.append('text').attr('y', y(r.evd_p) + 4).style('fill', '#e8eef6').text(r.player.split(' ').slice(-1)[0]);
    const tw = t.node().getComputedTextLength() || r.player.length * 6, right = x(r.evo_p) > W - 90, x0 = right ? x(r.evo_p) - 12 - tw : x(r.evo_p) + 12; t.attr('x', x0);
    const b = { x0, x1: x0 + tw, y0: y(r.evd_p) - 8, y1: y(r.evd_p) + 6 };
    const hit = boxes.some((o) => b.x0 < o.x1 && b.x1 > o.x0 && b.y0 < o.y1 && b.y1 > o.y0) || rows.some((o) => o !== r && x(o.evo_p) > b.x0 - 5 && x(o.evo_p) < b.x1 + 5 && Math.abs(y(o.evd_p) - y(r.evd_p)) < 9);
    if (hit) t.remove(); else boxes.push(b);
  });
});

dash.draw('goalies2', (tb) => {
  const d = dash.data('goalies'); if (d.status !== 'ok') { tb.replaceChildren(); return; }
  tbl(tb, d.data.slice().sort((a, b) => (b.gsax ?? -99) - (a.gsax ?? -99)), [{ k: 'player' }, { k: 'team', l: 1 }, { k: 'gp' }, { k: 'w' }, { k: 'l' }, { k: 'otl' },
    { k: 'gaa', f: (r) => H.f2(r.gaa) }, { k: 'svp', f: (r) => H.f3(r.svp) }, { k: 'gsax', f: (r) => sgn(r.gsax, 2), heat: (r) => r.gsax_p },
    { k: 'gsax60', f: (r) => sgn(r.gsax60, 3) }, { k: 'hd_gsax', f: (r) => sgn(r.hd_gsax, 2) }, { k: 'last5_svp', f: (r) => H.f3(r.last5_svp) }]);
});
dash.draw('gsax', (el) => {
  const d = dash.data('goalies'); if (!msg(el, d.status, 'Goalie stats')) return;
  const rows = d.data.filter((r) => r.gsax != null).sort((a, b) => b.gsax - a.gsax);
  const W = el.clientWidth, rowH = 26, lw = Math.min(180, W * 0.4), Ht = rows.length * rowH + 10;
  const ext = d3.max(rows, (r) => Math.abs(r.gsax)) || 1; const x = d3.scaleLinear().domain([-ext, ext]).range([lw + 30, W - 40]);
  const svg = d3.create('svg').attr('viewBox', `0 0 ${W} ${Ht}`).attr('height', Ht).attr('role', 'img').attr('aria-label', 'Goals saved above expected per Finnish goalie');
  svg.append('line').attr('x1', x(0)).attr('x2', x(0)).attr('y1', 0).attr('y2', Ht).style('stroke', K.ref);
  const g = svg.selectAll('g.r').data(rows).join('g').attr('transform', (r, i) => `translate(0,${i * rowH + 4})`);
  g.append('text').attr('x', 0).attr('y', 14).text((r) => r.player + ' (' + r.team + ')');
  g.append('rect').attr('x', (r) => Math.min(x(0), x(r.gsax))).attr('y', 3).attr('height', 14).attr('rx', 2).attr('width', (r) => Math.max(1, Math.abs(x(r.gsax) - x(0)))).style('fill', (r) => r.gsax >= 0 ? K.blue : K.red);
  g.append('text').attr('x', (r) => r.gsax >= 0 ? x(r.gsax) + 4 : x(r.gsax) - 4).attr('text-anchor', (r) => r.gsax >= 0 ? 'start' : 'end').attr('y', 14).style('fill', '#e8eef6').text((r) => sgn(r.gsax, 1));
  const tip = H.tip(el); el.replaceChildren(svg.node(), tip);
  g.on('pointermove', (ev, r) => H.showTip(el, tip, ev, [r.player, 'GSAx ' + sgn(r.gsax, 2) + ' (' + r.xga + ' xGA vs ' + r.ga + ' GA)', 'High-danger GSAx ' + sgn(r.hd_gsax, 2) + ' · 5v5 GSAx ' + sgn(r.ev_gsax, 2)])).on('pointerleave', () => { tip.hidden = true; });
});
