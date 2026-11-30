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
ids = {p["id"] for p in FINS}
print("finns", len(FINS))
club = dict(zip(sorted({p["t"] for p in FINS}), pmap(lambda t: get(f"{API}/v1/club-stats/{t}/now"), sorted({p["t"] for p in FINS}))))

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


players = pmap(player, FINS)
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
boxes = dict(zip(gids, pmap(lambda gid: get(f"{API}/v1/gamecenter/{gid}/boxscore"), gids)))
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
                if p["playerId"] in ids:
                    L.append([gi[gid], p["playerId"], p.get("goals", 0), p.get("assists", 0), p.get("plusMinus", 0), p.get("sog", 0), p.get("hits", 0), p.get("blockedShots", 0),
                              p.get("giveaways", 0), p.get("takeaways", 0), p.get("pim", 0), p.get("powerPlayGoals", 0), p.get("shifts", 0),
                              round((p.get("faceoffWinningPctg") or 0) * 100), p.get("toi", "00:00")])
        for p in s.get("goalies", []):
            if p["playerId"] in ids and p.get("toi") not in (None, "00:00"):
                L.append([gi[gid], p["playerId"], "G", p.get("shotsAgainst", 0), p.get("saves", 0), p.get("goalsAgainst", 0), p.get("decision") or "", p.get("toi"), 1 if p.get("starter") else 0])
json.dump({"G": G, "L": L}, open("raw/gl.json", "w"), ensure_ascii=False)
print("box scores", len(G), "lines", len(L))

# ---------- MoneyPuck expected goals
SK_IDS = {p["id"] for p in FINS if p["pos"] != "G"}; GK_IDS = {p["id"] for p in FINS if p["pos"] == "G"}


def num(v):
    try: return float(v)
    except (TypeError, ValueError): return v


def mpcsv(kind, yr):
    t = get(f"https://moneypuck.com/moneypuck/playerData/seasonSummary/{yr}/regular/{kind}.csv", as_text=True)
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
