import pandas as pd

from tools import desk_alarme as A


def _px(p, closes):
    d = pd.bdate_range("2026-09-01", periods=len(closes)).strftime("%Y-%m-%d")
    pd.DataFrame({"date": d, "open": closes, "high": [c + 1 for c in closes], "low": [c - 1 for c in closes],
                  "close": closes}).to_csv(p, index=False)


def test_watchlist_alarm(tmp_path):
    (tmp_path / "p").mkdir()
    _px(tmp_path / "p" / "AAA.csv", [50.0] * 59 + [61.0])
    r = tmp_path / "r.csv"
    pd.DataFrame([{"ticker": "AAA", "typ": "schluss_ueber", "wert": 60, "text": "über 60", "bis": "2099-01-01"},
                  {"ticker": "AAA", "typ": "schluss_unter", "wert": 40, "text": "unter 40", "bis": "2099-01-01"},
                  {"ticker": "AAA", "typ": "ueber_sma50", "wert": None, "text": "über 50T", "bis": "2099-01-01"},
                  {"ticker": "AAA", "typ": "schluss_ueber", "wert": 10, "text": "abgelaufen", "bis": "2020-01-01"}]).to_csv(r, index=False)
    a = A.watchlist(r, tmp_path / "p")
    assert [x["text"].split(" –")[0] for x in a] == ["über 60", "über 50T"]
