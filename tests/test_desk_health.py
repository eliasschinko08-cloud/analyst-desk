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


def test_late_catchup_is_verspaetet_not_ok():
    import pandas as pd
    from tools import desk_health as H
    laeufe = pd.DataFrame([
        {"start_utc": "2026-12-08T09:48:00Z", "art": "Aufbau", "modus": "online", "schritte_fehler": 0},
        {"start_utc": "2026-12-10T05:00:00Z", "art": "Abendanalyse (nachgeholt 09.12.)", "modus": "online", "schritte_fehler": 0},
    ])
    now = pd.Timestamp("2026-12-10T07:00:00", tz="Europe/Berlin")
    s = H.status(laeufe, now=now, start_ab="2026-12-08 00:00")
    z = {r["lauf"]: r["zustand"] for r in s["laeufe"]}
    assert z["Abendanalyse"].startswith("verspätet")
    assert z["Aufbau"] == "fehlt"            # 09.12. 10:47 fehlt; der 10.12.-Lauf ist ausdrücklich Abendanalyse


def test_abgebrochener_lauf():
    log = pd.DataFrame([
        {"start_utc": "2026-12-11T09:50:00Z", "modus": "online-start", "schritte_fehler": None},
        {"start_utc": "2026-12-11T09:50:00Z", "modus": "online", "schritte_fehler": 0},          # Aufbau fertig
        {"start_utc": "2026-12-11T12:40:00Z", "modus": "online", "schritte_fehler": 0},          # Tagesanalyse
        {"start_utc": "2026-12-11T21:45:00Z", "modus": "online-start", "schritte_fehler": None},  # Abend abgebrochen
        {"start_utc": "2026-12-11T22:24:00Z", "modus": "offline", "schritte_fehler": 0},          # offline nachgeholt
    ])
    s = H.status(log, _now("2026-12-12 09:00"), start_ab="2026-12-11 00:00")
    z = {r["lauf"]: r["zustand"] for r in s["laeufe"]}
    assert z["Aufbau"] == "ok"
    assert z["Abendanalyse"] == "abgebrochen, offline nachgeholt"
    assert s["gesamt"] == "gelb"
    # Startzeile jünger als 1 h → läuft noch, kein Abbruch
    s = H.status(log.iloc[:4], _now("2026-12-11 23:15"), start_ab="2026-12-11 00:00")
    assert {r["lauf"]: r["zustand"] for r in s["laeufe"]}["Abendanalyse"] != "abgebrochen"


def test_falsche_art_am_sonntag_zaehlt_als_wochenbericht():
    # 13.12.2026 (Sonntag) 17:35 Berlin, von der alten Uhrzeit-Zuordnung als „Tagesanalyse“ protokolliert
    log = pd.DataFrame([{"start_utc": "2026-12-13T16:35:01Z", "art": "Tagesanalyse", "modus": "online", "schritte_fehler": 0}])
    s = H.status(log, _now("2026-12-13 22:00"), start_ab="2026-12-13 00:00")
    z = {r["lauf"]: r["zustand"] for r in s["laeufe"]}
    assert z["Wochenbericht"] == "ok"


def test_lauf_art_sonntag_abend():
    from tools.desk_daily import lauf_art
    assert lauf_art(_now("2026-12-13 17:35")) == "Wochenbericht"
    assert lauf_art(_now("2026-12-14 13:40")) == "Tagesanalyse"
