import pandas as pd

from tools import desk_kurve as K


def test_kurve_heute_und_vergleich(tmp_path):
    tage = pd.bdate_range("2025-01-01", "2026-12-11").strftime("%Y-%m-%d")
    for i, (sid, lab, j) in enumerate(K.KURVE):
        pd.DataFrame({"date": tage, "value": [4.0 + i * 0.1] * len(tage)}).to_csv(tmp_path / f"{sid}.csv", index=False)
    k = K.kurve(tmp_path)
    assert k["stand"] == "2026-12-11" and len(k["heute"]) == len(K.KURVE)
    assert k["heute"][0] == 4.0 and abs(k["spread_10j_2j"] - (0.8 - 0.4)) < 1e-9
    assert k["vor_1j"][0] == 4.0


def test_kurve_zu_wenig_daten(tmp_path):
    assert K.kurve(tmp_path) == {}


def test_ezb_kurve_zuordnung(tmp_path):
    p = tmp_path / "e.csv"
    tage = pd.bdate_range("2025-11-01", "2026-12-11")
    pd.DataFrame({"datum": tage.strftime("%Y-%m-%d"), **{lz: [2.0 + i * 0.1] * len(tage) for i, (lz, _) in enumerate(K.EZB)}}).to_csv(p, index=False)
    e = K.ezb_kurve(p)
    assert e["us_id"][0] == "DGS3MO" and e["heute"][0] == 2.0 and len(e["vor_1j"]) == len(K.EZB)
