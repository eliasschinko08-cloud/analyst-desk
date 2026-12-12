import pandas as pd

from tools import desk_data as DD
from tools import desk_sources as S


class _R:
    def __init__(self, code, j=None):
        self.status_code, self._j = code, j

    def json(self):
        return self._j


def test_tiingo_ersatz_wenn_yahoo_drosselt(tmp_path, monkeypatch):
    monkeypatch.setattr(DD, "log", lambda *a, **k: None)
    monkeypatch.setattr(S, "KURSQUELLEN", tmp_path / "kq.csv")
    d = pd.bdate_range("2026-10-01", periods=40)
    pd.DataFrame({"date": d[:-1].strftime("%Y-%m-%d"), "open": 10.0, "high": 10.2, "low": 9.8, "close": 10.0, "volume": 1}).to_csv(tmp_path / "AAPL.csv", index=False)
    last = d[-1].strftime("%Y-%m-%d")

    def get(u):
        if "tiingo" in u:
            return _R(200, [{"date": last + "T00:00:00.000Z", "open": 10.0, "high": 10.3, "low": 9.9, "close": 10.1, "volume": 5}])
        return _R(429)
    st = S.fetch_prices(["AAPL"], base=tmp_path, pause=0, budget_s=5, runde2_wait=0, get=get)
    assert st["AAPL"].endswith("Tiingo") and pd.read_csv(tmp_path / "AAPL.csv")["date"].iloc[-1] == last
