import pandas as pd

from tools import desk_push as P


def test_neue_und_markieren(tmp_path):
    s = tmp_path / "signals.csv"
    pd.DataFrame([{"id": "D-1", "ticker": "AAA", "name": "A Inc", "direction": "long", "stop_pct": 0.06, "target_pct": 0.1, "max_days": 20},
                  {"id": "D-2", "ticker": "BBB", "name": "B Inc", "direction": "short", "stop_pct": 0.05, "target_pct": 0.08, "max_days": 10},
                  {"id": "D-3", "ticker": "CCC", "name": "C", "direction": "watch", "stop_pct": 0, "target_pct": 0, "max_days": 0}]).to_csv(s, index=False)
    g = tmp_path / "gemeldet.csv"
    rows = P.neue(s, g)
    assert [r["id"] for r in rows] == ["D-1", "D-2"]
    assert "AAA LONG" in P.text(rows[0]) and "Stop −6 %" in P.text(rows[0]) and "Ziel +10 %" in P.text(rows[0])
    t = P.text(rows[1])
    assert "BBB SHORT" in t and "Stop +5 %" in t and "Turbo Short" in t and len(t) <= 200
    P.markieren(["D-1"], g)
    assert [r["id"] for r in P.neue(s, g)] == ["D-2"]
