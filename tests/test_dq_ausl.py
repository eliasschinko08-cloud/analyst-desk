import pandas as pd

from tools import desk_dq


def test_auslaendischer_emittent_nur_hinweis(tmp_path):
    p = tmp_path / "f.csv"
    pd.DataFrame([{"ticker": "SPOT", "quartal_ende": None}, {"ticker": "XYZ", "quartal_ende": None}]).to_csv(p, index=False)
    out = desk_dq.check_fundamentals(p, today=pd.Timestamp("2026-12-14"))
    st = {o["text"].split(":")[0]: o["stufe"] for o in out}
    assert st["SPOT"] == "Hinweis"
    assert st["XYZ"] == "Warnung"


def test_umcsent_verzoegert_keine_warnung(tmp_path):
    for n in ("UMCSENT", "UNRATE"):
        pd.DataFrame({"date": ["2026-10-01"], "v": [48.0]}).to_csv(tmp_path / f"{n}.csv", index=False)
    out = desk_dq.check_macro(tmp_path, today=pd.Timestamp("2026-12-18"))
    warn = {o["datei"].split("/")[-1] for o in out if o["stufe"] == "Warnung"}
    assert warn == {"UNRATE.csv"}   # 78 Tage: UNRATE über 75, UMCSENT (Grenze 100) nicht


def test_ohlc_widerspruch_und_wkn_kalender(tmp_path):
    tage = pd.bdate_range("2026-03-02", periods=6).strftime("%Y-%m-%d")
    k = {"open": 10, "high": 11, "low": 9, "close": 10.5}
    for n in ("SAP.DE", "BAS.DE", "A3GMKD"):
        rows = [{"date": t, **k} for t in tage]
        if n == "SAP.DE":
            rows[0] = {"date": tage[0], "open": 11.5, "high": 11, "low": 9, "close": 10.5}
        pd.DataFrame(rows).to_csv(tmp_path / f"{n}.csv", index=False)
    pd.DataFrame([{"date": t, **k} for t in tage[:3]]).to_csv(tmp_path / "AAPL.csv", index=False)
    out = desk_dq.check_prices(tmp_path)
    fehler = [o for o in out if o["stufe"] == "Fehler"]
    assert len(fehler) == 1 and "SAP.DE" in fehler[0]["datei"]
    assert not [o for o in out if "A3GMKD" in o["datei"]]   # WKN-ETP läuft im DE-Kalender, keine Lücke
