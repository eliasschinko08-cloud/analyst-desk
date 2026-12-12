import pandas as pd

from tools import desk_earnings as DE


def _prices(p, n=60):
    d = pd.bdate_range("2026-09-01", periods=n)
    c = pd.Series(range(n), dtype=float) * 0.1 + 100
    df = pd.DataFrame({"date": d.strftime("%Y-%m-%d"), "open": c, "high": c + 1, "low": c - 1, "close": c})
    df.loc[n - 1, ["open", "close", "high", "low"]] = [110, 112, 113, 109]     # Reaktionstag: Lücke nach oben
    df.to_csv(p, index=False)
    return d


def test_events_and_card(tmp_path):
    (tmp_path / "prices").mkdir()
    d = _prices(tmp_path / "prices" / "AAA.csv")
    ev = tmp_path / "e.csv"
    meld = (d[-2] + pd.Timedelta(hours=21)).strftime("%Y-%m-%dT%H:%M:%SZ")   # nach Schluss am Vortag
    pd.DataFrame([{"ticker": "AAA", "accepted_utc": meld, "form": "8-K", "items": "2.02", "url": "u1"},
                  {"ticker": "ZZZ", "accepted_utc": meld, "form": "8-K", "items": "2.02", "url": "u2"}]).to_csv(ev, index=False)
    uni = tmp_path / "uni.csv"
    pd.DataFrame({"ticker": ["AAA"]}).to_csv(uni, index=False)
    e = DE.events(3, today=d[-1], path=ev, universe=uni)
    assert list(e["ticker"]) == ["AAA"]
    pm = tmp_path / "pm.csv"
    pd.DataFrame([{"ticker": "AAA", "url": "u1", "ex99_url": "x", "umsatz_yoy": 12.0, "eps": 1.5, "eps_vorjahr": 1.2,
                   "prognose": "angehoben"}]).to_csv(pm, index=False)
    wl = tmp_path / "wl.md"
    wl.write_text("| Wert |\n|---|\n## Archiv\n| **AAA** (US) | alt |\n", encoding="utf-8")
    c = DE.card("AAA", e.iloc[0], prices=tmp_path / "prices", releases=pm, watchlist=wl)
    assert c["prognose"] == "angehoben" and c["reaktionstag"] == d[-1].strftime("%Y-%m-%d")
    assert c["luecke"] > 0.03 and c["tag0_atr"] > 1
    assert c["watchlist"] is False           # nur im Archiv
    assert "AAA" in DE.markdown([c])


def test_konsens_und_ueberraschung(tmp_path):
    import pandas as pd
    from tools import desk_earnings as D
    (tmp_path / "t.csv").write_text("ticker,datum,zeit,quartal_ende,eps_konsens,abgerufen_utc,quelle\n"
                                    "ORCL,2026-12-14,nach Börse,Q2/2027,1.9338,x,\"Finnhub, Umsatz-Konsens 21.75 Mrd.\"\n")
    pd.DataFrame([{"ticker": "ORCL", "period": "2026-09-30", "actual": 1.92, "estimate": 1.77, "surprisePercent": 8.2},
                  {"ticker": "ORCL", "period": "2026-12-31", "actual": 2.0, "estimate": 1.93, "surprisePercent": 3.6}]).to_csv(tmp_path / "f.csv", index=False)
    k = D._konsens("ORCL", "2026-12-14T21:05:00Z", tmp_path / "t.csv", tmp_path / "f.csv")
    assert k["konsens_eps"] == 1.9338 and k["konsens_umsatz_mrd"] == 21.75 and k["fh_ist"] == 2.0
