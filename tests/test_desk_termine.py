from tools import desk_termine as T

CSV = "symbol,name,reportDate,fiscalDateEnding,estimate,currency,timeOfTheDay\r\nLULU,LULULEMON,2026-12-08,2026-10-31,0.98,USD,post-market\r\n"


def test_parse_av():
    d = T.parse_av(CSV, now="x")
    assert d.iloc[0]["ticker"] == "LULU" and d.iloc[0]["zeit"] == "nach Börse" and d.iloc[0]["eps_konsens"] == 0.98


def test_ingest_ersetzt_kuenftigen_termin(tmp_path):
    p = tmp_path / "t.csv"
    T.ingest(CSV.replace("2026-12-08", "2099-01-05"), out=p)
    T.ingest(CSV.replace("2026-12-08", "2099-01-07"), out=p)
    u = T.upcoming(p, today="2098-12-01")
    assert u["LULU"]["datum"] == "2099-01-07"


def test_finnhub_adr_ordnet_heimatwert_zu(tmp_path, monkeypatch):
    """Einzelabfrage über das US-Kürzel; Zeilen der Heimatnotiz landen unter dem Universums-Ticker, markiert sekundär."""
    import pandas as pd
    from tools import desk_termine as T
    karte = tmp_path / "adr.csv"
    pd.DataFrame({"ticker": ["SAP.DE", "BA.L"], "adr": ["SAP", "BAESY"], "name_finnhub": ["SAP SE", "BAE"],
                  "geprueft": ["2026-12-17"] * 2}).to_csv(karte, index=False)

    class R:
        status_code = 200
        def __init__(self, js): self._js = js
        def json(self): return self._js

    def get(url, params):
        if params["symbol"] == "SAP":
            return R({"earningsCalendar": [{"symbol": "SAP.DE", "date": "2099-01-28", "hour": "amc", "quarter": 4,
                                            "year": 2098, "epsEstimate": 2.0, "revenueEstimate": 1e10}]})
        return R({"earningsCalendar": []})

    out = tmp_path / "termine.csv"
    r = T.fetch_finnhub_adr(out=out, get=get, karte=karte, pause=0)
    assert r["eingespielt"] == 1 and r["ohne_termin"] == ["BA.L"]
    d = pd.read_csv(out)
    assert d.loc[0, "ticker"] == "SAP.DE" and d.loc[0, "datum"] == "2099-01-28"
    assert d.loc[0, "quelle"] == "Finnhub (ADR SAP → SAP.DE), sekundär"
    # zweiter Lauf: SAP ist frisch abgerufen und wird übersprungen, BA.L (kein Termin) erneut gefragt
    r2 = T.fetch_finnhub_adr(out=out, get=get, karte=karte, pause=0)
    assert r2["abgefragt"] == 1


def test_termin_zweifel_liest_liste(tmp_path):
    from tools import desk_quant as Q
    p = tmp_path / "z.csv"
    p.write_text('ticker,seit,grund\nBMW.DE,2026-12-17,"Quellen widersprechen"\n')
    assert Q.termin_zweifel(p) == {"BMW.DE": "Quellen widersprechen"}
    assert Q.termin_zweifel(tmp_path / "fehlt.csv") == {}
