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
   Seit 07.12.2026 zusätzlich (nur Information): 8-K-Pressemitteilungen lesen (tools/desk_8k), Geopolitik GPR + GDELT
   (tools/desk_geo), Fed/EZB-Mitteilungen + arXiv (tools/desk_cb), FINRA-Leerverkaufsvolumen (tools/desk_finra),
   13F-Institutionen monatlich (tools/desk_13f).
4. Abrufplan für Alpha-Vantage-Kurse ausgeben (die Sitzung ruft sie über das AV-Werkzeug ab und spielt sie mit
   `python -m tools.desk_data ingest` ein; danach diesen Lauf mit --offline wiederholen).
Jeder Lauf hängt eine Zeile an data/desk/laeufe.csv an (Gesundheitsprotokoll, seit 07.12.2026; App → Daten/Heute).
Danach: `python -m tools.desk_check`, committen, pushen, App veröffentlichen (FIRMA §2b).
"""
from __future__ import annotations

import argparse
import contextlib
import io
import time
from pathlib import Path

import json

from tools import desk_13f, desk_8k, desk_av, desk_termine, desk_cb, desk_finra, desk_geo, desk_app, desk_backtest, desk_paper, desk_data, desk_dq, desk_eval, desk_instruments, desk_quant, desk_snapshot, desk_sources, desk_stats

ROOT = Path(__file__).resolve().parents[1]


ERGEBNIS: list[tuple[str, bool, str]] = []          # (Schritt, ok, Fehlertext) des laufenden Tageslaufs
LAEUFE = ROOT / "data" / "desk" / "laeufe.csv"


def step(name, f):
    t = time.time()
    try:
        r = f()
        print(f"✓ {name} ({time.time() - t:.0f} s){': ' + str(r) if r not in (None, '') else ''}")
        ERGEBNIS.append((name, True, ""))
    except Exception as e:  # nichts blockiert den Rest
        print(f"✗ {name}: {str(e)[:200]}")
        ERGEBNIS.append((name, False, str(e)[:120]))


def parallel(gruppen) -> None:
    """Gruppen von Schritten gleichzeitig ausführen (je Gruppe ein Faden); Fehler bleiben in step() gefangen."""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=len(gruppen)) as ex:
        for f in [ex.submit(g) for g in gruppen]:
            try:
                f.result()
            except Exception as e:                    # sollte nicht vorkommen (step fängt), aber nichts blockiert den Rest
                print(f"✗ Gruppe: {str(e)[:200]}")
                ERGEBNIS.append(("Gruppe", False, str(e)[:120]))


def lauf_art(now_berlin) -> str:
    """Welcher geplante Lauf das vermutlich ist (nach Uhrzeit Berlin); nur zur Anzeige."""
    from tools.desk_health import art_von   # 18.12.2026: gleiche Zuordnung wie die Gesundheitsprüfung (So 15–21 Uhr = Wochenbericht)
    return art_von(now_berlin)


def log_start(start_utc: str, art: str | None = None, path: Path = LAEUFE) -> dict:
    """Startzeile (seit 12.12.2026): Am 11.12. brach der Abendlauf nach ≈ 30 min ab – das Protokoll zeigte nur den späteren
    Offline-Lauf als „ok“. Jetzt steht beim Start eine Zeile mit `ende_utc` leer und modus „online-start“; kommt keine
    Abschlusszeile mit derselben Startzeit, meldet desk_health den Lauf als „abgebrochen“."""
    import csv
    import pandas as pd
    now = pd.Timestamp.now("UTC")
    row = {"start_utc": start_utc, "ende_utc": "", "art": art or lauf_art(now.tz_convert("Europe/Berlin")),
           "modus": "online-start", "schritte_ok": "", "schritte_fehler": "", "fehler": ""}
    new = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)
    return row


def log_lauf(start_utc: str, offline: bool, art: str | None = None, path: Path = LAEUFE) -> dict:
    """Gesundheitsprotokoll (07.12.2026): eine Zeile je Tageslauf, nur anhängen. Die App zeigt daraus, ob die
    geplanten Läufe pünktlich kommen – fehlt ein Lauf im Repo, ist er entweder ausgefallen oder sein Push misslang."""
    import csv
    import pandas as pd
    now = pd.Timestamp.now("UTC")
    row = {"start_utc": start_utc, "ende_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "art": art or lauf_art(now.tz_convert("Europe/Berlin")), "modus": "offline" if offline else "online",
           "schritte_ok": sum(1 for _, ok, _ in ERGEBNIS if ok), "schritte_fehler": sum(1 for _, ok, _ in ERGEBNIS if not ok),
           "fehler": " | ".join(f"{n}: {e}" for n, ok, e in ERGEBNIS if not ok)[:600]}
    new = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)
    return row


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--no-radar", action="store_true", help="kein Eintrag ins Radar-Protokoll")
    ap.add_argument("--art", help="Name des Laufs fürs Gesundheitsprotokoll (sonst nach Uhrzeit)")
    ap.add_argument("--kein-protokoll", action="store_true", help="keinen Eintrag in data/desk/laeufe.csv")
    ap.add_argument("--scout", action="store_true", help="Scout-Daten auch in der Tagesanalyse holen")
    ap.add_argument("--ohne-scout", action="store_true", help="Scout-Daten nicht holen")
    a = ap.parse_args(argv)
    ERGEBNIS.clear()
    start = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    if not a.offline and not a.kein_protokoll:
        log_start(start, a.art)
    if not a.offline:
        # seit 12.12.2026: drei unabhängige Gruppen parallel (Yahoo | SEC | übrige Quellen) – spart Minuten je Lauf.
        # Innerhalb einer Gruppe bleibt die Reihenfolge (Abhängigkeiten, Abruf-Grenzen je Host: SEC ≤ 10/s).
        def g_yahoo():
            step("Kurse (Yahoo, 1 Monat, nur neue Tage)", lambda: sum(1 for v in desk_sources.fetch_prices(rng="1mo").values()
                                                                   if str(v).startswith("+")))
            # seit 12.12.2026: fehlende/veraltete Tage gezielt nachladen statt still überspringen (desk_luecken)
            step("Kurslücken nachladen (höchstens 5 min)", lambda: (lambda r: {k: v for k, v in r.items() if k != "abruf"})(
                __import__("tools.desk_luecken", fromlist=["nachladen"]).nachladen()))
            step("Indizes (Yahoo, nur Indikatoren)", lambda: desk_instruments.fetch_indices(rng="1mo"))
            step("Weltmärkte (Yahoo: Indizes, Devisen, Rohstoffe, Renditen, Krypto)", lambda: (lambda st: sum(1 for v in st.values() if isinstance(v, int)))(__import__("tools.desk_welt", fromlist=["laden"]).laden(rng="1mo")))   # 13.12.2026

        def g_sec():
            step("SEC Form 4", lambda: {k: v for k, v in desk_sources.fetch_insider().items() if k != "je_ticker"})
            step("SEC 8-K Ergebnismeldungen", lambda: sum(v for v in desk_sources.fetch_earnings_8k().values() if isinstance(v, int)))
            step("SEC 6-K Ergebnismeldungen Europa (SAP, FME, Qiagen)", desk_sources.fetch_earnings_6k)
            step("SEC Fails-to-Deliver (zweimal im Monat neu)", lambda: __import__("tools.desk_ftd", fromlist=["laden"]).laden(n=2))   # 13.12.2026
            step("SEC 424B4: neue Börsengänge", lambda: (lambda m: {**m.fetch(), "kurstage": m.kurse_laden()})(__import__("tools.desk_ipo", fromlist=["fetch"])))
            step("Insider-Einstufung (Routine/opportunistisch)", lambda: len(desk_sources.classify_insiders()))
            # seit 12.12.2026: Übernahme-Formulare (425, Fusions-Vollmacht, Übernahmeangebot, S-4) im Universum – Ziel → Status „pruefen“
            step("Übernahme-Wächter (SEC 425/14A/TO/S-4)", lambda: __import__("tools.desk_uebernahmen", fromlist=["pruefen"]).pruefen()["werte_mit_treffern"])
            # Zusatzquellen (07.12.2026, nur Information – keine Regeländerung, KONZEPT-Nachtrag 07.12.2026)
            step("8-K Pressemitteilungen lesen (Umsatz, EPS, Prognose)", lambda: desk_8k.fetch())
            ip = ROOT / "data" / "desk" / "inst_13f.csv"
            if not ip.exists() or time.time() - ip.stat().st_mtime > 30 * 86400:
                step("SEC 13F Institutionen (monatlich geprüft)", desk_13f.build)
            fp = ROOT / "data" / "desk" / "fundamentals.csv"
            if not fp.exists() or time.time() - fp.stat().st_mtime > 7 * 86400:
                step("SEC-Quartalszahlen", lambda: len(desk_sources.fetch_fundamentals()))
            lp = ROOT / "data" / "desk" / "sec_luecken.csv"   # 19.12.2026: 10-Q vor companyfacts, 6-K-Tabellen (≈ 3 min)
            if not lp.exists() or time.time() - lp.stat().st_mtime > 3 * 86400:
                step("SEC-Lücken (10-Q direkt, 6-K-Ergebnistabellen)", lambda: (lambda r: {k: v for k, v in r.items() if not isinstance(v, (list, dict))})(
                    __import__("tools.desk_sec_luecken", fromlist=["run"]).run()))

        def g_rest():
            step("FRED-Makro", lambda: sum(1 for v in desk_sources.fetch_macro().values() if v[0] != "fehler"))
            step("US-Zinskurve 1 M–30 J (FRED)", lambda: (lambda st: sum(1 for v in st.values() if isinstance(v, int)))(__import__("tools.desk_kurve", fromlist=["laden"]).laden()))   # 13.12.2026
            step("Euro-Zinskurve 3 M–30 J (EZB)", lambda: __import__("tools.desk_kurve", fromlist=["ezb_laden"]).ezb_laden())   # 13.12.2026
            step("Dividenden (Yahoo, höchstens wöchentlich)", lambda: __import__("tools.desk_dividenden", fromlist=["laden"]).laden(__import__("pandas").read_csv(ROOT / "desk" / "universe.csv").query("status == 'aktiv'")["ticker"].tolist()))   # 13.12.2026
            # seit 12.12.2026: Bitcoin-Watchlist B1/B4 automatisch aus Tageskursen (B2/B3 ohne kostenlose Quelle)
            step("Bitcoin-Bedingungen (Kurs, B1/B4)", lambda: (lambda m: (m.laden(), {k: v for k, v in m.status().items() if k in ("stand", "schluss", "b1_text", "b4_text", "erfuellt")})[1])(__import__("tools.desk_bitcoin", fromlist=["status"])))
            step("Geopolitik-Index GPR (Caldara/Iacoviello)", desk_geo.fetch_gpr)
            step("B6-Prüfung (GPR-Spitze, nur Schattenbuch)", lambda: (lambda b: b and {k: b[k] for k in ("stand", "ma7", "schwelle", "letzte_kreuzung", "signal")})(desk_geo.b6_status()))
            step("GDELT Nachrichtenlage (höchstens 3 min)", lambda: desk_geo.fetch_gdelt(budget_s=180))
            step("Notenbanken Fed/EZB", desk_cb.fetch_notenbanken)
            step("Geldmarkt NY Fed (SOFR/EFFR) + Länder-Makro Weltbank", lambda: __import__("tools.desk_geldmarkt", fromlist=["laden"]).laden())   # 13.12.2026
            step("Vorschau nächster Börsentag (FRED-Kalender, Finnhub-Zahlen, Vorbörse)", lambda: __import__("tools.desk_vorschau", fromlist=["laden"]).laden())   # 13.12.2026
            step("Zahlentermine Finnhub (EPS-/Umsatz-Konsens, 45 Tage)", lambda: (lambda r: {k: v for k, v in r.items() if k != "werte"})(desk_termine.fetch_finnhub()))
            step("Zahlentermine Europa über ADR-Kürzel (Finnhub, sekundär, ≤ 40 Werte)", lambda: (lambda r: {k: v for k, v in r.items() if k != "werte"})(desk_termine.fetch_finnhub_adr()))   # 17.12.2026
            # seit 12.12.2026: CFTC-Positionierung (wöchentlich neu) und EZB-Zinskurve – frei, ohne Anmeldung
            step("Positionierung CFTC + EZB-Zinskurve", lambda: __import__("tools.desk_positionierung", fromlist=["lauf"]).lauf())
            step("arXiv-Neuerscheinungen (q-fin)", desk_cb.fetch_arxiv)
            step("FINRA Leerverkaufsvolumen", lambda: desk_finra.fetch(days=10))

        parallel([g_yahoo, g_sec, g_rest])
        # Scout (10.12.2026): marktweite Kandidaten aus SEC-Primärquellen – keine Ideen, nur Vorauswahl fürs Team.
        # Dauert bis ≈ 20 min → nicht in der Tagesanalyse (Papierdepot-Idee muss vor 15:25 gepusht sein); Aufbau (10:47)
        # und Abendanalyse holen die Daten, die Tagesanalyse liest sie.
    import pandas as _pd
    scout = a.scout or (not a.ohne_scout and lauf_art(_pd.Timestamp.now(tz="Europe/Berlin")) != "Tagesanalyse")
    if not a.offline and scout:
        from tools import desk_scout
        step("Scout: Insider-Käufe aller US-Firmen (höchstens 15 min)", lambda: desk_scout.insider(tage=5, budget_s=900))
        step("Scout: neue 13D-Beteiligungen", desk_scout.aktivisten)
        step("Scout: Umsatzwachstum aller US-Firmen (XBRL Frames)", desk_scout.wachstum)
        step("Scout: Kandidaten mit Kurslage", desk_scout.kandidaten)
        step("Scout: Kurse der protokollierten Werte (Vorwärtstest)", desk_scout.kurse_nachfuehren)
        step("Scout: Steckbriefe der ersten 5 Kandidaten", desk_scout.steckbriefe)
        # seit 12.12.2026: wöchentliche Gegenprobe der eigenen SEC-Leser mit edgartools (Stichprobe, nur Datenqualität)
        # seit 12.12.2026: Finnhub Ist/Konsens + Empfehlungen – wöchentlich alle US-Werte, sonst nur Werte mit Zahlen der letzten 2 Tage
        from tools import desk_finnhub, desk_earnings as _de
        if desk_finnhub.faellig():
            step("Finnhub: Ist/Konsens + Empfehlungen (alle US-Werte, wöchentlich)", desk_finnhub.lauf)

        else:
            _tk = sorted(set(_de.events(tage=2)["ticker"]))
            if _tk:
                step("Finnhub: Ist/Konsens der Werte mit frischen Zahlen", lambda: desk_finnhub.lauf(_tk))
        if desk_finnhub.faellig(datei="kennzahlen.csv"):
            step("Finnhub: Bewertung + Vergleichswerte (alle US-Werte, wöchentlich)", desk_finnhub.kennzahlen)
        step("Firmen-News aller Werte (US: Finnhub, Europa: GDELT, inkl. Depot)", lambda: __import__("tools.desk_firmennews", fromlist=["laden"]).laden())   # 13.12.2026
        # Scout-Kandidaten (außerhalb des Universums): Ist/Konsens, Empfehlungen, Bewertung, Nachrichten der ersten 5 – für die Wertpapier-Seite
        def _scout_fh():
            kp = ROOT / "data" / "desk" / "scout" / "kandidaten.csv"
            if not kp.exists():
                return "keine Kandidaten"
            import pandas as _p
            k = _p.read_csv(kp)
            tk = k[k["handelbar"].astype(str).str.lower().eq("true")]["ticker"].head(5).tolist() if "handelbar" in k else []
            return {"werte": tk, **desk_finnhub.lauf(tk), "bewertung": desk_finnhub.kennzahlen(tk)["werte"], "nachrichten": desk_finnhub.nachrichten(tk)["meldungen"]}
        step("Finnhub: Scout-Kandidaten (erste 5)", _scout_fh)
        from tools import desk_gegenprobe
        if desk_gegenprobe.faellig():
            step("Gegenprobe SEC-Leser mit edgartools (wöchentlich)", desk_gegenprobe.lauf)
    if not a.no_radar:
        step("Radar-Protokoll", lambda: desk_quant.radar_snapshot() or "kein neuer Eintrag")
        step("Scout-Protokoll", lambda: __import__("tools.desk_scout", fromlist=["protokoll"]).protokoll() or "kein neuer Eintrag")
        step("Papierdepot: Tagesidee (simulierter Kauf, kein Geld)", lambda: desk_paper.propose())
        # B9-Vorwärtsmessung (Nutzer 12.12.2026): starke Zahlen-Reaktion ≥ 2 ATR → ein Schatteneintrag, nie eine Idee
        step("B9-Vorwärtsmessung (Zahlen-Reaktion, nur Schattenbuch)", lambda: __import__("tools.desk_b9", fromlist=["eintragen"]).eintragen())
        step("FOMC-/CPI-Folgetag-Messung (nur Messung)", lambda: {k: v for k, v in __import__("tools.desk_makrotage", fromlist=["messung"]).messung().items() if k != "liste"})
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
    step("Auswertung", lambda: quiet(lambda: desk_eval.main(["--out", str(ROOT / "docs" / "desk" / "auswertung.md"), "--postmortem"])))
    step("8-K-Leser vermessen (gegen SEC XBRL)", lambda: {k: v for k, v in desk_8k.report().items() if k in ("umsatz", "eps")})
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
    if not a.kein_protokoll:
        step("Gesundheitsprotokoll", lambda: log_lauf(start, a.offline, a.art)["schritte_fehler"])
    step("App-Daten", desk_app.main)
    print(f"\nAlpha Vantage heute: {desk_data.calls_today()} Abrufe protokolliert (nur noch Ersatz, wenn Yahoo ausfällt). "
          "Werte ohne aktuelle Kurse:")
    for t, why in desk_data.plan(8):
        print(f"- {t}: {why}")
    print("\nZahlentermine bestätigen (Alpha Vantage EARNINGS_CALENDAR, je Wert 1 Abfrage; Antwort als CSV speichern und mit "
          "`python -m tools.desk_termine ingest <datei>` einspielen):")
    for t, why in desk_termine.plan():
        print(f"- {t}: {why}")
    print("\nTelefonkonferenzen (Alpha Vantage EARNINGS_CALL_TRANSCRIPT, je Wert 1 Abfrage; JSON speichern und mit "
          "`python -m tools.desk_av transkript <datei>` einspielen):")
    try:
        for t, q, why in desk_av.plan():
            print(f"- {t} quarter={q}: {why}")
    except Exception as e:
        print(f"- Plan nicht verfügbar: {str(e)[:100]}")
    print("\nAlarme (Watchlist-Kursbedingungen, offene Ideen nahe Stop/Ziel; `python -m tools.desk_alarme`):")
    try:
        from tools import desk_alarme
        al = desk_alarme.alle()
        print("\n".join(f"- {x['ticker']}: {x['text']} ({x['zeit']})" for x in al) or "- keine")
    except Exception as e:
        print(f"- nicht verfügbar: {str(e)[:100]}")
    print("\nErgebnis-Meldungen der letzten 3 Tage (Vorlage für die Earnings-Analyse, `python -m tools.desk_earnings`):")
    try:
        from tools import desk_earnings
        print(desk_earnings.report(3))
    except Exception as e:
        print(f"- Vorlage nicht verfügbar: {str(e)[:100]}")
    # seit 12.12.2026: Ausfall-Alarm – fehlende/abgebrochene Läufe gehören oben in die Push-Nachricht
    try:
        from tools import desk_health
        hs = desk_health.status()
        schlecht = [r for r in hs["laeufe"] if r["zustand"] not in ("ok", "noch nicht fällig")]
        print("\nGesundheit der geplanten Läufe: " + hs["gesamt"].upper()
              + ("".join(f"\n- {r['lauf']} (soll {r['soll']}): {r['zustand']}" for r in schlecht)
                 + "\n→ oben in die Push-Nachricht: „Ausfall: …“" if schlecht else " (alle pünktlich)"))
    except Exception as e:
        print(f"\nGesundheit der geplanten Läufe: nicht prüfbar ({str(e)[:100]})")
    # seit 11.12.2026 (Nutzer-Entscheidung): starke Scout-Funde als eigene Push-Zeile; Abendanalyse voll oder kurz
    print("\nStarke Scout-Funde (eigene Zeile in der Push-Nachricht, `desk_scout.starke_funde`; Hinweis, keine Idee):")
    try:
        from tools import desk_scout
        sf = desk_scout.starke_funde(merken=bool(scout and not a.offline))
        print("\n".join(f"- {x['text']}" for x in sf) or "- keine")
    except Exception as e:
        print(f"- nicht verfügbar: {str(e)[:100]}")
    try:
        from tools import desk_abend
        print("\n" + desk_abend.text(desk_abend.modus(fehler=sum(1 for _, ok, _ in ERGEBNIS if not ok))))
    except Exception as e:
        print(f"\nAbendanalyse: **VOLL** – Prüfung nicht möglich ({str(e)[:100]})")


if __name__ == "__main__":
    main()
