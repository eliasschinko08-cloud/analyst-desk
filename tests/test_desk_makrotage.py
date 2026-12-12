import numpy as np
import pandas as pd

from tools import desk_makrotage as M


def test_folgetag_variante(tmp_path):
    pr = tmp_path / "p"; pr.mkdir()
    d = pd.bdate_range("2026-12-01", periods=40)
    c = np.linspace(100, 120, 40)
    pd.DataFrame({"date": d.strftime("%Y-%m-%d"), "open": c, "high": c * 1.001, "low": c * 0.999, "close": c}).to_csv(pr / "AAA.csv", index=False)
    (tmp_path / "t.csv").write_text("datum,art,quelle\n2026-12-09,FOMC,x\n")
    pd.DataFrame([{"id": "D-1", "published_utc": "2026-12-08T22:00:00Z", "ticker": "AAA", "stop_pct": 0.05, "target_pct": 0.5,
                   "max_days": 5}]).to_csv(tmp_path / "s.csv", index=False)
    m = M.messung({"Idee": tmp_path / "s.csv"}, prices=pr, termine_path=tmp_path / "t.csv", universe=None)
    assert m["faelle"] == 1 and m["abgeschlossen"] == 1
    f = m["liste"][0]
    assert f["einstieg"] == "2026-12-09" and f["termin"] == "FOMC"
    assert f["netto_termintag"] != f["netto_folgetag"]
    assert any("FOMC" in x for x in M.markdown(m))
