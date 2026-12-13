from datetime import date, datetime, timezone

import pandas as pd

from tools import desk_vorschau as V


def test_naechster_handelstag():
    so = datetime(2026, 12, 13, 15, 0, tzinfo=timezone.utc)            # Sonntag
    assert V.naechster_handelstag(so) == date(2026, 12, 14)
    mo_vor = datetime(2026, 12, 14, 14, 0, tzinfo=timezone.utc)        # Mo 09:00 New York → heute
    assert V.naechster_handelstag(mo_vor) == date(2026, 12, 14)
    mo_nach = datetime(2026, 12, 14, 21, 30, tzinfo=timezone.utc)      # Mo nach 16:00 New York → Dienstag
    assert V.naechster_handelstag(mo_nach) == date(2026, 12, 15)
    hl = datetime(2026, 12, 24, 22, 0, tzinfo=timezone.utc)            # nach Schluss 24.12., 25.12. Feiertag
    assert V.naechster_handelstag(hl) == date(2026, 12, 28)
    assert V.naechster_handelstag(datetime(2026, 12, 23, 18, 0, tzinfo=timezone.utc), "XETRA") == date(2026, 12, 28)


def test_zeitplan_berlin():
    z = {x["was"][:19]: x["zeit"] for x in V.zeitplan(date(2026, 12, 14))}
    assert z["NYSE / Nasdaq öffne"] == "15:30" and z["NYSE / Nasdaq schli"] == "22:00"
    assert any(x["zeit"] == "00:00" and "Terminkontrakte" in x["was"] for x in V.zeitplan(date(2026, 12, 14)))
    assert V._ct_zu_berlin("2026-12-15", "7:30 am") == "14:30"
    assert V._ct_zu_berlin("2026-12-15", "") == ""


def test_fred_parse_und_auswahl():
    html = ('<tr class="odd"><td><span style="font-weight: bold;">Tuesday December 15, 2026</span></td></tr>'
            '<tr><td> 7:30 am </td><td><a href="/release?rid=46">Producer Price Index</a></td></tr>'
            '<tr><td> </td><td><a href="/release?rid=9">Empire State Manufacturing Survey</a></td></tr>'
            '<tr><td> 2:00 pm </td><td><a href="/release?rid=469">State Unemployment Insurance Weekly Claims Report</a></td></tr>')
    r = V.fred_parse(html)
    assert [x["zeit_ct"] for x in r] == ["7:30 am", "7:30 am", "2:00 pm"]     # leere Zeitzelle erbt
    assert V._wichtig(r[0]["release"])[1] == 2 and V._wichtig(r[2]["release"]) == ("", 0)


def test_kennzahlen_und_modell():
    px = pd.DataFrame({"date": pd.date_range("2026-01-01", periods=60).astype(str), "open": 100.0,
                       "high": [101 + (i % 3) for i in range(60)], "low": [99 - (i % 2) for i in range(60)],
                       "close": [100 * (1.01 if i % 2 else 0.99) for i in range(60)]})
    k = V.kennzahlen(px)
    assert k["sigma"] > 0.015 and k["hoch20"] >= k["letzter"] and k["sma50"] is not None
    assert V.p_beruehrt(0.0, 0.02) is None
    assert abs(V.p_beruehrt(0.02, 0.02) - 0.3173) < 0.001                  # 1 σ entfernt → ≈ 32 %
    assert V.p_beruehrt(0.02, 0.02, 4) > V.p_beruehrt(0.02, 0.02, 1)
