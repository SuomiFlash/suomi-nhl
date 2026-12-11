"""Collect everything the dashboard needs for Finnish-born NHL players.

Writes three compact snapshots that the build scripts turn into datasets:
  raw/data.json  last night's games, rosters, season stats, game logs, NHL EDGE tracking, standings
  raw/mp.json    MoneyPuck expected-goals metrics and position percentiles (3 seasons)
  raw/gl.json    full box-score lines for each Finn's last 10 games
Sources: api-web.nhle.com (NHL public API) and moneypuck.com season summary CSVs.
"""
import csv, io, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import urllib.request

API = "https://api-web.nhle.com"
UA = {"User-Agent": "suomi-nhl-dashboard (GitHub Actions)"}
os.makedirs("raw", exist_ok=True)


def get(url, as_text=False, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                b = r.read()
                return b.decode("utf-8") if as_text else json.loads(b)
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                print("WARN", url, e, file=sys.stderr)
                return None
            time.sleep(2 * (i + 1))


def pmap(fn, items, workers=8):
    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(fn, items))


def R(x):
    return round(x, 3) if isinstance(x, float) else x


def deep(o):
    if isinstance(o, dict): return {k: deep(v) for k, v in o.items()}
    if isinstance(o, list): return [deep(v) for v in o]
    return R(o)


# ---------- date: "last night" in US Eastern time (UTC-5; close enough for a morning run)
night = os.environ.get("NIGHT") or (datetime.now(timezone.utc) - timedelta(hours=5) - timedelta(days=1)).strftime("%Y-%m-%d")
y, m = int(night[:4]), int(night[5:7])
season_start = y if m >= 9 else y - 1
print("night", night, "season", season_start)

AREAS = ["Behind the Net", "Beyond Red Line", "Center Point", "Crease", "High Slot", "L Circle", "L Corner", "L Net Side", "L Point",
         "Low Slot", "Offensive Neutral Zone", "Outside L", "Outside R", "R Circle", "R Corner", "R Net Side", "R Point"]

# ---------- rosters -> Finnish players
ST = get(f"{API}/v1/standings/now")
teams = [t["teamAbbrev"]["default"] for t in ST["standings"]]
FINS = []
for t, r in zip(teams, pmap(lambda t: get(f"{API}/v1/roster/{t}/current"), teams)):
    for grp in ("forwards", "defensemen", "goalies"):
        for p in (r or {}).get(grp, []):
            if p.get("birthCountry") == "FIN":
                FINS.append({"id": p["id"], "n": p["firstName"]["default"] + " " + p["lastName"]["default"], "t": t, "pos": p["positionCode"],
                             "num": p.get("sweaterNumber"), "city": (p.get("birthCity") or {}).get("default"), "dob": p.get("birthDate"),
                             "h": p.get("heightInCentimeters"), "w": p.get("weightInKilograms"), "sh": p.get("shootsCatches")})
for p in FINS: p.update({"fin": True, "country": "FIN"})
ids = {p["id"] for p in FINS}
print("finns", len(FINS))
# NHL top-10 point leaders who are not Finnish get full player cards too
EXTRA = []
top = (get(f"{API}/v1/skater-stats-leaders/current?categories=points&limit=10") or {}).get("points", [])
for q, l in zip(top, pmap(lambda q: get(f"{API}/v1/player/{q['id']}/landing"), top)):
    if q["id"] in ids or not l: continue
    EXTRA.append({"id": q["id"], "n": l["firstName"]["default"] + " " + l["lastName"]["default"], "t": l.get("currentTeamAbbrev") or q.get("teamAbbrev"),
                  "pos": l.get("position"), "num": l.get("sweaterNumber"), "city": (l.get("birthCity") or {}).get("default"), "dob": l.get("birthDate"),
                  "h": l.get("heightInCentimeters"), "w": l.get("weightInKilograms"), "sh": l.get("shootsCatches"), "fin": False, "country": l.get("birthCountry")})
TRACK = FINS + EXTRA
track_ids = {p["id"] for p in TRACK}
print("extra top scorers", len(EXTRA))
club = dict(zip(sorted({p["t"] for p in TRACK}), pmap(lambda t: get(f"{API}/v1/club-stats/{t}/now"), sorted({p["t"] for p in TRACK}))))

# ---------- full game sheet (score by period, team stats, every goal with assists, stars, player points, goalies)
PER = lambda d: {"OT": "OT", "SO": "SO"}.get(d.get("periodType"), str(d.get("number")))
nm = lambda o: (o or {}).get("default") if isinstance(o, dict) else o
def detail(g, ld=None, bs=None):
    gid = g["id"]
    ld = ld or get(f"{API}/v1/gamecenter/{gid}/landing") or {}
    bs = bs or get(f"{API}/v1/gamecenter/{gid}/boxscore") or {}
    rr = get(f"{API}/v1/gamecenter/{gid}/right-rail") or {}
    lsc = rr.get("linescore") or {}; sbp = {PER(x["periodDescriptor"]): x for x in rr.get("shotsByPeriod") or []}
    periods = [{"p": PER(x["periodDescriptor"]), "a": x.get("away"), "h": x.get("home"),
                "sa": (sbp.get(PER(x["periodDescriptor"])) or {}).get("away"), "sh": (sbp.get(PER(x["periodDescriptor"])) or {}).get("home")} for x in lsc.get("byPeriod") or []]
    stats = [{"k": x["category"], "a": R(x.get("awayValue")), "h": R(x.get("homeValue"))} for x in rr.get("teamGameStats") or []]
    goals = []
    for per in (ld.get("summary") or {}).get("scoring", []):
        for x in per.get("goals", []):
            goals.append({"per": PER(per["periodDescriptor"]), "t": x.get("timeInPeriod"), "team": nm(x.get("teamAbbrev")), "n": nm(x.get("name")), "id": x.get("playerId"),
                          "td": x.get("goalsToDate"), "str": (x.get("strength") or "").upper(), "shot": x.get("shotType") or "", "en": 1 if x.get("goalModifier") == "empty-net" else 0,
                          "ast": [{"n": nm(a.get("name")), "id": a.get("playerId"), "td": a.get("assistsToDate")} for a in x.get("assists", [])],
                          "score": f"{x.get('awayScore')}-{x.get('homeScore')}"})
    stars = [{"star": s["star"], "id": s.get("playerId"), "n": nm(s.get("name")), "team": s.get("teamAbbrev"), "pos": s.get("position")} for s in (ld.get("summary") or {}).get("threeStars", [])]
    pl, gk = [], []
    for side, ab in (("awayTeam", g["awayTeam"]["abbrev"]), ("homeTeam", g["homeTeam"]["abbrev"])):
        s = (bs.get("playerByGameStats") or {}).get(side) or {}
        for grp in ("forwards", "defense"):
            for l in s.get(grp, []):
                if l.get("points") or l["playerId"] in track_ids:
                    pl.append({"team": ab, "id": l["playerId"], "n": nm(l.get("name")), "pos": l.get("position"), "g": l.get("goals", 0), "a": l.get("assists", 0), "p": l.get("points", 0),
                               "pm": l.get("plusMinus", 0), "s": l.get("sog", 0), "toi": l.get("toi"), "fin": 1 if l["playerId"] in ids else 0})
        for l in s.get("goalies", []):
            if l.get("toi") in (None, "00:00"): continue
            gk.append({"team": ab, "id": l["playerId"], "n": nm(l.get("name")), "sv": l.get("saves", 0), "sa": l.get("shotsAgainst", 0), "ga": l.get("goalsAgainst", 0),
                       "svp": R(l.get("savePctg")), "toi": l.get("toi"), "dec": l.get("decision") or "", "fin": 1 if l["playerId"] in ids else 0})
    pl.sort(key=lambda r: (-r["p"], -r["g"], r["n"] or ""))
    pd_ = g.get("periodDescriptor") or {}
    return {"gid": gid, "date": g.get("gameDate"), "state": g.get("gameState"), "away": g["awayTeam"]["abbrev"], "home": g["homeTeam"]["abbrev"],
            "as": g["awayTeam"].get("score", 0), "hs": g["homeTeam"].get("score", 0), "end": pd_.get("periodType", "REG"), "per": pd_.get("number"),
            "clock": (g.get("clock") or {}).get("timeRemaining"), "intermission": (g.get("clock") or {}).get("inIntermission"),
            "venue": nm(g.get("venue")), "periods": periods, "stats": stats, "goals": goals, "stars": stars, "players": pl, "goalies": gk}
DETAIL = []

# ---------- last night
games = []
sc = get(f"{API}/v1/score/{night}") or {}
for g in [g for g in sc.get("games", []) if g.get("gameState") in ("OFF", "FINAL")]:
    bs = get(f"{API}/v1/gamecenter/{g['id']}/boxscore") or {}; ld = get(f"{API}/v1/gamecenter/{g['id']}/landing") or {}
    lines = []
    for side in ("awayTeam", "homeTeam"):
        s = (bs.get("playerByGameStats") or {}).get(side) or {}
        for grp in ("forwards", "defense", "goalies"):
            for l in s.get(grp, []):
                if l["playerId"] not in ids: continue
                if l.get("position") == "G":
                    lines.append({"id": l["playerId"], "G": 1, "sa": l.get("shotsAgainst", 0), "sv": l.get("saves", 0), "ga": l.get("goalsAgainst", 0),
                                  "svp": R(l.get("savePctg")), "toi": l.get("toi", "00:00"), "dec": l.get("decision"), "st": l.get("starter")})
                else:
                    lines.append({"id": l["playerId"], "g": l.get("goals", 0), "a": l.get("assists", 0), "p": l.get("points", 0), "pm": l.get("plusMinus", 0),
                                  "s": l.get("sog", 0), "h": l.get("hits", 0), "b": l.get("blockedShots", 0), "toi": l.get("toi", "00:00")})
    goals = []
    for per in (ld.get("summary") or {}).get("scoring", []):
        for x in per.get("goals", []):
            ta = x.get("teamAbbrev"); ta = ta.get("default") if isinstance(ta, dict) else ta
            goals.append({"per": per["periodDescriptor"]["number"], "pt": per["periodDescriptor"]["periodType"], "t": x.get("timeInPeriod"), "team": ta,
                          "scorer": (x.get("name") or {}).get("default"), "sid": x.get("playerId"), "str": x.get("strength", ""), "shot": x.get("shotType", ""),
                          "ast": [{"id": a.get("playerId"), "n": (a.get("name") or {}).get("default")} for a in x.get("assists", [])],
                          "score": f"{x.get('awayScore')}-{x.get('homeScore')}"})
    stars = [{"star": s["star"], "id": s["playerId"], "n": (s.get("name") or {}).get("default"), "team": s.get("teamAbbrev")} for s in (ld.get("summary") or {}).get("threeStars", [])]
    DETAIL.append(detail(g, ld, bs))
    games.append({"id": g["id"], "away": g["awayTeam"]["abbrev"], "home": g["homeTeam"]["abbrev"], "as": g["awayTeam"].get("score", 0), "hs": g["homeTeam"].get("score", 0),
                  "asog": g["awayTeam"].get("sog"), "hsog": g["homeTeam"].get("sog"), "end": (g.get("periodDescriptor") or {}).get("periodType", "REG"),
                  "venue": (g.get("venue") or {}).get("default"), "lines": lines, "goals": goals, "stars": stars})
print("games", len(games))


# ---------- per player: season, log, EDGE
def player(p):
    cs = club.get(p["t"]) or {}; s = e = None
    if p["pos"] == "G":
        x = next((q for q in cs.get("goalies", []) if q["playerId"] == p["id"]), None)
        if x: s = {"gp": x["gamesPlayed"], "gs": x.get("gamesStarted"), "w": x.get("wins"), "l": x.get("losses"), "otl": x.get("overtimeLosses"), "gaa": x.get("goalsAgainstAverage"),
                   "svp": x.get("savePercentage"), "sa": x.get("shotsAgainst"), "sv": x.get("saves"), "so": x.get("shutouts"), "toi": x.get("timeOnIce")}
    else:
        x = next((q for q in cs.get("skaters", []) if q["playerId"] == p["id"]), None)
        if x: s = {"gp": x["gamesPlayed"], "g": x["goals"], "a": x["assists"], "p": x["points"], "pm": x["plusMinus"], "pim": x.get("penaltyMinutes"),
                   "ppg": x.get("powerPlayGoals"), "shg": x.get("shorthandedGoals"), "gwg": x.get("gameWinningGoals"), "otg": x.get("overtimeGoals"),
                   "sog": x.get("shots"), "shp": x.get("shootingPctg"), "toi": x.get("avgTimeOnIcePerGame"), "fo": x.get("faceoffWinPctg"), "spg": x.get("avgShiftsPerGame")}
    gl = get(f"{API}/v1/player/{p['id']}/game-log/now") if s else None
    raw_log = (gl or {}).get("gameLog", [])[:10]
    log = [[x["gameDate"][5:], x["opponentAbbrev"], x["homeRoadFlag"], x.get("decision") or "", x.get("shotsAgainst", 0), x.get("goalsAgainst", 0), x.get("toi", "0:00")]
           if p["pos"] == "G" else
           [x["gameDate"][5:], x["opponentAbbrev"], x["homeRoadFlag"], x.get("goals", 0), x.get("assists", 0), x.get("shots", 0), x.get("plusMinus", 0), x.get("toi", "0:00"), x.get("powerPlayPoints", 0)]
           for x in raw_log]
    if s and p["pos"] == "G":
        d = get(f"{API}/v1/edge/goalie-detail/{p['id']}/now")
        if d:
            st = d.get("stats") or {}; L = list((d.get("shotLocationSummary") or {}).values()) if isinstance(d.get("shotLocationSummary"), dict) else d.get("shotLocationSummary") or []
            hi = next((v for v in L if v.get("locationCode") == "high"), None); al = next((v for v in L if v.get("locationCode") == "all"), None)
            pick = lambda k: {kk: st[k].get(kk) for kk in ("value", "percentile", "leagueAvg")} if st.get(k) else None
            e = {"gaa": pick("goalsAgainstAvg"), "g900": pick("gamesAbove900"), "gd60": pick("goalDifferentialPer60"), "support": pick("goalSupportAvg"), "ptsPct": pick("pointPctg"),
                 "allSv": al and {"v": al.get("savePctg"), "pct": al.get("savePctgPercentile"), "lg": al.get("savePctgLeagueAvg")},
                 "hdSv": hi and {"v": hi.get("savePctg"), "pct": hi.get("savePctgPercentile"), "lg": hi.get("savePctgLeagueAvg"), "ga": hi.get("goalsAgainst"), "sv": hi.get("saves")}}
            if not (e["gaa"] and e["g900"] and e["gd60"] and e["support"] and e["allSv"] and e["hdSv"]): e = None
    elif s:
        d = get(f"{API}/v1/edge/skater-detail/{p['id']}/now")
        if d:
            vals = lambda o: list(o.values()) if isinstance(o, dict) else (o or [])
            S = vals(d.get("sogSummary")); hi = next((v for v in S if v.get("locationCode") == "high"), {}) or {}
            z = d.get("zoneTimeDetails") or {}; mp = {v.get("area"): v.get("shots", 0) for v in vals(d.get("sogDetails"))}
            sk = d.get("skatingSpeed") or {}; sm = sk.get("speedMax") or {}; b20 = sk.get("burstsOver20") or {}
            ts = d.get("topShotSpeed") or {}; ds = d.get("totalDistanceSkated") or {}; dm = d.get("distanceMaxGame") or {}
            e = {"shot": {"v": ts.get("metric"), "pct": ts.get("percentile"), "lg": (ts.get("leagueAvg") or {}).get("metric")},
                 "speed": {"v": sm.get("metric"), "pct": sm.get("percentile"), "lg": (sm.get("leagueAvg") or {}).get("metric")},
                 "bursts20": {"v": b20.get("value"), "pct": b20.get("percentile"), "lg": (b20.get("leagueAvg") or {}).get("value")},
                 "dist": {"v": ds.get("metric"), "pct": ds.get("percentile"), "lg": (ds.get("leagueAvg") or {}).get("metric")},
                 "distMax": {"v": dm.get("metric"), "pct": dm.get("percentile")},
                 "hd": {"s": hi.get("shots"), "sPct": hi.get("shotsPercentile"), "g": hi.get("goals"), "gPct": hi.get("goalsPercentile")},
                 "oz": {"v": z.get("offensiveZonePctg"), "pct": z.get("offensiveZonePercentile"), "lg": z.get("offensiveZoneLeagueAvg")},
                 "dz": {"v": z.get("defensiveZonePctg"), "lg": z.get("defensiveZoneLeagueAvg")}, "shotMap": [mp.get(a, 0) or 0 for a in AREAS]}
    return {**p, "s": deep(s), "log": log, "e": deep(e), "_games": [x["gameId"] for x in raw_log]}


players = pmap(player, TRACK)
stand = {}
for t in ST["standings"]:
    k = t["teamAbbrev"]["default"]
    if any(p["t"] == k for p in FINS):
        stand[k] = {"name": t["teamName"]["default"], "w": t["wins"], "l": t["losses"], "otl": t["otLosses"], "pts": t["points"], "gp": t["gamesPlayed"],
                    "div": t["divisionName"], "divRank": t["divisionSequence"], "l10": f"{t['l10Wins']}-{t['l10Losses']}-{t['l10OtLosses']}", "streak": f"{t.get('streakCode', '')}{t.get('streakCount', '')}"}
gen = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
json.dump({"gen": gen, "date": night, "areas": AREAS, "games": games, "players": [{k: v for k, v in p.items() if k != "_games"} for p in players], "stand": stand},
          open("raw/data.json", "w"), ensure_ascii=False)

# ---------- box scores of each Finn's last 10 games
gids = sorted({gid for p in players for gid in p["_games"]})
def boxget(gid):
    # finished games never change, so keep their box scores in state/ between runs
    import gzip
    os.makedirs("state/box", exist_ok=True); fn = f"state/box/{gid}.json.gz"
    if os.path.exists(fn):
        try: return json.load(gzip.open(fn, "rt", encoding="utf-8"))
        except Exception: pass  # noqa: BLE001
    b = get(f"{API}/v1/gamecenter/{gid}/boxscore")
    if b and b.get("gameState") in ("OFF", "FINAL"): json.dump(b, gzip.open(fn, "wt", encoding="utf-8"))
    return b
boxes = dict(zip(gids, pmap(boxget, gids)))
G, L, gi = [], [], {}
for gid in gids:
    b = boxes[gid]
    if not b: continue
    gi[gid] = len(G)
    end = (b.get("gameOutcome") or {}).get("lastPeriodType", "REG")
    G.append([b["gameDate"][5:], b["awayTeam"]["abbrev"], b["homeTeam"]["abbrev"], b["awayTeam"].get("score", 0), b["homeTeam"].get("score", 0), "" if end == "REG" else end])
    for side in ("awayTeam", "homeTeam"):
        s = (b.get("playerByGameStats") or {}).get(side) or {}
        for grp in ("forwards", "defense"):
            for p in s.get(grp, []):
                if p["playerId"] in track_ids:
                    L.append([gi[gid], p["playerId"], p.get("goals", 0), p.get("assists", 0), p.get("plusMinus", 0), p.get("sog", 0), p.get("hits", 0), p.get("blockedShots", 0),
                              p.get("giveaways", 0), p.get("takeaways", 0), p.get("pim", 0), p.get("powerPlayGoals", 0), p.get("shifts", 0),
                              round((p.get("faceoffWinningPctg") or 0) * 100), p.get("toi", "00:00")])
        for p in s.get("goalies", []):
            if p["playerId"] in ids and p.get("toi") not in (None, "00:00"):
                L.append([gi[gid], p["playerId"], "G", p.get("shotsAgainst", 0), p.get("saves", 0), p.get("goalsAgainst", 0), p.get("decision") or "", p.get("toi"), 1 if p.get("starter") else 0])
json.dump({"G": G, "L": L}, open("raw/gl.json", "w"), ensure_ascii=False)
print("box scores", len(G), "lines", len(L))

# ---------- MoneyPuck expected goals
SK_IDS = {p["id"] for p in TRACK if p["pos"] != "G"}; GK_IDS = {p["id"] for p in FINS if p["pos"] == "G"}


def num(v):
    try: return float(v)
    except (TypeError, ValueError): return v


def mpcsv(kind, yr):
    # cached in state/ between runs: past seasons forever, the current season for 4 hours (MoneyPuck refreshes daily)
    import gzip
    os.makedirs("state/mpc", exist_ok=True); fn = f"state/mpc/{kind}_{yr}.csv.gz"; t = None
    if os.path.exists(fn) and (yr < season_start or time.time() - os.path.getmtime(fn) < 4 * 3600):
        t = gzip.open(fn, "rt", encoding="utf-8").read()
    if not t:
        t = get(f"https://moneypuck.com/moneypuck/playerData/seasonSummary/{yr}/regular/{kind}.csv", as_text=True)
        if t: gzip.open(fn, "wt", encoding="utf-8").write(t)
        elif os.path.exists(fn): t = gzip.open(fn, "rt", encoding="utf-8").read()
    return [{k: num(v) for k, v in r.items()} for r in csv.DictReader(io.StringIO(t))] if t else []


def pctl(pool, x):
    if x is None or not pool: return None
    lo = sum(1 for v in pool if v < x); eq = sum(1 for v in pool if v == x)
    return round((lo + eq / 2) / len(pool) * 100)


def per60(a, b): return a / b * 3600 if b else None


M = {"evo": (lambda s: per60(s["5on5"]["OnIce_F_xGoals"], s["5on5"]["icetime"]), 1),
     "evd": (lambda s: per60(s["5on5"]["OnIce_A_xGoals"], s["5on5"]["icetime"]), -1),
     "xgf": (lambda s: s["5on5"]["onIce_xGoalsPercentage"], 1),
     "pp": (lambda s: per60(s["5on4"]["I_F_points"], s["5on4"]["icetime"]) if s["5on4"]["icetime"] >= 1200 else None, 1),
     "pk": (lambda s: per60(s["4on5"]["OnIce_A_xGoals"], s["4on5"]["icetime"]) if s["4on5"]["icetime"] >= 1200 else None, -1),
     "fin": (lambda s: per60(s["all"]["I_F_goals"] - s["all"]["I_F_xGoals"], s["all"]["icetime"]), 1),
     "ixg": (lambda s: per60(s["5on5"]["I_F_xGoals"], s["5on5"]["icetime"]), 1),
     "a1": (lambda s: per60(s["5on5"]["I_F_primaryAssists"], s["5on5"]["icetime"]), 1),
     "pen": (lambda s: per60(s["all"]["penaltiesDrawn"] - s["all"]["penalties"], s["all"]["icetime"]), 1),
     "tk": (lambda s: per60(s["all"]["I_F_takeaways"], s["all"]["icetime"]), 1),
     "gv": (lambda s: per60(s["all"]["I_F_giveaways"], s["all"]["icetime"]), -1),
     "hit": (lambda s: per60(s["all"]["I_F_hits"], s["all"]["icetime"]), 1)}
CORE = ["evo", "evd", "pp", "pk", "fin", "ixg", "a1", "pen"]
SIT = ("all", "5on5", "5on4", "4on5")
AH = ["id", "elig", "toi_all", "toi_ev", "toi_pp", "toi_pk", "ixg_tot", "g_tot", "gax", "hdx", "hdg", "xgf", "cf", "gs", "tkn", "gvn", "dzgv", "hits", "blk", "pend", "pent", "ozs",
      "evo", "evd", "pp", "pk", "fin", "ixg", "a1", "pen", "tk", "gv", "hit", "evo_p", "evd_p", "xgf_p", "pp_p", "pk_p", "fin_p", "ixg_p", "a1_p", "pen_p", "tk_p", "gv_p", "hit_p", "ovr_p"]
adv, trend = [], []
for yr in (season_start - 2, season_start - 1, season_start):
    rows = mpcsv("skaters", yr)
    by = {}
    for r in rows:
        by.setdefault(int(r["playerId"]), {"pos": "D" if r["position"] == "D" else "F"})[r["situation"]] = r
    minT = 9000 if yr == season_start else 24000
    full = lambda s: all(k in s for k in SIT)
    elig = [s for s in by.values() if full(s) and s["all"]["icetime"] >= minT]
    pools = {k: {"F": [], "D": []} for k in M}
    for s in elig:
        for k, (f, dr) in M.items():
            v = f(s)
            if v is not None: pools[k][s["pos"]].append(v * dr)
    for pid in SK_IDS:
        s = by.get(pid)
        if not s or not full(s): continue
        el = s["all"]["icetime"] >= minT; o = {}
        for k, (f, dr) in M.items():
            v = f(s); o[k] = None if v is None else round(v, 3)
            o[k + "_p"] = pctl(pools[k][s["pos"]], v * dr) if (el and v is not None) else None
        cp = [o[k + "_p"] for k in CORE if o[k + "_p"] is not None]
        o["ovr_p"] = round(sum(cp) / len(cp)) if cp else None
        a, e5, pp, pk = s["all"], s["5on5"], s["5on4"], s["4on5"]; gp = a["games_played"] or 1
        trend.append([pid, yr, int(a["games_played"]), o["evo_p"], o["evd_p"], o["fin_p"], o["ovr_p"]])
        if yr == season_start:
            o.update({"id": pid, "elig": 1 if el else 0, "toi_all": round(a["icetime"] / gp / 60, 3), "toi_ev": round(e5["icetime"] / (e5["games_played"] or 1) / 60, 3),
                      "toi_pp": round(pp["icetime"] / gp / 60, 3), "toi_pk": round(pk["icetime"] / gp / 60, 3), "ixg_tot": round(a["I_F_xGoals"], 2), "g_tot": int(a["I_F_goals"]),
                      "gax": round(a["I_F_goals"] - a["I_F_xGoals"], 2), "hdx": round(a["I_F_highDangerxGoals"], 2), "hdg": int(a["I_F_highDangerGoals"]),
                      "xgf": e5["onIce_xGoalsPercentage"], "cf": e5["onIce_corsiPercentage"], "gs": round(a["gameScore"] / gp, 3), "tkn": int(a["I_F_takeaways"]),
                      "gvn": int(a["I_F_giveaways"]), "dzgv": int(a["I_F_dZoneGiveaways"]), "hits": int(a["I_F_hits"]), "blk": int(a["shotsBlockedByPlayer"]),
                      "pend": int(a["penaltiesDrawn"]), "pent": int(a["penalties"]),
                      "ozs": round(e5["I_F_oZoneShiftStarts"] / max(1, e5["I_F_oZoneShiftStarts"] + e5["I_F_dZoneShiftStarts"]), 3)})
            adv.append([o.get(k) for k in AH])
gk = []
grows = mpcsv("goalies", season_start)
gall = [r for r in grows if r["situation"] == "all"]
gpool = [(r["xGoals"] - r["goals"]) / r["icetime"] * 3600 for r in gall if r["icetime"] >= 18000]
for r in gall:
    pid = int(r["playerId"])
    if pid not in GK_IDS: continue
    g5 = next((x for x in grows if int(x["playerId"]) == pid and x["situation"] == "5on5"), None)
    v60 = (r["xGoals"] - r["goals"]) / r["icetime"] * 3600 if r["icetime"] else None
    gk.append([pid, round(r["xGoals"] - r["goals"], 2), round(r["xGoals"], 2), int(r["goals"]), None if v60 is None else round(v60, 3),
               pctl(gpool, v60) if r["icetime"] >= 18000 else None, round(r["highDangerxGoals"] - r["highDangerGoals"], 2),
               round(g5["xGoals"] - g5["goals"], 2) if g5 else None])
json.dump({"AH": AH, "adv": adv, "trend": trend, "gk": gk, "season": season_start}, open("raw/mp.json", "w"), ensure_ascii=False)
print("moneypuck skaters", len(adv), "trend", len(trend), "goalies", len(gk))

# ---------- news, rumours, injuries and roster moves
import re, unicodedata
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from urllib.parse import quote


def fold(s):
    return unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()


now = datetime.now(timezone.utc)
last = {}
for p in FINS:
    last.setdefault(fold(p["n"].split(" ", 1)[1]), []).append(p)

# injuries (ESPN public JSON)
injuries = []
inj = get("https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/injuries") or {}
for team in inj.get("injuries", []):
    for i in team.get("injuries", []):
        a = i.get("athlete") or {}
        fn = fold(a.get("displayName"))
        p = next((q for q in FINS if fold(q["n"]) == fn), None)
        if not p: continue
        det = i.get("details") or {}
        sc, lc = i.get("shortComment") or "", i.get("longComment") or ""
        injuries.append({"kind": "injury", "player": p["n"], "team": p["t"], "date": (i.get("date") or "")[:10], "status": i.get("status"),
                         "detail": det.get("type"), "ret": (det.get("returnDate") or "")[:10] or None,
                         "title": sc if len(sc) > 25 else (lc or sc), "source": "ESPN", "url": None})
print("injuries", len(injuries))

# roster moves: compare today's rosters with the previous run (kept in state/ by the Actions cache)
os.makedirs("state", exist_ok=True)
prev = json.load(open("state/roster.json")) if os.path.exists("state/roster.json") else None
hist = json.load(open("state/moves.json")) if os.path.exists("state/moves.json") else []
cur = {str(p["id"]): {"n": p["n"], "t": p["t"]} for p in FINS}
today = now.strftime("%Y-%m-%d")
if prev:
    for pid, c in cur.items():
        o = prev.get(pid)
        if not o: hist.append({"date": today, "player": c["n"], "team": c["t"], "move": "added", "from": None})
        elif o["t"] != c["t"]: hist.append({"date": today, "player": c["n"], "team": c["t"], "move": "team", "from": o["t"]})
    for pid, o in prev.items():
        if pid not in cur: hist.append({"date": today, "player": o["n"], "team": o["t"], "move": "removed", "from": None})
cut = (now - timedelta(days=30)).strftime("%Y-%m-%d")
hist = [h for h in hist if h["date"] >= cut]
json.dump(cur, open("state/roster.json", "w"), ensure_ascii=False)
json.dump(hist, open("state/moves.json", "w"), ensure_ascii=False)
moves = [{"kind": "move", **h} for h in hist]
print("moves", len(moves), "(first run has no baseline)" if prev is None else "")

# news + rumours (Google News RSS, English and Finnish)
RUMOR = re.compile(r"rumou?r|trade (talk|bait|target|candidate|interest|market|rumou?r)|could be traded|on the block|linked to|interest in|eyeing|kauppahuhu|huhu|kiinnostun|siirtohuhu|kaupattava|trade board|insider|reportedly|sources say", re.I)
TRADE = re.compile(r"\btraded?\b|\bacquires?\b|\bsigns?\b|\bsigned\b|extension|waivers|recalled|assigned|placed on|loukkaant|kaupattiin|sopimus|siirtyy|waiver", re.I)
names = sorted({p["n"].split(" ", 1)[1] for p in FINS})
q_names = "(" + " OR ".join(f'"{n}"' for n in names) + ")"
# skate gear: blade profile / sharpening articles that name a Finnish player (rare, so look back 90 days)
GEAR = re.compile(r"skate profil|blade profil|profiling|prosharp|radius of (hollow|contour)|\bhollow\b|sharpen|skate blade|blade holder|runners?\b|steel\b|\brocker\b|luistin|terä|teroit|profiil", re.I)
extra_names = sorted({p["n"].split(" ", 1)[1] for p in EXTRA})
q_extra = "(" + " OR ".join(f'"{n}"' for n in extra_names) + ")"
last_all = {k: list(v) for k, v in last.items()}
for p in EXTRA: last_all.setdefault(fold(p["n"].split(" ", 1)[1]), []).append(p)
# headline must really be about blades / profiles / sharpening ("skates in practice" or "hangs up his skates" don't count)
TECH = re.compile(r"skate profil|blade profil|profiling|prosharp|radius of (hollow|contour)|sharpen|skate.blades?|\bblades?\b|\bsteel\b|\brunners\b|blade holder|\bholders?\b|luistinter|luistimen ter|\bter(ä|ät|än|iä|illä|ien|äprofiil\w*)\b|teroit|luistinprofiil", re.I)
NOTGEAR = re.compile(r"saskatoon blades|coventry blades|chicago steel|steel queens|steelers|steelheads|reading royals|viils|kaula|neck|laceration|slash|cut by|injur|loukkaant|sairaala|hospital", re.I)
NOTHOCKEY = re.compile(r"figure skat|skateboard|roller|inline|speed skat|taitoluistel|pikaluistel|rullaluistel|ski\b|hiihto|knife|veitsi|lawn|mower|razor|wiper|fan blade|turbine", re.I)
gear_q_en = '("skate profile" OR "blade profile" OR "skate blade" OR "skate blades" OR ProSharp OR "radius of hollow" OR "skate sharpening" OR "sharpens his skates" OR "blade profiling")'
gear_q_fi = '("luistimen terä" OR "luistimen terät" OR "luistinten teroitus" OR "terän profiili" OR teroitus OR ProSharp OR luistinprofiili)'
feeds = [("en", f"{q_names} {gear_q_en} when:90d", "hl=en-US&gl=US&ceid=US:en", "gear"),
         ("en", f"NHL {q_names} {gear_q_en} when:90d", "hl=en-CA&gl=CA&ceid=CA:en", "gear"),
         ("fi", f"{q_names} {gear_q_fi} when:90d", "hl=fi&gl=FI&ceid=FI:fi", "gear"),
         # the NHL top scorers who also have player cards (McDavid, MacKinnon, ...)
         *([("en", f"{q_extra} {gear_q_en} when:90d", "hl=en-US&gl=US&ceid=US:en", "gear")] if EXTRA else []),
         # new skate / blade technology and profiles, no player needed (last 60 days)
         ("en", 'hockey ("skate blade" OR "skate blades" OR "blade profile" OR "skate profiling" OR "skate sharpening" OR "skate sharpener" OR ProSharp OR "Elite Blade" OR "Step Steel" OR "blade holder" OR "new skate") when:60d', "hl=en-US&gl=US&ceid=US:en", "tech"),
         ("en", 'NHL (skates OR blades OR steel) (new OR innovation OR technology OR launch OR unveils OR introduces) when:60d', "hl=en-CA&gl=CA&ceid=CA:en", "tech"),
         ("fi", '(luistin OR luistimet OR luistinterä OR luistinterät OR teroitus OR teräprofiili OR ProSharp) (jääkiekko OR kiekko OR NHL) when:60d', "hl=fi&gl=FI&ceid=FI:fi", "tech"),
         ("en", f"NHL {q_names} when:4d", "hl=en-US&gl=US&ceid=US:en"),
         ("en", f"NHL (trade OR rumor OR rumors OR insider) {q_names} when:7d", "hl=en-US&gl=US&ceid=US:en"),
         ("fi", f"NHL {q_names} when:4d", "hl=fi&gl=FI&ceid=FI:fi")]
seen, news = set(), []
for lang, q, loc, *kind in feeds:
    tech_feed = kind == ["tech"]; gear_feed = bool(kind) and not tech_feed
    xml = get(f"https://news.google.com/rss/search?q={quote(q)}&{loc}", as_text=True)
    if not xml: continue
    try: root = ET.fromstring(xml)
    except ET.ParseError: continue
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip(); link = it.findtext("link") or ""
        src = it.find("source"); source = (src.text if src is not None else "") or ""
        if source and title.endswith(" - " + source): title = title[: -len(source) - 3]
        key = fold(title)[:80]
        if not title or key in seen or not link.startswith("https://"): continue
        tf = fold(title)
        who = [p for ln, ps in (last_all if (gear_feed or tech_feed) else last).items() if re.search(r"\b" + re.escape(ln) + r"\b", tf) for p in ps]
        if (gear_feed or tech_feed) and (not TECH.search(title) or NOTHOCKEY.search(title) or NOTGEAR.search(title)): continue
        if not who and not tech_feed: continue
        try: dt = parsedate_to_datetime(it.findtext("pubDate"))
        except Exception: continue  # noqa: BLE001
        if (now - dt).days > (90 if gear_feed else 60 if tech_feed else 7): continue
        seen.add(key)
        news.append({"kind": "news", "player": ", ".join(sorted({p["n"] for p in who}))[:80], "team": who[0]["t"] if who else "", "date": dt.strftime("%Y-%m-%dT%H:%MZ"),
                     "title": title[:220], "source": source[:60], "url": link, "lang": lang,
                     "tag": "tech" if (tech_feed and not who) else "gear" if (gear_feed or tech_feed or (TECH.search(title) and not NOTGEAR.search(title))) else "rumor" if RUMOR.search(title) else ("move" if TRADE.search(title) else "news")})
# Reddit (r/hockeyplayers, r/hockey, r/hockeygear): blade-profile talk, last 90 days. Atom feed; Reddit sometimes refuses
# servers, so this is best effort and simply adds nothing when it does.
ATOM = "{http://www.w3.org/2005/Atom}"
for sub in ("hockeyplayers", "hockey", "hockeygear"):
    q = '("skate profile" OR "blade profile" OR prosharp OR "radius of hollow" OR "quad profile" OR zuperior OR "flat spot")'
    xml = get(f"https://www.reddit.com/r/{sub}/search.rss?q={quote(q)}&restrict_sr=1&sort=new&t=month", as_text=True)
    if not xml: continue
    try: root = ET.fromstring(xml)
    except ET.ParseError: continue
    for e in root.iter(ATOM + "entry"):
        title = (e.findtext(ATOM + "title") or "").strip(); ln = e.find(ATOM + "link"); link = ln.get("href") if ln is not None else ""
        try: dt = datetime.fromisoformat((e.findtext(ATOM + "updated") or "").replace("Z", "+00:00"))
        except ValueError: continue
        key = fold(title)[:80]
        if not title or key in seen or not link.startswith("https://") or (now - dt).days > 90: continue
        if not TECH.search(title) or NOTGEAR.search(title): continue
        seen.add(key); tf = fold(title)
        who = [p for ln_, ps in last_all.items() if re.search(r"\b" + re.escape(ln_) + r"\b", tf) for p in ps]
        news.append({"kind": "news", "player": ", ".join(sorted({p["n"] for p in who}))[:80], "team": who[0]["t"] if who else "", "date": dt.strftime("%Y-%m-%dT%H:%MZ"),
                     "title": title[:220], "source": "Reddit r/" + sub, "url": link, "lang": "en", "tag": "gear" if who else "tech"})
    time.sleep(1)
news.sort(key=lambda r: r["date"], reverse=True)
news = [n for n in news if n["tag"] not in ("gear", "tech")][:40] + [n for n in news if n["tag"] == "gear"][:12] + [n for n in news if n["tag"] == "tech"][:15]
print("skate/blade articles", sum(1 for n in news if n["tag"] == "gear"), "skate innovations", sum(1 for n in news if n["tag"] == "tech"))
# today's games involving Finns (the evening after "last night", US Eastern date)
today_et = (datetime.fromisoformat(night) + timedelta(days=1)).strftime("%Y-%m-%d")
tsc = get(f"{API}/v1/score/{today_et}") or {}
hurt = {i["player"]: i["status"] for i in injuries}
upcoming = []
for g in tsc.get("games", []):
    a, h = g["awayTeam"]["abbrev"], g["homeTeam"]["abbrev"]
    fa = [p for p in FINS if p["t"] == a]; fh = [p for p in FINS if p["t"] == h]
    if not fa and not fh: continue
    lab = lambda ps: ", ".join(p["n"] + (" (" + hurt[p["n"]] + ")" if p["n"] in hurt else "") for p in ps)
    if g.get("gameState") in ("LIVE", "CRIT", "OFF", "FINAL"): DETAIL.append(detail(g))
    pd_ = g.get("periodDescriptor") or {}
    upcoming.append({"kind": "today", "gid": g["id"], "per": pd_.get("number"), "ptype": pd_.get("periodType"), "clock": (g.get("clock") or {}).get("timeRemaining"),
                     "intermission": (g.get("clock") or {}).get("inIntermission"), "date": today_et, "start": g.get("startTimeUTC"), "away": a, "home": h, "state": g.get("gameState"),
                     "venue": (g.get("venue") or {}).get("default"), "finns_away": lab(fa), "finns_home": lab(fh),
                     "as": g["awayTeam"].get("score"), "hs": g["homeTeam"].get("score")})
upcoming.sort(key=lambda r: r["start"] or "")
print("today's games with Finns", len(upcoming))
# NHL top-5 leaders (all nationalities)
leaders = []
sk = get(f"{API}/v1/skater-stats-leaders/current?categories=points,goals,assists,plusMinus&limit=5") or {}
gl_ = get(f"{API}/v1/goalie-stats-leaders/current?categories=wins,savePctg,goalsAgainstAverage&limit=5") or {}
for o in (sk, gl_):
    for cat, lst in o.items():
        for i, p in enumerate(lst or []):
            leaders.append({"kind": "leader", "cat": cat, "rank": i + 1, "id": p["id"], "player": p["firstName"]["default"] + " " + p["lastName"]["default"],
                            "team": p.get("teamAbbrev"), "pos": p.get("position"), "value": p.get("value")})
fin_ids = {p["id"] for p in FINS}
bc = dict(zip(sorted({r["id"] for r in leaders}), pmap(lambda i: (get(f"{API}/v1/player/{i}/landing") or {}).get("birthCountry"), sorted({r["id"] for r in leaders}))))
for r in leaders:
    r["country"] = "FIN" if r["id"] in fin_ids else bc.get(r["id"])
    if r["cat"] == "savePctg" and r["value"] is not None: r["value"] = round(r["value"], 3)
    if r["cat"] == "goalsAgainstAverage" and r["value"] is not None: r["value"] = round(r["value"], 2)
print("leaders", len(leaders))
# every NHL trade and waiver claim in the last 60 days (ESPN public transactions feed)
TRX = re.compile(r"\b(acquired|acquire|traded|in exchange|trade with|claimed)\b", re.I)
NAME = re.compile(r"\b(?:C|D|F|G|LW|RW|W|Fs|Ds|Gs)\s+([A-ZÀ-Þ][\w'’.-]+(?:\s+[A-ZÀ-Þ][\w'’.-]+){1,2})")
fin_full = {fold(p["n"]): p for p in FINS}
trades, sigs, since = [], set(), (now - timedelta(days=60)).strftime("%Y-%m-%d")
for page in range(1, 6):
    tj = get(f"https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/transactions?limit=200&page={page}") or {}
    txs = tj.get("transactions") or []
    for t in txs:
        d = (t.get("date") or "")[:10]
        if d < since: continue
        sent = [x.strip() for x in re.split(r"(?<=[a-z0-9)])\.\s+(?=[A-Z])", t.get("description") or "") if TRX.search(x)]
        if not sent: continue
        txt = ". ".join(x.rstrip(".") for x in sent) + "."
        names = sorted({m.group(1).rstrip(".,") for m in NAME.finditer(txt)})
        sig = (d, tuple(names) or txt)
        if sig in sigs: continue
        sigs.add(sig)
        f = [fin_full[fold(n)]["n"] for n in names if fold(n) in fin_full]
        trades.append({"kind": "trade", "date": d, "team": ((t.get("team") or {}).get("abbreviation") or ""), "title": txt[:400],
                       "claim": 1 if re.search(r"\bclaimed\b", txt, re.I) and not re.search(r"acquired|traded|exchange", txt, re.I) else 0,
                       "fin": 1 if f else 0, "player": ", ".join(f)})
    if not txs or min((t.get("date") or "")[:10] for t in txs) < since: break
trades.sort(key=lambda r: r["date"], reverse=True)
print("NHL trades / claims (60 d)", len(trades), "with Finns", sum(r["fin"] for r in trades))
json.dump({"injuries": injuries, "moves": moves, "news": news, "today": upcoming, "leaders": leaders, "trades": trades}, open("raw/news.json", "w"), ensure_ascii=False)
print("news", len(news), "rumours", sum(1 for n in news if n["tag"] == "rumor"))

# ---------- full league standings + game sheets
fin_by_team = {}
for p in FINS: fin_by_team.setdefault(p["t"], []).append(p["n"])
league = [{"team": t["teamAbbrev"]["default"], "name": nm(t.get("teamName")), "conf": t.get("conferenceName"), "div": t.get("divisionName"),
           "div_rank": t.get("divisionSequence"), "conf_rank": t.get("conferenceSequence"), "league_rank": t.get("leagueSequence"), "wc": t.get("wildcardSequence"),
           "gp": t.get("gamesPlayed"), "w": t.get("wins"), "l": t.get("losses"), "otl": t.get("otLosses"), "pts": t.get("points"), "pct": R(t.get("pointPctg")),
           "rw": t.get("regulationWins"), "row": t.get("regulationPlusOtWins"), "gf": t.get("goalFor"), "ga": t.get("goalAgainst"), "diff": t.get("goalDifferential"),
           "l10": f"{t.get('l10Wins')}-{t.get('l10Losses')}-{t.get('l10OtLosses')}", "streak": f"{t.get('streakCode') or ''}{t.get('streakCount') or ''}",
           "finns": ", ".join(fin_by_team.get(t["teamAbbrev"]["default"], []))} for t in ST["standings"]]
json.dump({"detail": DETAIL, "league": league}, open("raw/extra.json", "w"), ensure_ascii=False)
print("game sheets", len(DETAIL), "standings", len(league))
