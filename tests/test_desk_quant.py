import numpy as np
import pandas as pd

from tools import desk_data as DD
from tools import desk_quant as Q
from tools import desk_sources as SRC


def _px(n=300, seed=1, drift=0.0):
    rng = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(rng.normal(drift, 0.015, n)))
    d = pd.bdate_range("2025-01-01", periods=n).strftime("%Y-%m-%d")
    return pd.DataFrame({"date": d, "open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 1e6})


def test_features_and_short_history():
    f = Q.features(_px(120), _px(120, seed=2))
    assert f["tage"] == 120 and np.isnan(f["sma200"]) and f["ueber_sma200"] is None
    assert f["ueber_sma50"] in (True, False) and 0 < f["atr_pct"] < 0.1 and np.isfinite(f["rs_3m"])


def test_base_rate_uses_only_past_and_is_probability():
    px = _px(300)
    cut = px["date"].iloc[200]
    a = Q.base_rate(px, 0.05, 0.08, 20, before=cut)
    b = Q.base_rate(px.iloc[:200], 0.05, 0.08, 20)
    assert a["n_emp"] == b["n_emp"] and a["p_emp"] == b["p_emp"]          # nichts nach dem Stichtag
    assert 0 <= a["p_basis"] <= 1 and 0 <= a["p_sim"] <= 1


def test_base_rate_symmetry_driftless():
    # Symmetrisches Stop/Ziel ohne Drift → Simulation nahe 50 % (Stop gewinnt am selben Tag → etwas darunter)
    r = Q.base_rate(_px(400, seed=3), 0.05, 0.05, 30)
    assert 0.35 < r["p_sim"] < 0.55


def test_suggest_levels_breakeven():
    lv = Q.suggest_levels(_px(200))
    assert lv["target_pct"] > lv["stop_pct"] and 0.3 < lv["breakeven_p"] < 0.5


def test_parse_av_csv_and_mcp_json(tmp_path):
    csv = "timestamp,open,high,low,close,volume\r\n2026-12-04,2,3,1,2.5,100\r\n2026-12-03,1,2,1,1.5,90\r\n"
    d = DD.parse_av(csv)
    assert list(d["date"]) == ["2026-12-03", "2026-12-04"] and d["volume"].iloc[1] == 100
    d2 = DD.parse_av('{"result": "' + csv.replace("\r\n", "\\r\\n") + '"}')
    assert d2.equals(d)


def test_merge_keeps_existing_rows(tmp_path):
    old = pd.DataFrame({"date": ["2026-12-03"], "open": [9.0], "high": [9.0], "low": [9.0], "close": [9.0]})
    old.to_csv(tmp_path / "X.csv", index=False)
    new = DD.parse_av("timestamp,open,high,low,close,volume\n2026-12-04,2,3,1,2.5,100\n2026-12-03,1,2,1,1.5,90\n")
    n, tot = DD.merge("X", new, tmp_path)
    out = pd.read_csv(tmp_path / "X.csv")
    assert (n, tot) == (1, 2) and out.loc[0, "close"] == 9.0 and out.loc[0, "volume"] == 90   # Kurs bleibt, Volumen ergänzt


FORM4 = """<?xml version="1.0"?><ownershipDocument><issuer><issuerCik>0000012345</issuerCik></issuer>
<reportingOwner><reportingOwnerId><rptOwnerName>Doe Jane</rptOwnerName></reportingOwnerId>
<reportingOwnerRelationship><isOfficer>1</isOfficer><officerTitle>Chief Executive Officer</officerTitle></reportingOwnerRelationship></reportingOwner>
<nonDerivativeTable><nonDerivativeTransaction><transactionDate><value>2026-11-20</value></transactionDate>
<transactionCoding><transactionCode>P</transactionCode></transactionCoding><transactionAmounts>
<transactionShares><value>1000</value></transactionShares><transactionPricePerShare><value>50.5</value></transactionPricePerShare>
<transactionAcquiredDisposedCode><value>A</value></transactionAcquiredDisposedCode></transactionAmounts></nonDerivativeTransaction></nonDerivativeTable></ownershipDocument>"""


def test_parse_form4_and_cluster(tmp_path):
    t = SRC.parse_form4(FORM4)[0]
    assert t["code"] == "P" and t["value_usd"] == 50500 and t["issuer_cik"] == "12345" and "Chief Executive" in t["role"]
    rows = [{"ticker": "AAA", "filed": "2026-11-21", "trade_date": "2026-11-20", "code": "P", "ad": "A", "value_usd": 5e4,
             "insider": n, "role": "Director", "shares": 1, "price": 1} for n in ("A", "B")]
    pd.DataFrame(rows).to_csv(tmp_path / "f.csv", index=False)
    s = Q.insider_summary(tmp_path / "f.csv", asof="2026-12-01").set_index("ticker")
    assert bool(s.loc["AAA", "cluster"]) and s.loc["AAA", "kaeufer"] == 2


def test_quarterly_q4_derived():
    def fact(s, e, v):
        return {"start": s, "end": e, "val": v, "filed": e, "form": "10-Q"}
    units = [fact("2025-01-01", "2025-03-31", 10), fact("2025-04-01", "2025-06-30", 11), fact("2025-07-01", "2025-09-30", 12),
             fact("2025-01-01", "2025-12-31", 50)]
    facts = {"us-gaap": {"Revenues": {"units": {"USD": units}}}}
    q = SRC._quarterly(facts, ["Revenues"])
    assert q.iloc[-1] == 17 and str(q.index[-1].date()) == "2025-12-31"


def test_radar_snapshot_once_per_day_and_append_only(tmp_path, monkeypatch):
    rows = [{"ticker": t, "name": t, "sektor": "X", "markt": "US", "score": sc, "begruendung": "b", "sperre": sp,
             "tage": 100, "vorschlag_stop_pct": 0.06, "vorschlag_target_pct": 0.1, "vorschlag_p_basis": 0.33}
            for t, sc, sp in (("AAA", 0.9, ""), ("BBB", 0.8, "Zahlen 2026-12-10"), ("CCC", 0.5, ""), ("DDD", 0.7, ""))]
    monkeypatch.setattr(Q, "radar", lambda prices=None: pd.DataFrame(rows))
    log = tmp_path / "radar_log.csv"
    ids = Q.radar_snapshot(log, now="2026-12-07T12:00:00Z")
    assert ids == ["R-20261207-1", "R-20261207-2"]                      # gesperrt und Punkte < 0,6 fallen raus
    assert Q.radar_snapshot(log, now="2026-12-07T18:00:00Z") == []       # ein Lauf je Tag
    assert Q.radar_snapshot(log, now="2026-12-08T12:00:00Z") == []       # AAA/DDD noch offen → kein Doppel
    d = pd.read_csv(log)
    from tools import desk_check as C
    assert list(d.columns) == C.COLS and len(d) == 2


def test_reaction_day_before_and_after_open():
    import datetime as dt
    days = [dt.date(2026, 12, d) for d in (1, 2, 3, 4, 7)]
    assert Q.reaction_day("2026-12-03T12:00:00Z", days) == 2      # 07:00 New York → selber Tag
    assert Q.reaction_day("2026-12-03T21:10:00Z", days) == 3      # nach Schluss → nächster Handelstag
    assert Q.reaction_day("2026-12-04T21:10:00Z", days) == 4      # Freitag abends → Montag


def test_calibration_bands():
    lab = pd.DataFrame({"p_analyst": [0.25, 0.35, 0.35, 0.55], "p_basis": [0.3] * 4, "ziel": [0, 1, 0, 1]})
    c = Q.calibration(lab)
    a = c[c["quelle"] == "Analysten"].set_index("band")
    assert a.loc["30%–40%", "n"] == 2 and a.loc["30%–40%", "trefferquote"] == 0.5


def test_next_earnings_same_quarter_last_year(tmp_path):
    ev = pd.DataFrame({"ticker": "AAA", "form": "8-K", "url": list("abcd"),
                       "accepted_utc": ["2025-10-20T20:00:00Z", "2026-01-25T20:00:00Z", "2026-04-20T20:00:00Z",
                                        "2026-10-19T20:00:00Z"]})
    p = tmp_path / "e.csv"
    ev.to_csv(p, index=False)
    assert Q.next_earnings_estimate(p, today="2026-12-06")["AAA"] == "2027-01-24"   # Q4 wie im Vorjahr, nicht +91 Tage


def test_insider_sammelkauf_zaehlt_nicht(tmp_path):
    rows = [{"ticker": "TSM", "filed": "2026-12-08", "trade_date": "2026-12-07", "code": "P", "ad": "A", "value_usd": 4e3,
             "insider": f"VP{i}", "role": "VP", "shares": 50, "price": 70.14} for i in range(6)]
    rows.append({"ticker": "TSM", "filed": "2026-12-08", "trade_date": "2026-12-05", "code": "P", "ad": "A", "value_usd": 2e5,
                 "insider": "CEO X", "role": "Chief Executive Officer", "shares": 1000, "price": 200.0})
    pd.DataFrame(rows).to_csv(tmp_path / "f.csv", index=False)
    s = Q.insider_summary(tmp_path / "f.csv", asof="2026-12-10").set_index("ticker")
    assert s.loc["TSM", "kaeufe"] == 1 and not bool(s.loc["TSM", "cluster"])
