import pandas as pd

from tools import desk_13f as F


def test_tok_match_abkuerzung():
    assert F._tok_match(F.tokens("Bank of America"), F.tokens("BANK OF AMER CORP"))
    assert F._tok_match(F.tokens("Eli Lilly"), F.tokens("ELI LILLY & CO"))
    assert F._tok_match(F.tokens("Applied Materials"), F.tokens("APPLIED MATLS INC"))
    assert not F._tok_match(F.tokens("Target"), F.tokens("TARGA RESOURCES CORP"))
    assert not F._tok_match(F.tokens("Intuit"), F.tokens("INTUITIVE SURGICAL INC"))
    # exakte Wörter schlagen Abkürzungen: Datadog ≠ Automatic DATA Processing
    assert F._tok_match(F.tokens("Datadog"), F.tokens("DATADOG INC CL A")) > F._tok_match(F.tokens("Datadog"), F.tokens("AUTOMATIC DATA PROCESSING"))


def test_map_universe_hauptaktie_statt_vorzug():
    q = pd.DataFrame([
        {"cusip": "060505104", "name": "BANK OF AMER CORP", "klasse": "COM", "melder": 3600, "wert": 3e11},
        {"cusip": "060505682", "name": "BANK OF AMER CORP", "klasse": "7.25PERCENTCNV PFD L", "melder": 265, "wert": 2e9},
        {"cusip": "060505583", "name": "BANK AMERICA CORP", "klasse": "Common Stock", "melder": 2, "wert": 2e6},
        {"cusip": "00BP6KMJ1", "name": "Novo Nordisk A/S", "klasse": "COM", "melder": 900, "wert": 9e9},
        {"cusip": "670100205", "name": "NOVO-NORDISK A S ADR", "klasse": "ADR", "melder": 800, "wert": 8e9},
    ])
    uni = pd.DataFrame([{"ticker": "BAC", "name": "Bank of America"}, {"ticker": "NVO", "name": "Novo Nordisk"}])
    m = F.map_universe(q, uni).set_index("ticker")["cusip"]
    assert m["BAC"] == "060505104"
    assert m["NVO"] == "670100205"
