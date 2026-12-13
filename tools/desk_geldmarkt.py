"""Geldmarkt (New York Fed) und Länder-Makro (Weltbank) – freie Quellen ohne Schlüssel (13.12.2026).

- New York Fed Markets API (markets.newyorkfed.org): SOFR (besicherter Tagesgeldsatz, Repo) und EFFR (Fed Funds effektiv,
  mit Zielband). Täglich, Stand = Vortag.
- Weltbank Indikatoren-API (api.worldbank.org): BIP-Wachstum, Inflation, Arbeitslosigkeit für große Volkswirtschaften,
  Jahreswerte (neueste verfügbare, oft Vorjahr).

Nur Lagebild – geht in keine Regel, keinen Filter und keine Ampel ein.
Speicher: data/desk/macro/NYFED_<TYP>.csv, data/desk/weltbank.csv.

    python -m tools.desk_geldmarkt            # laden und drucken
    python -m tools.desk_geldmarkt --offline  # nur Übersicht aus den Dateien
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MACRO = ROOT / "data" / "desk" / "macro"
WB = ROOT / "data" / "desk" / "weltbank.csv"

NYFED = {"SOFR": "https://markets.newyorkfed.org/api/rates/secured/sofr/last/{n}.json",
         "EFFR": "https://markets.newyorkfed.org/api/rates/unsecured/effr/last/{n}.json"}
LAENDER = [("USA", "USA"), ("DEU", "Deutschland"), ("EMU", "Euroraum"), ("FRA", "Frankreich"), ("ITA", "Italien"),
           ("GBR", "Großbritannien"), ("JPN", "Japan"), ("CHN", "China"), ("IND", "Indien"), ("BRA", "Brasilien"),
           ("CAN", "Kanada"), ("KOR", "Südkorea")]
INDIKATOREN = [("NY.GDP.MKTP.KD.ZG", "BIP real % J/J"), ("FP.CPI.TOTL.ZG", "Inflation %"), ("SL.UEM.TOTL.ZS", "Arbeitslosigkeit %")]
WB_URL = "https://api.worldbank.org/v2/country/{c}/indicator/{i}?format=json&mrnev=3&per_page=500"
WB_COLS = ["iso3", "land", "indikator", "jahr", "wert", "abgerufen_utc"]


def _get(url: str):
    from tools import desk_sources as SRC
    return SRC._get(url, timeout=40)


def parse_nyfed(js: dict) -> pd.DataFrame:
    rows = []
    for x in js.get("refRates", []):
        rows.append({"date": x.get("effectiveDate"), "value": x.get("percentRate"),
                     "p1": x.get("percentPercentile1"), "p99": x.get("percentPercentile99"),
                     "volumen_mrd": x.get("volumeInBillions"),
                     "ziel_von": x.get("targetRateFrom"), "ziel_bis": x.get("targetRateTo")})
    d = pd.DataFrame(rows)
    if len(d):
        d["value"] = pd.to_numeric(d["value"], errors="coerce")
        d = d.dropna(subset=["date", "value"]).sort_values("date")
    return d


def parse_weltbank(js) -> list[dict]:
    if not isinstance(js, list) or len(js) < 2 or not js[1]:
        return []
    out = []
    for x in js[1]:
        if x.get("value") is None:
            continue
        out.append({"iso3": x.get("countryiso3code") or (x.get("country") or {}).get("id"), "indikator": (x.get("indicator") or {}).get("id"),
                    "jahr": int(x["date"]), "wert": round(float(x["value"]), 3)})
    return out


def laden_nyfed(n: int = 400, out: Path = MACRO, get=None) -> dict:
    get = get or _get
    out.mkdir(parents=True, exist_ok=True)
    st = {}
    for typ, url in NYFED.items():
        try:
            d = parse_nyfed(get(url.format(n=n)).json())
            p = out / f"NYFED_{typ}.csv"
            if p.exists():
                old = pd.read_csv(p)
                d = pd.concat([old[~old["date"].isin(d["date"])], d]).sort_values("date")
            d.to_csv(p, index=False)
            st[typ] = len(d)
        except Exception as e:                       # eine Reihe blockiert nie die andere
            st[typ] = f"fehler {str(e)[:40]}"
    return st


def laden_weltbank(path: Path = WB, get=None) -> dict:
    get = get or _get
    namen = dict(LAENDER)
    rows, fehler = [], 0
    jetzt = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for ind, _ in INDIKATOREN:
        try:
            for r in parse_weltbank(get(WB_URL.format(c=";".join(c for c, _ in LAENDER), i=ind)).json()):
                r["land"] = namen.get(r["iso3"], r["iso3"])
                r["abgerufen_utc"] = jetzt
                rows.append(r)
        except Exception:
            fehler += 1
    if not rows:
        return {"zeilen": 0, "fehler": fehler}
    d = pd.DataFrame(rows)[WB_COLS]
    if path.exists():                                # alte Jahre behalten, gleiche (Land, Indikator, Jahr) ersetzen (Revisionen)
        old = pd.read_csv(path)
        key = ["iso3", "indikator", "jahr"]
        old = old.merge(d[key], on=key, how="left", indicator=True)
        old = old[old["_merge"] == "left_only"].drop(columns="_merge")
        d = pd.concat([old, d])
    d.sort_values(["iso3", "indikator", "jahr"]).to_csv(path, index=False)
    return {"zeilen": len(d), "fehler": fehler}


def laden() -> dict:
    return {"nyfed": laden_nyfed(), "weltbank": laden_weltbank()}


def _reihe(typ: str, base: Path) -> pd.DataFrame | None:
    p = base / f"NYFED_{typ}.csv"
    return pd.read_csv(p) if p.exists() else None


def uebersicht(base: Path = MACRO, wb: Path = WB) -> dict:
    """Für die App: letzter SOFR/EFFR, Zielband, Abstand, Veränderung 1 M, Verlauf 1 J; Länder-Tabelle (neuester Wert je Indikator)."""
    out: dict = {}
    gm = {}
    for typ in NYFED:
        d = _reihe(typ, base)
        if d is None or not len(d):
            continue
        d = d.sort_values("date")
        last = d.iloc[-1]
        t = pd.to_datetime(d["date"])
        vor = d[t <= t.iloc[-1] - pd.DateOffset(months=1)]
        e = {"stand": str(last["date"]), "wert": float(last["value"]),
             "veraend_1m": round(float(last["value"]) - float(vor["value"].iloc[-1]), 3) if len(vor) else None,
             "verlauf": [[str(a), float(b)] for a, b in zip(d["date"].tail(260), d["value"].tail(260))]}
        if "volumen_mrd" in d and pd.notna(last.get("volumen_mrd")):
            e["volumen_mrd"] = float(last["volumen_mrd"])
        if typ == "EFFR" and pd.notna(last.get("ziel_von")):
            e["ziel"] = [float(last["ziel_von"]), float(last["ziel_bis"])]
        gm[typ] = e
    if gm:
        if "SOFR" in gm and "EFFR" in gm:
            gm["abstand_sofr_effr_bp"] = round(100 * (gm["SOFR"]["wert"] - gm["EFFR"]["wert"]), 1)
        gm["quelle"] = "Federal Reserve Bank of New York, Markets API (markets.newyorkfed.org)"
        out["geldmarkt"] = gm
    if wb.exists():
        d = pd.read_csv(wb)
        laender = []
        for iso, name in LAENDER:
            x = d[d["iso3"] == iso]
            if not len(x):
                continue
            z = {"iso3": iso, "land": name}
            for ind, lab in INDIKATOREN:
                y = x[x["indikator"] == ind].sort_values("jahr")
                if len(y):
                    z[ind] = {"wert": float(y["wert"].iloc[-1]), "jahr": int(y["jahr"].iloc[-1])}
            laender.append(z)
        out["laender"] = {"zeilen": laender, "indikatoren": [{"id": i, "label": l} for i, l in INDIKATOREN],
                          "quelle": "Weltbank, World Development Indicators (api.worldbank.org) – Jahreswerte",
                          "abgerufen_utc": str(d["abgerufen_utc"].max())}
    return out


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if "--offline" not in argv:
        print(laden())
    u = uebersicht()
    gm = u.get("geldmarkt", {})
    for typ in ("SOFR", "EFFR"):
        if typ in gm:
            print(typ, gm[typ]["stand"], gm[typ]["wert"], "Δ1M", gm[typ]["veraend_1m"], gm[typ].get("ziel", ""))
    for z in u.get("laender", {}).get("zeilen", []):
        print(z["land"], {k: v for k, v in z.items() if k not in ("iso3", "land")})


if __name__ == "__main__":
    main()
