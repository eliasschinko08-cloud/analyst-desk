from tools import desk_signale as S


def _r(t, sl, ss, **k):
    return {"ticker": t, "name": t, "markt": k.get("markt", "US"), "score": sl, "score_short": ss, "sperre": k.get("sperre", ""),
            "tage": 300, "vorschlag_stop_pct": 0.06, "vorschlag_target_pct": 0.1, "vorschlag_max_days": 20,
            "vorschlag_p_basis": k.get("p", 0.3), "vorschlag_breakeven_p": 0.4, "vorschlag_short_p_basis": k.get("ps", 0.5),
            "vorschlag_short_breakeven_p": 0.42, "begruendung": "RS stark", "begruendung_short": "RS schwach"}


def test_regel():
    A = {x["ticker"]: x for x in S.einschaetzen([
        _r("L", 0.8, 0.2), _r("SH", 0.2, 0.9), _r("N", 0.5, 0.5), _r("G", 0.9, 0.1, sperre="Zahlen 2026-12-20"),
        _r("EU1", 0.9, 0.1, markt="EUROPA"), _r("EU2", 0.9, 0.1, markt="EUROPA"), _r("ID", 0.1, 0.9)],
        offene_ideen={"ID": {"direction": "long", "stop_pct": 0.05, "target_pct": 0.08, "max_days": 15, "id": "D-1"}},
        scalable={"EU2": "bestätigt"})}
    assert (A["L"]["richtung"], A["L"]["staerke"]) == ("LONG", "mittel")          # Basisrate 30 % < 40 % → Statistik dagegen
    assert (A["SH"]["richtung"], A["SH"]["staerke"]) == ("SHORT", "stark")        # 50 % ≥ 42 %
    assert A["N"]["richtung"] == "NEUTRAL"
    assert A["G"]["staerke"] == "gesperrt" and "Zahlen" in A["G"]["sperren"][0]
    assert A["EU1"]["staerke"] == "gesperrt" and A["EU2"]["staerke"] == "mittel"   # Europa ohne Scalable-Bestätigung gesperrt
    assert (A["ID"]["richtung"], A["ID"]["staerke"], A["ID"]["stop_pct"]) == ("LONG", "Desk-Idee", 0.05)


def test_reihenfolge():
    out = S.einschaetzen([_r("N", 0.1, 0.1), _r("SH", 0.2, 0.9), _r("L", 0.8, 0.2)])
    assert [x["ticker"] for x in out] == ["SH", "L", "N"]
