"""tools/desk_de_zahlen – Auslesen SEC-companyfacts (20-F, IFRS) und Yahoo-Zeitreihen, Abgleich (ohne Netz)."""
from tools import desk_de_zahlen as M


def _sec():
    def f(start, end, val, form="20-F", filed="2026-02-26", accn="0001000184-26-000012"):
        x = {"end": end, "val": val, "form": form, "filed": filed, "accn": accn, "fp": "FY"}
        if start:
            x["start"] = start
        return x
    return {"facts": {"ifrs-full": {
        "Revenue": {"units": {"EUR": [f("2025-01-01", "2025-12-31", 36800000000),
                                      f("2025-01-01", "2025-12-31", 36000000000, filed="2026-01-01"),  # älter → verworfen
                                      f("2025-07-01", "2025-09-30", 9000000000),                     # Quartal → verworfen
                                      f("2025-01-01", "2025-12-31", 1, form="6-K")]}},               # kein 20-F
        "Equity": {"units": {"EUR": [f(None, "2025-12-31", 45000000000)]}},
        "ProfitLoss": {"units": {"USD": [f("2017-01-01", "2017-12-31", 4876000000)]}},
    }}}


def test_sec_zeilen_nur_20f_geschaeftsjahr_neueste_meldung():
    z = M.sec_zeilen("SAP.DE", _sec(), 1000184, "2026-12-19T18:00:00Z")
    u = [r for r in z if r["kennzahl"] == "umsatz"]
    assert len(u) == 1 and u[0]["wert"] == "36800000000" and u[0]["dauer"] == "12M" and u[0]["waehrung"] == "EUR"
    assert u[0]["quelle_url"] == "https://www.sec.gov/Archives/edgar/data/1000184/000100018426000012/"
    e = [r for r in z if r["kennzahl"] == "eigenkapital"]
    assert e[0]["dauer"] == "stichtag" and e[0]["quelle"] == "sec_20f"
    assert any(r["kennzahl"] == "jahresergebnis" and r["waehrung"] == "USD" for r in z)


def _y(typ, werte):
    return {"meta": {"type": [typ]}, typ: [{"asOfDate": d, "currencyCode": "EUR", "reportedValue": {"raw": v}} for d, v in werte]}


def test_yahoo_zeilen_umsatz_ersatz_und_quartale():
    doc = {"timeseries": {"result": [
        _y("annualOperatingRevenue", [("2025-09-30", 78.0e9), ("2026-09-30", 80.0e9)]),
        _y("annualTotalRevenue", [("2026-09-30", 81.0e9)]),
        _y("quarterlyNetIncomeIncludingNoncontrollingInterests", [("2026-09-30", 2.4e9)]),
        _y("annualStockholdersEquity", [("2026-09-30", 69.2e9)]),
        {"meta": {"type": ["annualOperatingIncome"]}, "annualOperatingIncome": [None]},
    ]}}
    z = M.yahoo_zeilen("SIE.DE", doc, "t")
    u = {r["periode_ende"]: r["wert"] for r in z if r["kennzahl"] == "umsatz"}
    assert u == {"2025-09-30": "78000000000", "2026-09-30": "81000000000"}  # Ersatz nur, wo TotalRevenue fehlt
    assert not any(r["kennzahl"] == "umsatz_ersatz" for r in z)
    q = [r for r in z if r["dauer"] == "3M"]
    assert q and q[0]["kennzahl"] == "jahresergebnis"
    assert any(r["kennzahl"] == "eigenkapital_aktionaere" and r["dauer"] == "stichtag" for r in z)
    assert all(r["quelle"] == "yahoo" for r in z)


def test_abgleich_und_kurzfassung():
    p = [{"ticker": "A", "periode_ende": "2025-12-31", "dauer": "12M", "kennzahl": "umsatz", "wert": "100", "waehrung": "EUR"},
         {"ticker": "A", "periode_ende": "2025-12-31", "dauer": "12M", "kennzahl": "operatives_ergebnis", "wert": "10",
          "waehrung": "EUR"},
         {"ticker": "A", "periode_ende": "2024-12-31", "dauer": "12M", "kennzahl": "umsatz", "wert": "90", "waehrung": "USD"}]
    y = [{"ticker": "A", "periode_ende": "2025-12-31", "dauer": "12M", "kennzahl": "umsatz", "wert": "100.5", "waehrung": "EUR"},
         {"ticker": "A", "periode_ende": "2025-12-31", "dauer": "12M", "kennzahl": "operatives_ergebnis", "wert": "12",
          "waehrung": "EUR"},
         {"ticker": "A", "periode_ende": "2024-12-31", "dauer": "12M", "kennzahl": "umsatz", "wert": "90", "waehrung": "EUR"}]
    ab = M.abgleich(p, y)
    assert len(ab) == 2  # Währung verschieden → kein Vergleich
    k = M.abgleich_kurz(ab)
    assert k["umsatz"] == {"n": 1, "gleich_1pct": 1.0} and k["operatives_ergebnis"] == {"n": 1, "gleich_1pct": 0.0}
