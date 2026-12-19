"""Baut die Daten der Analyst-Desk-Web-App (app/desk/data.json) aus den Repo-Dateien.

    python -m tools.desk_app            # schreibt app/desk/data.json

Die App (app/desk/index.html) lädt data.json und zeigt Cockpit, Ideen, Watchlist, Analysen, Akten, Research, Kalender
und Team. Neu veröffentlichen: data.json (und bei Layout-Änderungen index.html) mit dem Artifact-Werkzeug ins
bestehende Artifact (Slug in docs/desk/FIRMA.md, Abschnitt „Web-App“).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

from tools import desk_eval as E
from tools import desk_data as DD
from tools import desk_quant as Q
from tools import desk_dq as DQ
from tools import desk_stats as ST
from tools import desk_backtest as BT
from tools import desk_instruments as IN
from tools import desk_order as OR
from tools import desk_feed as FD
from tools import desk_paper as PP
from tools import desk_8k as K8
from tools import desk_geo as GEO
from tools import desk_cb as CB
from tools import desk_finra as FI
from tools import desk_13f as F13
from tools import desk_av as AVT
from tools import desk_health as HE
from tools import desk_esef as ESEF
from tools import desk_de_zahlen as DEZ

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "app" / "desk" / "data.json"
UNI = ROOT / "desk" / "universe.csv"


def _md(p: Path) -> str:
    return p.read_text(encoding="utf-8") if p.exists() else ""


def _csv(p: Path) -> list[dict]:
    if not p.exists():
        return []
    df = pd.read_csv(p)
    return json.loads(df.to_json(orient="records", force_ascii=False))


def ampel(text: str) -> str:
    ms = list(re.finditer(r"Markt-Ampel:?\s*\**\s*([A-ZÄÖÜa-zäöü\-– ]+?)\**\s*(?:\n|$|\()", text))
    m = ms[-1] if ms else None        # letzte Ampel des Tages (Abendanalyse kann sie ändern, 11.12.2026)
    return m.group(1).strip(" *") if m else ""


def btc_score(watch: str) -> str:
    for line in watch.splitlines():
        if line.startswith("| **Bitcoin"):
            m = re.findall(r"(\d)/4", line)
            return f"{m[-1]}/4" if m else ""
    return ""


def build() -> dict:
    journals = sorted((ROOT / "desk" / "journal").glob("*.md"), reverse=True)
    jour = [{"name": p.stem, "text": _md(p)} for p in journals]
    main = [j for j in jour if re.fullmatch(r"\d{4}-\d{2}-\d{2}", j["name"])]
    latest = main[0] if main else (jour[0] if jour else {"name": "", "text": ""})
    cov = [{"ticker": p.stem, "text": _md(p)} for p in sorted((ROOT / "desk" / "coverage").glob("*.md"))
           if not p.stem.startswith("_")]
    res = [{"name": p.stem, "text": _md(p)} for p in sorted((ROOT / "desk" / "research").glob("*.md"))]
    sig = _csv(ROOT / "desk" / "signals.csv")
    fc = {r["id"]: r["p_target"] for r in _csv(ROOT / "desk" / "forecasts.csv")}
    # Auswertung (Status, Ergebnis) je Idee
    status = {}
    try:
        r, summ = E.run(ROOT / "desk" / "signals.csv", ROOT / "data" / "desk" / "prices", universe=UNI)
        for _, x in r.iterrows():
            status[x["id"]] = {k: (None if pd.isna(x[k]) else (str(x[k]) if k in ("entry", "exit") else x[k]))
                               for k in ("status", "entry", "exit", "reason", "net", "spy", "excess")}
        summ = {k: (None if isinstance(v, float) and pd.isna(v) else v) for k, v in summ.items()}
        verdict = E.verdict(summ)
    except Exception as e:  # Auswertung darf die App nie blockieren
        summ, verdict = {"fehler": str(e)}, ""
    last = {}
    pdir = ROOT / "data" / "desk" / "prices"
    for s in sig:
        p = pdir / f"{s['ticker']}.csv"
        if p.exists():
            d = pd.read_csv(p).sort_values("date")
            last[s["ticker"]] = {"date": str(d["date"].iloc[-1]), "close": float(d["close"].iloc[-1])}
    for s in sig:
        s["p_target"] = fc.get(s["id"])
        s["eval"] = status.get(s["id"], {})
        s["last"] = last.get(s["ticker"])
        s["position_eur"] = round(E.position_eur(float(s["stop_pct"])), 0)
    try:  # Mark-to-Market offener Ideen (Abstand zu Stop/Ziel, Resttage)
        m = E.mark_to_market(ROOT / "desk" / "signals.csv", pdir, UNI)
        mtm = {x["id"]: x for x in json.loads(m.to_json(orient="records", date_format="iso"))} if len(m) else {}
    except Exception:
        mtm = {}
    for s in sig:
        s["mtm"] = mtm.get(s["id"])
    # Kursreihen (letzte 90 Tage) für Ideen-Ticker und SPY – für die Mini-Charts der App
    series = {}
    for t in sorted({s["ticker"] for s in sig} | {"SPY"}):
        p = pdir / f"{t}.csv"
        if p.exists():
            d = pd.read_csv(p).sort_values("date").tail(90)
            series[t] = [[str(r.date), round(float(r.open), 4), round(float(r.close), 4)] for r in d.itertuples()]
    hist = [{"datum": j["name"], "ampel": ampel(j["text"])} for j in reversed(main) if ampel(j["text"])]
    grund = ampel_grund(main, ampel(latest["text"]))
    # Schattenbuch mit Auswertung (für den Performance-Vergleich)
    shadow = _csv(ROOT / "desk" / "shadow.csv")
    try:
        if shadow:
            rs, _ = E.run(ROOT / "desk" / "shadow.csv", pdir, universe=UNI)
            st = {x["id"]: x for x in json.loads(rs.to_json(orient="records", date_format="iso"))}
            for x in shadow:
                x["eval"] = st.get(x["id"], {})
    except Exception:
        pass
    watch = _md(ROOT / "desk" / "watchlist.md")
    return {
        "quant": quant(pdir),
        "stand": pd.Timestamp.now(tz="Europe/Berlin").strftime("%d.%m.%Y %H:%M"),
        "ampel": ampel(latest["text"]), "ampel_datum": latest["name"], "ampel_grund": grund,
        "btc": btc_score(watch),
        "signals": sig, "series": series, "ampel_hist": hist, "shadow": shadow,
        "summary": summ, "verdict": verdict,
        "watchlist": watch, "kalender": _md(ROOT / "desk" / "kalender.md"),
        "journals": jour, "coverage": cov, "research": res,
        "universe": _csv(ROOT / "desk" / "universe.csv"),
        "konzept": _md(ROOT / "docs" / "desk" / "KONZEPT.md"), "firma": _md(ROOT / "docs" / "desk" / "FIRMA.md"),
    }


def _records(df: pd.DataFrame) -> list[dict]:
    return json.loads(df.to_json(orient="records", force_ascii=False, date_format="iso")) if len(df) else []


def _mit_filing(f: pd.DataFrame, path: Path | None = None) -> pd.DataFrame:
    """19.12.2026: Neueres Quartal aus data/desk/sec_luecken.csv (10-Q vor companyfacts, 6-K-Tabellen) als Spalte `filing`
    anhängen – nur wenn die Periode jünger ist als `quartal_ende`. Die companyfacts-Werte bleiben unverändert (J/J-Werte gibt
    es für die Ergänzung nicht, das Vorjahresquartal fehlt in der Datei)."""
    path = path or ROOT / "data" / "desk" / "sec_luecken.csv"
    if f is None or not len(f) or not path.exists():
        return f
    l = pd.read_csv(path)
    if not len(l):
        return f
    neu = {}
    for (t, pe), g in l.groupby(["ticker", "periode_ende"]):
        w = dict(zip(g["kennzahl"], g["wert"]))
        if "umsatz_q" not in w:
            continue
        u = w["umsatz_q"]
        x = {"periode_ende": pe, "form": g["form"].iloc[0], "eingereicht": g["eingereicht"].iloc[0],
             "quelle_url": g.loc[g["kennzahl"] == "umsatz_q", "quelle_url"].iloc[0], "umsatz_q": u}
        for k in ("op_ergebnis_q", "nettogewinn_q", "op_cashflow_q"):
            x[k] = w.get(k)
        x["op_marge"] = w["op_ergebnis_q"] / u if w.get("op_ergebnis_q") is not None and u else None
        x["netto_marge"] = w["nettogewinn_q"] / u if w.get("nettogewinn_q") is not None and u else None
        if t not in neu or pe > neu[t]["periode_ende"]:
            neu[t] = x
    f = f.copy()
    f["filing"] = [neu[t] if t in neu and (pd.isna(q) or str(neu[t]["periode_ende"]) > str(q)) else None
                   for t, q in zip(f["ticker"], f["quartal_ende"])]
    return f


def quant(pdir: Path) -> dict:
    """Quant-Werkbank für die App (tools/desk_quant.py): Makro-Regime, Makroreihen, Radar, Insider, Prognose-Labor,
    Fundamentaldaten, Datenbestand. Jeder Teil darf einzeln fehlen – die App zeigt dann „noch keine Daten“."""
    out: dict = {}
    parts = {
        "regime": lambda: Q.macro_regime(spy=E.load_prices(pdir / "SPY.csv")),
        "macro": lambda: Q.macro_series(),
        "radar": lambda: _records(Q.radar(pdir)),
        "insider": lambda: _records(Q.insider_summary()),
        "insider_kaeufe": lambda: _records(_buys()),
        "lab": lambda: _records(Q.forecast_lab(prices=pdir)),
        "fundamentals": lambda: _records(_mit_filing(Q.fundamentals())),
        "bestand": lambda: _records(DD.inventory(pdir)),
        "abrufe": lambda: _records(pd.read_csv(DD.LOG).tail(60)) if DD.LOG.exists() else [],
        "plan": lambda: [{"ticker": t, "grund": g} for t, g in DD.plan(8)],
        "radar_log": lambda: _radar_log(pdir),
        "reaktionen": lambda: _records(Q.earnings_reactions(prices=pdir).head(80)),
        "termine_geschaetzt": lambda: Q.next_earnings_estimate(),
        "termine": lambda: Q.next_earnings(),
        "kalibrierung": lambda: _records(Q.calibration(Q.forecast_lab(prices=pdir))),
        "dq": lambda: _records(DQ.run()),
        "statistik": lambda: _statistik(),
        "regime_log": lambda: _records(pd.read_csv(ST.REGIME_LOG).tail(250)) if ST.REGIME_LOG.exists() else [],
        "merkmale": lambda: _records(ST.feature_ic()),
        "schnappschuesse": lambda: len(list((ROOT / "data" / "desk" / "snapshots").glob("*.csv"))),
        "werte": lambda: _werte(pdir),
        "esef": lambda: {**DEZ.app_daten(), **ESEF.app_daten()},   # ESEF (primär) vor SEC-20-F/Yahoo für DE-Werte
        "esef_abgleich": lambda: DEZ.abgleich_stand(),
        "kursquellen": lambda: _records(pd.read_csv(ROOT / "data" / "desk" / "kursquellen.csv"))
        if (ROOT / "data" / "desk" / "kursquellen.csv").exists() else [],
        "quellen_stand": lambda: _quellen_stand(pdir),
        "kontingent": lambda: __import__("tools.desk_kontingent", fromlist=["bericht"]).bericht(),
        "kaeufer": lambda: _records(pd.read_csv(ROOT / "data" / "desk" / "insider" / "kaeufer.csv"))
        if (ROOT / "data" / "desk" / "insider" / "kaeufer.csv").exists() else [],
        "instrumente": lambda: _records(IN.build()),
        "abdeckung": lambda: IN.coverage(IN.build()),
        "indizes": lambda: IN.index_overview(),
        "backtests": lambda: json.loads(BT.OUT_JSON.read_text()) if BT.OUT_JSON.exists() else None,
        "bitcoin": lambda: __import__("tools.desk_bitcoin", fromlist=["status"]).status(),   # 12.12.2026
        "finnhub": lambda: __import__("tools.desk_finnhub", fromlist=["je_wert"]).je_wert(),   # 12.12.2026
        "positionierung": lambda: __import__("tools.desk_positionierung", fromlist=["app_daten"]).app_daten(),   # 12.12.2026
        "korrelation": lambda: _korrelation(),   # 12.12.2026
        "wirtschaftskalender": lambda: __import__("tools.desk_wirtschaft", fromlist=["kalender"]).kalender(),   # 12.12.2026
        "backtests_zusatz": lambda: _bt_zusatz(),   # B7–B9 (eigene Werkzeuge, 12.12.2026)
        "orders": lambda: _orders(),
        "broker": lambda: {k: v for k, v in OR.load_cfg().items() if not k.startswith("_")},
        "feed": lambda: FD.feed(30),
        "papier": lambda: PP.simulate_book(),
        "verzoegerung": lambda: FD.VERZOEGERUNG,
        # Zusatzquellen seit 07.12.2026 (nur Information, keine Regeländerung)
        "gesundheit": lambda: HE.status(),
        "neu": lambda: _neu(),
        "scout": lambda: __import__("tools.desk_scout", fromlist=["app_daten"]).app_daten(),       # 10.12.2026
        "monitor": lambda: __import__("tools.desk_monitor", fromlist=["monitor"]).monitor(),   # 10.12.2026
        "welt": lambda: __import__("tools.desk_welt", fromlist=["uebersicht"]).uebersicht(),   # 13.12.2026 Weltmärkte
        "kurve": lambda: __import__("tools.desk_kurve", fromlist=["kurve"]).kurve(),   # 13.12.2026 US-Zinskurve
        "geldmarkt": lambda: __import__("tools.desk_geldmarkt", fromlist=["uebersicht"]).uebersicht(),   # 13.12.2026 NY Fed + Weltbank
        "dividenden": lambda: __import__("tools.desk_dividenden", fromlist=["app_daten"]).app_daten(),   # 13.12.2026 DVD
        "geo": lambda: GEO.overview(),
        "notenbanken": lambda: _notenbanken(),
        "arxiv": lambda: [{k: v for k, v in r.items() if k != "zusammenfassung"} for r in CB.latest(CB.DATA / "arxiv_gesehen.csv", 20)],
        "pressemitteilungen": lambda: [{k: v for k, v in r.items() if k != "kernsaetze"} for r in K8.latest(n=30)],
        "transkripte": lambda: AVT.overview().get("transkripte", []),
    }
    for k, f in parts.items():
        try:
            out[k] = f()
        except Exception as e:  # ein fehlender Teil blockiert die App nicht
            out[k] = None
            out.setdefault("fehler", {})[k] = str(e)[:200]
    try:                                             # 13.12.2026: News & Auswirkung – braucht die übrigen Teile, daher zuletzt
        out["news"] = __import__("tools.desk_news", fromlist=["impact"]).impact(out)
        try:                                                    # 13.12.2026: klare Einschätzung je Aktie (LONG/SHORT/NEUTRAL)
            out["signale"] = __import__("tools.desk_signale", fromlist=["bauen"]).bauen(out)
            out["top3"] = __import__("tools.desk_signale", fromlist=["top3"]).top3(
                out["signale"], (out.get("news") or {}).get("items"), __import__("tools.desk_signale", fromlist=["heute_berlin"]).heute_berlin())
        except Exception as e2:
            out["signale"] = None
            out.setdefault("fehler", {})["signale"] = str(e2)[:200]
    except Exception as e:
        out["news"] = None
        out.setdefault("fehler", {})["news"] = str(e)[:200]
    try:                                             # 13.12.2026: Nächster Börsentag – nutzt News, Regime, Welt, Termine
        out["vorschau"] = __import__("tools.desk_vorschau", fromlist=["uebersicht"]).uebersicht(out)
    except Exception as e:
        out["vorschau"] = None
        out.setdefault("fehler", {})["vorschau"] = str(e)[:200]
    try:                                             # 19.12.2026: Sperrfristen (Lock-up) aus Prospekten, für „Heute wichtig“
        sp = ROOT / "desk" / "sperrfristen.csv"
        out["sperrfristen"] = pd.read_csv(sp, dtype=str).fillna("").to_dict("records") if sp.exists() else []
    except Exception as e:
        out["sperrfristen"] = []
        out.setdefault("fehler", {})["sperrfristen"] = str(e)[:200]
    return out


def ampel_grund(journale: list, aktuell: str | None) -> dict | None:
    """Begründung des Teams für die aktuelle Markt-Ampel, wörtlich aus dem Journal: die jüngste Klammer nach
    „Ampel … **FARBE** (…)“ mit derselben Farbe wie heute (mind. 25 Zeichen, „unverändert“ allein zählt nicht).
    Dazu: seit welchem Journal die Farbe gilt und welche Farbe davor galt. Nichts gefunden → None."""
    if not aktuell:
        return None
    muster = re.compile(r"Ampel[^\n]*?\*\*(ROT-GELB|GELB-ROT|GRÜN-GELB|GELB-GRÜN|ROT|GELB|GRÜN)\*\*\s*\(([^)]{25,})\)")
    out = {"text": None, "journal": None, "seit": None, "vorher": None}
    for j in journale:   # neueste zuerst
        treffer = [m for m in muster.finditer(j.get("text", "")) if m.group(1) == aktuell]
        if treffer:
            out["text"] = re.sub(r"\s+", " ", re.sub(r"\*\*", "", treffer[-1].group(2))).strip()
            out["journal"] = j.get("name")
            break
    farben = [(j.get("name"), ampel(j.get("text", ""))) for j in journale]
    for name, f in farben:
        if f == aktuell:
            out["seit"] = name
        elif f:
            out["vorher"] = f
            break
    # Anlass des Wechsels: erste begründete Nennung der Farbe im Journal, ab dem sie gilt
    out["anlass"] = None
    for j in journale:
        if j.get("name") == out["seit"]:
            t = [m for m in muster.finditer(j.get("text", "")) if m.group(1) == aktuell]
            if t:
                out["anlass"] = re.sub(r"\s+", " ", re.sub(r"\*\*", "", t[0].group(2))).strip()
            break
    if out["anlass"] == out["text"]:
        out["anlass"] = None
    return out


def _korrelation(tage: int = 60) -> dict:
    """Korrelation der Tagesrenditen (letzte `tage` Kurstage) für Papier-/Desk-Positionen und Watchlist-Werte im Universum, dazu SPY –
    Klumpenrisiko-Prüfung für die App (12.12.2026, nur Information)."""
    import re as _re
    pdir = ROOT / "data" / "desk" / "prices"
    t: list[str] = []
    try:
        pp = pd.read_csv(ROOT / "desk" / "papier.csv")
        t += pp["ticker"].tail(12).tolist()
    except Exception:
        pass
    try:
        t += pd.read_csv(ROOT / "desk" / "signals.csv")["ticker"].tolist()
        wl = (ROOT / "desk" / "watchlist.md").read_text(encoding="utf-8").split("## Archiv")[0]
        t += _re.findall(r"^\| \*\*([A-Z][A-Z.]{0,6})\*\*", wl, flags=_re.M)
    except Exception:
        pass
    t = [x for x in dict.fromkeys(t) if (pdir / f"{x}.csv").exists()]
    ser = {}
    for x in t + ["SPY"]:
        d = E.load_prices(pdir / f"{x}.csv")
        if d is not None and len(d) > tage:
            ser[x] = d.set_index("date")["close"].astype(float).pct_change().tail(tage)
    if len(ser) < 3:
        return {}
    m = pd.DataFrame(ser).dropna(how="all")
    c = m.corr(min_periods=int(tage * 0.6)).round(2)
    keys = list(c.columns)
    return {"tage": tage, "werte": keys, "matrix": [[None if pd.isna(v) else float(v) for v in c.loc[k, keys]] for k in keys],
            "stand": str(m.index.max())}


def _bt_zusatz() -> list[dict]:
    """Kurzfassung der historischen Tests B7 (Insider), B8 (13D), B9 (Zahlen-Reaktion) für die App."""
    out = []
    for f, md in (("backtest_b7.json", "docs/desk/backtest_b7.md"), ("backtest_b8.json", "docs/desk/backtest_b8.md"),
                  ("backtest_b9.json", "docs/desk/backtest_b9.md"), ("backtest_b10.json", "docs/desk/backtest_b10.md"), ("backtest_b11.json", "docs/desk/backtest_b11.md")):
        p = ROOT / "data" / "desk" / f
        if not p.exists():
            continue
        r = json.loads(p.read_text())
        for s in (r.get("strategien") or ([r["B9"]] if "B9" in r else [])):
            out.append({"id": s["id"], "name": s["name"], "stand": r.get("erstellt"), "is_trades": s["is"].get("trades"),
                        "is_avg": s["is"].get("avg"), "oos_trades": s["oos"].get("trades"), "oos_avg": s["oos"].get("avg"),
                        "pf_15": s["oos_15"].get("pf"), "placebo_p95": s["placebo"].get("p95"), "ueber_spy": s.get("ueber_spy_oos"),
                        "urteil": s["urteil"], "bericht": md})
    return out


def _neu(stunden: int = 36, now=None) -> list[dict]:
    """„Neu seit gestern“ (07.12.2026): je Quelle die Einträge der letzten `stunden` (Veröffentlichung laut Quelle bzw.
    erster Abruf durch den Desk), plus Termine der nächsten 2 Handelstage. Nur Daten, keine Bewertung."""
    now = pd.Timestamp(now, tz="UTC") if now is not None else pd.Timestamp.now("UTC")
    ab = now - pd.Timedelta(hours=stunden)
    out = []
    t = lambda x: pd.to_datetime(x, utc=True, errors="coerce")
    pm = ROOT / "data" / "desk" / "pressemitteilungen.csv"
    if pm.exists():
        d = pd.read_csv(pm)
        for r in d[t(d["accepted_utc"]) >= ab].sort_values("accepted_utc", ascending=False).to_dict("records"):
            uy = r.get("umsatz_yoy")
            out.append({"art": "Zahlen", "ticker": r["ticker"], "zeit": r["accepted_utc"], "url": r.get("ex99_url") or r["url"],
                        "text": "Ergebnis-Pressemitteilung" + (f": Umsatz {uy:+.1f} % J/J" if pd.notna(uy) else "")
                                + f", Prognose {r.get('prognose') or '–'}"})
    f4 = ROOT / "data" / "desk" / "insider" / "form4.csv"
    if f4.exists():
        d = pd.read_csv(f4)
        d = d[(d["code"] == "P") & (t(d["filed"]) >= ab.normalize())]
        for (tk, ins_), g in d.groupby(["ticker", "insider"]):
            out.append({"art": "Insider-Kauf", "ticker": tk, "zeit": str(g["filed"].max()), "url": g["url"].iloc[0],
                        "text": f"{ins_} ({g['role'].iloc[0]}) kauft für {g['value_usd'].sum() / 1e3:,.0f} Tsd. $".replace(",", ".")})
    nb = ROOT / "data" / "desk" / "notenbank_gesehen.csv"
    if nb.exists():
        d = pd.read_csv(nb)
        for r in d[t(d["veroeffentlicht_utc"]) >= ab].to_dict("records"):   # Veröffentlichung, nicht Erstabruf
            out.append({"art": "Notenbank", "ticker": r["quelle"], "zeit": r["veroeffentlicht_utc"], "url": r["url"], "text": r["titel"]})
    ax = ROOT / "data" / "desk" / "arxiv_gesehen.csv"
    if ax.exists():
        d = pd.read_csv(ax)
        n = d[t(d["eingereicht_utc"]) >= ab - pd.Timedelta(days=2)]   # arXiv erscheint gebündelt, Wochenenden ohne
        if len(n):
            out.append({"art": "Forschung", "ticker": "arXiv", "zeit": str(n["erstmals_gesehen"].max()), "url": "#research",
                        "text": f"{len(n)} neue Studie{'n' if len(n) > 1 else ''} (q-fin), z. B. „{n['titel'].iloc[0][:90]}“"})
    try:
        g = GEO.overview().get("gpr") or {}
        v = g.get("verlauf") or []
        if len(v) > 8 and v[-8] and (v[-1] / v[-8] - 1) > 0.25:
            out.append({"art": "Geopolitik", "ticker": "GPR", "zeit": g["datum"], "url": "#makro",
                        "text": f"Risiko-Index 7-T-Mittel {v[-1]:.0f} (vor einer Woche {v[-8]:.0f}, +{100 * (v[-1] / v[-8] - 1):.0f} %)"})
    except Exception:
        pass
    for tk, v in FI.summary().items():
        if v.get("z5") is not None and abs(v["z5"]) >= 2:
            out.append({"art": "Leerverkäufe", "ticker": tk, "zeit": v["stand"], "url": f"#wert/{tk}",
                        "text": f"Leerverkaufsanteil 5 T weicht {v['z5']:+.1f} σ ab ({100 * v['anteil']:.0f} % zuletzt)"})
    try:                                     # Börsengänge (10.12.2026): neu erkannt bzw. ≥ 20 Kurstage → Aufnahme prüfen
        from tools import desk_ipo
        bg = ROOT / "data" / "desk" / "boersengaenge.csv"
        if bg.exists():
            d = pd.read_csv(bg)
            for r in d[t(d["erkannt_utc"]) >= ab].to_dict("records"):
                out.append({"art": "Börsengang", "ticker": str(r["ticker"]) if pd.notna(r["ticker"]) else r["name"], "zeit": r["prospekt_utc"],
                            "url": r["prospekt_url"], "text": f"{r['name']} – Prospekt 424B4 ({r['erstregistrierung']}), {r['boerse'] if pd.notna(r['boerse']) else 'Börse offen'}"})
        for k in desk_ipo.kandidaten():
            if (k["kurstage"] or 0) >= 20:
                out.append({"art": "Börsengang", "ticker": k["ticker"], "zeit": k["prospekt"], "url": k["url"],
                            "text": f"{k['name']}: {k['kurstage']} Kurstage – Aufnahme ins Universum prüfen"})
    except Exception:
        pass
    try:                                     # Alarme (10.12.2026): Watchlist-Kursbedingungen, offene Ideen nahe Stop/Ziel
        from tools import desk_alarme
        out += desk_alarme.alle()
    except Exception:
        pass
    bis = (now.tz_localize(None) + pd.offsets.BDay(2)).strftime("%Y-%m-%d")
    for tk, v in Q.next_earnings().items():
        if now.strftime("%Y-%m-%d") <= v["datum"] <= bis and not v["quelle"].startswith("geschätzt"):
            out.append({"art": "Termin", "ticker": tk, "zeit": v["datum"], "url": f"#wert/{tk}",
                        "text": f"Quartalszahlen {v['datum']}" + (f" ({v['zeit']})" if v.get("zeit") else "") + f" – {v['quelle']}"})
    return out


def _notenbanken(n: int = 7) -> list[dict]:
    """Je Notenbank die jüngsten n Mitteilungen (die EZB veröffentlicht viel öfter als die Fed)."""
    rows = CB.latest(CB.DATA / "notenbank_gesehen.csv", 500)
    out = [r for qn in ("Fed", "EZB") for r in [x for x in rows if x["quelle"] == qn][:n]]
    return sorted(out, key=lambda r: r["veroeffentlicht_utc"], reverse=True)


def _orders() -> dict:
    """Ordervorschau je Idee (signals.csv und shadow.csv) – nur Rechnung und Übergabetext, nie Ausführung."""
    out = {}
    for book in (ROOT / "desk" / "signals.csv", ROOT / "desk" / "shadow.csv", ROOT / "desk" / "papier.csv"):
        if not book.exists():
            continue
        for sid in pd.read_csv(book)["id"]:
            try:
                out[sid] = OR.preview_for_signal(sid, signals=book)
            except Exception as e:
                out[sid] = {"fehler": str(e)[:160]}
    return out


def _statistik() -> list[dict]:
    """Vertiefte Auswertung je Buch (tools/desk_stats.py), auf das für die App Nötige gekürzt."""
    out = []
    for name, p in ST.BOOKS.items():
        b = ST.book_stats(name, p)
        if not b["eintraege"]:
            out.append({"buch": name, "eintraege": 0})
            continue
        v, z, a = b["verlauf"], b["zerlegung"], b["nach_ampel"]
        out.append({"buch": name, "eintraege": b["eintraege"], "abgeschlossen": b["abgeschlossen"],
                    "bootstrap": b["bootstrap"], "sd": b["sd"], "sd_annahme": b["sd_annahme"], "noetig_n": b["noetig_n"],
                    "stop_verbraucht": float(v["stop_verbraucht"].mean()) if len(v) else None,
                    "ziel_anteil": float(v["ziel_erreicht_anteil"].mean()) if len(v) else None,
                    "mae": float(v["mae"].mean()) if len(v) else None, "mfe": float(v["mfe"].mean()) if len(v) else None,
                    "alpha": float(z["alpha"].mean()) if len(z) else None,
                    "markt_anteil": float(z["markt_anteil"].mean()) if len(z) else None,
                    "beta": float(z["beta"].mean()) if len(z) else None,
                    "nach_ampel": _records(a) if len(a) else []})
    return out


def _radar_log(pdir: Path) -> dict:
    p = ROOT / "desk" / "radar_log.csv"
    if not p.exists():
        return {"eintraege": [], "summary": {}}
    res, summ = E.run(p, pdir, universe=UNI)
    log = pd.read_csv(p)
    ev = {x["id"]: x for x in _records(res)}
    rows = [{**r, "eval": ev.get(r["id"], {})} for r in _records(log)]
    return {"eintraege": rows[-40:], "summary": {k: (None if isinstance(v, float) and pd.isna(v) else v) for k, v in summ.items()}}


KURSE_DIR = ROOT / "app" / "desk" / "kurse"


def _reihe(d, c, s50, s200, k, r) -> list:
    """[Datum, Schluss, SMA50, SMA200, Eröffnung, Hoch, Tief, Volumen] je Tag – die ersten vier Felder unverändert (bestehende Leser),
    Eröffnung/Hoch/Tief seit 12.12.2026 für den Kerzenchart (Lightweight Charts)."""
    o = d["open"] if "open" in d else c
    h = d["high"] if "high" in d else c
    lo = d["low"] if "low" in d else c
    # Volumen (19.12.2026) als achtes Feld für die Volumenbalken im Kerzenchart; fehlt es, steht None
    vo = d["volume"] if "volume" in d else None
    vv = lambda i: None if vo is None or pd.isna(vo[i]) else int(vo[i])
    return [[str(d.at[i, "date"]), r(c[i]), r(s50[i]), r(s200[i]), r(o[i]), r(h[i]), r(lo[i]), vv(i)] for i in k]


def _werte(pdir: Path) -> dict:
    """Je Ticker für die Wertpapier-Ansicht: Schlusskurse (bis 260 Tage) mit 50/200-Tage-Linie, Insider-Geschäfte
    (Kauf/Verkauf, 365 Tage, höchstens 20) und die letzten Ergebnismeldungen (SEC 8-K 2.02)."""
    out: dict = {}
    for f in sorted(pdir.glob("*.csv")):
        d = E.load_prices(f)
        if d is None or not len(d):
            continue
        c = d["close"].astype(float)
        s50, s200 = c.rolling(50).mean(), c.rolling(200).mean()
        k = d.tail(260).index
        r = lambda v: None if pd.isna(v) else round(float(v), 4)
        # Kursreihen liegen je Wert in app/desk/kurse/<TICKER>.json (lädt erst beim Öffnen der Wertpapier-Ansicht)
        KURSE_DIR.mkdir(parents=True, exist_ok=True)
        (KURSE_DIR / f"{f.stem}.json").write_text(json.dumps(_reihe(d, c, s50, s200, k, r)),
                                                 encoding="utf-8")
        out.setdefault(f.stem, {})["kurse_tage"] = len(k)
        # Kursmonitor (12.12.2026): letzter Schluss, Vortag, Volumen gegen 20-Tage-Schnitt – nur Tagesschluss, keine Echtzeit
        if len(c) >= 2:
            v = d["volume"].astype(float) if "volume" in d else None
            out[f.stem]["tag"] = {"datum": str(d["date"].iloc[-1]), "schluss": r(c.iloc[-1]), "vortag": r(c.iloc[-2]),
                                  "volumen": r(v.iloc[-1]) if v is not None else None,
                                  "vol20": r(v.tail(20).mean()) if v is not None else None}
    # Scout-Werte außerhalb des Universums (12.12.2026): Kursreihe der 20 besten handelbaren Kandidaten für die Wertpapier-Seite
    kp, sk = ROOT / "data" / "desk" / "scout" / "kandidaten.csv", ROOT / "data" / "desk" / "scout" / "kurse"
    if kp.exists():
        kd = pd.read_csv(kp)
        if "handelbar" in kd:
            kd = kd[kd["handelbar"].astype(str).str.lower().eq("true")].head(20)
            for t in kd["ticker"]:
                f = sk / f"{t}.csv"
                if t in out or not f.exists():
                    continue
                d = E.load_prices(f)
                if d is None or len(d) < 2:
                    continue
                c = d["close"].astype(float)
                s50, s200 = c.rolling(50).mean(), c.rolling(200).mean()
                k = d.tail(260).index
                r = lambda v: None if pd.isna(v) else round(float(v), 4)
                (KURSE_DIR / f"{t}.json").write_text(json.dumps(_reihe(d, c, s50, s200, k, r)),
                                                    encoding="utf-8")
                out.setdefault(t, {})["kurse_tage"] = len(k)
                out[t]["scout"] = True
    p = ROOT / "data" / "desk" / "insider" / "form4.csv"
    if p.exists():
        x = pd.read_csv(p)
        x = x[x["code"].isin(["P", "S"]) & (pd.to_datetime(x["trade_date"], errors="coerce") >= pd.Timestamp.now() - pd.Timedelta(days=365))]
        # Teilgeschäfte einer Meldung zusammenfassen (eine Zeile je Meldung, Insider und Richtung)
        x = (x.groupby(["ticker", "url", "code", "insider"], as_index=False)
             .agg(trade_date=("trade_date", "max"), role=("role", "first"), shares=("shares", "sum"),
                  value_usd=("value_usd", "sum"), plan=("plan_10b5_1", "max")))
        x["price"] = (x["value_usd"] / x["shares"]).where(x["shares"] > 0).round(2)
        for t, g in x.sort_values("trade_date", ascending=False).groupby("ticker"):
            out.setdefault(t, {})["insider"] = _records(g[["trade_date", "code", "insider", "role", "shares", "price",
                                                           "value_usd", "plan", "url"]].head(12))
    p = ROOT / "data" / "desk" / "earnings_8k.csv"
    if p.exists():
        x = pd.read_csv(p).sort_values("accepted_utc", ascending=False)
        for t, g in x.groupby("ticker"):
            out.setdefault(t, {})["meldungen"] = _records(g[["accepted_utc", "url"]].head(4))
    # Zusatzquellen je Wert (07.12.2026): gelesene Pressemitteilung, Leerverkaufsvolumen, 13F, Transkript-Stimmung
    for t, v in FI.summary().items():
        out.setdefault(t, {})["short"] = v
    try:                                             # 13.12.2026: SEC Fails-to-Deliver (nur Hinweis, keine Regel)
        for t, v in __import__("tools.desk_ftd", fromlist=["uebersicht"]).uebersicht().items():
            if t in out:
                out[t]["ftd"] = v
    except Exception:
        pass
    for t, v in F13.summary().items():
        out.setdefault(t, {})["inst"] = v
    for r in K8.latest(n=100000):
        out.setdefault(r["ticker"], {}).setdefault("pm", [])
        if len(out[r["ticker"]]["pm"]) < 2:
            x = {k: r.get(k) for k in ("accepted_utc", "ex99_url", "umsatz_yoy", "eps", "eps_vorjahr", "prognose")}
            x["kernsaetze"] = str(r.get("kernsaetze") or "").split(" | ")[0][:240]   # App zeigt nur den ersten Satz
            out[r["ticker"]]["pm"].append(x)
    for r in AVT.overview().get("transkripte", []):
        out.setdefault(r["ticker"], {})["transkript"] = r
    return out


def _quellen_stand(pdir: Path) -> list[dict]:
    """Datenstand je Quelle (für die Kopfzeile): jüngstes Datum und Herkunft."""
    rows = []
    spy = E.load_prices(pdir / "SPY.csv")
    if spy is not None:
        rows.append({"quelle": "Kurse", "stand": str(spy["date"].iloc[-1]), "herkunft": "Yahoo Finance / Alpha Vantage"})
    m = ROOT / "data" / "desk" / "macro" / "VIXCLS.csv"
    if m.exists():
        v = pd.read_csv(m).dropna()
        rows.append({"quelle": "Makro", "stand": str(v.iloc[-1, 0])[:10], "herkunft": "FRED"})
    p = ROOT / "data" / "desk" / "insider" / "form4.csv"
    if p.exists():
        rows.append({"quelle": "Insider", "stand": str(pd.read_csv(p, usecols=["filed"])["filed"].max()), "herkunft": "SEC Form 4"})
    p = ROOT / "data" / "desk" / "fundamentals.csv"
    if p.exists():
        rows.append({"quelle": "Quartalszahlen", "stand": str(pd.read_csv(p, usecols=["abruf"])["abruf"].max()), "herkunft": "SEC XBRL"})
    return rows


def _buys(days: int = 90) -> pd.DataFrame:
    p = ROOT / "data" / "desk" / "insider" / "form4.csv"
    if not p.exists():
        return pd.DataFrame()
    d = pd.read_csv(p)
    d = d[(d["code"] == "P") & (d["ad"] == "A") & (pd.to_datetime(d["filed"]) >= pd.Timestamp.now() - pd.Timedelta(days=days))]
    return d.sort_values("filed", ascending=False)[["ticker", "filed", "trade_date", "insider", "role", "shares", "price",
                                                     "value_usd", "url"]].head(60)


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    data = build()
    OUT.write_text(json.dumps(BT.clean(data), ensure_ascii=False, default=str, allow_nan=False), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size/1024:.0f} KB · Ampel {data['ampel']!r} · BTC {data['btc']} · "
          f"{len(data['signals'])} Ideen · {len(data['journals'])} Journale · {len(data['coverage'])} Akten")


if __name__ == "__main__":
    main()
