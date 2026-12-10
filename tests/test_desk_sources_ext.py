from tools import desk_sources as S


def test_is_results_6k():
    assert S.is_results_6k("FORM 6-K ... SAP Announces Third Quarter 2026 Results. Cloud revenue up 25%.")
    assert S.is_results_6k("QIAGEN N.V. reports results for the first nine months and Q3 2026")
    assert S.is_results_6k("Fresenius Medical Care: Half-year financial report 2026")
    assert not S.is_results_6k("FORM 6-K Invitation to the Annual General Meeting 2026; results of the vote follow")
    assert not S.is_results_6k("Announcement of share buyback programme, tranche 3")
    assert not S.is_results_6k("Supervisory Board appoints new CEO effective October 1")


def test_sec_6k_map():
    assert S.SEC_6K == {"SAP.DE": "SAP", "FME.DE": "FMS", "QIA.DE": "QGEN"}


def test_release_date_6k():
    t = "SAP SE FORM 6-K On October 23, 2026, SAP SE, (“SAP”), filed a quarterly statement with Deutsche Boerse AG for the third quarter"
    assert S.is_results_6k(t)
    assert S.release_date_6k(t) == "2026-10-23"
    assert S.release_date_6k("SAP announces third quarter results") is None


def test_estimate_uses_6k_release_date(tmp_path):
    import pandas as pd
    from tools import desk_quant as Q
    p = tmp_path / "e.csv"
    pd.DataFrame([
        {"ticker": "SAP.DE", "accepted_utc": "2025-10-27T11:00:09Z", "form": "6-K", "items": "6-K Ergebnis (veröffentlicht 2025-10-24)", "url": "a"},
        {"ticker": "SAP.DE", "accepted_utc": "2026-02-03T11:02:05Z", "form": "6-K", "items": "6-K Ergebnis (veröffentlicht 2026-01-30)", "url": "b"},
        {"ticker": "SAP.DE", "accepted_utc": "2026-10-26T12:00:25Z", "form": "6-K", "items": "6-K Ergebnis (veröffentlicht 2026-10-23)", "url": "c"},
    ]).to_csv(p, index=False)
    # Vorjahresquartal (30.01.2026) + 364 Tage → 29.01.2027 (nicht das spätere SEC-Datum 03.02.)
    assert Q.next_earnings_estimate(p, today="2026-12-08")["SAP.DE"] == "2027-01-29"


class _R:
    def __init__(self, code):
        self.status_code = code


def test_yahoo_get_retries_on_429_and_switches_host():
    from tools import desk_sources as S
    seen, waits = [], []
    codes = iter([429, 429, 200])

    def get(url):
        seen.append(url)
        return _R(next(codes))
    r = S.yahoo_get("SPY", "5d", tries=3, wait=1, sleep=waits.append, get=get)
    assert r.status_code == 200
    assert "query1" in seen[0] and "query2" in seen[1] and "query1" in seen[2]
    assert waits == [1, 2]


def test_yahoo_get_no_retry_on_404():
    from tools import desk_sources as S
    n = []
    r = S.yahoo_get("XX", "5d", get=lambda u: (n.append(u), _R(404))[1], sleep=lambda s: None)
    assert r.status_code == 404 and len(n) == 1
