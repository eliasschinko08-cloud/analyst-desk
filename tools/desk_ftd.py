"""Fails-to-Deliver (SEC, frei) – nicht gelieferte Aktien je Wert (13.12.2026).

Quelle: SEC „Fails-to-Deliver Data“ (www.sec.gov/data-research/sec-markets-data/fails-deliver-data), zweimal im Monat eine
ZIP-Datei mit dem *Saldo* offener Lieferausfälle je Abwicklungstag (CNS-System der NSCC). Ohne Schlüssel, Abruf mit erklärter
Kennung wie bei den übrigen SEC-Daten.

Einordnung (SEC-Hinweis auf der Seite): Ein Lieferausfall ist **kein** Beleg für ungedeckte Leerverkäufe; Gründe sind vielfältig.
Für den Desk nur ein **Hinweis bei Short-Ideen**: hohe, anhaltende Ausfälle können auf schwer leihbare Aktien deuten
(Eindeckungs-/Squeeze-Risiko). Geht in keine Regel ein.

Speicher: data/desk/ftd.csv (datei,datum,ticker,fails,preis) – nur US-Werte des Universums.

    python -m tools.desk_ftd            # neueste Dateien laden, Übersicht drucken
    python -m tools.desk_ftd --offline  # nur Übersicht
"""
from __future__ import annotations

import io
import re
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "desk" / "ftd.csv"
SEITE = "https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data"
BASIS = "https://www.sec.gov"
COLS = ["datei", "datum", "ticker", "fails", "preis"]


def _get(url: str):
    from tools import desk_sources as SRC         # gleiche erklärte SEC-Kennung und Wiederholungen wie die übrigen SEC-Abrufe
    return SRC._get(url, timeout=90)


def links(html: str, n: int = 4) -> list[str]:
    """Die n neuesten ZIP-Dateien (Name cnsfailsJJJJMMa/b.zip), neueste zuerst."""
    found = sorted(set(re.findall(r'href="([^"]*cnsfails(\d{6})([ab])\.zip)"', html)), key=lambda x: (x[1], x[2]), reverse=True)
    return [f[0] for f in found[:n]]


def parse_zip(raw: bytes, tickers: set[str], datei: str) -> pd.DataFrame:
    z = zipfile.ZipFile(io.BytesIO(raw))
    txt = z.read(z.namelist()[0]).decode("latin-1")
    rows = [ln for ln in txt.splitlines() if ln and not ln.startswith("Trailer")]
    d = pd.read_csv(io.StringIO("\n".join(rows)), sep="|", dtype=str, on_bad_lines="skip")
    d.columns = [c.strip().upper() for c in d.columns]
    d = d[d["SYMBOL"].isin(tickers)]
    out = pd.DataFrame({"datei": datei,
                        "datum": pd.to_datetime(d["SETTLEMENT DATE"], format="%Y%m%d", errors="coerce").dt.strftime("%Y-%m-%d"),
                        "ticker": d["SYMBOL"],
                        "fails": pd.to_numeric(d["QUANTITY (FAILS)"], errors="coerce"),
                        "preis": pd.to_numeric(d["PRICE"], errors="coerce")})
    return out.dropna(subset=["datum", "fails"])


def laden(n: int = 4, path: Path = OUT, get=None, tickers: set[str] | None = None) -> dict:
    get = get or _get
    if tickers is None:
        from tools.desk_finra import us_tickers
        tickers = set(us_tickers())
    alt = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=COLS)
    vorhanden = set(alt["datei"].astype(str))
    urls = links(get(SEITE).text, n)
    neu, st = [], {}
    for i, u in enumerate(urls):
        name = u.rsplit("/", 1)[-1]
        if name in vorhanden and i > 0:            # ältere, schon geladene Dateien nicht erneut holen; die neueste immer (kann nachgereicht sein)
            st[name] = "vorhanden"
            continue
        try:
            d = parse_zip(get(BASIS + u if u.startswith("/") else u).content, tickers, name)
            neu.append(d)
            st[name] = len(d)
        except Exception as e:
            st[name] = f"fehler {str(e)[:40]}"
    if neu:
        n_ = pd.concat(neu)
        alt = alt[~alt["datei"].isin(n_["datei"].unique())]
        pd.concat([alt, n_])[COLS].sort_values(["datum", "ticker"]).to_csv(path, index=False)
    return st


PRICES = ROOT / "data" / "desk" / "prices"


def _volumen(t: str, bis: str, base: Path = PRICES) -> float | None:
    """Mittleres Tagesvolumen (20 Handelstage bis `bis`) aus data/desk/prices/<T>.csv."""
    p = base / f"{t}.csv"
    if not p.exists():
        return None
    try:
        d = pd.read_csv(p, usecols=["date", "volume"])
        v = d[d["date"] <= bis]["volume"].tail(20)
        return float(v.mean()) if len(v) >= 10 and v.mean() > 0 else None
    except Exception:
        return None


def uebersicht(path: Path = OUT, tage: int = 20, prices: Path = PRICES) -> dict:
    """Je Ticker über die letzten `tage` Abwicklungstage: Tage mit Ausfällen, höchster Saldo (Stück, Wert in $, in Tagesvolumen),
    letzter Stand. `max_tagesvol` = höchster Saldo / mittleres Tagesvolumen (≥ 0,5 = auffällig hoch, nur Hinweis)."""
    if not path.exists():
        return {}
    d = pd.read_csv(path)
    if not len(d):
        return {}
    alle_tage = sorted(d["datum"].unique())[-tage:]
    d = d[d["datum"].isin(alle_tage)].copy()
    d["wert"] = d["fails"] * d["preis"]
    out = {}
    for t, g in d.groupby("ticker"):
        g = g.sort_values("datum")
        m = g.loc[g["fails"].idxmax()]
        out[t] = {"tage_mit_fails": int(len(g)), "von_tagen": len(alle_tage), "max_stueck": int(m["fails"]),
                  "max_wert_usd": round(float(m["wert"]), 0), "max_datum": str(m["datum"]),
                  "letzter_datum": str(g["datum"].iloc[-1]), "letzter_stueck": int(g["fails"].iloc[-1]),
                  "bis": str(alle_tage[-1])}
        vol = _volumen(t, str(m["datum"]), prices)
        if vol:
            out[t]["max_tagesvol"] = round(float(m["fails"]) / vol, 3)
    return out


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if "--offline" not in argv:
        print(laden())
    u = uebersicht()
    top = sorted(u.items(), key=lambda kv: -(kv[1].get("max_tagesvol") or 0))[:15]
    for t, v in top:
        print(f"{t:6} Tage {v['tage_mit_fails']}/{v['von_tagen']}  max {v['max_stueck']:>10,} St. = {v.get('max_tagesvol')} Tagesvol. ({v['max_datum']})")


if __name__ == "__main__":
    main()
