"""KONZEPT-Nachtrag 19.12.2026 (1): Börsengänge ab 20 Handelstagen, gekennzeichnet „ohne Statistik“."""
from tools.desk_signale import einschaetzen


def _r(tage, p=0.6, be=0.4):
    return {"ticker": "ANT", "name": "Anthropic", "markt": "US", "score": 0.8, "score_short": 0.1, "tage": tage,
            "vorschlag_p_basis": p, "vorschlag_breakeven_p": be, "vorschlag_stop_pct": 0.1, "vorschlag_target_pct": 0.2}


def test_unter_20_tagen_gesperrt():
    x = einschaetzen([_r(15)])[0]
    assert x["staerke"] == "gesperrt" and any("Kurstage" in s for s in x["sperren"])


def test_ab_20_tagen_umsetzbar_aber_ohne_statistik():
    x = einschaetzen([_r(22)])[0]
    assert x["sperren"] == [] and x["boersengang"] is True
    assert x["staerke"] == "mittel" and x["statistik_ok"] is False      # nie „stark“ ohne Statistik
    assert x["grund"].startswith("Börsengang – ohne Statistik (22 Handelstage)")


def test_ab_60_tagen_normal():
    x = einschaetzen([_r(80)])[0]
    assert x["boersengang"] is False and x["staerke"] == "stark"
