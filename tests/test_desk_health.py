import pandas as pd

from tools import desk_health as H


def _now(s):
    return pd.Timestamp(s, tz="Europe/Berlin")


def test_fehlender_lauf_wird_rot():
    log = pd.DataFrame([{"start_utc": "2026-12-08T09:50:00Z", "modus": "online", "schritte_fehler": 0}])   # 10:50 Berlin
    s = H.status(log, _now("2026-12-08 17:00"), start_ab="2026-12-08 00:00")
    z = {r["lauf"]: r["zustand"] for r in s["laeufe"]}
    assert z["Aufbau"] == "ok"
    assert z["Tagesanalyse"] == "fehlt"           # 13:39 + 3 h vorbei, kein Eintrag
    assert s["gesamt"] == "rot"


def test_noch_nicht_faellig_und_fehlerzaehlung():
    log = pd.DataFrame([{"start_utc": "2026-12-08T09:50:00Z", "modus": "online", "schritte_fehler": 2}])
    s = H.status(log, _now("2026-12-08 14:00"), start_ab="2026-12-08 00:00")
    z = {r["lauf"]: r["zustand"] for r in s["laeufe"]}
    assert z["Aufbau"].startswith("ok, 2")
    assert z["Tagesanalyse"] == "noch nicht fällig"
    assert s["gesamt"] == "gelb"
