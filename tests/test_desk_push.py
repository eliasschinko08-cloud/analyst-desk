import pandas as pd

from tools import desk_push as P


def test_neue_und_markieren(tmp_path):
    s = tmp_path / "signals.csv"
    pd.DataFrame([{"id": "D-1", "ticker": "AAA", "name": "A Inc", "direction": "long", "stop_pct": 0.06, "target_pct": 0.1, "max_days": 20},
                  {"id": "D-2", "ticker": "BBB", "name": "B Inc", "direction": "short", "stop_pct": 0.05, "target_pct": 0.08, "max_days": 10},
                  {"id": "D-3", "ticker": "CCC", "name": "C", "direction": "watch", "stop_pct": 0, "target_pct": 0, "max_days": 0}]).to_csv(s, index=False)
    g = tmp_path / "gemeldet.csv"
    rows = P.neue(s, g)
    assert [r["id"] for r in rows] == ["D-1", "D-2"]
    assert "AAA LONG" in P.text(rows[0]) and "Stop −6 %" in P.text(rows[0]) and "Ziel +10 %" in P.text(rows[0])
    t = P.text(rows[1])
    assert "BBB SHORT" in t and "Stop +5 %" in t and "Turbo Short" in t and len(t) <= 200
    P.markieren(["D-1"], g)
    assert [r["id"] for r in P.neue(s, g)] == ["D-2"]


def _depot_dateien(tmp_path):
    (tmp_path / "depot.txt").write_text("# Kopf\nAAA;Alpha AG\nBBB;\n", encoding="utf-8")
    pd.DataFrame([{"datum": "2026-12-17", "ampel": "gelb", "vix": 20, "hy": 3.5},
                  {"datum": "2026-12-18", "ampel": "rot", "vix": 31, "hy": 4.6}]).to_csv(tmp_path / "regime.csv", index=False)
    pd.DataFrame([{"ticker": "AAA", "accepted_utc": "2026-12-18T21:05:00Z", "umsatz_yoy": 12.0},
                  {"ticker": "ZZZ", "accepted_utc": "2026-12-18T21:05:00Z", "umsatz_yoy": 5.0},
                  {"ticker": "AAA", "accepted_utc": "2026-11-01T21:05:00Z", "umsatz_yoy": 9.0}]).to_csv(tmp_path / "pm.csv", index=False)
    pd.DataFrame([{"ticker": "BBB", "filed": "2026-12-18", "accession": "0001-26-1", "code": "P", "value_usd": 2.5e6,
                   "insider": "Doe Jane", "role": "CEO"},
                  {"ticker": "BBB", "filed": "2026-12-18", "accession": "0001-26-2", "code": "S", "value_usd": 9e6,
                   "insider": "Roe Rick", "role": "CFO"}]).to_csv(tmp_path / "f4.csv", index=False)
    pd.DataFrame([{"ticker": "AAA", "datum": "2026-12-20", "zeit": "nach Börse", "quelle": "Finnhub"}]).to_csv(tmp_path / "t.csv", index=False)
    return dict(depot=tmp_path / "depot.txt", pm=tmp_path / "pm.csv", form4=tmp_path / "f4.csv", termine=tmp_path / "t.csv")


def test_ampel_und_depot(tmp_path):
    pf = _depot_dateien(tmp_path)
    a = P.ampel_meldung(tmp_path / "regime.csv")
    assert a[0] == "AMPEL-2026-12-18" and "GELB → ROT" in a[1] and "keine neuen Long-Ideen" in a[1]
    now = pd.Timestamp("2026-12-19T08:00Z")
    d = P.depot_meldungen(now, **pf)
    texte = " | ".join(t for _, t in d)
    assert "AAA (Alpha AG) Quartalszahlen" in texte and "+12 %" in texte
    assert "ZZZ" not in texte and "Roe Rick" not in texte          # nicht im Depot / Verkauf
    assert "Insider-Kauf – Doe Jane (CEO) für 2.5 Mio. $" in texte
    assert "AAA legt morgen (20.12., nach Börse)" in texte
    assert len(d) == 3


def test_meldungen_markieren(tmp_path):
    pf = _depot_dateien(tmp_path)
    s = tmp_path / "s.csv"
    pd.DataFrame(columns=["id", "ticker", "direction", "stop_pct", "target_pct", "max_days"]).to_csv(s, index=False)
    g = tmp_path / "g.csv"
    now = pd.Timestamp("2026-12-19T08:00Z")
    m = P.meldungen(s, g, now, regime=tmp_path / "regime.csv", **pf)
    assert len(m) == 4
    P.markieren([i for i, _ in m], g)
    assert P.meldungen(s, g, now, regime=tmp_path / "regime.csv", **pf) == []
