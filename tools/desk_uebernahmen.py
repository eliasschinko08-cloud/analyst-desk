"""Übernahme-Wächter (12.12.2026; Anlass: ZS-Übernahme durch CRWD vom 23.11. blieb drei Wochen unbemerkt).

Prüft je aktivem US-Universumswert die SEC-Meldungsliste (data.sec.gov/submissions, frei) auf Formulare, die eine Übernahme anzeigen:
425 (Kommunikation zu Fusionen), PREM14A/DEFM14A (Fusions-Vollmacht), SC TO-T / SC TO-C (Übernahmeangebot), SC 14D9 (Stellungnahme des Ziels),
S-4 (Aktientausch). Treffer der letzten `tage` Tage → `data/desk/uebernahmen.csv` und Tageslauf-Ausgabe. Ein Treffer heißt **nicht automatisch**
Übernahmeziel (der Wert kann auch Käufer sein) – die Sitzung liest die Meldung und setzt ein echtes Ziel im Universum auf „pruefen“ (Kurs folgt dem
Angebot, keine Swing-Idee). Nur Information, keine Regel.

    python -m tools.desk_uebernahmen [--tage 45]
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import pandas as pd

from tools.desk_sources import _get, cik_map

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "desk" / "uebernahmen.csv"
FORMS = {"425", "PREM14A", "DEFM14A", "SC TO-T", "SC TO-C", "SC 14D9", "S-4"}


def pruefen(tage: int = 45, tickers: list[str] | None = None, get=None, pause: float = 0.12) -> dict:
    get = get or (lambda u: _get(u))
    u = pd.read_csv(ROOT / "desk" / "universe.csv")
    tickers = tickers or u[(u["markt"] == "US") & (u["status"].isin(["aktiv", "pruefen"]))]["ticker"].tolist()
    cm = cik_map()
    ab = (pd.Timestamp.now() - pd.Timedelta(days=tage)).strftime("%Y-%m-%d")
    rows, fehler = [], 0
    for tk in tickers:
        cik = cm.get(tk.upper())
        if not cik:
            continue
        try:
            r = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()["filings"]["recent"]
            for f, d, a, doc in zip(r["form"], r["filingDate"], r["accessionNumber"], r["primaryDocument"]):
                if d >= ab and f in FORMS:
                    rows.append({"ticker": tk, "form": f, "datum": d,
                                 "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{a.replace('-', '')}/{doc}"})
        except Exception:
            fehler += 1
        time.sleep(pause)
    d = pd.DataFrame(rows, columns=["ticker", "form", "datum", "url"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.sort_values(["ticker", "datum"]).to_csv(OUT, index=False)
    g = d.groupby("ticker")["form"].apply(lambda s: ", ".join(sorted(set(s)))).to_dict() if len(d) else {}
    return {"werte_mit_treffern": g, "meldungen": len(d), "fehler": fehler}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tage", type=int, default=45)
    print(json.dumps(pruefen(ap.parse_args().tage), ensure_ascii=False, indent=1))
