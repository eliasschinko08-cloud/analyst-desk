from tools import desk_firmennews as F


def test_depot_nur_offene_kuerzel(tmp_path):
    docs = [{"id": "a", "data": {"typ": "kauf", "ticker": "aapl", "name": "Apple", "stueck": 3}},
            {"id": "b", "data": {"typ": "kauf", "ticker": "SAP.DE", "name": "SAP", "stueck": 2}},
            {"id": "c", "data": {"typ": "verkauf", "ticker": "SAP.DE", "stueck": 2}},
            {"id": "kurse", "data": {"k": {"AAPL": 200}}},
            {"id": "d", "data": {"typ": "kauf", "ticker": "RHM.DE", "name": "Rheinmetall", "stueck": 1}}]
    paare = F.depot_aus_docs(docs)
    assert paare == [("AAPL", "Apple"), ("RHM.DE", "Rheinmetall")]
    p = tmp_path / "depot.txt"
    assert F.depot_schreiben(paare, p) is True and F.depot_schreiben(paare, p) is False
    text = p.read_text()
    assert "3" not in text.split("\n", 1)[1]                    # keine Mengen in der Liste
    assert F.depot_lesen(p) == paare


def test_suchname_und_us_erkennung():
    assert F._ist_us("AAPL") and F._ist_us("BRK.B") and not F._ist_us("SAP.DE")
    assert F._gdelt_query("Fresenius SE").startswith('"Fresenius"')
    assert F._gdelt_query("Merck KGaA").startswith('"Merck KGaA"')


def test_eu_reihum(tmp_path, monkeypatch):
    monkeypatch.setattr(F, "STAND", tmp_path / "s.json")
    monkeypatch.setattr(F, "NEWS", tmp_path / "n.csv")
    fake = lambda p: {"articles": [{"seendate": "20261213T101500Z", "title": "Rheinmetall erhält Auftrag", "domain": "x.de", "url": "https://x.de/1"}]}
    r = F.eu_laden([("RHM.DE", "Rheinmetall"), ("SAP.DE", "SAP")], budget_s=5, pause=0, get=fake)
    assert r["werte"] == 2 and r["meldungen"] == 2
    import pandas as pd
    d = pd.read_csv(tmp_path / "n.csv")
    assert set(d["ticker"]) == {"RHM.DE", "SAP.DE"} and d["quelle"].iloc[0].endswith("via GDELT")


def test_eu_drosselung_bricht_ab(tmp_path, monkeypatch):
    monkeypatch.setattr(F, "STAND", tmp_path / "s.json")
    monkeypatch.setattr(F, "NEWS", tmp_path / "n.csv")
    monkeypatch.setattr(F.time, "sleep", lambda s: None)
    r = F.eu_laden([("RHM.DE", "Rheinmetall"), ("SAP.DE", "SAP")], budget_s=5, pause=0, get=lambda p: None)
    assert r["werte"] == 0 and r.get("gedrosselt")
    import json
    assert json.loads((tmp_path / "s.json").read_text())["i"] == 0     # Stelle bleibt, nächster Lauf beginnt dort


def test_eu_yahoo_nur_zugeordnete_meldungen(tmp_path, monkeypatch):
    import time as _t
    monkeypatch.setattr(F, "STAND_Y", tmp_path / "y.json")
    monkeypatch.setattr(F, "NEWS", tmp_path / "n.csv")
    jetzt = int(_t.time())
    fake = lambda q: {"news": [
        {"title": "Adidas appoints CIO", "providerPublishTime": jetzt - 3600, "publisher": "Retail Dive", "link": "https://a/1", "relatedTickers": ["ADS.DE"]},
        {"title": "Switchgear market forecast", "providerPublishTime": jetzt - 3600, "publisher": "GNW", "link": "https://a/2", "relatedTickers": ["SU.PA"]},
        {"title": "Adidas alt", "providerPublishTime": jetzt - 10 * 86400, "publisher": "X", "link": "https://a/3", "relatedTickers": ["ADS.DE"]}]}
    r = F.eu_yahoo([("ADS.DE", "adidas AG"), ("SAP.DE", "SAP SE")], max_werte=1, get=fake)
    assert r["werte"] == 1 and r["meldungen"] == 1          # fremde und alte Meldung fallen weg, nur 1 Wert je Lauf
    import json, pandas as pd
    assert json.loads((tmp_path / "y.json").read_text())["i"] == 1      # nächster Lauf beginnt beim zweiten Wert
    assert pd.read_csv(tmp_path / "n.csv")["quelle"].iloc[0] == "Retail Dive via Yahoo"


def test_eu_yahoo_stoppt_ohne_antwort(tmp_path, monkeypatch):
    monkeypatch.setattr(F, "STAND_Y", tmp_path / "y.json")
    monkeypatch.setattr(F, "NEWS", tmp_path / "n.csv")
    r = F.eu_yahoo([("ADS.DE", "adidas AG")], get=lambda q: None)
    assert r["werte"] == 0 and r.get("gestoppt")
