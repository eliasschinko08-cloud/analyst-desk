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


def test_top3_regel():
    def x(t, r, p, be=0.4, sek="A", st="mittel"):
        return {"ticker": t, "richtung": r, "staerke": st, "basisrate": p, "breakeven": be, "sektor": sek,
                "punkte_long": 0.8, "punkte_short": 0.1, "stop_pct": 0.05, "ziel_pct": 0.1, "schluss": 100.0}
    sig = [x("A1", "LONG", 0.36, sek="A"), x("A2", "LONG", 0.35, sek="A"), x("B", "SHORT", 0.30, sek="B"),
           x("C", "LONG", 0.39, sek="C"), x("D", "LONG", 0.38, sek="D"), x("G", "LONG", 0.5, sek="G", st="gesperrt"),
           x("I", "LONG", 0.5, sek="I", st="Desk-Idee")]
    news = [{"ticker": "C", "zeit": "2026-12-13 10:00", "richtung": "negativ", "titel": "Gewinnwarnung"}]
    T = S.top3(sig, news, "2026-12-14")
    assert [y["ticker"] for y in T["liste"]] == ["D", "A1", "B"]        # C raus (News dagegen), A2 raus (Sektor A schon belegt)
    assert T["raus_news"][0]["ticker"] == "C"
    assert T["liste"][2]["stop_preis"] == 105.0 and T["liste"][2]["ziel_preis"] == 90.0   # Short: Stop über, Ziel unter dem Kurs
    assert T["liste"][0]["stop_preis"] == 95.0


def test_top3_ohne_red_team_ablehnung(tmp_path):
    from tools import desk_signale as S
    sh = tmp_path / "shadow.csv"
    sh.write_text("id,published_utc,ticker,name,direction,stop_pct,target_pct,max_days,conviction,category,thesis,sources\n"
                  "X-1,2026-12-14T06:00:00Z,AAA,A,long,0.05,0.09,20,1,other,\"Verworfen: Red Team Einwand schwer\",x\n"
                  "X-2,2026-11-01T06:00:00Z,BBB,B,long,0.05,0.09,20,1,other,\"Verworfen: Red Team Einwand schwer\",x\n")
    ab = S.red_team_abgelehnt("2026-12-17", sh)
    assert set(ab) == {"AAA"}            # BBB älter als 14 Tage
    sig = [{"ticker": t, "richtung": "LONG", "staerke": "mittel", "basisrate": 0.4, "breakeven": 0.4, "punkte_long": 0.7,
            "sektor": s, "stop_pct": 0.05, "ziel_pct": 0.09, "schluss": 10} for t, s in (("AAA", "X"), ("BBB", "Y"))]
    r = S.top3(sig, [], "2026-12-17", abgelehnt=ab)
    assert [x["ticker"] for x in r["liste"]] == ["BBB"]
    assert any(x["ticker"] == "AAA" and "Red Team" in x["grund"] for x in r["raus_news"])


def test_news_gegen_nur_eigene_schlagzeile():
    from tools.desk_signale import _news_gegen
    x = {"ticker": "CSCO", "name": "Cisco", "richtung": "LONG"}
    fremd = [{"ticker": "CSCO", "art": "Schlagzeile", "richtung": "negativ", "zeit": "2026-12-17 13:47", "titel": "Ciena Falls 12.6% in 1 Week"}]
    assert _news_gegen(x, fremd, "2026-12-17") is None
    eigen = [{"ticker": "CSCO", "art": "Schlagzeile", "richtung": "negativ", "zeit": "2026-12-17 13:47", "titel": "Cisco plunges after guidance cut"}]
    assert _news_gegen(x, eigen, "2026-12-17") is not None
    sec = [{"ticker": "CSCO", "art": "Insider", "richtung": "negativ", "zeit": "2026-12-17 13:47", "titel": "Director 5 Mio $"}]
    assert _news_gegen(x, sec, "2026-12-17") is not None
