import pandas as pd

from tools import desk_data as DD


def _old(n=30, c=100.0):
    d = pd.bdate_range("2026-10-01", periods=n).strftime("%Y-%m-%d")
    return pd.DataFrame({"date": d, "open": c, "high": c + 1, "low": c - 1, "close": c})


def test_plausible_rejects_wide_range_and_logs(tmp_path):
    log = tmp_path / "abg.csv"
    add = pd.DataFrame([
        {"date": "2026-12-07", "open": 100, "high": 101, "low": 90, "close": 100},     # Spanne 11 > 4 × ATR 2
        {"date": "2026-12-08", "open": 100, "high": 102, "low": 99, "close": 101},     # normal
        {"date": "2026-12-09", "open": 100, "high": 99, "low": 98, "close": 101},      # Hoch unter Schluss
    ])
    out = DD.plausible("SPY", _old(), add, path=log)
    assert list(out["date"]) == ["2026-12-08"]
    g = pd.read_csv(log)
    assert len(g) == 2 and g["ticker"].eq("SPY").all()


def test_merge_without_check_keeps_everything(tmp_path):
    _old().to_csv(tmp_path / "X.csv", index=False)
    add = pd.DataFrame([{"date": "2026-12-07", "open": 100, "high": 101, "low": 80, "close": 100}])
    n, _ = DD.merge("X", add, base=tmp_path)
    assert n == 1


def test_correct_day_requires_matching_close(tmp_path):
    import pytest
    _old().to_csv(tmp_path / "X.csv", index=False)
    log = tmp_path / "k.csv"
    d0 = _old()["date"].iloc[-1]
    e = DD.correct_day("X", d0, {"open": 100, "high": 100.5, "low": 99.5, "close": 100.05}, "test", "test",
                       base=tmp_path, log_path=log)
    assert e["alt_high"] == 101 and pd.read_csv(tmp_path / "X.csv").iloc[-1]["high"] == 100.5
    with pytest.raises(ValueError):
        DD.correct_day("X", d0, {"open": 1, "high": 1, "low": 1, "close": 90}, "t", "t", base=tmp_path, log_path=log)
    assert len(pd.read_csv(log)) == 1
