from tools import desk_kontingent as K


def test_reserve_fuer_analyse(monkeypatch):
    monkeypatch.setitem(K.GRENZEN, "finnhub", {"tag": 10, "reserve_analyse": 4, "herkunft": "t"})
    with K.zweck("news"):
        for _ in range(6):
            assert K.darf("finnhub")
            K.buche("finnhub")
        assert not K.darf("finnhub")              # News stoppen bei 6 = 10 − Reserve 4
    assert K.darf("finnhub")                      # Analyse darf weiter
    K.buche("finnhub", 4)
    assert not K.darf("finnhub")
    assert K.stand("finnhub") == {"news": 6, "analyse": 4}


def test_sperre_und_bericht():
    K.sperre("gdelt", 60)
    assert not K.darf("gdelt") and not K.darf("gdelt", wofuer="analyse")
    r = {x["quelle"]: x for x in K.bericht()}
    assert r["gdelt"]["gesperrt_bis"] and r["finnhub"]["frei_news"] == 2500
