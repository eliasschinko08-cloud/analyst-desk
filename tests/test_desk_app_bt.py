from tools import desk_app


def test_bt_zusatz_felder():
    z = desk_app._bt_zusatz()
    for r in z:
        assert {"id", "oos_trades", "oos_avg", "pf_15", "placebo_p95", "urteil", "bericht"} <= r.keys()
    ids = {r["id"] for r in z}
    assert not ids or "B8" in ids or "B7" in ids or "B9" in ids
