"""Gegenprobe der eigenen SEC-Leser mit `edgartools` (Verbesserungsliste 12.12.2026 Punkt 4; GitHub-Recherche 12.12.).

Wöchentlich (Aufbau): eine Stichprobe der zuletzt gelesenen Meldungen wird unabhängig mit edgartools (MIT-Lizenz, frei, ohne Konto)
noch einmal gelesen und verglichen.
- **Form 4** (`data/desk/scout/insider_kaeufe.csv`, eigener Leser): je Aktenzeichen Summe der Kaufstücke (Code P) und
  volumengewichteter Preis. Abweichung > 0,5 % → Befund.
- **8-K** (`data/desk/earnings_8k.csv`): Item 2.02 laut eigener Liste gegen die Items laut edgartools.
Ergebnis: `data/desk/gegenprobe.json` (überschrieben, Stand + Befunde) und Zeilen in `data/desk/gegenprobe_log.csv` (nur anhängen).
Fehlt edgartools (frische Umgebung: `pip install -r requirements.txt`), meldet der Schritt das nur.

    python -m tools.desk_gegenprobe [--n 15]
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
OUT = DATA / "gegenprobe.json"
LOG = DATA / "gegenprobe_log.csv"
IDENT = "AnalystDesk research-bot@example.org"   # gleiche generische Kennung wie desk_sources.UA (keine persönlichen Daten)
TOL = 0.005


def _edgar():
    import edgar
    edgar.set_identity(IDENT)
    return edgar


def vergleich_form4(eigen: pd.DataFrame, fremd: pd.DataFrame) -> dict:
    """eigen: Zeilen eines Aktenzeichens (shares, price); fremd: edgartools-DataFrame (Code, Shares, Price)."""
    e_sh = float(eigen["shares"].sum())
    e_px = float((eigen["shares"] * eigen["price"]).sum() / e_sh) if e_sh else float("nan")
    f = fremd[fremd["Code"].astype(str) == "P"]
    f_sh = float(pd.to_numeric(f["Shares"], errors="coerce").sum())
    f_px = float((pd.to_numeric(f["Shares"], errors="coerce") * pd.to_numeric(f["Price"], errors="coerce")).sum() / f_sh) if f_sh else float("nan")
    ok = f_sh > 0 and abs(e_sh / f_sh - 1) <= TOL and abs(e_px / f_px - 1) <= TOL
    return {"stueck_eigen": e_sh, "stueck_edgar": f_sh, "preis_eigen": round(e_px, 4), "preis_edgar": round(f_px, 4), "gleich": bool(ok)}


def lauf(n: int = 15, edgar=None) -> dict:
    try:
        edgar = edgar or _edgar()
    except ImportError:
        return {"status": "edgartools nicht installiert (pip install -r requirements.txt)"}
    res = {"stand": pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d %H:%M"), "form4": [], "8k": []}
    ip = DATA / "scout" / "insider_kaeufe.csv"
    if ip.exists():
        k = pd.read_csv(ip)
        k = k[k["code"] == "P"]
        for acc in k.sort_values("filed", ascending=False)["accession"].drop_duplicates().head(n):
            g = k[k["accession"] == acc]
            e = {"art": "Form 4", "accession": acc, "ticker": g["ticker"].iloc[0]}
            try:
                e.update(vergleich_form4(g, edgar.get_by_accession_number(acc).obj().to_dataframe()))
            except Exception as ex:
                e.update(gleich=None, fehler=str(ex)[:80])
            res["form4"].append(e)
    ep = DATA / "earnings_8k.csv"
    if ep.exists():
        ev = pd.read_csv(ep)
        ev = ev[ev["form"] == "8-K"].sort_values("accepted_utc", ascending=False).head(max(5, n // 3))
        for r in ev.itertuples():
            acc = str(r.url).rstrip("/").split("/")[-2] if "/Archives/" in str(r.url) else None
            acc = f"{acc[:10]}-{acc[10:12]}-{acc[12:]}" if acc and len(acc) == 18 and acc.isdigit() else None
            e = {"art": "8-K", "accession": acc, "ticker": r.ticker, "items_eigen": str(r.items)}
            try:
                it = edgar.get_by_accession_number(acc).obj().items if acc else None
                txt = " ".join(map(str, it or []))
                e.update(items_edgar=txt[:80], gleich=("2.02" in txt) == ("2.02" in str(r.items)))
            except Exception as ex:
                e.update(gleich=None, fehler=str(ex)[:80])
            res["8k"].append(e)
    alle = res["form4"] + res["8k"]
    res["geprueft"] = sum(1 for x in alle if x.get("gleich") is not None)
    res["abweichungen"] = [x for x in alle if x.get("gleich") is False]
    res["nicht_lesbar"] = sum(1 for x in alle if x.get("gleich") is None)
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    new = not LOG.exists()
    with open(LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["stand", "geprueft", "abweichungen", "nicht_lesbar"])
        w.writerow([res["stand"], res["geprueft"], len(res["abweichungen"]), res["nicht_lesbar"]])
    return {k: v for k, v in res.items() if k not in ("form4", "8k")}


def faellig(tage: int = 7) -> bool:
    if not OUT.exists():
        return True
    return (pd.Timestamp.now() - pd.Timestamp(OUT.stat().st_mtime, unit="s")).days >= tage


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=15)
    print(json.dumps(lauf(ap.parse_args().n), ensure_ascii=False, indent=1, default=str))
