import numpy as np
import pandas as pd

from tools import desk_b9 as B


def _px(path, closes, jump_at=None):
    d = pd.bdate_range("2026-10-01", periods=len(closes))
    c = np.array(closes, float)
    df = pd.DataFrame({"date": d.strftime("%Y-%m-%d"), "open": c, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": 1e6})
    df.to_csv(path, index=False)
    return d


def _setup(tmp_path, last_is_reaction=True):
    pr = tmp_path / "prices"; pr.mkdir()
    n = 60
    d = _px(pr / "SPY.csv", [100.0] * n)
    c = [50.0] * n
    c[-1 if last_is_reaction else -3] = 56.0          # +12 % gegen SPY 0 %, ATR ≈ 2 %
    if not last_is_reaction:
        c[-2:] = [56.0, 56.0]
    _px(pr / "AAA.csv", c)
    react = d[-1 if last_is_reaction else -3]
    acc = (react - pd.Timedelta(days=1)).strftime("%Y-%m-%dT21:05:00Z")
    pd.DataFrame([{"ticker": "AAA", "accepted_utc": acc, "form": "8-K", "items": "2.02,9.01", "url": "u"}]).to_csv(tmp_path / "ev.csv", index=False)
    pd.DataFrame([{"ticker": "AAA", "name": "A Corp", "sector": "X", "industry": "Y", "markt": "US", "status": "aktiv", "isin": ""}]).to_csv(tmp_path / "u.csv", index=False)
    return pr


def test_signal_offen_wird_schatteneintrag(tmp_path):
    pr = _setup(tmp_path)
    kw = dict(ev_path=tmp_path / "ev.csv", prices=pr, start="2026-01-01")
    r = B.eintragen(now=pd.Timestamp("2026-12-14T21:00:00Z"), shadow=tmp_path / "s.csv", log=tmp_path / "l.csv", uni=tmp_path / "u.csv", **kw)
    assert len(r["neu_eingetragen"]) == 1
    s = pd.read_csv(tmp_path / "s.csv")
    assert s.iloc[0]["id"] == "X-20261214-1" and s.iloc[0]["max_days"] == 20 and s.iloc[0]["category"] == "earnings"
    # zweiter Lauf: nichts doppelt
    r2 = B.eintragen(now=pd.Timestamp("2026-12-14T22:00:00Z"), shadow=tmp_path / "s.csv", log=tmp_path / "l.csv", uni=tmp_path / "u.csv", **kw)
    assert r2["schon_bekannt"] == 1 and len(pd.read_csv(tmp_path / "s.csv")) == 1


def test_signal_verpasst_nie_nachtraeglich(tmp_path):
    pr = _setup(tmp_path, last_is_reaction=False)
    r = B.eintragen(now=pd.Timestamp("2026-12-14T21:00:00Z"), shadow=tmp_path / "s.csv", log=tmp_path / "l.csv", uni=tmp_path / "u.csv",
                    ev_path=tmp_path / "ev.csv", prices=pr, start="2026-01-01")
    assert r["verpasst"] and not (tmp_path / "s.csv").exists()
    assert pd.read_csv(tmp_path / "l.csv").iloc[0]["status"] == "verpasst"


def test_vor_start_ignoriert(tmp_path):
    pr = _setup(tmp_path)
    assert B.signale(ev_path=tmp_path / "ev.csv", prices=pr, uni=tmp_path / "u.csv", start="2030-01-01") == []
