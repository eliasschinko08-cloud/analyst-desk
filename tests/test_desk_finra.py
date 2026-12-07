import pandas as pd

from tools import desk_finra as F

TXT = "Date|Symbol|ShortVolume|ShortExemptVolume|TotalVolume|Market\n20261204|AAPL|500|0|1000|B,Q,N\n20261204|ZZZ|1|0|2|Q\n"


def test_parse_day_filters_universe():
    d = F.parse_day(TXT, {"AAPL"})
    assert d["ticker"].tolist() == ["AAPL"] and d["anteil"].iloc[0] == 0.5 and d["datum"].iloc[0] == "2026-12-04"


def test_summary_zscore(tmp_path):
    days = pd.bdate_range("2026-09-01", periods=70).strftime("%Y-%m-%d")
    a = [0.45 + 0.01 * (i % 3) for i in range(65)] + [0.60] * 5
    p = tmp_path / "f.csv"
    pd.DataFrame({"datum": days, "ticker": "AAPL", "short": 1, "gesamt": 2, "anteil": a}).to_csv(p, index=False)
    s = F.summary(p)
    assert s["AAPL"]["z5"] > 2 and s["AAPL"]["anteil"] == 0.6
