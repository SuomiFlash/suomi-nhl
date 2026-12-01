"""Turn the NHL API snapshot (raw/data.json, collected from api-web.nhle.com)
into one JSON dataset per dashboard section: {rows, meta}."""
import json, sys, os
from datetime import date

SRC = sys.argv[1] if len(sys.argv) > 1 else "raw/data.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "out"
d = json.load(open(SRC))
CODE = open(__file__).read()
night = d["date"]
season_year = int(night[:4]) if int(night[5:7]) >= 9 else int(night[:4]) - 1

def full_date(mmdd):
    m = int(mmdd[:2])
    return f"{season_year if m >= 9 else season_year + 1}-{mmdd}"

def mins(t):
    if not t: return None
    m, s = t.split(":"); return round(int(m) + int(s) / 60, 2)

def age(dob):
    b = date.fromisoformat(dob); n = date.fromisoformat(night)
    return n.year - b.year - ((n.month, n.day) < (b.month, b.day))

P = {p["id"]: p for p in d["players"]}
POS = {"C": "F", "L": "F", "R": "F", "D": "D", "G": "G"}

# ---- last night's games
games, night_rows, goal_rows = [], [], []
for g in d["games"]:
    fins = sorted({P[l["id"]]["n"] for l in g["lines"] if not (l.get("G") and l["toi"] == "00:00")})
    winner = g["home"] if g["hs"] > g["as"] else g["away"]
    games.append({"gid": g.get("id"), "date": night, "game": f'{g["away"]} @ {g["home"]}', "away": g["away"], "home": g["home"],
                  "away_score": g["as"], "home_score": g["hs"], "away_sog": g["asog"], "home_sog": g["hsog"],
                  "ending": {"REG": "Final", "OT": "Final/OT", "SO": "Final/SO"}.get(g["end"], g["end"]),
                  "winner": winner, "venue": g["venue"], "finns": ", ".join(fins) or "—",
                  "stars": " · ".join(f'{s["star"]}. {s["n"]}' for s in g["stars"])})
    stars = {s["id"]: s["star"] for s in g["stars"]}
    for l in g["lines"]:
        p = P[l["id"]]
        if l.get("G") and l["toi"] == "00:00": continue
        team = p["t"]; opp = g["home"] if team == g["away"] else g["away"]
        res = "W" if team == winner else ("OTL" if g["end"] != "REG" else "L")
        r = {"player": p["n"], "player_id": p["id"], "team": team, "opp": opp, "pos": p["pos"], "result": res,
             "toi": mins(l["toi"]), "star": stars.get(p["id"])}
        if l.get("G"):
            r.update({"line": f'{l["sv"]} saves on {l["sa"]} shots', "g": None, "a": None, "p": None, "sog": None,
                      "pm": None, "hits": None, "blocks": None, "sa": l["sa"], "sv": l["sv"], "ga": l["ga"], "svp": l.get("svp")})
        else:
            r.update({"line": f'{l["g"]}G {l["a"]}A, {l["s"]} SOG', "g": l["g"], "a": l["a"], "p": l["p"], "sog": l["s"],
                      "pm": l["pm"], "hits": l["h"], "blocks": l["b"], "sa": None, "sv": None, "ga": None, "svp": None})
        night_rows.append(r)
    fin_ids = {i for i, p in P.items() if p.get("fin", True)}
    for x in g["goals"]:
        ast_fin = [a for a in x["ast"] if a["id"] in fin_ids]
        if x["sid"] in fin_ids or ast_fin:
            goal_rows.append({"game": f'{g["away"]} @ {g["home"]}', "period": "OT" if x["pt"] == "OT" else f'P{x["per"]}',
                              "time": x["t"], "team": x["team"], "scorer": x["scorer"],
                              "assists": ", ".join(a["n"] for a in x["ast"]) or "Unassisted",
                              "strength": x["str"].upper(), "shot": x["shot"], "score_after": x["score"],
                              "finnish_role": "Goal" if x["sid"] in fin_ids else "Assist"})

# ---- season skaters / goalies + logs + shot map
sk, gk, slog, glog, shots = [], [], [], [], []
for p in d["players"]:
    s, e = p["s"], p["e"]
    base = {"player": p["n"], "player_id": p["id"], "team": p["t"], "pos": p["pos"], "group": POS[p["pos"]],
            "num": p["num"], "age": age(p["dob"]), "birthplace": p["city"], "height_cm": p["h"], "weight_kg": p["w"],
            "fin": p.get("fin", True), "country": p.get("country", "FIN")}
    if p["pos"] == "G":
        if not s: continue
        last5 = [x for x in p["log"][:5]]
        sa5 = sum(x[4] for x in last5); ga5 = sum(x[5] for x in last5)
        gk.append({**base, "gp": s["gp"], "gs": s["gs"], "w": s["w"], "l": s["l"], "otl": s["otl"], "gaa": s["gaa"],
                   "svp": s["svp"], "so": s["so"], "sa": s["sa"],
                   "last5_svp": round((sa5 - ga5) / sa5, 3) if sa5 else None,
                   "svp_pctile": e and e["allSv"]["pct"], "hd_svp": e and e["hdSv"]["v"], "hd_svp_pctile": e and e["hdSv"]["pct"],
                   "hd_svp_league": e and e["hdSv"]["lg"], "gaa_pctile": e and e["gaa"]["percentile"],
                   "quality_start_rate": e and e["g900"]["value"], "goal_diff_60": e and e["gd60"]["value"],
                   "goal_support": e and e["support"]["value"]})
        for x in p["log"]:
            glog.append({"player": p["n"], "date": full_date(x[0]), "opp": x[1], "home_away": x[2], "decision": x[3] or "ND",
                         "sa": x[4], "ga": x[5], "svp": round((x[4] - x[5]) / x[4], 3) if x[4] else None, "toi": mins(x[6])})
        continue
    if not s: continue
    log = p["log"]
    streak = 0
    for x in log:
        if x[3] + x[4] > 0: streak += 1
        else: break
    l5 = log[:5]
    sk.append({**base, "gp": s["gp"], "g": s["g"], "a": s["a"], "p": s["p"], "pm": s["pm"], "pim": s["pim"],
               "ppg": s["ppg"], "shg": s["shg"], "gwg": s["gwg"], "sog": s["sog"], "sh_pct": s["shp"],
               "toi_min": round(s["toi"] / 60, 2), "fo_pct": s["fo"] or None,
               "p_per_gp": round(s["p"] / s["gp"], 2) if s["gp"] else None,
               "last5_p": sum(x[3] + x[4] for x in l5), "pt_streak": streak,
               "shot_kmh": e and e["shot"]["v"], "shot_pctile": e and e["shot"]["pct"], "shot_league": e and e["shot"]["lg"],
               "speed_kmh": e and e["speed"]["v"], "speed_pctile": e and e["speed"]["pct"], "speed_league": e and e["speed"]["lg"],
               "bursts20": e and e["bursts20"]["v"], "bursts20_pctile": e and e["bursts20"]["pct"],
               "dist_km": e and e["dist"]["v"], "dist_pctile": e and e["dist"]["pct"],
               "dist_max_game_km": e and e["distMax"]["v"], "dist_max_pctile": e and e["distMax"]["pct"],
               "hd_shots": e and e["hd"]["s"], "hd_shots_pctile": e and e["hd"]["sPct"],
               "hd_goals": e and e["hd"]["g"], "hd_goals_pctile": e and e["hd"]["gPct"],
               "oz_time": e and e["oz"]["v"], "oz_time_pctile": e and e["oz"]["pct"], "oz_time_league": e and e["oz"]["lg"]})
    for x in log:
        slog.append({"player": p["n"], "date": full_date(x[0]), "opp": x[1], "home_away": x[2], "g": x[3], "a": x[4],
                     "p": x[3] + x[4], "sog": x[5], "pm": x[6], "toi": mins(x[7]), "ppp": x[8]})
    if e:
        for area, n in zip(d["areas"], e["shotMap"]):
            shots.append({"player": p["n"], "area": area, "shots": n})

teams = {p["t"] for p in d["players"] if p.get("fin", True)}
stand = sorted(({"team": k, "name": v["name"], "gp": v["gp"], "w": v["w"], "l": v["l"], "otl": v["otl"], "pts": v["pts"],
                 "pts_pct": round(v["pts"] / (2 * v["gp"]), 3), "division": v["div"], "div_rank": v["divRank"],
                 "l10": v["l10"], "streak": v["streak"],
                 "finns": ", ".join(sorted(p["n"].split(" ", 1)[1] for p in d["players"] if p["t"] == k and p.get("fin", True)))}
                for k, v in d["stand"].items() if k in teams), key=lambda r: -r["pts_pct"])

SRC_NOTE = {"label": "Source", "value": f"NHL public API (api-web.nhle.com): score/{night}, gamecenter boxscore+landing, "
            "roster/<team>/current (birthCountry = FIN), club-stats/<team>/now, player/<id>/game-log/now, "
            "edge/skater-detail and edge/goalie-detail (NHL EDGE puck & player tracking). Snapshot taken " + d["gen"]}
os.makedirs(OUT, exist_ok=True)
for name, rows in [("games", games), ("night", night_rows), ("goals", goal_rows), ("skaters", sk), ("goalies", gk),
                   ("skater_log", slog), ("goalie_log", glog), ("shots", shots), ("standings", stand)]:
    json.dump({"rows": rows, "meta": [SRC_NOTE, {"label": "build.py", "value": CODE, "type": "code", "lang": "python"},
                                      {"label": "Input", "value": "data.json (API snapshot)"}]},
              open(f"{OUT}/{name}.json", "w"), ensure_ascii=False)
    print(name, len(rows))
