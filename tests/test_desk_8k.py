from tools import desk_8k as K

REL = """EX-99.1 ULTA BEAUTY ANNOUNCES THIRD QUARTER FISCAL 2026 RESULTS AND RAISES FISCAL 2026 GUIDANCE
<p>Net sales increased 7.8% to $2.9 billion compared to $2.7 billion in the third quarter of fiscal 2025.</p>
<p>Diluted earnings per share was $5.90 compared to $5.14 in the third quarter of fiscal 2025.</p>
<p>You can identify these forward-looking statements by words such as “outlook,” “expects.”</p>"""


def test_parse_headline_and_numbers():
    p = K.parse_release(K.html_to_text(REL))
    assert p["umsatz_yoy"] == 7.8 and p["eps"] == 5.9 and p["eps_vorjahr"] == 5.14 and p["prognose"] == "angehoben"


def test_decline_and_impact_sentence_ignored():
    t = ("Revenue decreased 4% to $2.4 billion. Net income and diluted earnings per share were impacted by gains, "
         "an increase of $207 million and $0.03, respectively. Diluted EPS of $2.92 for the quarter.")
    p = K.parse_release(t)
    assert p["umsatz_yoy"] == -4.0 and p["eps"] == 2.92 and p["eps_vorjahr"] is None and p["prognose"] == "keines"


def test_table_guidance():
    t = ("Prior Fiscal 2026 Outlook\nUpdated Fiscal 2026 Outlook\nDiluted earnings per share\n$28.70 to $29.00\n"
         "$29.05 to $29.25\n")
    assert K.table_guidance(t) == "angehoben"
    assert K.table_guidance(t.replace("$29.05 to $29.25", "$27.00 to $27.50")) == "gesenkt"


def test_no_guess_without_compare_word():
    assert K.eps_pair(["Diluted earnings per share was $2.10, up 14 percent, and included $0.05 from refunds."]) == (2.10, None)


def test_expense_outlook_not_positive():
    sig, _ = K.guidance(["We are raising our expense outlook to incorporate the $9.9 billion charge for fiscal 2026."])
    assert sig != "angehoben"


def test_revenue_gesamt_vor_sparte():
    from tools import desk_8k as K
    ss = ["AWS segment sales increased 39% year-over-year to $33.0 billion.",
          "Net sales increased 12% to $180.2 billion in the third quarter, compared with $158.9 billion."]
    assert K.revenue_yoy(ss) == 12.0


def test_revenue_marge_ist_kein_wachstum():
    """ULTA Q3 2026: „As a percentage of net sales, gross profit increased to 40.5%“ ist eine Marge."""
    from tools import desk_8k as K
    ss = ["● Net sales increased 7.8% ● Comparable sales increased 5.8% ● Operating income increased 11.7%",
          "As a percentage of net sales, gross profit increased to 40.5% compared to 40.4%, primarily due to mix."]
    assert K.revenue_yoy(ss) == 7.8


def test_guidance_updating_to_reflect_softer_is_lowered():
    from tools import desk_8k as K
    s = ["Meghan Frank, Chief Financial Officer, stated: \"In the third quarter, we delivered revenue and EPS results ahead of our "
         "expectations. We are updating our full-year outlook to reflect softer sales trends during the Cyber Five period and "
         "maintaining a disciplined approach to cost management.\""]
    assert K.guidance(s)[0] == "gesenkt"


def test_guidance_maintain_only_for_outlook():
    from tools import desk_8k as K
    assert K.guidance(["We expect revenue growth and are maintaining a disciplined approach to costs."])[0] != "bestätigt"
    assert K.guidance(["We are maintaining our full-year 2026 outlook."])[0] == "bestätigt"


def test_guidance_gegeben_ohne_richtungswort():
    from tools.desk_8k import guidance
    sig, _ = guidance(["Outlook For the fourth quarter of 2026, we expect: • Revenue of $3.9 - $4.0 billion;"])
    assert sig == "gegeben"
    sig2, _ = guidance(["We are raising our full-year guidance to $10 billion."])
    assert sig2 == "angehoben"
    sig3, _ = guidance(["Our outlook remains uncertain."])
    assert sig3 == "keines"
