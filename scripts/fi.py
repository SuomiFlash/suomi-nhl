# Finnish translation layer for the standalone build: page strings + data values.
import re
from datetime import date

POS = {"C": "KH", "L": "VL", "R": "OL", "D": "P", "G": "MV"}
RES = {"W": "V", "L": "T", "OTL": "JA"}
DEC = {"W": "V", "L": "T", "O": "JA", "ND": "–", "": "–"}
END = {"Final": "Päättynyt", "Final/OT": "Päättynyt (JA)", "Final/SO": "Päättynyt (VL)"}
STR = {"EV": "TV", "PP": "YV", "SH": "AV"}
SHOT = {"wrist": "ranne", "snap": "vetolaukaus", "slap": "lämäri", "backhand": "rysty", "tip-in": "ohjaus", "deflected": "ohjautunut", "wrap-around": "kierto", "bat": "lyönti", "poke": "töpäys", "between-legs": "jalkojen välistä", "cradle": "lacrosse"}
def streak(s): return re.sub(r"^(OT|W|L)", lambda m: {"W": "V", "L": "T", "OT": "JA"}[m.group(1)], s or "")
def fdate(iso, opp, home): d = date.fromisoformat(iso); return f"{d.day}.{d.month}. " + ("vs " if home else "@ ") + opp

def data(D):
    for k in ("skaters", "goalies", "advanced", "night"):
        for r in D[k]:
            if "pos" in r: r["pos"] = POS.get(r["pos"], r["pos"])
    for r in D["night"]:
        r["result"] = RES.get(r["result"], r["result"])
        r["line"] = (r["line"].replace(" saves on ", " torjuntaa, laukauksia ").replace(" shots", "") if r["pos"] == "MV"
                     else r["line"].replace("G ", "M ").replace("A,", "S,").replace(" SOG", " laukausta"))
    for r in D["games"]:
        r["ending"] = END.get(r["ending"], r["ending"])
    for r in D["goals"]:
        r["strength"] = STR.get(r["strength"], r["strength"]); r["shot"] = SHOT.get(r["shot"], r["shot"])
        r["period"] = {"OT": "JA", "SO": "VL"}.get(r["period"], r["period"].replace("P", "") + ". erä")
        if r["assists"] == "Unassisted": r["assists"] = "Ei syöttäjää"
    for r in D["standings"]: r["streak"] = streak(r["streak"])
    for r in D["skater_log"]: pass
    for r in D["game_lines"]:
        r["game"] = fdate(r["date"], r["opp"], r["home_away"] == "H")
        r["result"] = RES.get(r["result"], r["result"])
        r["score"] = r["score"].replace(" OT", " JA").replace(" SO", " VL")
        if r.get("decision") is not None: r["decision"] = DEC.get(r["decision"], r["decision"])
    ST = {"Injured Reserve": "loukkaantunut", "Long-Term Injured Reserve": "pitkäaikaisesti loukkaantunut", "Day-To-Day": "epävarma", "Out": "sivussa", "Suspension": "pelikielto"}
    for r in D.get("news", []):
        if r.get("kind") == "today":
            for k in ("finns_away", "finns_home"):
                for a, b in ST.items(): r[k] = (r[k] or "").replace("(" + a + ")", "(" + b + ")")
    return D

PAIRS = [
 # head / hero
 ('<html lang="en">', '<html lang="fi">'),
 ('Suomi NHL Daily — Finnish players report (Nov 30, 2026)', 'Suomi NHL – suomalaispelaajien päiväraportti (30.11.2026)'),
 ('>Finnish Hockey Stats<', '>Suomalaiset NHL:ssä<'),
 ("Every Finn in the NHL — last night's games, season form and expected goals (xG), ice time and on-ice impact.", 'Jokainen NHL:n suomalainen – yön ottelut, kauden vire, odotetut maalit (xG), peliaika ja vaikutus kentällä.'),
 ("Every Finn in the NHL — last night's games, season form, expected goals (xG), ice time and on-ice impact.", 'Jokainen NHL:n suomalainen – yön ottelut, kauden vire, odotetut maalit (xG), peliaika ja vaikutus kentällä.'),
 ('<span>Night of <span', '<span>Pelipäivä <span'),
 # KPI tiles
 ('Finns in action last night', 'Suomalaisia kaukalossa yöllä'),
 ('> Finns on NHL rosters<', '> suomalaista NHL-kokoonpanoissa<'),
 ('<div class="who">of <span', '<div class="who"><span'),
 ('Finnish points last night', 'Suomalaisten pisteet yöllä'),
 ('> goals by Finns<', '> suomalaisten maalia<'),
 ('Season points leader', 'Kauden pistepörssin kärki'),
 ('Hottest — points, last 5 games', 'Kuumin – pisteet 5 viime ottelussa'),
 # panels
 ('<h2>Player Cards</h2>', '<h2>Pelaajakortit</h2>'),
 ('aria-label="Player"', 'aria-label="Pelaaja"'),
 ('>Game view<', '>Ottelu<'),
 ('aria-label="Game"', 'aria-label="Ottelu"'),
 ('Pick any of his last 10 games. Small text under each number = his season average per game; blue border = better than his average, red = worse.', 'Valitse mikä tahansa hänen 10 viimeisestä ottelustaan. Pieni luku = kauden keskiarvo per ottelu; sininen reuna = keskiarvoa parempi, punainen = heikompi.'),
 ('>Overall percentile rank<', '>Kokonaisprosenttipiste<'),
 ('>Offence vs defence vs finishing<', '>Hyökkäys, puolustus ja viimeistely<'),
 ('● Offence', '● Hyökkäys'), ('● Defence', '● Puolustus'), ('● Finishing', '● Viimeistely'),
 ('Percentile vs NHL players at his position each season (min. 400 minutes in past seasons, 150 this season). Offence = on-ice expected goals for per 60 at 5-on-5; defence = on-ice expected goals against per 60 (lower is better); finishing = goals minus expected goals per 60.', 'Prosenttipiste suhteessa saman pelipaikan NHL-pelaajiin kunakin kautena (väh. 400 min aiemmilla kausilla, 150 tällä kaudella). Hyökkäys = joukkueen odotetut maalit / 60 min tasakentällä hänen ollessaan kentällä; puolustus = odotetut päästetyt / 60 (pienempi parempi); viimeistely = maalit miinus odotetut maalit / 60.'),
 ('>Last 10 games<', '>10 viimeistä ottelua<'),
 ('></i>Goals</span><span><i class="fn-sw" style="background:#d4a93c"></i>Assists</span>', '></i>Maalit</span><span><i class="fn-sw" style="background:#d4a93c"></i>Syötöt</span>'),
 ('<h2>Standings — teams with Finns</h2>', '<h2>Sarjataulukko – suomalaisten joukkueet</h2>'),
 ('<th data-field="team">Team</th><th data-field="pts">PTS</th><th data-field="gp">GP</th><th data-field="pts_pct">PTS%</th><th data-field="l10" class="l">L10</th><th data-field="streak" class="l">Strk</th><th data-field="finns" class="l">Finns</th>',
  '<th>Joukkue</th><th>P</th><th>O</th><th>P%</th><th class="l">10 viim.</th><th class="l">Putki</th><th class="l">Suomalaiset</th>'),
 ('Grouped by division, ranked within it. PTS% shaded from red (weak) to blue (strong).', 'Divisioonittain, sijoitus divisioonassa. Pisteprosentti värillä punaisesta (heikko) siniseen (vahva).'),
 ('<h2>Last night — Finnish performers</h2>', '<h2>Yön ottelut – suomalaisten suoritukset</h2>'),
 ('<th data-field="player">Player</th><th data-field="team" class="l">Team</th><th data-field="opp" class="l">Opp</th><th data-field="result" class="l">Res</th><th data-field="line" class="l">Line</th><th data-field="toi">TOI</th><th data-field="pm">+/−</th><th data-field="svp">SV%</th><th data-field="star">Star</th>',
  '<th>Pelaaja</th><th class="l">Joukkue</th><th class="l">Vast.</th><th class="l">Tulos</th><th class="l">Tehot</th><th>Peliaika</th><th>+/−</th><th>Torj-%</th><th>Tähti</th>'),
 ('>Finnish goals and assists<', '>Suomalaisten maalit ja syötöt<'),
 ('<th data-field="game">Game</th><th data-field="period" class="l">Per</th><th data-field="time" class="l">Time</th><th data-field="scorer" class="l">Scorer</th><th data-field="assists" class="l">Assists</th><th data-field="strength" class="l">Str</th><th data-field="score_after">Score</th>',
  '<th>Ottelu</th><th class="l">Erä</th><th class="l">Aika</th><th class="l">Maalintekijä</th><th class="l">Syöttäjät</th><th class="l">Tilanne</th><th>Tilanne maalin jälkeen</th>'),
 ('<h2>Goaltenders</h2>', '<h2>Maalivahdit</h2>'),
 ('<th>GAA</th><th>SV%</th><th>GSAx</th><th>GSAx/60</th><th>HD GSAx</th><th>L5 SV%</th>', '<th>PMK</th><th>Torj-%</th><th>GSAx</th><th>GSAx/60</th><th>HD GSAx</th><th>5 viim. torj-%</th>'),
 ('<th data-field="player">Goalie</th><th data-field="team" class="l">Team</th><th data-field="gp">GP</th><th data-field="w">W</th><th data-field="l">L</th><th data-field="otl">OTL</th>', '<th>Maalivahti</th><th class="l">Joukkue</th><th>O</th><th>V</th><th>T</th><th>JA</th>'),
 ('>Goals saved above expected (GSAx)<', '>Torjutut maalit yli odotetun (GSAx)<'),
 ('GSAx = expected goals against (MoneyPuck shot model) minus goals allowed. Positive = he stopped more than an average goalie would. HD = high-danger shots only.', 'GSAx = odotetut päästetyt maalit (MoneyPuckin laukausmalli) miinus päästetyt maalit. Positiivinen = torjui enemmän kuin keskiverto maalivahti. HD = vain vaarallisimmat laukaukset.'),
 ('<h2>Season leaders — Finnish skaters</h2>', '<h2>Kauden tilastot – suomalaiset kenttäpelaajat</h2>'),
 ('aria-label="Sort skaters by"', 'aria-label="Järjestä"'),
 ('>Sort: Points<', '>Järjestä: pisteet<'), ('>Sort: Goals<', '>Järjestä: maalit<'), ('>Sort: Points per game<', '>Järjestä: pisteet/ottelu<'),
 ('>Sort: Points, last 5<', '>Järjestä: pisteet 5 viim.<'), ('>Sort: Ice time<', '>Järjestä: peliaika<'),
 ('<th data-field="player">Player</th><th data-field="team" class="l">Team</th><th data-field="pos" class="l">Pos</th><th data-field="gp">GP</th><th data-field="g">G</th><th data-field="a">A</th><th data-field="p">P</th><th data-field="p_per_gp">P/GP</th><th data-field="pm">+/−</th><th data-field="ppg">PPG</th><th data-field="sog">SOG</th><th data-field="sh_pct">SH%</th><th data-field="toi_min">TOI</th><th data-field="last5_p">L5 P</th><th data-field="pt_streak">Strk</th>',
  '<th>Pelaaja</th><th class="l">Joukkue</th><th class="l">Pp</th><th>O</th><th>M</th><th>S</th><th>P</th><th>P/O</th><th>+/−</th><th>YVM</th><th>L</th><th>L%</th><th>Peliaika</th><th>P 5 viim.</th><th>Putki</th>'),
 ('TOI is average ice time per game, all situations. Strk is consecutive games with a point.', 'Peliaika = keskimäärin per ottelu, kaikki pelitilanteet. Putki = peräkkäiset ottelut, joissa pisteitä.'),
 ('<h2>Advanced — expected goals, ice time, takeaways &amp; giveaways</h2>', '<h2>Edistyneet tilastot – odotetut maalit, peliaika, riistot ja menetykset</h2>'),
 ('aria-label="Sort advanced table by"', 'aria-label="Järjestä"'),
 ('>Sort: Overall percentile<', '>Järjestä: kokonaisprosenttipiste<'), ('>Sort: ixG<', '>Järjestä: ixG<'), ('>Sort: Goals above expected<', '>Järjestä: maalit yli odotetun<'),
 ('>Sort: xGF%<', '>Järjestä: xGF%<'), ('>Sort: PP ice time<', '>Järjestä: YV-peliaika<'), ('>Sort: PK ice time<', '>Järjestä: AV-peliaika<'),
 ('>Sort: Takeaways<', '>Järjestä: riistot<'), ('>Sort: Giveaways<', '>Järjestä: menetykset<'), ('>Sort: Hits<', '>Järjestä: taklaukset<'),
 ('<th>Player</th><th class="l">Team</th><th class="l">Pos</th><th>TOI</th><th>EV</th><th>PP</th><th>PK</th><th>ixG</th><th>G</th><th>G−xG</th><th>HD xG</th><th>xGF%</th><th>CF%</th><th>TK</th><th>GV</th><th>D-zone GV</th><th>Hits</th><th>Blk</th><th>Pen drawn</th><th>Pen taken</th><th>OZ start%</th><th>Overall</th>',
  '<th>Pelaaja</th><th class="l">Joukkue</th><th class="l">Pp</th><th>Peliaika</th><th>TV</th><th>YV</th><th>AV</th><th>ixG</th><th>M</th><th>M−xG</th><th>HD xG</th><th>xGF%</th><th>CF%</th><th>Riistot</th><th>Menetykset</th><th>Men. omalla p.</th><th>Taklaukset</th><th>Blokit</th><th>Hank. jäähyt</th><th>Otetut jäähyt</th><th>Hyökk. aloitus%</th><th>Kokonais</th>'),
 ('All situations unless noted. TOI per game in minutes (EV = 5-on-5, PP = 5-on-4, PK = 4-on-5). ixG = individual expected goals from his own shots; G−xG = goals above expected (finishing). xGF% and CF% = share of expected goals / shot attempts his team gets while he is on the ice at 5-on-5. Shading = NHL percentile at his position (blue good, red poor); for giveaways fewer is better. Overall = average of 8 percentiles (EV offence, EV defence, PP, PK, finishing, ixG, primary assists, penalty differential). Players under 150 minutes are not ranked.',
  'Kaikki pelitilanteet ellei toisin mainita. Peliaika per ottelu (TV = 5 vs 5, YV = 5 vs 4, AV = 4 vs 5). ixG = omien laukausten odotetut maalit; M−xG = maalit yli odotetun (viimeistely). xGF% ja CF% = joukkueen osuus odotetuista maaleista / laukausyrityksistä hänen ollessaan kentällä tasakentällä. Värit = prosenttipiste saman pelipaikan NHL-pelaajiin (sininen hyvä, punainen heikko); menetyksissä vähemmän on parempi. Kokonais = 8 prosenttipisteen keskiarvo (TV-hyökkäys, TV-puolustus, YV, AV, viimeistely, ixG, ensisyötöt, jäähyero). Alle 150 minuuttia pelanneita ei rankata.'),
 ('<h2>5-on-5 impact — offence vs defence</h2>', '<h2>Vaikutus tasakentällä – hyökkäys ja puolustus</h2>'),
 ('></i>Forwards</span><span><i class="fn-sw" style="background:#d4a93c"></i>Defense</span>', '></i>Hyökkääjät</span><span><i class="fn-sw" style="background:#d4a93c"></i>Puolustajat</span>'),
 ('Percentiles vs NHL players at the same position. Right = his team creates more expected goals with him on the ice; up = it allows fewer. Dot size = ice time per game.', 'Prosenttipisteet saman pelipaikan NHL-pelaajiin. Oikealla = joukkue luo enemmän odotettuja maaleja hänen ollessaan kentällä; ylhäällä = päästää vähemmän. Pallon koko = peliaika per ottelu.'),
 ('<summary>What the deep stats mean</summary>', '<summary>Mitä tilastot tarkoittavat</summary>'),
 ("<li>Expected goals (xG) come from MoneyPuck's shot model: each shot's chance of becoming a goal from its location, type, rebound and game situation. ixG is a player's own total; on-ice xG counts every shot while he is on the ice.</li>", '<li>Odotetut maalit (xG) tulevat MoneyPuckin laukausmallista: jokaisen laukauksen todennäköisyys päätyä maaliin sijainnin, tyypin, paluukiekon ja pelitilanteen perusteella. ixG on pelaajan omien laukausten summa; kentällä-xG laskee kaikki laukaukset hänen ollessaan kentällä.</li>'),
 ('<li>Percentiles compare a player with every NHL skater at his position (forwards or defence) this season; 50 is league average. Lower-is-better stats (xG against, giveaways, PK xG against) are flipped so high is always good.</li>', '<li>Prosenttipiste vertaa pelaajaa kaikkiin saman pelipaikan (hyökkääjät tai puolustajat) NHL-pelaajiin tällä kaudella; 50 = liigan keskitaso. Tilastot, joissa pienempi on parempi (päästetyt xG, menetykset), on käännetty niin että korkea on aina hyvä.</li>'),
 ('<li>EV Offence / EV Defence: on-ice expected goals for / against per 60 at 5-on-5. PP: points per 60 at 5-on-4. PK: on-ice expected goals against per 60 at 4-on-5 (min. 20 minutes).</li>', '<li>TV-hyökkäys / TV-puolustus: odotetut tehdyt / päästetyt maalit per 60 min tasakentällä. YV: pisteet per 60 min ylivoimalla. AV: päästetyt odotetut maalit per 60 min alivoimalla (väh. 20 min).</li>'),
 ('<li>Finishing: goals minus expected goals per 60. 1st assists: primary assists per 60 at 5-on-5. Penalties: penalties drawn minus taken per 60.</li>', '<li>Viimeistely: maalit miinus odotetut maalit per 60. Ensisyötöt: ensimmäiset syötöt per 60 tasakentällä. Jäähyt: hankitut miinus otetut jäähyt per 60.</li>'),
 ('<li>Takeaways and giveaways are counted by NHL arena scorers, which vary from rink to rink — compare with care.</li>', '<li>Riistot ja menetykset kirjaavat areenoiden tilastoijat, ja käytäntö vaihtelee hallista toiseen – vertaa varoen.</li>'),
 ('<li>Sources: NHL public API (scores, rosters, stats, game logs) and MoneyPuck.com (expected goals). Updated automatically every 20–60 minutes.</li>', '<li>Lähteet: NHL:n julkinen rajapinta (tulokset, kokoonpanot, tilastot, otteluloki) ja MoneyPuck.com (odotetut maalit). Päivittyy automaattisesti 20–60 minuutin välein.</li>'),
 ('<h2>News, rumours &amp; injuries</h2><span class="fn-note" style="margin:0">Updated several times an hour</span>', '<h2>Uutiset, huhut ja loukkaantumiset</h2><span class="fn-note" style="margin:0">Päivittyy useita kertoja tunnissa</span>'),
 ('<button class="on" data-tab="all">All</button><button data-tab="rumor">Rumours</button><button data-tab="move">Transactions</button><button data-tab="fi">In Finnish</button><button data-tab="gear">Player profiles</button><button data-tab="profiles">Profiles</button>', '<button class="on" data-tab="all">Kaikki</button><button data-tab="rumor">Huhut</button><button data-tab="move">Siirrot</button><button data-tab="fi">Suomeksi</button><button data-tab="gear">Pelaajien profiilit</button><button data-tab="profiles">Profiilit</button>'),
 ('>Injuries</h3>', '>Loukkaantumiset</h3>'), ('>Roster moves (30 days)</h3>', '>Kokoonpanomuutokset (30 pv)</h3>'),
 ('Headlines link to the original article. Rumours are flagged from headline wording, so treat them as rumours. Injury reports: ESPN. News: Google News.', 'Otsikot vievät alkuperäiseen juttuun. Huhut tunnistetaan otsikon sanamuodosta – suhtaudu niihin huhuina. Loukkaantumiset: ESPN. Uutiset: Google News.'),
 ("const NT = window.NEWS_T || {};", "const NT = {now: 'juuri nyt', h: ' t sitten', d: ' pv sitten', noinj: 'Ei suomalaisia loukkaantumislistalla.', 'Injured Reserve': 'Loukkaantumislista', 'Day-To-Day': 'Päivittäin arvioitava', 'Out': 'Sivussa', 'Long-Term Injured Reserve': 'Pitkäaikainen loukkaantumislista', 'Suspension': 'Pelikielto', 'Upper Body': 'Yläkroppa', 'Lower Body': 'Alakroppa', 'Undisclosed': 'Ei kerrottu', ret: 'Arvioitu paluu', nomoves: 'Ei muutoksia vielä – muutokset tunnistetaan päivästä toiseen, joten lista täyttyy seuraavien päivitysten myötä.', added: 'Nostettu NHL-kokoonpanoon', removed: 'Pois NHL-kokoonpanosta (AHL, waiver tai loukkaantuminen)', trade: 'Kauppa / siirto', callup: 'Nosto', down: 'Lähetetty alas', nonews: 'Ei uutisia tästä aiheesta viime päiviltä.', rumor: 'Huhu', movetag: 'Siirto', notoday: 'Tänään ei suomalaisten otteluita.', et: '(USA itä)', fit: '(Suomi)', lpts: 'Pisteet', lg: 'Maalit', la: 'Syötöt', lw: 'MV-voitot', lsv: 'Torjunta-%', lgaa: 'Päästettyjen ka', noleaders: 'Tilastoja ei saatavilla.', live: 'KÄYNNISSÄ', final: 'Päättynyt', int: 'Erätauko', so: 'VL', ot: 'JA', sheet: 'Maalit ja tilastot →', gear: 'Luistimet', tech: 'Uutuus', pfh: 'Pelaajien teräprofiilit – mitä tiedetään', pfp: 'Pelaaja', pfr: 'Väitetty profiili', pfs: 'Lähde', pfq: 'Luotettavuus', rel0: 'Ei tiedossa', rel1: 'Heikko', rel2: 'Kohtalainen', rel3: 'Vahva', pfnote: 'Joukkuelistat ovat ProSharpin päiväämättömästä kuvasta (kokoonpanojen perusteella noin 2017–2020), joten profiilit ovat voineet muuttua. Vain Pettersson on kertonut omansa kameralle. Haettu myös: uutiset, Reddit, HFBoards, ModSquad, Sports2k, SabreSpace, kauppojen blogit. X:stä ei löytynyt mitään.', gown: 'Oma', gsingle: 'Yksittäiset lähteet', golder: 'Vanhemmat ja muut väitteet', gpl: 'ProSharpin lista', gcag: 'Cag flat spot -profiilit (K&K Skate)', pfart: 'Artikkelit: luistimet, terät ja uutuudet', sph: 'Teräprofiilit – mitä ne ovat', spint: 'Terän kaari sivulta katsottuna (kärjen ja kannan nousu liioiteltu). Väri = säde kussakin vyöhykkeessä: punainen = lyhyt säde (ketterä), sininen = pitkä säde (vakaa, liukuva). Numerot ovat säteitä jalkoina.', spsrc: 'Säteet: ProSharpin mallilistat sekä Elite Bladen / IW:n profiiliopas. Vyöhykkeet on piirretty yhtä pitkiksi; todelliset mallit riippuvat myös pidikkeen koosta. Eri lähteiden arviot eivät ole suoraan vertailukelpoisia.', acc: 'Kiihdytys', agi: 'Ketteryys', spd: 'Nopeus', stb: 'Vakaus', toe: 'kärki', heel: 'kanta', rock: 'pyöristys', flat: 'suora', ellc: 'ellipsikaari', npub: 'säteitä ei julkaistu', srcE: 'Arvio: Elite Bladen taulukko', srcH: 'Arvio: jälleenmyyjä (Hejduk Sport)', nort: 'Ei julkaistua arviota', arrL: 'VAKAUS · NOPEUS', arrR: 'KETTERYYS · KIIHDYTYS', gk: 'maalivahti', ell: 'ellipsi', szh: '– säteet', szn: 'Koko', szr: 'Säteet (kärki → kanta)', szs: 'Luistimen koko', szt: 'Mallien koot luistimen koon mukaan', txh: 'NHL:n kaupat ja waiver-poiminnat – 60 päivää', txfin: 'Vain suomalaiset', claim: 'Waiver-poiminta', tradetag: 'Kauppa', notx: 'Ei kauppoja viimeisen 60 päivän aikana.', txnews: 'Siirtouutiset suomalaisista', txsrc: 'Kaupat: ESPN:n transaktiolista (kuvaukset englanniksi). Kukin kauppa näytetään kerran, toisen joukkueen näkökulmasta.', nogear: 'Ei luistin- tai teräuutisia juuri nyt: pelaajajuttuja (suomalaiset ja NHL:n pistekärki, 90 päivää) ilmestyy harvoin, ja luistin- ja teräuutuudet näytetään 60 päivän ajalta.'};"),
 ("<h2>Today's games with Finns</h2><span class=\"fn-note\" style=\"margin:0\">Start times: US Eastern and Finland</span>", '<h2>Tänään pelaavat suomalaiset</h2><span class="fn-note" style="margin:0">Alkamisajat: USA:n itärannikko ja Suomi</span>'),
 ('<h2>NHL leaders – top 5</h2><span class="fn-note" style="margin:0">All nationalities · Finns highlighted</span>', '<h2>NHL:n kärki – top 5</h2><span class="fn-note" style="margin:0">Kaikki kansallisuudet · suomalaiset korostettu</span>'),
 # JS strings
 ("add('Country', r.country", "add('Maa', r.country"),
 ("og3.label = 'NHL top scorers'", "og3.label = 'NHL:n pistekärki'"),
 ("F.span(r.g + 'G', 'skaters', 'g'", "F.span(r.g + 'M', 'skaters', 'g'"),
 ("F.span(r.a + 'A', 'skaters', 'a'", "F.span(r.a + 'S', 'skaters', 'a'"),
 ("dfmt: d3.utcFormat('%a %b %-d, %Y'), dshort: d3.utcFormat('%b %-d')", "dfmt: (d) => ['su','ma','ti','ke','to','pe','la'][d.getUTCDay()] + ' ' + d.getUTCDate() + '.' + (d.getUTCMonth() + 1) + '.' + d.getUTCFullYear(), dshort: (d) => d.getUTCDate() + '.' + (d.getUTCMonth() + 1) + '.'"),
 ("'No Finns played last night. '", "'Yöllä ei pelannut suomalaisia. '"),
 ("' led the Finns last night with '", "' oli yön paras suomalainen: '"),
 ("(t.p === 1 ? ' point' : ' points') + ' (' + t.line + ') vs ' + t.opp + '. '", "' p (' + t.line + ') vs ' + t.opp + '. '"),
 ("'No Finnish skater scored last night. '", "'Yksikään suomalainen kenttäpelaaja ei tehnyt pisteitä yöllä. '"),
 ("' leads all Finns with '", "' johtaa suomalaisten pistepörssiä: '"),
 ("' points this season.'", "' pistettä tällä kaudella.'"),
 ("' · point streak '", "' · pisteputki '"),
 ("'No NHL games last night.'", "'Yöllä ei pelattu NHL-otteluita.'"),
 ("r.result === 'W' ? 'fn-good' : 'fn-bad'", "r.result === 'V' ? 'fn-good' : 'fn-bad'"),
 ("/^W/.test(r.streak)", "/^V/.test(r.streak)"),
 ("'No Finns played last night.'", "'Yöllä ei pelannut suomalaisia.'"),
 ("'No Finnish goals or assists last night.'", "'Ei suomalaisten maaleja tai syöttöjä yöllä.'"),
 ("r.pt_streak + ' gm'", "r.pt_streak + ' ott.'"),
 ("'No games this season.'", "'Ei otteluita tällä kaudella.'"),
 ("'Not enough ice time to rank in these seasons.'", "'Liian vähän peliaikaa rankattavaksi näillä kausilla.'"),
 ("[r.season + ' · ' + name, r[f] + 'th percentile', r.gp + ' games']", "[r.season + ' · ' + name, r[f] + '. prosenttipiste', r.gp + ' ottelua']"),
 ("[['overall_p', '#e8eef6', 'Overall']]", "[['overall_p', '#e8eef6', 'Kokonais']]"),
 ("[['offence_p', K.blue, 'Offence'], ['defence_p', K.red, 'Defence'], ['finishing_p', K.gold, 'Finishing']]", "[['offence_p', K.blue, 'Hyökkäys'], ['defence_p', K.red, 'Puolustus'], ['finishing_p', K.gold, 'Viimeistely']]"),
 ("'Dominant both ways'", "'Hallitsee molempiin suuntiin'"), ("'Out-chanced'", "'Alakynnessä'"),
 ("'EV offence percentile →'", "'TV-hyökkäys, prosenttipiste →'"), ("'↑ EV defence percentile'", "'↑ TV-puolustus, prosenttipiste'"),
 ("'EV offence ' + r.evo_p + 'th · EV defence ' + r.evd_p + 'th'", "'TV-hyökkäys ' + r.evo_p + ' · TV-puolustus ' + r.evd_p"),
 ("'xGF% ' + H.f1(r.xgf) + ' · TOI ' + H.mins(r.toi_all)", "'xGF% ' + H.f1(r.xgf) + ' · peliaika ' + H.mins(r.toi_all)"),
 ("'GSAx ' + sgn(r.gsax, 2) + ' (' + r.xga + ' xGA vs ' + r.ga + ' GA)', 'High-danger GSAx ' + sgn(r.hd_gsax, 2) + ' · 5v5 GSAx ' + sgn(r.ev_gsax, 2)", "'GSAx ' + sgn(r.gsax, 2) + ' (' + r.xga + ' odotettua vs ' + r.ga + ' päästettyä)', 'Vaaralliset GSAx ' + sgn(r.hd_gsax, 2) + ' · tasakenttä GSAx ' + sgn(r.ev_gsax, 2)"),
 ("' G, ' + r.a + ' A, ' + r.sog + ' SOG', 'TOI ' + G.mins(r.toi) + ', +/− ' + r.pm", "' M, ' + r.a + ' S, ' + r.sog + ' laukausta', 'Peliaika ' + G.mins(r.toi) + ', +/− ' + r.pm"),
 # player card
 ("add('Pos', r.pos); add('Age', String(r.age));", "add('Pelipaikka', r.pos); add('Ikä', String(r.age));"),
 ("add('TOI', mm(x.toi_all)); add('EV·PP·PK',", "add('Peliaika', mm(x.toi_all)); add('TV·YV·AV',"),
 ("sp('Overall %ile', 'small')", "sp('Kokonais-%-piste', 'small')"),
 ("[['EV Offence', 'evo_p'], ['EV Defence', 'evd_p'], ['xGF%', 'xgf_p'], ['PP', 'pp_p'], ['PK', 'pk_p'], ['Finishing', 'fin_p'],\n   ['ixG / 60', 'ixg_p'], ['1st Assists', 'a1_p'], ['Penalties', 'pen_p'], ['Takeaways', 'tk_p'], ['Giveaways', 'gv_p'], ['Hits', 'hit_p']]",
  "[['TV-hyökkäys', 'evo_p'], ['TV-puolustus', 'evd_p'], ['xGF%', 'xgf_p'], ['Ylivoima', 'pp_p'], ['Alivoima', 'pk_p'], ['Viimeistely', 'fin_p'],\n   ['ixG / 60', 'ixg_p'], ['Ensisyötöt', 'a1_p'], ['Jäähyt', 'pen_p'], ['Riistot', 'tk_p'], ['Menetykset', 'gv_p'], ['Taklaukset', 'hit_p']]"),
 ("box('GP', String(r.gp)); box('G', String(r.g)); box('A', String(r.a)); box('P', String(r.p));", "box('O', String(r.gp)); box('M', String(r.g)); box('S', String(r.a)); box('P', String(r.p));"),
 ("box('ixG', H.f2(x.ixg_tot)); box('G−xG', sgn(x.gax, 2)); box('xGF%', H.f1(x.xgf)); box('CF%', H.f1(x.cf));\n    box('TK', String(x.tkn)); box('GV', String(x.gvn)); box('D-zone GV', String(x.dzgv)); box('OZ start%', H.f1(x.ozs));",
  "box('ixG', H.f2(x.ixg_tot)); box('M−xG', sgn(x.gax, 2)); box('xGF%', H.f1(x.xgf)); box('CF%', H.f1(x.cf));\n    box('Riistot', String(x.tkn)); box('Menetykset', String(x.gvn)); box('Men. omalla p.', String(x.dzgv)); box('Hyökk. aloitus%', H.f1(x.ozs));"),
 ("'Under 150 minutes this season — too small a sample to rank.' : 'Tiles = percentile vs NHL players at his position this season (50 = league average, blue good, red poor). Expected goals: MoneyPuck.'",
  "'Alle 150 minuuttia tällä kaudella – liian pieni otos rankattavaksi.' : 'Laatat = prosenttipiste saman pelipaikan NHL-pelaajiin tällä kaudella (50 = liigan keskitaso, sininen hyvä, punainen heikko). Odotetut maalit: MoneyPuck.'"),
 # goalie card
 ("add('Pos', 'G'); add('Age', String(r.age)); add('Born', r.birthplace); add('Record', r.w + '-' + r.l + '-' + r.otl);", "add('Pelipaikka', 'MV'); add('Ikä', String(r.age)); add('Syntynyt', r.birthplace); add('V-T-JA', r.w + '-' + r.l + '-' + r.otl);"),
 ("sp('GSAx %ile', 'small')", "sp('GSAx-%-piste', 'small')"),
 ("[['Save %', 'svp'], ['GAA', 'gaa'], ['High-danger SV%', 'hdsv'], ['GSAx', 'gsax']]", "[['Torjunta-%', 'svp'], ['PMK', 'gaa'], ['Vaarall. torj-%', 'hdsv'], ['GSAx', 'gsax']]"),
 ("box('GP', String(r.gp)); box('GAA', Q.f2(r.gaa)); box('SV%', Q.f3(r.svp)); box('GSAx', sgn(r.gsax, 2));\n  box('HD GSAx', sgn(r.hd_gsax, 2)); box('5v5 GSAx', sgn(r.ev_gsax, 2)); box('SO', String(r.so)); box('L5 SV%', Q.f3(r.last5_svp));",
  "box('O', String(r.gp)); box('PMK', Q.f2(r.gaa)); box('Torj-%', Q.f3(r.svp)); box('GSAx', sgn(r.gsax, 2));\n  box('HD GSAx', sgn(r.hd_gsax, 2)); box('Tasak. GSAx', sgn(r.ev_gsax, 2)); box('Nollapelit', String(r.so)); box('5 viim. torj-%', Q.f3(r.last5_svp));"),
 ("'Tiles = percentile vs NHL goalies this season (50 = average). GSAx = goals saved above expected (MoneyPuck); others from NHL EDGE.'", "'Laatat = prosenttipiste NHL-maalivahteihin tällä kaudella (50 = keskitaso). GSAx = torjutut maalit yli odotetun (MoneyPuck); muut NHL EDGE.'"),
 ("og1.label = 'Skaters'", "og1.label = 'Kenttäpelaajat'"), ("og2.label = 'Goalies'", "og2.label = 'Maalivahdit'"),
 ("' · ' + r.gp + ' GP', r.player", "' · ' + r.gp + ' ott.', r.player"),
 ("(i === 0 ? 'Last game · ' : '')", "(i === 0 ? 'Viimeisin · ' : '')"),
 ("(g.goalie ? ' · decision ' + g.decision : '')", "(g.goalie ? ' · päätös ' + g.decision : '')"),
 ("sp('avg ' +", "sp('ka ' +"),
 ("tile('Saves', 'sv', String(g.sv)); tile('Shots against', 'sa', String(g.sa), 'sa');\n    tile('Goals against', 'ga', String(g.ga), 'ga', null, 'low'); tile('SV%', 'svp', Q.f3(g.svp), 'svp', Q.f3(a && a.svp));\n    tile('TOI', 'toi', Q.mins(g.toi));",
  "tile('Torjunnat', 'sv', String(g.sv)); tile('Laukaukset', 'sa', String(g.sa), 'sa');\n    tile('Päästetyt', 'ga', String(g.ga), 'ga', null, 'low'); tile('Torj-%', 'svp', Q.f3(g.svp), 'svp', Q.f3(a && a.svp));\n    tile('Peliaika', 'toi', Q.mins(g.toi));"),
 ("tile('G', 'g', String(g.g), 'g'); tile('A', 'a', String(g.a), 'a'); tile('P', 'p', String(g.p), 'p');", "tile('M', 'g', String(g.g), 'g'); tile('S', 'a', String(g.a), 'a'); tile('P', 'p', String(g.p), 'p');"),
 ("tile('Shots', 'sog', String(g.sog), 'sog'); tile('Hits', 'hits', String(g.hits), 'hits'); tile('Blocks', 'blk', String(g.blk), 'blk');\n    tile('Takeaways', 'tk', String(g.tk), 'tk'); tile('Giveaways', 'gv', String(g.gv), 'gv', null, 'low');\n    tile('TOI', 'toi', Q.mins(g.toi), 'toi', a && Q.mins(a.toi)); tile('Shifts', 'shifts', String(g.shifts)); tile('PIM', 'pim', String(g.pim));\n    if (g.fo_pct != null) tile('Faceoff %', 'fo_pct', String(g.fo_pct));",
  "tile('Laukaukset', 'sog', String(g.sog), 'sog'); tile('Taklaukset', 'hits', String(g.hits), 'hits'); tile('Blokit', 'blk', String(g.blk), 'blk');\n    tile('Riistot', 'tk', String(g.tk), 'tk'); tile('Menetykset', 'gv', String(g.gv), 'gv', null, 'low');\n    tile('Peliaika', 'toi', Q.mins(g.toi), 'toi', a && Q.mins(a.toi)); tile('Vaihdot', 'shifts', String(g.shifts)); tile('Jäähyminuutit', 'pim', String(g.pim));\n    if (g.fo_pct != null) tile('Aloitus-%', 'fo_pct', String(g.fo_pct));"),
 (".gl-res.W { color: #5fd38a; } .gl-res.L, .gl-res.OTL { color: #ff7a85; }", ".gl-res.V { color: #5fd38a; } .gl-res.T, .gl-res.JA { color: #ff7a85; }"),
 ('const GT = window.GD_T || {};', 'const GT = {"OT": "JA", "SO": "VL", "live": "KÄYNNISSÄ", "int": "Erätauko", "fot": "Päättynyt (JA)", "fso": "Päättynyt (VL)", "final": "Päättynyt", "close": "Sulje", "tot": "Yht.", "byper": "Maalit erittäin (laukaukset)", "sog": "Laukaukset maalia kohti", "fo": "Aloitus-%", "pp": "Ylivoima", "pim": "Jäähyminuutit", "hits": "Taklaukset", "blk": "Blokatut laukaukset", "gv": "Kiekonmenetykset", "tk": "Kiekonriistot", "tstats": "Joukkueiden tilastot", "goals": "Maalit ja syötöt", "nogoalyet": "Ei maaleja vielä.", "nogoal": "Ei maaleja.", "PP": "YV", "SH": "AV", "EN": "TYHJÄ", "unast": "Ei syöttäjää", "ast": "Syötöt", "stars": "Ottelun tähdet", "pts": "Pisteitä tehneet + suomalaiset", "player": "Pelaaja", "team": "Joukkue", "g": "M", "a": "S", "p": "P", "s": "L", "toi": "Peliaika", "gk": "Maalivahdit", "goalie": "Maalivahti", "svsa": "Torjunnat", "svp": "Torj-%", "ga": "PM", "dec": "Päätös", "W": "V", "L": "T", "O": "JA", "nhlcom": "Koko ottelu NHL.com-sivulla →", "gold": "Suomalaiset kultaisella. Suluissa = kauden määrä tähän mennessä.", "upd": "Päivitetty", "fitime": "Suomen aikaa", "Atlantic": "Atlantin divisioona", "Metropolitan": "Metropolitan-divisioona", "Central": "Keskinen divisioona", "Pacific": "Tyynenmeren divisioona", "Eastern": "Itäinen konferenssi", "Western": "Läntinen konferenssi", "gp": "O", "w": "V", "l": "T", "otl": "JA", "pts2": "P", "pct": "P-%", "rw": "VV", "gf": "TM", "ga2": "PM", "diff": "ERO", "l10": "10 viim.", "strk": "Putki", "finns": "Suomalaiset", "nolg": "Sarjataulukkoa ei saatavilla.", "wc": "Villit kortit", "wrist": "ranne", "snap": "vetolaukaus", "slap": "lämäri", "backhand": "rysty", "tip-in": "ohjaus", "deflected": "ohjautunut", "wrap-around": "kierto", "bat": "lyönti", "poke": "töpäys", "between-legs": "jalkojen välistä", "cradle": "lacrosse"};'),
 ('<h2>NHL standings</h2>', '<h2>NHL:n sarjataulukko</h2>'),
 ('<button class="on" data-v="div">Divisions</button><button data-v="wc">Wild card</button><button data-v="league">League</button>', '<button class="on" data-v="div">Divisioonat</button><button data-v="wc">Villit kortit</button><button data-v="league">Koko liiga</button>'),
 ('P% = points percentage, RW = regulation wins (first tiebreaker). Teams with Finnish players are highlighted with their Finns. In the wild-card view the line marks the last play-off spot.', 'P-% = pisteprosentti, VV = varsinaisen peliajan voitot (ensimmäinen tasatilanteen ratkaisija). Joukkueet, joissa pelaa suomalaisia, on korostettu. Villien korttien näkymässä viiva merkitsee viimeistä pudotuspelipaikkaa.'),
 ("c.title = 'Goals & stats';", "c.title = 'Maalit ja tilastot';"),
]

def page(h):
    miss = []
    for a, b in PAIRS:
        if a in h: h = h.replace(a, b)
        else: miss.append(a[:70])
    return h, miss
