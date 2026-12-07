"""Leerverkaufs-Volumen je Tag aus FINRA Reg SHO (frei, cdn.finra.org, Datei CNMSshvol<JJJJMMTT>.txt).

Wichtig zur Einordnung: Das ist der Anteil der *Umsätze*, die als Leerverkauf gemeldet wurden – nicht der Bestand
an Leerverkaufspositionen (Short Interest). Ein großer Teil stammt von Marktmachern, die Kaufaufträge bedienen; Werte um
40–55 % sind normal. Aussagekräftig ist höchstens die *Abweichung* vom eigenen Üblichen (z-Wert gegen 60 Tage).
Nur FINRA-gemeldete Handelsplätze (TRF/ADF/ORF), nicht der gesamte Umsatz an den Börsen.
Ablage: data/desk/finra_short.csv (datum,ticker,short,gesamt,anteil); nur US-Werte des Universums.
"""
from __future__ import annotations

import argparse
import io
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "desk" / "finra_short.csv"
UA = {"User-Agent": "AnalystDesk research-bot@example.org"}
URL = "https://cdn.finra.org/equity/regsho/daily/CNMSshvol{d}.txt"


def us_tickers() -> list[str]:
    u = pd.read_csv(ROOT / "desk" / "universe.csv", dtype=str).fillna("")
    return sorted(t for t in u.loc[u["markt"] == "US", "ticker"] if "." not in t)


def parse_day(text: str, tickers: set[str]) -> pd.DataFrame:
    d = pd.read_csv(io.StringIO(text), sep="|", dtype={"Date": str, "Symbol": str})
    d = d[d["Symbol"].isin(tickers) & d["TotalVolume"].gt(0)]
    return pd.DataFrame({"datum": pd.to_datetime(d["Date"], format="%Y%m%d").dt.strftime("%Y-%m-%d"),
                         "ticker": d["Symbol"], "short": d["ShortVolume"].round(0), "gesamt": d["TotalVolume"].round(0),
                         "anteil": (d["ShortVolume"] / d["TotalVolume"]).round(4)})


def fetch(days: int = 70, out: Path = OUT, pause: float = 0.3) -> dict:
    tick = set(us_tickers())
    old = pd.read_csv(out, dtype={"datum": str}) if out.exists() else pd.DataFrame(columns=["datum", "ticker", "short", "gesamt", "anteil"])
    have = set(old["datum"])
    rows, stat = [], {"neu_tage": 0, "fehlend": 0}
    for d in pd.bdate_range(end=pd.Timestamp.now('UTC').normalize().tz_localize(None), periods=days):
        ds = d.strftime("%Y-%m-%d")
        if ds in have:
            continue
        r = requests.get(URL.format(d=d.strftime("%Y%m%d")), headers=UA, timeout=60)
        if r.status_code != 200 or not r.text.startswith("Date|"):
            stat["fehlend"] += 1      # Feiertag oder noch nicht veröffentlicht
            continue
        rows.append(parse_day(r.text, tick))
        stat["neu_tage"] += 1
        time.sleep(pause)
    if rows:
        new = pd.concat([old] + rows).drop_duplicates(["datum", "ticker"], keep="last").sort_values(["ticker", "datum"])
        cut = sorted(new["datum"].unique())[-250:]          # höchstens ≈ 1 Jahr aufbewahren
        new[new["datum"].isin(cut)].to_csv(out, index=False)
    return stat


def summary(path: Path = OUT, win: int = 60) -> dict:
    """Je Wert: letzter Anteil, 20-Tage-Mittel, z-Wert des 5-Tage-Mittels gegen die letzten 60 Tage."""
    if not path.exists():
        return {}
    d = pd.read_csv(path)
    out = {}
    for t, g in d.groupby("ticker"):
        g = g.sort_values("datum")
        if len(g) < 25:
            continue
        a = g["anteil"].to_numpy()
        base = a[-win:]
        sd = float(np.std(base, ddof=1)) or np.nan
        z = (float(np.mean(a[-5:])) - float(np.mean(base))) / sd if sd == sd else None
        out[t] = {"stand": g["datum"].iloc[-1], "anteil": round(float(a[-1]), 3), "mittel20": round(float(np.mean(a[-20:])), 3),
                  "z5": None if z is None or not np.isfinite(z) else round(z, 2)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tage", type=int, default=70)
    a = ap.parse_args(argv)
    print(fetch(a.tage))
    s = summary()
    top = sorted(((v["z5"], k) for k, v in s.items() if v["z5"] is not None), reverse=True)[:8]
    print("höchste Abweichung (z5):", top)


if __name__ == "__main__":
    main()
