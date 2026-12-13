import numpy as np
import pandas as pd

from tools import desk_quant as Q


def _px(c):
    c = np.asarray(c, float)
    return pd.DataFrame({"date": pd.bdate_range("2025-01-01", periods=len(c)).date, "open": c, "high": c * 1.01,
                         "low": c * 0.99, "close": c, "volume": 1e6})


def test_aufwaertstrend_long_7_von_7():
    t = Q.trend_vorlage(_px(np.linspace(50, 100, 260)))
    assert t["tv_long"] == 7 and t["tv_short"] == 0


def test_abwaertstrend_short_7_von_7():
    t = Q.trend_vorlage(_px(np.linspace(100, 50, 260)))
    assert t["tv_short"] == 7 and t["tv_long"] == 0


def test_zu_kurze_reihe():
    assert Q.trend_vorlage(_px(np.linspace(50, 60, 100)))["tv_long"] is None
