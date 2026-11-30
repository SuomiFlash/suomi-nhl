"""Advanced (expected-goals) layer from MoneyPuck season summaries (moneypuck.com/data.htm),
condensed in the browser to Finnish players (raw/mp.json). Percentiles are vs all NHL skaters
at the same position group (F or D) with 150+ minutes this season (400+ in past seasons)."""
import json, sys
CODE = open(__file__).read()
mp = json.load(open("raw/mp.json")); d = json.load(open("raw/data.json"))
P = {p["id"]: p for p in d["players"]}
AH = mp["AH"]
adv = []
for row in mp["adv"]:
    r = dict(zip(AH, row)); p = P[r.pop("id")]
    r["eligible"] = bool(r.pop("elig"))
    for k in ("xgf", "cf", "ozs"):
        if r[k] is not None: r[k] = round(r[k] * 100, 1)
    adv.append({"player": p["n"], "team": p["t"], "pos": p["pos"], "group": "D" if p["pos"] == "D" else "F", "fin": p.get("fin", True), **r})
S0 = mp["season"]
lab = {y: f"{y}-{str(y + 1)[2:]}" for y in (S0 - 2, S0 - 1, S0)}
trend = [{"player": P[i]["n"], "season": lab[y], "gp": gp, "offence_p": o, "defence_p": de, "finishing_p": f, "overall_p": ov}
         for i, y, gp, o, de, f, ov in mp["trend"]]
gk = {i: dict(gsax=a, xga=b, ga=c, gsax60=e, gsax_p=f, hd_gsax=g, ev_gsax=h) for i, a, b, c, e, f, g, h in mp["gk"]}
G = json.load(open("out/goalies.json"))
for r in G["rows"]: r.update(gk.get(r["player_id"], {}))
SRC = {"label": "Source", "value": f"MoneyPuck.com season summaries (skaters.csv, goalies.csv, regular season {lab[S0 - 2]} to {lab[S0]}), downloaded {d['gen'][:10]}; expected goals = MoneyPuck model."}
meta = lambda: [SRC, {"label": "build_adv.py", "value": CODE, "type": "code", "lang": "python"}, {"label": "Input", "value": "mp.json (MoneyPuck, filtered to Finnish players in the browser)"}]
json.dump({"rows": adv, "meta": meta()}, open("out/advanced.json", "w"), ensure_ascii=False)
json.dump({"rows": trend, "meta": meta()}, open("out/trend.json", "w"), ensure_ascii=False)
G["meta"].append(SRC); json.dump(G, open("out/goalies.json", "w"), ensure_ascii=False)
print(len(adv), len(trend), sum(1 for r in G["rows"] if "gsax" in r))
