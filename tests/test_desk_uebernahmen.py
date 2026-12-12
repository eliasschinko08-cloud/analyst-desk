from tools import desk_uebernahmen as U


class _R:
    def __init__(self, j):
        self._j = j

    def json(self):
        return self._j


def test_findet_uebernahme_formulare(tmp_path, monkeypatch):
    monkeypatch.setattr(U, "OUT", tmp_path / "u.csv")
    monkeypatch.setattr(U, "cik_map", lambda: {"ZS": 1713683})
    j = {"filings": {"recent": {"form": ["425", "10-Q", "DEFA14A"], "filingDate": ["2099-01-01", "2099-01-01", "2099-01-01"],
                                "accessionNumber": ["0001-26-1", "0001-26-2", "0001-26-3"], "primaryDocument": ["a.htm", "b.htm", "c.htm"]}}}
    r = U.pruefen(tickers=["ZS"], get=lambda u: _R(j), pause=0)
    assert r["werte_mit_treffern"] == {"ZS": "425"} and r["meldungen"] == 1
