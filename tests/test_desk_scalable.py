import pandas as pd

from tools import desk_scalable as S


def test_tool_policy():
    for ok in ("search", "quote", "get_holdings", "broker_overview", "candlesticks"):
        assert S.tool_erlaubt(ok)
    for no in ("trade_buy", "place_order", "confirm_order", "cancel_order", "create_savings_plan", "sell"):
        assert not S.tool_erlaubt(no)


def test_eintragen_prueft_und_ersetzt(tmp_path):
    p = tmp_path / "h.csv"
    r = S.eintragen([
        {"ticker": "LLY", "isin": "US5324571083", "status": "bestätigt", "handelsplaetze": "gettex"},
        {"ticker": "BAD", "isin": "US0000000000", "status": "bestätigt"},
        {"ticker": "X", "isin": "", "status": "vielleicht"},
        {"ticker": "Y", "isin": "", "status": "nicht handelbar", "token": "abc"},
    ], path=p, heute="2026-12-07")
    assert r["eingetragen"] == ["LLY"]
    assert {a["ticker"] for a in r["abgelehnt"]} == {"BAD", "X", "Y"}
    S.eintragen([{"ticker": "LLY", "isin": "US5324571083", "status": "nicht handelbar"}], path=p, heute="2026-12-08")
    d = pd.read_csv(p, dtype=str)
    assert len(d) == 1 and d.iloc[0]["status"] == "nicht handelbar" and d.iloc[0]["geprueft_am"] == "2026-12-08"
    assert list(d.columns) == S.COLS


def test_arbeitsliste_priorisiert_papier(tmp_path):
    (tmp_path / "desk").mkdir()
    (tmp_path / "desk" / "universe.csv").write_text("ticker,name,sector,industry,markt,status,isin\n"
                                                    "AAPL,Apple,T,H,US,aktiv,\nLLY,Eli Lilly,G,P,US,aktiv,\n")
    (tmp_path / "desk" / "papier.csv").write_text("id,ticker,name\nP-1,LLY,Eli Lilly\n")
    (tmp_path / "desk" / "scalable_handelbarkeit.csv").write_text(",".join(S.COLS) + "\n")
    L = S.arbeitsliste(tmp_path)
    assert [x["ticker"] for x in L] == ["LLY", "AAPL"] and L[0]["grund"] == "Papierdepot-Idee"
