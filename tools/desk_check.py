"""Compliance-Prüfung Analyst-Desk (docs/desk/KONZEPT.md, FIRMA.md) – muss vor jedem Push neuer Ideen grün sein.

    python -m tools.desk_check [--signals desk/signals.csv] [--no-git]

Prüft:
1. Schema/Werte je Zeile (Spalten, eindeutige ID, ISO-Zeit, direction, Stop 1–20 %, Ziel 2–50 %, Ziel ≥ 1,2 × Stop,
   max_days 5–30, conviction 1–3, category erlaubt, Ticker im Universum; Universum-Spalten markt/status:
   nur Werte mit status „aktiv“ in einem freigegebenen Markt – FREIGEGEBENE_MAERKTE, siehe KONZEPT-Nachträge 05.12. 10:55 und 10:57).
2. Nur Anhängen: jede frühere Git-Fassung von signals.csv ist ein Präfix der nächsten (keine Zeile geändert/gelöscht).
3. Limits zum Veröffentlichungszeitpunkt jeder neuen Idee: ≤ 10 gleichzeitig „frisch“ offene Ideen (vereinfachend:
   veröffentlicht innerhalb der letzten max_days Handelstage ≈ 1,45 × max_days Kalendertage) und ≤ 3 je Sektor;
   ≤ 3 Ideen je Veröffentlichungstag; kein Ticker doppelt offen.
Rückgabe 0 = ok, 1 = Verstöße (werden aufgelistet).
"""
from __future__ import annotations

import argparse
import io
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COLS = ["id", "published_utc", "ticker", "name", "direction", "stop_pct", "target_pct", "max_days", "conviction",
        "category", "thesis", "sources"]
CATS = {"earnings", "news", "macro", "flow", "other"}
# Märkte, für die Einstieg/Kosten/Vergleichsmaßstab in tools.desk_eval festgelegt sind (KONZEPT-Nachträge 05.12. 10:55 und 10:57).
# Erweiterung nur zusammen mit dem Auswertungs-Nachtrag (FIRMA-Aufbauplan „Auswertung für Nicht-US-Märkte“).
FREIGEGEBENE_MAERKTE = {"US", "XETRA", "EU", "KRYPTO-ETP", "EUROPA"}   # EUROPA seit 13.12.2026 (Nutzer, Nachtrag 13.12. (4))
SCALABLE_PFLICHT_AB = "2026-12-14"
SHORT_FREI_AB = "2026-12-14"         # Nutzer 13.12.2026: „nehme short ideen jetzt auch auf“ (KONZEPT-Nachtrag 13.12. (5))   # Nutzer 13.12.2026: „es muss auf Scalable handelbar sein“ – gilt für Ideen ab diesem Tag   # KRYPTO-ETP seit 12.12.2026 (Nutzer-Freigabe, KONZEPT-Nachtrag 12.12.)


def _scalable(path: Path | None = None) -> dict:
    """Status je Ticker aus desk/scalable_handelbarkeit.csv („bestätigt“ / „nicht handelbar“)."""
    p = path or Path(__file__).resolve().parents[1] / "desk" / "scalable_handelbarkeit.csv"
    try:
        d = pd.read_csv(p, dtype=str).fillna("")
        return dict(zip(d["ticker"], d["status"]))
    except Exception:
        return {}


def check_rows(sig: pd.DataFrame, universe: pd.DataFrame, short_erlaubt: bool = False) -> list[str]:
    err = []
    if list(sig.columns) != COLS:
        return [f"Spalten falsch: {list(sig.columns)}"]
    if sig["id"].duplicated().any():
        err.append(f"doppelte IDs: {sig.loc[sig['id'].duplicated(), 'id'].tolist()}")
    known = set(universe["ticker"])
    markt = dict(zip(universe["ticker"], universe["markt"])) if "markt" in universe else {}
    status = dict(zip(universe["ticker"], universe["status"])) if "status" in universe else {}
    scal = _scalable()
    for _, r in sig.iterrows():
        p = f"{r['id']}:"
        try:
            pd.Timestamp(r["published_utc"])
        except Exception:
            err.append(f"{p} Zeit ungültig")
        if r["direction"] not in ("long", "short"):
            err.append(f"{p} direction {r['direction']}")
        if (r["direction"] == "short" and not short_erlaubt
                and str(r.get("published_utc", ""))[:10] < SHORT_FREI_AB):   # 13.12. (3) Schattenbuch, ab 14.12. frei (Nachtrag (5))
            err.append(f"{p} Short-Idee in signals.csv – vorerst nur als Short-Probe in shadow.csv erlaubt (KONZEPT 13.12.2026 (3))")
        s, t, m, c = float(r["stop_pct"]), float(r["target_pct"]), int(r["max_days"]), int(r["conviction"])
        if not 0.01 <= s <= 0.20:
            err.append(f"{p} Stop {s} außerhalb 1–20 %")
        if not 0.02 <= t <= 0.50:
            err.append(f"{p} Ziel {t} außerhalb 2–50 %")
        if t < 1.2 * s:
            err.append(f"{p} Ziel < 1,2 × Stop")
        if not 5 <= m <= 30:
            err.append(f"{p} max_days {m} außerhalb 5–30")
        if c not in (1, 2, 3):
            err.append(f"{p} conviction {c}")
        if r["category"] not in CATS:
            err.append(f"{p} Kategorie {r['category']}")
        if r["ticker"] not in known:
            err.append(f"{p} Ticker {r['ticker']} nicht in desk/universe.csv (erst ins Universum aufnehmen)")
        else:
            if markt and markt[r["ticker"]] not in FREIGEGEBENE_MAERKTE:
                err.append(f"{p} Markt {markt[r['ticker']]} noch nicht für Ideen freigegeben (Auswertung fehlt)")
            if status and status[r["ticker"]] != "aktiv":
                err.append(f"{p} {r['ticker']} hat Universum-Status „{status[r['ticker']]}“ (nur „aktiv“ erlaubt)")
            sc = scal.get(r["ticker"], "")
            if str(r.get("published_utc", ""))[:10] >= SCALABLE_PFLICHT_AB:
                if sc == "nicht handelbar" or (markt and markt[r["ticker"]] == "EUROPA" and sc != "bestätigt"):
                    err.append(f"{p} {r['ticker']} bei Scalable nicht als handelbar bestätigt "
                               f"(desk/scalable_handelbarkeit.csv: „{sc or 'kein Eintrag'}“)")
    return err


def check_limits(sig: pd.DataFrame, universe: pd.DataFrame) -> list[str]:
    err = []
    sec = dict(zip(universe["ticker"], universe["sector"]))
    sig = sig.assign(t=pd.to_datetime(sig["published_utc"], utc=True)).sort_values("t")
    for i, r in sig.iterrows():
        prev = sig[sig["t"] < r["t"]]
        alive = prev[prev["t"] + pd.to_timedelta(prev["max_days"] * 1.45, unit="D") > r["t"]]
        alive = alive[alive["direction"].isin(["long", "short"])]
        if len(alive) >= 10:
            err.append(f"{r['id']}: bereits {len(alive)} offene Ideen (max. 10)")
        if (alive["ticker"] == r["ticker"]).any():
            err.append(f"{r['id']}: {r['ticker']} ist bereits offen")
        same = sum(sec.get(x) == sec.get(r["ticker"]) for x in alive["ticker"])
        if same >= 3:
            err.append(f"{r['id']}: Sektor {sec.get(r['ticker'])} hat schon {same} offene Ideen (max. 3)")
    day = sig["t"].dt.tz_convert("Europe/Berlin").dt.date
    for d, n in day.value_counts().items():
        if n > 3:
            err.append(f"{d}: {n} Ideen an einem Tag (max. 3)")
    return err


def check_append_only(path: Path) -> list[str]:
    rel = path.resolve().relative_to(ROOT)
    try:
        revs = subprocess.run(["git", "-C", str(ROOT), "log", "--format=%H", "--reverse", "--", str(rel)],
                              capture_output=True, text=True, check=True).stdout.split()
    except Exception as e:  # kein Git verfügbar
        return [f"Git-Prüfung nicht möglich: {e}"]
    versions = []
    for h in revs:
        out = subprocess.run(["git", "-C", str(ROOT), "show", f"{h}:{rel}"], capture_output=True, text=True)
        if out.returncode == 0:
            versions.append((h[:8], out.stdout))
    versions.append(("Arbeitskopie", path.read_text(encoding="utf-8")))
    err = []
    for (h0, a), (h1, b) in zip(versions, versions[1:]):
        la, lb = a.strip("\n").splitlines(), b.strip("\n").splitlines()
        if lb[: len(la)] != la:
            err.append(f"Nur-Anhängen verletzt zwischen {h0} und {h1}")
    return err


FORECAST_FROM = pd.Timestamp("2026-12-05T10:30:00Z")   # KONZEPT-Nachtrag 05.12.: ab hier Prognose Pflicht


def check_forecasts(sig: pd.DataFrame, fc: pd.DataFrame) -> list[str]:
    err = []
    if list(fc.columns) != ["id", "p_target"]:
        return [f"forecasts.csv Spalten falsch: {list(fc.columns)}"]
    unknown = set(fc["id"]) - set(sig["id"])
    if unknown:
        err.append(f"Prognosen ohne Idee: {sorted(unknown)}")
    bad = fc[(fc["p_target"] < 0.05) | (fc["p_target"] > 0.95)]
    if len(bad):
        err.append(f"p_target außerhalb 0,05–0,95: {bad['id'].tolist()}")
    need = sig[pd.to_datetime(sig["published_utc"], utc=True) >= FORECAST_FROM]["id"]
    missing = sorted(set(need) - set(fc["id"]))
    if missing:
        err.append(f"Ideen ohne Prognose p_target: {missing}")
    return err


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--signals", default=str(ROOT / "desk" / "signals.csv"))
    ap.add_argument("--universe", default=str(ROOT / "desk" / "universe.csv"))
    ap.add_argument("--no-git", action="store_true")
    a = ap.parse_args(argv)
    p = Path(a.signals)
    sig = pd.read_csv(io.StringIO(p.read_text(encoding="utf-8")))
    uni = pd.read_csv(a.universe)
    err = check_rows(sig, uni)
    if not err:
        err += check_limits(sig, uni)
    fpath = p.parent / "forecasts.csv"
    if fpath.exists():
        err += check_forecasts(sig, pd.read_csv(fpath))
    spath = p.parent / "shadow.csv"
    if spath.exists():
        sh = pd.read_csv(spath)
        if len(sh):
            err += [f"Schatten {e}" for e in check_rows(sh, pd.DataFrame({"ticker": sh["ticker"]}), short_erlaubt=True)]
    rpath = p.parent / "radar_log.csv"
    if rpath.exists():
        rl = pd.read_csv(rpath)
        if list(rl.columns) != COLS:
            err.append(f"radar_log.csv Spalten falsch: {list(rl.columns)}")
        elif rl["id"].duplicated().any():
            err.append("radar_log.csv: doppelte IDs")
    gpath = p.parent / "regime_log.csv"     # Marktlage-Protokoll (06.12.2026): ein Eintrag je Tag, nur anhängen
    if gpath.exists():
        gl = pd.read_csv(gpath)
        if gl["datum"].duplicated().any():
            err.append("regime_log.csv: Tag doppelt")
    ppath = p.parent / "papier.csv"                                    # Papierdepot (KONZEPT-Nachtrag 07.12.2026)
    if ppath.exists() and ppath.stat().st_size:
        pp = pd.read_csv(ppath)
        if pp["id"].duplicated().any():
            err.append("papier.csv: doppelte IDs")
        if pp["id"].str[:10].duplicated().any():
            err.append("papier.csv: mehr als eine Tagesidee an einem Tag")
        bad = pp[(pp["stop_pct"] <= 0) | (pp["stop_pct"] > 0.2) | (pp["target_pct"] <= 0) | (pp["direction"] != "long")]
        if len(bad):
            err.append(f"papier.csv: ungültige Zeilen {bad['id'].tolist()}")
    vpath = p.parent / "backtest_varianten.csv"                        # Varianten-Zähler Backtests (07.12.2026)
    seen = p.parent.parent / "data" / "desk" / "feed_gesehen.csv"      # erster Abruf je Meldung (07.12.2026)
    cbs = p.parent.parent / "data" / "desk" / "notenbank_gesehen.csv"  # Fed/EZB (07.12.2026)
    axs = p.parent.parent / "data" / "desk" / "arxiv_gesehen.csv"      # arXiv (07.12.2026)
    lfs = p.parent.parent / "data" / "desk" / "laeufe.csv"             # Gesundheitsprotokoll der Läufe (07.12.2026)
    kor = p.parent.parent / "data" / "desk" / "kurs_korrekturen.csv"   # Kurskorrekturen (10.12.2026)
    abg = p.parent.parent / "data" / "desk" / "kurs_abgelehnt.csv"     # abgewiesene Ersatzkerzen (10.12.2026)
    ipo = p.parent.parent / "data" / "desk" / "boersengaenge.csv"      # Börsengänge (10.12.2026)
    sco = p.parent / "scout_log.csv"                                   # Scout-Protokoll (10.12.2026)
    b9s = p.parent.parent / "data" / "desk" / "b9_signale.csv"         # B9-Vorwärtsmessung (12.12.2026)
    gpl = p.parent.parent / "data" / "desk" / "gegenprobe_log.csv"     # edgartools-Gegenprobe (12.12.2026)
    if sco.exists():
        sl = pd.read_csv(sco)
        from tools.desk_scout import LOG_COLS
        if list(sl.columns) != LOG_COLS:
            err.append(f"scout_log.csv Spalten falsch: {list(sl.columns)}")
        elif sl["id"].duplicated().any():
            err.append("scout_log.csv: doppelte IDs")
    if not a.no_git:
        for f in (p, fpath, spath, rpath, gpath, vpath, seen, ppath, cbs, axs, lfs, kor, abg, ipo, sco, b9s, gpl):
            if f.exists():
                err += check_append_only(f)
    if err:
        print("COMPLIANCE: VERSTÖSSE\n- " + "\n- ".join(err))
        return 1
    print(f"COMPLIANCE: ok ({len(sig)} Ideen)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
