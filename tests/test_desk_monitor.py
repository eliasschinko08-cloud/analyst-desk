from tools import desk_monitor as M


def test_monitor_shapes():
    g = M.monitor()
    assert [x["gruppe"] for x in g][0] == "Indizes"
    gold = [r for x in g for r in x["zeilen"] if r["name"] == "Gold"][0]
    assert gold["fehlt"]
    for x in g:
        for r in x["zeilen"]:
            if not r.get("fehlt"):
                assert r["einheit"] in ("%", "Pp.") and "stand" in r
