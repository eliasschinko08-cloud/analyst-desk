from tools import desk_geldmarkt as G


def test_parse_nyfed():
    js = {"refRates": [{"effectiveDate": "2026-12-10", "type": "EFFR", "percentRate": 4.14, "targetRateFrom": 4.0, "targetRateTo": 4.25},
                       {"effectiveDate": "2026-12-09", "type": "EFFR", "percentRate": 4.13}]}
    d = G.parse_nyfed(js)
    assert list(d["date"]) == ["2026-12-09", "2026-12-10"] and d["value"].iloc[-1] == 4.14


def test_parse_weltbank_ohne_leere_werte():
    js = [{"page": 1}, [{"indicator": {"id": "FP.CPI.TOTL.ZG"}, "countryiso3code": "DEU", "date": "2025", "value": 2.17},
                        {"indicator": {"id": "FP.CPI.TOTL.ZG"}, "countryiso3code": "USA", "date": "2025", "value": None}]]
    r = G.parse_weltbank(js)
    assert r == [{"iso3": "DEU", "indikator": "FP.CPI.TOTL.ZG", "jahr": 2025, "wert": 2.17}]
    assert G.parse_weltbank([{"message": "fehler"}]) == []


def test_uebersicht(tmp_path):
    (tmp_path / "NYFED_SOFR.csv").write_text("date,value\n2026-11-01,3.90\n2026-12-10,4.15\n")
    (tmp_path / "NYFED_EFFR.csv").write_text("date,value,ziel_von,ziel_bis\n2026-11-01,3.88,3.75,4.0\n2026-12-10,4.14,4.0,4.25\n")
    wb = tmp_path / "wb.csv"
    wb.write_text("iso3,land,indikator,jahr,wert,abgerufen_utc\nDEU,Deutschland,FP.CPI.TOTL.ZG,2024,2.5,x\nDEU,Deutschland,FP.CPI.TOTL.ZG,2025,2.2,x\n")
    u = G.uebersicht(tmp_path, wb)
    gm = u["geldmarkt"]
    assert gm["SOFR"]["wert"] == 4.15 and gm["SOFR"]["veraend_1m"] == 0.25
    assert gm["EFFR"]["ziel"] == [4.0, 4.25] and gm["abstand_sofr_effr_bp"] == 1.0
    de = u["laender"]["zeilen"][0]
    assert de["land"] == "Deutschland" and de["FP.CPI.TOTL.ZG"] == {"wert": 2.2, "jahr": 2025}
