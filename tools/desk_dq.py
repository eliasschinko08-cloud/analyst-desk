"""Datenqualitäts-Prüfung (06.12.2026) – prüft alle Datenbestände des Desks, ändert nichts an den Daten.

    python -m tools.desk_dq [--out docs/desk/datenqualitaet.md]

Stufen: **Fehler** (Zahl ist so nicht verwendbar), **Warnung** (veraltet/auffällig, vor Verwendung prüfen),
**Hinweis** (ungewöhnlich, aber möglich – z. B. ein Kurssprung an einem Zahlentag).
Geprüft werden:
- Kurse `data/desk/prices/*.csv`: doppelte Tage, OHLC-Widersprüche (Tief über Schluss usw.), Werte ≤ 0, Lücken gegenüber dem
  Handelskalender der eigenen Börse (seit 19.12.2026 offizieller Kalender aus `exchange_calendars`, sonst Mehrheit),
  Kerzen an Börsenfeiertagen, Tagesbewegungen > 25 %, Stand (älter als 5 Handelstage gegenüber SPY).
- Makro `data/desk/macro/*.csv`: Stand je nach Takt (täglich > 7, wöchentlich > 14, monatlich > 75 Kalendertage; UMCSENT > 100, weil FRED sie einen Monat verzögert zeigt).
- Quartalszahlen `data/desk/fundamentals.csv`: Quartal älter als 150 Tage, unplausible Margen, Aktienzahl ± 15 %/Jahr.
- Feste Regeln (seit 19.12.2026, `tools/desk_schemas.py`, pandera): Typen, Bereiche, Pflichtfelder, Eindeutigkeit je Tabelle.
- Insider `data/desk/insider/form4.csv`: doppelte Zeilen, Käufe ohne Preis, Handelstag nach Meldetag oder in der Zukunft.
Jede Feststellung nennt Datei und Zeile/Datum, damit sie nachgeprüft werden kann.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
MONTHLY = {"UNRATE", "CPIAUCSL", "UMCSENT", "PAYEMS", "CPILFESL"}   # PAYEMS/CPILFESL seit 12.12.2026
# 18.12.2026: UMCSENT erscheint bei FRED auf Wunsch der Uni Michigan einen Monat verzögert → Grenze 100 Tage statt 75
LAG1M = {"UMCSENT"}
WEEKLY = {"ICSA", "NFCI", "DEXUSEU", "DTWEXBGS"}   # Fed H.10 (Wechselkurse) erscheint wöchentlich


def _f(stufe, bereich, datei, text):
    return {"stufe": stufe, "bereich": bereich, "datei": datei, "text": text}


def check_prices(base: Path = DATA / "prices") -> list[dict]:
    out = []
    # Handelskalender je Börse (Endung .DE, .PA … bzw. US): Tage, an denen mindestens die Hälfte der Werte dieser Börse
    # eine Kerze hat. So fallen nationale Feiertage nicht als Lücke auf (06.12.2026 spät, mit den Yahoo-Kursen).
    files = sorted(base.glob("*.csv"))
    # 18.12.2026: Krypto-ETPs stehen unter ihrer WKN (z. B. A3GMKD) und handeln auf Xetra → Kalender DE, nicht US
    grp = lambda stem: stem.rsplit(".", 1)[1] if "." in stem else ("DE" if re.fullmatch(r"(?=.*\d)[A-Z0-9]{6}", stem) else "US")
    cals = {}
    for g in {grp(f.stem) for f in files}:
        ds = [pd.read_csv(f, usecols=["date"])["date"].astype(str) for f in files if grp(f.stem) == g]
        cnt = pd.concat(ds).value_counts()
        cals[g] = sorted(pd.to_datetime(cnt[cnt >= max(1, len(ds) / 2)].index).date)
    for p in files:
        cal = cals.get(grp(p.stem), [])
        # 19.12.2026 (Nutzer, Punkt 2): offizieller Börsenkalender (exchange_calendars) statt Mehrheit, wo verfügbar
        amtl = None
        try:
            from tools.desk_boersentage import kalender as _kal
            # bis zum neuesten Tag dieser Börse in unseren Daten → „Stand hinter der Börse“ misst wie bisher gegen die
            # anderen Werte derselben Börse, nicht gegen heute (Yahoo liefert den Tag erst nach Schluss)
            amtl = _kal(grp(p.stem), "2000-01-01", cal[-1]) if cal else None
        except Exception:   # Paket fehlt → Mehrheits-Kalender wie bisher
            amtl = None
        if amtl:
            cal = amtl
        rel = f"data/desk/prices/{p.name}"
        d = pd.read_csv(p)
        if not {"date", "open", "high", "low", "close"} <= set(d.columns):
            out.append(_f("Fehler", "Kurse", rel, "Spalten date/open/high/low/close fehlen"))
            continue
        d["date"] = pd.to_datetime(d["date"]).dt.date
        dup = d[d["date"].duplicated(keep=False)]
        if len(dup):
            out.append(_f("Fehler", "Kurse", rel, f"{dup['date'].nunique()} Tage doppelt, z. B. {dup['date'].iloc[0]}"))
        d = d.sort_values("date").drop_duplicates("date")
        o, h, l, c = (d[k].astype(float) for k in ("open", "high", "low", "close"))
        bad = d[(l > np.minimum(o, c) + 1e-6) | (h < np.maximum(o, c) - 1e-6) | (l > h)]
        if len(bad):
            out.append(_f("Fehler", "Kurse", rel, f"{len(bad)} Kerzen mit OHLC-Widerspruch, z. B. {bad['date'].iloc[0]}"))
        nonpos = d[(d[["open", "high", "low", "close"]] <= 0).any(axis=1)]
        if len(nonpos):
            out.append(_f("Fehler", "Kurse", rel, f"{len(nonpos)} Tage mit Wert ≤ 0, z. B. {nonpos['date'].iloc[0]}"))
        r = c.pct_change().abs()
        big = d[r > 0.25]
        for _, x in big.iterrows():
            out.append(_f("Hinweis", "Kurse", rel, f"Tagesbewegung {r[x.name]:.0%} am {x['date']} (Zahlentag/Split? prüfen)"))
        if cal:
            have = set(d["date"])
            span = [t for t in cal if d["date"].iloc[0] <= t <= d["date"].iloc[-1]]
            miss = [t for t in span if t not in have]
            if miss:
                stufe = "Warnung" if len(miss) > 3 else "Hinweis"
                out.append(_f(stufe, "Kurse", rel, f"{len(miss)} Handelstage der Börse fehlen, z. B. {miss[0]}"
                              + (" (andere Börse/Feiertag möglich)" if len(miss) <= 3 else "")))
            if amtl:
                frei = sorted(have - set(amtl))
                frei = [t for t in frei if pd.Timestamp(t).weekday() < 5]
                if frei:
                    out.append(_f("Warnung" if len(frei) > 3 else "Hinweis", "Kurse", rel,
                                  f"{len(frei)} Kerzen an Tagen ohne Handel laut Börsenkalender, z. B. {frei[-1]} (Quelle prüfen)"))
            stale = [t for t in cal if t > d["date"].iloc[-1]]
            if len(stale) > 5:
                out.append(_f("Warnung", "Kurse", rel, f"Stand {d['date'].iloc[-1]}, {len(stale)} Handelstage hinter der Börse"))
    return out


def check_macro(base: Path = DATA / "macro", today: pd.Timestamp | None = None) -> list[dict]:
    today = today or pd.Timestamp.now().normalize()
    out = []
    for p in sorted(base.glob("*.csv")):
        d = pd.read_csv(p)
        v = pd.to_numeric(d.iloc[:, 1], errors="coerce")
        dates = pd.to_datetime(d.iloc[:, 0])[v.notna()]
        if not len(dates):
            out.append(_f("Fehler", "Makro", f"data/desk/macro/{p.name}", "keine Werte"))
            continue
        lim = 100 if p.stem in LAG1M else 75 if p.stem in MONTHLY else 14 if (p.stem in WEEKLY or p.stem.startswith("DEX")) else 7   # alle DEX* = Fed H.10, wöchentlich (14.12.2026)
        age = (today - dates.max()).days
        if age > lim:
            out.append(_f("Warnung", "Makro", f"data/desk/macro/{p.name}", f"letzter Wert {dates.max().date()} ({age} Tage, Grenze {lim})"))
    return out


# Ausländische Emittenten (Form 20-F/6-K): Quartalsberichte als 6-K ohne XBRL, Jahresabschluss in ifrs-full (14.12.2026)
AUSL_EMITTENTEN = {"NVO", "SPOT", "TSM", "NBIS", "ASML"}   # ASML (ADR) 19.12.2026


def check_fundamentals(path: Path = DATA / "fundamentals.csv", today: pd.Timestamp | None = None) -> list[dict]:
    today = today or pd.Timestamp.now().normalize()
    if not path.exists():
        return [_f("Warnung", "Quartalszahlen", "data/desk/fundamentals.csv", "Datei fehlt")]
    f = pd.read_csv(path)
    out = []
    rel = "data/desk/fundamentals.csv"
    # 19.12.2026: Ergänzungen aus data/desk/sec_luecken.csv (tools/desk_sec_luecken.py) – jüngstes Quartal je Wert
    lp = path.parent / "sec_luecken.csv"
    erg = {}
    if lp.exists():
        try:
            l = pd.read_csv(lp)
            if len(l):
                erg = l[l["kennzahl"] == "umsatz_q"].groupby("ticker")["periode_ende"].max().to_dict()
        except Exception:
            erg = {}
    for _, r in f.iterrows():
        t = r["ticker"]
        if t in erg and (pd.isna(r.get("quartal_ende")) or str(erg[t]) > str(r["quartal_ende"])):
            out.append(_f("Hinweis", "Quartalszahlen", rel, f"{t}: Quartal {erg[t]} aus dem Filing ergänzt "
                                                             "(data/desk/sec_luecken.csv, SEC EDGAR)"))
            continue
        if pd.isna(r.get("quartal_ende")):
            if t in AUSL_EMITTENTEN:   # 14.12.2026: 20-F-Emittenten melden keine Quartale in XBRL – erwartbar, kein Datenfehler
                out.append(_f("Hinweis", "Quartalszahlen", rel, f"{t}: ausländischer Emittent (20-F/6-K, IFRS) – keine Quartalsreihe in "
                                                                 "SEC-XBRL; Quartalszahlen aus der Firmenmitteilung"))
            else:
                out.append(_f("Warnung", "Quartalszahlen", rel, f"{t}: keine Umsatzreihe in XBRL (andere Tags?)"))
            continue
        age = (today - pd.Timestamp(r["quartal_ende"])).days
        if age > 150:
            out.append(_f("Warnung", "Quartalszahlen", rel, f"{t}: letztes Quartal {r['quartal_ende']} ({age} Tage alt)"))
        for k in ("op_marge", "netto_marge"):
            v = r.get(k)
            if pd.notna(v) and not -3 < v < 1:
                out.append(_f("Warnung", "Quartalszahlen", rel, f"{t}: {k} {v:.0%} unplausibel"))
        v = r.get("aktien_yoy")
        if pd.notna(v) and abs(v) > 0.15:
            out.append(_f("Hinweis", "Quartalszahlen", rel, f"{t}: Aktienzahl {v:+.0%} in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)"))
    return out


def check_insider(path: Path = DATA / "insider" / "form4.csv", today: pd.Timestamp | None = None) -> list[dict]:
    today = today or pd.Timestamp.now().normalize()
    if not path.exists():
        return []
    d = pd.read_csv(path)
    rel = "data/desk/insider/form4.csv"
    out = []
    dup = d.duplicated(["accession", "trade_date", "code", "shares", "price", "insider"], keep=False)
    if dup.any():
        out.append(_f("Hinweis", "Insider", rel, f"{int(dup.sum())} gleichlautende Zeilen (oft echte Mehrfach-Teilgeschäfte, prüfen)"))
    p = d[(d["code"] == "P") & ~(d["price"] > 0)]
    if len(p):
        out.append(_f("Warnung", "Insider", rel, f"{len(p)} Käufe (P) ohne Preis, z. B. {p['ticker'].iloc[0]} {p['trade_date'].iloc[0]}"))
    td, fd = pd.to_datetime(d["trade_date"], errors="coerce"), pd.to_datetime(d["filed"], errors="coerce")
    late = d[td > fd]
    if len(late):
        out.append(_f("Fehler", "Insider", rel, f"{len(late)} Handelstage nach dem Meldetag, z. B. {late['ticker'].iloc[0]}"))
    fut = d[td > today]
    if len(fut):
        out.append(_f("Fehler", "Insider", rel, f"{len(fut)} Handelstage in der Zukunft"))
    return out


def check_scout(base: Path = DATA / "scout", fund: Path = DATA / "fundamentals.csv", now: float | None = None) -> list[dict]:
    """Scout-Daten (10.12.2026): Alter der Dateien, unplausible Käufe, Wachstums-Ausreißer und Gegenprobe des
    marktweiten Umsatzwachstums (XBRL Frames) mit den Quartalszahlen des Universums (SEC companyfacts)."""
    import time as _t
    out, now = [], now or _t.time()
    for f in ("insider_kaeufe.csv", "aktivisten.csv", "wachstum.csv", "kandidaten.csv"):
        p = base / f
        if p.exists() and now - p.stat().st_mtime > 4 * 86400:
            out.append(_f("Warnung", "Scout", str(p.relative_to(ROOT)), f"älter als 4 Tage ({(now - p.stat().st_mtime) / 86400:.0f} T)"))
    ip = base / "insider_kaeufe.csv"
    if ip.exists():
        d = pd.read_csv(ip)
        for _, r in d[d["value_usd"] > 5e8].iterrows():
            out.append(_f("Hinweis", "Scout", str(ip.relative_to(ROOT)), f"{r['ticker']}: Kauf {r['value_usd'] / 1e6:,.0f} Mio. $ – Tippfehler in der Meldung? ({r['accession']})"))
        bad = d[pd.to_datetime(d["trade_date"], errors="coerce") > pd.to_datetime(d["filed"], errors="coerce")]
        if len(bad):
            out.append(_f("Warnung", "Scout", str(ip.relative_to(ROOT)), f"{len(bad)} Käufe mit Handelstag nach Meldetag"))
    wp = base / "wachstum.csv"
    if wp.exists():
        w = pd.read_csv(wp)
        x = w[(w["umsatz"] >= 50e6) & (w["wachstum"].abs() > 3)]
        if len(x):
            out.append(_f("Hinweis", "Scout", str(wp.relative_to(ROOT)), f"{len(x)} Firmen mit Umsatzänderung über 300 % (Zukauf, Abspaltung, Konzeptwechsel? z. B. {', '.join(x['ticker'].head(5))})"))
        if fund.exists():
            f = pd.read_csv(fund)[["ticker", "umsatz_q", "umsatz_yoy"]].dropna()
            j = f.merge(w[["ticker", "umsatz", "wachstum"]].dropna(), on="ticker")
            j = j[(j["umsatz"] / j["umsatz_q"] - 1).abs() < 0.005]           # gleiches Quartal
            diff = j[(j["wachstum"] - j["umsatz_yoy"]).abs() > 0.02]
            stufe = "Warnung" if len(diff) else "Hinweis"
            out.append(_f(stufe, "Scout", str(wp.relative_to(ROOT)), f"Gegenprobe mit Universums-Quartalszahlen: {len(j)} gleiche Quartale, "
                          f"{len(diff)} Abweichungen > 2 Pp." + (f" ({', '.join(diff['ticker'].head(6))})" if len(diff) else "")))
    return out


def check_schemas() -> list[dict]:
    """19.12.2026 (Nutzer, Punkt 4): feste pandera-Regeln je Tabelle (tools/desk_schemas.py); Verstoß = Fehler."""
    try:
        from tools import desk_schemas as S
    except Exception as e:   # Paket fehlt → als Hinweis melden statt abzubrechen
        return [_f("Hinweis", "Regeln", "tools/desk_schemas.py", f"pandera nicht verfügbar ({type(e).__name__})")]
    return [_f("Fehler", "Regeln", d, t) for d, t in S.alle()]


def run() -> pd.DataFrame:
    rows = check_prices() + check_macro() + check_fundamentals() + check_insider() + check_scout() + check_schemas()
    order = {"Fehler": 0, "Warnung": 1, "Hinweis": 2}
    d = pd.DataFrame(rows, columns=["stufe", "bereich", "datei", "text"])
    return d.sort_values(["stufe", "bereich"], key=lambda s: s.map(order) if s.name == "stufe" else s).reset_index(drop=True)


def report(d: pd.DataFrame | None = None) -> str:
    d = run() if d is None else d
    n = d["stufe"].value_counts().to_dict()
    L = ["# Datenqualität", "", f"Stand: {pd.Timestamp.now(tz='Europe/Berlin'):%d.%m.%Y %H:%M} · Prüfregeln: `tools/desk_dq.py`", "",
         f"**{n.get('Fehler', 0)} Fehler · {n.get('Warnung', 0)} Warnungen · {n.get('Hinweis', 0)} Hinweise**", ""]
    L += [d.to_markdown(index=False) if len(d) else "Keine Auffälligkeiten.", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    t = report()
    print(t)
    if a.out:
        Path(a.out).write_text(t + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
