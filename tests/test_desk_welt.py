import pandas as pd

from tools import desk_welt as W


def _d(vals, start="2025-12-01"):
    return pd.DataFrame({"date": pd.bdate_range(start, periods=len(vals)).strftime("%Y-%m-%d"), "open": vals,
                         "high": [v * 1.01 for v in vals], "low": [v * 0.99 for v in vals], "close": vals, "volume": 0})


def test_kennzahlen_prozent_und_jahresbeginn():
    k = W.kennzahlen(_d([100.0] * 30 + [110.0]))
    assert abs(k["d1"] - 0.10) < 1e-9 and k["letzter"] == 110.0
    assert abs(k["ytd"] - 0.10) < 1e-9          # letzter Schluss des Vorjahres = 100
    assert len(k["verlauf"]) == 31


def test_kennzahlen_rendite_in_prozentpunkten():
    k = W.kennzahlen(_d([4.0] * 10 + [4.25]), prozentpunkte=True)
    assert abs(k["d1"] - 0.25) < 1e-9 and k["abst_hoch"] is None


def test_dateiname_ohne_sonderzeichen():
    assert W.datei("^GSPC").name == "GSPC.csv" and W.datei("EURUSD=X").name == "EURUSD_X.csv"


def test_laden_mit_ersatzabruf(tmp_path):
    class R:
        status_code = 200

        def json(self):
            return {"chart": {"result": [{"meta": {"exchangeTimezoneName": "UTC", "currentTradingPeriod": {"regular": {"end": 0}}},
                                          "timestamp": [1733011200, 1733097600],
                                          "indicators": {"quote": [{"open": [1, 2], "high": [1, 2], "low": [1, 2], "close": [1, 2], "volume": [0, 0]}]}}]}}
    old = W.GRUPPEN
    W.GRUPPEN = {"T": [("^GSPC", "S&P 500", "USA", "")]}
    try:
        st = W.laden(base=tmp_path, pause=0, get=lambda u: R())
        assert st["^GSPC"] == 2 and (tmp_path / "GSPC.csv").exists()
    finally:
        W.GRUPPEN = old
