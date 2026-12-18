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

**Mitarbeiter-Agenten (Nutzer 08.12.2026: „ja so machen wir es“).** Seit 08.12. gibt es für fünf Rollen eigene Agenten mit eigener
Anweisung in `.claude/agents/`: `red-team` (prüft eine Idee **ohne** die Begründung des Erstellers), `earnings`, `makro`, `flow`,
`risiko`. Der Lauf selbst ist die Research-Leitung: er verteilt, sammelt, entscheidet. Aufruf über das Agent-Werkzeug
(`subagent_type` = Name; falls der Name in der Sitzung nicht bekannt ist: `general-purpose` mit dem Inhalt der Datei als Anweisung).
Einführung stufenweise wegen Nutzungslimit: **ab Do 10.12.2026** Red Team vor jeder neuen Desk-Idee (Tages- und Abendanalyse) und
Earnings-Analyst in der Abendanalyse für jeden Universumswert mit Zahlen am Tag (höchstens 2 je Abend). Makro, Flow, Risiko
folgen, wenn die Läufe eine Woche ohne Limit-Ausfall laufen (Entscheidung im Wochenbericht). Agenten schreiben nichts in die
Nur-Anhängen-Dateien und veröffentlichen nichts; das bleibt beim Lauf.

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

**Nachtrag 13.12.2026 – freie Quellen, Stand heute** (alle ohne Kosten; „Schlüssel“ = kostenloser Schlüssel im Schlüssel-Formular der
Umgebung, nie im Repo): Kurse Yahoo Finance (Chart-Schnittstelle; Alpha Vantage nur Ersatz) · FRED (Makro, US-Zinskurve) ·
SEC EDGAR (Form 4, 8-K/6-K, XBRL, 13F) · EZB Data API (Euro-Zinskurve) · Fed/EZB-RSS · CFTC (Positionierung) · FINRA (Leerverkaufsvolumen) ·
GPR-Index, GDELT · arXiv · **New York Fed** (SOFR/EFFR, seit 13.12.) · **Weltbank** (Länder-Makro, seit 13.12.) · Finnhub (Schlüssel;
Konsens, Kennzahlen, Vergleichswerte) · Tiingo (Schlüssel). **Nicht nutzbar:** Cboe (Seite verweigert Programme, 403), BaFin-Portal
(robots.txt verbietet Abruf), Stooq. Abruf-Ergebnisse und Lücken: `docs/desk/bloomberg_luecken.md`.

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
- [x] **Interface-Ausbau 12.12.2026 (Nutzer: „professionell, schöne Grafiken, interaktive Modelle“):** Markt-Heatmap (Startseite, Treemap nach Sektor/Börsenwert, 1 W/1 M/3 M/RS), neue Seite **Modelle** (Ideen-Rechner mit exakter Ergebnisverteilung, Monte-Carlo der Annahme-Regel, Klumpenrisiko-Korrelationsmatrix), interaktiver Depot-Chart (Lightweight Charts), Radar-Landkarte (Streudiagramm); **Stufe 2 (12.12. abends):** Sektor-Rotation (Startseite, Klick hebt Sektor in der Heatmap hervor), Wertpapier-Seite mit Überraschungs-Balken + Analysten-Ring + KGV gegenüber Vergleichswerten, Makro mit Zins-Chart USA/Euroraum (interaktiv) und COT-Verläufen als Kleindiagramme
- [x] Web-App nächste Stufe (erledigt, zuletzt 12.12.): Watchlist als Karten mit Ablaufdatum/Bedingungs-Fortschritt, Bitcoin-Bedingungen als Ampel-Checkliste, Kalender als Zeitleiste, Monatsbilanz-Ansicht
- [x] **Arbeitsliste 08.12.2026 (Aufbau):** (1) Läufe-Protokoll geprüft – erster Läufer-Eintrag 07.12. 21:41 (Abendanalyse,
      19 ok / 1 Fehler: `xlrd` fehlte, nachinstalliert). (2) *B6-Prüfung* `desk_geo.b6_status` + Schritt im Tageslauf + Test
      (Stand 07.12.: 7-T-Mittel 131,2 < Schwelle 185,6, letzte Kreuzung 24.07.2026 → kein Signal). (3) *Europa über SEC 6-K*:
      `desk_sources.fetch_earnings_6k` (SAP 16, FME 6, Qiagen 19 Ergebnis-Meldungen; SAP-Datum aus dem Text, da die 6-K bis
      zu 5 Tage später kommt) → Terminschätzung SAP ≈ 29.01.2027, FME ≈ 23.02.2027, Qiagen ≈ 05.02.2027 (nur Sperre, KONZEPT-
      Nachtrag 08.12.). (4) Akten LULU, ADBE, AVGO, COST mit „Vorschau 08.12.“ (Kurs, Konsens [S], Prüfpunkte).
- [x] **Verbesserungsliste 10.12.2026 (Nutzer: „du schreibst wieder eine Liste, welche du dann selbständig abarbeitest“)** – Anlass:
      Ausfall der Läufe am 09.12., Yahoo-Drosselung, fehlerhafte AV-Spanne SPY, 8-K-Leser-Fehler bei LULU:
  - [x] 1. Ausfallsicherheit: Arbeitsanweisung „Zwischenstände sofort committen“, Nachhol-Läufe mit `--art … (nachgeholt …)`, keine
        rückwirkenden Ideen; `desk_health` nutzt die angegebene Art und meldet verspätete Läufe als „verspätet (nachgeholt …)“ (gelb), Test (10.12.).
  - [x] 2. Yahoo-Drosselung: `yahoo_get` mit Wiederholung (8 s, 16 s), Wechsel query1/query2, zweite Runde für gedrosselte Werte (10.12.).
  - [x] 3. Plausibilität der Ersatzkurse: `desk_data.plausible` beim AV-Einspielen (Protokoll `kurs_abgelehnt.csv`), `correct_day` für
        protokollierte Umstellung auf Yahoo (`kurs_korrekturen.csv`, desk_check: nur anhängen). Korrigiert 10.12.: SPY 07.12., S/LLY/ULTA 07.–08.12.
  - [x] 4. 8-K-Leser: „updating … outlook to reflect softer …“ → gesenkt (stärker → angehoben); „maintain“ zählt nur, wenn es sich auf die
        Prognose bezieht. Neu gelesen 130 Meldungen: LULU bestätigt → **gesenkt**, DECK/MRVL (ältere Meldung) bestätigt → eingeführt; Tests (10.12.).
  - [x] 5. Earnings-Werkzeug `tools/desk_earnings.py`: je Universumswert mit 8-K/6-K der letzten Tage eine Vorlage (gelesene Kennzahlen,
        Prognose-Signal, Reaktion in ATR, Trend 50T/200T, Basisrate/Break-even, Watchlist-Bezug); am Ende jedes Tageslaufs gedruckt, Test (10.12.).
  - [x] 6. Watchlist-Alarme `tools/desk_alarme.py` + `desk/watchlist_alarme.csv` (Schluss über/unter, über/unter 50T, mit Ablauf) und offene
        Ideen ≤ 1 ATR an Stop/Ziel → App „Neu seit gestern“ (Art „Alarm“), Tageslauf, Push; Test. Erster Treffer: NFLX B1 (10.12.).
- [x] **Scout: Datenquellen in die Breite (10.12.2026 abends, Nutzer: „vor allem am Inhaltlichen arbeiten, Datenquellen, Qualität
      und Umfang, um Ideen zu scouten“).** `tools/desk_scout.py`, Tageslauf, App-Reiter SCOUT. Bisher sah der Desk nur 150 Werte;
      jetzt alle US-Firmen mit Kürzel an Nasdaq/NYSE/CBOE (SEC `company_tickers_exchange.json`). Nur freie SEC-Primärquellen:
      1. *Insider-Käufe marktweit:* SEC-Quartalsindex (`full-index/…/form.idx`, nachts aktualisiert; die Tagesindizes antworten
         aus der Cloud mit 403) → jede Form-4-Meldung börsennotierter Firmen (4 Fäden ≈ 7 Anfragen/s, SEC-Grenze 10/s), Käufe am
         offenen Markt (Code P) → `data/desk/scout/insider_kaeufe.csv`. Cluster ohne 10b5-1-Pläne, Kurs ≥ 1 $, je Insider ≥ 10 T$
         (TSM: 30 Kleinstkäufe gleicher Kurs/Tag = Mitarbeiterprogramm → zählt nicht).
      2. *Neue 13D-Beteiligungen* (über 5 % mit möglicher Einflussabsicht) → `aktivisten.csv`; erster Lauf 88 in 30 Tagen.
      3. *Umsatzwachstum marktweit* aus SEC XBRL Frames (ein Abruf je Kennzahl und Quartal für alle Firmen): Wachstum zum
         Vorjahresquartal, Beschleunigung, Gewinnwende → `wachstum.csv` (4.400 Firmen, 2.994 mit Wachstum, CY2026Q3). Qualität:
         Vorjahreswert immer aus **demselben** Umsatz-Konzept (sonst Scheinwachstum durch Konzeptwechsel); Gegenprobe gegen die
         Universums-Quartalszahlen 49 gleiche Quartale, 0 Abweichungen > 2 Pp. Grenzen: Firmen, deren Geschäftsjahr im Quartal
         endet, fehlen (10-K ohne Quartalswert, z. B. AAPL); Zukäufe erscheinen als Wachstum.
      4. *Kandidaten* = Punkte (Insider-Cluster 3–5, 13D 2, Umsatz beschleunigt und schon im Vorquartal ≥ 10 % 1,5, dazu Gewinnwende 0,5; > 300 % zählt nicht) + Kurslage aus Yahoo für die besten
         60 (über 200T +1, unter −1, nahe Hoch +0,5, Stärke 3 M +0,5); handelbar nur ab 5 $ und 5 Mio. $ Ø-Tagesumsatz. Gewichte aus
         `desk/research/` gesetzt, **nicht** optimiert. Protokoll `desk/scout_log.csv` (bis 10/Tag, nur anhängen, desk_check) →
         Auswertung wie Radar ab 40 Fällen. Keine Ideen: Aufnahme ins Universum und Prüfung bleiben Sache des Teams.
      5. Datenqualität (`desk_dq.check_scout`): Alter, unplausible Käufe, Ausreißer > 300 %, Gegenprobe Frames ↔ companyfacts.
      6. *(10.12. spät)* Zusatzmerkmale Rückkauf/Verwässerung (Aktienzahl zum Vorjahr) und operative Marge; Scout-Vorwärtstest
         (`desk_scout.auswertung`, 20 Handelstage gegen SPY); Steckbriefe Top 5 (Insider einzeln, 8-K-Liste, Umsatz). Abruf nur in
         Aufbau/Abend (Frist 15:25 der Tagesanalyse).
      7. *(10.12. spät)* **Historischer Test B7** (PREREG-Nachtrag 10.12., `tools/desk_insider_test.py`): Insider-Cluster marktweit
         2016–2026 **nicht bestanden** (OOS Ø −0,14 % netto, unter Placebo und SPY; IS positiv → Zerfall). **Nachtrag (datiert,
         vorwärts):** Scout-Gewicht Insider-Cluster 3–5 → 1,5–2,5, 13D 2 → 1,5; kein Scout-Signal gilt als belegt.
- [ ] **Verbesserungsliste 12.12.2026 (Nutzer: „passt alles“; Reihenfolge 1 → 5 → 2 → 3 → 6 → 4 → 7 → 8)**
  - [x] Vorab: Krypto-ETPs freigegeben (KONZEPT-Nachtrag 12.12.), B9-Vorwärtsmessung, FOMC-/CPI-Folgetag-Messung
  - [x] 1 B10 Rückkauf/Verwässerung – 12.12.: nicht bestanden (`docs/desk/backtest_b10.md`), Scout-Bonus 0,5 → 0,25
  - [x] 5 Kurslücken erkennen und gezielt nachladen – 12.12.: `tools/desk_luecken.py`, Tageslauf-Schritt nach den Kursen (12.12.: 0 Lücken)
  - [x] 2 Scout-Merkmale vorwärts messen – 12.12.: `desk_scout.nach_merkmal` (9 Merkmale aus dem Protokolltext), App-Tabelle im Scout; Urteil je Merkmal ab 40 fertigen Fällen
  - [x] 3 Ausgangs-Anzeige – 12.12.: Abstand Stop/Ziel in ATR + Hinweise (nahe Stop/Ziel, Zeitausstieg ≤ 3 T) in Auswertung und Ideen-Karte; Post-Mortem-Vorlage legt der Tageslauf jetzt automatisch an (überschreibt nie)
  - [x] 6 Wirtschaftskalender – 12.12.: `tools/desk_wirtschaft.py`, Termine mit Quelle (Fed/BLS/BEA), Ist aus FRED (+PAYEMS, CPILFESL), SPY am Tag, App „Kalender“
  - [x] 4 edgartools-Gegenprobe – 12.12.: `tools/desk_gegenprobe.py`, wöchentlich im Tageslauf (Aufbau/Abend); erster Lauf 17/17 gleich (12 Form 4, 5 8-K)
  - [ ] 7 Akten fürs Universum (5 je Aufbau), Kalender 6 Wochen lückenlos – **laufend**: 12.12. Akten MS, UNH, JNJ, INTC, GE, ISRG, BA, ABBV, LLY, CMG, DIS, WMT, HD, TGT, V, MA (+ Vorschauen ORCL/MU/NKE); **alle 69 US-Werte haben eine Akte** (39 als automatischer Entwurf, `tools/desk_akte.py` – Thesen von Hand ergänzen); 13.12. (Aufbau): EU-Akten BAYN.DE, CON.DE, QIA.DE (Übernahmeziel EQT 46,50 € → Status „prüfen“), MRK.DE, HEN3.DE; Termine Bayer 24.02. und Continental 02.03.2027 bestätigt (Firmen-Finanzkalender); später ZAL.DE, FRE.DE, SHL.DE; 14.12. (Aufbau): DAX-Akten SIE.DE, ALV.DE, DTE.DE, IFX.DE, RHM.DE, MUV2.DE, BAS.DE, BMW.DE, MBG.DE, DBK.DE, ADS.DE, DHL.DE, EOAN.DE, RWE.DE (IR-Seiten nicht direkt abrufbar → Zahlen aus Suchauszügen der Firmenseiten, so gekennzeichnet); Termine Siemens 11.02., Telekom 25.02., Munich Re 25.02., BASF 26.02., adidas 03.03., DHL 05.03.2027 bestätigt; offen: XETRA/EU (Universum inzwischen 155 EU-Werte, davon 29 mit Akte; 17.12.: DB1.DE, VNA.DE, BEI.DE, HNR1.DE (keine 2027-Termine gefunden → gesperrt)); 18.12. (Aufbau, Schwerpunkt US-Tech laut Nutzer 17.12.): TSM aus SEC 6-K (Q3, Monatsumsatz, Texas-Fab) + Ausblick/Einordnung aus 8-K für NET, ANET, APP, SNPS, KLAC, SHOP, CDNS, FTNT, MDB; Finnhub-Heimatwährung (TSM/NVO) erkannt und in App/Akten gekennzeichnet; 8-K-Leser kennt „Prognose gegeben“; BMW/ALV/DBK/IFX-Termine weiter unbestätigt, Kalender MS 14.01. + Arbeitsmarkt 08.01. bestätigt (UNH/JNJ noch ohne Firmenmeldung); weiter je Aufbau
  - [x] 8 App – 12.12.: Karten/Zeitleiste/Monatsbilanz gab es schon; Fortschritt liest jetzt den **neuesten** Stand (vorher ältesten), Resttage bis Ablauf; Wirtschaftskalender, B7–B10 in Tests, Scout je Merkmal
- [ ] **GitHub-Recherche 12.12.2026 (Nutzer: „GitHub nach nützlichen Repos durchsuchen“)** – Bewertung in `docs/desk/github_recherche_2026-12-12.md`:
  - [x] ~~`pandas_market_calendars` statt `BDay`~~ **geprüft 12.12., zurückgestellt:** Einstieg/Ausstieg rechnen bereits auf den echten Kurstagen der Kursdateien
        (`desk_eval.entry_day` + `searchsorted`); `BDay` steckt nur in Anzeigen und Sperrfenstern (±1 Feiertag). Nutzen gering, keine neue Abhängigkeit.
  - [x] `edgartools` als Gegenprobe zu unseren SEC-Lesern (Form 4, 8-K) – 12.12.2026 umgesetzt
  - [x] PEAD-Methodik (Gow, far_book) in `desk/research/pead.md` (12.12.); PREREG-Test folgt als eigene B-Nummer
  - [ ] ab Jan. 2027: `alphalens-reloaded` fürs Merkmals-Labor; Fama/French nur nach Klärung des Hosts
- [ ] **Terminal-Richtung (Nutzer 08.12.2026: „der Desk soll perfekt werden, ähnlich wie ein Bloomberg-Terminal – in diese
      Richtung“).** Nur freie, erlaubte Quellen; kein Nachbau fremder Marken/Oberflächen, nur die Arbeitsweise. Reihenfolge
      (jeder Punkt einzeln fertig, getestet, in der App):
  - [x] Befehlszeile: Kürzel + Enter (TOP, ECO, WEI, IDEE, EMP, PORT, WL, RES, BT, AKT, DQ, Ticker; „?“ = Hilfe) (08.12.)
  - [x] Wert-Ansicht mit Unterseiten per Befehl (10.12.): `TICKER DES` (Überblick), `GP` (Kurs gegen SPY, 1M/3M/6M/1J, beide auf 0 %),
        `FA` (Quartalszahlen + Pressemitteilung), `ERN` (Zahlen-Reaktionen + Ideen), `HDS` (Insider, 13F, Leerverkäufe), `CN` (8-K-Meldungen).
        Befehlszeile: „ULTA GP“ + Enter, „ULTA “ zeigt alle Unterseiten; Reiter auf der Wertpapier-Seite. Geprüft im Browser (Playwright).
        Offen: Vergleich gegen Sektor-ETF, FA als Mehrquartals-Tabelle (XBRL-Historie liegt im Desk nur als letztes Quartal vor).
  - [x] Monitor (10.12., Befehl MON, `tools/desk_monitor.py`): 8 Indizes, 9 Sektor-/Themen-ETFs, 7 Zins-/Kreditreihen, Dollar, USD/EUR,
        Öl – 1T/1W/1M als Farbtabelle mit Datum und Quelle je Zeile. Gold und Bitcoin ohne freie Tagesreihe → als Lücke ausgewiesen.
  - [x] Börsengänge (10.12., `tools/desk_ipo.py`): täglich SEC-Liste aktueller 424B4-Prospekte; IPO = S-1/F-1 ohne 10-K/20-F
        (Folgeemissionen übergangen); Ticker/Börse aus SEC `company_tickers_exchange.json`; `data/desk/boersengaenge.csv` (nur anhängen).
        Handelstage ab Prospekt aus Yahoo (`data/desk/ipo_kurse/`); ab 20 Tagen „Aufnahme ins Universum prüfen“ in „Neu seit gestern“.
        Aufnahme selbst bleibt Handarbeit der Sitzung (FIRMA §6). Start: ARXS (09.12.), ANT (19.11., 14 Tage – frühestens ≈ 18.12.).
  - [x] Nachrichten-Leiste (11.12.): zweite Zeile unter der Kurszeile mit den 14 neuesten Meldungen (Zeit, Wert-Link, Quelle-Link, NEU);
        Feed `desk_feed` um SEC 6-K, Fed/EZB, GDELT-Konfliktschlagzeilen, Börsengänge und Umsatz/Prognose aus der Pressemitteilung erweitert,
        Sektor je Wert; Ansicht Meldungen mit Sektor-Filter. „Vom Desk gesehen“ übernimmt frühere Zeitpunkte aus den Protokollen der Quellen.
        Nebenbei: App liest die **letzte** Ampel-Zeile des Tages (Abendanalyse 10.12. → ROT). Tests.
  - [x] Screener `FILTER` (10.12., Entwickler-Sitzung): 131 Werte, Filter Sektor/Region/200T/Sperre/Insider/RS/Umsatz, Vorlagen
        (Momentum, Nahe Hoch, Überverkauft, Wachstum, Insider-Käufe, Frei & stark), sortierbar; kein KGV (nur letztes Quartal im Desk).
        Ursprünglicher Plan: Screener mit Befehl `EQS`-ähnlich, aber eigener Name `FILTER`: Universum nach Kennzahlen filtern (Radar-Score, RS, Abstand
        zum Hoch, KGV/Umsatzwachstum aus XBRL, Leerverkaufsanteil, Insider), Ergebnis als sortierbare Tabelle.
  - [x] Wirtschaftskalender mit Erwartung/Ist (BLS/BEA/Fed-Termine, FRED-Werte nach Veröffentlichung) und Marktreaktion. (12.12.2026)
  - [x] Korrelation/Risiko je Depot: Beta, Klumpenrisiko nach Sektor, Szenario „SPY −5 %“ für Papier- und eigenes Depot. (10.12., Entwickler-Sitzung: Ansichten PAPIER und DEPOT, Beta aus 120 Handelstagen gegen SPY, Schätzung.)
  - [x] Tastatur zuerst: Tastenkürzel für alle Ansichten, dichte Darstellung (Kompakt-Modus), dunkles Farbschema als Option. (10.12., Entwickler-Sitzung: Tasten 1–9, T = Farbschema, K = Kompakt-Modus, / = Befehlszeile.)
  - [x] Alarme (nur Hinweise, keine Orders): Watchlist-Bedingung erfüllt, Stop/Ziel einer Idee nahe → „Neu seit gestern“ und Push
        (10.12., `tools/desk_alarme.py`; neue 8-K zu offenen Werten zeigt „Neu seit gestern“ schon als „Zahlen“).
      Grenze ehrlich: keine Echtzeitkurse (frei nur Tagesdaten/verzögert), keine Analystenschätzungen in der Breite, keine
      Chat-/Handelsfunktionen. Jede Zahl bleibt mit Quelle und Stand.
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
- [x] Offene Ideen: Mark-to-Market-Übersicht und automatische Post-Mortem-Vorlagen in `tools/desk_eval.py` (12.12.: im Tageslauf aktiv)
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
- [x] **Evaluations-Ausbau (06.12. spät, Nutzer: „weitere Evaluationsprozesse und Daten, Liste abarbeiten“)** – alles Information,
      keine Regeländerung, Annahme-Regel unverändert:
      1. *(erledigt)* Datenqualitäts-Prüfung `tools/desk_dq.py` → `docs/desk/datenqualitaet.md` + App „Daten“ (Fehler/Warnung/Hinweis
         je Datei: doppelte Tage, OHLC-Widersprüche, Lücken gegen SPY-Kalender, Sprünge > 25 %, veraltete Reihen, Quartalszahlen,
         Form-4-Datumsfehler). Erster Lauf: 0 Fehler, 4 Warnungen (CRWD/NVO/SPOT/TJX ohne Umsatzreihe), 4 Hinweise.
      2. *(erledigt)* Verlauf je Idee: MAE/MFE, verbrauchter Stop-Anteil, erreichter Ziel-Anteil (`tools/desk_stats.py`).
      3. *(erledigt)* Zerlegung Markt/Auswahl: Beta aus 120 Handelstagen vor Einstieg, Alpha = netto − Beta × SPY.
      4. *(erledigt)* Statistische Sicherheit: Bootstrap-90-%-Band des Ø, P(Ø > 0), nötige Anzahl Ideen für +0,5 % (einseitig 95 %,
         80 % Trennschärfe). Befund: bei angenommenen 6 % Streuung je Idee (Stop ≈ −5 %, Ziel ≈ +8 % → Ergebnisse meist zwischen
         −5 % und +8 %) ≈ 891 Ideen – die 40 der Annahme-Regel sind eine Mindestschwelle, kein statistischer Beweis.
      5. *(erledigt)* Marktlage-Protokoll `desk/regime_log.csv` (Quant-Ampel + VIX/HY/Kurve/10J/Dollar/SPY, einmal je Tag, nur
         anhängen, desk_check prüft) → Ergebnisse nach Ampel am Einstiegstag.
      6. *(erledigt)* Tägliche Schnappschüsse `data/desk/snapshots/JJJJ-MM-TT.csv` (150 Ticker: Quartalszahlen, SUE, Aktienzahl,
         Insider 90 T., Radar-Merkmale) – nie überschrieben; Merkmals-Labor (Spearman-IC gegen 20-Tage-Überrendite) misst ab
         Januar 2027, welches Merkmal tatsächlich vorhersagt.
      7. *(erledigt)* SUE ohne Analystenschätzung (Foster/Olsen/Shevlin 1984; saisonaler Random Walk, nur frühere Differenzen)
         aus SEC XBRL – 56/68 Werte. Nur Anzeige (Radar, Daten); geht erst in die Radar-Punkte, wenn das Merkmals-Labor es belegt.
      8. *(erledigt)* Aktienzahl-Änderung ≈ 1 Jahr (dei:EntityCommonStockSharesOutstanding) als Rückkauf-/Verwässerungsmaß, Splits
         (< −33 % oder > +50 %) werden verworfen – 57/68 Werte. Auffällig: CRM −15 %, PYPL −11 %; TSLA +19 %, PANW +18 % (prüfen).
      9. *(erledigt)* FRED +4: NFCI, Investment-Grade-Aufschlag (BAMLC0A0CM), 3-Monats-Schatzwechsel (DTB3), Uni-Michigan-Stimmung.
      Alles im Tageslauf `python -m tools.desk_daily`; Berichte `docs/desk/statistik.md`, `docs/desk/datenqualitaet.md`.
- [x] **Oberfläche (06.12. spät, Nutzer: „denke auch an das Interface“):** Wertpapier-Ansicht `#wert/TICKER` (Kurschart mit
      50/200-Tage-Linie und Stop/Ziel der offenen Idee, Kennzahlen, Quartalszahlen gegen Branchen-Median, SUE, Aktienzahl,
      Insider 12 Monate je Meldung, Zahlen-Reaktionen + 8-K-Links, Ideen/Radar-Einträge, Datenqualität, Akte); Suche im Kopf
      (Ticker/Name, Taste „/“, Pfeile + Enter); jeder Ticker in Tabellen führt zur Wertpapier-Ansicht; Datenstand je Quelle +
      Datenqualität in der Kopfzeile; Navigation zweistufig (Hauptansichten + Archiv), nichts mehr abgeschnitten.
- [x] **Kursquelle Yahoo Finance (06.12. spät, Nutzer-Entscheidung: „Nasdaq + Yahoo“):** Hosts in der Umgebung freigegeben
      (vom Nutzer bestätigt). Nasdaq antwortet ohne Browser-Kennung nicht – wird **nicht** vorgetäuscht, also nur Yahoo
      (inoffizielle Schnittstelle ohne Schlüssel, kann ausfallen). `desk_sources.fetch_prices`: 147/150 Werte, 2 Jahre
      Tageskerzen (US, Xetra, EU, ETFs; Krypto-ETPs fehlen bei Yahoo). Bestehende Tage werden nie überschrieben; neue nur, wenn
      Yahoo an gemeinsamen Tagen mit dem Bestand übereinstimmt (Median < 0,5 %; alle 8 AV-Dateien: Abweichung 0,0 %).
      Herkunft je Datei: `data/desk/kursquellen.csv`. Tageslauf lädt 1 Monat nach; Alpha Vantage nur noch Gegenprobe/Ersatz.
      Folgeänderungen (datiert, vorwärts): Radar-Stärke gegen den Maßstab der eigenen Börse (EXS1.DE/EXW1.DE statt SPY);
      Nicht-US-Werte ohne bekannten künftigen Zahlentermin sind im Radar gesperrt; Basisrate höchstens 50 % Empirie (sonst trägt
      sie mit 2 Jahren Kursen den Trend dieses einen Abschnitts); Datenqualität prüft Lücken gegen den Kalender der eigenen Börse.
      App: Kursreihen je Wert in `app/desk/kurse/<TICKER>.json` (lädt beim Öffnen), data.json bleibt ≈ 0,6 MB.
- [x] **Trading-Desk-Ausbau mit Ideen aus dem Bot (07.12.2026, Nutzerauftrag „Trading-Desk … Scalable“, s. QUESTIONS):**
      1. *Backtest-Labor* `tools/desk_backtest.py`. Bot-Regeln übernommen: Vorab-Registrierung
         `docs/desk/PREREG_2026-12-07_backtests.md` (vor dem Lauf committet), IS bis 2021 / OOS ab 2022, Placebo (200 Ziehungen),
         Kosten aus Scalable-Gebühr + Spread nach Liquidität + Slippage, Prüfung mit 1,5× Kosten, Varianten-Zähler
         `desk/backtest_varianten.csv` (nur anhängen). Strategien: B1 RSI(2)+SMA200 (Bot K4/K36), B2 dazu HMM-Regime (K61),
         B3 Turn-of-Month (K21), B4 52-W-Hoch/Momentum. Daten: 10 Jahre Yahoo in `data/desk/history/` (getrennt von den
         Auswertungskursen). **Ergebnis 07.12.: keine der vier besteht** (Bericht `docs/desk/backtests.md`, App → Tests). Wird
         wöchentlich im Tageslauf neu gerechnet; die Annahme-Regel bleibt unberührt.
      2. *Instrumenten-Stamm* `tools/desk_instruments.py`: Anlageklasse, Region, Branche, Währung, Liquidität (Umsatz 60 Tage),
         Zeithorizont, Datenabdeckung, Scalable-Status (Pflege `desk/scalable_handelbarkeit.csv`, keine offizielle Gesamtliste).
         Indizes als Indikatoren (^GSPC, ^NDX, ^RUT, ^VIX, ^GDAXI, ^MDAXI, ^STOXX50E, ^N225; `data/desk/indizes/`). App → Instrumente
         mit Filtern und Abdeckung/Lücken; Markt & Makro → Indizes.
      3. *Ordervorschau + manuelle Übergabe* `tools/desk_order.py`, `desk/broker.json` (öffentliche Konditionen, unbestätigt),
         `docs/desk/BROKER.md`. Scalable bietet offiziell MCP und CLI. Der Desk erzeugt nur die Vorschau und nie die Bestätigung,
         speichert keine Zugangsdaten und macht keine Verbindung zu Scalable. App: Idee → „Warum hier · Risiken · offene Fragen ·
         Ordervorschau“.
      4. *Meldungs-Feed mit Herkunft* `tools/desk_feed.py`: Quelle, Veröffentlichung, erster Abruf durch den Desk
         (`data/desk/feed_gesehen.csv`, nur anhängen), neu/bekannt, Verzögerung je Quelle. App → Meldungen.
      5. *Heute → Lagebild*: Kacheln Märkte, Instrumente, Ideen, Meldungen, Tests, Datenstatus, jeweils mit Stand.
- [x] **Papierdepot mit Tagesidee (07.12.2026, Nutzer: „eine Idee pro Tag mindestens … selbständig in der Datenbank kaufen,
      um es zu simulieren“; KONZEPT-Nachtrag 07.12.):** `tools/desk_paper.py` und `desk/papier.csv` (nur anhängen, desk_check
      prüft: eine Tagesidee je Tag, gültige Zeilen). Der Tageslauf legt Mo–Fr die Tagesidee an: Desk-Idee des Tages oder
      sonst der stärkste freie Radar-Kandidat. Kauf, Stop, Ziel, Bargeld und Kosten werden bei jedem Lauf aus den Kursen
      nachgerechnet. App: Heute → „Idee des Tages“ (vorgeschlagen → simuliert gekauft → geschlossen), Ansicht „Papierdepot“
      (Depotwert gegen SPY, offen/wartend, abgeschlossen). Erste Tagesidee P-20261207-1 LLY (vor US-Eröffnung gepusht).
- [x] **Zusatzquellen (07.12.2026, Nutzer: „implementiere die komplette liste“; KONZEPT-Nachtrag 07.12. – nur Information):**
      1. *Pressemitteilungen lesen* `tools/desk_8k.py` → `data/desk/pressemitteilungen.csv` (je Wert die letzten zwei 8-K 2.02,
         Anlage 99: Umsatz J/J, EPS und Vorjahr, Prognose angehoben/gesenkt/bestätigt/eingeführt/keines, Kernsätze).
      2. *Geopolitik* `tools/desk_geo.py`: GPR-Tagesindex (`data/desk/geo/gpr_daily.csv`), GDELT-Themen Krieg, Sanktionen,
         Zölle, Öl (3 Monate) und Konflikt-Schlagzeilen 24 Std.; eigene SPY-Prüfung ohne Filterwirkung.
      3. *Notenbanken + Forschung* `tools/desk_cb.py`: Fed (Geldpolitik) und EZB (Presse) per RSS, arXiv q-fin.TR/PM/ST/CP
         (`data/desk/notenbank_gesehen.csv`, `data/desk/arxiv_gesehen.csv`, beide nur anhängen, desk_check prüft).
      4. *Leerverkaufsvolumen* `tools/desk_finra.py` → `data/desk/finra_short.csv` (≈ 1 Jahr, z-Abweichung 5 T gegen 60 T).
      5. *Institutionen* `tools/desk_13f.py` → `data/desk/inst_13f.csv`, `cusip_map.csv`, Verdichtungen `data/desk/13f/`
         (monatlich im Tageslauf, wenn älter als 30 Tage).
      6. *Telefonkonferenzen* `tools/desk_av.py transkript <json>`: AV-Transkript → Stimmung Firma/Analysten, Unsicherheitswörter.
      App: Markt & Makro → „Geopolitik & Notenbanken“; Meldungen → „Pressemitteilungen gelesen“; Research → „Neue Forschung
      (arXiv)“; Wertpapier-Ansicht → „Weitere Quellen“.
- [x] **Verbesserungsliste 07.12.2026 abends (Nutzer: „arbeite die liste eigenständig ab“):**
      1. *Gesundheit der Läufe* `tools/desk_health.py`, `data/desk/laeufe.csv` (nur anhängen), App → Kopfzeile „Läufe“ und
         Daten → „Geplante Läufe“. 2. *GitHub Actions* `.github/workflows/pruefung.yml`: Tests + desk_check bei jedem Push.
      3. *Zusatzquellen testen:* PREREG-Nachtrag B5/B5v/B6 (vor dem Lauf committet), Ergebnis in `docs/desk/backtests.md`.
      4. *8-K-Leser vermessen* `docs/desk/pruefung_8k.md`; Umsatz/EPS in der App vorrangig aus XBRL.
      5. *Exakte Zahlentermine* `tools/desk_termine.py` (Alpha-Vantage-Kalender, gezielt; Nasdaq blockiert Automaten).
      6. *Heute → „Neu seit gestern“*. 7. *Transkripte nach Zahlen* (`desk_av plan`, Vergleich zum Vorquartal).
      8. *Europa:* geprüft, offen (Hosts gesperrt, s. HANDOFF/QUESTIONS). 9. *Papierdepot* Wechselkurs zum Tageskurs,
      Auswertung nach Herkunft. 10. *Monatsbericht* `tools/desk_monat.py` → `docs/desk/monatsberichte/`.
      11. *App-Daten verschlankt* (≈ 1 MB).
- [x] Monatsbericht-Vorlage: `tools/desk_monat.py` (07.12.2026, s. o.)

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
