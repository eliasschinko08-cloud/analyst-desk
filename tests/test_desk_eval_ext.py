"""Tests für den Evaluations-Ausbau 06.12.2026 (desk_stats, desk_dq, SUE, Aktienzahl, Schnappschuss)."""
import numpy as np
import pandas as pd

from tools import desk_dq as DQ
from tools import desk_sources as SRC
from tools import desk_stats as ST


def test_bootstrap_and_needed_n():
    assert ST.bootstrap(np.array([0.01, 0.02]))["n"] == 2 and "mittel" not in ST.bootstrap(np.array([0.01, 0.02]))
    b = ST.bootstrap(np.array([0.02, 0.03, 0.01, 0.04, 0.02]))
    assert b["ci90_unten"] > 0 and b["p_mittel_gt_0"] == 1.0
    # (1.645+0.8416)·0.06/0.005 = 29.84 → 891
    assert ST.needed_n(0.06) == 891 and ST.needed_n(0) == 0


def test_log_regime_once_per_day(tmp_path):
    p = tmp_path / "regime_log.csv"
    r = {"ampel": "gelb", "punkte": [{"name": "VIX", "wert": 18.0}]}
    assert ST.log_regime(r, p, today="2026-12-06") is True
    assert ST.log_regime(r, p, today="2026-12-06") is False
    assert ST.log_regime({"ampel": "rot", "punkte": []}, p, today="2026-12-07") is True
    d = pd.read_csv(p)
    assert d["datum"].tolist() == ["2026-12-06", "2026-12-07"]
    got = ST.regime_at(pd.Series(["2026-12-05", "2026-12-06", "2026-12-10"]), p).tolist()
    assert pd.isna(got[0]) and got[1:] == ["gelb", "rot"]


def test_beta_synthetic():
    rng = np.random.default_rng(1)
    dates = pd.bdate_range("2026-01-01", periods=200).date
    m = rng.normal(0, 0.01, 200)
    spy = pd.DataFrame({"date": dates, "close": 100 * np.cumprod(1 + m)})
    px = pd.DataFrame({"date": dates, "close": 50 * np.cumprod(1 + 1.5 * m + rng.normal(0, 0.002, 200))})
    b = ST.beta(px, spy, dates[150])
    assert 1.35 < b < 1.65
    assert np.isnan(ST.beta(px, spy, dates[20]))       # zu wenig Vorlauf


def test_sue_seasonal_random_walk():
    idx = pd.to_datetime(["2023-03-31", "2023-06-30", "2023-09-30", "2023-12-31", "2024-03-31", "2024-06-30",
                          "2024-09-30", "2024-12-31", "2025-03-31", "2025-06-30"])
    eps = pd.Series([1.0, 1.0, 1.0, 1.0, 1.1, 1.0, 1.1, 1.0, 1.2, 1.5], index=idx)
    # Vorjahresdifferenzen: 0.1, 0, 0.1, 0, 0.1(25Q1), 0.5(25Q2); Streuung der ersten 5 = 0.0548
    v = SRC.sue(eps)
    assert abs(v - 0.5 / np.std([0.1, 0, 0.1, 0, 0.1], ddof=1)) < 1e-9
    assert SRC.sue(eps.iloc[:6]) is None                 # zu wenig Historie


def test_shares_change_and_split():
    def facts(vals):
        return {"dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [
            {"end": e, "val": v} for e, v in vals]}}}}
    n, chg, d = SRC.shares_change(facts([("2025-10-20", 1000), ("2026-10-20", 950)]))
    assert n == 950 and abs(chg + 0.05) < 1e-12 and d == "2026-10-20"
    assert SRC.shares_change(facts([("2025-10-20", 100), ("2026-10-20", 1000)]))[1] is None   # Split 10:1


def test_dq_prices(tmp_path):
    b = tmp_path / "prices"
    b.mkdir()
    dates = pd.bdate_range("2026-11-02", periods=10).strftime("%Y-%m-%d")
    pd.DataFrame({"date": dates, "open": 10, "high": 11, "low": 9, "close": 10}).to_csv(b / "SPY.csv", index=False)
    x = pd.DataFrame({"date": dates[:8], "open": 10.0, "high": 11.0, "low": 9.0, "close": 10.0})
    x.loc[3, "low"] = 10.5                                   # Tief über Schluss
    x.loc[5, "close"] = 14.0                                 # +40 %
    pd.concat([x, x.iloc[[1]]]).to_csv(b / "AAA.csv", index=False)
    t = " | ".join(f"{f['stufe']}:{f['text']}" for f in DQ.check_prices(b))
    assert "doppelt" in t and "OHLC" in t and "Tagesbewegung" in t


def test_parse_yahoo_drops_running_day_and_nulls():
    ts = [int(pd.Timestamp(f"2026-12-0{d} 14:30", tz="UTC").timestamp()) for d in (2, 3, 4)]
    j = {"chart": {"result": [{"meta": {"exchangeTimezoneName": "America/New_York",
                                         "currentTradingPeriod": {"regular": {"end": 4102444800}}},   # Jahr 2100 → läuft noch
                                "timestamp": ts,
                                "indicators": {"quote": [{"open": [10, None, 12], "high": [11, None, 13], "low": [9, None, 11],
                                                          "close": [10.5, None, 12.5], "volume": [100, None, 300]}]}}]}}
    d = SRC.parse_yahoo(j, today="2026-12-04")
    assert d["date"].tolist() == ["2026-12-02"]          # 03.12. leer, 04.12. = laufender Tag
    j["chart"]["result"][0]["meta"]["currentTradingPeriod"]["regular"]["end"] = 1
    assert SRC.parse_yahoo(j, today="2026-12-04")["date"].tolist() == ["2026-12-02", "2026-12-04"]


def test_agree():
    a = pd.DataFrame({"date": ["2026-12-01", "2026-12-02"], "close": [100.0, 200.0]})
    b = pd.DataFrame({"date": ["2026-12-02", "2026-12-03"], "close": [202.0, 1.0]})
    assert abs(SRC._agree(a, b) - 0.01) < 1e-12
    assert SRC._agree(a, b.assign(date=["2027-01-01", "2027-01-02"])) is None
