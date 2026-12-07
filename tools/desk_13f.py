"""Institutionelle Bestände (SEC Form 13F) je Universumswert: Zahl der meldenden Fonds und gehaltene Stückzahl,
Veränderung zum Vorquartal.

Quelle: SEC „Form 13F Data Sets“ (www.sec.gov/data-research/sec-markets-data/form-13f-data-sets), je Quartal eine ZIP
(≈ 100 MB, INFOTABLE.tsv ≈ 400 MB entpackt). Die Datei wird gestreamt gelesen und danach gelöscht; aufbewahrt wird nur
die Verdichtung je Quartal (data/desk/13f/<Stichtag>.csv.gz, je CUSIP eine Zeile – so wird jede ZIP nur einmal geladen),
data/desk/inst_13f.csv und die Zuordnung data/desk/cusip_map.csv.

Grenzen (ehrlich):
- 13F kommt bis zu 45 Tage nach Quartalsende → für Swing-Ideen nur Hintergrund, kein Zeitsignal.
- Viele Fonds melden Wert oder Stückzahl falsch skaliert: Zeilen, deren Preis (Wert/Stück) nicht zwischen dem 0,5- und
  2-fachen des Medians der CUSIP liegt, zählen als Melder, aber nicht in Stückzahl und Wert (Spalte zeilen_verworfen).
- Aktiensplits zwischen zwei Stichtagen verfälschen die Stückzahl-Veränderung → Spalte split_verdacht.
- Verspätete Meldungen zum Vorquartal fehlen, bis die nächste Datei erscheint → Veränderungen sind leicht nach oben verzerrt.
- Nur Long-Aktienpositionen großer US-Verwalter (≥ 100 Mio. $), keine Leerverkäufe, keine Optionen (PUTCALL leer).
- Die Daten enthalten keine Ticker. Zuordnung Ticker → CUSIP über den Namen: alle Wörter des Universums-Namens müssen
  im Emittentennamen vorkommen; bei mehreren Treffern gewinnt der mit dem größten Gesamtwert. Fehlzuordnungen sind
  möglich → cusip_map.csv zeigt Name und Wert zur Kontrolle. Vorzugsaktien/Anleihen (PFD, NOTE …) sind ausgeschlossen,
  CUSIPs mit SEDOL-Kennung (00B…, ausländische Linien) zählen nur, wenn es keine US-CUSIP gibt.
"""
from __future__ import annotations

import argparse
import re
import tempfile
import zipfile
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
UA = {"User-Agent": "AnalystDesk research-bot@example.org"}
LIST = "https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets"
CACHE = DATA / "13f"
STOP = {"INC", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "PLC", "HLDGS", "HOLDINGS", "GROUP", "THE", "NV", "SA",
        "AG", "SE", "CL", "A", "B", "C", "NEW", "DEL", "COM", "&", "AND", "OF"}


def tokens(name: str) -> set[str]:
    return {w for w in re.findall(r"[A-Z0-9]+", str(name).upper().replace("'", "")) if w not in STOP}


def dataset_urls(n: int = 2) -> list[str]:
    html = requests.get(LIST, headers=UA, timeout=60).text
    rel = re.findall(r'href="(/files/[^"]*form-13f-data-sets/[^"]*_form13f\.zip)"', html)
    return ["https://www.sec.gov" + r for r in rel[:n]]


def read_quarter(url: str) -> pd.DataFrame:
    """Je Berichtsstichtag und CUSIP: Zahl der Melder, Stückzahl, Wert, Name, Klasse (nur 13F-HR, nur Aktien „SH“,
    keine Optionen). Eine Datei enthält alle Meldungen, die im Zeitraum eingereicht wurden – auch verspätete für
    frühere Stichtage; build() fasst deshalb mehrere Dateien je Stichtag zusammen."""
    with tempfile.TemporaryDirectory() as td:
        z = Path(td) / "q.zip"
        with requests.get(url, headers=UA, timeout=600, stream=True) as r:
            r.raise_for_status()
            with open(z, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
        with zipfile.ZipFile(z) as zf:
            sub = pd.read_csv(zf.open("SUBMISSION.tsv"), sep="\t", dtype=str)
            sub = sub[sub["SUBMISSIONTYPE"] == "13F-HR"]
            per = dict(zip(sub["ACCESSION_NUMBER"], pd.to_datetime(sub["PERIODOFREPORT"], format="%d-%b-%Y").dt.strftime("%Y-%m-%d")))
            cols = ["ACCESSION_NUMBER", "NAMEOFISSUER", "TITLEOFCLASS", "CUSIP", "VALUE", "SSHPRNAMT", "SSHPRNAMTTYPE", "PUTCALL"]

            def chunks():
                for ch in pd.read_csv(zf.open("INFOTABLE.tsv"), sep="\t", dtype=str, usecols=cols, chunksize=500_000):
                    ch = ch[ch["ACCESSION_NUMBER"].isin(per.keys()) & ch["PUTCALL"].isna() & (ch["SSHPRNAMTTYPE"] == "SH")]
                    n, v = pd.to_numeric(ch["SSHPRNAMT"], errors="coerce"), pd.to_numeric(ch["VALUE"], errors="coerce")
                    yield ch.assign(SSHPRNAMT=n, VALUE=v, px=v / n.where(n > 0), stichtag=ch["ACCESSION_NUMBER"].map(per))
            # Durchgang 1: typischer Preis je CUSIP (Median der Blockmediane). Viele Fonds melden Wert oder Stückzahl
            # falsch skaliert (z. B. AAPL zu 0,003 $); solche Zeilen zählen als Melder, nicht aber in Stückzahl/Wert.
            med = pd.concat([c.groupby("CUSIP")["px"].median() for c in chunks()]).groupby(level=0).median()
            parts = []
            for ch in chunks():
                rel = ch["px"] / ch["CUSIP"].map(med)
                ok = rel.between(0.5, 2.0)
                ch = ch.assign(SSHPRNAMT=ch["SSHPRNAMT"].where(ok, 0), VALUE=ch["VALUE"].where(ok, 0), fehler=(~ok).astype(int))
                parts.append(ch.groupby(["stichtag", "CUSIP"]).agg(
                    melder=("ACCESSION_NUMBER", "nunique"), stueck=("SSHPRNAMT", "sum"), wert=("VALUE", "sum"),
                    zeilen_verworfen=("fehler", "sum"), name=("NAMEOFISSUER", "first"), klasse=("TITLEOFCLASS", "first")))
    d = pd.concat(parts)
    # Ein Melder, dessen Zeilen über zwei Lese-Blöcke reichen, zählt dort doppelt (kleine Überzählung, ehrlich vermerkt).
    agg = d.groupby(level=[0, 1]).agg(melder=("melder", "sum"), stueck=("stueck", "sum"), wert=("wert", "sum"),
                                      zeilen_verworfen=("zeilen_verworfen", "sum"), name=("name", "first"),
                                      klasse=("klasse", "first"))
    return agg.reset_index().rename(columns={"CUSIP": "cusip"})


def _abbr(h: str, w: str) -> bool:
    """h ist Abkürzung von w: gleicher Anfangsbuchstabe, ≥ 3 Zeichen, Buchstaben in Reihenfolge (AMER→AMERICA, MATLS→MATERIALS)."""
    if len(h) < 3 or len(h) >= len(w) or h[0] != w[0]:
        return False
    it = iter(w)
    return all(c in it for c in h)


def _tok_match(want: set[str], have: set[str]) -> int:
    """0 = kein Treffer; sonst 1 + Zahl der exakt gleichen Wörter. Jedes Wort des Universums-Namens muss im
    Emittentennamen stehen, exakt oder abgekürzt (nur der Emittent kürzt ab, nicht umgekehrt: INTUIT ≠ INTUITIVE)."""
    if not all(w in have or any(_abbr(h, w) for h in have) for w in want):
        return 0
    return 1 + len(want & have)


def map_universe(q: pd.DataFrame, uni: pd.DataFrame) -> pd.DataFrame:
    k = q["klasse"].astype(str).str.upper()
    q = q[k.str.contains(r"COM|CL |CLASS|ORD|SHS|CAP STK|STOCK|ADR|ADS|EQUITY", regex=True)
          & ~k.str.contains(r"PFD|PREF|NOTE|DEP SH|WARRANT|RIGHT|UNIT|BOND|DEB|CNV|CALL|PUT", regex=True)]
    q = q[~q["name"].astype(str).str.upper().str.contains(r"\bPFD\b|PREFERRED|NON-CUMULATIVE", regex=True)]
    qt = [(r.cusip, tokens(r.name), r.name, r.melder, r.wert) for r in q.itertuples()]
    rows = []
    for u in uni.itertuples():
        want = tokens(u.name)
        if not want:
            continue
        # Gewinner: US-CUSIP vor SEDOL-Linie (00B…), dann mehr exakte Wörter (s. u.), dann die meisten Melder (die Hauptaktie hat fast immer die meisten)
        hits = [(not str(c).startswith("00B"), sc, m, w, c, n) for c, t, n, m, w in qt if (sc := _tok_match(want, t))]
        if hits:
            top_m = max(h[2] for h in hits)
            # mehr exakte Wörter zählen nur, wenn der Treffer nicht winzig ist (APPLIED MATERIALS mit 1 Melder vs.
            # APPLIED MATLS mit 3000) – sonst entscheidet die Zahl der Melder
            hits = [(us, sc if m >= 0.1 * top_m else 0, m, w, c, n) for us, sc, m, w, c, n in hits]
            _, _, m, w, c, n = max(hits)
            rows.append({"ticker": u.ticker, "name": u.name, "cusip": c, "emittent_13f": n, "melder_13f": m, "wert_13f": w})
    return pd.DataFrame(rows)


def cached_quarter(url: str) -> pd.DataFrame:
    """Verdichtung einer Quartals-ZIP; einmal geladen, liegt sie unter data/desk/13f/ (Dateiname aus der URL)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (url.rsplit("/", 1)[-1].replace(".zip", "") + ".csv.gz")
    if f.exists():
        return pd.read_csv(f, dtype={"cusip": str, "stichtag": str})
    q = read_quarter(url)
    q.to_csv(f, index=False)
    return q


def build(n_files: int = 3) -> dict:
    """Lädt die letzten `n_files` Dateien (je ≈ 3 Monate Einreichungen), fasst je Stichtag zusammen und vergleicht den
    jüngsten vollständigen Stichtag (≥ 80 % der Melder des größten) mit dem davor."""
    urls = dataset_urls(n_files)
    allq = pd.concat([cached_quarter(u) for u in urls])
    q = allq.groupby(["stichtag", "cusip"], as_index=False).agg(melder=("melder", "sum"), stueck=("stueck", "sum"),
                                                                wert=("wert", "sum"), verworfen=("zeilen_verworfen", "sum"),
                                                                name=("name", "first"), klasse=("klasse", "first"))
    size = allq.groupby("stichtag")["melder"].sum()
    full = sorted(size[size >= 0.8 * size.max()].index)
    cur_d, prev_d = full[-1], (full[-2] if len(full) > 1 else None)
    cur, prev = q[q["stichtag"] == cur_d], q[q["stichtag"] == prev_d]
    uni = pd.read_csv(ROOT / "desk" / "universe.csv", dtype=str).fillna("")
    uni = uni[(uni["markt"] == "US") & (uni["status"] == "aktiv")]
    m = map_universe(cur, uni)
    m.to_csv(DATA / "cusip_map.csv", index=False)
    rows = []
    for r in m.itertuples():
        c = cur[cur["cusip"] == r.cusip].iloc[0]
        row = {"ticker": r.ticker, "cusip": r.cusip, "stichtag": cur_d, "melder": int(c["melder"]),
               "stueck": float(c["stueck"]), "wert_usd": float(c["wert"]), "zeilen_verworfen": int(c["verworfen"])}
        p = prev[prev["cusip"] == r.cusip]
        if len(p):
            p = p.iloc[0]
            row.update({"stichtag_vorher": prev_d, "melder_vorher": int(p["melder"]),
                        "melder_veraenderung": int(c["melder"]) - int(p["melder"]),
                        "stueck_veraenderung_pct": round(100 * (float(c["stueck"]) / float(p["stueck"]) - 1), 2) if p["stueck"] else None})
            # Aktiensplit zwischen den Stichtagen verfälscht die Stückzahl → Hinweis statt stiller Zahl
            pc, pp = c["wert"] / c["stueck"] if c["stueck"] else None, p["wert"] / p["stueck"] if p["stueck"] else None
            # (Split: Preis je Aktie fällt stark UND Stückzahl steigt stark – ein Kursanstieg allein ist kein Split)
            sv = row["stueck_veraenderung_pct"]
            row["split_verdacht"] = bool(pc and pp and sv is not None and ((pp / pc > 1.8 and sv > 60) or (pc / pp > 1.8 and sv < -40)))
        rows.append(row)
    pd.DataFrame(rows).to_csv(DATA / "inst_13f.csv", index=False)
    return {"stichtage": {k: int(v) for k, v in size.items() if v > 100}, "aktuell": cur_d, "vorher": prev_d,
            "zugeordnet": len(m), "von": len(uni)}


def summary(path: Path = DATA / "inst_13f.csv") -> dict:
    if not path.exists():
        return {}
    d = pd.read_csv(path)
    return {r["ticker"]: {k: (None if pd.isna(v) else v) for k, v in r.items() if k != "ticker"} for r in d.to_dict("records")}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dateien", type=int, default=3)
    a = ap.parse_args(argv)
    print(build(a.dateien))


if __name__ == "__main__":
    main()
