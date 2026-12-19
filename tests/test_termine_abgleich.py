"""Zahlentermine: Abgleich Anbieter/Kalender gegen eigene SEC-8-K-Schätzung (19.12.2026)."""
from tools import desk_quant as Q


def test_abgleich_felder(monkeypatch):
    from tools import desk_termine as TM
    monkeypatch.setattr(Q, "next_earnings_estimate", lambda today=None: {"AAA": "2027-01-20", "BBB": "2027-01-20", "CCC": "2027-01-20", "DDD": "2027-04-20"})
    monkeypatch.setattr(TM, "upcoming", lambda today=None: {
        t: {"datum": d, "zeit": "", "eps_konsens": None, "abgerufen_utc": "", "quelle": "Finnhub"}
        for t, d in (("AAA", "2027-01-21"), ("BBB", "2027-01-27"), ("DDD", "2027-01-20"))})
    monkeypatch.setattr(Q, "earnings_dates", lambda: {})
    ne = Q.next_earnings(today="2026-12-19")
    assert ne["AAA"]["abgleich"] == "übereinstimmend" and ne["AAA"]["abstand_tage"] == 1
    assert ne["BBB"]["abgleich"] == "abweichend" and ne["BBB"]["schaetzung_sec"] == "2027-01-20"
    assert "abgleich" not in ne["CCC"]          # nur Schätzung – nichts abzugleichen
    assert "abgleich" not in ne["DDD"]          # > 45 Tage: anderes Quartal
