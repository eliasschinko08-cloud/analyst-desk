import pandas as pd

from tools import desk_schemas as S


def test_kurse_ok_und_fehler():
    ok = pd.DataFrame({"date": ["2026-12-17", "2026-12-18"], "open": [1, 2], "high": [2, 3], "low": [0.5, 1.5],
                       "close": [1.5, 2.5], "volume": [10, 0]})
    assert S.pruefen(S.KURSE, ok) == []
    bad = ok.copy()
    bad.loc[1, "close"] = -1
    bad.loc[1, "date"] = "2026-12-17"
    msgs = " ".join(S.pruefen(S.KURSE, bad))
    assert "close" in msgs and "date" in msgs


def test_quartale_platzhalter_und_einheitenfehler():
    base = {"ticker": ["AAA", "BBB"], "quartal_ende": ["2026-09-30", None], "umsatz_q": [100.0, None],
            "op_marge": [0.2, None], "netto_marge": [0.1, None], "aktien": [10.0, None],
            "quelle": ["SEC XBRL", "SEC XBRL"], "abruf": ["2026-12-19", "2026-12-19"]}
    assert S.pruefen(S.QUARTALE, pd.DataFrame(base)) == []
    b = dict(base, umsatz_q=[100.0, 5.0])
    assert any("Umsatz ohne Quartal" in m for m in S.pruefen(S.QUARTALE, pd.DataFrame(b)))
    c = dict(base, op_marge=[2000.0, None])
    assert any("op_marge" in m for m in S.pruefen(S.QUARTALE, pd.DataFrame(c)))


def test_insider_url_und_richtung():
    d = pd.DataFrame({"ticker": ["AAA"], "filed": ["2026-12-01"], "trade_date": ["2026-11-30"], "ad": ["X"],
                      "shares": [1.0], "price": [2.0], "url": ["http://example.org"]})
    m = " ".join(S.pruefen(S.INSIDER, d))
    assert "ad" in m and "url" in m
