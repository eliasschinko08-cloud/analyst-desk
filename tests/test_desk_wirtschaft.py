import pandas as pd

from tools import desk_wirtschaft as W


def test_ist_und_reaktion(tmp_path):
    m = tmp_path / "m"; m.mkdir(); p = tmp_path / "p"; p.mkdir()
    pd.DataFrame({"date": ["2026-10-01", "2026-11-01"], "value": [300.0, 299.7]}).to_csv(m / "CPIAUCSL.csv", index=False)
    pd.DataFrame({"date": ["2026-10-01", "2026-11-01"], "value": [159000, 159150]}).to_csv(m / "PAYEMS.csv", index=False)
    pd.DataFrame({"date": ["2026-12-09", "2026-12-10"], "close": [100.0, 97.0]}).to_csv(p / "SPY.csv", index=False)
    (tmp_path / "k.csv").write_text("datum,zeit_et,ereignis,kennzahl,erwartung,erwartung_quelle,quelle\n"
                                    "2026-12-10,08:30,CPI,CPIAUCSL,,,x\n2026-12-04,08:30,Jobs,PAYEMS,+120 Tsd.,Quelle Y,x\n"
                                    "2027-01-08,08:30,Jobs Dez,PAYEMS,,,x\n")
    r = {x["ereignis"]: x for x in W.kalender(tmp_path / "k.csv", m, p, heute=pd.Timestamp("2026-12-12"))}
    assert r["CPI"]["ist"].startswith("CPI -0,1") and abs(r["CPI"]["spy_tag"] + 0.03) < 1e-9
    assert "+150 Tsd." in r["Jobs"]["ist"] and r["Jobs"]["erwartung"] == "+120 Tsd."
    assert "ist" not in r["Jobs Dez"] and r["Jobs Dez"]["tage_bis"] == 27
