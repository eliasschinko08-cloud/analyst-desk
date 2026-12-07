"""Notenbank-Mitteilungen (Fed, EZB) und neue Finanzmarkt-Forschung (arXiv) als Feeds mit Herkunft.

- Fed: RSS „Press Release – Monetary Policy“ (federalreserve.gov/feeds/press_monetary.xml) – Zinsentscheide,
  Protokolle, Diskontsatz.
- EZB: RSS (ecb.europa.eu/rss/press.html) – Pressemitteilungen, Reden, Pressekonferenzen.
- arXiv: Schnittstelle export.arxiv.org, Kategorien q-fin.TR/PM/ST/CP (Handel, Portfolio, Statistik), neueste zuerst.
  Volltexte (PDF) sind über export.arxiv.org/pdf/<id> lesbar – für den Montags-Forschungsteil.

Jede Meldung bekommt `erstmals_gesehen` (UTC) in einer Nur-anhängen-Datei, damit später belegbar ist, wann der Desk
sie kannte: data/desk/notenbank_gesehen.csv, data/desk/arxiv_gesehen.csv (desk_check prüft Nur-Anhängen).
"""
from __future__ import annotations

import argparse
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
UA = {"User-Agent": "AnalystDesk research-bot@example.org"}
FEEDS = {"Fed": "https://www.federalreserve.gov/feeds/press_monetary.xml",
         "EZB": "https://www.ecb.europa.eu/rss/press.html"}
ARXIV = ("https://export.arxiv.org/api/query?search_query=cat:q-fin.TR+OR+cat:q-fin.PM+OR+cat:q-fin.ST+OR+cat:q-fin.CP"
         "&sortBy=submittedDate&sortOrder=descending&max_results={n}")
CB_COLS = ["id", "quelle", "titel", "url", "veroeffentlicht_utc", "erstmals_gesehen"]
AX_COLS = ["id", "titel", "autoren", "kategorie", "eingereicht_utc", "url_abs", "url_pdf", "zusammenfassung", "erstmals_gesehen"]


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_rss(xml: str, quelle: str) -> list[dict]:
    root = ET.fromstring(xml.lstrip("﻿").strip())
    out = []
    for it in root.iter("item"):
        t = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or it.findtext("guid") or "").strip().replace("//press", "/press")
        pd_ = it.findtext("pubDate")
        try:
            ts = parsedate_to_datetime(pd_.strip()).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if pd_ else ""
        except Exception:
            ts = ""
        if t and link:
            out.append({"id": link, "quelle": quelle, "titel": re.sub(r"\s+", " ", t), "url": link, "veroeffentlicht_utc": ts})
    return out


def parse_arxiv(xml: str) -> list[dict]:
    ns = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
    root = ET.fromstring(xml)
    out = []
    for e in root.findall("a:entry", ns):
        aid = e.findtext("a:id", "", ns).rsplit("/", 1)[-1]
        prim = e.find("x:primary_category", ns)
        out.append({"id": aid, "titel": re.sub(r"\s+", " ", e.findtext("a:title", "", ns)).strip(),
                    "autoren": ", ".join(a.findtext("a:name", "", ns) for a in e.findall("a:author", ns))[:200],
                    "kategorie": prim.get("term") if prim is not None else "",
                    "eingereicht_utc": e.findtext("a:published", "", ns)[:19] + "Z",
                    "url_abs": f"https://arxiv.org/abs/{aid}", "url_pdf": f"https://export.arxiv.org/pdf/{aid}",
                    "zusammenfassung": re.sub(r"\s+", " ", e.findtext("a:summary", "", ns)).strip()[:900]})
    return out


def _append(rows: list[dict], path: Path, cols: list[str]) -> int:
    old = pd.read_csv(path, dtype=str) if path.exists() else pd.DataFrame(columns=cols)
    new = [r for r in rows if r["id"] not in set(old["id"])]
    if not new:
        if not path.exists():
            old.to_csv(path, index=False)
        return 0
    now = _now()
    add = pd.DataFrame([{**r, "erstmals_gesehen": now} for r in new], columns=cols)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        add.to_csv(path, mode="a", header=False, index=False)   # nur anhängen
    else:
        add.to_csv(path, index=False)
    return len(add)


def fetch_notenbanken(path: Path = DATA / "notenbank_gesehen.csv") -> dict:
    stat = {}
    for q, u in FEEDS.items():
        try:
            r = requests.get(u, headers=UA, timeout=40)
            r.raise_for_status()
            stat[q] = _append(parse_rss(r.content.decode("utf-8-sig", errors="replace"), q), path, CB_COLS)
        except Exception as e:
            stat[q] = f"fehler {str(e)[:50]}"
    return stat


def fetch_arxiv(n: int = 60, path: Path = DATA / "arxiv_gesehen.csv") -> dict:
    r = requests.get(ARXIV.format(n=n), headers=UA, timeout=60)
    r.raise_for_status()
    return {"neu": _append(parse_arxiv(r.text), path, AX_COLS)}


def latest(path: Path, n: int = 30, sort: str = "erstmals_gesehen") -> list[dict]:
    if not path.exists():
        return []
    d = pd.read_csv(path, dtype=str).fillna("")
    key = "veroeffentlicht_utc" if "veroeffentlicht_utc" in d else "eingereicht_utc"
    return d.sort_values([key, sort], ascending=False).head(n).to_dict("records")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("teil", nargs="?", default="alle", choices=["alle", "notenbanken", "arxiv"])
    a = ap.parse_args(argv)
    if a.teil in ("alle", "notenbanken"):
        print("Notenbanken", fetch_notenbanken())
    if a.teil in ("alle", "arxiv"):
        print("arXiv", fetch_arxiv())


if __name__ == "__main__":
    main()
