from tools import desk_8k as K


def test_kostenprognose_gesenkt_ist_nicht_negativ():
    s = ["As we look ahead to the rest of the year, we are lowering the top end of our 2026 Adjusted Operating Expenses and SBC outlook to $2.70 billion."]
    assert K.guidance(s)[0] != "gesenkt"
    assert K.guidance(["We are lowering our full-year revenue outlook due to softer demand."])[0] == "gesenkt"


def test_prognose_spanne_nicht_aus_zwei_werten():
    assert K.prognose_zahlen(["In fiscal year 2027, net income was impacted by $207 million and $0.03, respectively."]) == ""
    assert K.prognose_zahlen(["Net sales are expected to be between $240.0 billion and $247.0 billion."]) != ""
