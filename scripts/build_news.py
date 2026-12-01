"""News, rumours, injuries and roster moves for Finnish players -> out/news.json."""
import json, os
CODE = open(__file__).read()
n = json.load(open("raw/news.json")) if os.path.exists("raw/news.json") else {"injuries": [], "moves": [], "news": []}
rows = n["injuries"] + n["moves"] + n["news"] + n.get("today", []) + n.get("leaders", []) + n.get("trades", [])
meta = [{"label": "Source", "value": "NHL leaders: NHL API skater/goalie-stats-leaders (birth country from player pages). Today's games: NHL API score/<today>. Injuries and NHL trades: ESPN public injuries and transactions feeds. Roster moves: day-to-day changes in NHL rosters (NHL API). News and rumours: Google News search for Finnish players' names (English and Finnish), last 7 days."},
        {"label": "build_news.py", "value": CODE, "type": "code", "lang": "python"}]
json.dump({"rows": rows, "meta": meta}, open("out/news.json", "w"), ensure_ascii=False)
print("news rows", len(rows))
