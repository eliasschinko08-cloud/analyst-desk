"""Umsatz-Tag-Auswahl (19.12.2026): Gesamterlöse vor Kundenvertrags-Erlösen bei gleichem letzten Quartal."""
from tools.desk_sources import CONCEPTS, _quarterly


def _f(nm, val, end="2026-09-30", start="2026-07-01"):
    return {nm: {"units": {"USD": [{"start": start, "end": end, "val": val, "filed": "2026-11-01", "form": "10-Q"}]}}}


def _facts(*parts):
    g = {}
    for p in parts:
        g.update(p)
    return {"us-gaap": g}


def test_gesamterloese_gewinnen():
    f = _facts(_f("RevenueFromContractWithCustomerExcludingAssessedTax", 207.0), _f("Revenues", 865.0))
    assert _quarterly(f, CONCEPTS["umsatz"]).iloc[-1] == 865.0


def test_netto_nach_zinsaufwand_neobank():
    f = _facts(_f("RevenueFromContractWithCustomerExcludingAssessedTax", 163.0), _f("RevenuesNetOfInterestExpense", 1385.0))
    assert _quarterly(f, CONCEPTS["umsatz"]).iloc[-1] == 1385.0


def test_kleiner_unterschied_bleibt_beim_ersten_tag():
    f = _facts(_f("RevenueFromContractWithCustomerExcludingAssessedTax", 100.0), _f("Revenues", 102.0))
    assert _quarterly(f, CONCEPTS["umsatz"]).iloc[-1] == 100.0


def test_neueres_quartal_gewinnt_weiter():
    f = _facts(_f("RevenueFromContractWithCustomerExcludingAssessedTax", 100.0, end="2026-12-31", start="2026-10-01"),
               _f("Revenues", 900.0))
    assert _quarterly(f, CONCEPTS["umsatz"]).iloc[-1] == 100.0
