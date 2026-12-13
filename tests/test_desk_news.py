from datetime import date

from tools import desk_news as N


def test_schlagzeile_richtung():
    assert N.schlagzeile("Goldman downgrades Boeing")[0] == "negativ"
    assert N.schlagzeile("Glaukos: HC Wainwright raises price target to $280")[0] == "positiv"
    r, s, tr = N.schlagzeile("Apple beats estimates but cuts guidance")
    assert r == "gemischt" and s == 2 and "Erwartung übertroffen" in tr
    assert N.schlagzeile("Five things to watch this week") == ("unklar", 1, [])


def test_feed_regeln():
    pm = {"S": {"ticker": "S", "prognose": "angehoben", "umsatz_yoy": 21.0}}
    it = N._feed_item({"art": "Ergebnismeldung (8-K 2.02)", "ticker": "S", "veroeffentlicht": "2026-12-03 21:12"}, pm)
    assert it["richtung"] == "positiv" and it["staerke"] == 3
    kauf = N._feed_item({"art": "Insider-Kauf", "ticker": "X", "text": "Jane Doe (CEO) kauft 300.000 $"}, {})
    assert kauf["richtung"] == "positiv" and kauf["staerke"] == 3
    plan = N._feed_item({"art": "Insider-Verkauf", "ticker": "X", "text": "verkauft 5.000.000 $ (Plan 10b5-1)"}, {})
    assert plan["richtung"] == "neutral"
    fed = N._feed_item({"art": "Notenbank (Fed)", "text": "FOMC statement"}, {})
    assert fed["kategorie"] == "Markt" and fed["ticker"] is None


def test_impact_fenster_und_termine():
    q = {"feed": [{"art": "Makrodaten", "veroeffentlicht": "2026-11-01"}, {"art": "Makrodaten", "veroeffentlicht": "2026-12-12"}],
         "finnhub": {"AAPL": {"nachrichten": [{"zeit_utc": "2026-12-12T10:00", "titel": "Apple upgraded", "quelle": "X"}]}},
         "termine": {"AAPL": {"datum": "2026-12-16"}, "MSFT": {"datum": "2027-02-01"}},
         "wirtschaftskalender": [{"datum": "2026-12-15", "tage_bis": 2, "ereignis": "CPI"}]}
    out = N.impact(q, heute=date(2026, 12, 13))
    arten = [x["art"] for x in out["items"]]
    assert arten.count("Makrodaten") == 1  # älter als 14 Tage fällt weg
    assert "Zahlentermin" in arten and not any(x["ticker"] == "MSFT" for x in out["items"])
    termin = next(x for x in out["items"] if x["art"] == "Zahlentermin")
    assert termin["richtung"] == "Risiko" and termin["staerke"] == 3
    assert next(x for x in out["items"] if x["art"] == "Wirtschaftstermin")["staerke"] == 2
    assert out["regeln"] and set(out["positionen"]) == {"idee", "papier", "watchlist", "depot"}


def test_markt_nachrichten(tmp_path):
    import pandas as pd
    p = tmp_path / "allgemein.csv"
    pd.DataFrame([{"zeit_utc": "2026-12-12 10:00", "titel": "Fed signals rate cut pause as inflation stays sticky", "quelle": "X", "url": "u", "id": 1},
                  {"zeit_utc": "2026-12-12 11:00", "titel": "AI is changing how shoppers find gifts", "quelle": "X", "url": "u", "id": 2},
                  {"zeit_utc": "2026-11-01 11:00", "titel": "Oil jumps on OPEC cut", "quelle": "X", "url": "u", "id": 3}]).to_csv(p, index=False)
    out = N._markt_nachrichten("2026-11-29", p)
    assert len(out) == 1 and out[0]["staerke"] == 2 and out[0]["kategorie"] == "Markt"
    assert "Zinsen/Fed" in out[0]["begruendung"] and "Inflation" in out[0]["begruendung"]


def test_schlagzeile_deutsch():
    from tools.desk_news import schlagzeile
    assert schlagzeile("SAP senkt Prognose")[0] == "negativ"
    assert schlagzeile("Allianz hebt Ausblick an")[:2] == ("positiv", 2)
    assert schlagzeile("Rheinmetall erhält Großauftrag")[0] == "positiv"
