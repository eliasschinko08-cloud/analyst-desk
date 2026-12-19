"""Tests für tools/desk_sec_luecken.py – offline, kleine Fixtures, kein Netz."""
from types import SimpleNamespace

import pandas as pd

from tools import desk_sec_luecken as m


def _fakt(konzept, start, end, val, dim=False):
    return {"concept": f"us-gaap:{konzept}", "is_dimensioned": dim, "numeric_value": val,
            "period_start": start, "period_end": end}


Q3 = [
    _fakt("Revenues", "2026-07-01", "2026-09-30", 9550e6),
    _fakt("Revenues", "2026-07-01", "2026-09-30", 5797e6, dim=True),          # Segment – darf nicht zählen
    _fakt("Revenues", "2026-01-01", "2026-09-30", 28176e6),
    _fakt("Revenues", "2025-07-01", "2025-09-30", 6570e6),
    _fakt("OperatingIncomeLoss", "2026-07-01", "2026-09-30", 2492e6),
    _fakt("NetIncomeLoss", "2026-07-01", "2026-09-30", 1835e6),
    _fakt("NetCashProvidedByUsedInOperatingActivities", "2026-01-01", "2026-09-30", 5000e6),   # nur kumuliert
]
Q2 = [_fakt("NetCashProvidedByUsedInOperatingActivities", "2026-01-01", "2026-06-30", 1574e6)]


def test_xbrl_quartal_direkt_und_differenz():
    df, vor = pd.DataFrame(Q3), pd.DataFrame(Q2)
    kz = m.kennzahlen_xbrl(df, "2026-09-30", vor)
    assert kz["umsatz_q"][0] == 9550e6 and "3 Monate" in kz["umsatz_q"][1]
    assert kz["op_ergebnis_q"][0] == 2492e6
    assert kz["nettogewinn_q"][0] == 1835e6
    assert kz["op_cashflow_q"][0] == 5000e6 - 1574e6
    assert "9 Monate − 6 Monate" in kz["op_cashflow_q"][1]
    # ohne Vor-Filing keine Jahres-/Neunmonatssumme als Quartal ausgeben
    assert "op_cashflow_q" not in m.kennzahlen_xbrl(df, "2026-09-30")


def test_xbrl_widerspruch_und_umsatzwahl():
    df = pd.DataFrame([_fakt("NetIncomeLoss", "2026-07-01", "2026-09-30", 1.0),
                       _fakt("NetIncomeLoss", "2026-07-01", "2026-09-30", 2.0)])
    assert m.quartal_wert(df, "NetIncomeLoss", "2026-09-30")[0] is None
    df = pd.DataFrame([_fakt("RevenueFromContractWithCustomerExcludingAssessedTax", "2026-07-01", "2026-09-30", 207e6),
                       _fakt("Revenues", "2026-07-01", "2026-09-30", 864.9e6)])
    assert m.kennzahlen_xbrl(df, "2026-09-30")["umsatz_q"][0] == 864.9e6


PRESSE = """<html><body>
<p>Nebius Group N.V. Unaudited Condensed Consolidated Statements of Operations
(in millions of U.S. dollars, except share and per share data)</p>
<table>
<tr><td></td><td>Three months ended September&nbsp;30,</td><td></td><td>Nine months ended September&nbsp;30,</td></tr>
<tr><td></td><td>2025</td><td>2026</td><td>2025</td><td>2026</td></tr>
<tr><td>Revenues</td><td>146.1</td><td>980.8</td><td>302.1</td><td>1,962.1</td></tr>
<tr><td>Cost of revenues (1)</td><td>42.9</td><td>219.7</td><td>97.7</td><td>457.1</td></tr>
<tr><td>Income / (loss) from operations</td><td>(130.2</td><td>)</td><td>50.4</td><td>(361.7</td><td>)</td><td>(253.5</td><td>)</td></tr>
<tr><td>Net income / (loss) from continuing operations</td><td>(119.6</td><td>)</td><td>(37.5</td><td>)</td><td>278.6</td><td>393.3</td></tr>
<tr><td>Net income / (loss)</td><td>(119.6</td><td>)</td><td>(37.5</td><td>)</td><td>351.3</td><td>393.3</td></tr>
</table>
<p>Highlights In USD $ millions</p>
<table>
<tr><td>In USD $ millions</td><td>Three months ended September 30</td><td>Nine months ended September 30</td></tr>
<tr><td></td><td>2025</td><td>2026</td><td>Change</td><td>2025</td><td>2026</td><td>Change</td></tr>
<tr><td>Revenues</td><td>146.1</td><td>980.8</td><td>571 %</td><td>302.1</td><td>1,962.1</td><td>549 %</td></tr>
</table></body></html>"""


def test_presse_tabelle_nbis():
    kz, pe, gruende = m.kennzahlen_presse(PRESSE)
    assert pe == "2026-09-30"
    assert kz["umsatz_q"] == 980.8e6          # Gegenprobe NBIS Q3 2026 laut 6-K Ex. 99.1
    assert kz["op_ergebnis_q"] == 50.4e6
    assert kz["nettogewinn_q"] == -37.5e6     # Zeile „Net income / (loss)“ (Gesamt), Label exakt
    assert "op_cashflow_q" not in kz


def test_presse_uneindeutig_wird_weggelassen():
    # andere Währung (keine US-Dollar-Angabe) → nichts
    kz, pe, g = m.kennzahlen_presse(PRESSE.replace("of U.S. dollars", "of DKK").replace("In USD $ millions", "DKK million"))
    assert kz == {} and any("US-Dollar" in x for x in g)
    # widersprüchliche Werte in zwei Tabellen → Kennzahl entfällt
    kz, pe, g = m.kennzahlen_presse(PRESSE.replace("<td>980.8</td><td>571 %</td>", "<td>999.9</td><td>571 %</td>"))
    assert "umsatz_q" not in kz and any("widersprüchlich" in x for x in g)
    # ohne Einheit → nichts
    assert m.kennzahlen_presse("<table><tr><td>Three months ended June 30</td></tr><tr><td></td><td>2025</td><td>2026</td></tr>"
                               "<tr><td>Revenues</td><td>1</td><td>2</td></tr></table>")[0] == {}


class FakeQuelle:
    def __init__(self, filings, facts=None, exhibits=None):
        self._f, self._facts, self._ex = filings, facts or {}, exhibits or {}
        self.facts_calls = 0

    def filings(self, ticker, forms, n=6):
        return [f for f in self._f.get(ticker, []) if f.form in forms][:n]

    def facts(self, f):
        self.facts_calls += 1
        return self._facts.get(f.accession_no)

    def exhibits(self, f):
        return self._ex.get(f.accession_no, [])


def _filing(form, datum, periode, acc):
    return SimpleNamespace(form=form, filing_date=datum, period_of_report=periode, accession_no=acc,
                           filing_url=f"https://www.sec.gov/Archives/edgar/data/1/{acc}/doc.htm")


def test_run_nur_luecken(tmp_path):
    fund = tmp_path / "fundamentals.csv"
    pd.DataFrame({"ticker": ["CEG", "AAPL", "NBIS"], "quartal_ende": ["2026-06-30", "2026-09-26", None]}).to_csv(fund, index=False)
    q = FakeQuelle(
        filings={"CEG": [_filing("10-Q", "2026-11-09", "2026-09-30", "a3"), _filing("10-Q", "2026-08-06", "2026-06-30", "a2")],
                 "AAPL": [_filing("10-K", "2026-10-31", "2026-09-26", "b1")],
                 "NBIS": [_filing("6-K", "2026-11-12", None, "n2"), _filing("6-K", "2026-10-22", None, "n1")]},
        facts={"a3": pd.DataFrame(Q3), "a2": pd.DataFrame(Q2)},
        exhibits={"n2": [("https://www.sec.gov/x/ex99-1.htm", PRESSE)],
                  "n1": [("https://www.sec.gov/x/alt.htm", "<p>Notice of meeting</p>")]})
    out = tmp_path / "sec_luecken.csv"
    stat = m.run(["CEG", "AAPL", "NBIS"], q=q, out=out, fund_path=fund)
    assert stat["AAPL"].startswith("aktuell")
    d = pd.read_csv(out)
    assert list(d.columns) == m.SPALTEN
    ceg = d[d["ticker"] == "CEG"].set_index("kennzahl")["wert"]
    assert ceg["umsatz_q"] == 9550e6 and ceg["op_cashflow_q"] == 3426e6
    nb = d[d["ticker"] == "NBIS"].set_index("kennzahl")
    assert nb.loc["umsatz_q", "wert"] == 980.8e6 and nb.loc["umsatz_q", "periode_ende"] == "2026-09-30"
    assert nb.loc["umsatz_q", "quelle_url"] == "https://www.sec.gov/x/ex99-1.htm"
    # zweiter Lauf: nichts neu laden, Datei unverändert
    vorher = out.read_text()
    calls = q.facts_calls
    stat2 = m.run(["CEG", "NBIS"], q=q, out=out, fund_path=fund)
    assert stat2["CEG"].startswith("schon ergänzt") and stat2["NBIS"].startswith("schon ergänzt")
    assert q.facts_calls == calls and out.read_text() == vorher


def test_run_fehler_stoppt_andere_nicht(tmp_path):
    fund = tmp_path / "f.csv"
    pd.DataFrame({"ticker": ["CEG"], "quartal_ende": ["2026-06-30"]}).to_csv(fund, index=False)

    class Kaputt(FakeQuelle):
        def filings(self, ticker, forms, n=6):
            if ticker == "XXX":
                raise RuntimeError("netz weg")
            return super().filings(ticker, forms, n)

    q = Kaputt({"CEG": [_filing("10-Q", "2026-11-09", "2026-09-30", "a3")]}, facts={"a3": pd.DataFrame(Q3)})
    stat = m.run(["XXX", "CEG"], q=q, out=tmp_path / "o.csv", fund_path=fund)
    assert stat["XXX"].startswith("fehler") and "3 Werte" in stat["CEG"]


def test_mehrere_fehlende_quartale_und_6k_ohne_listeneintrag(tmp_path):
    fund = tmp_path / "f.csv"
    pd.DataFrame({"ticker": ["DLR", "CHKP", "ARM"],
                  "quartal_ende": ["2026-03-31", "2025-12-31", "2026-09-30"]}).to_csv(fund, index=False)
    q2_voll = Q2 + [_fakt("Revenues", "2026-04-01", "2026-06-30", 1.0e9)]
    q = FakeQuelle(
        filings={"DLR": [_filing("10-Q", "2026-10-30", "2026-09-30", "d3"), _filing("10-Q", "2026-07-30", "2026-06-30", "d2"),
                         _filing("10-Q", "2026-04-30", "2026-03-31", "d1")],
                 "CHKP": [_filing("6-K", "2026-10-28", None, "c1")],
                 "ARM": [_filing("6-K", "2026-11-05", None, "r1")]},
        facts={"d3": pd.DataFrame(Q3), "d2": pd.DataFrame(q2_voll), "d1": pd.DataFrame()},
        exhibits={"c1": [("https://www.sec.gov/x/chkp.htm", PRESSE)]})
    out = tmp_path / "o.csv"
    stat = m.run(["DLR", "CHKP", "ARM"], q=q, out=out, fund_path=fund, heute="2026-12-19")
    d = pd.read_csv(out)
    assert sorted(d[d["ticker"] == "DLR"]["periode_ende"].unique()) == ["2026-06-30", "2026-09-30"]
    assert "Periode 2026-06-30" in stat["DLR"] and "Periode 2026-09-30" in stat["DLR"]
    assert (d[d["ticker"] == "CHKP"]["form"] == "6-K").all()      # 20-F-Emittent ohne Listeneintrag → 6-K-Weg
    assert "companyfacts aktuell" in stat["ARM"] and "ARM" not in set(d["ticker"])


CHKP_ART = """<p>CONSOLIDATED STATEMENT OF INCOME (Unaudited, in millions, except per share amounts)</p><table>
<tr><td></td><td>Three Months Ended</td><td>Nine Months Ended</td></tr>
<tr><td></td><td>September 30,</td><td>September 30,</td></tr>
<tr><td></td><td>2026</td><td>2025</td><td>2026</td><td>2025</td></tr>
<tr><td>Revenues:</td></tr>
<tr><td>Total revenues</td><td>$</td><td>700.1</td><td>$</td><td>650.0</td><td>$</td><td>2,000.0</td><td>$</td><td>1,900.0</td></tr>
<tr><td>Operating income</td><td>250.5</td><td>240.0</td><td>700.0</td><td>650.0</td></tr>
<tr><td>Net income</td><td>$</td><td>210.0</td><td>$</td><td>200.0</td><td>$</td><td>600.0</td><td>$</td><td>560.0</td></tr>
</table>"""


def test_presse_kopf_laufendes_jahr_vorn_und_dollarzellen():
    kz, pe, g = m.kennzahlen_presse(CHKP_ART)
    assert pe == "2026-09-30"
    assert kz == {"umsatz_q": 700.1e6, "op_ergebnis_q": 250.5e6, "nettogewinn_q": 210.0e6}
    # Neue-Taiwan-Dollar-Tabelle (NT$) ist kein US-Dollar → nichts
    assert m.kennzahlen_presse(CHKP_ART.replace("<td>$</td>", "<td>NT$</td>"))[0] == {}
