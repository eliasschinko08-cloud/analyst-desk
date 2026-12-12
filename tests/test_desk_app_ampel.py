from tools import desk_app as A


def _j(name, text):
    return {"name": name, "text": text}


def test_ampel_grund_findet_begruendung_seit_und_anlass():
    jour = [  # neueste zuerst
        _j("2026-12-11", "Markt-Ampel: **ROT**\nAmpel bleibt **ROT** (Urteil des Teams;\n rechnerisch gelb, aber Trend schwerer)\nMarkt-Ampel: **ROT** (unverändert)"),
        _j("2026-12-10", "Markt-Ampel: **ROT** (verschärft von ROT-GELB: SPY −2,9 % an einem Tag)"),
        _j("2026-12-09", "Markt-Ampel: **ROT-GELB**"),
    ]
    g = A.ampel_grund(jour, "ROT")
    assert g["text"] == "Urteil des Teams; rechnerisch gelb, aber Trend schwerer"
    assert g["journal"] == "2026-12-11"
    assert g["seit"] == "2026-12-10" and g["vorher"] == "ROT-GELB"
    assert g["anlass"].startswith("verschärft von ROT-GELB")


def test_ampel_grund_ohne_begruendung():
    g = A.ampel_grund([_j("2026-12-11", "Markt-Ampel: **GELB** (unverändert)")], "GELB")
    assert g["text"] is None and g["seit"] == "2026-12-11" and g["vorher"] is None
    assert A.ampel_grund([], "") is None
