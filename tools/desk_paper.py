"""Papierdepot mit Tagesidee – simulierte Käufe ohne Geld (KONZEPT-Nachtrag 07.12.2026).

    python -m tools.desk_paper propose      # Tagesidee anhängen (höchstens eine je Berliner Tag, Mo–Fr)
    python -m tools.desk_paper              # Depot aus Kursen nachrechnen und anzeigen

desk/papier.csv ist das Orderbuch (nur anhängen, Git-Zeitstempel belegt: Idee vor dem Einstiegskurs). Alles andere –
Ausführung, Stückzahl, Bargeld, Ausstieg – wird bei jedem Lauf deterministisch aus den Kursen nachgerechnet. Es gibt also keinen
veränderlichen Zustand, den man nachträglich schönrechnen könnte.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd

from tools import desk_eval as E
from tools import desk_order as O

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "desk" / "papier.csv"
SIGNALS = ROOT / "desk" / "signals.csv"
UNI = ROOT / "desk" / "universe.csv"
PRICES = ROOT / "data" / "desk" / "prices"
COLS = ["id", "published_utc", "ticker", "name", "direction", "stop_pct", "target_pct", "max_days", "quelle", "score",
        "p_basis", "breakeven", "begruendung", "risiken"]
START_EUR = 10_000.0
MAX_OPEN, MAX_SECTOR = 10, 3
MIN_SCORE, MIN_DAYS = 0.6, 20   # MIN_DAYS: KONZEPT-Nachtrag 19.12.2026 (1), Börsengänge ab 20 Handelstagen (vorher 60)
SCALABLE_PFLICHT_AB = "2026-12-14"   # Nutzer 13.12.2026, gilt vorwärts


# ------------------------------------------------------------------ Tagesidee
def _day(now: pd.Timestamp) -> str:
    return now.tz_convert("Europe/Berlin").strftime("%Y%m%d")


def _risks(x: pd.Series, ampel: str | None) -> str:
    r = []
    if x.get("vorschlag_p_basis") is not None and x.get("vorschlag_breakeven_p") is not None \
            and x["vorschlag_p_basis"] < x["vorschlag_breakeven_p"]:
        r.append(f"Basisrate {x['vorschlag_p_basis']:.0%} unter Break-even {x['vorschlag_breakeven_p']:.0%} – rechnerisch "
                 "negativer Erwartungswert ohne zusätzlichen Vorteil")
    if ampel and ampel != "grün":
        r.append(f"Quant-Ampel {ampel}")
    if x.get("rsi14") is not None and x["rsi14"] > 70:
        r.append(f"RSI14 {x['rsi14']:.0f} – kurzfristig überkauft")
    if x.get("atr_pct") and x.get("vorschlag_stop_pct") and x["vorschlag_stop_pct"] < 1.5 * x["atr_pct"]:
        r.append("Stop kleiner als 1,5 × ATR")
    r.append("nur Kurs-/Radar-Signal, keine Analysten-Prüfung (Red Team) wie bei Desk-Ideen")
    return "; ".join(r)


def open_tickers(book: pd.DataFrame, now: pd.Timestamp) -> set:
    """Ticker, die im Papierdepot noch offen sein können (vorsichtig: Haltedauer × 1,45 Kalendertage)."""
    if not len(book):
        return set()
    t = pd.to_datetime(book["published_utc"], utc=True)
    return set(book.loc[t + pd.to_timedelta(book["max_days"].astype(float) * 1.45, unit="D") > now, "ticker"])


def pick(radar: pd.DataFrame, book: pd.DataFrame, uni: pd.DataFrame, now: pd.Timestamp) -> tuple[pd.Series | None, str]:
    """Feste Auswahlregel (KONZEPT 07.12.2026): höchste Radar-Punkte unter den freien Kandidaten."""
    if radar is None or not len(radar):
        return None, "Radar leer (keine Kurse?)"
    alive = open_tickers(book, now)
    if len(alive) >= MAX_OPEN:
        return None, f"bereits {len(alive)} offene Papier-Positionen (max. {MAX_OPEN})"
    sec = uni.set_index("ticker")["sector"].to_dict()
    per_sec = pd.Series([sec.get(t) for t in alive]).value_counts().to_dict() if alive else {}
    r = radar[(radar["sperre"].fillna("") == "") & (radar["score"] >= MIN_SCORE) & (radar["tage"] >= MIN_DAYS)
              & radar["vorschlag_stop_pct"].notna() & ~radar["ticker"].isin(alive)]
    r = r[[per_sec.get(sec.get(t), 0) < MAX_SECTOR for t in r["ticker"]]] if len(r) else r
    if len(r) and str(now.tz_convert("Europe/Berlin").date() if now.tzinfo else now.date()) >= SCALABLE_PFLICHT_AB:
        # Nutzer 13.12.2026: „es muss auf Scalable handelbar sein“ – „nicht handelbar“ nie, Europa außerhalb Euro nur bestätigt
        from tools.desk_check import _scalable
        st, mk = _scalable(), uni.set_index("ticker")["markt"].to_dict()
        r = r[[st.get(t, "") != "nicht handelbar" and (mk.get(t) != "EUROPA" or st.get(t) == "bestätigt") for t in r["ticker"]]]
    if not len(r):
        return None, "kein freier Radar-Kandidat (alle gesperrt, zu schwach oder schon offen)"
    return r.sort_values("score", ascending=False).iloc[0], ""


def propose(now=None, book_path: Path = BOOK, radar: pd.DataFrame | None = None, signals: Path = SIGNALS,
            ampel: str | None = None) -> dict:
    """Hängt die Tagesidee an (höchstens eine je Berliner Tag, nur Mo–Fr). Rückgabe: was passiert ist."""
    now = pd.Timestamp(now) if now is not None else pd.Timestamp.now(tz="UTC")
    now = now.tz_localize("UTC") if now.tzinfo is None else now.tz_convert("UTC")
    if now.tz_convert("Europe/Berlin").weekday() >= 5:
        return {"status": "Wochenende – keine Tagesidee"}
    day = _day(now)
    book = pd.read_csv(book_path) if book_path.exists() and book_path.stat().st_size else pd.DataFrame(columns=COLS)
    if book["id"].astype(str).str.startswith(f"P-{day}-").any():
        return {"status": "heute schon vorhanden", "id": book.loc[book["id"].str.startswith(f"P-{day}-"), "id"].iloc[0]}
    uni = pd.read_csv(UNI)
    row = None
    # 1) Desk-Idee des Tages übernehmen
    if signals.exists():
        s = pd.read_csv(signals)
        if len(s):
            sd = pd.to_datetime(s["published_utc"], utc=True).dt.tz_convert("Europe/Berlin").dt.strftime("%Y%m%d")
            s = s[(sd == day) & ~s["ticker"].isin(open_tickers(book, now))]
            if len(s):
                x = s.iloc[0]
                row = {"ticker": x["ticker"], "name": x["name"], "stop_pct": float(x["stop_pct"]),
                       "target_pct": float(x["target_pct"]), "max_days": int(x["max_days"]), "quelle": f"Desk-Idee {x['id']}",
                       "score": None, "p_basis": None, "breakeven": None, "begruendung": str(x["thesis"]),
                       "risiken": "siehe Journal (Red Team, Risiko-Freigabe)"}
    # 2) sonst feste Radar-Regel
    reason = ""
    if row is None:
        if radar is None:
            from tools import desk_quant as Q
            radar = Q.radar(PRICES)
            if ampel is None:
                try:
                    ampel = Q.macro_regime(spy=E.load_prices(PRICES / "SPY.csv")).get("ampel")
                except Exception:
                    ampel = None
        x, reason = pick(radar, book, uni, now)
        if x is not None:
            row = {"ticker": x["ticker"], "name": x["name"], "stop_pct": round(float(x["vorschlag_stop_pct"]), 3),
                   "target_pct": round(float(x["vorschlag_target_pct"]), 3), "max_days": int(x.get("vorschlag_max_days") or 20),
                   "quelle": "Radar (feste Regel)", "score": round(float(x["score"]), 3),
                   "p_basis": round(float(x["vorschlag_p_basis"]), 3), "breakeven": round(float(x["vorschlag_breakeven_p"]), 3),
                   "begruendung": str(x["begruendung"]), "risiken": _risks(x, ampel)}
    if row is None:
        return {"status": "keine Tagesidee", "grund": reason}
    row = {"id": f"P-{day}-1", "published_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "direction": "long", **row}
    new = pd.DataFrame([row])[COLS]
    if book_path.exists() and book_path.stat().st_size:
        with book_path.open("a", encoding="utf-8", newline="") as f:
            new.to_csv(f, header=False, index=False)
    else:
        new.to_csv(book_path, index=False)
    return {"status": "angelegt", **row}


# ------------------------------------------------------------------ Simulation
def _fx_series(path: Path = O.FX) -> pd.Series:
    if not path.exists():
        return pd.Series(dtype=float)
    d = pd.read_csv(path)
    d.iloc[:, 1] = pd.to_numeric(d.iloc[:, 1], errors="coerce")
    d = d.dropna()
    return pd.Series(d.iloc[:, 1].to_numpy(float), index=pd.to_datetime(d.iloc[:, 0]).dt.date).sort_index()


def _fx_at(fx: pd.Series, d) -> float | None:
    if not len(fx):
        return None
    i = fx.index.searchsorted(d, side="right") - 1
    return float(fx.iloc[i]) if i >= 0 else float(fx.iloc[0])


KRYPTO_SEITE = 0.01   # Krypto-ETP: 1 % je Seite = 2 % je Runde wie desk_eval (KONZEPT 05.12. 10:57, konservativ; Nachtrag 12.12.)


def _costs(cfg: dict, value: float, turnover: float | None, markt: str = "") -> float:
    """Gebühr + halber Spread einer Seite in EUR (wie Ordervorschau); Krypto-ETP pauschal konservativ."""
    fee = float(cfg["gebuehr_je_order_eur"].get(cfg["handelsplatz_standard"], 0.99))
    if markt == "KRYPTO-ETP":
        return fee + value * KRYPTO_SEITE
    return fee + value * cfg["spread_je_seite"][O.liquidity_tier(turnover)]


def simulate_book(book_path: Path = BOOK, prices: Path = PRICES, cfg: dict | None = None, start: float = START_EUR,
                  fx: pd.Series | None = None) -> dict:
    """Spielt das Orderbuch chronologisch durch: Ausstiege vor Einstiegen am selben Tag, Kauf nur aus Bargeld, max. 10 offen."""
    cfg = cfg or O.load_cfg()
    fx = _fx_series() if fx is None else fx
    fxw = {"USD": fx}                                              # 13.12.2026: je Währung (GBp, CHF, SEK, DKK, NOK)
    uni_df = pd.read_csv(UNI)
    if not book_path.exists() or not book_path.stat().st_size:
        return {"start": start, "positionen": [], "verlauf": [], "kennzahlen": {"trades": 0}}
    book = pd.read_csv(book_path)
    mk = pd.read_csv(UNI).set_index("ticker")["markt"].to_dict()
    pxs, plan = {}, []
    for r in book.to_dict("records"):
        t = r["ticker"]
        markt = mk.get(t, "US")
        markt = markt if markt in E.MARKETS else "US"
        px = pxs.get(t)
        if px is None:
            px = pxs[t] = E.load_prices(prices / f"{t}.csv")
        w = "EUR" if markt == "KRYPTO-ETP" else O.waehrung_von(t, uni_df)
        if w not in fxw and w != "EUR":
            fxw[w] = O.fx_je_eur(w)
        p = {**r, "markt": markt, "status": "wartet auf Einstieg", "waehrung": w}
        if px is None or not len(px):
            p["status"] = "keine Kurse"
            plan.append(p)
            continue
        d0 = E.entry_day(r["published_utc"], markt)
        i = int(np.searchsorted(px["date"].to_numpy(), d0))
        if i >= len(px):
            plan.append(p)
            continue
        sim = E.simulate(px, i, float(r["stop_pct"]), float(r["target_pct"]), int(r["max_days"]))
        to = float((px["close"] * px["volume"]).iloc[max(0, i - 60):i].median()) if "volume" in px and i > 0 else None
        if to and w not in ("EUR", "USD"):                         # 13.12.2026: Umsatz in EUR (Pence/Kronen), USD bleibt wie bisher
            f0 = _fx_at(fxw[w], px["date"][i])
            to = to / f0 if f0 else None
        p.update(i=i, entry_date=px["date"][i], entry_px=float(px["open"][i]), turnover=to)
        if sim is None:
            p.update(exit_date=None, exit_px=None, grund=None)
        else:
            j, why, gross = sim
            p.update(exit_date=px["date"][j], exit_px=float(p["entry_px"] * (1 + gross)), grund=why)
        plan.append(p)
    # Ereignisse
    cash, equity_hist, open_pos = start, [], {}
    ev = []
    for k, p in enumerate(plan):
        if "entry_date" in p:
            ev.append((p["entry_date"], 1, k))
            if p.get("exit_date") is not None:
                ev.append((p["exit_date"], 0, k))
    ev.sort(key=lambda e: (e[0], e[1], e[2]))
    def fxd(p, d):
        """Wechselkurs am Tag d (seit 07.12.2026 abends: Bewertung und Verkauf zum Tageskurs, nicht mehr zum Einstiegskurs)."""
        if p["waehrung"] == "EUR":
            return 1.0
        return _fx_at(fxw.get(p["waehrung"], fx), d) or p["fx"]

    def equity_on(d):
        v = cash
        for k in open_pos:
            p = plan[k]
            px = pxs[p["ticker"]]
            m = px[px["date"] <= d]
            c = float(m["close"].iloc[-1]) if len(m) else p["entry_px"]
            v += p["stueck"] * c / fxd(p, d)
        return v
    for d, kind, k in ev:
        p = plan[k]
        if kind == 1:
            eq = equity_on(d)
            f = 1.0 if p["waehrung"] == "EUR" else _fx_at(fxw.get(p["waehrung"], fx), d)
            if not f:
                p["status"] = "abgelehnt: kein Wechselkurs"
                continue
            if len(open_pos) >= MAX_OPEN:
                p["status"] = f"abgelehnt: {MAX_OPEN} Positionen offen"
                continue
            pos = min(eq * cfg["risiko_je_idee"] / float(p["stop_pct"]), eq * cfg["max_position"])
            px_eur = p["entry_px"] / f
            n = int(min(pos, cash - 5) // px_eur) if cash > 5 else 0
            if n < 1:
                p["status"] = "abgelehnt: zu wenig Bargeld"
                continue
            val = n * px_eur
            c_in = _costs(cfg, val, p["turnover"], p["markt"])
            cash -= val + c_in
            p.update(stueck=n, fx=f, wert_ein=round(val, 2), kosten=c_in, status="offen")
            open_pos[k] = True
        elif k in open_pos:
            p["fx_aus"] = fxd(p, d)
            val = p["stueck"] * p["exit_px"] / p["fx_aus"]
            c_out = _costs(cfg, val, p["turnover"], p["markt"])
            cash += val - c_out
            p["kosten"] += c_out
            p.update(status="geschlossen", wert_aus=round(val, 2),
                     pnl_eur=round(val - p["wert_ein"] - p["kosten"], 2),
                     netto=(val - p["wert_ein"] - p["kosten"]) / p["wert_ein"],
                     # Anteil des Wechselkurses am Ergebnis (EUR-Sicht): Wert zum Einstiegskurs vs. zum Ausstiegskurs
                     fx_effekt_eur=round(val - p["stueck"] * p["exit_px"] / p["fx"], 2))
            del open_pos[k]
    # Verlauf (täglich ab erstem Einstieg) und offene Bewertung
    entries = [p["entry_date"] for p in plan if p.get("stueck")]
    spy = E.load_prices(prices / "SPY.csv")
    verlauf = []
    if entries and spy is not None:
        d0 = min(entries)
        days = [d for d in spy["date"] if d >= d0]
        # erneutes Durchspielen nur für die Kurve: Bargeld je Tag aus Ereignissen
        cash_t, held = start, set()
        evs = sorted([(p["entry_date"], 1, k) for k, p in enumerate(plan) if p.get("stueck")]
                     + [(p["exit_date"], 0, k) for k, p in enumerate(plan) if p.get("status") == "geschlossen"],
                     key=lambda e: (e[0], e[1]))
        ei = 0
        s0 = float(spy.loc[spy["date"] == days[0], "open"].iloc[0]) if days else None
        for d in days:
            while ei < len(evs) and evs[ei][0] <= d:
                _, kind, k = evs[ei]
                p = plan[k]
                if kind == 1:
                    cash_t -= p["wert_ein"] + _costs(cfg, p["wert_ein"], p["turnover"], p["markt"]); held.add(k)
                else:
                    cash_t += p["wert_aus"] - (p["kosten"] - _costs(cfg, p["wert_ein"], p["turnover"], p["markt"])); held.discard(k)
                ei += 1
            v = cash_t
            for k in held:
                p = plan[k]
                m = pxs[p["ticker"]]
                m = m[m["date"] <= d]
                v += p["stueck"] * float(m["close"].iloc[-1]) / fxd(p, d) if len(m) else p["wert_ein"]
            sc = float(spy.loc[spy["date"] == d, "close"].iloc[0])
            verlauf.append({"datum": str(d), "depot": round(v, 2), "spy": round(start * sc / s0, 2)})
    for p in plan:
        if p.get("status") == "offen":
            px = pxs[p["ticker"]]
            c = float(px["close"].iloc[-1])
            fn = fxd(p, px["date"].iloc[-1])
            p.update(letzter=c, letzter_tag=str(px["date"].iloc[-1]), fx_jetzt=fn,
                     unreal_eur=round(p["stueck"] * c / fn - p["wert_ein"] - p["kosten"], 2),
                     unreal=(p["stueck"] * c / fn - p["wert_ein"] - p["kosten"]) / p["wert_ein"],
                     fx_effekt_eur=round(p["stueck"] * c / fn - p["stueck"] * c / p["fx"], 2),
                     tage=int(len(px) - p["i"]))
    closed = [p for p in plan if p.get("status") == "geschlossen"]
    x = np.array([p["netto"] for p in closed], float)
    wert = verlauf[-1]["depot"] if verlauf else start
    eq = np.array([v["depot"] for v in verlauf], float)
    kz = {"trades": len(closed), "offen": sum(p.get("status") == "offen" for p in plan),
          "wartet": sum(p.get("status") == "wartet auf Einstieg" for p in plan),
          "abgelehnt": sum(str(p.get("status", "")).startswith("abgelehnt") for p in plan),
          "depotwert": round(wert, 2), "rendite": wert / start - 1,
          "spy_rendite": verlauf[-1]["spy"] / start - 1 if verlauf else None,
          "bargeld": round(cash, 2) if not verlauf else None,
          "treffer": float((x > 0).mean()) if len(x) else None, "avg": float(x.mean()) if len(x) else None,
          "pf": E.pf(x) if len(x) else None,
          "max_dd": float(((np.maximum.accumulate(eq) - eq) / np.maximum.accumulate(eq)).max()) if len(eq) else 0.0,
          "bis_urteil": max(0, 40 - len(closed)),
          # nach Herkunft der Tagesidee (Desk-Idee übernommen vs. Radar nach fester Regel), seit 07.12.2026
          "nach_quelle": {q: {"trades": len(g), "treffer": float(np.mean([p["netto"] > 0 for p in g])),
                              "avg": float(np.mean([p["netto"] for p in g]))}
                          for q, g in ((q, [p for p in closed if str(p.get("quelle", "")).startswith(q)])
                                       for q in ("Desk-Idee", "Radar")) if g},
          "fx_effekt_eur": round(sum(p.get("fx_effekt_eur") or 0 for p in plan if p.get("status") in ("offen", "geschlossen")), 2)}
    keep = ["id", "published_utc", "ticker", "name", "quelle", "score", "p_basis", "breakeven", "begruendung", "risiken",
            "stop_pct", "target_pct", "max_days", "markt", "waehrung", "status", "entry_date", "entry_px", "stueck", "fx",
            "wert_ein", "kosten", "exit_date", "exit_px", "grund", "wert_aus", "pnl_eur", "netto", "letzter", "letzter_tag",
            "unreal_eur", "unreal", "tage", "fx_aus", "fx_jetzt", "fx_effekt_eur"]
    pos = [{k: (str(p[k]) if k in ("entry_date", "exit_date") and p.get(k) is not None else p.get(k)) for k in keep}
           for p in plan]
    return {"start": start, "positionen": pos, "verlauf": verlauf, "kennzahlen": kz,
            "regel": "KONZEPT-Nachtrag 07.12.2026 – Papierdepot mit Tagesidee"}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="show", choices=["show", "propose"])
    a = ap.parse_args(argv)
    if a.cmd == "propose":
        print(propose())
        return
    r = simulate_book()
    k = r["kennzahlen"]
    print(f"Papierdepot: {k['depotwert']:.2f} € ({k['rendite']:+.2%}), offen {k['offen']}, wartet {k['wartet']}, "
          f"geschlossen {k['trades']}, abgelehnt {k['abgelehnt']}")
    for p in r["positionen"]:
        print(p["id"], p["ticker"], p["status"], p.get("stueck"), p.get("entry_date"), p.get("pnl_eur") or p.get("unreal_eur"))


if __name__ == "__main__":
    main()
