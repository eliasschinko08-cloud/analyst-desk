import json

from tools import desk_finnhub as F


def test_heimwaehrung(tmp_path, monkeypatch):
    k = tmp_path / "app" / "desk" / "kurse"
    k.mkdir(parents=True)
    (k / "TSM.json").write_text(json.dumps([["2026-12-01", 300.0], ["2026-12-02", 330.0]]))
    (k / "AAPL.json").write_text(json.dumps([["2026-12-01", 250.0], ["2026-12-02", 260.0]]))
    monkeypatch.setattr(F, "ROOT", tmp_path)
    assert F.heimwaehrung("TSM", 2590.0) is True        # NT$-Hoch gegen ADR-Kurs in $
    assert F.heimwaehrung("AAPL", 270.0) is False
    assert F.heimwaehrung("AAPL", None) is False
    assert F.heimwaehrung("FEHLT", 100.0) is False      # ohne eigene Kursreihe keine Aussage
