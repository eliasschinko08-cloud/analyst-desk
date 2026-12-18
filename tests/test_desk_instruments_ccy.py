import pandas as pd

from tools import desk_instruments as IN


def test_waehrung_und_region_europa_ohne_euro():
    assert IN.waehrung("GLEN.L", "EUROPA") == "GBp"
    assert IN.waehrung("STMN.SW", "EUROPA", "CHF") == "CHF"
    assert IN.waehrung("AAPL", "US") == "USD"
    assert IN.region("VOLV-B.ST", "EUROPA") == "Schweden"


def test_umsatz_vergleichbar_rechnet_in_eur():
    fx = lambda w: pd.Series([86.0])           # 86 Pence je 1 EUR
    assert IN.umsatz_vergleichbar(8.6e9, "GBp", fx) == 1e8
    assert IN.umsatz_vergleichbar(5e8, "USD", fx) == 5e8
    assert IN.umsatz_vergleichbar(1e9, "SEK", lambda w: pd.Series(dtype=float)) is None
