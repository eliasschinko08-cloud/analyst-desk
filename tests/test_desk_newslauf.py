from tools import desk_newslauf as NL


def test_newslauf_quelle_darf_ausfallen(monkeypatch):
    from tools import desk_finnhub as FH, desk_firmennews as FN, desk_app
    monkeypatch.setattr(FH, "allgemein", lambda: (_ for _ in ()).throw(RuntimeError("weg")))
    monkeypatch.setattr(FN, "laden", lambda **k: {"us": {"werte": 1}})
    monkeypatch.setattr(desk_app, "main", lambda: None)
    r = NL.lauf()
    assert r["markt"].startswith("Fehler") and r["firmen"]["us"]["werte"] == 1
