import pandas as pd

from tools import desk_termine as T


class _R:
    status_code = 200

    def __init__(self, j):
        self._j = j

    def json(self):
        return self._j


def test_parse_und_merge(tmp_path):
    js = {"data": {"rows": [{"symbol": "ORCL", "time": "time-after-hours", "epsForecast": "$1.56", "noOfEsts": "10",
                             "lastYearEPS": "$1.95", "fiscalQuarterEnding": "Nov/2026"},
                            {"symbol": "ABVX", "time": "time-pre-market", "epsForecast": "($1.27)", "noOfEsts": "2",
                             "lastYearEPS": "($2.45)", "fiscalQuarterEnding": "Sep/2026"}]}}
    d = T.parse_nasdaq(js, "2026-12-14", "2026-12-12T13:00:00Z")
    o = d.set_index("ticker")
    assert o.loc["ORCL", "eps_konsens"] == 1.56 and o.loc["ORCL", "zeit"] == "nach Börse" and o.loc["ORCL", "quartal_ende"] == "2026-11-30"
    assert o.loc["ABVX", "eps_konsens"] == -1.27 and "10 Schätzungen" in o.loc["ORCL", "quelle"]
    out = tmp_path / "t.csv"
    r = T.fetch_nasdaq(tage=1, out=out, get=lambda u: _R(js), pause=0, nur_universum=False)
    assert r["eingespielt"] == 2 and r["fehler"] == 0 and len(pd.read_csv(out)) == 2


def test_parse_finnhub():
    js = {"earningsCalendar": [{"symbol": "ORCL", "date": "2026-12-14", "hour": "amc", "quarter": 2, "year": 2027,
                                "epsEstimate": 1.9338, "revenueEstimate": 21747851113}]}
    d = T.parse_finnhub(js, "2026-12-12T12:00:00Z")
    r = d.iloc[0]
    assert r["zeit"] == "nach Börse" and r["quartal_ende"] == "Q2/2027" and abs(r["eps_konsens"] - 1.9338) < 1e-9
    assert "21.75 Mrd." in r["quelle"]
