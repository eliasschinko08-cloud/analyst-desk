import pytest

from tools.desk_ko import ko_short


def test_enger_stop_kappt_bei_10():
    k = ko_short(100, 102)  # 2 % Stop → 3 % Mindestabstand → Hebel 33 → gekappt
    assert k["hebel"] == 10 and k["ko_schwelle"] == 110


def test_weiter_stop_kleiner_hebel():
    k = ko_short(100, 110)  # 10 % Stop → Schwelle ≥ +15 %
    assert k["ko_schwelle"] >= 115 - 1e-9 and k["hebel"] == pytest.approx(6.7, abs=0.1)


def test_ko_immer_hinter_stop():
    for stop in (100.5, 103, 108, 125):
        assert ko_short(100, stop)["ko_schwelle"] > stop


def test_falsche_richtung():
    with pytest.raises(ValueError):
        ko_short(100, 95)
