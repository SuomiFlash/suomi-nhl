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
  ["Flash", "Polaris (previously Quad II)", "Own skates", 3, "", "own"],
  ["Elias Pettersson (VAN)", "ProSharp Quad Zero (list: Quad Zero–Detroit 1)", "ProSharp video, reported by NS News; ProSharp list", 3, "https://www.nsnews.com/sports/pass-it-to-bulis/a-change-in-skate-profile-could-make-elias-pettersson-even-harder-to-handle-next-season-1.23911267", "single"],
  ["Connor Bedard", "Ellipse", "ProSharp Bauer Instagram; K&K: nothing official from the player", 2, "https://www.instagram.com/prosharpbauer/", "single"],
  ["Quinn Hughes", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "Vancouver Canucks"],
  ["Adam Gaudette", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "Vancouver Canucks"],
  ["Mitch Marner", "Zuperior Small", "ProSharp team list (c. 2017–2020)", 2, "", "Toronto Maple Leafs"],
  ["John Tavares", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "Toronto Maple Leafs"],
  ["Auston Matthews", "9' / 10' (combi)", "ProSharp team list (c. 2017–2020)", 2, "", "Toronto Maple Leafs"],
  ["Patrice Bergeron", "Zuperior M", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["Brandon Carlo", "Quad I", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["Zdeno Chara", "Quad II", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["Matt Grzelcyk", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["Torey Krug", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["Brad Marchand", "Zuperior Small", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["Charlie McAvoy", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["John Moore", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["Joakim Nordström", "Zuperior Small", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["Danton Heinen", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["Jake DeBrusk", "Zuperior M", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["David Pastrňák", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "Boston Bruins"],
  ["Thomas Greiss (G)", "Goalie Sam", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Nick Leddy", "Quad I", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Thomas Hickey", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Ryan Pulock", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Jordan Eberle", "9' – 10'", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Tanner Fritz", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Josh Bailey", "Custom (own)", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Mathew Barzal", "Zuperior S", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Tom Kühnhackl", "Quad I", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Cal Clutterbuck", "Flare", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Andrew Ladd", "10' – 11'", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Matt Martin", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Anthony Beauvillier", "Custom", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Luca Sbisa", "Grind and go (no profile)", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Scott Mayfield", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Devon Toews", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Anders Lee", "Zuperior S", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Michael Dal Colle", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Brock Nelson", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Ross Johnston", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Robin Lehner (G)", "Grind and go (no profile)", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Dennis Seidenberg", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["🇫🇮 Leo Komarov", "Finland blades", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["🇫🇮 Valtteri Filppula", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Casey Cizikas", "Zuperior S", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["Johnny Boychuk", "Quad Zero", "ProSharp team list (c. 2017–2020)", 2, "", "New York Islanders"],
  ["All players (list dated 7/13)", "Old ProSharp Zuperior, Zuperior M, Quad I, Detroit 1", "ProSharp team list (c. 2017–2020)", 2, "", "Columbus Blue Jackets"],
  ["Sidney Crosby", "Cag flat spot 30-60", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Evgeni Malkin", "Cag flat spot 40-80", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Cale Makar", "Cag flat spot 15-30", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Nathan MacKinnon", "Cag flat spot 35-65", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Quinn Hughes", "Cag flat spot 35-55", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Alex Pietrangelo", "Cag flat spot 35-65", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Pascal Dupuis", "Cag flat spot 35-65", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Phil Kessel", "Cag flat spot 30-55", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Ron Francis", "Cag flat spot 35-65", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Matt Cullen", "Cag flat spot 30-55", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["🇫🇮 Sami Kapanen", "Cag flat spot 40-80", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Jordan Staal", "Cag flat spot 30-60", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Sergei Gonchar", "Cag flat spot 40-80", "K&K Skate Cag table (K&K calls it dated, a small sample)", 2, "https://www.kkskate.com/blogs/research/elite-blade-performance-skate-profiling", "cag"],
  ["Datsyuk, Zetterberg", "9' / 10'", "Stickers on game-used skates sold on eBay (ModSquad, 2014)", 2, "", "older"],
  ["Joe Pavelski", "12' / 13'", "Same eBay skate stickers (ModSquad, 2014)", 2, "", "older"],
  ["Peter Forsberg", "13'", "Same eBay skate stickers (ModSquad, 2014)", 2, "", "older"],
  ["Jordan Staal", "Custom Ultrasonic steel, pivot moved ~23 mm", "Reddit user (\"IIRC\")", 1, "", "older"],
  ["Carl Hagelin", "Zuperior M", "Sports2k forum", 1, "", "older"],
  ["Connor McDavid", "Unknown: 10', triple radius and others claimed", "Reddit, retailer blog — all disputed, nothing published", 0, "", "older"],
];
// ----- profile cards: blade curve drawn from the radii (toe left → heel right), rating bars where a published rating exists
// rating sources: E = Elite Blade ranking chart (via IW Hockey); H = dealer rating, Hejduk Sport (ProSharp profiles, 5-dot scale × 2)
const PCARDS = [
  { n: 'Stock (single 10\')', m: 'Factory blade', r: [10], rt: [4, 5, 4, 4], src: 'E', en: 'One radius from toe to heel. The baseline: no gains in agility, speed or stability.', fi: 'Yksi säde kärjestä kantaan. Lähtötaso: ei parannusta ketteryyteen, nopeuteen eikä vakauteen.' },
  { n: 'Combi 9–10', m: 'ProSharp', r: [9, 10], en: 'Two radii: a little quicker front, steadier back. Easy first step from factory blades.', fi: 'Kaksi sädettä: hieman nopeampi kärki, vakaampi kanta. Helppo ensiaskel tehdasteristä.' },
  { n: 'Detroit 2', m: 'ProSharp', r: [13, 26], en: 'Long, flat back for big stability. Common for goalies and heavy defencemen.', fi: 'Pitkä, loiva takaosa antaa paljon vakautta. Yleinen maalivahdeilla ja raskailla puolustajilla.' },
  { n: 'Double.1', m: 'Elite', r: [7, 13], rt: [6, 7, 6, 7], src: 'E', en: 'Strong glide with a slight forward pitch. Versatile.', fi: 'Hyvä liuku ja kevyt eteenpäin kallistus. Monipuolinen.' },
  { n: 'Double.2', m: 'Elite', r: [8, 12], rt: [5, 6, 6, 6], src: 'E', en: 'Like Double.1 with less forward pitch.', fi: 'Kuten Double.1, mutta vähemmän kallistusta eteen.' },
  { n: 'Zuperior M', m: 'ProSharp (triple)', r: [6, 13, 26], rt: [10, 8, 6, 6], src: 'H', en: 'Agility profile: on the toes, explosive starts, tight turns and corners. S/M/L sizes for lighter to heavier skaters.', fi: 'Ketteryysprofiili: painopiste varpailla, räjähtävät lähdöt, tiukat käännökset. S/M/L kevyestä raskaaseen.' },
  { n: 'Triple.1', m: 'Elite', r: [6, 12, 16], rt: [6, 5, 8, 8], src: 'E', en: 'Agile toe, flatter heel: a balanced mix of agility, power and stability. Similar to Zuperior.', fi: 'Ketterä kärki, loivempi kanta: tasapainoinen sekoitus ketteryyttä, voimaa ja vakautta. Zuperiorin kaltainen.' },
  { n: 'Quad Zero', m: 'ProSharp (quad)', r: [6, 9, 11, 13], en: 'The quickest quad, with shorter radii.', fi: 'Nopein quad, lyhyemmät säteet.' },
  { n: 'Quad I', m: 'ProSharp (quad)', r: [6, 9, 12, 15], rt: [8, 6, 8, 8], src: 'H', en: 'Power profile: four zones for acceleration, transition, speed and stability; long powerful strides.', fi: 'Voimaprofiili: neljä vyöhykettä (kiihdytys, siirtymä, nopeus, vakaus); pitkä voimakas potku.' },
  { n: 'Quad II', m: 'ProSharp (quad)', r: [7, 10, 13, 16], en: 'Like Quad I with more stability and top speed, for bigger skaters.', fi: 'Kuten Quad I, mutta vakaampi ja nopeampi; isommille pelaajille.' },
  { n: 'Quad.1', m: 'Elite', r: [6, 9, 11, 13], rt: [5, 5, 7, 8], src: 'E', en: 'Lightest-feeling Elite quad; good balance of speed and stability.', fi: 'Eliten kevyin quad; hyvä tasapaino nopeuden ja vakauden välillä.' },
  { n: 'Quad.2', m: 'Elite', r: [7, 10, 13, 16], rt: [4, 3, 9, 10], src: 'E', en: 'Built for stability and control; top speed, least agile.', fi: 'Tehty vakauteen ja hallintaan; huippunopeus, vähiten ketterä.' },
  { n: 'Polaris', m: 'Elite (quad)', r: null, shape: 'quad', rt: [5, 7, 9, 9], src: 'E', en: 'Newest Elite quad: top speed and stability without losing agility. For north–south power skaters. Radii not published.', fi: 'Eliten uusin quad: huippunopeus ja vakaus ketteryydestä tinkimättä. Suoraviivaisille voimaluistelijoille. Säteitä ei ole julkaistu.' },
  { n: 'Ellipse', m: 'ProSharp', r: null, shape: 'ellipse', rt: [6, 8, 8, 8], src: 'H', en: 'Dynamic profile: one smooth elliptical curve instead of circles, seamless from toe to heel.', fi: 'Dynaaminen profiili: ympyröiden sijaan yksi tasainen ellipsikaari, saumaton siirtymä kärjestä kantaan.' },
  { n: 'SCS.1', m: 'Elite (center glide)', r: null, shape: 'flat', rt: [8, 10, 8, 6], src: 'E', en: 'Flat midfoot with strongly rockered toe and heel: the most agile and explosive.', fi: 'Suora keskiosa, vahvasti pyöristetty kärki ja kanta: ketterin ja räjähtävin.' },
  { n: 'SCS.2', m: 'Elite (center glide)', r: null, shape: 'flat2', rt: [7, 8, 8, 8], src: 'E', en: 'Same flat midfoot as SCS.1, less rocker: more stable.', fi: 'Sama suora keskiosa kuin SCS.1, vähemmän pyöristystä: vakaampi.' },
];
NW.pcLang = 'fi';   // default: Finnish on both pages
const T = (k, en) => (NW.pcLang === 'fi' ? tr(k, en) : en);   // the Profiles tab has its own FI / EN switch
const radColor = (R) => { const t = Math.max(0, Math.min(1, (Math.log(R) - Math.log(5)) / (Math.log(26) - Math.log(5)))); return 'hsl(' + Math.round(355 + t * (220 - 355 + 360)) % 360 + ' 72% ' + (55 - t * 8) + '%)'; };
function bladeSVG(c) {
  const W = 300, H = 90, L = 0.95, N = 120, SC = 1500, top = 14, base = 44;  // blade ~290 mm; curve rise exaggerated
  const xs = [...Array(N + 1)].map((_, i) => -L / 2 + (L * i) / N);
  let curv, seg;
  if (c.r) { const n = c.r.length; seg = (x) => Math.min(n - 1, Math.floor(((x + L / 2) / L) * n)); curv = (x) => 1 / c.r[seg(x)]; }
  else if (c.shape === 'ellipse') curv = (x) => 1 / (7 + 7 * ((x + L / 2) / L));
  else if (c.shape === 'quad') { const rr = [6, 10, 12, 15]; seg = (x) => Math.min(3, Math.floor(((x + L / 2) / L) * 4)); curv = (x) => 1 / rr[seg(x)]; }
  else { const roc = c.shape === 'flat' ? 6 : 9; curv = (x) => (Math.abs(x) < L * 0.17 ? 0 : 1 / roc); }
  // integrate from the contact point (x = 0) outward: slope' = curvature
  const y = new Array(N + 1).fill(0), mid = N / 2, dx = L / N;
  for (const dir of [1, -1]) { let slope = 0, h = 0; for (let i = mid; i !== (dir > 0 ? N : 0); i += dir) { const xm = xs[i] + (dir * dx) / 2; slope += curv(xm) * dx; h += slope * dx; y[i + dir] = h; } }
  const px = (i) => W - 10 - ((W - 20) * i) / N, py = (i) => base - Math.min(28, y[i] * SC);
  const ns = 'http://www.w3.org/2000/svg', svg = document.createElementNS(ns, 'svg'); svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H); svg.setAttribute('class', 'pc-svg');
  const el = (t, a) => { const e = document.createElementNS(ns, t); for (const k in a) e.setAttribute(k, a[k]); svg.append(e); return e; };
  let d = 'M' + px(0) + ',' + top + ' L' + px(N) + ',' + top; for (let i = N; i >= 0; i--) d += ' L' + px(i).toFixed(1) + ',' + py(i).toFixed(1); d += ' Z';
  el('path', { d, fill: '#7d8ea6', opacity: '.55' });
  el('rect', { x: px(0) + 14, y: 4, width: 22, height: 12, rx: 3, fill: '#7d8ea6', opacity: '.55' }); el('rect', { x: px(N) - 36, y: 4, width: 22, height: 12, rx: 3, fill: '#7d8ea6', opacity: '.55' });
  // coloured zones along the bottom
  const rAt = (i) => (c.r ? c.r[seg(xs[i])] : c.shape === 'quad' ? [6, 10, 12, 15][seg(xs[i])] : c.shape === 'ellipse' ? 7 + 7 * (i / N) : (Math.abs(xs[i]) < L * 0.17 ? 26 : (c.shape === 'flat' ? 6 : 9)));
  for (let i = 0; i < N; i++) el('line', { x1: px(i), y1: py(i) + 2, x2: px(i + 1), y2: py(i + 1) + 2, stroke: radColor(rAt(i)), 'stroke-width': 5, 'stroke-linecap': 'butt' });
  el('line', { x1: 6, y1: base + 4.5, x2: W - 6, y2: base + 4.5, stroke: '#3b4d68', 'stroke-dasharray': '3 3' });
  const LY = base + 20;
  const lab = (x, t, y) => { const e = el('text', { x, y: y || LY, 'text-anchor': 'middle', 'font-size': 11, fill: '#e8eef6', 'font-weight': 700 }); e.textContent = t; };
  if (c.r) c.r.forEach((R, k) => { const cx = W - 10 - ((W - 20) * (k + 0.5)) / c.r.length; lab(cx, (k + 1) + ' · ' + R + "'"); });
  else if (c.shape === 'flat' || c.shape === 'flat2') { lab(W * 0.83, T('rock', 'rocker')); lab(W / 2, T('flat', 'flat')); lab(W * 0.17, T('rock', 'rocker')); }
  else lab(W / 2, c.shape === 'ellipse' ? T('ellc', 'ellipse curve') : T('npub', 'radii not published'));
  // arrow: heel side = stability & speed, toe side = agility & acceleration
  const AY = H - 8;
  el('path', { d: `M8,${AY - 4} L16,${AY - 10} L16,${AY - 7} L${W - 16},${AY - 7} L${W - 16},${AY - 10} L${W - 8},${AY - 4} L${W - 16},${AY + 2} L${W - 16},${AY - 1} L16,${AY - 1} L16,${AY + 2} Z`, fill: '#f0a63a', opacity: '.9' });
  const a1 = el('text', { x: 22, y: AY - 1.5, 'font-size': 8, fill: '#1b140d', 'font-weight': 800 }); a1.textContent = T('arrL', 'STABILITY · SPEED');
  const a2 = el('text', { x: W - 22, y: AY - 1.5, 'font-size': 8, fill: '#1b140d', 'font-weight': 800, 'text-anchor': 'end' }); a2.textContent = T('arrR', 'AGILITY · ACCELERATION');
  const t1 = el('text', { x: 10, y: top - 4, 'font-size': 9, fill: '#8ea3bf' }); t1.textContent = T('heel', 'heel');
  const t2 = el('text', { x: W - 10, y: top - 4, 'font-size': 9, fill: '#8ea3bf', 'text-anchor': 'end' }); t2.textContent = T('toe', 'toe');
  return svg;
}
function specTable() {
  const fi = NW.pcLang === 'fi';
  const wrap = mk('div', 'pf');
  const sw = mk('div', 'pc-lang');
  for (const [k, l] of [['fi', 'Suomeksi'], ['en', 'In English']]) { const b = mk('button', 'chip' + (NW.pcLang === k ? ' on' : ''), l); b.onclick = () => { NW.pcLang = k; dash.draw('newslist'); }; sw.append(b); }
  wrap.append(sw); wrap.append(mk('h3', 'tx-h tx-h2', T('sph', 'Blade profiles — what they are')));
  wrap.append(mk('p', 'fn-note', T('spint', 'The curve of the blade seen from the side (rise at toe and heel exaggerated). Colour = radius in each zone: red = short radius (agile), blue = long radius (stable, more glide). Numbers are radii in feet.')));
  const g = mk('div', 'pc-grid');
  for (const c of PCARDS) {
    const card = mk('div', 'pc'); card.append(mk('div', 'pc-n', c.n), mk('div', 'pc-m', (fi && c.m === 'Factory blade' ? 'Tehdasterä' : c.m) + (c.r ? ' · ' + c.r.map((R) => R + "'").join('–') : '')), bladeSVG(c));
    if (c.rt) { const rs = mk('div', 'pc-rt');
      [[T('acc', 'Acceleration'), 0], [T('agi', 'Agility'), 1], [T('spd', 'Speed'), 2], [T('stb', 'Stability'), 3]].forEach(([l, k]) => {
        const row = mk('div', 'pc-row'); row.append(mk('span', 'pc-l', l)); const bx = mk('span', 'pc-bx');
        for (let i = 1; i <= 10; i++) bx.append(mk('i', i <= c.rt[k] ? 'on' : null)); row.append(bx, mk('b', null, String(c.rt[k]))); rs.append(row); });
      rs.append(mk('div', 'pc-src', c.src === 'E' ? T('srcE', 'Rating: Elite Blade chart') : T('srcH', 'Rating: dealer (Hejduk Sport)'))); card.append(rs); }
    else card.append(mk('div', 'pc-src', T('nort', 'No published rating')));
    card.append(mk('p', 'pc-d', fi ? c.fi : c.en)); g.append(card);
  }
  // size tables by skate size (ProSharp template lists)
  const SIZES = [
    ['QUAD', [['Jr / 3XS', "4'-5'-7'-10'", '1–2'], ['Jr / XXS', "5'-7'-9'-11'", '3–4'], ['XS', "6'-8'-11'-12'", '5–6'], ['Zero', "6'-9'-11'-13'", '7–8'], ['0.5', "8'-10'-12'-14'", '9–10'], ['I', "6'-9'-12'-15'", '9–10'], ['II', "7'-10'-13'-16'", '11–12']]],
    ['ZUPERIOR', [['Jr / 3XS', "5'-9'-13'", '1–2'], ['Jr / XXS', "5'-10'-13'", '3–4'], ['XS', "5'-11'-13'", '5–6'], ['S', "6'-12'-26'", '7–8'], ['M', "6'-13'-26'", '9–10'], ['L', "6'-14'-26'", '11–12'], ['V', "6'-17'-26'", T('gk', 'goalie')]]],
    ['ELLIPSE', [['Jr / 3XS', T('ell', 'ellipse'), '1–2'], ['Jr / XXS', T('ell', 'ellipse'), '3–4'], ['XS', T('ell', 'ellipse'), '5–6'], ['Zero', T('ell', 'ellipse'), '7–8'], ['I', T('ell', 'ellipse'), '9–10'], ['II', T('ell', 'ellipse'), '11–12']]],
  ];
  const sz = mk('div', 'pc-sizes');
  for (const [fam, rows] of SIZES) { const b = mk('div', 'pc-sz'); b.append(mk('div', 'pc-szh', fam + ' ' + T('szh', 'radius profile'))); const t = mk('table');
    const h = mk('tr'); [T('szn', 'Size'), T('szr', 'Radii (toe → heel)'), T('szs', 'Skate size')].forEach((x) => h.append(mk('th', null, x))); t.append(h);
    for (const [n, r, k] of rows) { const tr_ = mk('tr'); tr_.append(mk('td', null, fam.charAt(0) + fam.slice(1).toLowerCase() + ' ' + n), mk('td', 'sp-r', r), mk('td', null, k)); t.append(tr_); }
    b.append(t); sz.append(b); }
  wrap.append(g, mk('h3', 'tx-h tx-h2', T('szt', 'Template sizes by skate size')), sz, mk('p', 'fn-note', T('spsrc', 'Radii: ProSharp template lists and Elite Blade / IW profile guide. Zones are drawn equal length; real templates also depend on holder size. Ratings from different sources are not directly comparable.')));
  return wrap;
}
function profileTable() {
  const wrap = mk('div', 'pf'); wrap.append(mk('h3', 'tx-h', tr('pfh', 'Player blade profiles — what is known')));
  const tw = mk('div', 'fn-tablewrap'); const t = mk('table', 'pf-tab'); const h = mk('tr');
  [tr('pfp', 'Player'), tr('pfr', 'Claimed profile'), tr('pfs', 'Source'), tr('pfq', 'Reliability')].forEach((x) => h.append(mk('th', null, x)));
  t.append(h);
  const REL = [[tr('rel0', 'Unknown'), 'r0'], [tr('rel1', 'Weak'), 'r1'], [tr('rel2', 'Medium'), 'r2'], [tr('rel3', 'Strong'), 'r3']];
  const GN = { own: tr('gown', 'Own'), single: tr('gsingle', 'Single sources'), older: tr('golder', 'Older and other claims'), cag: tr('gcag', 'Cag flat-spot profiles (K&K Skate)') };
  let lastG = null;
  for (const [p, prof, src, rel, url, g] of PROFILES) {
    if (g !== lastG) { const gr = mk('tr', 'pf-g'); const td = mk('td', null, GN[g] || g + ' — ' + tr('gpl', 'ProSharp list')); td.colSpan = 4; gr.append(td); t.append(gr); lastG = g; }
    const r = mk('tr');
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
  if (NW.newsTab === 'profiles') { el.replaceChildren(specTable()); return; }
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
