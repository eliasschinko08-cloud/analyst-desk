import pandas as pd

from tools import desk_check as C

UNI = pd.DataFrame({"ticker": ["AAA", "BBB", "CCC", "DDD", "EEE"], "sector": ["T", "T", "T", "T", "K"]})


def _row(i, t, ticker="AAA", stop=0.05, tgt=0.10, days=10):
    return {"id": f"D-{i}", "published_utc": t, "ticker": ticker, "name": "n", "direction": "long", "stop_pct": stop,
            "target_pct": tgt, "max_days": days, "conviction": 2, "category": "earnings", "thesis": "x", "sources": "y"}


def test_valid_rows_pass():
    df = pd.DataFrame([_row(1, "2026-12-07T10:00:00Z")])
    assert C.check_rows(df, UNI) == [] and C.check_limits(df, UNI) == []


def test_bad_values_flagged():
    df = pd.DataFrame([_row(1, "2026-12-07T10:00:00Z", stop=0.3, tgt=0.1, days=60, ticker="ZZZ")])
    e = " ".join(C.check_rows(df, UNI))
    assert "Stop" in e and "max_days" in e and "Universum" in e and "1,2" in e


def test_sector_and_duplicate_limits():
    rows = [_row(i, f"2026-12-0{i}T10:00:00Z", ticker=t) for i, t in zip(range(1, 5), ["AAA", "BBB", "CCC", "DDD"])]
    rows.append(_row(9, "2026-12-08T10:00:00Z", ticker="AAA"))
    e = " ".join(C.check_limits(pd.DataFrame(rows), UNI))
    assert "Sektor T" in e and "bereits offen" in e


def test_old_ideas_expire():
    rows = [_row(1, "2026-10-01T10:00:00Z", ticker="AAA"), _row(2, "2026-12-07T10:00:00Z", ticker="AAA")]
    assert C.check_limits(pd.DataFrame(rows), UNI) == []


def test_forecasts_checked():
    sig = pd.DataFrame([_row(1, "2026-12-07T10:00:00Z"), _row(2, "2026-12-07T11:00:00Z", ticker="BBB")])
    fc = pd.DataFrame({"id": ["D-1", "D-9"], "p_target": [0.99, 0.4]})
    e = " ".join(C.check_forecasts(sig, fc))
    assert "ohne Idee" in e and "außerhalb" in e and "D-2" in e


def test_market_and_status_gate():
    uni = pd.DataFrame({"ticker": ["AAA", "SAP.DE", "SPY", "EUNL.DE"], "sector": ["T", "T", "ETF", "ETF"],
                        "markt": ["US", "XETRA", "US-ETF", "ETF"], "status": ["aktiv", "aktiv", "benchmark", "pruefen"]})
    df = pd.DataFrame([_row(1, "2026-12-07T10:00:00Z", ticker="AAA"), _row(2, "2026-12-07T10:00:00Z", ticker="SAP.DE"),
                       _row(3, "2026-12-07T10:00:00Z", ticker="SPY"), _row(4, "2026-12-07T10:00:00Z", ticker="EUNL.DE")])
    e = C.check_rows(df, uni)
    assert not any(x.startswith("D-1:") for x in e)
    assert not any(x.startswith("D-2:") for x in e)          # XETRA seit Nachtrag 12:00 freigegeben
    assert any("D-3:" in x and "benchmark" in x for x in e)
    assert any("D-4:" in x and "pruefen" in x for x in e)


def test_real_universe_schema():
    from pathlib import Path
    u = pd.read_csv(Path(C.ROOT) / "desk" / "universe.csv")
    assert list(u.columns) == ["ticker", "name", "sector", "industry", "markt", "status", "isin", "waehrung"]   # waehrung seit 13.12.2026
    assert not u["ticker"].duplicated().any()
    assert set(u["markt"]) <= {"US", "US-ETF", "XETRA", "EU", "EUROPA", "ETF", "KRYPTO-ETP"}
    assert set(u["status"]) <= {"aktiv", "pruefen", "benchmark"}


def test_crypto_market_released_since_2026_12_12():
    """KONZEPT-Nachtrag 12.12.2026: KRYPTO-ETP freigegeben (vorher gesperrt)."""
    uni = pd.DataFrame({"ticker": ["A3GPMN"], "sector": ["Krypto"], "markt": ["KRYPTO-ETP"], "status": ["aktiv"]})
    e = C.check_rows(pd.DataFrame([_row(1, "2026-12-14T07:00:00Z", ticker="A3GPMN")]), uni)
    assert not any("KRYPTO-ETP" in x for x in e)
