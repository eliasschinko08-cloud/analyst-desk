"""Akten-Entwurf aus vorhandenen Daten (12.12.2026) – für Universumswerte ohne Akte.

Füllt die Vorlage `desk/coverage/_VORLAGE.md` nur mit belegten Werten: SEC XBRL (`data/desk/fundamentals.csv`), letzte Ergebnis-Pressemitteilung
(`data/desk/pressemitteilungen.csv`: Kernsätze, Prognose-Richtung, Prognose-Wortlaut), Finnhub (Ist vs. Konsens, Empfehlungen, Bewertung,
Vergleichswerte), Radar (App-Daten) und nächster Termin (`desk_quant.next_earnings`). **These, Risiken und Bewertungsurteil bleiben „offen“** –
die schreibt ein Analyst; der Entwurf ist als solcher gekennzeichnet. Bestehende Akten werden nie überschrieben.

    python -m tools.desk_akte TICKER [TICKER …]     # Entwürfe anlegen
    python -m tools.desk_akte --fehlend [--n 20]    # für US-Werte ohne Akte (nach Radar-Rang)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COV = ROOT / "desk" / "coverage"
DATA = ROOT / "data" / "desk"


def _f(x, d=1, suf=""):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return "–"
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".") + suf


def _pct(x, d=1):
    return "–" if x is None or (isinstance(x, float) and pd.isna(x)) else f"{x * 100:+.{d}f} %".replace(".", ",")


def daten(tk: str) -> dict:
    from tools import desk_finnhub as F
    from tools import desk_quant as Q
    u = pd.read_csv(ROOT / "desk" / "universe.csv").set_index("ticker")
    out = {"ticker": tk, "name": u.loc[tk, "name"], "sektor": u.loc[tk, "sector"], "branche": u.loc[tk, "industry"]}
    fp = DATA / "fundamentals.csv"
    if fp.exists():
        f = pd.read_csv(fp).set_index("ticker")
        if tk in f.index:
            out["fund"] = f.loc[tk].to_dict()
    pp = DATA / "pressemitteilungen.csv"
    if pp.exists():
        p = pd.read_csv(pp)
        p = p[p["ticker"] == tk].sort_values("accepted_utc")
        if len(p):
            out["pm"] = p.iloc[-1].to_dict()
    out["fh"] = F.je_wert().get(tk, {})
    ap = ROOT / "app" / "desk" / "data.json"
    if ap.exists():
        d = json.loads(ap.read_text())
        q = d.get("quant", d)
        out["radar"] = next((x for x in q.get("radar", []) if x["ticker"] == tk), {})
    out["termin"] = Q.next_earnings().get(tk)
    out["luecke"] = sec_luecke(tk, (out.get("fund") or {}).get("quartal_ende"))
    return out


def sec_luecke(tk: str, quartal_ende=None, pfad: Path = DATA / "sec_luecken.csv") -> dict | None:
    """Neuestes Quartal aus `data/desk/sec_luecken.csv` (10-Q/6-K direkt gelesen, tools/desk_sec_luecken.py), wenn es jünger ist als das
    XBRL-Quartal in fundamentals.csv (19.12.2026). Rückgabe: {form, eingereicht, periode_ende, quelle_url, <kennzahl>: wert}."""
    if not pfad.exists():
        return None
    x = pd.read_csv(pfad)
    x = x[x["ticker"] == tk]
    if not len(x):
        return None
    pe = x["periode_ende"].max()
    if isinstance(quartal_ende, str) and quartal_ende and str(pe) <= quartal_ende:
        return None
    x = x[x["periode_ende"] == pe]
    out = {k: str(x.iloc[0][k]) for k in ("form", "eingereicht", "periode_ende", "quelle_url")}
    out.update({r["kennzahl"]: float(r["wert"]) for _, r in x.iterrows()})
    return out


def luecke_zeile(l: dict | None) -> str:
    """Eine Zeile für die Akte: neueres Quartal mit Quelle; Margen als eigene Rechnung."""
    if not l:
        return ""
    u, op = l.get("umsatz_q"), l.get("op_ergebnis_q")
    teile = [f"Umsatz {_f(u / 1e9 if u else None, 2, ' Mrd. $')}"]
    if op is not None:
        teile.append(f"op. Ergebnis {_f(op / 1e6, 1, ' Mio. $')}" + (f" (op. Marge {_pct(op / u).replace('+', '')}, eigene Rechnung)" if u else ""))
    if l.get("nettogewinn_q") is not None:
        teile.append(f"Nettogewinn {_f(l['nettogewinn_q'] / 1e6, 1, ' Mio. $')}")
    if l.get("op_cashflow_q") is not None:
        teile.append(f"op. Cashflow {_f(l['op_cashflow_q'] / 1e6, 1, ' Mio. $')}")
    return (f"\n**Neueres Quartal bis {l['periode_ende']}** direkt aus dem [{l['form']} vom {l['eingereicht']}]({l['quelle_url']}) "
            f"(tools/desk_sec_luecken): " + " · ".join(teile) + ". Die Tabelle oben zeigt noch das ältere XBRL-Quartal.\n")


def entwurf(tk: str, heute: str | None = None) -> str:
    heute = heute or pd.Timestamp.now().strftime("%Y-%m-%d")
    d = daten(tk)
    f, pm, fh, r, t = d.get("fund") or {}, d.get("pm") or {}, d.get("fh") or {}, d.get("radar") or {}, d.get("termin")
    g = lambda k: None if k not in f or pd.isna(f[k]) else float(f[k])
    fcf = (g("op_cashflow_q") - g("capex_q")) if g("op_cashflow_q") is not None and g("capex_q") is not None else None
    q4 = fh.get("quartale") or []
    ist = q4[-1]["actual"] if q4 else None
    hw = bool(fh.get("eps_heimwaehrung"))   # 18.12.2026: Finnhub-Beträge in Heimatwährung (TSM, NVO)
    eps_suf = " (Heimatwährung je Aktie)" if hw else " $"
    em, bw = fh.get("empfehlung"), fh.get("bewertung") or {}
    L = [f"# {tk} – {d['name']}  ({d['sektor']} · {d['branche']}) · zuletzt aktualisiert: {heute}", "",
         "> **Entwurf (automatisch, `tools/desk_akte.py`)** – nur belegte Daten; These, Risiken und Bewertungsurteil schreibt ein Analyst.", "",
         "## These (2–4 Sätze, falsifizierbar)", "offen (Entwurf).", "",
         "## Kennzahlen (letztes Quartal, Quelle)",
         "| Umsatz | Wachstum J/J | Bruttomarge | op. Marge | EPS (bereinigt) | FCF | Nettoverschuldung |", "|---|---|---|---|---|---|---|",
         f"| {_f(g('umsatz_q') / 1e9 if g('umsatz_q') else None, 2, ' Mrd. $')} ({f.get('quartal_ende') if isinstance(f.get('quartal_ende'), str) else 'keine SEC-XBRL-Daten'}) | {_pct(g('umsatz_yoy'))} | offen | "
         f"{_pct(g('op_marge')).replace('+', '') if g('op_marge') is not None else '–'} | "
         f"{_f(ist, 2, eps_suf) + ' (Finnhub-Ist)' if ist is not None else '–'}; GAAP {_f(g('eps_verwaessert_q'), 2, ' $')} | "
         f"{_f(fcf / 1e9 if fcf is not None else None, 2, ' Mrd. $')}{' (op. CF − Capex, eigene Rechnung)' if fcf is not None else ''} | offen |",
         ("**Achtung:** XBRL-Quartal (" + str(f.get("quartal_ende")) + ") ist älter als die letzte Pressemitteilung (" + str(pm.get("accepted_utc"))[:10]
          + ") – Tabelle zeigt das Vorquartal, Kernsätze unten das neue.\n" if f.get("quartal_ende") and isinstance(f.get("quartal_ende"), str) and pm.get("accepted_utc")
          and (pd.Timestamp(str(pm["accepted_utc"])[:10]) - pd.Timestamp(f["quartal_ende"])).days > 75 else "")
         + luecke_zeile(d.get("luecke"))
         + "Quellen: SEC XBRL companyfacts" + (f" (Abruf {f.get('abruf')})" if f.get("abruf") else "")
         + (f"; [Pressemitteilung {str(pm.get('accepted_utc'))[:10]}]({pm.get('ex99_url')})" if pm.get("ex99_url") else "") + "; Finnhub.", ""]
    if isinstance(pm.get("kernsaetze"), str):
        L += [f"Kernsätze (Wortlaut, gekürzt): „{pm['kernsaetze'][:500]}“", ""]
    L += ["## Ausblick / Guidance (Quelle, Datum)",
          f"Richtung laut Desk-Leser: {pm.get('prognose') or '–'}."
          + (f" Wortlaut: „{str(pm['prognose_zahlen'])[:500]}“" if isinstance(pm.get("prognose_zahlen"), str) and pm["prognose_zahlen"] else ""), "",
          "## Bewertung (KGV erw., EV/Umsatz, gegenüber Historie/Peers)",
          (f"Finnhub ({str(bw.get('abruf_utc', ''))[:10]}): KGV 12 M {_f(bw.get('kgv_ttm'))}, KGV erwartet {_f(bw.get('kgv_erwartet'))}, EV/EBITDA "
           f"{_f(bw.get('ev_ebitda'))}, EV/Umsatz {_f(bw.get('ev_umsatz'))}, Börsenwert {'– (Finnhub in Heimatwährung)' if bw.get('heimwaehrung') else _f(bw['boersenwert_mio'] / 1000 if bw.get('boersenwert_mio') else None) + ' Mrd. $'}, "
           f"Beta {_f(bw.get('beta'), 2)}. Vergleichswerte: {bw.get('vergleich') or '–'}. Urteil: offen.") if bw else "offen.", "",
          "## Katalysatoren & Termine (nächste Zahlen, Investorentag, Produkt, Regulierung)",
          (f"- Nächste Zahlen: {t['datum']} ({t['quelle']})" + (f", EPS-Konsens {_f(t.get('eps_konsens'), 2, eps_suf)}" if t.get("eps_konsens") is not None else "")) if t else "- offen", "",
          "## Flows (Insider, Kongress, Rückkauf, Leerverkaufsquote)",
          f"Aktienzahl {_pct(g('aktien_yoy'))} zum Vorjahr (XBRL)."
          + (f" Analysten (Finnhub, {em['monat']}): {em['kaufen']} Kaufen / {em['halten']} Halten / {em['verkaufen']} Verkaufen." if em else "")
          + (" Ist vs. Konsens: " + " / ".join(_f(x.get("surprisePercent"), 1, " %") for x in q4) + "." if q4 else ""), "",
          "## Technik (Trend 50/200, relative Stärke, Schlüsselmarken)",
          (f"Radar: Score {_f(r.get('score'), 2)} – {r.get('begruendung', '')}; Schluss {_f(r.get('schluss'), 2)} ({r.get('datum', '')}), ATR {_pct(r.get('atr_pct')).replace('+', '')}."
           if r else "offen."), "",
          "## Risiken / Invalidierung", "offen (Entwurf).", "",
          "## Desk-Historie (Ideen-IDs mit Ergebnis)", "Keine."]
    return "\n".join(L) + "\n"


def luecken_auffrischen(heute: str | None = None) -> list[str]:
    """Automatische Entwürfe (noch ohne Analysten-Text) für Werte mit neuerem SEC-Quartal neu schreiben. Akten mit Analysten-Arbeit
    werden nie überschrieben – dort nur Hinweis in der Rückgabe."""
    p = DATA / "sec_luecken.csv"
    if not p.exists():
        return []
    neu = []
    for tk in sorted(set(pd.read_csv(p)["ticker"])):
        a = COV / f"{tk}.md"
        if not a.exists():
            continue
        txt = a.read_text(encoding="utf-8")
        if "> **Entwurf (automatisch" not in txt or "Neueres Quartal bis" in txt:
            continue
        e = entwurf(tk, heute)
        if "Neueres Quartal bis" in e:
            a.write_text(e, encoding="utf-8")
            neu.append(tk)
    return neu


def anlegen(tickers: list[str], heute: str | None = None) -> list[str]:
    made = []
    for tk in tickers:
        p = COV / f"{tk}.md"
        if p.exists():
            continue
        p.write_text(entwurf(tk, heute), encoding="utf-8")
        made.append(tk)
    return made


def fehlend(n: int = 20) -> list[str]:
    u = pd.read_csv(ROOT / "desk" / "universe.csv")
    us = u[(u["markt"] == "US") & (u["status"] == "aktiv")]["ticker"].tolist()
    have = {p.stem for p in COV.glob("*.md")}
    ap = ROOT / "app" / "desk" / "data.json"
    sc = {}
    if ap.exists():
        d = json.loads(ap.read_text())
        sc = {x["ticker"]: x.get("score") or 0 for x in d.get("quant", d).get("radar", [])}
    return sorted([t for t in us if t not in have], key=lambda t: -sc.get(t, 0))[:n]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tickers", nargs="*")
    ap.add_argument("--fehlend", action="store_true")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--luecken", action="store_true", help="Entwürfe mit neuerem 10-Q/6-K-Quartal auffrischen")
    a = ap.parse_args()
    if a.luecken:
        print(luecken_auffrischen())
        raise SystemExit
    print(anlegen(fehlend(a.n) if a.fehlend else [t.upper() for t in a.tickers]))
