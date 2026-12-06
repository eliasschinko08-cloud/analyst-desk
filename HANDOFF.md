# HANDOFF
> **06.12.2026 18:25 – Mark-to-Market + Post-Mortem-Vorlagen fertig:** `tools/desk_eval.py` hat jetzt `mark_to_market()` (offene/wartende
> Ideen: Einstiegskurs, letzter Schluss, unrealisiert netto, Abstand zu Stop/Ziel, Tage/Resttage; wartend → frühester Werktag) und
> `postmortem_drafts()` (`--postmortem` legt `desk/postmortem/<ID>.md` mit Fakten an, überschreibt nie). Auswertung zeigt Abschnitt
> „Offene Ideen zum letzten Schluss“; `data.json` hat je Idee `mtm`. **Fehler behoben:** `desk_app` wertete ohne `universe.csv` aus
> (XETRA/EU wären mit US-Regeln/SPY gerechnet worden). 22 Tests grün (neu `tests/test_desk_mtm.py`).
> **Nächster Schritt (genau einer):** Web-App: `mtm` in den Ideen-Leitern anzeigen (Punkt „jetzt“ auf der Stop–Ziel-Spur), danach
> Bitcoin-Bedingungen als Checkliste und Monatsbilanz-Ansicht (FIRMA §5).
> **06.12.2026 abends – Umzug:** Desk aus `smc-gamma-bot` in dieses eigene Repo übernommen (Nutzer 17:48/17:49). Sitzungen
> (Aufbau 10:47, Tagesanalyse 13:39, Abendanalyse 22:41, Wochenbericht So 17:34) arbeiten ab jetzt hier. Web-App: Depot, Performance,
> Watchlist-Karten, Kalender-Zeitleiste fertig.
> **Nächster Schritt (genau einer):** Tagesanalyse Mo 07.12.: Einstieg ULTA/S prüfen, Kurse laden, Journal, Ideen.
> **Wochenbericht 06.12.2026 (So) – erledigt:** `docs/desk/wochenberichte/2026-12-06.md` (0 abgeschlossene Ideen; ULTA/S Einstieg Mo 07.12.),
> Kursdateien `data/desk/prices/` ULTA, S (AV compact, 100 Tage) + SPY (aus data/spy), `docs/desk/auswertung.md`, Research `desk/research/2026-12-06.md`
> (FOMC-Drift, Earnings-Sprünge, LLM-Calls → keine Prozessänderung), Watchlist Bitcoin 0/4 (neues Tief 40.811 $ am 05.12.). AV: 3 Abfragen.
> Hinweis: Placebo nur mit ≈ 80 Vergleichstagen (compact). Woche: FOMC Mi 09.12. 20:00, CPI Do 10.12. 14:30, LULU/ADBE/AVGO/COST.
> **Aufbau-Sitzung 06.12.2026 (So) – erledigt:** (1) **Earnings-Kalender US-Abgleich** per Alpha Vantage EARNINGS_CALENDAR:
> `desk/kalender.md` jetzt 12 Termine bis 19.01. (LULU 08.12., ADBE/AVGO 09.12., COST 10.12., ORCL ≈ 14.12., MU/NKE 17.12., JPM 14.01.,
> BAC 15.01., GS 19.01. – AV nannte falsch 21.01. –, NFLX ≈ 19.01. unbestätigt) + nächste Welle 20.–28.01.; AV-Antwort vermutlich gekürzt.
> (2) **Coverage 14/150**: LULU, ADBE, JPM, BAC, NFLX, GS (Unter-Agenten parallel, Stichproben geprüft). (3) **Research-Bibliothek**
> `desk/research/` (PEAD, Revisionen, Insider, 52W-Hoch, Sentiment/LLM + Checkliste; PEAD/Revisionen bei Großwerten nur Filter).
> (4) **Watchlist +4**: NFLX, GS, LULU, ADBE. 18 Tests grün, desk_check ok. **Panne:** Unter-Agenten haben Alpha Vantage selbst
> abgefragt (≈ 10 statt max. 4, nicht genau protokolliert) → Regel in FIRMA §5: Unter-Agenten-Aufträge verbieten AV ausdrücklich.
> **Nächster Schritt (genau einer):** Aufbau-Sitzung: Coverage-Akten der nächsten Welle (JNJ, MS, BA, UNH, V, META, MSFT, …; Termine
> beim Unternehmen bestätigen und in `desk/kalender.md` übernehmen) – Unter-Agenten ohne Alpha Vantage.
