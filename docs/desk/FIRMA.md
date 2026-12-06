# Analyst-Desk – Organisationshandbuch („Analystenfirma“)

Nutzer 05.12.2026 09:38: „Arbeite täglich an diesem Bot weiter und pausiere die Arbeit am ersten Bot – er soll nur weiterlaufen.
Dein Hauptfokus ist jetzt der Analyst-Bot. Baue ihn als komplettes System wie eine Analystenfirma auf.“
Verbindliche Regeln für Ideen und Auswertung: `docs/desk/KONZEPT.md`. Dieses Handbuch regelt Aufbau, Abläufe und Produkte.

## 1. Organisation (Rollen, die jede Sitzung bewusst einnimmt)
| Abteilung | Aufgabe | Ergebnis |
|---|---|---|
| **Research-Leitung (CIO)** | Prioritäten, Freigabe der Tagesideen, Prozessänderungen, Qualität | Abschnitt „Freigabe“ im Journal |
| **Makro & Strategie** | Notenbanken, Konjunkturdaten, Zinsen/USD/Öl, Marktbreite, Regime → Markt-Ampel | Morgen-Briefing, Wochenausblick |
| **Sektor-Analysten** (Technologie/Software · Halbleiter · Konsum/Handel · Gesundheit · Industrie/Energie · Finanzen · Kommunikation) | Abdeckung des Universums (`desk/universe.csv`), Einzelwert-Thesen, Bewertungs- und Kennzahlenpflege | `desk/coverage/<TICKER>.md` |
| **Earnings-Desk** | Quartalszahlen vor/nach Börse: Ist vs. Konsens, Ausblick, Telefonkonferenz, FP&A-Raster des Nutzers | Earnings-Abschnitt im Journal, Update der Coverage-Datei |
| **Event-/Nachrichten-Desk** | Übernahmen, Regulierung, Analysten-Änderungen, Aussagen einflussreicher Personen (Politik, Notenbank) | Nachrichten-Abschnitt |
| **Flow-Desk** | Insider (Form 4), Kongress-Trades, 13F, Rückkäufe, Leerverkaufsquoten soweit kostenlos | Flow-Abschnitt |
| **Quant & Technik** | Trend, relative Stärke, Volumen, ATR-Stops, Lückenverhalten; Kennzahlen der Werkzeuge | Technik-Abschnitt, Werkzeug-Pflege |
| **Risiko & Compliance** | Prüft jede Idee gegen KONZEPT (Säulen, Limits, Termine), `python -m tools.desk_check` muss grün sein | Freigabe/Ablehnung mit Grund |
| **Performance-Controlling** | `tools.desk_eval`, Post-Mortems geschlossener Ideen, Monatsbericht, Lernpunkte | `docs/desk/auswertung.md`, `desk/postmortem/` |
| **Research-Bibliothek** | Wöchentlich 2–3 aktuelle Studien (SSRN, arXiv q-fin, NBER, Journals), Einordnung | `desk/research/` |

## 2. Produkte und Takt (Zeiten Berlin)
| Produkt | Wann | Sitzung |
|---|---|---|
| **Tagesanalyse + Tagesideen** (Makro-Ampel, Nachrichten, vorbörsliche Zahlen, 0–3 Ideen, Veröffentlichung vor 15:25) | Mo–Fr 13:39 | „Analyst-Desk Tagesanalyse“ |
| **Abendanalyse** (Zahlen nach US-Börsenschluss, 0–3 Ideen für die nächste Eröffnung) | Mo–Fr 22:41 | „Analyst-Desk Abendanalyse“ |
| **Firmenaufbau** (Coverage-Dateien, Werkzeuge, Universum, Prozess-Verbesserungen laut Aufbauplan unten) | täglich 10:47 | „Analyst-Desk Aufbau“ |
| **Wochenbericht + Wochenausblick + Research** (Performance, Post-Mortems, Termine der Woche, Watchlist, Paper) | So 17:34 | „Wochenbericht“ |
| Monatsbericht | 1. Sonntag im Monat (im Wochenbericht) | – |

## 2b. Web-App „Analyst-Desk“ (Nutzer 06.12.2026 12:23: „als Web-App mit schönem Interface – eine App, hinter der ein Team aus Analysten steht“)
- Artifact-Slug **64e8ae02-eb0d-4586-bb4e-d01b9af5b4bb** (https://claude.ai/artifact/DTifeZEKsLKBjswzkm2Tqk), Dateien `app/desk/index.html`
  (Oberfläche) + `app/desk/data.json` (Daten, erzeugt mit `python -m tools.desk_app` aus den Repo-Dateien).
- Ansichten: Heute (Markt-Ampel, Kennzahlen, offene Ideen als Stop–Einstieg–Ziel-Leiter, Watchlist, **„Frag das Team“** – Claude
  beantwortet Fragen auf Basis der Desk-Unterlagen), Ideen + Auswertung + Schattenbuch, Watchlist, Analysen (Journale), Akten,
  Research, Kalender, Team & Regeln, **Mein Depot** (06.12.: privates Trade-Journal des Nutzers in der App-Datenbank unter
  `data/users/<id>/` – Trading-Depot 10.000 € und ETF-Fundament 7.000 €, Positionen mit Einstand, Gewinn/Verlust, CSV-Export,
  „Gekauft? Im Depot eintragen“ direkt an jeder Idee). Mini-Charts je offener Idee (Kurs mit Einstieg/Stop/Ziel, sobald Kurse in
  `data/desk/prices/` liegen) und Ampel-Verlauf. Fähigkeiten: `sample`, `desktop`, `db`, `user`. Die Depot-Daten sind privat –
  Claude-Sitzungen sehen sie nicht (nur wenn der Nutzer den CSV-Export teilt).
- **Aktualisieren:** Jede Sitzung führt am Ende `python -m tools.desk_app` aus und committet `app/desk/data.json`. Sind die
  Artifact-Werkzeuge (`mcp__claude-artifacts__*`) in der Sitzung vorhanden: `get_artifact` (Version) → `publish_files` mit slug,
  base_version, mode "patch", nur `data.json` (as "data.json"). Fehlen sie, aktualisiert Claude die App im nächsten Chat.
- Oberflächen-Änderungen (index.html) nur in der Aufbau-Sitzung, Layout und Stil beibehalten.

## 3. Qualitätsstandards
- Jede Zahl mit Quelle (Pressemitteilung, SEC-Meldung, IR-Präsentation, Transkript, seriöse Presse). Widersprechen sich Quellen →
  Primärquelle suchen oder die Zahl nicht verwenden.
- Thesen falsifizierbar formulieren: Katalysator, erwarteter Verlauf, Invalidierung.
- Kein Herdenverhalten mit eigenen früheren Ideen: Neue Information wird nüchtern bewertet; Ideen werden aber nie nachträglich
  geändert (Ausstieg nur nach den festen Regeln).
- Lernschleife: Jede geschlossene Idee bekommt ein Post-Mortem (These richtig? Timing? Glück/Pech? Was lernen wir?).
- Prozessänderungen nur datiert und vorwärts gültig (KONZEPT.md).

## 4. Datenbudget (Alpha Vantage Gratis: 25 Abfragen/Tag, 1/Sek.)
Tagesanalyse ≤ 10 · Abendanalyse ≤ 8 · Aufbau ≤ 4 · Wochenbericht (So) ≤ 15. Kurse nur für offene/neue Ideen und SPY.
Sonst Websuche/Webseiten (frei). Nichts verwenden, was Geld kostet.
**Nachtrag 06.12.2026 (Nutzer 06.12. abends: „so viele Daten wie geht sammeln und auswerten“):** Kursabrufe laufen über
`python -m tools.desk_data plan` (Reihenfolge: offene Ideen > Maßstäbe > Watchlist > Zahlen in 3 Wochen > Universum ohne Kurse >
älteste Bestände) und werden mit `python -m tools.desk_data ingest TICKER datei` eingespielt und in `data/desk/abrufe.csv`
protokolliert. Ein nicht verbrauchtes Sitzungsbudget darf für diesen Plan genutzt werden (Tagesgrenze 25 bleibt; Stand prüfen mit
`python -m tools.desk_data status`). **Freie Quellen ohne Kontingent** (Cloud-Umgebung „analyst-desk“, Hosts fred.stlouisfed.org,
www.sec.gov, data.sec.gov): `python -m tools.desk_sources all` lädt 15 FRED-Makroreihen, SEC-Form-4-Insidermeldungen des
US-Universums (inkrementell) und SEC-XBRL-Quartalszahlen. Stooq/Yahoo sind aus der Cloud nicht nutzbar (Browser-Prüfung bzw. nicht
freigegeben) – Kurse bleiben bei Alpha Vantage.

## 4b. Ständige Erlaubnis
Nutzer 05.12. 10:25: Eigene Verbesserungsideen selbst umsetzen. Grenzen: Annahme-Regel nicht aufweichen, Regeländerungen nur
datiert und vorwärts, nichts was Geld kostet, keine Trades/Konten. Jede Umsetzung kurz im Plan unten vermerken.

## 5. Aufbauplan (die Aufbau-Sitzung arbeitet ihn von oben ab und hakt ab)
- [x] Konzept, Annahme-Regel, Signal-Journal, Auswertung mit Placebo (05.12.)
- [x] Universum `desk/universe.csv` (Sektor/Branche je Wert) und Coverage-Vorlage (05.12.)
- [x] Compliance-Prüfung `tools/desk_check.py` (Schema, Nur-Anhängen über Git, Limits, Sektoren) (05.12.)
- [x] Red Team, kalibrierte Prognosen (Brier-Score) und Schattenbuch verworfener Kandidaten (KONZEPT-Nachtrag 05.12.)
- [x] **(Nutzer 05.12. 10:21: „alles abdecken, was bei Scalable gehandelt werden kann“) Universum als Trichter:** (erledigt 05.12., Abschnitt 6)
      Stufe 1 Screening über das gesamte Scalable-Angebot (US-, EU-/DE-Aktien, ETFs, Krypto-ETPs) mit freien Quellen
      (Top-Bewegungen, Earnings-Kalender, Nachrichten) → Stufe 2 Watchlist → Stufe 3 Coverage-Akte. `desk/universe.csv` um
      Spalte `markt` (US / XETRA / ETF / KRYPTO-ETP) erweitern und um DAX-/STOXX-50-Werte, Sektor-/Themen-ETFs und die
      großen Krypto-ETPs ergänzen. Hebelprodukte bleiben bis zur bestandenen Auswertung ausgeschlossen.
- [x] **Auswertung für Nicht-US-Märkte** (erledigt 05.12.: KONZEPT-Nachtrag 10:57, `MARKETS` in desk_eval; XETRA/EU freigegeben, Krypto-ETP gesperrt bis Kostenbeleg) (KONZEPT-Nachtrag vorher schreiben, gilt nur vorwärts): XETRA-Werte Einstieg
      Xetra-Eröffnung 09:00 (Veröffentlichung vor 08:55), Vergleich mit DAX/STOXX-600-ETF; Krypto-ETPs mit Kosten ≈ 2 % je Runde
      (Scalable-Aufschlag 0,99 % je Seite) und eigener Auswertungsspalte; Tests.
- [x] **Desk-Cockpit** als Web-App (06.12., siehe 2b); Ausbau 06.12. abends: Mein Depot (Datenbank), Mini-Charts, Ampel-Verlauf
- [x] Web-App 06.12.: Performance-Chart (Ideen kumuliert gegen SPY und Schattenbuch), Suche in Akten, „Desk-Idee gegen deinen Trade“
- [ ] Web-App nächste Stufe: Watchlist als Karten mit Ablaufdatum/Bedingungs-Fortschritt, Bitcoin-Bedingungen als Ampel-Checkliste, Kalender als Zeitleiste, Monatsbilanz-Ansicht
- [ ] ~~Desk-Cockpit~~ als Artifact (05.12.: zurückgestellt, bis erste Kurse in data/desk/prices/ liegen – ohne Kurse zeigt es nur
      leere Felder; Reihenfolge begründet geändert, Coverage/Kalender zuerst) (Dashboard-Typ, kostenlos, auf dem Handy nutzbar): Markt-Ampel, offene Ideen mit Stop/Ziel,
      Performance gegen SPY/Placebo, letzte Journale – von Tages-/Abendsitzung nach jedem Lauf neu veröffentlicht.
- [ ] Coverage-Dateien für alle Werte des Universums anlegen (je Sitzung 5–10, Kennzahlen + These + nächster Termin)
      – Stand 05.12.: 8/150 (ULTA, S, ORCL, AVGO, MU, COST, NKE, SAP.DE); Vorrang: Werte mit Zahlen in den nächsten 6 Wochen.
      – Stand 06.12.: 14/150 (+LULU, ADBE, JPM, BAC, NFLX, GS). Alle US-Werte mit Zahlen bis 19.01. haben jetzt eine Akte.
        Nächste Welle (Zahlen 20.–28.01.): JNJ, MS, BA, UNH, V, GEV, LRCX, META, MSFT, NOW, SBUX, TSLA, AAPL, GE, INTC, ISRG.
      Übersicht/Formprüfung: `python -m tools.desk_coverage` (neu 05.12., eigene Verbesserung).
- [ ] Earnings-Kalender des Universums `desk/kalender.md` (nächste 6 Wochen) pflegen – angelegt 05.12. (6 Termine, nur
      Werte mit Akte); **06.12.: US-Abgleich per EARNINGS_CALENDAR erledigt** (12 Termine bis 19.01., je beim Unternehmen
      bestätigt außer ORCL/NFLX/COST; AV-Antwort vermutlich gekürzt, 41 US-Werte ohne Eintrag). Offen: XETRA/EU über IR-Finanzkalender.
      **Lehre 06.12.:** AV-Termine/-Konsens sind Sekundärdaten (GS-Termin −2 Tage falsch, ADBE-Konsens falsch) → immer bestätigen.
- [x] **Eigene Verbesserung 06.12.: Datenbudget bei Unter-Agenten.** Begründung: Am 06.12. haben die drei Coverage-Unter-Agenten
      eigenständig Alpha Vantage abgefragt (≈ 10 Abfragen, genaue Zahl nicht protokolliert) – Budget von 4 je Sitzung überschritten.
      Ab jetzt: Aufträge an Unter-Agenten verbieten Alpha Vantage ausdrücklich (nur Websuche/Webseiten); Kurse/Termine holt die
      Hauptsitzung selbst und gibt sie mit. Die Coverage-Arbeit wird parallel an Unter-Agenten verteilt (je 2 Werte), Hauptsitzung prüft
      Stichproben (06.12.: NFLX, GS, LULU, ADBE gegen Quellenangaben gelesen).
- [ ] Offene Ideen: Mark-to-Market-Übersicht und automatische Post-Mortem-Vorlagen in `tools/desk_eval.py`
- [ ] Dashboard-Seite (Performance, offene Ideen, Ampel-Verlauf) als Artifact
- [x] (erledigt 06.12.: `desk/research/` – README mit Checkliste + 5 Themendateien, Belege [P]/[S]/[R]/[H]/[NG]; Befund: PEAD und
      Revisionen bei Großwerten nach Kosten kaum noch belegt → nur Filter; Insider-Cluster-Käufe vorn) Research-Bibliothek: Grundlagen-Paper zusammenfassen (PEAD, Analysten-Revisionen, Insider-Käufe, 52-Wochen-Hoch,
      Nachrichten-Sentiment/LLM, Event-Drift) → Checkliste, welche Muster der Desk bevorzugt
- [x] Watchlist-Mechanik: Kandidaten mit bevorstehendem Katalysator vormerken (`desk/watchlist.md`) (erledigt 05./06.12.: Regeln, Ablaufdatum, Archiv; Wochenbericht prüft Ablauf)
- [x] **Quant-Werkbank + Datensammler (06.12. abends, Nutzerwunsch „vollständige Analysten-App mit Empfehlungen, so viele Daten
      wie geht“):** `tools/desk_sources.py` (FRED, SEC Form 4, SEC XBRL), `tools/desk_data.py` (AV-Einspielen, Abrufprotokoll,
      Abrufplan), `tools/desk_quant.py` (Faktoren, **Basisrate** P(Ziel vor Stop) nur aus Kursen vor dem Einstieg, Stop/Ziel-Vorschlag
      2 ATR / 1,67×, Break-even-Trefferquote, Kandidaten-Radar, Insider-Cluster nach `desk/research/insider.md`, Quant-Makro-Ampel,
      Prognose-Labor Analyst vs. Basisrate). Web-App: neue Ansichten **Empfehlungen** (Desk-Ideen · Watchlist · Quant-Radar klar
      getrennt), **Markt & Makro**, **Daten**; „jetzt“-Punkt auf den Ideen-Leitern. Alles ist Information für das Team – keine Idee,
      keine Regeländerung, Annahme-Regel unverändert.
- [x] **Radar-Protokoll** `desk/radar_log.csv` (06.12. abends): täglich bis 5 freie Radar-Werte (Punkte ≥ 0,6, ≥ 60 Tage Kurse,
      keine Zahlen in 20 Handelstagen) mit Zeitstempel, nur anhängen (desk_check prüft), gleiche Auswertung wie Ideen, eigener
      Abschnitt in `docs/desk/auswertung.md` und in der App. Zählt **nicht** für die Annahme-Regel; zeigt nach 40 Fällen, ob die
      Analysten über das reine Radar hinaus etwas bringen. Dazu Branchenstärke (Median-RS 3M des Sektors, ab 2 Werten) im Radar
      und `python -m tools.desk_daily` (Tageslauf: Quellen, Radar-Protokoll, Auswertung, Quant-Bericht, App-Daten, Abrufplan).
- [ ] **Geplante Bausteine (Reihenfolge, Stand 06.12. abends):**
      1. *(läuft, 06.12.: 8/68 US-Werte; +LULU, ADBE)* Kursabdeckung: alle 68 US-Werte über den Abrufplan (≈ 3–8 je Tag), danach DAX-Werte (`.DEX`) – Voraussetzung für Radar,
         Branchenstärke und Basisraten mit 200-Tage-Linie.
      2. *(erledigt 06.12.: `desk_sources.classify_insiders` → `data/desk/insider/kaeufer.csv`; Routine-Käufe zählen im Radar halb)* Insider „opportunistisch vs. Routine“ (Cohen/Malloy/Pomorski): 3 Jahre Form-4-Historie je Insider, Routine = gleicher
         Monat in Vorjahren → nur opportunistische Käufe zählen im Radar.
      3. *(erledigt 06.12.: `desk_quant.calibration`, Tabelle im Prognose-Labor der App)* Kalibrierungs-Diagramm (Prognose-Bänder 0–20 %, 20–40 % … gegen echte Trefferquote) für Analysten, Basisrate und Radar.
      4. *(erledigt 06.12.: SEC 8-K Item 2.02 → `data/desk/earnings_8k.csv` (2.115 Meldungen), `desk_quant.earnings_reactions`,
         geschätzte nächste Termine (Vorjahresquartal + 52 Wochen) als Radar-Sperre, wenn der Kalender nichts weiß; App: Kalender)* Earnings-Reaktionsmodul: nach jedem Zahlentermin automatisch Gap, Volumen-Faktor, Tag-1-Drift und SEC-8-K-Link je Wert
         → Datenbasis für die Earnings-Analyse und spätere eigene PEAD-Messung bei Großwerten.
      5. *(Kalender erledigt 06.12.: FOMC/CPI/Arbeitsmarkt bis Feb. 2027 in `desk/kalender.md`; Messung wartet auf QUESTIONS.md)* Makro-Kalender (FOMC, CPI, Arbeitsmarkt) aus Primärquellen in `desk/kalender.md` + Messung „Einstieg am Ereignistag vs.
         Folgetag“ im Schattenbuch (wartet auf Nutzer-Antwort in QUESTIONS.md).
      6. Kongress-Trades und 13F-Bestände (SEC 13F frei) als weitere Flow-Säule.
      7. *(App-Monatsbilanz erledigt 06.12.: Ideen/Schattenbuch/Radar je Ausstiegsmonat; Bitcoin-Fortschritt steht in der Watchlist-Karte)* Monatsbericht-Vorlage + App-Ansicht „Monatsbilanz“; Bitcoin-Bedingungen als Ampel-Checkliste.
      8. *(offen: BaFin-Datenbank aus der Cloud nicht freigegeben – Host müsste in der Umgebung ergänzt werden)* Europa: Directors' Dealings (BaFin/Art. 19 MAR) als Insider-Quelle für DAX-Werte, sofern frei abrufbar.
- [ ] Monatsbericht-Vorlage (06.12.: erste Monatsbilanz als Abschnitt im Wochenbericht `docs/desk/wochenberichte/2026-12-06.md`; eigene Vorlage offen)

## 6. Universum als Trichter (seit 05.12.2026)
**Stufe 1 – Screening (jede Tages-/Abendsitzung, nur freie Quellen):** Top-Bewegungen (Alpha Vantage TOP_GAINERS_LOSERS, nur US),
Earnings-Kalender (`desk/kalender.md`), Nachrichten-Websuche, Deutsche-Börse-/Xetra-Meldungen, Ad-hoc-Mitteilungen (EQS/DGAP).
Gesucht wird im gesamten Scalable-Angebot; ein Treffer außerhalb von `desk/universe.csv` wird erst aufgenommen (eigene Zeile,
Commit vor der Idee). **Stufe 2 – Watchlist** (`desk/watchlist.md`): Kandidat mit benanntem Katalysator und Termin.
**Stufe 3 – Coverage-Akte** (`desk/coverage/<TICKER>.md`): Pflicht vor bzw. mit der ersten Idee.

`desk/universe.csv` – Spalten `ticker,name,sector,industry,markt,status,isin` (150 Werte, Stand 05.12.):
| markt | Inhalt | Ticker-Format | Anzahl |
|---|---|---|---|
| US | US-Aktien (Scalable über gettex/Xetra handelbar) | US-Kürzel | 68 |
| US-ETF | SPY, QQQ, IWM – **nur Vergleichsmaßstab** (`status=benchmark`): US-ETFs haben kein PRIIPs-Basisinformationsblatt und sind für Privatkunden in der EU in der Regel nicht kaufbar | US-Kürzel | 3 |
| XETRA | alle 40 DAX-Werte (Liste ariva.de/dax-40, Stand 04.12.2026; DAX-Überprüfung 04.12.2026 ohne Änderung, live.deutsche-boerse.com „Befesa steigt in den MDAX auf“, wirksam 21.12.) | Xetra-Kürzel + `.DE` | 40 |
| EU | Auswahl großer Eurozonen-Werte (Heimatbörse; Mitgliedschaft im EURO STOXX 50 nicht einzeln geprüft) | Kürzel + `.PA/.AS/.MC/.MI/.BR` | 23 |
| ETF | UCITS-Index-, Sektor- und Themen-ETFs (`status=pruefen`: Xetra-Kürzel/ISIN noch gegen justETF/Emittent prüfen – Abruf aus der Cloud am 05.12. blockiert) | Xetra-Kürzel + `.DE` | 13 |
| KRYPTO-ETP | CoinShares Physical Bitcoin, Bitwise Physical Ethereum, 21Shares Solana Staking (ISIN/WKN/TER laut de.scalable.capital/en/crypto; Ticker = WKN, `status=pruefen`) | WKN | 3 |

Hebelprodukte (Knock-outs, Optionsscheine, gehebelte ETPs) bleiben ausgeschlossen. **Ideen sind für `markt` US, XETRA, EU mit
`status=aktiv` erlaubt** (seit Nachtrag 10:57) – `tools/desk_check.py` (`FREIGEGEBENE_MAERKTE`) erzwingt das; Krypto-ETP bleibt gesperrt bis zum
Kostenbeleg. Bekannte Lücken: kein MDAX/SDAX, keine Nicht-Euro-Europäer (Schweiz, UK, Nordics),
Krypto-ETP-Liste unvollständig (Scalable nennt 32 ETPs).
