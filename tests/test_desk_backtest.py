

def test_strat_events_einstieg_nach_meldung():
    import pandas as pd
    from tools import desk_backtest as B
    idx = pd.bdate_range("2026-01-05", periods=60)
    px = pd.DataFrame({"open": range(100, 160), "close": range(100, 160), "volume": 1e6}, index=idx, dtype=float)
    # nach Börsenschluss Mo 05.01. (22:05 UTC = 17:05 NY) → Einstieg Di; vor Eröffnung Mi (12:00 UTC = 07:00 NY) → Mi
    tr = B.strat_events("X", px, ["2026-01-05T22:05:00Z"], hold=20)
    assert tr[0].entry_date == pd.Timestamp("2026-01-06") and tr[0].days == 20
    tr = B.strat_events("X", px, ["2026-01-07T12:00:00Z", "2026-01-08T12:00:00Z"], hold=20)
    assert len(tr) == 1 and tr[0].entry_date == pd.Timestamp("2026-01-07")     # zweites überlappt → verworfen
