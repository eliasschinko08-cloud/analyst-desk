import datetime as dt

import numpy as np
import pandas as pd

from tools import desk_eval as D


def _px(opens, highs=None, lows=None, closes=None, start="2026-01-05"):
    n = len(opens)
    days = pd.bdate_range(start, periods=n).date
    return pd.DataFrame({"date": days, "open": opens, "high": highs or [o * 1.01 for o in opens],
                         "low": lows or [o * 0.99 for o in opens], "close": closes or opens})


def test_entry_day_before_and_after_cutoff():
    assert D.entry_day("2026-12-07T14:00:00Z") == dt.date(2026, 12, 7)    # 09:00 NY
    assert D.entry_day("2026-12-07T14:30:00Z") == dt.date(2026, 12, 8)    # 09:30 NY → nächster Tag


def test_stop_before_target_same_day():
    px = _px([100, 100, 100], highs=[100, 120, 100], lows=[100, 80, 100])
    i, why, r = D.simulate(px, 0, 0.05, 0.10, 3)
    assert why == "stop" and abs(r + 0.05) < 1e-12 and i == 1


def test_gap_through_stop_uses_open():
    px = _px([100, 90, 90])
    i, why, r = D.simulate(px, 0, 0.05, 0.10, 3)
    assert why == "stop_gap" and abs(r + 0.10) < 1e-12


def test_time_exit_and_open_when_not_enough_days():
    px = _px([100, 101, 102], closes=[100, 101, 103])
    _, why, r = D.simulate(px, 0, 0.5, 0.5, 3)
    assert why == "zeit" and abs(r - 0.03) < 1e-12
    assert D.simulate(px, 1, 0.5, 0.5, 5) is None


def test_run_end_to_end(tmp_path):
    prices = tmp_path / "p"
    prices.mkdir()
    n = 300
    base = 100 * np.cumprod(1 + np.full(n, 0.001))
    df = pd.DataFrame({"date": pd.bdate_range("2025-01-01", periods=n).date, "open": base, "high": base * 1.01,
                       "low": base * 0.99, "close": base})
    df.to_csv(prices / "SPY.csv", index=False)
    df.to_csv(prices / "ABC.csv", index=False)
    pub = pd.Timestamp(df["date"].iloc[280]).tz_localize("America/New_York") + pd.Timedelta(hours=8)
    sig = pd.DataFrame([{"id": "D1", "published_utc": pub.tz_convert("UTC").isoformat(), "ticker": "ABC", "name": "x",
                         "direction": "long", "stop_pct": 0.05, "target_pct": 0.5, "max_days": 5, "conviction": 2,
                         "category": "news", "thesis": "t", "sources": "s"}])
    sig.to_csv(tmp_path / "s.csv", index=False)
    res, s = D.run(tmp_path / "s.csv", prices)
    assert res["status"].iloc[0] == "closed" and s["abgeschlossen"] == 1
    assert abs(res["excess"].iloc[0] + D.COST) < 1e-3       # gleiche Kurse → Überrendite ≈ −Kosten
    assert "Zu früh" in D.verdict(s)


def test_position_size_rules():
    assert abs(D.position_eur(0.06) - 1250.0) < 1e-9      # 75 € Risiko / 6 % Stop
    assert abs(D.position_eur(0.02) - 1500.0) < 1e-9      # gedeckelt bei 15 %


def test_entry_day_xetra_cutoff():
    assert D.entry_day("2026-12-07T07:50:00Z", "XETRA") == dt.date(2026, 12, 7)   # 08:50 Berlin
    assert D.entry_day("2026-12-07T08:00:00Z", "XETRA") == dt.date(2026, 12, 7) + dt.timedelta(days=1)  # 09:00 Berlin


def test_run_xetra_uses_dax_benchmark_and_crypto_cost(tmp_path):
    prices = tmp_path / "p"
    prices.mkdir()
    n = 300
    base = 100 * np.cumprod(1 + np.full(n, 0.001))
    df = pd.DataFrame({"date": pd.bdate_range("2025-01-01", periods=n).date, "open": base, "high": base * 1.01,
                       "low": base * 0.99, "close": base})
    for f in ("EXS1.DE", "SAP.DE", "A3GPMN"):
        df.to_csv(prices / f"{f}.csv", index=False)
    pub = pd.Timestamp(df["date"].iloc[280]).tz_localize("Europe/Berlin") + pd.Timedelta(hours=7)
    rows = [{"id": i, "published_utc": pub.tz_convert("UTC").isoformat(), "ticker": t, "name": "x",
             "direction": "long", "stop_pct": 0.05, "target_pct": 0.5, "max_days": 5, "conviction": 2,
             "category": "news", "thesis": "t", "sources": "s"} for i, t in (("D1", "SAP.DE"), ("D2", "A3GPMN"))]
    pd.DataFrame(rows).to_csv(tmp_path / "s.csv", index=False)
    pd.DataFrame({"ticker": ["SAP.DE", "A3GPMN"], "markt": ["XETRA", "KRYPTO-ETP"]}).to_csv(tmp_path / "u.csv", index=False)
    res, _ = D.run(tmp_path / "s.csv", prices, universe=tmp_path / "u.csv")
    sap, btc = res.iloc[0], res.iloc[1]
    assert sap["status"] == "closed" and sap["entry"] == df["date"].iloc[280]
    assert abs(sap["excess"] + D.COST) < 1e-3                # gleiche Kurse wie Maßstab → ≈ −Kosten
    assert btc["status"] == "closed" and np.isnan(btc["spy"]) and btc["cost"] == 0.02
