import numpy as np
import pandas as pd

from tools import desk_pead_test as P


def _px(n=120, jump_at=None, jump=0.0, vol=1e8):
    idx = pd.bdate_range("2024-01-02", periods=n)
    c = np.full(n, 100.0)
    if jump_at is not None:
        c[jump_at:] = 100.0 * (1 + jump)
    return pd.DataFrame({"open": c, "high": c + 1, "low": c - 1, "close": c, "volume": vol}, index=idx)


def test_ereignisse_signal_after_strong_reaction():
    px = _px(jump_at=80, jump=0.10)            # +10 % bei ATR ≈ 2 % → Signal
    spy = _px()
    ev = pd.DataFrame({"ticker": ["AAA"], "accepted_utc": [(px.index[80] - pd.Timedelta(hours=10)).strftime("%Y-%m-%dT%H:%M:%SZ")]})
    d, st = P.ereignisse(ev, {"AAA": px}, spy)
    assert st["signale"] == 1 and d["AAA"][0] == px.index[81]
    d2, st2 = P.ereignisse(ev, {"AAA": px}, spy, richtung=-1)
    assert st2["signale"] == 0


def test_ereignisse_no_signal_small_move():
    px = _px(jump_at=80, jump=0.01)
    ev = pd.DataFrame({"ticker": ["AAA"], "accepted_utc": [(px.index[80] - pd.Timedelta(hours=10)).strftime("%Y-%m-%dT%H:%M:%SZ")]})
    d, st = P.ereignisse(ev, {"AAA": px}, _px())
    assert st["signale"] == 0
