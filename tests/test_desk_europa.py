import pandas as pd
from tools import desk_check as C, desk_order as O, desk_paper as P


def test_fx_je_eur_kreuzkurse(tmp_path, monkeypatch):
    m = tmp_path / "macro"; m.mkdir()
    pd.DataFrame({"date": ["2026-12-04"], "v": [1.10]}).to_csv(m / "DEXUSEU.csv", index=False)
    pd.DataFrame({"date": ["2026-12-04"], "v": [1.30]}).to_csv(m / "DEXUSUK.csv", index=False)   # USD je GBP
    pd.DataFrame({"date": ["2026-12-04"], "v": [0.80]}).to_csv(m / "DEXSZUS.csv", index=False)   # CHF je USD
    monkeypatch.setattr(O, "FX", m / "DEXUSEU.csv")
    assert round(O.fx_je_eur("GBP").iloc[-1], 4) == round(1.10 / 1.30, 4)
    assert round(O.fx_je_eur("GBp").iloc[-1], 2) == round(110 / 1.30, 2)          # Pence
    assert round(O.fx_je_eur("CHF").iloc[-1], 4) == 0.88
    assert O.fx_je_eur("JPY").empty


def test_scalable_pflicht_europa(tmp_path, monkeypatch):
    uni = pd.DataFrame({"ticker": ["AZN.L", "SAP.DE"], "markt": ["EUROPA", "XETRA"], "status": ["aktiv", "aktiv"],
                        "sector": ["Gesundheit", "Technologie"]})
    monkeypatch.setattr(C, "_scalable", lambda path=None: {"SAP.DE": "nicht handelbar"})
    sig = pd.DataFrame([{c: "" for c in C.COLS}])
    base = {"published_utc": "2026-12-14T07:00:00Z", "direction": "long", "stop_pct": 0.06, "target_pct": 0.1, "max_days": 20,
            "conviction": 2, "category": next(iter(C.CATS))}
    rows = [{**{c: "" for c in C.COLS}, **base, "id": "D-1", "ticker": "AZN.L"}, {**{c: "" for c in C.COLS}, **base, "id": "D-2", "ticker": "SAP.DE"}]
    err = C.check_rows(pd.DataFrame(rows)[C.COLS], uni)
    assert any("D-1" in e and "Scalable" in e for e in err) and any("D-2" in e and "Scalable" in e for e in err)
    alt = [{**r, "published_utc": "2026-12-10T07:00:00Z"} for r in rows]             # vor dem Stichtag: keine Rückwirkung
    assert not any("Scalable" in e for e in C.check_rows(pd.DataFrame(alt)[C.COLS], uni))
