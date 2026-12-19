"""_mit_filing: neueres Quartal aus sec_luecken.csv nur anhängen, wenn jünger als companyfacts (19.12.2026)."""
import pandas as pd

from tools.desk_app import _mit_filing


def test_mit_filing(tmp_path):
    p = tmp_path / "sec_luecken.csv"
    pd.DataFrame([
        {"ticker": "CEG", "form": "10-Q", "eingereicht": "2026-11-09", "periode_ende": "2026-09-30", "kennzahl": "umsatz_q", "wert": 100.0, "quelle_url": "u", "herleitung": ""},
        {"ticker": "CEG", "form": "10-Q", "eingereicht": "2026-11-09", "periode_ende": "2026-09-30", "kennzahl": "op_ergebnis_q", "wert": 25.0, "quelle_url": "u", "herleitung": ""},
        {"ticker": "OLD", "form": "10-Q", "eingereicht": "2026-05-01", "periode_ende": "2026-03-31", "kennzahl": "umsatz_q", "wert": 5.0, "quelle_url": "u", "herleitung": ""},
    ]).to_csv(p, index=False)
    f = pd.DataFrame({"ticker": ["CEG", "OLD", "NBIS"], "quartal_ende": ["2026-06-30", "2026-06-30", None]})
    r = _mit_filing(f, p)
    g = r.set_index("ticker")["filing"]
    assert g["CEG"]["periode_ende"] == "2026-09-30" and abs(g["CEG"]["op_marge"] - 0.25) < 1e-9
    assert g["CEG"]["netto_marge"] is None
    assert g["OLD"] is None and g["NBIS"] is None
