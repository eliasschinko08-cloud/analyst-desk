"""Weltmärkte (13.12.2026, Nutzer: „Daten wie ein Bloomberg-Terminal, nur aus kostenlosen Quellen“; Vorbild der Länder-
vergleich von Andra Markets): Aktienindizes aller großen Börsen, Devisen, Rohstoffe, US-Renditen und Krypto über den
kostenlosen Yahoo-Chart-Endpunkt (query1, kein Schlüssel). Tagesschluss, keine Echtzeit; nur Lagebild, geht in keine
Regel ein. Speicher: data/desk/welt/<SYMBOL>.csv (wird fortgeschrieben).

    python -m tools.desk_welt            # laden (≈ 50 Abrufe, ≈ 1,5 s Pause) und Übersicht drucken
"""
from __future__ import annotations

import re
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WELT_DIR = ROOT / "data" / "desk" / "welt"

# (Symbol, Name, Land/Region, Einheit) – Einheit „%“ = Rendite in Prozentpunkten (Veränderung in Pp. statt %)
GRUPPEN = {
    "Amerika": [("^GSPC", "S&P 500", "USA", ""), ("^NDX", "Nasdaq-100", "USA", ""), ("^DJI", "Dow Jones", "USA", ""),
                ("^RUT", "Russell 2000", "USA", ""), ("^GSPTSE", "S&P/TSX", "Kanada", ""), ("^BVSP", "Bovespa", "Brasilien", ""),
                ("^MXX", "IPC", "Mexiko", "")],
    "Europa": [("^STOXX50E", "Euro Stoxx 50", "Eurozone", ""), ("^GDAXI", "DAX 40", "Deutschland", ""), ("^FTSE", "FTSE 100", "Großbritannien", ""),
               ("^FCHI", "CAC 40", "Frankreich", ""), ("FTSEMIB.MI", "FTSE MIB", "Italien", ""), ("^IBEX", "IBEX 35", "Spanien", ""),
               ("^AEX", "AEX", "Niederlande", ""), ("^SSMI", "SMI", "Schweiz", ""), ("^OMX", "OMX Stockholm 30", "Schweden", "")],
    "Asien & Pazifik": [("^N225", "Nikkei 225", "Japan", ""), ("^HSI", "Hang Seng", "Hongkong", ""), ("000001.SS", "Shanghai Composite", "China", ""),
                        ("^KS11", "KOSPI", "Südkorea", ""), ("^TWII", "Taiex", "Taiwan", ""), ("^BSESN", "Sensex", "Indien", ""),
                        ("^AXJO", "S&P/ASX 200", "Australien", "")],
    "Devisen": [("DX-Y.NYB", "Dollar-Index", "USD", ""), ("EURUSD=X", "EUR/USD", "", ""), ("GBPUSD=X", "GBP/USD", "", ""),
                ("USDJPY=X", "USD/JPY", "", ""), ("USDCHF=X", "USD/CHF", "", ""), ("USDCNY=X", "USD/CNY", "", ""), ("AUDUSD=X", "AUD/USD", "", "")],
    "Rohstoffe": [("CL=F", "Öl WTI", "USD/Barrel", ""), ("BZ=F", "Öl Brent", "USD/Barrel", ""), ("NG=F", "Erdgas (Henry Hub)", "USD/MMBtu", ""),
                  ("GC=F", "Gold", "USD/Unze", ""), ("SI=F", "Silber", "USD/Unze", ""), ("HG=F", "Kupfer", "USD/Pfund", ""),
                  ("ZW=F", "Weizen", "US-Cent/Scheffel", ""), ("ZC=F", "Mais", "US-Cent/Scheffel", "")],
    "US-Renditen": [("^IRX", "US 13 Wochen", "", "%"), ("^FVX", "US 5 Jahre", "", "%"), ("^TNX", "US 10 Jahre", "", "%"), ("^TYX", "US 30 Jahre", "", "%")],
    "Krypto": [("BTC-USD", "Bitcoin", "USD", ""), ("ETH-USD", "Ether", "USD", ""), ("SOL-USD", "Solana", "USD", "")],
}


def datei(sym: str, base: Path = WELT_DIR) -> Path:
    return base / (re.sub(r"[^A-Za-z0-9._-]", "_", sym.lstrip("^")) + ".csv")


def laden(rng: str = "2y", base: Path = WELT_DIR, pause: float = 1.5, get=None) -> dict:
    """Alle Symbole abrufen und fortschreiben. Gibt {Symbol: Zeilen | Fehlertext} zurück."""
    from urllib.parse import quote
    from tools import desk_sources as SRC
    base.mkdir(parents=True, exist_ok=True)
    stat = {}
    for g in GRUPPEN.values():
        for sym, *_ in g:
            try:
                r = SRC.yahoo_get(quote(sym), rng, get=get)
                if r is None or r.status_code != 200:
                    stat[sym] = f"HTTP {getattr(r, 'status_code', '–')}"
                    continue
                new = SRC.parse_yahoo(r.json())
                p = datei(sym, base)
                if p.exists():
                    old = pd.read_csv(p)
                    new = pd.concat([old[~old["date"].astype(str).isin(new["date"])], new])
                new.sort_values("date").to_csv(p, index=False)
                stat[sym] = len(new)
            except Exception as e:                       # ein Symbol blockiert nie die anderen
                stat[sym] = f"fehler {str(e)[:40]}"
            time.sleep(pause)
    return stat


def kennzahlen(d: pd.DataFrame, prozentpunkte: bool = False) -> dict:
    """Veränderungen 1 T / 1 W / 1 M / seit Jahresbeginn / 1 J, Lage zur 200-Tage-Linie, Abstand 52-W-Hoch/-Tief, Verlauf 60 T.
    Bei Renditen (prozentpunkte=True) Veränderung in Prozentpunkten."""
    d = d.dropna(subset=["close"]).sort_values("date").reset_index(drop=True)
    c = d["close"].astype(float)
    if len(c) < 2:
        return {}
    x = float(c.iloc[-1])

    def ch(n):
        if len(c) <= n:
            return None
        a = float(c.iloc[-1 - n])
        return round(x - a, 4) if prozentpunkte else (round(x / a - 1, 5) if a else None)
    jahr = str(d["date"].iloc[-1])[:4]
    vorj = d[d["date"].astype(str) < jahr + "-01-01"]
    ytd = None
    if len(vorj):
        a = float(vorj["close"].iloc[-1])
        ytd = round(x - a, 4) if prozentpunkte else round(x / a - 1, 5)
    w = d.tail(252)
    s200 = float(c.tail(200).mean()) if len(c) >= 200 else None
    return {"letzter": round(x, 4), "datum": str(d["date"].iloc[-1]), "d1": ch(1), "w1": ch(5), "m1": ch(21), "ytd": ytd, "j1": ch(252),
            "ueber_200": (x > s200) if s200 is not None else None,
            "abst_hoch": round(x / float(w["high"].max()) - 1, 5) if not prozentpunkte else None,
            "abst_tief": round(x / float(w["low"].min()) - 1, 5) if not prozentpunkte else None,
            "verlauf": [round(float(v), 4) for v in c.tail(60)]}


def uebersicht(base: Path = WELT_DIR) -> list[dict]:
    """Für die App: Gruppen mit Zeilen (Kennzahlen je Symbol). Fehlende Dateien → Zeile mit „fehlt“."""
    out = []
    for g, rows in GRUPPEN.items():
        z = []
        for sym, name, land, einheit in rows:
            p = datei(sym, base)
            if not p.exists():
                z.append({"symbol": sym, "name": name, "land": land, "fehlt": "noch nicht geladen"})
                continue
            k = kennzahlen(pd.read_csv(p), prozentpunkte=einheit == "%")
            z.append({"symbol": sym, "name": name, "land": land, "einheit": einheit, **k})
        out.append({"gruppe": g, "zeilen": z})
    return out


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if "--offline" not in argv:
        print(laden())
    for g in uebersicht():
        print(g["gruppe"], [(z["name"], z.get("letzter"), z.get("d1")) for z in g["zeilen"]])


if __name__ == "__main__":
    main()
