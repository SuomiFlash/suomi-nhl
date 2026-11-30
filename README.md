# Suomi NHL – daily dashboard of Finnish NHL players

Every morning GitHub runs `scripts/collect.py`, which pulls last night's games, rosters, season stats,
game logs and NHL EDGE tracking from the NHL public API (api-web.nhle.com) and expected-goals data from
MoneyPuck.com. The build scripts turn that into two static pages published with GitHub Pages:

* `/` – Finnish version
* `/en/` – English version

No server, no API keys, no Claude needed. Run it by hand any time: **Actions → Update dashboard → Run workflow**.

Files: `scripts/` (data + build), `page/` (dashboard layout and charts), `.github/workflows/update.yml` (schedule).
Data © NHL and MoneyPuck.com; for personal, non-commercial use.
