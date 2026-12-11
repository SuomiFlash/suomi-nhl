import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fi
d0 = json.load(open('raw/data.json'))
from datetime import date as _d
_n = _d.fromisoformat(d0['date']); UPD = d0['gen'][:10]
h = open('page/index_base.html').read()
def rep(a, b):
    global h
    assert a in h, a[:60]; h = h.replace(a, b, 1)
rep('.fn details li { margin: 4px 0; }\n</style>', '''.fn details li { margin: 4px 0; }
.fn-two2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; }
.fn-small { min-height: 170px; }
.pc-tiles.t12 { grid-template-columns: repeat(6, 1fr); }
@media (max-width: 700px) { .pc-tiles.t12 { grid-template-columns: repeat(3, 1fr); } }
.fn-lg { display: flex; gap: 10px; font-size: 11px; margin: -4px 0 4px; }
</style>''')
rep('''          <div class="fn-pc" id="player-card" data-draw="pcard">—</div>
          <h3 id="log-h">Last 10 games</h3>''', '''          <div class="fn-pc" id="player-card" data-draw="pcard2">—</div>
          <div class="fn-two2">
            <div><h3 id="ovr-h">Overall percentile rank</h3><div class="fn-chart fn-small" id="ovr-chart" data-draw="ovrline"></div></div>
            <div><h3 id="odf-h">Offence vs defence vs finishing</h3>
              <div class="fn-lg"><span style="color:#2f9be6">● Offence</span><span style="color:#e0525e">● Defence</span><span style="color:#d4a93c">● Finishing</span></div>
              <div class="fn-chart fn-small" id="odf-chart" data-draw="odfline"></div></div>
          </div>
          <p class="fn-note">Percentile vs NHL players at his position each season (min. 400 minutes in past seasons, 150 this season). Offence = on-ice expected goals for per 60 at 5-on-5; defence = on-ice expected goals against per 60 (lower is better); finishing = goals minus expected goals per 60.</p>
          <h3 id="log-h">Last 10 games</h3>''')
rep('''          <h3 id="shots-h">Shot locations (season)</h3>
          <div class="fn-chart" id="shot-chart" data-source="shots" data-draw="shotbars"></div>
''', '')
rep('''          <option value="hd_goals">Sort: High-danger goals</option><option value="speed_kmh">Sort: Top speed</option><option value="shot_kmh">Sort: Hardest shot</option>''', '')
a = h.index('<th data-field="pt_streak">Strk</th><th data-field="hd_goals">'); b = h.index('</section>', a) + len('</section>')
h = h[:a] + '''<th data-field="pt_streak">Strk</th></tr></thead>
          <tbody data-draw="skaters2"></tbody>
        </table>
        <p class="fn-note">TOI is average ice time per game, all situations. Strk is consecutive games with a point.</p>
      </div>
    </section>

    <section class="fn-panel" id="advanced">
      <div class="fn-ph"><h2>Advanced — expected goals, ice time, takeaways &amp; giveaways</h2>
        <select class="dash-select" id="fn-asort" aria-label="Sort advanced table by">
          <option value="ovr_p">Sort: Overall percentile</option><option value="ixg_tot">Sort: ixG</option><option value="gax">Sort: Goals above expected</option>
          <option value="xgf">Sort: xGF%</option><option value="toi_all">Sort: Ice time</option><option value="toi_pp">Sort: PP ice time</option><option value="toi_pk">Sort: PK ice time</option>
          <option value="tkn">Sort: Takeaways</option><option value="gvn">Sort: Giveaways</option><option value="hits">Sort: Hits</option>
        </select></div>
      <div class="fn-pb fn-tablewrap">
        <table id="adv-table">
          <thead><tr><th>Player</th><th class="l">Team</th><th class="l">Pos</th><th>TOI</th><th>EV</th><th>PP</th><th>PK</th><th>ixG</th><th>G</th><th>G−xG</th><th>HD xG</th><th>xGF%</th><th>CF%</th><th>TK</th><th>GV</th><th>D-zone GV</th><th>Hits</th><th>Blk</th><th>Pen drawn</th><th>Pen taken</th><th>OZ start%</th><th>Overall</th></tr></thead>
          <tbody data-draw="advtable"></tbody>
        </table>
        <p class="fn-note">All situations unless noted. TOI per game in minutes (EV = 5-on-5, PP = 5-on-4, PK = 4-on-5). ixG = individual expected goals from his own shots; G−xG = goals above expected (finishing). xGF% and CF% = share of expected goals / shot attempts his team gets while he is on the ice at 5-on-5. Shading = NHL percentile at his position (blue good, red poor); for giveaways fewer is better. Overall = average of 8 percentiles (EV offence, EV defence, PP, PK, finishing, ixG, primary assists, penalty differential). Players under 150 minutes are not ranked.</p>
      </div>
    </section>''' + h[b:]
a = h.index('<div class="fn-ph"><h2>EDGE tracking'); b = h.index('</section>', a)
h = h[:a] + '''<div class="fn-ph"><h2>5-on-5 impact — offence vs defence</h2>
        <div class="fn-legend"><span><i class="fn-sw" style="background:#2f9be6"></i>Forwards</span><span><i class="fn-sw" style="background:#d4a93c"></i>Defense</span></div></div>
      <div class="fn-pb"><div class="fn-chart" id="impact-quad" data-draw="quad"></div>
        <p class="fn-note">Percentiles vs NHL players at the same position. Right = his team creates more expected goals with him on the ice; up = it allows fewer. Dot size = ice time per game.</p></div>
    ''' + h[b:]
a = h.index('<th data-field="gaa">GAA</th><th data-field="svp">SV%</th><th data-field="hd_svp">'); b = h.index('style="min-height:200px"></div>', a) + len('style="min-height:200px"></div>')
h = h[:a] + '''<th>GAA</th><th>SV%</th><th>GSAx</th><th>GSAx/60</th><th>HD GSAx</th><th>L5 SV%</th></tr></thead>
            <tbody data-draw="goalies2"></tbody></table></div>
          <h3 id="gsax-h">Goals saved above expected (GSAx)</h3>
          <div class="fn-chart" id="gsax-chart" data-draw="gsax" style="min-height:200px"></div>
          <p class="fn-note">GSAx = expected goals against (MoneyPuck shot model) minus goals allowed. Positive = he stopped more than an average goalie would. HD = high-danger shots only.</p>''' + h[b:]
a = h.index('<details id="defs">'); b = h.index('</details>', a) + len('</details>')
h = h[:a] + '''<details id="defs"><summary>What the deep stats mean</summary><ul>
    <li>Expected goals (xG) come from MoneyPuck's shot model: each shot's chance of becoming a goal from its location, type, rebound and game situation. ixG is a player's own total; on-ice xG counts every shot while he is on the ice.</li>
    <li>Percentiles compare a player with every NHL skater at his position (forwards or defence) this season; 50 is league average. Lower-is-better stats (xG against, giveaways, PK xG against) are flipped so high is always good.</li>
    <li>EV Offence / EV Defence: on-ice expected goals for / against per 60 at 5-on-5. PP: points per 60 at 5-on-4. PK: on-ice expected goals against per 60 at 4-on-5 (min. 20 minutes).</li>
    <li>Finishing: goals minus expected goals per 60. 1st assists: primary assists per 60 at 5-on-5. Penalties: penalties drawn minus taken per 60.</li>
    <li>Takeaways and giveaways are counted by NHL arena scorers, which vary from rink to rink — compare with care.</li>
    <li>Sources: NHL public API (scores, rosters, stats, game logs) and MoneyPuck.com (expected goals). Updated automatically every 20–60 minutes.</li>
  </ul></details>''' + h[b:]
rep("dash.calc('edge_pct', {", "void ({")
rep('.fn-lg { display: flex; gap: 10px; font-size: 11px; margin: -4px 0 4px; }', """.fn-lg { display: flex; gap: 10px; font-size: 11px; margin: -4px 0 4px; }
.fn-gamebox { margin-top: 16px; background: #0d1b2e; border: 1px solid var(--line); border-radius: 8px; padding: 12px 14px; }
.fn-gh { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
.fn-gh h3 { margin: 0; }
.fn [hidden] { display: none !important; }
.gl-head { display: flex; align-items: baseline; gap: 12px; flex-wrap: wrap; margin: 12px 0 10px; }
.gl-res { font-size: 26px; font-weight: 900; font-style: italic; }
.gl-res.W { color: #5fd38a; } .gl-res.L, .gl-res.OTL { color: #ff7a85; }
.gl-sub { color: var(--mu); font-size: 13px; }
.gl-tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(84px, 1fr)); gap: 8px; }
.gl-t { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 8px 6px; text-align: center; }
.gl-t small { display: block; font-size: 10px; color: var(--mu); text-transform: uppercase; letter-spacing: .04em; }
.gl-t b { display: block; font-size: 22px; font-weight: 800; font-variant-numeric: tabular-nums; margin: 2px 0; }
.gl-t i { display: block; font-style: normal; font-size: 10px; color: var(--mu); }
.gl-t.up { border-color: #1f8fe0; } .gl-t.up i { color: #7fc3f5; }
.gl-t.dn { border-color: #c0313d; } .gl-t.dn i { color: #ff9aa3; }""")
rep('data-draw="playerpick"', 'data-draw="playerpick2"')
rep('<div class="fn-pc" id="player-card" data-draw="pcard2">—</div>', """<div class="fn-pc" id="player-card" data-draw="pcard2">—</div>
          <div class="fn-pc" id="goalie-card" data-draw="gcard" hidden>—</div>
          <div class="fn-gamebox" id="game-view">
            <div class="fn-gh"><h3 id="game-h">Game view</h3><select class="dash-select" id="fn-game" aria-label="Game" data-draw="gamepick"></select></div>
            <div id="game-line" data-draw="gameline"></div>
            <p class="fn-note">Pick any of his last 10 games. Small text under each number = his season average per game; blue border = better than his average, red = worse.</p>
          </div>""")
rep("const mins = (v) => v == null ? '—' : Math.floor(v) + ':' + String(Math.round((v % 1) * 60)).padStart(2, '0');",
    "const mins = (v) => { if (v == null) return '—'; const s = Math.round(v * 60); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };")
rep("NHL EDGE puck-and-player tracking.", "expected goals (xG), ice time and on-ice impact.")
h = h.replace('<meta name="dash-one-writer">\n<meta name="dash-form" content="dashboard">\n', '')
h += '\n<script>\n' + open('page/newscript.js').read() + '\n</script>\n<script>\n' + open('page/gamescript.js').read() + '\n</script>\n<script>\n' + open('page/newsscript.js').read() + '\n</script>\n<script>\n' + open('page/gdscript.js').read() + '\n</script>\n'

data = {k: json.load(open(f'out/{k}.json'))['rows'] if os.path.exists(f'out/{k}.json') else [] for k in ['games', 'night', 'goals', 'skaters', 'goalies', 'skater_log', 'standings', 'advanced', 'trend', 'game_lines', 'news', 'gamedetail', 'league']}
def make(h, data, LANG, TITLE):
    shim = '''<script>
    window.__DATA = ''' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + ''';
    window.__GEN = ''' + json.dumps(d0['gen']) + ''';
    (function () {
      const calcs = {}, draws = {}, onData = [];
      const data = (id) => { if (calcs[id]) { const c = calcs[id]; return { status: 'ok', data: c.fn(...c.inputs.map((i) => data(i).data)) }; }
        const d = window.__DATA[id]; return d ? { status: 'ok', data: d } : { status: 'missing', data: [] }; };
      const run = (name) => { const f = draws[name]; if (!f) return; document.querySelectorAll('[data-draw="' + name + '"]').forEach((el) => { try { f(el); } catch (e) { console.error(name, e); } }); };
      window.dash = { data, calc: (id, o) => { calcs[id] = o; }, loader: () => {}, onData: (fn) => { onData.push(fn); },
        draw: (name, fn) => { if (fn) draws[name] = typeof fn === 'function' ? fn : (el) => fn.update(el, fn.mount(el)); else run(name); },
        colors: ['#2f9be6', '#d4a93c', '#e0525e', '#5fd38a'], params: () => ({}), setParams: () => {}, resetParams: () => {}, setLink: () => {}, refresh: () => {} };
      const all = () => { if (!window.FN.sel) window.FN.sel = window.__DATA.skaters.filter((r) => r.fin !== false).sort((a, b) => b.p - a.p)[0].player; onData.forEach((f) => f()); Object.keys(draws).forEach(run); document.querySelectorAll('.dash-skeleton').forEach((e) => e.classList.remove('dash-skeleton')); };
      window.addEventListener('load', all); let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(all, 150); });
    })();
    </script>'''
    doc = '''<!DOCTYPE html>
    <html lang="''' + LANG + '''"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>''' + TITLE + '''</title>
    <style>
    :root { --font-anthropic-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; --font-anthropic-serif: Georgia, serif; }
    html, body { margin: 0; background: #0b1626; }
    .dash-select { appearance: none; -webkit-appearance: none; border: 1px solid #24385a; border-radius: 6px; padding: 6px 28px 6px 10px; font: inherit; font-size: 13px;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M0 0l5 6 5-6z' fill='%238ea3bf'/%3E%3C/svg%3E"); background-repeat: no-repeat; background-position: right 10px center; }
    </style>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>
    ''' + shim + '''
    </head><body><div id="dash-root">
    ''' + h + '''
    </div></body></html>'''
    return doc

import copy

FINF = [
 ("fn: (skaters, goalies) => [{ skaters: skaters.length, goalies: goalies.length, total: skaters.length + goalies.length }]",
  "fn: (skaters, goalies) => { const s = skaters.filter((r) => r.fin !== false); return [{ skaters: s.length, goalies: goalies.length, total: s.length + goalies.length }]; }"),
 ("const ld = s.data.slice().sort((a, b) => b.p - a.p)[0];", "const ld = s.data.filter((r) => r.fin !== false).sort((a, b) => b.p - a.p)[0];"),
 ("s.data.slice().sort((a, b) => b[field] - a[field] || b.p - a.p)[0]", "s.data.filter((r) => r.fin !== false).sort((a, b) => b[field] - a[field] || b.p - a.p)[0]"),
 ("const rows = d.data.slice().sort((a, b) => (b[k] ?? -1) - (a[k] ?? -1) || b.p - a.p);", "const rows = d.data.filter((r) => r.fin !== false).sort((a, b) => (b[k] ?? -1) - (a[k] ?? -1) || b.p - a.p);"),
 ("add('Pos', r.pos); add('Age', String(r.age));", "add('Pos', r.pos); add('Age', String(r.age)); if (r.fin === false) add('Country', r.country || '');"),
 ("const k = H.asort; const rows = d.data.slice().sort(", "const k = H.asort; const rows = d.data.filter((r) => r.fin !== false).sort("),
 ("const rows = d.data.filter((r) => r.eligible && r.evo_p != null && r.evd_p != null);", "const rows = d.data.filter((r) => r.fin !== false && r.eligible && r.evo_p != null && r.evd_p != null);"),
 ("const sk = dash.data('skaters').data.slice().sort((a, b) => b.p - a.p)", "const all = dash.data('skaters').data.slice().sort((a, b) => b.p - a.p), sk = all.filter((r) => r.fin !== false), ex = all.filter((r) => r.fin === false)"),
 ("sel.replaceChildren(og1, og2); sel.value = Q.sel || '';", "const og3 = document.createElement('optgroup'); og3.label = 'NHL top scorers'; og3.append(...ex.map((r) => new Option(r.player + ' — ' + r.team + ' · ' + r.p + ' P · ' + (r.country || ''), r.player)));\n  sel.replaceChildren(og1, og2, ...(ex.length ? [og3] : [])); sel.value = Q.sel || '';"),
]
for a, b2 in FINF:
    assert a in h, a[:50]
    h = h.replace(a, b2)
h = h.replace("const all = () => { if (!window.FN.sel)", "const all = () => { if (!window.FN.sel)")
h = h.replace('    </section>\n\n    <div class="fn-grid2">', '    </section>\n' + '\n    <section class="fn-panel" id="leaders">\n      <div class="fn-ph"><h2>NHL leaders – top 5</h2><span class="fn-note" style="margin:0">All nationalities · Finns highlighted</span></div>\n      <div class="fn-pb ld-grid" data-draw="leaders" id="leader-list"></div>\n    </section>\n' + '\n    <div class="fn-grid2">', 1)
h = h.replace('</style>', '.ld-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 12px; }\n.ld-card { background: #0d1b2e; border: 1px solid var(--line); border-radius: 8px; padding: 10px 12px; }\n.ld-h { margin: 0 0 6px !important; color: var(--tx) !important; }\n.ld-row { display: grid; grid-template-columns: 22px 22px minmax(0, 1fr) auto; gap: 4px 6px; align-items: baseline; padding: 4px 0; border-bottom: 1px solid rgba(36,56,90,.6); font-size: 13px; }\n.ld-row:last-child { border-bottom: 0; }\n.ld-rk { color: var(--mu); font-variant-numeric: tabular-nums; }\n.ld-nm { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }\n.ld-tm { grid-column: 3; font-size: 10px; color: var(--mu); }\n.ld-v { grid-column: 4; grid-row: 1; font-variant-numeric: tabular-nums; }\n.ld-row.fin .ld-nm { color: var(--gold); font-weight: 700; }\n' + '</style>', 1)
h = h.replace('  <div class="fn-wrap">\n    <section id="kpis"', '  <div class="fn-wrap">' + '\n    <section class="fn-panel" id="today">\n      <div class="fn-ph"><h2>Today\'s games with Finns</h2><span class="fn-note" style="margin:0">Start times: US Eastern and Finland</span></div>\n      <div class="fn-pb td-grid" data-draw="todaylist" id="today-list"></div>\n    </section>\n' + '\n    <section class="fn-panel" id="news">\n      <div class="fn-ph"><h2>News, rumours &amp; injuries</h2><span class="fn-note" style="margin:0">Updated several times an hour</span></div>\n      <div class="fn-pb nw-grid">\n        <div class="nw-col nw-main"><div class="nw-tabs"><button class="on" data-tab="all">All</button><button data-tab="rumor">Rumours</button><button data-tab="move">Transactions</button><button data-tab="fi">In Finnish</button><button data-tab="gear">Player profiles</button><button data-tab="profiles">Profiles</button></div>\n          <div data-draw="newslist" id="news-list"></div></div>\n        <div class="nw-col"><h3 id="inj-h">Injuries</h3><div data-draw="injlist" id="inj-list"></div>\n          <h3 id="moves-h">Roster moves (30 days)</h3><div data-draw="movelist" id="move-list"></div></div>\n      </div>\n      <p class="fn-note fn-pb">Headlines link to the original article. Rumours are flagged from headline wording, so treat them as rumours. Injury reports: ESPN. News: Google News.</p>\n    </section>\n' + '    <section id="kpis"', 1)
h = h.replace('</style>', '.td-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 12px; }\n.td-card { background: #0d1b2e; border: 1px solid var(--line); border-radius: 8px; padding: 10px 12px; }\n.td-when { font-size: 12px; font-weight: 700; color: var(--gold); text-transform: uppercase; letter-spacing: .04em; margin-bottom: 6px; }\n.td-row { display: flex; justify-content: space-between; font-size: 16px; margin-top: 4px; }\n.td-score { font-weight: 800; font-variant-numeric: tabular-nums; }\n.td-fin { font-size: 12px; color: var(--tx); opacity: .85; margin: 1px 0 4px; }\n' + '.nw-grid { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); gap: 20px; }\n@media (max-width: 800px) { .nw-grid { grid-template-columns: 1fr; } }\n.nw-tabs { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 10px; }\n.nw-tabs button { background: #0d1b2e; color: var(--mu); border: 1px solid var(--line); border-radius: 999px; padding: 6px 12px; font: inherit; font-size: 12px; cursor: pointer; min-height: 32px; }\n.nw-tabs button.on { background: var(--blue); color: #fff; border-color: var(--blue); }\n.nw-item { display: block; text-decoration: none; color: var(--tx); padding: 10px 0; border-bottom: 1px solid var(--line); }\n.nw-item:hover .nw-title { color: #7fc3f5; }\n.nw-title { font-size: 14px; font-weight: 600; line-height: 1.35; margin: 3px 0; }\n.nw-who { font-size: 11px; color: var(--gold); }\n.nw-top { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }\n.nw-meta { font-size: 11px; color: var(--mu); }\n.nw-team { font-size: 11px; color: var(--mu); }\n.nw-chip { font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; padding: 2px 7px; border-radius: 3px; color: #fff; }\n.nw-chip.rm { background: #8a4fd0; } .nw-chip.tr { background: #1d6fb0; } .nw-chip.ir { background: #a8323c; } .nw-chip.dtd { background: #b7791f; } .nw-chip.mv { background: #4a5f80; }\n.nw-inj { padding: 8px 0; border-bottom: 1px solid var(--line); }\n.nw-txt { font-size: 12px; color: var(--tx); margin-top: 3px; opacity: .9; }\n' + '</style>', 1)
h = h.replace('<span class="fn-brand">SUOMI NHL</span>', '<span class="fn-brand">SUOMI NHL</span> <a href="__LH__" style="color:#8ea3bf;margin-left:10px">__LT__</a>')
h = h.replace('.fn details li { margin: 4px 0; }', '.fn details li { margin: 4px 0; }\n.fn a { color: #7fc3f5; }')
TK = "const c = document.createElement('div'); c.className = 'fn-tk'; c.id = 'game-' + r.away + '-' + r.home; const w = 'game=' + r.game;"
assert TK in h
h = h.replace(TK, TK + " if (r.gid) { c.classList.add('click'); c.tabIndex = 0; c.setAttribute('role', 'button'); c.title = 'Goals & stats'; c.onclick = () => window.openGame(r.gid); c.onkeydown = (e) => { if (e.key === 'Enter') window.openGame(r.gid); }; }", 1)
NAV = '<span>Night of <span data-draw="nightdate" class="dash-skeleton">—</span></span>'
assert NAV in h
h = h.replace(NAV, NAV[:-7] + ' <span class="fn-upd" data-draw="updated"></span></span>', 1)
END = '    </section>\n  </div>\n\n  <details id="defs">'
assert END in h, 'end'
h = h.replace(END, open('page/standings.html').read() + '  </div>\n\n  <details id="defs">', 1)
h = h.replace('</style>', open('page/extra.css').read() + '</style>', 1)
os.makedirs('site/en', exist_ok=True)
doc_en = make(h, copy.deepcopy(data), 'en', f'Suomi NHL Daily — Finnish players in the NHL ({_n.strftime("%b %-d, %Y")})')
h_fi, miss = fi.page(h)
doc_fi = make(h_fi, fi.data(copy.deepcopy(data)), 'fi', f'Suomalaiset NHL:ssä – päiväraportti {_n.day}.{_n.month}.{_n.year}')
open('site/en/index.html', 'w').write(doc_en.replace('__LH__', '../').replace('__LT__', 'Suomeksi'))
open('site/index.html', 'w').write(doc_fi.replace('__LH__', 'en/').replace('__LT__', 'In English'))
print('site built', len(doc_fi), len(doc_en), 'untranslated:', len(miss))
