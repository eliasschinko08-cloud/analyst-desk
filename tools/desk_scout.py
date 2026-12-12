"""Scout: marktweite Ideensuche aus freien SEC-Primärquellen (eingeführt 10.12.2026, Nutzer: „vor allem am Inhaltlichen arbeiten,
Datenquellen, Qualität und Umfang, um Ideen zu scouten“).

Bisher sah der Desk nur die 150 Werte des Universums. Der Scout durchsucht den ganzen US-Markt (alle Firmen mit Börsenkürzel
in `company_tickers_exchange.json` der SEC) und liefert Kandidaten – **keine Ideen**. Ein Kandidat wird wie bisher erst ins
Universum aufgenommen (eigene Zeile, Commit), bevor daraus eine Idee werden darf (FIRMA §6). Annahme-Regel unverändert.

    python -m tools.desk_scout insider [--tage 10]   # Form-4-Kaufmeldungen aller US-Firmen (SEC-Quartalsindex)
    python -m tools.desk_scout aktivisten            # neue Schedule-13D-Meldungen (Beteiligung > 5 % mit Einflussabsicht)
    python -m tools.desk_scout wachstum              # Umsatz/Gewinn aller Firmen aus SEC XBRL Frames (1 Abruf je Kennzahl)
    python -m tools.desk_scout kandidaten            # Signale zusammenführen, Kurse (Yahoo) für die besten, Liste + Protokoll
    python -m tools.desk_scout all

Quellen: www.sec.gov/Archives/edgar/full-index (Quartalsindex, nachts aktualisiert), Form-4-Einreichungen (.txt),
data.sec.gov/api/xbrl/frames, Yahoo-Chart (Kurse, inoffiziell). SEC-Regel ≤ 10 Anfragen/s: der Scout bleibt bei ≈ 7/s.

Ausgaben: `data/desk/scout/insider_kaeufe.csv`, `aktivisten.csv`, `wachstum.csv`, `kandidaten.csv`, Kurse unter
`data/desk/scout/kurse/`, Protokoll `desk/scout_log.csv` (nur anhängen, Zeitstempel → spätere Auswertung wie beim Radar).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
from pathlib import Path

import numpy as np
import pandas as pd

from tools.desk_sources import DATA, ROOT, _get, parse_form4, parse_yahoo, yahoo_get

OUT = DATA / "scout"
CACHE = OUT / "cache"                 # Index-Dateien (groß, nicht im Repo)
LOG = ROOT / "desk" / "scout_log.csv"
LOG_COLS = ["id", "zeit_utc", "ticker", "firma", "signale", "punkte", "schluss", "umsatz_usd_20d", "im_universum"]
PAUSE = 0.14


# ---------------------------------------------------------------- Stammdaten
def boersenwerte(cache: Path = CACHE / "company_tickers_exchange.json") -> pd.DataFrame:
    """Alle US-Firmen mit Kürzel und Börse (SEC). Ein Tag Zwischenspeicher. Nur Nasdaq/NYSE/CBOE – OTC fällt weg
    (bei Scalable meist nicht handelbar, dünn gehandelt)."""
    cache.parent.mkdir(parents=True, exist_ok=True)
    if not cache.exists() or time.time() - cache.stat().st_mtime > 86400:
        cache.write_text(_get("https://www.sec.gov/files/company_tickers_exchange.json").text, encoding="utf-8")
    j = json.loads(cache.read_text(encoding="utf-8"))
    d = pd.DataFrame(j["data"], columns=j["fields"])
    d = d[d["exchange"].isin(["Nasdaq", "NYSE", "CBOE"])].copy()
    d["cik"] = d["cik"].astype(int)
    # je CIK das erste Kürzel (Stammaktie steht bei der SEC vorn; Vorzugs-/Klassen-Kürzel mit „-“ nachrangig)
    d["neben"] = d["ticker"].str.contains("-")
    return d.sort_values(["cik", "neben"]).drop_duplicates("cik").drop(columns="neben").reset_index(drop=True)


def quartalsindex(jahr: int, q: int, cache: Path = CACHE, max_alter_s: float = 6 * 3600) -> pd.DataFrame:
    """SEC-Quartalsindex nach Formular (form.idx). Spalten form, firma, cik, datum, pfad."""
    cache.mkdir(parents=True, exist_ok=True)
    p = cache / f"form_{jahr}q{q}.idx"
    if not p.exists() or time.time() - p.stat().st_mtime > max_alter_s:
        p.write_text(_get(f"https://www.sec.gov/Archives/edgar/full-index/{jahr}/QTR{q}/form.idx", timeout=180).text,
                     encoding="latin-1")
    return parse_index(p.read_text(encoding="latin-1"))


def parse_index(text: str) -> pd.DataFrame:
    rows = []
    for line in text.splitlines():
        m = re.match(r"^(\S.*?)\s{2,}(.+?)\s{2,}(\d+)\s+(\d{4}-\d\d-\d\d)\s+(edgar/\S+)", line)
        if m:
            rows.append(m.groups())
    d = pd.DataFrame(rows, columns=["form", "firma", "cik", "datum", "pfad"])
    d["cik"] = d["cik"].astype(int)
    return d


def _quartale(tage: int, heute: pd.Timestamp | None = None) -> list[tuple[int, int]]:
    heute = heute or pd.Timestamp.now()
    out = []
    for t in (heute - pd.Timedelta(days=tage), heute):
        k = (t.year, (t.month - 1) // 3 + 1)
        if k not in out:
            out.append(k)
    return out


def index_fenster(formen: tuple[str, ...], tage: int) -> pd.DataFrame:
    seit = (pd.Timestamp.now() - pd.Timedelta(days=tage)).strftime("%Y-%m-%d")
    parts = []
    for j, q in _quartale(tage):
        try:
            parts.append(quartalsindex(j, q))
        except Exception as e:          # Quartal noch ohne Index (erster Tag) → überspringen
            print(f"Index {j}Q{q}: {str(e)[:60]}")
    d = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["form", "firma", "cik", "datum", "pfad"])
    return d[d["form"].isin(formen) & (d["datum"] >= seit)]


# ---------------------------------------------------------------- 1. Insider-Käufe marktweit
def xml_aus_txt(txt: str) -> str | None:
    """Form-4-XML aus der vollständigen Einreichung (.txt) schneiden."""
    m = re.search(r"<XML>\s*(.*?)\s*</XML>", txt, re.S)
    return m.group(1) if m else None


def insider(tage: int = 10, out: Path = OUT / "insider_kaeufe.csv", budget_s: float = 2400.0, get=None,
            threads: int = 4) -> dict:
    """Alle Form-4-Meldungen börsennotierter US-Firmen der letzten `tage` lesen und **Käufe am offenen Markt** (Code P)
    speichern. Bereits gelesene Meldungen (auch ohne Kauf) werden gemerkt und nie zweimal geladen."""
    get = get or (lambda u: _get(u))
    out.parent.mkdir(parents=True, exist_ok=True)
    gelesen_p = out.parent / "form4_gelesen.txt"
    gelesen = set(gelesen_p.read_text().split()) if gelesen_p.exists() else set()
    bw = boersenwerte().set_index("cik")
    idx = index_fenster(("4",), tage)
    idx = idx[idx["cik"].isin(bw.index)]                       # Zeile des Emittenten (Firma mit Kürzel)
    idx["acc"] = idx["pfad"].str.extract(r"/([\d-]+)\.txt$")[0]
    idx = idx.drop_duplicates("acc").sort_values("datum", ascending=False)
    todo = idx[~idx["acc"].isin(gelesen)]
    rows, neu, t_end, fehler = [], [], time.time() + budget_s, 0

    def sichern():
        nonlocal rows, neu
        new = pd.DataFrame(rows)
        old = pd.read_csv(out) if out.exists() else pd.DataFrame()
        allr = pd.concat([old, new], ignore_index=True) if len(old) else new
        if len(allr):
            allr = allr.drop_duplicates(["accession", "trade_date", "shares", "price", "insider"]).sort_values(["filed", "ticker"])
            allr.to_csv(out, index=False)
        with gelesen_p.open("a") as f:
            f.writelines(a + "\n" for a in neu)
        stat["neue_kaeufe"] += len(new)
        stat["gelesen"] += len(neu)
        stat["kaeufe_gesamt"] = len(allr)
        rows, neu = [], []

    stat = {"neue_kaeufe": 0, "gelesen": 0, "kaeufe_gesamt": 0}

    def lies(pfad):
        try:
            x = xml_aus_txt(get("https://www.sec.gov/Archives/" + pfad).text)
            tx = parse_form4(x) if x else []
        except Exception:
            tx = None
        time.sleep(PAUSE)
        return tx

    from concurrent.futures import ThreadPoolExecutor
    recs = todo.to_dict("records")
    with ThreadPoolExecutor(max_workers=threads) as pool:   # 4 Fäden ≈ 7 Anfragen/s (SEC-Grenze 10/s)
        for k in range(0, len(recs), 200):
            if time.time() > t_end:
                break
            chunk = recs[k:k + 200]
            for r, tx in zip(chunk, pool.map(lambda r: lies(r["pfad"]), chunk)):
                if tx is None:
                    fehler += 1
                    continue
                neu.append(r["acc"])
                for t in tx:
                    if t["code"] != "P" or t.pop("issuer_cik") != str(r["cik"]):
                        continue
                    rows.append({"ticker": bw.loc[r["cik"], "ticker"], "firma": bw.loc[r["cik"], "name"], "cik": r["cik"],
                                 "filed": r["datum"], "accession": r["acc"], **t,
                                 "url": "https://www.sec.gov/Archives/" + r["pfad"]})
            sichern()
    sichern()
    return {"im_fenster": len(idx), "offen_vorher": len(todo), "fehler": fehler,
            "offen_danach": len(todo) - stat["gelesen"] - fehler, **stat}


def insider_cluster(path: Path = OUT / "insider_kaeufe.csv", tage: int = 30, heute=None) -> pd.DataFrame:
    """Je Firma: Käufe am offenen Markt der letzten `tage` (Handelsdatum). Ausgeschlossen: 10b5-1-Pläne (vorab geplant),
    Käufe unter 1 $ Kurs, Insider mit zusammen < 10 T$. Cluster = ≥ 2 verschiedene Insider (Forschungsstand `desk/research/insider.md`)."""
    if not path.exists():
        return pd.DataFrame()
    d = pd.read_csv(path)
    heute = pd.Timestamp(heute or pd.Timestamp.now().normalize())
    d = d[(pd.to_datetime(d["trade_date"], errors="coerce") >= heute - pd.Timedelta(days=tage))
          & (~d["plan_10b5_1"].astype(str).str.lower().eq("true")) & (d["price"] >= 1)]
    if not len(d):
        return pd.DataFrame()
    # Kleinstkäufe (< 10 T$ je Insider) zählen nicht: oft Mitarbeiter-Kaufprogramme mit gleichem Kurs am gleichen Tag
    je = d.groupby(["ticker", "insider"])["value_usd"].transform("sum")
    d = d[je >= 10_000]
    if not len(d):
        return pd.DataFrame()
    d["chef"] = d["role"].fillna("").str.contains(r"CEO|Chief Executive|CFO|Chief Financial|President|Chair", case=False)
    d["nur_10pct"] = d["role"].fillna("").eq("10%-Eigner")
    g = d.groupby("ticker").agg(firma=("firma", "first"), kaeufer=("insider", "nunique"), summe_usd=("value_usd", "sum"),
                                chef=("chef", "any"), nur_grossaktionaer=("nur_10pct", "all"), letzter=("trade_date", "max"),
                                meldungen=("accession", "nunique"), url=("url", "last")).reset_index()
    return g.sort_values(["kaeufer", "summe_usd"], ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------- 2. Aktivisten (Schedule 13D)
def aktivisten(tage: int = 30, out: Path = OUT / "aktivisten.csv") -> dict:
    """Neue Schedule-13D-Meldungen (Erstmeldung, keine Änderung /A) zu börsennotierten US-Firmen. Im Index steht jede
    Meldung zweimal: unter der Zielfirma und unter dem Melder – beide Namen werden zusammengeführt."""
    bw = boersenwerte().set_index("cik")
    idx = index_fenster(("SCHEDULE 13D", "SC 13D"), tage)
    idx["acc"] = idx["pfad"].str.extract(r"/([\d-]+)\.txt$")[0]
    rows = []
    for acc, g in idx.groupby("acc"):
        ziel = g[g["cik"].isin(bw.index)]
        if not len(ziel):
            continue
        z = ziel.iloc[0]
        melder = "; ".join(sorted(set(g.loc[~g["cik"].isin([z["cik"]]), "firma"]))) or "(unbekannt)"
        rows.append({"datum": z["datum"], "ticker": bw.loc[z["cik"], "ticker"], "firma": bw.loc[z["cik"], "name"],
                     "melder": melder, "accession": acc, "url": "https://www.sec.gov/Archives/" + z["pfad"]})
    d = pd.DataFrame(rows, columns=["datum", "ticker", "firma", "melder", "accession", "url"])
    old = pd.read_csv(out) if out.exists() else pd.DataFrame(columns=d.columns)
    allr = pd.concat([old, d], ignore_index=True).drop_duplicates("accession").sort_values("datum")
    out.parent.mkdir(parents=True, exist_ok=True)
    allr.to_csv(out, index=False)
    return {"neu_13d_fenster": len(d), "gesamt": len(allr)}


# ---------------------------------------------------------------- 3. Wachstum marktweit (XBRL Frames)
UMSATZ = ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet",
          "RevenueFromContractWithCustomerIncludingAssessedTax"]


def frame(konzept: str, periode: str, einheit: str = "USD", cache: Path = CACHE / "frames") -> pd.DataFrame:
    """Ein XBRL-Frame: ein Wert je Firma für eine Kalenderperiode (SEC ordnet Geschäftsquartale ±30 Tage zu).
    Abgeschlossene Perioden ändern sich kaum → 7 Tage Zwischenspeicher, laufende 1 Tag."""
    cache.mkdir(parents=True, exist_ok=True)
    p = cache / f"{konzept}_{periode}.json"
    if not p.exists() or time.time() - p.stat().st_mtime > 86400:
        try:
            p.write_text(_get(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{konzept}/{einheit}/{periode}.json").text)
        except Exception:
            p.write_text('{"data": []}')
        time.sleep(PAUSE)
    d = pd.DataFrame(json.loads(p.read_text()).get("data", []))
    return d[["cik", "val", "end"]] if len(d) else pd.DataFrame(columns=["cik", "val", "end"])


def umsatz_paar(p0: str, p1: str) -> pd.DataFrame:
    """Umsatz je CIK für zwei Perioden **aus demselben Konzept** (erstes in UMSATZ, das beide Perioden hat) – sonst
    vergleicht man z. B. „Revenues“ (inkl. Verbrauchsteuern) mit „RevenueFromContract…“ und erhält Scheinwachstum."""
    out = pd.DataFrame(columns=["a", "b", "konzept"])
    for k in UMSATZ:
        a = frame(k, p0).drop_duplicates("cik").set_index("cik")["val"]
        b = frame(k, p1).drop_duplicates("cik").set_index("cik")["val"]
        both = a.index.intersection(b.index).difference(out.index)
        if len(both):
            out = pd.concat([out, pd.DataFrame({"a": a[both], "b": b[both], "konzept": k})])
    return out


def letzte_quartale(heute=None, n: int = 6) -> list[str]:
    """Kalenderquartale, jüngstes zuerst, ab dem letzten abgeschlossenen, dessen Meldefrist (10-Q: 40–45 Tage) läuft."""
    t = pd.Timestamp(heute or pd.Timestamp.now()) - pd.Timedelta(days=40)
    q = pd.Period(t, "Q") - 1
    return [f"CY{(q - i).year}Q{(q - i).quarter}" for i in range(n)]


def wachstum(out: Path = OUT / "wachstum.csv", heute=None) -> dict:
    """Umsatzwachstum zum Vorjahresquartal (jüngstes und vorheriges Quartal → Beschleunigung) und Gewinnwende
    (Nettoergebnis vom Verlust in den Gewinn) für alle Firmen mit Kürzel. Nur Quartale (CYjjjjQn), keine Jahre."""
    qs = letzte_quartale(heute)
    q0, q1, q4, q5 = qs[0], qs[1], f"CY{int(qs[0][2:6]) - 1}{qs[0][6:]}", f"CY{int(qs[1][2:6]) - 1}{qs[1][6:]}"
    j0, j1 = umsatz_paar(q0, q4), umsatz_paar(q1, q5)
    ni0 = frame("NetIncomeLoss", q0).drop_duplicates("cik").set_index("cik")["val"]
    ni4 = frame("NetIncomeLoss", q4).drop_duplicates("cik").set_index("cik")["val"]
    bw = boersenwerte().set_index("cik")
    d = pd.DataFrame({"umsatz": j0["a"], "umsatz_vj": j0["b"], "konzept": j0["konzept"], "umsatz_vq": j1["a"],
                      "umsatz_vq_vj": j1["b"], "ergebnis": ni0, "ergebnis_vj": ni4})
    for c in ("umsatz", "umsatz_vj", "umsatz_vq", "umsatz_vq_vj"):
        d[c] = pd.to_numeric(d[c])
    d = d[d.index.isin(bw.index)]
    d["wachstum"] = d["umsatz"] / d["umsatz_vj"] - 1
    d["wachstum_vq"] = d["umsatz_vq"] / d["umsatz_vq_vj"] - 1
    d["beschleunigung"] = d["wachstum"] - d["wachstum_vq"]
    d["gewinnwende"] = (d["ergebnis"] > 0) & (d["ergebnis_vj"] < 0)
    # Zusatzmerkmale (10.12.2026 spät): operative Marge gegen Vorjahresquartal, Aktienzahl zum Vorjahr (Rückkauf/Verwässerung)
    op0 = frame("OperatingIncomeLoss", q0).drop_duplicates("cik").set_index("cik")["val"]
    op4 = frame("OperatingIncomeLoss", q4).drop_duplicates("cik").set_index("cik")["val"]
    d["op_marge"] = op0.reindex(d.index) / d["umsatz"]
    d["op_marge_vj"] = op4.reindex(d.index) / d["umsatz_vj"]
    d["marge_delta"] = d["op_marge"] - d["op_marge_vj"]
    d[["op_marge", "op_marge_vj", "marge_delta"]] = d[["op_marge", "op_marge_vj", "marge_delta"]].replace([np.inf, -np.inf], np.nan)
    sh0 = frame("CommonStockSharesOutstanding", q0 + "I", "shares").drop_duplicates("cik").set_index("cik")["val"]
    sh4 = frame("CommonStockSharesOutstanding", q4 + "I", "shares").drop_duplicates("cik").set_index("cik")["val"]
    d["aktien_yoy"] = sh0.reindex(d.index) / sh4.reindex(d.index) - 1
    d.loc[(d["aktien_yoy"] < -0.33) | (d["aktien_yoy"] > 0.5), "aktien_yoy"] = np.nan    # Split/Zusammenlegung → verwerfen
    d.loc[(d["umsatz_vj"] <= 0) | d["umsatz_vj"].isna(), ["wachstum", "beschleunigung"]] = np.nan
    d.loc[(d["umsatz_vq_vj"] <= 0) | d["umsatz_vq_vj"].isna(), ["wachstum_vq", "beschleunigung"]] = np.nan
    d.insert(0, "ticker", bw.loc[d.index, "ticker"])
    d.insert(1, "firma", bw.loc[d.index, "name"])
    d["quartal"] = q0
    d.index.name = "cik"
    out.parent.mkdir(parents=True, exist_ok=True)
    d.reset_index().to_csv(out, index=False)
    ok = d["wachstum"].notna()
    return {"quartal": q0, "firmen": len(d), "mit_wachstum": int(ok.sum()),
            "mit_beschleunigung": int(d["beschleunigung"].notna().sum()), "gewinnwenden": int(d["gewinnwende"].sum())}


# ---------------------------------------------------------------- 4. Kandidaten
def _uni() -> set[str]:
    u = pd.read_csv(ROOT / "desk" / "universe.csv")
    return set(u["ticker"])


def tsd(usd: float) -> str:
    """Tausend Dollar mit deutschem Tausenderpunkt (1189000 → „1.189“)."""
    return f"{usd / 1e3:,.0f}".replace(",", ".")


def signale(heute=None) -> pd.DataFrame:
    """Rohsignale je Ticker mit Punkten (nicht optimiert). **Stand 10.12.2026 spät (datiert, vorwärts):** Der eigene historische
    Test B7 (Insider-Cluster marktweit 2016–2026, docs/desk/backtest_b7.md) ist **nicht bestanden** (OOS Ø −0,14 % netto, unter
    Placebo und SPY). Kein Scout-Signal ist damit selbst belegt; alle Hauptsignale wiegen etwa gleich:
    Insider-Cluster ≥ 2 Käufer 1,5 P. (+0,5 mit CEO/CFO, +0,5 ab 1 Mio. $), einzelner Kauf ab 250 T$ 0,5 P. (+0,5 CEO/CFO);
    neue 13D 0,75 P. (seit 12.12.2026, vorher 1,5 – B8 nicht bestanden); Umsatzwachstum ≥ 20 %, beschleunigt ≥ 5 Pp. und schon im Vorquartal ≥ 10 % 1,5 P. (dazu Gewinnwende 0,5 P.),
    ≥ 20 % allein 0,5 P.; über 300 % zählt nicht (Einmaleffekt). Zusatzmerkmale nur für Werte mit Hauptsignal: Aktienzahl ≤ −3 %
    zum Vorjahr +0,5, ≥ +10 % −1; operative Marge +3 bis +30 Pp. +0,5. Kandidaten mit mehreren unabhängigen Signalen kommen so
    nach oben. Bis zur Bestätigung durch das Scout-Protokoll ist der Scout eine Vorauswahl zum Lesen, kein Vorteil."""
    rows = {}

    def add(t, firma, p, text):
        r = rows.setdefault(t, {"ticker": t, "firma": firma, "punkte": 0.0, "signale": []})
        r["punkte"] += p
        r["signale"].append(text)

    ic = insider_cluster(heute=heute)
    for _, r in ic.iterrows():
        if r["nur_grossaktionaer"]:
            continue                       # nur Fonds/10-%-Eigner: anderes Motiv als Management-Käufe
        if r["kaeufer"] >= 2:
            # seit 10.12.2026 spät: 1,5–2,5 statt 3–5 – B7 (historischer Test, docs/desk/backtest_b7.md) nicht bestanden
            p = 1.5 + (0.5 if r["chef"] else 0) + (0.5 if r["summe_usd"] >= 1e6 else 0)
            add(r["ticker"], r["firma"], p, f"Insider-Cluster {r['kaeufer']} Käufer, {tsd(r['summe_usd'])} T$"
                + (" (inkl. CEO/CFO)" if r["chef"] else ""))
        elif r["summe_usd"] >= 250_000:
            add(r["ticker"], r["firma"], 0.5 + (0.5 if r["chef"] else 0),
                f"Insider-Kauf {tsd(r['summe_usd'])} T$" + (" (CEO/CFO)" if r["chef"] else ""))
    ap = OUT / "aktivisten.csv"
    if ap.exists():
        a = pd.read_csv(ap)
        seit = (pd.Timestamp(heute or pd.Timestamp.now()) - pd.Timedelta(days=30)).strftime("%Y-%m-%d")
        for t, g in a[a["datum"] >= seit].groupby("ticker"):            # mehrere 13D zählen einmal
            # seit 12.12.2026: 0,75 statt 1,5 – B8 (13D-Erstmeldungen 2016–2026, docs/desk/backtest_b8.md) nicht bestanden
            add(t, g["firma"].iloc[0], 0.75, f"13D neu ({len(g)}×, zuletzt {g['datum'].max()}): {str(g['melder'].iloc[-1])[:50]}")
    wp = OUT / "wachstum.csv"
    if wp.exists():
        w = pd.read_csv(wp)
        w = w[(w["umsatz"] >= 50e6) & (w["wachstum"] <= 3)]   # Mini-Firmen und Einmaleffekte (> 300 %, z. B. Lizenzzahlung) raus
        for _, r in w.iterrows():
            if r["wachstum"] >= 0.2 and r["beschleunigung"] >= 0.05 and r["wachstum_vq"] >= 0.1:
                add(r["ticker"], r["firma"], 1.5, f"Umsatz +{r['wachstum']:.0%} (Vq. +{r['wachstum_vq']:.0%}) {r['quartal']}")
                if r["gewinnwende"]:
                    add(r["ticker"], r["firma"], 0.5, "Gewinnwende (Vorjahresquartal Verlust)")
            elif r["wachstum"] >= 0.2:
                add(r["ticker"], r["firma"], 0.5, f"Umsatz +{r['wachstum']:.0%} {r['quartal']}")
    # Zusatzmerkmale ändern nur Werte, die schon ein Hauptsignal haben (allein sind sie zu häufig für eine Vorauswahl)
    if wp.exists():
        z = pd.read_csv(wp).drop_duplicates("ticker").set_index("ticker")
        for t, r in rows.items():
            if t not in z.index:
                continue
            x = z.loc[t]
            ay, md = x.get("aktien_yoy"), x.get("marge_delta")
            if pd.notna(ay) and ay <= -0.03:
                # Gewicht 0,5 → 0,25 (12.12.2026): B10 nicht bestanden (OOS +0,89 % < Placebo-95 % +1,58 %, docs/desk/backtest_b10.md)
                add(t, r["firma"], 0.25, f"Rückkauf: Aktienzahl {ay:+.0%} zum Vorjahr")
            elif pd.notna(ay) and ay >= 0.10:
                add(t, r["firma"], -1, f"Verwässerung: Aktienzahl {ay:+.0%} zum Vorjahr")
            if pd.notna(md) and 0.03 <= md <= 0.3 and abs(x.get("op_marge", 0)) < 1:   # > 30 Pp. meist Sondereffekt im Vorjahr
                add(t, r["firma"], 0.5, f"operative Marge {md * 100:+.0f} Pp. zum Vorjahresquartal")
    d = pd.DataFrame(rows.values())
    if not len(d):
        return d
    d["signale"] = d["signale"].map(" · ".join)
    return d.sort_values("punkte", ascending=False).reset_index(drop=True)


def kurs(t: str, base: Path = OUT / "kurse", get=None, max_alter_s: float = 20 * 3600) -> pd.DataFrame | None:
    """1 Jahr Tageskerzen für einen Scout-Wert (Yahoo). Getrennt von `data/desk/prices/` (dort nur das Universum)."""
    base.mkdir(parents=True, exist_ok=True)
    p = base / f"{t}.csv"
    if p.exists() and time.time() - p.stat().st_mtime < max_alter_s:
        return pd.read_csv(p)
    r = yahoo_get(t.replace(".", "-"), "1y", get=get)
    if r.status_code != 200:
        return pd.read_csv(p) if p.exists() else None
    d = parse_yahoo(r.json())
    if p.exists():                       # bekannte Tage nie überschreiben (Auswertung des Protokolls hängt daran)
        old = pd.read_csv(p)
        old["date"] = old["date"].astype(str)
        d = pd.concat([old, d[~d["date"].isin(old["date"])]]).sort_values("date")
    if len(d):
        d.to_csv(p, index=False)
    os.utime(p) if p.exists() else None
    return d


def kandidaten(n_kurse: int = 60, out: Path = OUT / "kandidaten.csv", heute=None, get=None, pause: float = 0.5,
               budget_s: float = 600.0) -> dict:
    """Signale + Kurslage. Für die `n_kurse` besten Rohsignale werden Kurse geholt; dann Filter Handelbarkeit
    (Kurs ≥ 5 $, Ø-Umsatz 20 T ≥ 5 Mio. $) und Trend-Punkte: über 200-Tage-Linie +1, Abstand 52-W-Hoch ≤ 10 % +0,5,
    Stärke 3 M gegen SPY > 0 +0,5; unter 200-Tage-Linie −1 (fallende Messer meiden)."""
    from tools.desk_quant import features
    s = signale(heute)
    if not len(s):
        return {"kandidaten": 0}
    spy = pd.read_csv(DATA / "prices" / "SPY.csv")
    uni = _uni()
    rows = []
    t_end = time.time() + budget_s    # 11.12.2026: Abendlauf hing bei Yahoo-Drosselung > 30 min in diesem Schritt
    for _, r in s.head(n_kurse).iterrows():
        if time.time() > t_end:
            rows.append({**r, "hinweis": "kein Kursabruf (Zeitbudget erschöpft)"})
            continue
        px = kurs(r["ticker"], get=get)
        time.sleep(pause)
        if px is None or len(px) < 30:
            rows.append({**r, "hinweis": "keine Kurse"})
            continue
        f = features(px, spy)
        tp, h = 0.0, []
        if f.get("ueber_sma200") is True:
            tp += 1
            h.append("über 200T")
        elif f.get("ueber_sma200") is False:
            tp -= 1
            h.append("unter 200T")
        if f["abst_hoch"] >= -0.10:
            tp += 0.5
            h.append("nahe Hoch")
        if f.get("rs_3m", float("nan")) > 0:
            tp += 0.5
        ok = f["schluss"] >= 5 and f["umsatz_usd_20d"] >= 5e6
        rows.append({**r, "punkte_gesamt": r["punkte"] + tp, "schluss": round(f["schluss"], 2), "datum": f["datum"],
                     "r_1m": f["r_1m"], "r_3m": f["r_3m"], "rs_3m": f.get("rs_3m"), "abst_hoch": f["abst_hoch"],
                     "ueber_sma200": f.get("ueber_sma200"), "umsatz_usd_20d": f["umsatz_usd_20d"],
                     "handelbar": ok, "trend": ", ".join(h), "im_universum": r["ticker"] in uni})
    d = pd.DataFrame(rows)
    if "punkte_gesamt" in d:
        d = d.sort_values(["handelbar", "punkte_gesamt"], ascending=[False, False])
    out.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(out, index=False)
    return {"rohsignale": len(s), "mit_kursen": int(d.get("schluss", pd.Series()).notna().sum()),
            "handelbar": int(d.get("handelbar", pd.Series(dtype=bool)).fillna(False).astype(bool).sum())}


def protokoll(n: int = 10, path: Path = LOG, src: Path = OUT / "kandidaten.csv", jetzt=None) -> list[str]:
    """Die `n` besten handelbaren Kandidaten des Tages mit Zeitstempel anhängen (einmal je Tag und Ticker) – für die
    spätere Messung, ob Scout-Kandidaten den Markt schlagen. Zählt nicht für die Annahme-Regel."""
    if not src.exists():
        return []
    d = pd.read_csv(src)
    if "handelbar" not in d:
        return []
    d = d[d["handelbar"].astype(str).str.lower().eq("true")].head(n)
    jetzt = pd.Timestamp(jetzt or pd.Timestamp.now(tz="UTC"))
    tag = jetzt.strftime("%Y%m%d")
    old = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=LOG_COLS)
    frei = n - int(old["id"].astype(str).str.startswith(f"S-{tag}-").sum())     # höchstens n je Tag, auch bei Wiederholung
    if frei <= 0:
        return []
    neu = []
    for _, r in d.iterrows():
        if len(neu) >= frei:
            break
        i = f"S-{tag}-{r['ticker']}"
        if i in set(old["id"]):
            continue
        neu.append({"id": i, "zeit_utc": jetzt.strftime("%Y-%m-%d %H:%M"), "ticker": r["ticker"], "firma": r["firma"],
                    "signale": r["signale"], "punkte": r["punkte_gesamt"], "schluss": r["schluss"],
                    "umsatz_usd_20d": round(r["umsatz_usd_20d"]), "im_universum": r["im_universum"]})
    if neu:
        pd.DataFrame(neu, columns=LOG_COLS).to_csv(path, mode="a", header=not path.exists(), index=False)
    return [x["id"] for x in neu]


def kurse_nachfuehren(path: Path = LOG, get=None, pause: float = 0.5) -> dict:
    """Kurse aller protokollierten Werte, deren 20-Tage-Fenster noch nicht abgeschlossen ist, und SPY (nur neue Tage)."""
    if not path.exists():
        return {"werte": 0}
    lg = pd.read_csv(path)
    jung = lg[pd.to_datetime(lg["zeit_utc"]) >= pd.Timestamp.now() - pd.Timedelta(days=45)]
    stat = {}
    for t in sorted(set(jung["ticker"])) + ["SPY"]:
        px = kurs(t, get=get)
        stat[t] = 0 if px is None else len(px)
        time.sleep(pause)
    return {"werte": len(stat), "ohne_kurse": [t for t, n in stat.items() if not n]}


# Merkmale je Protokollzeile (aus dem Text „signale“) – Messung je Auslöser (Verbesserungsliste 12.12.2026 Punkt 2):
# nach 40 fertigen Fällen je Merkmal wird entschieden, ob das Gewicht bleibt (datiert, vorwärts).
MERKMALE = {"insider_cluster": r"Insider-Cluster", "insider_einzel": r"Insider-Kauf", "chef": r"CEO/CFO", "13d": r"13D neu",
            "umsatz": r"Umsatz \+", "gewinnwende": r"Gewinnwende", "rueckkauf": r"Rückkauf", "marge": r"operative Marge",
            "verwaesserung": r"Verwässerung"}
URTEIL_AB = 40


def merkmale(text: str) -> list[str]:
    import re
    return [k for k, rx in MERKMALE.items() if re.search(rx, str(text))]


def nach_merkmal(d: pd.DataFrame, log: pd.DataFrame | None = None) -> dict:
    """Fertige Scout-Fälle je Merkmal: Anzahl, Ø Rendite, Ø über SPY, Treffer; `urteil_moeglich` ab 40 Fällen."""
    if d is None or not len(d) or log is None or not len(log):
        return {}
    m = d.merge(log[["id", "signale"]], on="id", how="left")
    out = {}
    for k in MERKMALE:
        g = m[m["signale"].map(lambda x: k in merkmale(x)) & (m["status"] == "fertig")]
        n_all = int(m["signale"].map(lambda x: k in merkmale(x)).sum())
        e = {"protokolliert": n_all, "fertig": len(g), "urteil_moeglich": len(g) >= URTEIL_AB}
        if len(g):
            e.update(rendite_mittel=float(g["rendite"].mean()), treffer=float((g["rendite"] > 0).mean()),
                     ueber_spy_mittel=float(g["ueber_spy"].mean()) if "ueber_spy" in g and g["ueber_spy"].notna().any() else None)
        out[k] = e
    return out


def auswertung(path: Path = LOG, base: Path = OUT / "kurse", hold: int = 20) -> tuple[pd.DataFrame, dict]:
    """Vorwärtstest des Scouts wie beim Radar: Einstieg Eröffnung des ersten Handelstags **nach** dem Protokolltag,
    Ausstieg Eröffnung `hold` Handelstage später; Vergleich SPY im selben Fenster. Brutto, ohne Kosten (Kosten je Runde
    ≈ 0,4 % stehen im Bericht). Zählt nicht für die Annahme-Regel."""
    if not path.exists():
        return pd.DataFrame(), {"eintraege": 0}
    lg = pd.read_csv(path)
    spy_p = base / "SPY.csv"
    spy = pd.read_csv(spy_p).set_index("date") if spy_p.exists() else None
    rows = []
    for _, r in lg.iterrows():
        p = base / f"{r['ticker']}.csv"
        e = {"id": r["id"], "ticker": r["ticker"], "zeit_utc": r["zeit_utc"], "punkte": r["punkte"], "status": "keine Kurse"}
        if p.exists():
            px = pd.read_csv(p)
            d = px["date"].astype(str).tolist()
            j = next((i for i, x in enumerate(d) if x > str(r["zeit_utc"])[:10]), None)
            if j is None:
                e["status"] = "wartet auf Einstieg"
            else:
                e["einstieg"], e["kurs_ein"] = d[j], float(px["open"].iloc[j])
                k = min(j + hold, len(d) - 1)
                e["tage"] = k - j
                e["rendite"] = float(px["open"].iloc[k] / px["open"].iloc[j] - 1) if k > j else 0.0
                e["status"] = "fertig" if k == j + hold else "offen"
                if spy is not None and d[j] in spy.index and d[k] in spy.index:
                    e["spy"] = float(spy.loc[d[k], "open"] / spy.loc[d[j], "open"] - 1)
                    e["ueber_spy"] = e["rendite"] - e["spy"]
        rows.append(e)
    d = pd.DataFrame(rows)
    f = d[d["status"] == "fertig"] if len(d) else d
    from tools.desk_stats import bootstrap
    s = {"eintraege": len(d), "fertig": len(f), "offen": int((d["status"] == "offen").sum()) if len(d) else 0}
    if len(f):
        s.update({"rendite_mittel": float(f["rendite"].mean()), "treffer": float((f["rendite"] > 0).mean()),
                  "ueber_spy_mittel": float(f["ueber_spy"].mean()) if "ueber_spy" in f else None,
                  "bootstrap_ueber_spy": bootstrap(f["ueber_spy"].to_numpy()) if "ueber_spy" in f else None})
    s["merkmale"] = nach_merkmal(d, lg)
    return d, s


def steckbriefe(n: int = 5, out: Path = OUT / "steckbriefe.json", pause: float = PAUSE, get=None) -> dict:
    """Material für die Tagesanalyse zu den `n` besten handelbaren Kandidaten: Insiderkäufe einzeln (wer, wann, Kurs, Betrag;
    Ø-Kaufkurs gegen letzten Schluss), 13D-Melder, Umsatz der letzten Quartale (Frames) und die letzten Pflichtmeldungen
    (SEC submissions: 8-K mit Item-Nummern, 10-Q/10-K, 13D, S-1/S-3 …) mit Link. Nur Fakten mit Quelle, keine Bewertung."""
    get = get or (lambda u: _get(u))
    kp = OUT / "kandidaten.csv"
    if not kp.exists():
        return {"steckbriefe": 0}
    k = pd.read_csv(kp)
    k = k[k["handelbar"].astype(str).str.lower().eq("true")].head(n)
    bw = boersenwerte().set_index("ticker")
    ins = pd.read_csv(OUT / "insider_kaeufe.csv") if (OUT / "insider_kaeufe.csv").exists() else pd.DataFrame(columns=["ticker"])
    akt = pd.read_csv(OUT / "aktivisten.csv") if (OUT / "aktivisten.csv").exists() else pd.DataFrame(columns=["ticker"])
    wa = pd.read_csv(OUT / "wachstum.csv") if (OUT / "wachstum.csv").exists() else pd.DataFrame(columns=["ticker"])
    res = []
    for _, r in k.iterrows():
        t = r["ticker"]
        b = {"ticker": t, "firma": r["firma"], "signale": r["signale"], "punkte": r["punkte_gesamt"], "schluss": r["schluss"],
             "datum": r.get("datum"), "trend": r.get("trend"), "r_3m": r.get("r_3m"), "abst_hoch": r.get("abst_hoch"),
             "umsatz_usd_20d": r.get("umsatz_usd_20d")}
        i = ins[ins["ticker"] == t]
        if len(i):
            i = i[~i["plan_10b5_1"].astype(str).str.lower().eq("true")].sort_values("trade_date")
            b["insider"] = [{"datum": x["trade_date"], "insider": x["insider"], "rolle": x["role"], "stueck": x["shares"],
                             "kurs": x["price"], "betrag": x["value_usd"], "url": x["url"]} for _, x in i.tail(12).iterrows()]
            sh = i["shares"].sum()
            if sh > 0:
                b["kaufkurs_mittel"] = float(i["value_usd"].sum() / sh)
                b["seit_kauf"] = float(r["schluss"] / b["kaufkurs_mittel"] - 1)
        a = akt[akt["ticker"] == t]
        if len(a):
            b["aktivisten"] = a[["datum", "melder", "url"]].to_dict("records")
        w = wa[wa["ticker"] == t]
        if len(w):
            x = w.iloc[0]
            b["umsatz"] = {"quartal": x["quartal"], "umsatz": x["umsatz"], "wachstum": x["wachstum"],
                           "wachstum_vq": x["wachstum_vq"], "ergebnis": x["ergebnis"], "ergebnis_vj": x["ergebnis_vj"]}
        if t in bw.index:
            cik = int(bw.loc[t, "cik"]) if not isinstance(bw.loc[t, "cik"], pd.Series) else int(bw.loc[t, "cik"].iloc[0])
            try:
                sub = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()
                rc = sub.get("filings", {}).get("recent", {})
                b["sic"] = sub.get("sicDescription")
                mel = []
                for f, d, acc, doc, it in zip(rc.get("form", []), rc.get("filingDate", []), rc.get("accessionNumber", []),
                                              rc.get("primaryDocument", []), rc.get("items", [""] * 10**6)):
                    if f in ("4", "3", "144", "4/A", "SC 13G", "SC 13G/A", "SCHEDULE 13G", "SCHEDULE 13G/A"):
                        continue
                    mel.append({"form": f, "datum": d, "items": it,
                                "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}"})
                    if len(mel) >= 8:
                        break
                b["meldungen"] = mel
            except Exception as e:
                b["meldungen_fehler"] = str(e)[:80]
            time.sleep(pause)
        res.append(b)
    out.write_text(json.dumps({"erstellt": pd.Timestamp.now(tz="Europe/Berlin").strftime("%d.%m.%Y %H:%M"),
                               "steckbriefe": res}, ensure_ascii=False, default=str, indent=1), encoding="utf-8")
    return {"steckbriefe": len(res)}


# ------------------------------------------------------------------ starke Funde (Push-Zeile, Nutzer 11.12.2026)
GEMELDET = OUT / "push_gemeldet.csv"


def _typen(signale: str) -> set[str]:
    """Unabhängige Hauptsignale eines Kandidaten (Zusatzmerkmale wie Rückkauf/Marge zählen nicht)."""
    t = set()
    m = re.search(r"Insider-Cluster (\d+) Käufer, ([\d.]+) T\$", signale)
    if m and int(m.group(2).replace(".", "")) >= 250:          # Cluster unter 250 T$ zählt hier nicht (z. B. SEI 55 T$)
        t.add("insider")
    if "13D neu" in signale:
        t.add("13d")
    if re.search(r"Umsatz \+\d+% \(Vq\.", signale):          # nur beschleunigtes Wachstum, nicht „Umsatz +x %“ allein
        t.add("wachstum")
    return t


def starke_funde(src: Path = OUT / "kandidaten.csv", gemeldet: Path = GEMELDET, merken: bool = True, jetzt=None,
                 sperre_tage: int = 30) -> list[dict]:
    """Starke Scout-Funde für eine eigene Zeile in der Push-Nachricht (Nutzer-Entscheidung 11.12.2026, gilt ab 11.12. abends).
    Fest und vorab: handelbar, über der 200-Tage-Linie, 3-Monats-Rendite ≥ 0 (kein fallendes Messer, vgl. FIVN 11.12.) UND
    entweder ≥ 2 unabhängige Hauptsignale (Insider-Cluster ≥ 250 T$, neue 13D, beschleunigtes Umsatzwachstum) oder
    Insider-Cluster mit ≥ 3 Käufern inkl. CEO/CFO. Je Ticker höchstens einmal in `sperre_tage` Tagen (Protokoll `push_gemeldet.csv`,
    nur anhängen). Ein Fund ist ein Hinweis zum Lesen – keine Idee, kein Handelsrat; B7 ist nicht bestanden."""
    if not src.exists():
        return []
    d = pd.read_csv(src)
    if "handelbar" not in d:
        return []
    jetzt = pd.Timestamp(jetzt) if jetzt is not None else pd.Timestamp.now("UTC")
    if jetzt.tzinfo is None:
        jetzt = jetzt.tz_localize("UTC")
    schon = set()
    if gemeldet.exists():
        g = pd.read_csv(gemeldet)
        z = pd.to_datetime(g["zeit_utc"], utc=True)
        schon = set(g.loc[z >= jetzt - pd.Timedelta(days=sperre_tage), "ticker"])
    out = []
    for _, r in d.iterrows():
        if str(r.get("handelbar")).lower() != "true" or str(r.get("ueber_sma200")).lower() != "true":
            continue
        if not pd.notna(r.get("r_3m")) or r["r_3m"] < 0 or r["ticker"] in schon:
            continue
        s = str(r["signale"])
        ty = _typen(s)
        m = re.search(r"Insider-Cluster (\d+) Käufer", s)
        gross = bool(m and int(m.group(1)) >= 3 and "CEO/CFO" in s)
        if len(ty) >= 2 or gross:
            out.append({"ticker": r["ticker"], "firma": r["firma"], "signale": s, "punkte": r.get("punkte_gesamt"),
                        "schluss": r.get("schluss"), "text": f"{r['ticker']} ({r['firma']}): {s} – Kurs {r.get('schluss')} $, 3 M {r['r_3m']:+.0%}"})
    if merken and out:
        neu = pd.DataFrame([{"zeit_utc": jetzt.strftime("%Y-%m-%dT%H:%M:%SZ"), "ticker": o["ticker"], "signale": o["signale"]} for o in out])
        neu.to_csv(gemeldet, mode="a", header=not gemeldet.exists(), index=False)
    return out


def app_daten(n: int = 40) -> dict:
    """Für die App: Kandidaten, Insider-Cluster, 13D, Wachstums-Spitze, Protokoll – alles mit Quelle/Link."""
    def rec(d):
        return json.loads(d.to_json(orient="records", force_ascii=False)) if d is not None and len(d) else []
    o = {"stand": {}}
    for k, f in (("kandidaten", "kandidaten.csv"), ("aktivisten", "aktivisten.csv"), ("wachstum", "wachstum.csv"),
                 ("insider", "insider_kaeufe.csv")):
        p = OUT / f
        o["stand"][k] = pd.Timestamp(p.stat().st_mtime, unit="s", tz="UTC").tz_convert("Europe/Berlin").strftime("%d.%m. %H:%M") if p.exists() else None
    kp = OUT / "kandidaten.csv"
    o["kandidaten"] = rec(pd.read_csv(kp).head(n)) if kp.exists() else []
    o["cluster"] = rec(insider_cluster().head(n))
    ap = OUT / "aktivisten.csv"
    o["aktivisten"] = rec(pd.read_csv(ap).sort_values("datum", ascending=False).head(n)) if ap.exists() else []
    wp = OUT / "wachstum.csv"
    if wp.exists():
        w = pd.read_csv(wp)
        w = w[(w["umsatz"] >= 50e6) & w["wachstum"].between(0.2, 3) & (w["wachstum_vq"] >= 0.1)].sort_values("beschleunigung", ascending=False)
        o["wachstum"] = rec(w[["ticker", "firma", "quartal", "umsatz", "wachstum", "wachstum_vq", "beschleunigung",
                               "gewinnwende", "konzept"]].head(n))
        o["wachstum_n"] = int(len(pd.read_csv(wp)))
    o["log"] = rec(pd.read_csv(LOG).tail(60)) if LOG.exists() else []
    sp = OUT / "steckbriefe.json"
    o["steckbriefe"] = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else None
    try:
        ev, sm = auswertung()
        o["auswertung"] = {"zusammenfassung": sm, "eintraege": rec(ev.tail(60))}
    except Exception as e:
        o["auswertung"] = {"fehler": str(e)[:120]}
    o["universum_n"] = int(len(boersenwerte())) if (CACHE / "company_tickers_exchange.json").exists() else None
    return o


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=["insider", "aktivisten", "wachstum", "kandidaten", "all"])
    ap.add_argument("--tage", type=int, default=10)
    ap.add_argument("--budget", type=float, default=2400.0)
    a = ap.parse_args(argv)
    if a.was in ("insider", "all"):
        print("insider", insider(a.tage, budget_s=a.budget))
    if a.was in ("aktivisten", "all"):
        print("aktivisten", aktivisten())
    if a.was in ("wachstum", "all"):
        print("wachstum", wachstum())
    if a.was in ("kandidaten", "all"):
        print("kandidaten", kandidaten())
        print("protokoll", protokoll())
        print("steckbriefe", steckbriefe())


if __name__ == "__main__":
    main()
