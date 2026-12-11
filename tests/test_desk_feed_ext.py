import pandas as pd

from tools import desk_app, desk_feed as F


def test_ampel_takes_last_line():
    t = "Markt-Ampel: **ROT-GELB**\n...\n# Abend\nMarkt-Ampel: **ROT** (verschärft)\n"
    assert desk_app.ampel(t) == "ROT"


def test_feed_uses_prior_first_seen(tmp_path, monkeypatch):
    now = pd.Timestamp("2026-12-11T10:00:00Z")
    items = [{"key": "CB|x", "art": "Notenbank (Fed)", "ticker": None, "veroeffentlicht": "2026-12-09T19:00:00Z",
              "quelle": "Fed", "url": "u", "text": "t", "gesehen_vorher": "2026-12-09T21:45Z"},
             {"key": "GD|y", "art": "Schlagzeile (GDELT, Konflikt)", "ticker": None, "veroeffentlicht": "2026-12-11T08:00:00Z",
              "quelle": "GDELT", "url": "v", "text": "s"}]
    monkeypatch.setattr(F, "_items", lambda days, today: [dict(i) for i in items])
    seen = tmp_path / "seen.csv"
    pd.DataFrame([{"key": "OLD", "erstmals_gesehen": "bestand"}]).to_csv(seen, index=False)
    out = {i["key"]: i for i in F.feed(seen=seen, now=now)}
    assert out["CB|x"]["erstmals_gesehen"] == "2026-12-09T21:45Z" and out["CB|x"]["neu"] is False
    assert out["GD|y"]["erstmals_gesehen"] == "2026-12-11T10:00Z" and out["GD|y"]["neu"] is True
    assert "gesehen_vorher" not in out["CB|x"]
