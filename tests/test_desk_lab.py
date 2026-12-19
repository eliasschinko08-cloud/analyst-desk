"""Tests Backtest-Labor, Ordervorschau, Instrumente (07.12.2026)."""
import json

import numpy as np
import pandas as pd
import pytest

from tools import desk_backtest as BT
from tools import desk_order as O
from tools import desk_instruments as I


def _px(close, start="2020-01-01", vol=1_000_000):
    idx = pd.bdate_range(start, periods=len(close))
    c = np.asarray(close, float)
    return pd.DataFrame({"open": c, "high": c, "low": c, "close": c, "volume": vol}, index=idx)


def test_rsi_wilder_bounds():
    r = BT.wilder_rsi(np.r_[np.linspace(100, 110, 10), np.linspace(110, 100, 10)], 2)
    assert np.isnan(r[:2]).all()
    assert r[9] > 90 and r[-1] < 10


def test_trades_no_lookahead_entry_next_open():
    px = _px([10, 10, 10, 11, 12, 13])
    px["open"] = [9, 9.5, 10, 10.5, 11.5, 12.5]
    sig = np.array([False, True, False, False, False, False])
    tr = BT.trades_from_signals("X", px, sig, lambda j, k: k >= 3, 10)
    assert len(tr) == 1
    t = tr[0]
    assert t.entry_date == px.index[2] and t.entry == 10      # Signal Schluss Tag 1 → Eröffnung Tag 2
    assert t.exit_date == px.index[4] and t.exit == 11.5      # Ausstiegssignal Schluss Tag 3 → Eröffnung Tag 4


def test_open_trade_at_data_end_not_counted():
    px = _px([10, 10, 10])
    tr = BT.trades_from_signals("X", px, np.array([False, True, False]), lambda j, k: False, 10)
    assert tr == []


def test_tom_dates():
    idx = pd.bdate_range("2021-01-25", "2021-02-10")
    px = pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1}, index=idx)
    tr = BT.strat_tom("SPY", px)
    assert len(tr) == 1
    assert tr[0].entry_date == pd.Timestamp("2021-01-29") and tr[0].exit_date == pd.Timestamp("2021-02-03")


def test_costs_match_konzept_for_liquid():
    assert abs(BT.cost_round(1e9) - 0.004) < 1e-3          # KONZEPT: 0,40 % je Runde
    assert BT.cost_round(1e6) > BT.cost_round(1e9)
    assert abs(BT.cost_round(1e9, 1.5) - 1.5 * BT.cost_round(1e9)) < 1e-12


def test_verdict_requires_all():
    good = {"trades": 50, "avg": 0.01, "pf": 1.5, "groesster_anteil": 0.1}
    u, why = BT.verdict(good, {"pf": 1.3}, {"avg": 0.005}, 0.002)
    assert u == "bestanden" and not why
    u, why = BT.verdict({**good, "trades": 10}, {"pf": 1.3}, {"avg": 0.005}, 0.002)
    assert u == "nicht bestanden"
    u, _ = BT.verdict(good, {"pf": 1.05}, {"avg": 0.005}, 0.002)
    assert u == "nicht bestanden"
    u, _ = BT.verdict(good, {"pf": 1.3}, {"avg": -0.005}, 0.002)
    assert u == "nicht bestanden"


def test_variant_log_append_only_and_dedup(tmp_path):
    p = tmp_path / "v.csv"
    row = {"zeit": "x", "id": "B1", "strategie": "a", "params": "{}", "daten": "h", "n_is": 1, "pf_is": 1,
           "n_oos": 1, "pf_oos": 1, "pf_oos_15": 1, "urteil": "u"}
    assert BT.log_variant(row, p) == 1
    assert BT.log_variant(row, p) == 1
    assert len(pd.read_csv(p)) == 1
    assert BT.log_variant({**row, "params": '{"x": 1}'}, p) == 2


def test_hmm_flags_high_vol():
    rng = np.random.default_rng(1)
    r = np.r_[rng.normal(0, 0.005, 600), rng.normal(0, 0.03, 100)]
    close = pd.Series(100 * np.exp(np.cumsum(r)), index=pd.bdate_range("2018-01-01", periods=700))
    p = BT.high_vol_prob(close)
    assert p.iloc[:500].isna().all() or p.iloc[:250].isna().all()
    late = p.dropna()
    assert len(late) and late.iloc[-30:].mean() > 0.5


def test_isin_check():
    assert O.isin_valid("US0378331005")        # Beispiel aus der offiziellen Scalable-CLI-Doku
    assert not O.isin_valid("US0378331006")
    assert not O.isin_valid("")


CFG = {"handelsplatz_standard": "gettex", "gebuehr_je_order_eur": {"gettex": 0.99, "Xetra": 1.99},
       "spread_je_seite": {"hoch": 0.0005, "mittel": 0.001, "niedrig": 0.002}, "risiko_je_idee": 0.0075,
       "max_position": 0.15, "kapital_eur": 10000, "limit_puffer": 0.005, "stand": "2026-12-07", "bestaetigt": False}


def test_order_preview_sizing_and_no_confirm():
    p = O.order_preview("SAP.DE", 200.0, 0.06, 0.10, isin="DE0007164600", turnover=1e9, cfg=CFG)
    assert p["stueck"] == int(1250 // 201.0)                  # 75 € ÷ 6 % = 1.250 €
    assert p["cli_vorschau"].startswith("sc broker trade buy --isin DE0007164600")
    s = json.dumps(p)
    assert "--confirm" not in s
    assert "nichts ausgeführt" in p["uebergabe"]
    assert p["verlust_bis_stop_eur"] > 0
    # Positionsdeckel 15 %
    p2 = O.order_preview("X.DE", 10.0, 0.01, 0.02, isin="DE0007164600", turnover=1e9, cfg=CFG)
    assert p2["gegenwert_eur"] <= 1500


def test_order_preview_missing_isin_no_cli_and_usd_needs_fx():
    p = O.order_preview("AAPL", 200.0, 0.05, 0.1, currency="USD", fx_usd_per_eur=1.1, cfg=CFG)
    assert p["cli_vorschau"] is None and any("ISIN" in x for x in p["offene_fragen"])
    with pytest.raises(ValueError):
        O.order_preview("AAPL", 200.0, 0.05, 0.1, currency="USD", cfg=CFG)


def test_broker_cfg_rejects_secrets(tmp_path):
    p = tmp_path / "b.json"
    p.write_text(json.dumps({"api_token": "x"}))
    with pytest.raises(ValueError):
        O.load_cfg(p)
    O.load_cfg()                                              # echte Datei ist sauber


def test_instruments_classes_and_coverage(tmp_path):
    u = tmp_path / "u.csv"
    u.write_text("ticker,name,sector,industry,markt,status,isin\nSAP.DE,SAP,Technologie,Software,XETRA,aktiv,\n"
                 "SPY,SPDR,ETF,Index,US-ETF,aktiv,\nA3G,BTC,Krypto,Bitcoin,KRYPTO-ETP,pruefen,X\n")
    pdir = tmp_path / "p"; pdir.mkdir()
    pd.DataFrame({"date": ["2026-12-04"], "close": [100.0], "volume": [1_000_000]}).to_csv(pdir / "SAP.DE.csv", index=False)
    h = tmp_path / "h.csv"
    h.write_text("ticker,isin,status,geprueft_am,quelle,handelsplaetze,notiz\nSAP.DE,DE0007164600,bestätigt,2026-12-07,App,gettex,\n")
    df = I.build(u, pdir, h).set_index("ticker")
    assert df.loc["SAP.DE", "klasse"] == "Aktie" and df.loc["SAP.DE", "region"] == "Deutschland"
    assert df.loc["SAP.DE", "liquiditaet"] == "mittel" and df.loc["SAP.DE", "scalable"] == "bestätigt"
    assert df.loc["SPY", "klasse"] == "ETF" and df.loc["SPY", "scalable"] == "angenommen"   # 19.12.2026: US/DE/EU/ETF angenommen
    assert df.loc["A3G", "klasse"].startswith("ETP") and df.loc["A3G", "scalable"] == "unbestätigt"
    cv = I.coverage(df.reset_index())
    assert cv["luecken"]["ohne_kurse"] == ["SPY", "A3G"]
    assert "nicht den gesamten" in cv["hinweis"]


def test_feed_first_seen_and_new(tmp_path, monkeypatch):
    from tools import desk_feed as F
    d = tmp_path / "data"; (d / "insider").mkdir(parents=True)
    pd.DataFrame({"ticker": ["AAPL"], "accepted_utc": ["2026-12-01T21:00:00Z"], "form": ["8-K"], "items": ["2.02"],
                  "url": ["u1"]}).to_csv(d / "earnings_8k.csv", index=False)
    monkeypatch.setattr(F, "DATA", d)
    seen = tmp_path / "seen.csv"
    now = pd.Timestamp("2026-12-07T10:00Z")
    a = F.feed(30, seen, now)
    assert a[0]["erstmals_gesehen"] == "bestand" and not a[0]["neu"]
    pd.concat([pd.read_csv(d / "earnings_8k.csv"),
               pd.DataFrame({"ticker": ["MSFT"], "accepted_utc": ["2026-12-07T09:00:00Z"], "form": ["8-K"],
                             "items": ["2.02"], "url": ["u2"]})]).to_csv(d / "earnings_8k.csv", index=False)
    b = {x["ticker"]: x for x in F.feed(30, seen, now + pd.Timedelta(hours=1))}
    assert b["MSFT"]["neu"] and b["MSFT"]["erstmals_gesehen"] == "2026-12-07T11:00Z"
    assert not b["AAPL"]["neu"]
    c = {x["ticker"]: x for x in F.feed(30, seen, now + pd.Timedelta(days=2))}
    assert not c["MSFT"]["neu"] and c["MSFT"]["erstmals_gesehen"] == "2026-12-07T11:00Z"   # bleibt erhalten
    assert len(pd.read_csv(seen)) == 2


def test_curve_exposure_capped():
    d = pd.Timestamp("2022-01-03")
    tr = [BT.Trade(f"T{i}", d, d + pd.Timedelta(days=5), 100.0, 90.0, 5, 1e9) for i in range(40)]
    c = BT.daily_curve(tr)
    assert c.iloc[-1] > 0.85            # 40 gleichzeitige −10 %-Trades → höchstens ≈ −10,4 % (nicht −40 %)


def test_clean_json():
    assert json.dumps(BT.clean({"a": float("nan"), "b": [float("inf"), np.float64(1.5)], "c": np.int64(2)}),
                      allow_nan=False) == '{"a": null, "b": [null, 1.5], "c": 2}'
