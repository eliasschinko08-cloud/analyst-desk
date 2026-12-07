"""Papierdepot (KONZEPT-Nachtrag 07.12.2026)."""
import pandas as pd
import pytest

from tools import desk_paper as P

CFG = {"handelsplatz_standard": "gettex", "gebuehr_je_order_eur": {"gettex": 1.0},
       "spread_je_seite": {"hoch": 0.0, "mittel": 0.0, "niedrig": 0.0}, "risiko_je_idee": 0.0075, "max_position": 0.15}


def _radar(rows):
    base = {"sperre": "", "score": 0.9, "tage": 300, "vorschlag_stop_pct": 0.05, "vorschlag_target_pct": 0.08,
            "vorschlag_max_days": 20, "vorschlag_p_basis": 0.4, "vorschlag_breakeven_p": 0.42, "begruendung": "RS",
            "rsi14": 55, "atr_pct": 0.02, "name": "N"}
    return pd.DataFrame([{**base, **r} for r in rows])


def test_propose_once_per_day_and_weekend(tmp_path, monkeypatch):
    b = tmp_path / "p.csv"
    r = _radar([{"ticker": "AAPL", "score": 0.8}, {"ticker": "MSFT", "score": 0.95}])
    sig = tmp_path / "s.csv"; sig.write_text("id,published_utc,ticker,name,direction,stop_pct,target_pct,max_days,conviction,category,thesis,sources\n")
    x = P.propose("2026-12-07T10:00Z", b, radar=r, signals=sig, ampel="gelb")
    assert x["status"] == "angelegt" and x["ticker"] == "MSFT" and x["id"] == "P-20261207-1"
    assert "Break-even" in x["risiken"]                      # Basisrate unter Break-even wird genannt
    assert P.propose("2026-12-07T18:00Z", b, radar=r, signals=sig)["status"] == "heute schon vorhanden"
    assert P.propose("2026-12-12T10:00Z", b, radar=r, signals=sig)["status"].startswith("Wochenende")
    y = P.propose("2026-12-08T10:00Z", b, radar=r, signals=sig)
    assert y["ticker"] == "AAPL"                               # MSFT noch offen → nächster Kandidat
    assert len(pd.read_csv(b)) == 2


def test_propose_prefers_desk_idea_and_blocks_gesperrt(tmp_path):
    b = tmp_path / "p.csv"
    sig = tmp_path / "s.csv"
    sig.write_text("id,published_utc,ticker,name,direction,stop_pct,target_pct,max_days,conviction,category,thesis,sources\n"
                   "D-20261207-1,2026-12-07T08:00:00Z,ULTA,Ulta,long,0.06,0.1,20,2,earnings,These,Q\n")
    x = P.propose("2026-12-07T10:00Z", b, radar=_radar([{"ticker": "MSFT"}]), signals=sig)
    assert x["ticker"] == "ULTA" and x["quelle"].startswith("Desk-Idee")
    b2 = tmp_path / "p2.csv"
    sig.write_text(sig.read_text().splitlines()[0] + "\n")
    z = P.propose("2026-12-07T10:00Z", b2, radar=_radar([{"ticker": "SAP.DE", "sperre": "Zahlentermin"}]), signals=sig)
    assert z["status"] == "keine Tagesidee" and not b2.exists()


def _prices(tmp_path, t, opens, closes=None, highs=None, lows=None, start="2026-12-07"):
    d = pd.bdate_range(start, periods=len(opens)).date
    closes = closes or opens
    pd.DataFrame({"date": d, "open": opens, "high": highs or [max(a, b) for a, b in zip(opens, closes)],
                  "low": lows or [min(a, b) for a, b in zip(opens, closes)], "close": closes,
                  "volume": 1_000_000}).to_csv(tmp_path / f"{t}.csv", index=False)


def test_simulate_fill_stop_cash(tmp_path, monkeypatch):
    pdir = tmp_path / "px"; pdir.mkdir()
    _prices(pdir, "SAP.DE", [100, 100, 100, 94, 94])          # Stop 5 % am Tag 4 per Lücke
    _prices(pdir, "SPY", [10, 10, 10, 10, 10])
    b = tmp_path / "p.csv"
    pd.DataFrame([{"id": "P-20261206-1", "published_utc": "2026-12-06T10:00:00Z", "ticker": "SAP.DE", "name": "SAP",
                   "direction": "long", "stop_pct": 0.05, "target_pct": 0.08, "max_days": 20, "quelle": "Radar",
                   "score": 0.9, "p_basis": 0.4, "breakeven": 0.42, "begruendung": "x", "risiken": "y"}]).to_csv(b, index=False)
    r = P.simulate_book(b, pdir, CFG, fx=pd.Series(dtype=float))
    p = r["positionen"][0]
    assert p["status"] == "geschlossen" and p["grund"] == "stop_gap"
    assert p["stueck"] == 15                                  # 75 € / 5 % = 1.500 € = 15 % Deckel → 15 Stück à 100 €
    assert p["pnl_eur"] == pytest.approx(15 * (94 - 100) - 2.0)
    assert r["kennzahlen"]["depotwert"] == pytest.approx(10_000 - 92.0)
    assert r["verlauf"][-1]["depot"] == pytest.approx(10_000 - 92.0)


def test_simulate_waits_before_entry(tmp_path):
    pdir = tmp_path / "px"; pdir.mkdir()
    _prices(pdir, "SAP.DE", [100, 101])
    b = tmp_path / "p.csv"
    pd.DataFrame([{"id": "P-20261210-1", "published_utc": "2026-12-10T10:00:00Z", "ticker": "SAP.DE", "name": "SAP",
                   "direction": "long", "stop_pct": 0.05, "target_pct": 0.08, "max_days": 20, "quelle": "Radar",
                   "score": 0.9, "p_basis": 0.4, "breakeven": 0.42, "begruendung": "x", "risiken": "y"}]).to_csv(b, index=False)
    r = P.simulate_book(b, pdir, CFG, fx=pd.Series(dtype=float))
    assert r["positionen"][0]["status"] == "wartet auf Einstieg" and r["kennzahlen"]["depotwert"] == 10_000


def test_simulate_usd_verkauf_zum_tageskurs(tmp_path):
    pdir = tmp_path / "px"; pdir.mkdir()
    _prices(pdir, "AAPL", [100, 100, 100, 100, 100], closes=[100, 100, 100, 100, 100])
    _prices(pdir, "SPY", [10] * 5)
    b = tmp_path / "p.csv"
    pd.DataFrame([{"id": "P-20261206-1", "published_utc": "2026-12-06T10:00:00Z", "ticker": "AAPL", "name": "Apple",
                   "direction": "long", "stop_pct": 0.05, "target_pct": 0.08, "max_days": 3, "quelle": "Radar (feste Regel)",
                   "score": 0.9, "p_basis": 0.4, "breakeven": 0.42, "begruendung": "x", "risiken": "y"}]).to_csv(b, index=False)
    d = pd.bdate_range("2026-12-07", periods=5).date
    fx = pd.Series([1.0, 1.25, 1.25, 1.25, 1.25], index=list(d))     # USD je EUR: Dollar wird schwächer
    r = P.simulate_book(b, pdir, CFG, fx=fx)
    p = r["positionen"][0]
    assert p["status"] == "geschlossen" and p["fx"] == 1.0 and p["fx_aus"] == 1.25
    assert p["fx_effekt_eur"] == pytest.approx(p["stueck"] * 100 / 1.25 - p["stueck"] * 100)   # reiner Währungsverlust
    assert r["kennzahlen"]["nach_quelle"]["Radar"]["trades"] == 1
