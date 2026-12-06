"""Kursdaten-Verwaltung des Desks: Alpha-Vantage-Antworten einspielen, Abrufe protokollieren, Abrufplan (06.12.2026).

    python -m tools.desk_data ingest NFLX antwort.csv [--func TIME_SERIES_DAILY]   # AV-CSV/JSON → data/desk/prices/NFLX.csv
    python -m tools.desk_data plan [--budget 4]     # welche Ticker heute zuerst (offene Ideen > Maßstäbe > Watchlist > Termine > Lücken)
    python -m tools.desk_data status                # Bestand: Ticker mit Kursen, Tage, letzter Tag, Abrufe heute

Regeln: Vorhandene Zeilen bleiben (neue Tage werden angehängt; ein Tag, der schon da ist, wird nicht überschrieben).
Jeder Abruf landet in data/desk/abrufe.csv (Datum, Ticker, Funktion, Zeilen) – so ist das Alpha-Vantage-Budget (FIRMA §4)
nachprüfbar (Lehre aus der Budget-Panne 06.12.).
"""
from __future__ import annotations

import argparse
import io
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PRICES = ROOT / "data" / "desk" / "prices"
LOG = ROOT / "data" / "desk" / "abrufe.csv"
COLS = ["date", "open", "high", "low", "close", "volume"]
BENCH = ["SPY", "QQQ", "IWM"]


def parse_av(text: str) -> pd.DataFrame:
    """AV-Antwort (CSV „timestamp,open,…“ oder JSON „Time Series (Daily)“, auch als MCP-Hülle {"result": "…"})."""
    t = text.strip()
    if t.startswith("{"):
        j = json.loads(t)
        if isinstance(j.get("result"), str):
            return parse_av(j["result"])
        ts = next((v for k, v in j.items() if k.startswith("Time Series")), None)
        if ts is None:
            raise ValueError(f"keine Zeitreihe in der Antwort: {list(j)[:3]}")
        d = pd.DataFrame([{"date": k, **{re.sub(r"^\d+\.\s*", "", a): b for a, b in v.items()}} for k, v in ts.items()])
    else:
        d = pd.read_csv(io.StringIO(t.replace("\\r\\n", "\n").replace("\\n", "\n")))
        d = d.rename(columns={"timestamp": "date"})
    d = d[[c for c in COLS if c in d.columns]].copy()
    for c in d.columns[1:]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["date"] = pd.to_datetime(d["date"]).dt.strftime("%Y-%m-%d")
    return d.dropna(subset=["open", "high", "low", "close"]).sort_values("date")


def merge(ticker: str, new: pd.DataFrame, base: Path = PRICES) -> tuple[int, int]:
    """Hängt neue Tage an die Kursdatei an. Gibt (neu, gesamt) zurück. Volumen wird für bekannte Tage nachgetragen."""
    base.mkdir(parents=True, exist_ok=True)
    p = base / f"{ticker}.csv"
    if p.exists():
        old = pd.read_csv(p)
        old["date"] = old["date"].astype(str)
        if "volume" in new and "volume" not in old:
            old["volume"] = pd.NA
        if "volume" in new:   # nur fehlendes Volumen ergänzen, Kurse bleiben unverändert
            vol = new.set_index("date")["volume"]
            miss = old["volume"].isna() & old["date"].isin(vol.index)
            old.loc[miss, "volume"] = old.loc[miss, "date"].map(vol)
        add = new[~new["date"].isin(old["date"])]
        out = pd.concat([old, add], ignore_index=True).sort_values("date")
    else:
        add, out = new, new
    out.to_csv(p, index=False)
    return len(add), len(out)


def log(ticker: str, func: str, rows: int, quelle: str = "Alpha Vantage", path: Path = LOG):
    first = not path.exists()
    with path.open("a", encoding="utf-8") as f:
        if first:
            f.write("zeit_berlin,ticker,funktion,quelle,zeilen\n")
        f.write(f"{pd.Timestamp.now(tz='Europe/Berlin'):%Y-%m-%d %H:%M},{ticker},{func},{quelle},{rows}\n")


def calls_today(path: Path = LOG) -> int:
    if not path.exists():
        return 0
    d = pd.read_csv(path)
    today = pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d")
    return int((d["zeit_berlin"].str[:10].eq(today) & d["quelle"].eq("Alpha Vantage")).sum())


def inventory(base: Path = PRICES) -> pd.DataFrame:
    rows = []
    for p in sorted(base.glob("*.csv")):
        d = pd.read_csv(p, usecols=["date"])
        rows.append({"ticker": p.stem, "tage": len(d), "von": str(d["date"].min()), "bis": str(d["date"].max())})
    return pd.DataFrame(rows, columns=["ticker", "tage", "von", "bis"])


def _watch_tickers(text: str) -> list[str]:
    return re.findall(r"^\| \*\*([A-Z][A-Z0-9.\-]*)\*\* \(", text, flags=re.M)


def _calendar(text: str) -> list[tuple[str, str]]:
    out = []
    for line in text.splitlines():
        m = re.match(r"\|\s*(?:≈\s*)?(?:\w\w\s)?(\d{2})\.(\d{2})\.(\d{4})\s*\|[^|]*\|\s*([A-Z][A-Z0-9.\-]*)\s*\|", line)
        if m:
            out.append((f"{m.group(3)}-{m.group(2)}-{m.group(1)}", m.group(4)))
    return out


def plan(budget: int = 4, root: Path = ROOT) -> list[tuple[str, str]]:
    """Prioritätenliste (Ticker, Grund) für Kursabrufe – nur so viele wie das Budget erlaubt."""
    inv = inventory(root / "data" / "desk" / "prices").set_index("ticker")
    today = pd.Timestamp.now(tz="Europe/Berlin").normalize().tz_localize(None)
    last_bday = (today - pd.offsets.BDay(1)).strftime("%Y-%m-%d")

    def stale(t):
        return t not in inv.index or inv.loc[t, "bis"] < last_bday

    uni = pd.read_csv(root / "desk" / "universe.csv")
    aktiv = set(uni[(uni["status"] == "aktiv") & (uni["markt"] == "US")]["ticker"])
    want: list[tuple[str, str]] = []
    sig = pd.read_csv(root / "desk" / "signals.csv")
    for t in dict.fromkeys(sig["ticker"].tolist()[::-1]):       # neueste Ideen zuerst (offene sind die neuesten)
        want.append((t, "Idee"))
    want += [(b, "Maßstab") for b in BENCH]
    wl = (root / "desk" / "watchlist.md")
    want += [(t, "Watchlist") for t in _watch_tickers(wl.read_text(encoding="utf-8"))] if wl.exists() else []
    kal = root / "desk" / "kalender.md"
    if kal.exists():
        soon = today + pd.Timedelta(days=21)
        want += [(t, f"Zahlen {d}") for d, t in _calendar(kal.read_text(encoding="utf-8"))
                 if pd.Timestamp(d) <= soon and t in aktiv]
    want += [(t, "noch keine Kurse") for t in sorted(aktiv) if t not in inv.index]
    seen, out = set(), []
    for t, why in want:
        if t in seen or not stale(t):
            continue
        seen.add(t)
        out.append((t, why))
    # danach die ältesten Bestände auffrischen
    for t in inv.sort_values("bis").index:
        if t not in seen and stale(t) and t in aktiv:
            out.append((t, f"veraltet (bis {inv.loc[t, 'bis']})"))
            seen.add(t)
    return out[:budget]


def main(argv=None):
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    a1 = sp.add_parser("ingest")
    a1.add_argument("ticker")
    a1.add_argument("file")
    a1.add_argument("--func", default="TIME_SERIES_DAILY")
    a2 = sp.add_parser("plan")
    a2.add_argument("--budget", type=int, default=4)
    sp.add_parser("status")
    a = ap.parse_args(argv)
    if a.cmd == "ingest":
        d = parse_av(Path(a.file).read_text(encoding="utf-8"))
        n, tot = merge(a.ticker, d)
        log(a.ticker, a.func, len(d))
        print(f"{a.ticker}: {n} neue Tage, gesamt {tot} ({d['date'].min()} … {d['date'].max()}); AV-Abrufe heute: {calls_today()}")
    elif a.cmd == "plan":
        print(f"AV-Abrufe heute bisher: {calls_today()}")
        for t, why in plan(a.budget):
            print(f"- {t}: {why}")
    else:
        print(inventory().to_string(index=False))
        print(f"AV-Abrufe heute: {calls_today()}")


if __name__ == "__main__":
    main()
