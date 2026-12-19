# Analyst-Desk – Arbeitsanweisung für jede Sitzung

Verbindlich: `docs/desk/KONZEPT.md` (Regeln, Annahme-Regel) und `docs/desk/FIRMA.md` (Organisation, Takt, Datenbudget). Sprache Deutsch. Ehrlich: keine erfundenen Zahlen, jede
Kennzahl mit Quelle. Kein Handel, keine Konten, keine Zugangsdaten – der Desk veröffentlicht nur Ideen.

## Morgen-/Mittagssitzung (werktags, Veröffentlichung vor 15:25 Berlin = 09:25 New York)
1. `git pull`. Lies KONZEPT.md, das letzte Journal in `desk/journal/`, `desk/signals.csv` (offene Ideen) und neue Notizen
   in `desk/research/`.
2. **Watchlist** `desk/watchlist.md` prüfen (Bedingungen je Wert, Stand aktualisieren, Bitcoin-Zeile täglich ins Journal).
   Interessante Funde der Sitzung, die keine Idee werden, **automatisch** neu eintragen (Regeln oben in der Watchlist).
   **Tageslauf (einfachster Weg):** `python -m tools.desk_daily` (Quellen, Radar-Protokoll, Auswertung, Quant-Bericht, App-Daten,
   Abrufplan, seit 06.12. spät auch Marktlage-Protokoll, Daten-Schnappschuss, Datenqualität `docs/desk/datenqualitaet.md` und
  vertiefte Auswertung `docs/desk/statistik.md`); nach dem Einspielen neuer Kurse `python -m tools.desk_daily --offline --no-radar`.
  Warnungen der Datenqualität vor Verwendung der betroffenen Zahl prüfen; „Fehler“ = Zahl nicht verwenden.
  **Seit 07.12.2026:** Der Tageslauf lädt auch Indizes (nur Indikatoren), baut den Meldungs-Feed mit Herkunft (neu/bekannt)
  und rechnet einmal pro Woche das Backtest-Labor (`docs/desk/backtests.md`). Neue Idee: In der App unter „Warum hier · Risiken ·
  offene Fragen · Ordervorschau“ prüfen, ob die Risiken und offenen Datenfragen im Journal beantwortet sind; Meldungen nur
  verwenden, wenn „vom Desk gesehen“ vor der Veröffentlichung der Idee liegt. Ordervorschau = Übergabe an den Nutzer, nie
  Ausführung (`docs/desk/BROKER.md`).
  **Papierdepot (seit 07.12.2026):** Der Tageslauf legt jeden Handelstag automatisch die Tagesidee in `desk/papier.csv` an
  (KONZEPT-Nachtrag 07.12.). Die Sitzung prüft sie wie eine Watchlist-Notiz (Begründung, Risiken, Basisrate gegen Break-even)
  und nennt sie in der Push-Nachricht unter „Idee des Tages (Papierdepot)“ mit Status und Depotwert. Zeilen nie ändern.
   **Daten (seit 06.12.2026 abends):** `python -m tools.desk_sources all` (frei: FRED-Makro, SEC-Insider, SEC-Quartalszahlen),
   `python -m tools.desk_data plan` → Kurse in dieser Reihenfolge abrufen und mit `python -m tools.desk_data ingest TICKER datei`
   einspielen (Protokoll für das AV-Budget). `python -m tools.desk_quant` zeigt Quant-Ampel, Radar, Insider-Käufe, Basisraten.
   **Scout (seit 10.12.2026):** Der Tageslauf durchsucht den ganzen US-Markt (≈ 6.000 Firmen mit Kürzel an Nasdaq/NYSE/CBOE) nach
   Insider-Käufen am offenen Markt (Form 4), neuen 13D-Beteiligungen und beschleunigtem Umsatz (SEC XBRL Frames) →
   `data/desk/scout/kandidaten.csv`, App-Reiter SCOUT. Die Tagesanalyse sieht sich die ersten 5 handelbaren Kandidaten an
   (8-K/Pressemitteilung, Grund des Insiderkaufs, Zukauf statt eigenem Wachstum?). Ein guter Kandidat kommt zuerst als eigene Zeile ins
   Universum (Commit), dann in die Watchlist – **nie direkt als Idee**. `desk/scout_log.csv` nur anhängen (desk_check prüft).
   Die Scout-**Daten** holen Aufbau (10:47) und Abendanalyse (je ≈ 20 min); die Tagesanalyse liest sie nur (Frist 15:25), schreibt
   aber das Scout-Protokoll. Steckbriefe der ersten 5 Kandidaten: `data/desk/scout/steckbriefe.json` bzw. App → SCOUT.
   Seit 10.12. spät zusätzlich je Kandidat: Rückkauf/Verwässerung (Aktienzahl zum Vorjahr) und operative Marge zum Vorjahresquartal.
   **Prognose (06.12., gilt vorwärts, keine Regeländerung):** Vor dem Eintrag in `desk/forecasts.csv` im Journal die Basisrate und die
   Break-even-Trefferquote der Idee nennen (`desk_quant.base_rate` / Radar) und begründen, warum die eigene Prognose davon abweicht.
   **Seit 13.12.2026 Long und Short:** Kandidaten aus beiden Radar-Listen prüfen (App → Radar → Long/Short; `score_short`,
   `vorschlag_short_p_basis`, Trend-Vorlage Short). **Ab 14.12.2026 sind Shorts echte Ideen in `desk/signals.csv`** (KONZEPT 13.12. (5),
   Nutzer-Freigabe; `desk_check` erlaubt `direction=short` ab Veröffentlichung 14.12.): Stop über, Ziel unter dem Einstieg, gleiche
   Annahme-Regel und Limits wie Long; Knock-out-Rechnung `python -m tools.desk_ko <Einstieg> <Stop>` ins Journal (Turbo Short, Hebel ≤ 10,
   KONZEPT 13.12. (2)). Verworfene Shorts wie bisher als `X-…` mit „Short-Probe“ in `desk/shadow.csv`.
   **Offene Ideen prüfen:** Kurs-Update nur für offene Ideen und SPY (Alpha Vantage TIME_SERIES_DAILY compact →
   `data/desk/prices/<TICKER>.csv`, Spalten date,open,high,low,close, vorhandene Zeilen behalten). Neue Nachrichten zu offenen
   Ideen? → im Journal kommentieren (Ideen werden nicht geändert; Ausstieg nur nach den festen Regeln).
3. **Team-Analyse** (Abschnitte im Journal `desk/journal/JJJJ-MM-TT.md`):
   1. Makro/Markt-Ampel (Termine heute, Renditen, USD, VIX, S&P-500-Trend/Breite) mit Quellen.
   2. Nachrichten der letzten 24 h (Websuche; Alpha Vantage NEWS_SENTIMENT höchstens 2 Abfragen).
   3. Quartalszahlen gestern nach Börsenschluss und heute vorbörslich (EARNINGS_CALENDAR; Pressemitteilung/IR-Seite/
      SEC 8-K lesen): Umsatz, EPS, Marge, Guidance gegen Erwartung; FP&A-Kurzraster (Kennzahlen, Abweichungen,
      Cashflow, Szenario, drei unbequeme Fragen).
   4. Kapitalflüsse: INSIDER_TRANSACTIONS / CONGRESS_TRADES nur für Kandidaten; auffällige Käufe nennen.
   5. Technik je Kandidat: Trend 50/200, Reaktion auf die Meldung, ATR(14) → Stop 1,5–2,5 ATR, Ziel ≥ 1,5 × Stop.
   6. Risiko-Freigabe nach KONZEPT (≥ 2 Säulen, Katalysator, Invalidierung, keine Zahlen in der Haltedauer,
      ≤ 10 offen, ≤ 3 je Sektor, Marktkapitalisierung ≥ 500 Mio. USD (seit 21.12.2026, vorher 2 Mrd.), Tagesumsatz ≥ 20 Mio. USD).
   7. **Red Team** je Kandidat: stärkster Gegenfall (3–5 Sätze), die Freigabe antwortet darauf.
      **Ab Do 10.12.2026 durch den eigenen Agenten:** Agent-Werkzeug, `subagent_type` „red-team“ (ist der Name unbekannt:
      „general-purpose“ mit dem Inhalt von `.claude/agents/red-team.md` als Anweisung). Übergib NUR Ticker, Richtung, Einstieg,
      Stop %, Ziel %, max. Tage, Kategorie – nicht die eigene These. Urteil wörtlich ins Journal. „Einwand schwer“ → nicht
      veröffentlichen (Schattenbuch mit Grund); „Einwand mittel“ → Überzeugung höchstens 2. Höchstens 3 Aufrufe je Lauf; bei
      Nutzungslimit ohne Agenten weiter und das vermerken (FIRMA §1, Mitarbeiter-Agenten).
   Für jede verworfene Kandidatin einen Satz, warum; die 1–3 besten verworfenen kommen ins Schattenbuch `desk/shadow.csv` (ID `X-…`).
4. **Veröffentlichen:** Ticker muss in `desk/universe.csv` stehen (sonst erst aufnehmen). Europa-Ideen (markt XETRA/EU, KONZEPT-Nachtrag 05.12. 10:57): Commit vor 08:55 Berlin für Einstieg am selben Tag, sonst nächster Handelstag; vorher Kursabruf für Wert und Maßstab (EXS1.DE/EXW1.DE) prüfen. 0–3 Ideen als neue Zeilen in `desk/signals.csv` (id = D-JJJJMMTT-n, published_utc = aktuelle UTC-Zeit,
   ISO-Format) plus je Idee `desk/forecasts.csv` (`id,p_target`, Wahrscheinlichkeit Ziel vor Stop/Zeit), `python -m tools.desk_check` muss „ok“ melden, dann sofort committen und pushen (Commit-Zeit = Beleg). Niemals bestehende Zeilen ändern oder löschen.
5. Coverage-Datei `desk/coverage/<TICKER>.md` (Vorlage `_VORLAGE.md`) für jede neue Idee anlegen/aktualisieren.
6. `python -m tools.desk_eval --out docs/desk/auswertung.md`, committen, pushen.
7. Antwort/Push-Text (immer mit Abschnitt „Neu auf der Watchlist“: je Fund 1 Satz + Bedingung; „keine“ wenn leer): Markt-Ampel in einem Satz, je Idee Ticker, Einstieg (US-Eröffnung heute/morgen), Stop %, Ziel %,
   Haltedauer, These in einem Satz – plus Hinweis „Vorwärtstest, kein Handelsrat; Ausführung nur nach Nutzer-Entscheidung“.

## Abendanalyse: Earnings-Analyst (ab Do 10.12.2026)
Für jeden Universumswert mit Zahlen heute nach US-Schluss den Agenten `earnings` starten (sonst „general-purpose“ mit
`.claude/agents/earnings.md`), höchstens 2 je Abend; Vorrang: offene Idee oder Watchlist-Bedingung. Ergebnis ins Journal
(Abschnitt „Abend“), Kandidaten danach wie oben durch Red Team und Risiko-Freigabe.

## Montags zusätzlich: Forschung
2–3 aktuelle Paper/Studien (SSRN, arXiv q-fin, NBER, Journals) zu Nachrichten-, Earnings-, Insider- oder Flow-Effekten
lesen → `desk/research/JJJJ-MM-TT.md`: Frage, Daten, Ergebnis, Belastbarkeit (Stichprobe, Kosten, OOS), was es für den Desk
bedeutet. Prozessänderungen nur mit Datum in KONZEPT.md („gilt ab Idee …“), nie rückwirkend.
Seit 07.12.2026: Kandidaten stehen in `data/desk/arxiv_gesehen.csv` (App → Research → „Neue Forschung“). PDFs lassen sich
über `https://export.arxiv.org/pdf/<id>` lesen (die Seite arxiv.org selbst ist per Seitenabruf gesperrt).

## Zusatzquellen (seit 07.12.2026, nur Information)
- Pressemitteilungen: `python -m tools.desk_8k` → `data/desk/pressemitteilungen.csv`. Vor Earnings-Analysen die letzte Zeile
  des Werts lesen und das Prognose-Signal an der Quelle (ex99_url) prüfen.
- Geopolitik/Nachrichten: `python -m tools.desk_geo` (GPR + GDELT). Bei Konflikt-Schlagzeilen im Journal nur nennen, nie als
  Filter verwenden.
- Notenbanken/arXiv: `python -m tools.desk_cb`. Leerverkaufsvolumen: `python -m tools.desk_finra`. 13F: `python -m tools.desk_13f`.
- Transkripte (nur mit dem Alpha-Vantage-Werkzeug, zählt aufs Tagesbudget): EARNINGS_CALL_TRANSCRIPT als JSON speichern, dann
  `python -m tools.desk_av transkript <datei.json>`. Sinnvoll nach Earnings eines Watchlist- oder Ideen-Werts.
- Alles davon ist Information für Akten und Analysen, keine Regel (KONZEPT-Nachtrag 07.12.2026 – Zusatzquellen).

## Seit 07.12.2026 abends
- **Zahlentermine bestätigen:** Der Tageslauf druckt am Ende „Zahlentermine bestätigen“ (`python -m tools.desk_termine plan`).
  Je genanntem Wert EARNINGS_CALENDAR (symbol, horizon=3month) über das Alpha-Vantage-Werkzeug abfragen, die CSV-Antwort
  speichern und `python -m tools.desk_termine ingest <datei>` ausführen. Höchstens 6 je Sitzung.
- **Transkripte nach Zahlen:** Ebenso „Telefonkonferenzen“ (`python -m tools.desk_av plan`): Werte im Fokus mit Zahlen in den
  letzten 4 Tagen. Quartale der Reihe nach probieren (Alpha Vantage zählt nach Geschäftsjahr); leere Antwort = nächstes
  Quartal oder 1–3 Tage warten. Höchstens 4 je Sitzung.
- **Gesundheit:** Jeder Tageslauf schreibt `data/desk/laeufe.csv`. `python -m tools.desk_health` zeigt, ob ein geplanter Lauf
  fehlt (= ausgefallen oder Push misslungen). Fehlt einer, im Journal vermerken.
- **Monatsbericht:** Die Wochenbericht-Sitzung am ersten Sonntag eines Monats führt `python -m tools.desk_monat` aus (Vormonat),
  füllt die Abschnitte „TEAM:“ in `docs/desk/monatsberichte/JJJJ-MM.md` und committet.
- **8-K-Leser:** Trefferquote in `docs/desk/pruefung_8k.md` (täglich neu). Umsatz/EPS für Urteile aus SEC XBRL nehmen.

## Alpha-Vantage-Budget
Gratis-Kontingent: höchstens ~20 Abfragen je Sitzung, nacheinander; Kurse nur für offene/neue Ideen und SPY.
- **B6-Prüfung (seit 08.12.2026):** Der Tageslauf meldet „B6-Prüfung (GPR-Spitze)“ (`desk_geo.b6_status`). Steht dort
  `signal: True`, trägt die Tagesanalyse **einen** Schatteneintrag `X-…` auf SPY ein (Kategorie macro, Einstieg Eröffnung am
  angegebenen `einstieg_ab`-Tag bzw. danach, 20 Handelstage, Stop/Ziel aus dem Radar-Vorschlag für SPY). Nur Schattenbuch,
  keine Desk-Idee, keine Regel (PREREG-Nachtrag 07.12.2026, `docs/desk/backtests.md`).
- **Ersatzkurse (seit 10.12.2026):** Kerzen aus Alpha Vantage (`desk_data ingest`) werden beim Einspielen auf Plausibilität geprüft
  (Hoch/Tief schließen Eröffnung/Schluss ein, Spanne ≤ 4 × ATR; Abweisungen in `data/desk/kurs_abgelehnt.csv`). Sobald Yahoo wieder
  liefert, stellt die nächste Sitzung diese Tage mit `desk_data.correct_day` auf Yahoo um (nur bei gleichem Schluss; Protokoll
  `data/desk/kurs_korrekturen.csv`, nur anhängen). Am 10.12. so geschehen: SPY 07.12. (fehlerhafte AV-Spanne), S/LLY/ULTA 07.–08.12.
  (Einstieg S damit 32,00 $ statt 32,09 $; kein Stop/Ziel berührt).
- **Earnings-Vorlage (seit 10.12.2026):** Der Tageslauf druckt am Ende „Ergebnis-Meldungen der letzten 3 Tage“ (`python -m tools.desk_earnings`).
  Die Abendanalyse nimmt die Tabelle als Ausgangspunkt (Reaktion in ATR, Basisrate/Break-even) und prüft die Kennzahlen an der Primärquelle.
- **Ausfallsicherheit (seit 10.12.2026, Lehre aus dem Ausfall 09.12.):** (1) Jeder Lauf committet und pusht **Zwischenstände sofort** – nach dem
  Tageslauf, nach jedem fertigen Journal-Abschnitt und vor längeren Recherchen –, nicht erst am Ende (am 08.12. ging ein fertiger Abendabschnitt
  beim Neustart der Sitzung fast verloren). (2) Nachgeholte Läufe rufen den Tageslauf mit `--art "<Lauf> (nachgeholt TT.MM.)"` auf; `desk_health`
  zeigt sie dann als „verspätet“ statt sie einem anderen Lauf zuzuordnen. (3) Ein verspätet ankommender Tagesauftrag wird nicht rückwirkend
  ausgeführt: keine Papier-Tagesidee und keine Desk-Idee nach der Stichzeit; nur Teile, deren Einstieg noch in der Zukunft liegt, werden nachgeholt.
- **Alarme (seit 10.12.2026):** Wer eine Watchlist-Zeile mit Kursbedingung anlegt, übersetzt sie zusätzlich in `desk/watchlist_alarme.csv`
  (`schluss_ueber`/`schluss_unter` mit Wert, `ueber_sma50`/`unter_sma50`, Ablauf `bis`). Der Tageslauf druckt die erfüllten Alarme; sie erscheinen in der
  App unter „Neu seit gestern“ und gehören in die Push-Nachricht. Ein Alarm ist nur ein Hinweis – die Watchlist-Zeile bleibt maßgeblich.
- **Scout-Akten (seit 11.12.2026):** Akten für Scout-Kandidaten außerhalb des Universums liegen in `desk/coverage/scout/<TICKER>.md`. Bei Aufnahme
  ins Universum (eigene Zeile in `desk/universe.csv`, Commit vor jeder Idee) wird die Akte nach `desk/coverage/` verschoben.
- **Abendanalyse voll oder kurz (seit 11.12.2026, Nutzer-Entscheidung – Wochenlimit schonen):** Der Tageslauf druckt am Ende
  „Abendanalyse: VOLL/KURZ“ (`python -m tools.desk_abend`, feste Regel). **Voll** nur, wenn ein Universumswert heute Zahlen hat
  (bestätigter oder Alpha-Vantage-Termin, oder 8-K/6-K Item 2.02 heute), eine offene Idee heute eine Meldung hat oder ≤ 1 ATR vor
  Stop/Ziel steht, SPY ≥ 2 % bewegt oder ein Schritt mit ✗ scheiterte. **Kurz:** Tageslauf (mit Scout) committen/pushen, offene
  Ideen, Papierdepot und Alarme prüfen, Journal-Abschnitt „Abend (Kurzlauf)“ mit dem Grund in 3–6 Zeilen, Push. Im Kurzlauf keine
  Earnings-Agenten, keine Web-Recherche, keine neuen Desk-Ideen, keine Termin-/Transkript-Abfragen. Im Zweifel voll.
- **Starke Scout-Funde in der Push-Nachricht (seit 11.12.2026, Nutzer-Entscheidung):** Der Tageslauf druckt „Starke Scout-Funde“
  (`desk_scout.starke_funde`, feste Regel: handelbar, über 200-Tage-Linie, 3 M ≥ 0 und ≥ 2 unabhängige Hauptsignale oder
  Insider-Cluster ≥ 3 Käufer inkl. CEO/CFO; je Ticker höchstens einmal in 30 Tagen, Protokoll `data/desk/scout/push_gemeldet.csv`).
  Jede Push-Nachricht bekommt dann eine eigene Zeile „Scout-Fund (Kandidat, keine Idee): …“ je Fund; ohne Fund entfällt die Zeile.
- **Ausfall-Alarm (seit 12.12.2026):** Online-Tagesläufe schreiben beim Start eine Zeile `online-start` in `data/desk/laeufe.csv`; fehlt die
  Abschlusszeile, zeigt `desk_health` „abgebrochen“. Der Tageslauf druckt „Gesundheit der geplanten Läufe“; steht dort etwas anderes als
  „alle pünktlich“, beginnt die Push-Nachricht mit einer Zeile „Ausfall: <Lauf> <Zustand>“. Bricht der eigene Lauf ab: Zwischenstand
  committen (inkl. `laeufe.csv`) und den Rest offline nachholen.

## Krypto-ETPs (seit 12.12.2026, KONZEPT-Nachtrag 12.12.)
- A3GPMN (Bitcoin, Kurse BITC.AS), A3GMKD (Ethereum, ZETH.DE), A3GSS0 (Solana, ASOL.DE) sind freigegeben und `aktiv`; Kurse holt der
  Tageslauf mit (`desk_sources.YAHOO_SYMBOL`). Kosten 2 % je Runde (Auswertung und Papierdepot), kein Vergleichsmaßstab, keine Zahlensperre.
- Bitcoin-Ideen nur nach den Watchlist-Bedingungen (4/4); Radar-Score zeigt den Trend (12.12.: alle drei unter 50T/200T, Score 0).

## Messungen (Nutzer-Zustimmung 12.12.2026; nur Messung, keine Regel, Annahme-Regel unverändert)
- **B9-Vorwärtsmessung** (`tools/desk_b9.py`): Der Tageslauf (Schritt „B9-Vorwärtsmessung“) trägt bei einer Zahlen-Reaktion
  ≥ 2 ATR über SPY (8-K 2.02, aktiver US-Wert) **automatisch** einen Schatteneintrag `X-…` ein, wenn der Einstieg (nächste
  Eröffnung) noch möglich ist; sonst Protokoll „verpasst“ in `data/desk/b9_signale.csv`. Nie von Hand nachtragen.
- **FOMC-/CPI-Folgetag** (`tools/desk_makrotage.py`, Termine `desk/makro_termine.csv` mit Quelle je Zeile): Ideen/Schatten mit
  Einstieg an einem Termintag werden zusätzlich mit Einstieg am Folgetag gerechnet; Abschnitt in `docs/desk/auswertung.md`.
  Neue Termine (2028) nachtragen, sobald Fed/BLS sie veröffentlichen. Urteil jeweils nach 40 Fällen.
- **Wirtschaftskalender** (seit 12.12.2026, `tools/desk_wirtschaft.py`, Termine `desk/wirtschaftskalender.csv`): App „Kalender“ zeigt
  Erwartung (nur mit Quelle von Hand eintragen, sonst leer), Ist (FRED) und SPY am Tag. Neue Fed-/BLS-/BEA-Termine mit Quelle nachtragen;
  FOMC- und CPI-Termine zusätzlich in `desk/makro_termine.csv` (Folgetag-Messung).
- **Europa-Zahlentermine über ADR-Kürzel** (seit 17.12.2026, `desk_termine.fetch_finnhub_adr`, Zuordnung `desk/adr_map.csv`): Quelle in
  `data/desk/termine.csv` = „Finnhub (ADR … → Heimatkürzel), sekundär“. Hebt „Zahlentermin unbekannt“ auf; vor einer Idee bestätigen (KONZEPT 17.12. (1)). Horizont 200 Tage; Gegenprobe 17.12.: 10/10 bestätigte Termine gleich, BMW verdächtig.
- **Finnhub-Ergebniskalender** (seit 12.12.2026, kostenloser Schlüssel des Nutzers, nur in der Umgebung gespeichert): Tageslauf-Schritt
  „Zahlentermine Finnhub“ schreibt Termin, Zeit, EPS- und Umsatz-Konsens nach `data/desk/termine.csv`. **Sekundärquelle** – Abgleich 12.12.:
  NKE laut Finnhub 16.12., laut Nike bestätigt 17.12.; JPM „nach Börse“, laut JPM vorbörslich. Bestätigte Termine in `desk/kalender.md` gehen
  vor; vor jeder Idee beim Unternehmen bestätigen. EPS-Konsens weicht je Quelle ab (ORCL: Finnhub 1,93 $, Nasdaq 1,56 $ – vermutlich bereinigt
  vs. GAAP; vor Nutzung im Journal klären).
- **Tiingo als Kurs-Ersatz** (seit 12.12.2026, kostenloser Schlüssel des Nutzers, nur in der Umgebung): Liefert Yahoo einen US-Wert nicht
  (Drosselung, Fehler, Zeitbudget), holt `fetch_prices` die letzten 45 Tage von Tiingo – mit Plausibilitätsprüfung, Quelle in
  `data/desk/kursquellen.csv` („Yahoo + Tiingo (Ersatz)“). Abgleich 12.12.: S 08.–11.12. identisch mit Yahoo.
- **Finnhub Ist/Konsens + Empfehlungen** (seit 12.12.2026, `tools/desk_finnhub.py`): wöchentlich alle US-Werte, sonst nach frischen Zahlen
  nur die betroffenen Werte. Earnings-Vorlage zeigt „EPS Ist / Konsens“, die Wertpapier-Seite (ERN) die letzten 4 Quartale und das
  Empfehlungsbild. **Sekundärquelle, meist bereinigtes EPS** – in der Abendanalyse gegen die Pressemitteilung prüfen.
- **Bitcoin-Bedingungen automatisch** (seit 12.12.2026, `tools/desk_bitcoin.py`): Tageslauf prüft B1 (höheres Tief > 41.700 $ seit 10.12., 3 Tage bestätigt)
  und B4 (Schluss > 50.000 $) aus Yahoo BTC-USD; B2/B3 ohne kostenlose Quelle = nicht belegt. Die Watchlist-Karte der App zeigt den Stand.
- **Akten-Entwürfe** (seit 12.12.2026, `tools/desk_akte.py`): für Universumswerte ohne Akte aus belegten Daten (SEC, Pressemitteilung inkl. Prognose-Wortlaut,
  Finnhub, Radar, Termin); These/Risiken/Urteil bleiben „offen (Entwurf)“ und werden in Aufbau/Analyse von Hand ergänzt – dann den Entwurf-Hinweis entfernen.
  Warnt, wenn das XBRL-Quartal älter ist als die letzte Mitteilung (z. B. NVDA, 10-Q verspätet).
- **Übernahme-Wächter** (seit 12.12.2026, `tools/desk_uebernahmen.py`, Tageslauf): SEC-Formulare 425, PREM14A/DEFM14A, SC TO/14D9, S-4 der letzten 45 Tage je
  US-Wert. Bei Treffer Meldung lesen: **Übernahmeziel → Universum-Status „pruefen“** (12.12.: ZS, Ziel von CRWD); Käufer bleibt aktiv, Hinweis in der Akte
  (12.12.: CRWD kauft ZS, MRVL kauft Lumentum).
