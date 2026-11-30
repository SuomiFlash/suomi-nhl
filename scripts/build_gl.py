"""Per-game box-score lines (NHL gamecenter boxscore) for each Finnish player's last 10 games."""
import json
from datetime import date
CODE = open(__file__).read()
gl = json.load(open("raw/gl.json")); d = json.load(open("raw/data.json"))
P = {p["id"]: p for p in d["players"]}
_n = d["date"]; S0 = int(_n[:4]) if int(_n[5:7]) >= 9 else int(_n[:4]) - 1
def full(mmdd): m = int(mmdd[:2]); return f"{S0 if m >= 9 else S0 + 1}-{mmdd}"
def mins(t): m, s = t.split(":"); return round(int(m) + int(s) / 60, 2)
rows = []
for l in gl["L"]:
    gi, pid = l[0], l[1]; da, a, h, as_, hs, end = gl["G"][gi]; p = P[pid]; t = p["t"]
    home = t == h if t in (a, h) else None
    if home is None: home = False
    us, them = (hs, as_) if home else (as_, hs); opp = a if home else h
    res = "W" if us > them else ("OTL" if end else "L")
    dt = full(da); lab = date.fromisoformat(dt).strftime("%b %-d") + (" vs " if home else " @ ") + opp
    r = {"player": p["n"], "date": dt, "game": lab, "opp": opp, "home_away": "H" if home else "A", "result": res,
         "score": f"{us}-{them}" + (f" {end}" if end else "")}
    if l[2] == "G":
        sa, sv, ga, dec, toi, st = l[3:9]
        r.update({"goalie": True, "sa": sa, "sv": sv, "ga": ga, "svp": round(sv / sa, 3) if sa else None, "decision": dec or "ND", "starter": bool(st), "toi": mins(toi)})
    else:
        g, a_, pm, sog, hit, blk, gv, tk, pim, ppg, sh, fo, toi = l[2:15]
        r.update({"goalie": False, "g": g, "a": a_, "p": g + a_, "pm": pm, "sog": sog, "hits": hit, "blk": blk, "gv": gv, "tk": tk, "pim": pim, "ppg": ppg, "shifts": sh, "fo_pct": fo or None, "toi": mins(toi)})
    rows.append(r)
rows.sort(key=lambda r: (r["player"], r["date"]), reverse=True)
meta = [{"label": "Source", "value": "NHL public API gamecenter/<id>/boxscore for each Finnish player's last 10 games (game IDs from player/<id>/game-log/now), pulled " + d["gen"][:10] + "."},
        {"label": "build_gl.py", "value": CODE, "type": "code", "lang": "python"}, {"label": "Input", "value": "gl.json (box-score lines collected in the browser)"}]
json.dump({"rows": rows, "meta": meta}, open("out/game_lines.json", "w"), ensure_ascii=False)
print(len(rows), sum(1 for r in rows if r["goalie"]), rows[0])
