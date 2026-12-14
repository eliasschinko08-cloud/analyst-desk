import pandas as pd

from tools import desk_dq


def test_auslaendischer_emittent_nur_hinweis(tmp_path):
    p = tmp_path / "f.csv"
    pd.DataFrame([{"ticker": "SPOT", "quartal_ende": None}, {"ticker": "XYZ", "quartal_ende": None}]).to_csv(p, index=False)
    out = desk_dq.check_fundamentals(p, today=pd.Timestamp("2026-12-14"))
    st = {o["text"].split(":")[0]: o["stufe"] for o in out}
    assert st["SPOT"] == "Hinweis"
    assert st["XYZ"] == "Warnung"
