from tools import desk_dividenden as DV


def _j():
    return {"chart": {"result": [{"meta": {"exchangeTimezoneName": "America/New_York"},
                                  "events": {"dividends": {"1": {"amount": 1.0, "date": 1735740000}, "2": {"amount": 1.2, "date": 1767276000},
                                                           "3": {"amount": 1.3, "date": 1783000000}}}}]}}


def test_parse_sortiert():
    d = DV.parse(_j())
    assert [x["betrag"] for x in d] == [1.0, 1.2, 1.3] and d[0]["ex"] < d[-1]["ex"]


def test_kennzahlen_12_monate():
    d = DV.parse(_j())
    k = DV.kennzahlen(d, 50.0, "2026-07-15")
    assert k["anzahl_12m"] == 2 and abs(k["summe_12m"] - 2.5) < 1e-9 and abs(k["rendite_12m"] - 0.05) < 1e-9


def test_ohne_dividende():
    k = DV.kennzahlen([], 50.0, "2026-07-15")
    assert k["rendite_12m"] is None and k["letzte"] is None


def test_laden_mit_ersatz(tmp_path):
    class R:
        status_code = 200

        def json(self):
            return _j()
    st = DV.laden(["ABBV"], prices=tmp_path, out=tmp_path / "d.json", pause=0, neu=True, get=lambda u: R())
    assert st["werte"] == 1 and DV.app_daten(tmp_path / "d.json")["werte"]["ABBV"]["ausschuettungen"]
