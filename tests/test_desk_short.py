import pandas as pd

from tools import desk_eval as E


def _px(o, h, l, c):
    return pd.DataFrame({"date": pd.date_range("2026-01-05", periods=len(o)).date, "open": o, "high": h, "low": l, "close": c})


def test_short_ziel_und_stop_gespiegelt():
    fall = _px([100, 99, 97, 95], [101, 100, 98, 96], [99, 96, 94, 91], [100, 97, 95, 92])
    assert E.simulate(fall, 0, 0.05, 0.08, 4, short=True) == (3, "ziel", 0.08)
    steig = _px([100, 102, 104], [101, 106, 107], [99, 101, 103], [100, 104, 106])
    i, grund, r = E.simulate(steig, 0, 0.05, 0.08, 3, short=True)
    assert (i, grund) == (1, "stop") and abs(r + 0.05) < 1e-12


def test_short_kurslücke_und_zeitausstieg():
    gap = _px([100, 106, 107], [101, 108, 108], [99, 105, 106], [100, 107, 107])
    i, grund, r = E.simulate(gap, 0, 0.05, 0.08, 3, short=True)
    assert grund == "stop_gap" and abs(r + 0.06) < 1e-12
    flach = _px([100, 100, 99], [101, 101, 100], [99, 99, 98], [100, 99, 98])
    i, grund, r = E.simulate(flach, 0, 0.05, 0.08, 3, short=True)
    assert grund == "zeit" and abs(r - 0.02) < 1e-12


def test_short_kosten_doppelt():
    assert E.cost_for("US", True) == 2 * E.cost_for("US", False)
    assert E.is_short(pd.Series({"direction": "short"})) and not E.is_short(pd.Series({"direction": "long"}))


def test_desk_check_short_nur_im_schattenbuch():
    """Nachtrag 13.12. (3) galt bis 13.12.; ab 14.12. sind Short-Ideen frei (Nachtrag 13.12. (5)) – siehe Test unten."""
    from tools import desk_check as C
    row = {"id": "D-1", "published_utc": "2026-12-13T08:00:00Z", "ticker": "ORCL", "name": "Oracle", "direction": "short",
           "stop_pct": 0.05, "target_pct": 0.08, "max_days": 20, "conviction": 2, "category": "other", "thesis": "t", "sources": "s"}
    uni = pd.DataFrame({"ticker": ["ORCL"], "markt": ["US"], "status": ["aktiv"]})
    assert any("Short-Idee" in e for e in C.check_rows(pd.DataFrame([row]), uni))
    assert not any("Short-Idee" in e for e in C.check_rows(pd.DataFrame([row]), uni, short_erlaubt=True))


def test_desk_check_short_frei_ab_14_12():
    from tools import desk_check as C
    row = {"id": "D-1", "published_utc": "2026-12-14T08:00:00Z", "ticker": "ORCL", "name": "Oracle", "direction": "short",
           "stop_pct": 0.05, "target_pct": 0.08, "max_days": 20, "conviction": 2, "category": "other", "thesis": "t", "sources": "s"}
    uni = pd.DataFrame({"ticker": ["ORCL"], "markt": ["US"], "status": ["aktiv"]})
    assert not any("Short-Idee" in e for e in C.check_rows(pd.DataFrame([row]), uni))
