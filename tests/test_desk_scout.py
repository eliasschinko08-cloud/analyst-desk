import pandas as pd

from tools import desk_scout as S

IDX = """Form Type   Company Name                                                  CIK         Date Filed  File Name
---------------------------------------------------------------------------------------------------------------------------------------------
4                1 800 FLOWERS COM INC                                         1084869     2026-11-09  edgar/data/1084869/0001437749-26-035725.txt
SCHEDULE 13D     Stride, Inc.                                                  1157408     2026-11-10  edgar/data/1157408/0001213900-26-118179.txt
"""


def test_parse_index_einstellige_form():
    d = S.parse_index(IDX)
    assert list(d["form"]) == ["4", "SCHEDULE 13D"]
    assert d["cik"].iloc[0] == 1084869 and d["datum"].iloc[1] == "2026-11-10"


def test_xml_aus_txt():
    assert S.xml_aus_txt("<SEC-DOCUMENT><XML>\n<ownershipDocument/>\n</XML></SEC-DOCUMENT>") == "<ownershipDocument/>"
    assert S.xml_aus_txt("kein xml") is None


def test_letzte_quartale_meldefrist():
    assert S.letzte_quartale("2026-12-10")[0] == "CY2026Q3"
    assert S.letzte_quartale("2026-11-05")[0] == "CY2026Q2"      # Q3-Meldungen laufen noch
    assert S.letzte_quartale("2027-02-15")[0] == "CY2026Q4"


def _kaeufe(tmp_path, rows):
    p = tmp_path / "k.csv"
    base = {"firma": "X", "cik": 1, "filed": "2026-12-01", "ad": "A", "code": "P", "owner_cik": "", "url": "u"}
    pd.DataFrame([{**base, **r} for r in rows]).to_csv(p, index=False)
    return p


def test_cluster_ohne_plan_und_pennystock(tmp_path):
    p = _kaeufe(tmp_path, [
        {"ticker": "AA", "accession": "1", "trade_date": "2026-12-01", "shares": 1000, "price": 50, "value_usd": 50000,
         "insider": "A", "role": "CEO", "plan_10b5_1": False},
        {"ticker": "AA", "accession": "2", "trade_date": "2026-12-02", "shares": 1000, "price": 50, "value_usd": 50000,
         "insider": "B", "role": "Director", "plan_10b5_1": False},
        {"ticker": "BB", "accession": "3", "trade_date": "2026-12-02", "shares": 1000, "price": 50, "value_usd": 50000,
         "insider": "C", "role": "Director", "plan_10b5_1": True},            # 10b5-1-Plan → raus
        {"ticker": "CC", "accession": "4", "trade_date": "2026-12-02", "shares": 1e6, "price": 0.5, "value_usd": 5e5,
         "insider": "D", "role": "Director", "plan_10b5_1": False},           # unter 1 $ → raus
        {"ticker": "DD", "accession": "5", "trade_date": "2026-09-01", "shares": 1000, "price": 50, "value_usd": 50000,
         "insider": "E", "role": "Director", "plan_10b5_1": False},           # zu alt
        {"ticker": "EE", "accession": "6", "trade_date": "2026-12-02", "shares": 50, "price": 70, "value_usd": 3500,
         "insider": "F", "role": "VP", "plan_10b5_1": False},                 # Kleinstkauf (Mitarbeiterprogramm)
        {"ticker": "EE", "accession": "7", "trade_date": "2026-12-02", "shares": 60, "price": 70, "value_usd": 4200,
         "insider": "G", "role": "SVP", "plan_10b5_1": False},
    ])
    c = S.insider_cluster(p, heute="2026-12-10")
    assert "EE" not in set(c["ticker"])
    assert list(c["ticker"]) == ["AA"]
    assert c["kaeufer"].iloc[0] == 2 and bool(c["chef"].iloc[0])


def test_umsatz_paar_gleiches_konzept(monkeypatch):
    data = {("Revenues", "A"): {1: 200.0, 2: 50.0}, ("Revenues", "B"): {2: 40.0},
            ("RevenueFromContractWithCustomerExcludingAssessedTax", "A"): {1: 150.0},
            ("RevenueFromContractWithCustomerExcludingAssessedTax", "B"): {1: 100.0}}

    def fake(k, p):
        v = data.get((k, p), {})
        return pd.DataFrame({"cik": list(v), "val": list(v.values()), "end": ""})
    monkeypatch.setattr(S, "frame", fake)
    d = S.umsatz_paar("A", "B")
    # CIK 1: nur „RevenueFromContract…“ hat beide Perioden → 150 gegen 100 (nicht 200 „Revenues“ gegen 100)
    assert d.loc[1, "a"] == 150 and d.loc[1, "b"] == 100
    assert d.loc[2, "konzept"] == "Revenues"


def test_protokoll_einmal_je_tag(tmp_path):
    src = tmp_path / "k.csv"
    pd.DataFrame([{"ticker": "AA", "firma": "X", "signale": "s", "punkte_gesamt": 4.5, "schluss": 10.0,
                   "umsatz_usd_20d": 1e7, "im_universum": False, "handelbar": True},
                  {"ticker": "BB", "firma": "Y", "signale": "s", "punkte_gesamt": 9, "schluss": 2.0,
                   "umsatz_usd_20d": 1e5, "im_universum": False, "handelbar": False}]).to_csv(src, index=False)
    log = tmp_path / "log.csv"
    assert S.protokoll(path=log, src=src, jetzt="2026-12-10 18:00Z") == ["S-20261210-AA"]
    assert S.protokoll(path=log, src=src, jetzt="2026-12-10 20:00Z") == []
    assert list(pd.read_csv(log).columns) == S.LOG_COLS


def test_auswertung_einstieg_nach_protokolltag(tmp_path):
    base = tmp_path / "kurse"
    base.mkdir()
    tage = pd.bdate_range("2026-12-01", periods=30).strftime("%Y-%m-%d")
    pd.DataFrame({"date": tage, "open": [10.0 + i for i in range(30)], "high": 1, "low": 1, "close": 1, "volume": 1}).to_csv(base / "AA.csv", index=False)
    pd.DataFrame({"date": tage, "open": 100.0, "high": 1, "low": 1, "close": 1, "volume": 1}).to_csv(base / "SPY.csv", index=False)
    log = tmp_path / "log.csv"
    pd.DataFrame([{"id": "S-20261201-AA", "zeit_utc": "2026-12-01 19:00", "ticker": "AA", "firma": "X", "signale": "s",
                   "punkte": 5, "schluss": 10, "umsatz_usd_20d": 1e7, "im_universum": False}]).to_csv(log, index=False)
    d, s = S.auswertung(log, base)
    r = d.iloc[0]
    assert r["einstieg"] == "2026-12-02" and r["kurs_ein"] == 11.0          # erster Handelstag NACH dem Protokolltag
    assert r["status"] == "fertig" and abs(r["rendite"] - (31 / 11 - 1)) < 1e-9 and abs(r["ueber_spy"] - r["rendite"]) < 1e-9
    assert s["fertig"] == 1


def test_tsd_deutsch():
    assert S.tsd(1_189_000) == "1.189" and S.tsd(55_000) == "55"


def test_protokoll_hoechstens_n_je_tag(tmp_path):
    src = tmp_path / "k.csv"
    rows = [{"ticker": f"T{i}", "firma": "X", "signale": "s", "punkte_gesamt": 5, "schluss": 10.0, "umsatz_usd_20d": 1e7,
             "im_universum": False, "handelbar": True} for i in range(5)]
    pd.DataFrame(rows).to_csv(src, index=False)
    log = tmp_path / "log.csv"
    assert len(S.protokoll(n=3, path=log, src=src, jetzt="2026-12-10 18:00Z")) == 3
    pd.DataFrame(rows[::-1]).to_csv(src, index=False)                 # andere Reihenfolge nach neuer Gewichtung
    assert S.protokoll(n=3, path=log, src=src, jetzt="2026-12-10 21:00Z") == []
