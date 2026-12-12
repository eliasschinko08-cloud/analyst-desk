from tools import desk_akte as A


def test_zahlformat():
    assert A._f(8.58, 2, " Mrd. $") == "8,58 Mrd. $" and A._f(1234.5, 1) == "1.234,5" and A._f(None) == "–"
    assert A._pct(0.0204) == "+2,0 %"


def test_anlegen_ueberschreibt_nie(tmp_path, monkeypatch):
    monkeypatch.setattr(A, "COV", tmp_path)
    (tmp_path / "AAPL.md").write_text("bestehend", encoding="utf-8")
    monkeypatch.setattr(A, "entwurf", lambda tk, heute=None: f"# {tk}\n")
    assert A.anlegen(["AAPL", "MSFT"]) == ["MSFT"] and (tmp_path / "AAPL.md").read_text() == "bestehend"
