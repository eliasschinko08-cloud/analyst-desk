import json

import pandas as pd

from tools import desk_scalable_pruef as S


def _uni(tmp_path):
    p = tmp_path / "u.csv"
    pd.DataFrame([{"ticker": "AZN.L", "markt": "EUROPA"}, {"ticker": "NESN.SW", "markt": "EUROPA"},
                  {"ticker": "AAPL", "markt": "US"}]).to_csv(p, index=False)
    return p


def test_uebernehmen_und_upsert(tmp_path):
    f = tmp_path / "db.json"
    f.write_text(json.dumps({"docs": [
        {"id": "t-1", "data": {"typ": "kauf", "ticker": "AAPL", "stueck": 1}},
        {"id": "scalable", "data": {"e": {"AZN.L": {"s": "ja", "am": "2026-12-19"},
                                          "NESN.SW": {"s": "nein", "am": "2026-12-19"},
                                          "AAPL": {"s": "ja", "am": "2026-12-19"},
                                          "XXX": {"s": "vielleicht", "am": "2026-12-19"}}}}]}))
    h = tmp_path / "h.csv"
    g = S.uebernehmen(S.eintraege(S.docs_lesen(f)), h, _uni(tmp_path))
    assert g == ["AZN.L", "NESN.SW"]                     # US-Wert und ungültiger Status ignoriert
    d = pd.read_csv(h, dtype=str).fillna("")
    assert dict(zip(d["ticker"], d["status"])) == {"AZN.L": "bestätigt", "NESN.SW": "nicht handelbar"}
    assert S.uebernehmen(S.eintraege(S.docs_lesen(f)), h, _uni(tmp_path)) == []   # unverändert
    e = {"NESN.SW": {"s": "ja", "am": "2026-12-20"}}
    assert S.uebernehmen(e, h, _uni(tmp_path)) == ["NESN.SW"]
    d = pd.read_csv(h, dtype=str).fillna("")
    assert len(d) == 2 and d.set_index("ticker").loc["NESN.SW", "status"] == "bestätigt"


def test_ohne_dokument(tmp_path):
    assert S.eintraege([{"id": "t-1", "data": {"typ": "kauf"}}]) == {}
