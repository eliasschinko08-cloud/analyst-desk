import pandas as pd

from tools import desk_finnhub as F


class _R:
    def __init__(self, j):
        self.status_code, self._j = 200, j

    def json(self):
        return self._j


def test_lauf_und_je_wert(tmp_path, monkeypatch):
    monkeypatch.setattr(F, "OUT", tmp_path)

    def get(u, p):
        if u.endswith("stock/earnings"):
            return _R([{"period": "2026-09-30", "actual": 1.92, "estimate": 1.77, "surprisePercent": 8.2},
                       {"period": "2026-06-30", "actual": 2.0, "estimate": 2.1, "surprisePercent": -4.8}])
        return _R([{"period": "2026-12-01", "strongBuy": 5, "buy": 10, "hold": 3, "sell": 1, "strongSell": 0}])
    r = F.lauf(["ORCL"], get=get, pause=0)
    assert r["ueberraschungen"] == 2 and r["empfehlungen"] == 1
    j = F.je_wert()["ORCL"]
    assert j["serie_positiv"] == 1 and j["empfehlung"]["kaufen"] == 15 and j["empfehlung"]["n"] == 19


def test_kennzahlen_und_nachrichten(tmp_path, monkeypatch):
    monkeypatch.setattr(F, "OUT", tmp_path)

    def get(u, p):
        if u.endswith("stock/metric"):
            return _R({"metric": {"peExclExtraTTM": 15.9, "forwardPE": 14.0, "beta": 1.88}})
        if u.endswith("stock/peers"):
            return _R(["ORCL", "MSFT", "NOW"])
        return _R([{"datetime": 1797064200, "headline": "Titel", "source": "X", "url": "u", "id": 1}])
    assert F.kennzahlen(["ORCL"], get=get, pause=0)["werte"] == 1
    assert F.nachrichten(["ORCL"], get=get, pause=0)["meldungen"] == 1
    j = F.je_wert()["ORCL"]
    assert j["bewertung"]["kgv_erwartet"] == 14.0 and j["bewertung"]["vergleich"] == "MSFT NOW"
    assert j["nachrichten"][0]["titel"] == "Titel"
