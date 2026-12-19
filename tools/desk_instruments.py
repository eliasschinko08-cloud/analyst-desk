"""Instrumenten-Stamm und Abdeckung des Desks (Nutzerauftrag 07.12.2026).

- Handelbare Instrumente = desk/universe.csv (Aktien, ETFs, Krypto-ETPs). Anlageklasse, Region, Branche, Währung,
  Liquidität (Median-Umsatz 60 Tage aus den Kursdateien) und Datenabdeckung werden abgeleitet.
- Handelbarkeit bei Scalable: es gibt keine offizielle, herunterladbare Gesamtliste. Die offizielle CLI bietet nur Suche
  und Kurs je ISIN (`sc broker search`, `sc broker quote`). Darum wird sie je Wert vom Nutzer in
  desk/scalable_handelbarkeit.csv bestätigt; sonst steht „unbestätigt“ da. Nie eine volle Abdeckung behaupten.
- Indizes sind Indikatoren, keine handelbaren Produkte: eigene Liste INDIZES, Kurse aus Yahoo nach data/desk/indizes/.

    python -m tools.desk_instruments --fetch-indizes     # Indexkurse laden (2 Jahre, nur neue Tage)
    python -m tools.desk_instruments                     # Abdeckungsbericht nach stdout
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
UNI = ROOT / "desk" / "universe.csv"
PRICES = ROOT / "data" / "desk" / "prices"
IDX_DIR = ROOT / "data" / "desk" / "indizes"
HANDEL = ROOT / "desk" / "scalable_handelbarkeit.csv"
SCALABLE_ANGENOMMEN = {"US", "XETRA", "EU", "ETF", "US-ETF"}   # 19.12.2026, siehe build()

# Indikatoren (nicht handelbar). Symbol = Yahoo-Symbol.
INDIZES = [
    {"symbol": "^GSPC", "name": "S&P 500", "region": "USA"},
    {"symbol": "^NDX", "name": "Nasdaq-100", "region": "USA"},
    {"symbol": "^RUT", "name": "Russell 2000", "region": "USA"},
    {"symbol": "^VIX", "name": "CBOE Volatilitätsindex", "region": "USA"},
    {"symbol": "^GDAXI", "name": "DAX 40", "region": "Deutschland"},
    {"symbol": "^MDAXI", "name": "MDAX", "region": "Deutschland"},
    {"symbol": "^STOXX50E", "name": "Euro Stoxx 50", "region": "Eurozone"},
    {"symbol": "^N225", "name": "Nikkei 225", "region": "Japan"},
]

SUFFIX_REGION = {".DE": "Deutschland", ".PA": "Frankreich", ".AS": "Niederlande", ".MI": "Italien", ".MC": "Spanien",
                 ".BR": "Belgien", ".HE": "Finnland",
                 # 18.12.2026: Europa ohne Euro stand fälschlich als „USA“
                 ".L": "Großbritannien", ".SW": "Schweiz", ".ST": "Schweden", ".OL": "Norwegen", ".CO": "Dänemark"}
SUFFIX_CCY = {".DE": "EUR", ".PA": "EUR", ".AS": "EUR", ".MI": "EUR", ".MC": "EUR", ".BR": "EUR", ".HE": "EUR",
              ".L": "GBp", ".SW": "CHF", ".ST": "SEK", ".OL": "NOK", ".CO": "DKK"}


def waehrung(ticker: str, markt: str, uni_w: str = "") -> str:
    """Handelswährung: Spalte `waehrung` im Universum geht vor, sonst Endung (18.12.2026: vorher alles außer Euro = USD)."""
    if uni_w:
        return uni_w
    if "." in ticker:
        return SUFFIX_CCY.get("." + ticker.split(".")[-1], "USD")
    return "EUR" if markt == "KRYPTO-ETP" else "USD"


def umsatz_vergleichbar(to: float | None, w: str, fx=None) -> float | None:
    """Umsatz für die Liquiditätsstufe: USD/EUR wie bisher, andere Währungen (Pence, CHF, Kronen) in EUR nach dem letzten
    FRED-Kurs (desk_order.fx_je_eur). Ohne Kurs → None (Stufe „unbekannt“ statt falscher Stufe)."""
    if to is None or w in ("USD", "EUR"):
        return to
    try:
        s = (fx or __import__("tools.desk_order", fromlist=["fx_je_eur"]).fx_je_eur)(w)
        return to / float(s.iloc[-1]) if len(s) else None
    except Exception:
        return None


def region(ticker: str, markt: str) -> str:
    for s, r in SUFFIX_REGION.items():
        if ticker.endswith(s):
            return r
    if markt == "KRYPTO-ETP":
        return "global (Krypto)"
    return "USA"


def asset_class(sector: str, markt: str) -> str:
    if markt == "KRYPTO-ETP" or sector == "Krypto":
        return "ETP (Krypto)"
    if sector == "ETF":
        return "ETF"
    return "Aktie"


def liquidity(turnover: float | None) -> str:
    if turnover is None or turnover != turnover:
        return "unbekannt"
    return "hoch" if turnover >= 5e8 else "mittel" if turnover >= 5e7 else "niedrig"


def horizon(liq: str, ac: str) -> str:
    """Welche Haltedauer zum Instrument passt (Desk-Sicht, keine Empfehlung)."""
    if ac.startswith("ETP"):
        return "nur Beobachtung (Kosten unbelegt)"
    if liq in ("hoch", "mittel"):
        return "Swing (1–4 Wochen) und länger"
    return "eher länger (Spread frisst kurze Trades)"


def build(uni_path: Path = UNI, prices: Path = PRICES, handel: Path = HANDEL) -> pd.DataFrame:
    u = pd.read_csv(uni_path, dtype=str).fillna("")
    h = pd.read_csv(handel, dtype=str).fillna("").set_index("ticker") if handel.exists() else pd.DataFrame()
    rows = []
    for r in u.to_dict("records"):
        t = r["ticker"]
        p = prices / f"{t}.csv"
        to, last, days = None, "", 0
        if p.exists():
            px = pd.read_csv(p)
            days, last = len(px), str(px["date"].iloc[-1])
            if "volume" in px and len(px):
                to = float((px["close"] * px["volume"]).tail(60).median())
        ac = asset_class(r["sector"], r["markt"])
        w = waehrung(t, r["markt"], r.get("waehrung", ""))
        liq = liquidity(umsatz_vergleichbar(to, w))
        hr = h.loc[t] if len(h) and t in h.index else None
        isin = (hr["isin"] if hr is not None and hr["isin"] else r.get("isin", ""))
        rows.append({
            "ticker": t, "name": r["name"], "klasse": ac, "region": region(t, r["markt"]), "markt": r["markt"],
            "branche": r["sector"], "industrie": r["industry"],
            "waehrung": w,
            "isin": isin, "umsatz60": None if to is None else round(to), "liquiditaet": liq,
            "horizont": horizon(liq, ac), "kurstage": days, "letzter_kurs": last,
            # 19.12.2026 (Nutzer: „Annahme US/DE ok“, entspricht Nachtrag 13.12. (4)): ohne Eintrag gelten US/XETRA/EU/ETF als
            # „angenommen“ – Pflicht zur Bestätigung nur im Markt EUROPA (UK/CH/Skandinavien); Krypto-ETP bleibt „unbestätigt“.
            "scalable": (hr["status"] if hr is not None and hr["status"]
                         else "angenommen" if r["markt"] in SCALABLE_ANGENOMMEN else "unbestätigt"),
            "scalable_geprueft": (hr["geprueft_am"] if hr is not None else ""),
            "status": r["status"],
        })
    return pd.DataFrame(rows)


def coverage(df: pd.DataFrame) -> dict:
    """Abdeckung und Lücken – ehrlich, ohne Gesamtzahl der Scalable-Instrumente zu behaupten."""
    n = len(df)
    gaps = {
        "ohne_kurse": df[df["kurstage"] == 0]["ticker"].tolist(),
        "ohne_isin": int((df["isin"] == "").sum()),
        "scalable_unbestaetigt": int((df["scalable"] == "unbestätigt").sum()),
        "scalable_angenommen": int((df["scalable"] == "angenommen").sum()),
        "liquiditaet_niedrig": df[df["liquiditaet"] == "niedrig"]["ticker"].tolist(),
    }
    return {
        "instrumente": n,
        "je_klasse": df["klasse"].value_counts().to_dict(),
        "je_region": df["region"].value_counts().to_dict(),
        "je_branche": df["branche"].value_counts().to_dict(),
        "luecken": gaps,
        "hinweis": ("Der Desk beobachtet eine Auswahl, nicht den gesamten bei Scalable handelbaren Bestand. Eine offizielle "
                    "Gesamtliste gibt es nicht; Handelbarkeit wird je ISIN vom Nutzer bestätigt (Scalable-App oder "
                    "`sc broker search`/`sc broker quote`)."),
        "nicht_abgedeckt": ["Anleihen", "Fonds (aktiv)", "Derivate/Zertifikate", "Small Caps außerhalb der Auswahl",
                            "Asien/Schwellenländer-Einzelwerte", "Fundamentaldaten Nicht-US (keine SEC-Meldungen)"],
    }


def fetch_indices(rng: str = "2y", base: Path = IDX_DIR, pause: float = 0.4) -> dict:
    import requests
    from urllib.parse import quote
    from tools import desk_sources as SRC
    base.mkdir(parents=True, exist_ok=True)
    stat = {}
    for ix in INDIZES:
        s = ix["symbol"]
        try:
            r = requests.get(SRC.YAHOO.format(sym=quote(s), rng=rng), headers=SRC.UA, timeout=30)
            if r.status_code != 200:
                stat[s] = f"HTTP {r.status_code}"
                continue
            new = SRC.parse_yahoo(r.json())
            p = base / f"{s.lstrip('^')}.csv"
            if p.exists():
                old = pd.read_csv(p)
                new = pd.concat([old, new[~new["date"].isin(old["date"].astype(str))]])
            new.sort_values("date").to_csv(p, index=False)
            stat[s] = len(new)
        except Exception as e:
            stat[s] = f"fehler {str(e)[:40]}"
        time.sleep(pause)
    return stat


def index_overview(base: Path = IDX_DIR) -> list[dict]:
    out = []
    for ix in INDIZES:
        p = base / f"{ix['symbol'].lstrip('^')}.csv"
        if not p.exists():
            out.append({**ix, "stand": None})
            continue
        d = pd.read_csv(p)
        c = d["close"]
        last = float(c.iloc[-1])

        def ch(n):
            return round(last / float(c.iloc[-1 - n]) - 1, 4) if len(c) > n else None
        sma200 = float(c.tail(200).mean()) if len(c) >= 200 else None
        out.append({**ix, "stand": str(d["date"].iloc[-1]), "schluss": round(last, 2), "t1": ch(1), "t5": ch(5),
                    "t21": ch(21), "t252": ch(252), "ueber_sma200": None if sma200 is None else last > sma200,
                    "hoch52_abstand": round(last / float(c.tail(252).max()) - 1, 4),
                    "verlauf": [round(float(x), 2) for x in c.tail(130)],
                    "quelle": "Yahoo Finance (Index, nicht handelbar)"})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch-indizes", action="store_true")
    a = ap.parse_args(argv)
    if a.fetch_indizes:
        print("Indizes:", fetch_indices())
        return
    df = build()
    cv = coverage(df)
    print(f"{cv['instrumente']} Instrumente · Klassen {cv['je_klasse']} · Regionen {cv['je_region']}")
    print("Lücken:", {k: (v if isinstance(v, int) else len(v)) for k, v in cv["luecken"].items()})


if __name__ == "__main__":
    main()
