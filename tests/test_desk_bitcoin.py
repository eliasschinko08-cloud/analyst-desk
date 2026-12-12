import pandas as pd

from tools import desk_bitcoin as B


def _w(p, rows):
    pd.DataFrame(rows, columns=["date", "open", "high", "low", "close", "volume"]).to_csv(p, index=False)


def test_b1_b4(tmp_path):
    p = tmp_path / "b.csv"
    _w(p, [["2026-12-09", 0, 0, 46000, 50400, 0], ["2026-12-10", 0, 0, 42000, 47000, 0], ["2026-12-11", 0, 0, 43000, 48000, 0],
           ["2026-12-12", 0, 0, 44000, 49000, 0], ["2026-12-13", 0, 0, 45000, 51000, 0]])
    s = B.status(p)
    assert s["b1"] and s["b4"] and s["erfuellt"] == 2
    _w(p, [["2026-12-10", 0, 0, 41000, 47000, 0], ["2026-12-11", 0, 0, 43000, 48000, 0]])
    s = B.status(p)
    assert not s["b1"] and "unter 41.700" in s["b1_text"] and not s["b4"]
