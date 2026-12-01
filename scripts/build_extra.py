"""Game sheets (every goal, assists, team stats) and full NHL standings -> out/gamedetail.json, out/league.json."""
import json, os
CODE = open(__file__).read()
x = json.load(open("raw/extra.json")) if os.path.exists("raw/extra.json") else {"detail": [], "league": []}
src = [{"label": "Source", "value": "NHL public API: gamecenter/<id>/landing (goals, assists, three stars), /boxscore (player lines), /right-rail (score and shots by period, team stats); standings/now."},
       {"label": "build_extra.py", "value": CODE, "type": "code", "lang": "python"}]
json.dump({"rows": x["detail"], "meta": src}, open("out/gamedetail.json", "w"), ensure_ascii=False)
json.dump({"rows": x["league"], "meta": src}, open("out/league.json", "w"), ensure_ascii=False)
print("game sheets", len(x["detail"]), "standings", len(x["league"]))
