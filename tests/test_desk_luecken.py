import pandas as pd

from tools import desk_luecken as L


def _w(p, dates):
    pd.DataFrame({"date": dates, "open": 1, "high": 1, "low": 1, "close": 1}).to_csv(p, index=False)


def test_luecke_und_veraltet(tmp_path):
    d = [x.strftime("%Y-%m-%d") for x in pd.bdate_range("2026-12-01", "2026-12-11")]
    _w(tmp_path / "SPY.csv", d)
    _w(tmp_path / "AAA.csv", [x for x in d if x != "2026-12-08"])          # Lücke mitten drin
    _w(tmp_path / "BBB.csv", d[:-1])                                       # veraltet
    _w(tmp_path / "CCC.csv", d)                                            # vollständig
    _w(tmp_path / "A3G.csv", d[:-2])                                       # Krypto veraltet
    pd.DataFrame({"ticker": ["SPY", "AAA", "BBB", "CCC", "A3G"], "markt": ["US-ETF", "US", "US", "US", "KRYPTO-ETP"],
                  "status": ["aktiv"] * 5}).to_csv(tmp_path / "u.csv", index=False)
    f = {x["ticker"]: x for x in L.finden(prices=tmp_path, uni=tmp_path / "u.csv", heute=pd.Timestamp("2026-12-12"))}
    assert f["AAA"]["fehlend"] == ["2026-12-08"] and not f["AAA"]["veraltet"]
    assert f["BBB"]["veraltet"] and "CCC" not in f and f["A3G"]["veraltet"]
    calls = []
    r = L.nachladen(prices=tmp_path, uni=tmp_path / "u.csv", heute=pd.Timestamp("2026-12-12"), fetch=lambda tk: calls.append(tk) or {})
    assert set(calls[0]) == {"AAA", "BBB", "A3G"} and r["luecken_nachher"] == 3
