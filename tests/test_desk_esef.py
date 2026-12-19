"""Offline-Tests für tools/desk_esef.py – kein Netz (FakeClient mit selbstgebautem xBRL-JSON)."""
from __future__ import annotations

import csv


from tools import desk_esef as E

LEI = "529900D6BF99LW9R2E68"   # LEI der SAP SE (laut filings.xbrl.org-Entity); Testwerte selbst sind erfunden


def fakt(concept, wert, period, unit="iso4217:EUR", decimals=-6, **dims):
    d = {"concept": concept, "entity": f"lei:{LEI}", "period": period, "unit": unit, **dims}
    return {"value": str(wert), "decimals": decimals, "dimensions": d}


JAHR = "2024-01-01T00:00:00/2025-01-01T00:00:00"
VJ = "2023-01-01T00:00:00/2024-01-01T00:00:00"
HJ = "2025-01-01T00:00:00/2025-07-01T00:00:00"


def doc_jahr():
    return {"documentInfo": {"documentType": "https://xbrl.org/2021/xbrl-json"}, "facts": {
        "f1": {**fakt("ifrs-full:Revenue", 0, JAHR), "value": 34176000000.0},   # Zahl statt Text
        "f2": fakt("ifrs-full:Revenue", 31207000000, VJ),
        # Segmentwert mit Dimension → muss ignoriert werden
        "f3": fakt("ifrs-full:Revenue", 999, JAHR, **{"ifrs-full:SegmentsAxis": "sap:CloudMember"}),
        "f4": fakt("ifrs-full:ProfitLossFromOperatingActivities", 4665000000, JAHR),
        "f5": fakt("ifrs-full:Equity", 43902000000, "2025-01-01T00:00:00"),
        # Eigenkapitalkomponente (Dimension) → ignoriert
        "f6": fakt("ifrs-full:Equity", 1, "2025-01-01T00:00:00", **{"ifrs-full:ComponentsOfEquityAxis": "x"}),
        "f7": fakt("ifrs-full:CashAndCashEquivalents", 9609000000, "2025-01-01T00:00:00"),
        "f8": fakt("ifrs-full:Assets", 5, JAHR),                     # nicht gesucht
        "f9": {"value": None, "dimensions": {"concept": "ifrs-full:ProfitLoss", "period": JAHR}},  # nil
        "f10": fakt("ifrs-full:Revenue", 34176000000, JAHR, decimals=-3),  # Duplikat, genauer
        "f11": fakt("ifrs-full:RevenueFromContractsWithCustomers", 1, JAHR),  # Ersatzelement, Revenue gewinnt
    }}


def doc_halbjahr():
    return {"facts": {
        "h1": fakt("ifrs-full:Revenue", 17000000000, HJ),
        "h2": fakt("ifrs-full:ProfitLoss", 2000000000, HJ),
    }}


def test_periode_exklusives_ende():
    assert E.periode(JAHR) == ("2024-12-31", "12M")
    assert E.periode(HJ) == ("2025-06-30", "6M")
    assert E.periode("2025-01-01T00:00:00") == ("2024-12-31", "stichtag")
    assert E.periode("2024-12-31") == ("2024-12-31", "stichtag")


def test_parser_ignoriert_dimensionen_und_waehlt():
    z = E.lies_fakten(doc_jahr())
    idx = {(r["kennzahl"], r["periode_ende"], r["dauer"]): r for r in z}
    u = idx[("umsatz", "2024-12-31", "12M")]
    assert u["wert"] == "34176000000" and u["waehrung"] == "EUR"
    assert u["decimals"] == -3                                     # genauerer Duplikat-Fakt
    assert idx[("umsatz", "2023-12-31", "12M")]["wert"] == "31207000000"
    assert idx[("eigenkapital", "2024-12-31", "stichtag")]["wert"] == "43902000000"
    assert idx[("zahlungsmittel", "2024-12-31", "stichtag")]["wert"] == "9609000000"
    assert idx[("operatives_ergebnis", "2024-12-31", "12M")]["wert"] == "4665000000"
    assert not any(r["wert"] in ("999", "1", "5") for r in z)      # Dimensionen/Ersatz/fremde Elemente
    assert not any(r["kennzahl"] == "jahresergebnis" for r in z)   # nil-Wert
    assert len([r for r in z if r["kennzahl"] == "umsatz"]) == 2


def test_widerspruechliche_duplikate_verworfen():
    d = {"facts": {"a": fakt("ifrs-full:Revenue", 100000000, JAHR),
                   "b": fakt("ifrs-full:Revenue", 900000000, JAHR)}}
    assert E.lies_fakten(d) == []


def test_ist_halbjahr():
    assert E.ist_halbjahr(E.lies_fakten(doc_halbjahr()), "2025-06-30")
    assert not E.ist_halbjahr(E.lies_fakten(doc_jahr()), "2024-12-31")


def filing(fid, pe, added, json_url=True):
    a = {"fxo_id": f"{LEI}-{pe}-ESEF-DE-{fid}", "period_end": pe, "date_added": added, "country": "DE",
         "json_url": f"/{LEI}/{pe}/ESEF/DE/{fid}/x.json" if json_url else None}
    return {"type": "filing", "id": str(fid), "attributes": a}


def test_sortierung_neuester_bericht():
    fs = [filing(0, "2023-12-31", "2024-03-01"), filing(0, "2024-12-31", "2025-03-01"),
          filing(1, "2024-12-31", "2025-04-01"), filing(0, "2025-06-30", "2025-08-01", json_url=False)]
    s = E.sortiere_berichte(fs)
    assert [f["attributes"]["fxo_id"][-1] for f in s][:1] == ["1"]   # neuester Upload zum neuesten Stichtag mit JSON
    assert s[0]["attributes"]["period_end"] == "2024-12-31" and len(s) == 3


def test_norm_name_und_lei_wahl():
    assert E.norm_name("SAP SE") == E.norm_name("SAP") == "sap"
    assert E.norm_name("Fresenius SE & Co. KGaA") == E.norm_name("Fresenius SE")
    assert E.norm_name("A.P. Møller - Mærsk A/S") == E.norm_name("A.P. Møller - Mærsk")
    ents = [{"id": "1", "attributes": {"name": "SAP SE", "identifier": LEI}},
            {"id": "2", "attributes": {"name": "SAP Fioneer GmbH", "identifier": "549300AAAAAAAAAAAA00"}}]
    assert E.waehle_lei("SAP", ents) == LEI
    # zwei verschiedene LEIs mit gleichem Namen → unsicher → leer
    ents.append({"id": "3", "attributes": {"name": "SAP AG", "identifier": "549300BBBBBBBBBBBB00"}})
    assert E.waehle_lei("SAP", ents) == ""
    assert E.waehle_lei("Siemens", [{"attributes": {"name": "Siemens Energy AG", "identifier": LEI}}]) == ""


class FakeClient:
    """Antwortet je URL-Muster mit festen Daten; zählt Abrufe wie der echte Client."""

    def __init__(self, filings, docs):
        self.filings, self.docs, self.anfragen, self.urls = filings, docs, 0, []

    def hole_json(self, url, ttl=None):
        self.anfragen += 1
        self.urls.append(url)
        if url.split("?")[0].endswith("/filings"):
            assert f"/api/entities/{LEI}/filings" in url
            return {"data": self.filings}, "2026-12-19T00:00:00Z"
        if "/api/entities" in url:
            return {"data": [{"id": "9", "attributes": {"name": "SAP SE", "identifier": LEI}}]}, "2026-12-19T00:00:00Z"
        for k, d in self.docs.items():
            if k in url:
                return d, "2026-12-19T01:00:00Z"
        raise RuntimeError("unbekannt " + url)


def test_halbjahr_dann_jahresbericht(tmp_path, monkeypatch):
    fs = [filing(0, "2024-12-31", "2025-03-01"), filing(0, "2025-06-30", "2025-08-01"),
          filing(0, "2023-12-31", "2024-03-01")]
    c = FakeClient(fs, {"2025-06-30": doc_halbjahr(), "2024-12-31": doc_jahr()})
    z = E.kennzahlen_fuer(c, "SAP.DE", LEI)
    perioden = {(r["kennzahl"], r["dauer"], r["periode_ende"]) for r in z}
    assert ("umsatz", "6M", "2025-06-30") in perioden and ("umsatz", "12M", "2024-12-31") in perioden
    assert not any("2023-12-31/" in u for u in c.urls)                # älterer Bericht nicht geladen
    assert all(r["quelle_url"].startswith("https://filings.xbrl.org/") for r in z)


def test_lauf_schreibt_csvs(tmp_path, monkeypatch):
    uni = tmp_path / "universe.csv"
    uni.write_text("ticker,name,sector,industry,markt,status,isin,waehrung\n"
                   "SAP.DE,SAP,T,S,XETRA,aktiv,,EUR\nAAPL,Apple,T,H,US,aktiv,,USD\n"
                   "NESN.SW,Nestlé,K,N,EUROPA,aktiv,,CHF\n", encoding="utf-8")
    monkeypatch.setattr(E, "UNIVERSE", uni)
    monkeypatch.setattr(E, "LEI_CSV", tmp_path / "lei.csv")
    monkeypatch.setattr(E, "KZ_CSV", tmp_path / "kz.csv")
    c = FakeClient([filing(0, "2024-12-31", "2025-03-01")], {"2024-12-31": doc_jahr()})
    erg = E.lauf(client=c)
    assert erg["werte"] == 2 and erg["mit_daten"] == ["SAP.DE"] and erg["ohne_daten"] == ["NESN.SW"]
    lei = list(csv.DictReader(open(tmp_path / "lei.csv", encoding="utf-8")))
    assert [(r["ticker"], r["lei"]) for r in lei] == [("SAP.DE", LEI)]      # Nestlé: kein exakter Treffer
    kz = list(csv.DictReader(open(tmp_path / "kz.csv", encoding="utf-8")))
    assert list(kz[0]) == E.KZ_FELDER
    assert {r["ticker"] for r in kz} == {"SAP.DE"}
    # Zweiter Teillauf für einen anderen Ticker lässt SAP-Zeilen stehen
    E.lauf(ticker=["NESN.SW"], client=c)
    assert {r["ticker"] for r in csv.DictReader(open(tmp_path / "kz.csv", encoding="utf-8"))} == {"SAP.DE"}


def test_lies_europa_echtes_universum():
    w = E.lies_europa()
    assert w and all(r["markt"] in E.MAERKTE for r in w)
    assert any(r["ticker"] == "SAP.DE" for r in w)


def test_client_cache_ohne_netz(tmp_path):
    c = E.Client(cache=tmp_path, abstand=0, session=object())   # Session ohne get → Netz würde scheitern
    url = "https://filings.xbrl.org/x/y.json"
    p = c._pfad(url)
    p.parent.mkdir(parents=True)
    import gzip
    p.write_bytes(gzip.compress(b'{"facts": {}}'))
    p.with_name(p.name.replace(".json.gz", ".meta")).write_text('{"abgerufen_utc": "2026-12-19T00:00:00Z", "ts": 0}')
    assert c.hole_json(url) == ({"facts": {}}, "2026-12-19T00:00:00Z")
    assert c.anfragen == 0


def test_netzfehler_wird_gemeldet_und_bricht_ab(tmp_path):
    class Tot:
        anfragen = 0

        def hole_json(self, url, ttl=None):
            self.anfragen += 1
            raise RuntimeError("Connection reset")
    werte = [{"ticker": f"T{i}", "name": f"Firma {i}"} for i in range(6)]
    fehler = {}
    c = Tot()
    assert E.ordne_lei_zu(c, werte, {}, fehler) == {}
    assert set(fehler) == {f"T{i}" for i in range(6)}
    assert "nicht erreichbar" in fehler["T5"] and c.anfragen == 3   # nach 3 toten Firmen Schluss


def test_suchbegriffe_und_mehrere_zielnamen():
    assert E.suchbegriffe("BMW", "Bayerische Motoren Werke") == ["Bayerische Motoren Werke", "BMW", "Bayerische"]
    assert E.suchbegriffe("BP", None) == ["BP"]
    ents = [{"attributes": {"name": "BAYERISCHE MOTOREN WERKE AG", "identifier": LEI}}]
    assert E.waehle_lei({"BMW", "Bayerische Motoren Werke"}, ents) == LEI
    # Siemens Healthineers darf nicht auf Siemens AG fallen, obwohl die Suche „Siemens“ beide liefert
    ents = [{"attributes": {"name": "Siemens Aktiengesellschaft", "identifier": LEI}}]
    assert E.waehle_lei({"Siemens Healthineers"}, ents) == ""


def test_client_404_ohne_wiederholung(tmp_path):
    class R:
        status_code = 404

    class S:
        n = 0

        def get(self, url, timeout):
            S.n += 1
            return R()
    c = E.Client(cache=tmp_path, abstand=0, session=S())
    try:
        c.hole_json("https://filings.xbrl.org/api/entities/X/filings")
        assert False, "404 muss Fehler werfen"
    except RuntimeError as e:
        assert "HTTP 404" in str(e)
    assert S.n == 1


def test_hinweisname_wortgleich_loest_mehrdeutigkeit(monkeypatch):
    ents = [{"attributes": {"name": "FERRARI N.V.", "identifier": LEI}},
            {"attributes": {"name": "FERRARI GROUP PLC", "identifier": "549300CCCCCCCCCCCC00"}}]
    assert E.waehle_lei({"Ferrari"}, ents) == ""                     # normiert beides „ferrari“ → unsicher

    class C:
        anfragen = 0

        def hole_json(self, url, ttl=None):
            return {"data": ents}, "2026-12-19T00:00:00Z"
    monkeypatch.setitem(E.NAMENSHINWEIS, "RACE.MI", "FERRARI N.V.")
    erg = E.ordne_lei_zu(C(), [{"ticker": "RACE.MI", "name": "Ferrari"}], {})
    assert erg["RACE.MI"]["lei"] == LEI
    assert E.norm_name("Aktiebolaget Volvo") == "volvo"
    assert E.norm_name("UNICREDIT, SOCIETA' PER AZIONI") == "unicredit"


def test_app_daten_jahre_unterjahr_stichtag(tmp_path):
    """19.12.2026: Zusammenfassung für die App – letzte Geschäftsjahre absteigend, unterjährig nur wenn jünger."""
    from tools import desk_esef as M
    p = tmp_path / "kz.csv"
    z = []
    def r(pe, dauer, k, w):
        z.append({"ticker": "X.AS", "lei": "L" * 20, "periode_ende": pe, "dauer": dauer, "kennzahl": k, "wert": str(w),
                  "waehrung": "EUR", "quelle_url": "u" + pe, "abgerufen_utc": "2026-12-19T10:00:00Z", "decimals": "-6"})
    for j, u in (("2023-12-31", 80), ("2024-12-31", 90), ("2025-12-31", 100)):
        r(j, "12M", "umsatz", u)
        r(j, "12M", "operatives_ergebnis", u / 10)
    r("2022-12-31", "12M", "umsatz", 70)
    r("2026-06-30", "6M", "umsatz", 55)
    r("2025-06-30", "6M", "umsatz", 45)  # älter als das letzte GJ → nicht als unterjährig
    r("2026-06-30", "stichtag", "eigenkapital", 500)
    r("2025-12-31", "stichtag", "eigenkapital", 480)
    M.schreib_csv(p, M.KZ_FELDER, z)
    d = M.app_daten(p)["X.AS"]
    assert [x["periode_ende"] for x in d["jahre"]] == ["2025-12-31", "2024-12-31", "2023-12-31"]
    assert d["jahre"][0]["umsatz"] == 100 and d["jahre"][0]["operatives_ergebnis"] == 10
    assert d["unterjahr"]["periode_ende"] == "2026-06-30" and d["unterjahr"]["dauer"] == "6M"
    assert d["stichtag"]["periode_ende"] == "2026-06-30" and d["stichtag"]["eigenkapital"] == 500
