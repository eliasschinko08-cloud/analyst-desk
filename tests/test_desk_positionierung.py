import pandas as pd

from tools import desk_positionierung as P


class _R:
    def __init__(self, j=None, t=""):
        self._j, self.text, self.status_code = j, t, 200

    def json(self):
        return self._j

    def raise_for_status(self):
        pass


def test_kennzahlen_perzentil_und_extrem():
    n = 60
    d = pd.DataFrame({"datum": [f"2026-{1 + i // 28:02d}-{1 + i % 28:02d}" for i in range(n)], "open_interest_all": [1000] * n,
                      "asset_mgr_positions_long": list(range(100, 100 + n)), "asset_mgr_positions_short": [100] * n,
                      "lev_money_positions_long": [100] * n, "lev_money_positions_short": [100] * n,
                      "dealer_positions_long_all": [100] * n, "dealer_positions_short_all": [100] * n})
    k = P.kennzahlen(d)
    assert k["verwalter"]["perzentil"] == 1.0 and abs(k["verwalter"]["netto_anteil"] - 0.059) < 1e-9
    assert any(x.startswith("verwalter") for x in k["extrem"])


def test_cot_laden_und_ezb(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "OUT", tmp_path)
    rows = [{"report_date_as_yyyy_mm_dd": f"2026-11-{10 + i}T00:00:00.000", "open_interest_all": "1000",
             "asset_mgr_positions_long": str(500 + i), "asset_mgr_positions_short": "100", "lev_money_positions_long": "100",
             "lev_money_positions_short": "300", "dealer_positions_long_all": "1", "dealer_positions_short_all": "1"} for i in range(15)]
    d = P.cot_laden("13874+", get=lambda u, p: _R(rows))
    assert len(d) == 15 and d["datum"].iloc[-1] == "2026-11-24"
    csv = "TIME_PERIOD,OBS_VALUE\n" + "\n".join(f"2026-11-{10 + i},{3 + i / 100}" for i in range(25))
    e = P.ezb_kurve(get=lambda u: _R(t=csv))
    assert e["steigung"] == 0.0 and e["rendite_10j"] == 3.24
