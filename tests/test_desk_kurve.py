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
