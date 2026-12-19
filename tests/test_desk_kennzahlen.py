import numpy as np
import pandas as pd

from tools import desk_kennzahlen as K


def _verlauf(n, seed=1):
    rng = np.random.default_rng(seed)
    d = pd.bdate_range("2026-01-02", periods=n)
    dep = 10000 * np.cumprod(1 + rng.normal(0.0005, 0.01, n))
    spy = 10000 * np.cumprod(1 + rng.normal(0.0004, 0.012, n))
    return [{"datum": str(x.date()), "depot": a, "spy": b} for x, a, b in zip(d, dep, spy)]


def test_zu_kurz():
    assert K.kennzahlen([])["belastbar"] is False
    assert "zu wenige" in "\n".join(K.markdown(K.kennzahlen(_verlauf(2))))


def test_werte_und_hinweis():
    v = _verlauf(30)
    k = K.kennzahlen(v)
    r = pd.Series([x["depot"] for x in v]).pct_change().dropna()
    assert abs(k["depot"]["rendite"] - (v[-1]["depot"] / v[0]["depot"] - 1)) < 1e-9
    assert abs(k["depot"]["volatilitaet"] - r.std() * np.sqrt(252)) < 1e-6
    assert k["depot"]["max_rueckgang"] <= 0
    assert not k["belastbar"]
    assert "nicht belastbar" in "\n".join(K.markdown(k))


def test_belastbar_ab_min_tage():
    assert K.kennzahlen(_verlauf(K.MIN_TAGE + 2))["belastbar"]
