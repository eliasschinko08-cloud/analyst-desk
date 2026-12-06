# Analyst-Desk

Ein Team aus Analysten (Claude-Sitzungen) analysiert täglich Märkte, Nachrichten, Quartalszahlen, Flows und Studien und
veröffentlicht daraus 0–3 Swing-Ideen für echte Aktien/ETFs bei Scalable Capital – als **Vorwärtstest** mit fester Annahme-Regel.

- Regeln: `docs/desk/KONZEPT.md` · Organisation & Aufbauplan: `docs/desk/FIRMA.md` · Ablauf: `desk/README.md`
- Ideen `desk/signals.csv` · Prognosen `desk/forecasts.csv` · Schattenbuch `desk/shadow.csv` · Watchlist `desk/watchlist.md`
- Journale `desk/journal/` · Akten `desk/coverage/` · Research `desk/research/` · Kalender `desk/kalender.md`
- Werkzeuge: `python -m tools.desk_check` (Compliance), `python -m tools.desk_eval` (Auswertung), `python -m tools.desk_app` (App-Daten)
- Web-App: `app/desk/` → Artifact https://claude.ai/artifact/DTifeZEKsLKBjswzkm2Tqk
- Tests: `python -m pytest -q tests`
