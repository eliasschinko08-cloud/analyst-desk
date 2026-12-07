import numpy as np
import pandas as pd

from tools import desk_geo as G


def _gpr(tmp_path, n=3000):
    d = pd.DataFrame({"datum": pd.bdate_range("2014-01-01", periods=n).strftime("%Y-%m-%d")})
    rng = np.random.default_rng(0)
    d["gpr"] = 100 + rng.normal(0, 20, n)
    d["gpr_act"] = d["gpr"]; d["gpr_threat"] = d["gpr"]
    d["gpr_ma7"] = d["gpr"].rolling(7, min_periods=1).mean(); d["gpr_ma30"] = d["gpr"].rolling(30, min_periods=1).mean()
    d["event"] = None
    d.loc[10, "event"] = "Alt-Ereignis"; d.loc[n - 3, "event"] = "Neu-Ereignis"
    (tmp_path / "gpr_daily.csv").write_text(d.to_csv(index=False))
    return d


def test_overview_only_recent_events(tmp_path):
    _gpr(tmp_path)
    o = G.overview(tmp_path)
    assert o["gpr"]["ereignisse"] and all("Neu" in e for e in o["gpr"]["ereignisse"])
    assert 0 <= o["gpr"]["perzentil_10j"] <= 1 and len(o["gpr"]["verlauf"]) == 250


def test_spy_check_splits_top_decile(tmp_path):
    d = _gpr(tmp_path)
    spy = pd.DataFrame({"date": d["datum"], "close": np.linspace(100, 200, len(d))})
    sp = tmp_path / "SPY.csv.gz"; spy.to_csv(sp, index=False, compression="gzip")
    c = G.spy_check(tmp_path / "gpr_daily.csv", sp, years=20)
    assert c and c["hoch_n"] > 0 and c["hoch_rendite"] > 0 and c["rest_rendite"] > 0
