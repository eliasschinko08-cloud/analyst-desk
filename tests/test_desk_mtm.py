import pandas as pd

from tools import desk_eval as D

HEAD = "id,published_utc,ticker,name,direction,stop_pct,target_pct,max_days,conviction,category,thesis,sources\n"


def _write(tmp, rows, prices):
    sig = tmp / "signals.csv"
    sig.write_text(HEAD + "".join(rows), encoding="utf-8")
    pdir = tmp / "prices"
    pdir.mkdir()
    for t, d in prices.items():
        d.to_csv(pdir / f"{t}.csv", index=False)
    return sig, pdir


def _px(opens, closes=None, start="2026-01-05"):
    days = pd.bdate_range(start, periods=len(opens)).date
    return pd.DataFrame({"date": days, "open": opens, "high": [o * 1.01 for o in opens],
                         "low": [o * 0.99 for o in opens], "close": closes or opens})


def test_mtm_open_waiting_and_no_prices(tmp_path):
    rows = ["A-1,2026-01-05T13:00:00Z,AAA,A,long,0.10,0.20,10,2,x,t,s\n",   # offen seit 05.01.
            "A-2,2026-03-01T13:00:00Z,AAA,A,long,0.10,0.20,10,2,x,t,s\n",   # Einstieg nach letztem Kurs → wartet
            "A-3,2026-01-05T13:00:00Z,ZZZ,Z,long,0.10,0.20,10,2,x,t,s\n"]   # keine Kursdatei
    sig, pdir = _write(tmp_path, rows, {"AAA": _px([100, 101, 102], closes=[100, 101, 105])})
    m = D.mark_to_market(sig, pdir).set_index("id")
    a = m.loc["A-1"]
    assert a["status"] == "offen" and a["tage"] == 3 and a["rest"] == 7
    assert abs(a["unreal_net"] - (1.05 - 1 - D.COST)) < 1e-12
    assert abs(a["stop_px"] - 90) < 1e-9 and abs(a["ziel_px"] - 120) < 1e-9
    assert abs(a["zum_ziel"] - (120 / 105 - 1)) < 1e-12
    assert m.loc["A-2", "status"] == "wartet" and m.loc["A-3", "status"] == "ohne_kurse"


def test_mtm_skips_closed(tmp_path):
    rows = ["B-1,2026-01-05T13:00:00Z,BBB,B,long,0.05,0.10,2,2,x,t,s\n"]   # Zeitausstieg nach 2 Tagen
    sig, pdir = _write(tmp_path, rows, {"BBB": _px([100, 101, 102])})
    assert len(D.mark_to_market(sig, pdir)) == 0


def test_postmortem_drafts_created_once(tmp_path):
    rows = ["B-1,2026-01-05T13:00:00Z,BBB,Beta,long,0.05,0.10,2,2,earnings,Starke Zahlen,s\n"]
    sig, pdir = _write(tmp_path, rows, {"BBB": _px([100, 101, 102]), "SPY": _px([400, 401, 402])})
    res, _ = D.run(sig, pdir)
    out = tmp_path / "pm"
    made = D.postmortem_drafts(res, pd.read_csv(sig), out)
    assert [p.name for p in made] == ["B-1.md"]
    txt = made[0].read_text(encoding="utf-8")
    assert "Starke Zahlen" in txt and "zeit" in txt and "Lernpunkt" in txt
    made[0].write_text("eigene Bewertung", encoding="utf-8")
    assert D.postmortem_drafts(res, pd.read_csv(sig), out) == []          # überschreibt nie
    assert made[0].read_text(encoding="utf-8") == "eigene Bewertung"


def test_mtm_waiting_entry_rolls_to_weekday(tmp_path):
    rows = ["W-1,2026-12-05T08:36:54Z,AAA,A,long,0.10,0.20,10,2,x,t,s\n"]   # Samstag → Montag
    sig, pdir = _write(tmp_path, rows, {"AAA": _px([100, 101], start="2026-11-30")})
    assert D.mark_to_market(sig, pdir).iloc[0]["entry"] == "2026-12-07"
