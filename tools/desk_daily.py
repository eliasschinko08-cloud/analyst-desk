"""Tageslauf des Desks in einem Befehl (06.12.2026) – für Tages-/Abend-/Aufbau-Sitzungen.

    python -m tools.desk_daily            # Daten holen, Radar-Protokoll, Auswertung, Quant-Bericht, App-Daten
    python -m tools.desk_daily --offline  # ohne Netz (nur rechnen und App-Daten bauen)

Schritte (jeder für sich; ein Fehler stoppt die anderen nicht):
1. Freie Quellen (tools/desk_sources): Kurse aus Yahoo täglich (seit 06.12.2026 spät, Alpha Vantage nur Ersatz), FRED-Makro täglich, SEC Form 4 täglich (inkrementell), SEC-Quartalszahlen,
   wenn älter als 7 Tage.
2. Radar-Protokoll (tools/desk_quant.radar_snapshot): höchstens ein Eintrag je Tag, nur anhängen.
   Quant-Ampel → desk/regime_log.csv (einmal je Tag), Daten-Schnappschuss → data/desk/snapshots/, Datenqualität →
   docs/desk/datenqualitaet.md, vertiefte Auswertung → docs/desk/statistik.md (seit 06.12.2026).
3. Auswertung → docs/desk/auswertung.md, Quant-Bericht → docs/desk/quant.md, App-Daten → app/desk/data.json.
4. Abrufplan für Alpha-Vantage-Kurse ausgeben (die Sitzung ruft sie über das AV-Werkzeug ab und spielt sie mit
   `python -m tools.desk_data ingest` ein; danach diesen Lauf mit --offline wiederholen).
Danach: `python -m tools.desk_check`, committen, pushen, App veröffentlichen (FIRMA §2b).
"""
from __future__ import annotations

import argparse
import contextlib
import io
import time
from pathlib import Path

import json

from tools import desk_app, desk_backtest, desk_paper, desk_data, desk_dq, desk_eval, desk_instruments, desk_quant, desk_snapshot, desk_sources, desk_stats

ROOT = Path(__file__).resolve().parents[1]


def step(name, f):
    t = time.time()
    try:
        r = f()
        print(f"✓ {name} ({time.time() - t:.0f} s){': ' + str(r) if r not in (None, '') else ''}")
    except Exception as e:  # nichts blockiert den Rest
        print(f"✗ {name}: {str(e)[:200]}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--no-radar", action="store_true", help="kein Eintrag ins Radar-Protokoll")
    a = ap.parse_args(argv)
    if not a.offline:
        step("FRED-Makro", lambda: sum(1 for v in desk_sources.fetch_macro().values() if v[0] != "fehler"))
        step("Kurse (Yahoo, 1 Monat, nur neue Tage)", lambda: sum(1 for v in desk_sources.fetch_prices(rng="1mo").values()
                                                               if str(v).startswith("+")))
        step("SEC Form 4", lambda: {k: v for k, v in desk_sources.fetch_insider().items() if k != "je_ticker"})
        step("SEC 8-K Ergebnismeldungen", lambda: sum(v for v in desk_sources.fetch_earnings_8k().values() if isinstance(v, int)))
        step("Insider-Einstufung (Routine/opportunistisch)", lambda: len(desk_sources.classify_insiders()))
        step("Indizes (Yahoo, nur Indikatoren)", lambda: desk_instruments.fetch_indices(rng="1mo"))
        fp = ROOT / "data" / "desk" / "fundamentals.csv"
        if not fp.exists() or time.time() - fp.stat().st_mtime > 7 * 86400:
            step("SEC-Quartalszahlen", lambda: len(desk_sources.fetch_fundamentals()))
    if not a.no_radar:
        step("Radar-Protokoll", lambda: desk_quant.radar_snapshot() or "kein neuer Eintrag")
        step("Papierdepot: Tagesidee (simulierter Kauf, kein Geld)", lambda: desk_paper.propose())
    def regime():
        spy = desk_eval.load_prices(ROOT / "data" / "desk" / "prices" / "SPY.csv")
        r = desk_quant.macro_regime(spy=spy)
        return f"{r['ampel']} ({'eingetragen' if desk_stats.log_regime(r) else 'heute schon eingetragen'})"
    step("Quant-Ampel ins Marktlage-Protokoll", regime)
    step("Daten-Schnappschuss", desk_snapshot.write)
    step("Datenqualität", lambda: (ROOT / "docs" / "desk" / "datenqualitaet.md").write_text(desk_dq.report() + "\n",
                                                                                         encoding="utf-8") and None)
    def quiet(f):
        with contextlib.redirect_stdout(io.StringIO()):
            return f()
    step("Auswertung", lambda: quiet(lambda: desk_eval.main(["--out", str(ROOT / "docs" / "desk" / "auswertung.md")])))
    step("Quant-Bericht", lambda: (ROOT / "docs" / "desk" / "quant.md").write_text(desk_quant.report() + "\n",
                                                                                  encoding="utf-8") and None)
    step("Vertiefte Auswertung", lambda: (ROOT / "docs" / "desk" / "statistik.md").write_text(desk_stats.report() + "\n",
                                                                                           encoding="utf-8") and None)
    def backtests():
        bj = desk_backtest.OUT_JSON
        alt = json.loads(bj.read_text()).get("erstellt", "") if bj.exists() else ""
        if alt and time.time() - time.mktime(time.strptime(alt[:10], "%Y-%m-%d")) < 7 * 86400:
            return f"aktuell (Lauf {alt})"
        if not a.offline:
            desk_backtest.fetch_history(rng="3mo")       # nur neue Tage anhängen
        desk_backtest.main([])
        return "neu gerechnet (wöchentlich)"
    step("Backtest-Labor (wöchentlich)", backtests)
    step("App-Daten", desk_app.main)
    print(f"\nAlpha Vantage heute: {desk_data.calls_today()} Abrufe protokolliert (nur noch Ersatz, wenn Yahoo ausfällt). "
          "Werte ohne aktuelle Kurse:")
    for t, why in desk_data.plan(8):
        print(f"- {t}: {why}")


if __name__ == "__main__":
    main()
