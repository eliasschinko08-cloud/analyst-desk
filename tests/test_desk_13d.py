import pandas as pd

from tools import desk_13d_test as T

IDX = """Form Type   Company Name   CIK   Date Filed   File Name
SCHEDULE 13D     Zielfirma Inc.                                             1111     2026-09-17  edgar/data/1/0001-26-000001.txt
SCHEDULE 13D     Aktivist Fonds LP                                          2222     2026-09-17  edgar/data/1/0001-26-000001.txt
SCHEDULE 13D/A   Zielfirma Inc.                                             1111     2026-09-18  edgar/data/1/0001-26-000002.txt
SC 13D           Alte Firma Corp                                            3333     2018-04-02  edgar/data/3/0003-18-000003.txt
"""


def test_parse_idx_only_initial():
    r = T.parse_idx(IDX)
    assert len(r) == 3 and all("/A" not in x["form"] for x in r)
    assert r[0]["cik"] == 1111 and r[0]["filed"] == "2026-09-17"


def test_ereignisse_target_and_overlap():
    m = pd.DataFrame([
        {"cik": 1111, "filed": "2026-09-17", "datei": "edgar/data/1111/a.txt"}, {"cik": 2222, "filed": "2026-09-17", "datei": "edgar/data/2222/a.txt"},
        {"cik": 1111, "filed": "2026-09-25", "datei": "b"},                     # innerhalb 28 Tagen → weg
        {"cik": 1111, "filed": "2026-11-01", "datei": "c"},
        {"cik": 4444, "filed": "2026-09-01", "datei": "edgar/data/4444/d.txt"}, {"cik": 5555, "filed": "2026-09-01", "datei": "edgar/data/5555/d.txt"},  # mehrdeutig
        {"cik": 9999, "filed": "2026-09-01", "datei": "e"},                     # ohne Kürzel
    ])
    ev, st = T.ereignisse(m, {1111: "ZZZ", 4444: "AAA", 5555: "BBB"})
    assert list(ev["meldedatum"]) == ["2026-09-17", "2026-11-01"]
    assert st["mehrdeutig"] == 1 and st["ohne_kuerzel"] == 1 and st["meldungen"] == 5


def test_quartale_only_complete():
    q = T.quartale(2026, heute="2026-12-12")
    assert q[-1] == (2026, 3) and (2026, 4) not in q
