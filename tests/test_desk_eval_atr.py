import numpy as np
import pandas as pd

from tools import desk_eval as E


def test_atr_abstand_hinweise():
    n = 40
    c = np.full(n, 100.0)
    px = pd.DataFrame({"open": c, "high": c + 1, "low": c - 1, "close": c})
    r = E._atr_abstand(px, 100.0, 99.5, 110.0, 2)
    assert abs(r["atr"] - 2.0) < 0.05 and r["stop_atr"] < 1
    assert "nahe Stop" in r["hinweis"] and "Zeitausstieg" in r["hinweis"]
    assert E._atr_abstand(px, 100.0, 90.0, 110.0, 10)["hinweis"] == ""
