import pandas as pd

from tools import desk_abend as A
from tools import desk_scout as S


def test_meldungen_heute(tmp_path):
    p = tmp_path / "e.csv"
    pd.DataFrame([
        {"ticker": "COST", "accepted_utc": "2026-12-10T21:15:00Z", "form": "8-K", "items": "2.02,9.01", "url": "u1"},
        {"ticker": "AAPL", "accepted_utc": "2026-12-09T21:15:00Z", "form": "8-K", "items": "2.02", "url": "u2"},
        {"ticker": "S", "accepted_utc": "2026-12-10T15:00:00Z", "form": "8-K", "items": "8.01", "url": "u3"},
    ]).to_csv(p, index=False)
    m = A.meldungen_heute("2026-12-10", path=p)
    assert len(m) == 1 and m[0].startswith("COST")
    assert A.ideen_meldungen("2026-12-10", path=p, tickers=["S"]) == ["S: 8-K heute (offene Idee)"]
    assert A.ideen_meldungen("2026-12-10", path=p, tickers=["ULTA"]) == []


def test_spy_bewegung(tmp_path):
    p = tmp_path / "SPY.csv"
    pd.DataFrame({"date": ["2026-12-09", "2026-12-10"], "close": [724.75, 703.50]}).to_csv(p, index=False)
    assert A.spy_bewegung("2026-12-10", path=p)[0].startswith("SPY -2.9%")
    assert A.spy_bewegung("2026-12-11", path=p) == []          # heutiger Schluss fehlt noch
    pd.DataFrame({"date": ["2026-12-09", "2026-12-10"], "close": [700.0, 707.0]}).to_csv(p, index=False)
    assert A.spy_bewegung("2026-12-10", path=p) == []


def test_text():
    assert "KURZ" in A.text({"modus": "kurz", "gruende": []})
    assert "VOLL" in A.text({"modus": "voll", "gruende": ["x"]})


def _kand(tmp_path, rows):
    p = tmp_path / "k.csv"
    base = {"firma": "F", "punkte_gesamt": 4, "schluss": 10.0, "handelbar": True, "ueber_sma200": True, "r_3m": 0.1}
    pd.DataFrame([{**base, **r} for r in rows]).to_csv(p, index=False)
    return p


def test_starke_funde(tmp_path):
    p = _kand(tmp_path, [
        {"ticker": "A", "signale": "Insider-Cluster 2 Käufer, 1.189 T$ (inkl. CEO/CFO) · Umsatz +30% (Vq. +20%) CY2026Q3"},
        {"ticker": "B", "signale": "Insider-Cluster 2 Käufer, 55 T$ · Umsatz +104% (Vq. +30%) CY2026Q3"},   # Cluster zu klein
        {"ticker": "C", "signale": "Insider-Cluster 3 Käufer, 474 T$ (inkl. CEO/CFO)"},
        {"ticker": "D", "signale": "Insider-Cluster 4 Käufer, 1.534 T$ (inkl. CEO/CFO)", "r_3m": -0.1},      # fallendes Messer
        {"ticker": "E", "signale": "Umsatz +22% CY2026Q3 · 13D neu (1×, zuletzt 2026-12-01): X"},           # Wachstum ohne Vq.
        {"ticker": "F", "signale": "13D neu (1×): X · Umsatz +40% (Vq. +25%) CY2026Q3", "handelbar": False},
    ])
    g = tmp_path / "g.csv"
    f = S.starke_funde(src=p, gemeldet=g, jetzt="2026-12-11T21:00:00Z")
    assert [x["ticker"] for x in f] == ["A", "C"]
    # zweiter Lauf: schon gemeldet → 30 Tage gesperrt
    assert S.starke_funde(src=p, gemeldet=g, jetzt="2026-12-12T21:00:00Z") == []
    assert [x["ticker"] for x in S.starke_funde(src=p, gemeldet=g, jetzt="2027-01-15T21:00:00Z", merken=False)] == ["A", "C"]
