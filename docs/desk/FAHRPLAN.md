# Fahrplan Analyst-Desk (Stand 19.12.2026, mit dem Nutzer besprochen)

Grundsätze bleiben: Vorwärtstest, nie echte Orders, jede Zahl mit Quelle, Annahme-Regel nie aufweichen, Regeländerungen nur datiert und vorwärts.
Priorität laut Nutzer (19.12.): **Analyse-Tiefe**. Große Pakete laufen als Workflow mit parallelen Agenten.

## Ehrlicher Stand
- 277 Werte im Universum (+ laufende Erweiterung), App mit Signalen, US-Tech-Seite, Akten, Kalender, Papierdepot.
- Vorwärtstest: 2 Desk-Ideen; Papierdepot 3 von 40 abgeschlossen (alle Verlust). **Noch kein Beleg für einen Vorteil gegenüber dem Markt** – dafür sind es zu wenige Fälle.
- Wenige Ideen, weil die Ampel ROT steht und kaum ein Setup seine Basisrate über dem Break-even hat (Annahme-Regel – bleibt).

## Phase 1 – bis Jahresende (KW 51–52; US-Börse 25.12. und 01.01. geschlossen)
- [ ] Workflow 19.12. zusammenführen: Akten der 26 neuen US-Werte (mit Prüfer), weitere US-Tech-Werte, App-Aktienvergleich.
- [ ] Akte für **jeden** US-Tech-Wert (These falsifizierbar, Kennzahlen aus 8-K/10-Q/XBRL, Risiken, Bewertung als eigene Rechnung).
- [ ] Termin- und Freigabe-Kalender in der App: Zahlentermine, Lock-up-Freigaben (z. B. ANT ab 05.01.2027), Fed/EZB.
- [x] Datenqualität 19.12.: Commit-Schutz-Hook, Börsenkalender + Feiertags-Aussetzen, pandera-Regeln in desk_dq, quantstats-Kennzahlen.
- [ ] SEC-Lücken mit `edgartools` (CEG 10-Q, 6-K-Emittenten wie NBIS) → `data/desk/sec_luecken.csv`, Einbindung in Akten/App.
- [ ] EU-Jahresberichte (ESEF, filings.xbrl.org) → Kennzahlen für EU/EUROPA-Werte, Einbindung in Akten/App.
- [ ] Entscheidungen 19.12. umsetzen: EUROPA-Prüfliste zum Abhaken (App), Handy auch bei Ampel-Wechsel und Depot-News (`desk_push`),
      Startseite „Heute wichtig“ / „Mein Depot kompakt“ / „Neue Akten“.
- [ ] Zweite Kursquelle (Twelve Data bzw. Nasdaq) zum täglichen Abgleich mit Yahoo; Zahlentermine aus zwei Quellen (Widerspruch → zweifelhaft).
- [x] Twelve Data auf Konsens-Schätzungen getestet (19.12.): Schätzungen und Earnings nur in bezahlten Tarifen → nicht nutzbar. Finnhub (vorhanden)
      liefert EPS-Konsens für 289 von 325 Terminen und teilweise Umsatz-Konsens; Überraschungs-Historie in data/desk/finnhub/ueberraschungen.csv.
      FMP vorerst nicht nötig; Umsatz-Konsens-Lücken erst in der Zahlensaison bewerten.
- [ ] Kerzencharts in der App (TradingView Lightweight Charts, Apache-2.0, eingebettet).
- [x] Scalable-Anzeige: US/DE/EU/ETF „angenommen“ (19.12.); `EUROPA` weiter einzeln bestätigen.

## Phase 2 – Januar (Zahlensaison Q4)
- [ ] **Earnings-Analyst je Zahlentag** systematisch (Vorrang: Depot, dann US-Tech; testweise einige mit Fable 5.2 zum Vergleich): Ist gegen Konsens, Ausblick, Kursreaktion, Akte aktualisiert (Agent `earnings`).
- [ ] **Screener** in der App (Wachstum, Bewertung, Trend, Insider, speicherbar).
- [ ] Mehr gemessene Signal-Typen (z. B. Gewinn-Drift nach Zahlen, Insider-Cluster) – jedes erst vorregistriert getestet (PREREG), dann vorwärts.

## Phase 3 – Februar/März (Auswertung)
- [ ] Erste echte Bilanz bei ≈ 20 abgeschlossenen Ideen bzw. ≈ 50 Papier-Ideen: Trefferquote, Rendite gegen SPY, Placebo; Signale behalten/streichen (datiert, vorwärts).
- [ ] Short-Probe: Bericht nach ≥ 4 Wochen und ≥ 20 Fällen, dann Nutzer-Entscheidung (Turbo Short ≤ 10×, nur manuelle Übergabe).

## Dauerhaft
- Keine Live-Orders, keine Zugangsdaten, keine Umgehung von Sperren; Analysen in der App, Chat kurz.
