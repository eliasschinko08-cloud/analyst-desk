"""Bitcoin-Watchlist: kursbasierte Bedingungen automatisch prüfen (12.12.2026; Bedingungen aus `desk/watchlist.md`, unverändert).

Kurse: Yahoo BTC-USD (Tageskerzen, UTC-Tag), gespeichert in `data/desk/krypto/BTC-USD.csv` (neue Tage nur angehängt).
- **B1** „höheres Tief über 41.700 $ nach der Fed-Sitzung 09.12.“: erfüllt, wenn das tiefste Tagestief seit 10.12. über 41.700 $ liegt
  **und** mindestens 3 Tage alt ist (danach kein tieferes Tief) – sonst „offen“.
- **B4** „Tagesschluss über 50.000 $“: letzter vollständiger Tagesschluss > 50.000 $.
- **B2** (ETF-Zuflüsse an ≥ 3 Tagen) und **B3** (Liquidationen/Finanzierung) bleiben ohne kostenlose Quelle „nicht belegt“ (Recherche 12.12.).
Nur Messung für die Watchlist – Bitcoin-Ideen erst bei 4/4 (Watchlist-Regel).

    python -m tools.desk_bitcoin
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data" / "desk" / "krypto" / "BTC-USD.csv"
FED = "2026-12-10"
B1_MARKE, B4_MARKE, B1_ALTER = 41_700.0, 50_000.0, 3


def laden(get=None) -> int:
    from tools import desk_sources as S
    r = S.yahoo_get("BTC-USD", "3mo", get=get)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")
    new = S.parse_yahoo(r.json())
    P.parent.mkdir(parents=True, exist_ok=True)
    if P.exists():
        old = pd.read_csv(P)
        add = new[~new["date"].astype(str).isin(old["date"].astype(str))]
        out = pd.concat([old, add]).sort_values("date")
    else:
        add, out = new, new
    out.to_csv(P, index=False)
    return len(add)


def status(path: Path = P) -> dict:
    if not path.exists():
        return {"fehler": "keine Kurse"}
    d = pd.read_csv(path)
    d["date"] = d["date"].astype(str)
    last = d.iloc[-1]
    nach = d[d["date"] >= FED].reset_index(drop=True)
    b1, b1_txt = False, "offen (noch keine Tage nach der Fed)"
    if len(nach):
        i = int(nach["low"].idxmin())
        tief, tag, alter = float(nach.at[i, "low"]), nach.at[i, "date"], len(nach) - 1 - i
        b1 = tief > B1_MARKE and alter >= B1_ALTER
        b1_txt = f"Tief seit 10.12.: {tief:,.0f} $ am {tag} ({alter} Tage alt) – " + ("erfüllt" if b1 else
                 ("unter 41.700 $" if tief <= B1_MARKE else f"noch nicht {B1_ALTER} Tage bestätigt"))
    b4 = float(last["close"]) > B4_MARKE
    return {"stand": last["date"], "schluss": round(float(last["close"]), 2), "quelle": "Yahoo BTC-USD (Tagesschluss UTC)",
            "b1": b1, "b1_text": b1_txt.replace(",", "."), "b4": b4,
            "b4_text": f"Schluss {float(last['close']):,.0f} $ ".replace(",", ".") + ("> 50.000 $ – erfüllt" if b4 else "≤ 50.000 $"),
            "b2": None, "b3": None, "erfuellt": int(b1) + int(b4), "von": 4,
            "hinweis": "B2 (ETF-Zuflüsse) und B3 (Liquidationen) ohne kostenlose Quelle → nicht belegt, zählen als nicht erfüllt"}


if __name__ == "__main__":
    try:
        print("neue Tage:", laden())
    except Exception as e:
        print("Abruf:", e)
    print(json.dumps(status(), ensure_ascii=False, indent=1))
