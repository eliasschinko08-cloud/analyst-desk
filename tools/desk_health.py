"""Gesundheit der geplanten Läufe (07.12.2026): Kommen die Läufe pünktlich im Repo an?

    python -m tools.desk_health          # Übersicht

Grundlage ist data/desk/laeufe.csv (jeder Tageslauf hängt eine Zeile an, tools/desk_daily). Eine Zeile entsteht im
Container des Laufs; im Repo kommt sie nur an, wenn der Lauf auch committet und gepusht hat. Fehlt sie, ist der Lauf
ausgefallen ODER sein Push misslang – beides soll auffallen.

Zeitplan wie die geplanten Aufgaben (HANDOFF 07.12.2026, Zeiten Berlin).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LAEUFE = ROOT / "data" / "desk" / "laeufe.csv"
TZ = "Europe/Berlin"
# Name, Wochentage (0 = Mo), Uhrzeit Berlin
PLAN = [("Aufbau", range(0, 7), (10, 47)), ("Tagesanalyse", range(0, 5), (13, 39)),
        ("Abendanalyse", range(0, 5), (22, 41)), ("Wochenbericht", [6], (17, 34))]
KULANZ = pd.Timedelta(hours=3)          # so lange darf ein Lauf dauern, bis er als ausgeblieben gilt


def art_von(ts_berlin: pd.Timestamp) -> str:
    """Zuordnung eines protokollierten Laufs zum Plan nach seiner Startzeit."""
    h, wd = ts_berlin.hour, ts_berlin.weekday()
    if wd == 6 and 15 <= h < 21:
        return "Wochenbericht"
    return "Aufbau" if h < 12 else "Tagesanalyse" if h < 18 else "Abendanalyse"


def letzte_soll(name: str, tage, hm, now: pd.Timestamp) -> pd.Timestamp | None:
    """Letzter geplanter Zeitpunkt, der mindestens KULANZ zurückliegt."""
    for d in range(0, 9):
        day = (now - pd.Timedelta(days=d)).normalize()
        if day.weekday() not in tage:
            continue
        t = day + pd.Timedelta(hours=hm[0], minutes=hm[1])
        if t + KULANZ <= now:
            return t
    return None


def status(laeufe: pd.DataFrame | None = None, now: pd.Timestamp | None = None, start_ab: str | None = None) -> dict:
    now = (now or pd.Timestamp.now(TZ)).tz_convert(TZ)
    if laeufe is None:
        laeufe = pd.read_csv(LAEUFE) if LAEUFE.exists() else pd.DataFrame(columns=["start_utc", "modus", "schritte_fehler"])
    d = laeufe.copy()
    # Startzeilen (seit 12.12.2026): mit Abschlusszeile gleicher Startzeit → weg; ohne → „abgebrochen“ (oder „läuft“ < 1 h)
    abgebrochen = pd.DataFrame(columns=d.columns)
    if "modus" in d and (d["modus"] == "online-start").any():
        st = d["modus"] == "online-start"
        fertig = set(d.loc[~st, "start_utc"])
        offen = d[st & ~d["start_utc"].isin(fertig)]
        abgebrochen = offen[pd.to_datetime(offen["start_utc"], utc=True) < now.tz_convert("UTC") - pd.Timedelta(hours=1)]
        d = d[~st].copy()
    d["t"] = pd.to_datetime(d["start_utc"], utc=True).dt.tz_convert(TZ)
    # Ausdrücklich angegebene Art (desk_daily --art) geht vor; sonst Zuordnung nach Uhrzeit (seit 10.12.2026)
    auto = d["t"].map(art_von)
    if "art" in d:
        expl = d["art"].astype(str).str.extract(r"^(Aufbau|Tagesanalyse|Abendanalyse|Wochenbericht)")[0]
        # 18.12.2026: Eine angegebene Art an einem Tag, an dem sie nicht geplant ist (z. B. „Tagesanalyse“ am Sonntag aus der
        # alten Uhrzeit-Zuordnung von desk_daily), zählt nach der Uhrzeit – sonst fehlt der Wochenbericht fälschlich.
        tage = {n: set(t) for n, t, _ in PLAN}
        passt = pd.Series([pd.isna(e) or d["t"].iloc[i].weekday() in tage.get(e, set()) for i, e in enumerate(expl)], index=d.index)
        d["plan"] = expl.where(expl.notna() & passt, auto)
    else:
        d["plan"] = auto
    beginn = pd.to_datetime(start_ab).tz_localize(TZ) if start_ab else (d["t"].min() if len(d) else now)
    rows = []
    for name, tage, hm in PLAN:
        soll = letzte_soll(name, tage, hm, now)
        mine = d[d["plan"] == name]
        last = mine["t"].max() if len(mine) else None
        if soll is None or soll < beginn - pd.Timedelta(hours=1):
            zustand = "noch nicht fällig"
        else:
            puenktlich = mine[(mine["t"] >= soll - pd.Timedelta(minutes=30)) & (mine["t"] <= soll + KULANZ)]
            spaeter = mine[mine["t"] > soll + KULANZ]
            ab = abgebrochen[abgebrochen["start_utc"].map(lambda x: art_von(pd.Timestamp(x).tz_convert(TZ)) == name
                                                          and soll - pd.Timedelta(minutes=30) <= pd.Timestamp(x).tz_convert(TZ) <= soll + KULANZ)] if len(abgebrochen) else abgebrochen
            if len(ab):
                zustand = ("abgebrochen, offline nachgeholt" if len(puenktlich) else "abgebrochen")
            elif len(puenktlich):
                fehl = int(puenktlich["schritte_fehler"].fillna(0).max())
                zustand = "ok" if fehl == 0 else f"ok, {fehl} Schritt(e) mit Fehler"
            elif len(spaeter):      # Lauf kam, aber erst nach der Kulanz (Ausfall + Nachholung, z. B. 09.12.2026)
                zustand = f"verspätet (nachgeholt {spaeter['t'].min().strftime('%d.%m. %H:%M')})"
            else:
                zustand = "fehlt"
        rows.append({"lauf": name, "soll": soll.strftime("%d.%m. %H:%M") if soll is not None else None,
                     "letzter": last.strftime("%d.%m. %H:%M") if last is not None else None, "zustand": zustand})
    gesamt = ("rot" if any(r["zustand"] in ("fehlt", "abgebrochen") for r in rows)
              else "gelb" if any(k in r["zustand"] for r in rows for k in ("Fehler", "verspätet", "abgebrochen")) else "grün")
    return {"gesamt": gesamt, "laeufe": rows, "stand": now.strftime("%d.%m.%Y %H:%M"),
            "letzte": d.sort_values("t").tail(12).drop(columns=["t"]).astype(object).where(lambda x: x.notna(), None).to_dict("records")}


def main(argv=None):
    s = status()
    print(f"Gesamt: {s['gesamt']} (Stand {s['stand']})")
    for r in s["laeufe"]:
        print(f"- {r['lauf']}: soll {r['soll']}, zuletzt im Repo {r['letzter']} → {r['zustand']}")


if __name__ == "__main__":
    main()
