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
