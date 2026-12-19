"""Handy-Meldung für neue Desk-Ideen, Ampel-Wechsel und wichtige Depot-News (Nutzer 13.12.2026: „er soll mir nur die ideen aufs handy schicken, zum beispiel
aktie xy long short“). Nur veröffentlichte Desk-Ideen aus desk/signals.csv – keine Marktberichte, keine Schatteneinträge
(Short-Proben laufen nach KONZEPT-Nachtrag 13.12. (3) nur im Schattenbuch). Bereits gemeldete IDs stehen in
data/desk/push_gemeldet.csv, damit nichts doppelt kommt.

Erweitert 19.12.2026 (Nutzer-Entscheidung „Handy: Ampel-Wechsel, Depot-News“): zusätzlich
- **Ampel-Wechsel** der Quant-Ampel (desk/regime_log.csv, letzter gegen vorletzten Eintrag),
- **wichtige Depot-News** nur für Werte aus desk/depot_ticker.txt: neue Ergebnis-Pressemitteilung (SEC 8-K Ex. 99.1),
  Insider-**Kauf** (Form 4, Code P) und Zahlentermin morgen. Allgemeine Schlagzeilen bleiben in der App (zu viel Rauschen).
Weiterhin keine Markt-Zusammenfassungen. Höchstens MAX_DEPOT Depot-Meldungen je Lauf.

    python -m tools.desk_push              # Meldetexte drucken (eine Zeile je Meldung, leer = nichts Neues)
    python -m tools.desk_push --markieren  # dieselben IDs als gemeldet eintragen (erst NACH dem Senden)
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SIGNALS = ROOT / "desk" / "signals.csv"
GEMELDET = ROOT / "data" / "desk" / "push_gemeldet.csv"
REGIME = ROOT / "desk" / "regime_log.csv"
DEPOT = ROOT / "desk" / "depot_ticker.txt"
PM = ROOT / "data" / "desk" / "pressemitteilungen.csv"
FORM4 = ROOT / "data" / "desk" / "insider" / "form4.csv"
TERMINE = ROOT / "data" / "desk" / "termine.csv"
MAX_DEPOT = 5
FRISCH_TAGE = 3


def _gemeldet(path: Path = GEMELDET) -> set[str]:
    return set(pd.read_csv(path)["id"]) if path.exists() else set()


def text(r: dict) -> str:
    sh = str(r.get("direction", "")).lower() == "short"
    st, zi = float(r["stop_pct"]), float(r["target_pct"])
    t = (f"Neue Desk-Idee: {r['ticker']} {'SHORT' if sh else 'LONG'} ({r.get('name', '')}) · Stop {'+' if sh else '−'}{st * 100:.0f} % · "
         f"Ziel {'−' if sh else '+'}{zi * 100:.0f} % · max. {int(r['max_days'])} Tage")
    if sh:
        t += " · Umsetzung nur per Turbo Short, Hebel ≤ 10"
    return (t + f" · {r['id']} – nur Vorwärtstest, Details in der App")[:200]


def neue(signals: Path = SIGNALS, gemeldet: Path = GEMELDET) -> list[dict]:
    s = pd.read_csv(signals)
    s = s[s["direction"].str.lower().isin(["long", "short"])]
    g = _gemeldet(gemeldet)
    return [r for r in s.to_dict("records") if r["id"] not in g]


def ampel_meldung(regime: Path = REGIME) -> tuple[str, str] | None:
    """(id, text) wenn sich die Quant-Ampel zum letzten Eintrag geändert hat."""
    if not regime.exists():
        return None
    r = pd.read_csv(regime).dropna(subset=["ampel"])
    if len(r) < 2 or str(r["ampel"].iloc[-1]) == str(r["ampel"].iloc[-2]):
        return None
    a, b, x = str(r["ampel"].iloc[-2]).upper(), str(r["ampel"].iloc[-1]).upper(), r.iloc[-1]
    t = f"Markt-Ampel: {a} → {b} ({pd.Timestamp(x['datum']):%d.%m.}, VIX {x['vix']}, HY-Aufschlag {x['hy']})"
    if b == "ROT":
        t += " · bei ROT keine neuen Long-Ideen"
    return f"AMPEL-{x['datum']}", (t + " – Details in der App")[:200]


def _depot(depot: Path = DEPOT) -> dict[str, str]:
    if not depot.exists():
        return {}
    out = {}
    for z in depot.read_text(encoding="utf-8").splitlines():
        z = z.strip()
        if z and not z.startswith("#"):
            t, _, n = z.partition(";")
            out[t.strip()] = n.strip()
    return out


def depot_meldungen(now: pd.Timestamp | None = None, depot: Path = DEPOT, pm: Path = PM, form4: Path = FORM4,
                    termine: Path = TERMINE) -> list[tuple[str, str]]:
    """(id, text) wichtiger Ereignisse der Depot-Werte der letzten FRISCH_TAGE Tage (älteste zuerst)."""
    now = now if now is not None else pd.Timestamp.now(tz="UTC")
    seit = now - pd.Timedelta(days=FRISCH_TAGE)
    d = _depot(depot)
    if not d:
        return []
    out = []
    if pm.exists():
        p = pd.read_csv(pm)
        p = p[p["ticker"].isin(d)]
        p = p[pd.to_datetime(p["accepted_utc"], utc=True, errors="coerce") >= seit]
        for _, x in p.iterrows():
            yoy = f" · Umsatz {x['umsatz_yoy']:+.0f} % ggü. Vorjahr" if pd.notna(x.get("umsatz_yoy")) else ""
            out.append((str(x["accepted_utc"]), f"PM-{x['ticker']}-{x['accepted_utc']}",
                        f"Depot: {x['ticker']} ({d[x['ticker']] or x['ticker']}) Quartalszahlen veröffentlicht (SEC 8-K){yoy} – Akte in der App"))
    if form4.exists():
        f = pd.read_csv(form4, dtype={"code": str})
        f = f[f["ticker"].isin(d) & (f["code"] == "P")]
        f = f[pd.to_datetime(f["filed"], utc=True, errors="coerce") >= seit.normalize()]
        for _, x in f.iterrows():
            wert = f" für {x['value_usd'] / 1e6:.1f} Mio. $" if pd.notna(x.get("value_usd")) and x["value_usd"] > 0 else ""
            out.append((str(x["filed"]), f"INS-{x['accession']}-{x['insider']}",
                        f"Depot: {x['ticker']} Insider-Kauf – {x['insider']} ({x['role']}){wert}, gemeldet {pd.Timestamp(x['filed']):%d.%m.} (Form 4)"))
    if termine.exists():
        t = pd.read_csv(termine)
        morgen = (now.tz_convert("Europe/Berlin") + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
        t = t[t["ticker"].isin(d) & (t["datum"].astype(str) == morgen)]
        for _, x in t.drop_duplicates("ticker").iterrows():
            out.append((morgen, f"TERMIN-{x['ticker']}-{morgen}",
                        f"Depot: {x['ticker']} legt morgen ({pd.Timestamp(morgen):%d.%m.}, {x.get('zeit') or 'Zeit offen'}) Zahlen vor"))
    out.sort(key=lambda e: e[0])
    return [(i, t[:200]) for _, i, t in out]


def meldungen(signals: Path = SIGNALS, gemeldet: Path = GEMELDET, now: pd.Timestamp | None = None, **pfade) -> list[tuple[str, str]]:
    """Alle noch nicht gemeldeten Meldungen als (id, text): Ideen, Ampel-Wechsel, Depot-News (max. MAX_DEPOT)."""
    g = _gemeldet(gemeldet)
    out = [(r["id"], text(r)) for r in neue(signals, gemeldet)]
    a = ampel_meldung(pfade.get("regime", REGIME))
    if a and a[0] not in g:
        out.append(a)
    dep = [m for m in depot_meldungen(now, **{k: v for k, v in pfade.items() if k != "regime"}) if m[0] not in g]
    return out + dep[:MAX_DEPOT]


def markieren(ids: list[str], gemeldet: Path = GEMELDET) -> None:
    gemeldet.parent.mkdir(parents=True, exist_ok=True)
    neu = pd.DataFrame({"id": ids, "gemeldet_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")})
    neu.to_csv(gemeldet, mode="a", header=not gemeldet.exists(), index=False)


def main(argv=None) -> None:
    argv = argv if argv is not None else sys.argv[1:]
    rows = meldungen()
    if "--markieren" in argv:
        markieren([i for i, _ in rows])
        print(f"{len(rows)} markiert")
        return
    for _, t in rows:
        print(t)


if __name__ == "__main__":
    main()
