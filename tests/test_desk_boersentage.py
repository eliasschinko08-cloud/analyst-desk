from tools import desk_boersentage as B


def test_feiertage_laut_nutzerentscheidung():
    # 19.12.2026: Tagesläufe aus, wenn NYSE oder Xetra zu ist
    for tag in ("2026-12-24", "2026-12-25", "2026-12-31", "2027-01-01"):
        assert not B.lauf_pruefen(tag)[0], tag
    assert "Xetra" in B.lauf_pruefen("2026-12-24")[1]
    assert B.lauf_pruefen("2026-12-28")[0]          # beide offen (London nicht maßgeblich)
    assert not B.lauf_pruefen("2026-12-19")[0]      # Samstag


def test_kalender_je_boerse():
    lon = B.kalender("L", "2026-12-24", "2026-12-31")
    assert str(lon[0]) == "2026-12-24" and "2026-12-28" not in map(str, lon)
    assert B.kalender("XX", "2026-01-01", "2026-02-01") is None


def test_cli_exitcode(capsys):
    assert B.main(["--datum", "2026-12-25"]) == 3
    assert "aussetzen" in capsys.readouterr().out
    assert B.main(["--datum", "2026-12-28"]) == 0
