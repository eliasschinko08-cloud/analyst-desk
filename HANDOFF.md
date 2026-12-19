# HANDOFF
> **19.12.2026 ≈ 17:20 Berlin – Haupt-Sitzung (Nutzer 2–3 h weg, Arbeitsliste A1–A9, Reihenfolge „abwechselnd“):** **Regel-Nachtrag 19.12.2026 (1)** (gilt ab
> 21.12.): Ideen ab **500 Mio. $** Börsenwert (Tagesumsatz ≥ 20 Mio. $ bleibt), neue Börsengänge ab **20 Handelstagen** mit vollem Risiko, gekennzeichnet „ohne Statistik“
> (`desk_signale` MIN_TAGE 20/STAT_TAGE 60, Radar MIN_HIST 20, Papierdepot MIN_DAYS 20); ANT steht jetzt im Radar (LONG, gesperrt wegen unbestätigtem Zahlentermin).
> **App „19.12. j“:** Phosphor-Duotone-Symbole, Reiter auf der Wert-Seite (kleben beim Scrollen), Handy-Reiterleiste, interaktive **Weltkarte** (Land wählen →
> Leitindex, Währung, Makro, Universumswerte; Zoom per Mausrad/Tasten), **Werkzeuge** (`#werkzeuge`, Module `app/desk/mod/*.js`: Screener, Korrelation & Sektoren,
> Zahlen-Reaktionen, Positions- & Risikorechner, Was-wäre-wenn) – von der Wert-Seite mit Ticker aufrufbar (`#werkzeuge/rechner/NVDA`). **Volumen** im Kerzenchart
> (`kurse/<T>.json` Feld 8), **Watchlist-Kacheln** (30 Tage) auf Start, **Heatmap-Zoom** je Sektor, einheitliche leere Zustände.
> **Daten:** Akten-Entwürfe CHKP/DLR zeigen das neuere Quartal aus 10-Q/6-K (`desk_akte --luecken`, Quelle verlinkt); **Zahlentermine aus zwei Quellen** abgeglichen
> (Anbieter/Kalender gegen eigene SEC-8-K-Schätzung: 58 übereinstimmend, 4 „prüfen“: CAT, COIN, JNJ, GS-Schätzung). pytest 269 grün (ohne ESEF), desk_check ok,
> 31 Ansichten × 2 Breiten fehlerfrei. **Offen:** ESEF-Leser (Agent läuft, Dateien noch nicht committet), Kühlungs-Thema/Bitcoin ohne Kacheln (kein Universumswert).
> **Nachtrag ≈ 19:30 – ESEF (A2):** `tools/desk_esef.py` liest Kennzahlen europäischer Werte aus ESEF-Berichten (filings.xbrl.org, frei, robots: ≥ 2 s
> Abstand, hier 2,5 s). Ticker → LEI nur bei exakt gleichem Namen (`data/desk/esef/lei.csv`, 105 Zuordnungen mit Suchnachweis), Kennzahlen ohne Dimensionen
> (`data/desk/esef/kennzahlen.csv`, 1960 Zeilen, 82 von 141 Europa-Werten). Cache `data/desk/esef/cache/` (~57 MB, .gitignore). **Lücke:** deutsche Firmen haben in
> der Datenbank keine Berichte (SAP, Siemens … → keine Zahlen); Schweiz berichtet nicht nach ESEF; einige Firmen nur bis 2022–2024 (Intesa 2022, Prosus 03/2024,
> LVMH/Enel/UniCredit 2024). App: Wert-Seite Feld **„Geschäftszahlen“** (`D.quant.esef`, letzte 3 GJ + neueste Teilperiode + Bilanzstichtag, Bericht verlinkt,
> gelbe Marke wenn neuester Bericht vor GJ 2025). Auffrischen von Hand: `python -m tools.desk_esef` (Netz wackelig, Lauf ohne Cache ≈ 2 h; mit Cache schnell).
> Air Liquide ohne LEI-Treffer. pytest 284 grün.
> **Nachtrag ≈ 20:15 – DE-Jahreszahlen (Nutzer: „such eine Quelle für deutsche Jahreszahlen“):** `tools/desk_de_zahlen.py` – SEC 20-F (companyfacts,
> primär) für SAP, Deutsche Bank, FMC; **Yahoo-Fundamentals-Zeitreihen als gekennzeichnete Sekundärquelle** für die übrigen 35 DAX-Werte →
> alle 40 Xetra-Werte haben jetzt Geschäftszahlen. Abgleich Yahoo gegen ESEF/SEC gemessen (`data/desk/de_zahlen/abgleich.csv`): Eigenkapital,
> Jahresergebnis, op. Cashflow ≈ 97 % auf 1 % genau, Umsatz 81 %, **op. Ergebnis nur 21 % → bei Yahoo-Werten ausgeblendet**. Recherche und
> verworfene Kandidaten: `docs/desk/recherche_2026-12-19_de_zahlen.md`. Auffrischen von Hand (`python -m tools.desk_de_zahlen`). pytest 287 grün.
> **19.12.2026 ≈ 16:00 Berlin – Haupt-Sitzung (Nutzer-Entscheidungen 19.12., „Punkte 1 bis 6 starten“):** **Universum 277 → 295**: 18 US-Tech-/KI-Werte
> (ADI, NXPI, ON, MPWR, MCHP, TER, ASML-ADR, ADSK, TEAM, HUBS, CHKP, OKTA, GLW, EQIX, DLR, TWLO, NTNX, KEYS; Ticker/Börse gegen SEC company_tickers_exchange geprüft,
> je 501 Kurstage) mit Akten-**Entwürfen**; HUBS liegt mit 7,9 Mrd. $ (Finnhub) unter 10 Mrd. – bewusst drin, auf Wunsch streichen. **26 Akten ausgearbeitet**
> (CRWV … MSTR) mit Prüfer: 11 Befunde, 9 behoben (Rundung, GAAP/non-GAAP, werbende Sätze), offen: NBIS ohne Prognose/Termin, MSTR-Wochen-8-K nicht ausgewertet.
> **App „19.12. c“:** Aktienvergleich `#vergleich/T1,T2,…` (2–5 Werte, Start = 100, Kennzahlen nebeneinander), **Kerzencharts** (Lightweight Charts 5.4.0, lokal unter
> `app/desk/vendor/`, Apache-2.0, CDN nur Ersatz), **Scalable-Prüfliste Europa** im Instrumente-Bereich (72 Werte nach Radar sortiert; Häkchen im App-Speicher,
> Lauf „App veröffentlichen“ übernimmt sie mit `tools/desk_scalable_pruef.py` nach `desk/scalable_handelbarkeit.csv` – nur „bestätigt“ hebt die EUROPA-Sperre).
> **SEC-Lücken** (`tools/desk_sec_luecken.py`, edgartools): CEG Q3 aus 10-Q, NBIS/CHKP aus 6-K-Tabellen, DLR Q2/Q3 → `data/desk/sec_luecken.csv`; Tageslauf alle 3 Tage,
> DQ stuft die Warnung zum Hinweis herab. Noch **nicht** in App/Akten verwendet (nächster Schritt). Fremdwährungs-6-K (NVO, SPOT, ASML, TSM) bewusst nicht umgerechnet.
> Datenqualität: Commit-Schutz (Hook), Börsenkalender (Feiertage → Tagesläufe aussetzen), pandera-Regeln, quantstats-Kennzahlen; Handy-Meldungen auch bei Ampel-Wechsel
> und Depot-News. pytest 262 grün, alle 31 Ansichten × 2 Breiten fehlerfrei. ESEF-Leser (EU-Jahresberichte, filings.xbrl.org) läuft noch.
> **19.12.2026 ≈ 12:05 Berlin – Aufbau (Samstag, Schwerpunkt US-Tech):** **Ausblick + Einordnung aus 8-K für 12 neue US-Werte** (ALAB, CRDO, SNDK, LITE, CRWV, CRCL,
> AXON, TTD, DASH, ABNB, SOFI, IONQ) – u. a. CoreWeave Investitionen 37–39 Mrd. $ bei ≈ 13 Mrd. $ Umsatz, DoorDash kauft Instacart (65 $/Aktie), IonQ-Wachstum zum großen
> Teil zugekauft (SkyWater), Sandisk-Split 8:1 (19.11.). **AXON:** Jahresprognose tatsächlich gesenkt (+30 % statt +32–34 %, Dedrone-Bundesaufträge) – der Desk-Leser lag
> richtig, mein erster Eintrag war falsch und ist korrigiert. Tageslauf: Yahoo-Kurse 18.12. für alle 277 Werte da → Papierdepot hat **ANET (217,41 $) und HEN3.DE (85,90 €)
> eingebucht**; Depot 9.802,25 € gegen SPY-Vergleich 10.034,90 € (18.12.). DQ 0 Fehler / 5 Warnungen (NBIS als 6-K-Emittent erkannt; ANT ohne erstes 10-Q, CEG-Quellenlücke,
> IONQ/MSTR-Margen bekannt). App **Version 117/118** (data.json + 258 Kursdateien in zwei Aufrufen). **Nächster Schritt:** Wochenbericht So 20.12. 17:34.
> **18.12.2026 ≈ 11:35 Berlin – Aufbau (Schwerpunkt US-Tech, Nutzer 17.12.):** **TSMC-Akte aus SEC 6-K** (Primärquelle): Q3 2026 Umsatz 1.494 Mrd. NT$
> (+50,9 %), Bruttomarge 66,4 %, Q4-Prognose 52,3–54,3 Mrd. $; November-Umsatz +63,5 % J/J; neue 2-nm-Fab Texas ≈ 22,6 Mrd. $. **Watchlist neu: TSM** (Zahlen stark,
> Kurs −32 % vom Hoch; Bedingung u. a. Dezember-Umsatz ≥ 546 Mrd. NT$ am ≈ 10.01.). **Datenfehler behoben:** Finnhub liefert für TSM/NVO Börsenwert, 52-W-Hoch und EPS
> in Heimatwährung (NT$/DKK) – wurde als $ gezeigt; jetzt erkannt (`desk_finnhub.heimwaehrung`), in App und Akten gekennzeichnet bzw. ausgeblendet. **Ausblick + Einordnung
> aus 8-K/6-K für 18 US-Tech-Akten** (NET, ANET, APP, SNPS, KLAC, SHOP, CDNS, FTNT, MDB, SMCI, TXN, VRT, DELL, COIN, CSCO, IBM, WDAY, SPOT) – Desk-Leser hatte bei vielen
> „keines“ erkannt; 8-K-Leser kennt jetzt „gegeben“ (Zahlen ohne Richtungswort) und findet Anlagen „…x991.htm“ (WDAY). Insider-Einstufung: Float-CIK-Fehler behoben.
> Termine BMW/ALV/DBK/IFX erneut gesucht – weiter unbestätigt (bleiben gesperrt). DQ 4 Fehler (London-Kerzen, bekannt) / 3 Warnungen. App **Version 98** (data.json + 169 Kursdateien).
> **Nächster Schritt:** Tagesanalyse 13:39 (MU-Reaktion 18.12. für die Watchlist prüfen).
> **18.12.2026 ≈ 07:25 Berlin – Haupt-Sitzung:** Wert-Seite: **Kursvergleich 6 Monate** (Start = 100) mit Vergleichswerten (Finnhub-Peers im Universum,
> sonst größte Werte der Branche) und Maßstab (SPY/EXS1/EXW1), Hinweis bei gemischten Währungen. Yahoo-Nachladen 07:20 für 30 Werte: weiterhin kein Schluss
> 17.12. (Europa); Alpha Vantage bewusst nicht genutzt (Radar braucht einheitlichen Stand). Check 08:05 lädt erneut.
> **18.12.2026 ≈ 06:45 Berlin – Haupt-Sitzung (Nutzer: „um 8 Ideen plus Begründung sehen“, „Fluere-Terminal“):** Top-3-Karten mit **Dafür/Dagegen** in Sätzen
> (nur App-Daten), Hinweis „Kurse vom …“ wenn der letzte Schluss fehlt. US-Tech: Streudiagramm „Bewertung gegen Wachstum“ (Idee aus Koyfin/Fiscal.ai;
> „Fluere“ im Web nicht gefunden, Nutzer um Link gebeten) – `docs/desk/recherche_terminals.md`.
> **18.12.2026 ≈ 06:15 Berlin – Haupt-Sitzung (Nutzer: „alles vorbereiten, warum so viele Ablehnungen?“):** Top-3-Karten zeigen jetzt „davon Geschichte“
> (Trefferquote nur aus der eigenen Kursgeschichte, `vorschlag_p_emp`), dazu ein Aufklapper „Warum werden so viele Kandidaten abgelehnt?“ (Rechnung 1 : 1,7,
> Zufall ≈ 37 %, nötig 39–43 %). Befund: nur **7 von 173** Richtungs-Werten liegen schon mit der Geschichte allein über Break-even (BAYN.DE – Red Team abgelehnt –,
> sonst alle gesperrt). Kurse: Korrektur ≈ 06:45 – Yahoo blockt nicht (429 nur bei Testaufruf ohne Desk-Kennnamen); Yahoo liefert den 17.12. aber für alle Europa-Werte und 20 US-Werte noch **ohne Schluss** (76 von 231 aktuell). Check 08:05 lädt Kurse nach (Prompt ergänzt).
> **18.12.2026 ≈ 00:35 Berlin – Nachtschicht (Haupt-Sitzung):** These/Risiken/Urteil für die **19 übrigen US-Tech-Akten** ergänzt (Regel-Text aus belegten
> Daten: SEC XBRL, Pressemitteilung, Finnhub, Form 4, Radar; qualitative Einordnung noch offen). Alle 19: **keine Desk-Idee** (Trefferquote < nötig).
> TSMC ohne XBRL-Quartalswachstum (Form 6-K) – offen. **Radar-Fehler behoben:** TSMC-Mitarbeiter-Sammelkäufe zählten als Insider-Cluster
> (98 Käufe); jetzt zählen ≥ 5 Käufer mit gleichem Tag/Preis nicht (KONZEPT-Nachtrag 18.12. (1)); bei TSM bleiben 5 echte Käufe (u. a. Direktoren Burns, Splinter).
> **17.12.2026 ≈ 21:45 Berlin – Haupt-Sitzung (Nutzer: „3 Positionen mit der App vorschlagen, nachts weiterarbeiten“):** Top 3 schließt jetzt
> vom Red Team abgelehnte Werte 14 Tage aus (shadow.csv „Red Team Einwand schwer“); Urteile je Kandidat in `desk/top3_pruefung.csv`, sichtbar auf den Top-3-Karten.
> **6 Kandidaten geprüft, alle „Einwand schwer“** (CHYM, G1A.DE, LLY, PLTR, ABI.BR, MRK.DE → X-20261217-1…6); gemeinsamer Grund: Basisrate < Break-even,
> Ampel ROT, kein frischer Anlass. **0 von 89 umsetzbaren Kandidaten mit statistischem Vorsprung** → App zeigt „Heute keine Position · Top 3 zur Beobachtung“.
> News-Filter-Fehler behoben: Finnhub-Schlagzeilen über fremde Firmen (Ciena unter CSCO) sperrten Kandidaten; jetzt zählt nur, was den Wert nennt (Primärquellen immer).
> Für den Frühlauf 18.12.: nach frischen Kursen neue Top 3 prüfen; nur bei Basisrate ≥ Break-even Red Team + Risiko, sonst keine Idee.
> **17.12.2026 ≈ 22:00 Berlin – Haupt-Sitzung (Nutzer: „App vorantreiben/optimieren“, dann „Hauptaugenmerk Analyse in der App, viel US-Tech wie Palantir“):**
> **App schneller:** teure Seiten (Filter, Empfehlungen, Makro, Instrumente, Scout, Daten, Meldungen) werden erst beim ersten Öffnen gebaut → Start 38.500 → 17.000
> DOM-Elemente, Texte aller 24 Seiten im Vorher/Nachher-Vergleich gleich. Handy: Kopfbereich scrollt mit (vorher dauerhaft ~30 % des Bildschirms).
> **Universum +20 US-Tech** (PLTR, APP, ARM, TSM, ANET, NET, SHOP, MDB, FTNT, SNPS, CDNS, KLAC, TXN, IBM, CSCO, WDAY, COIN, SMCI, DELL, VRT): Kurse 2 J. (Yahoo),
> Termine/Analysten/Bewertung/Überraschungen/News (Finnhub). Noch **keine Akten** – Aufbau: Akten-Entwürfe (`desk_akte`) für diese 20, PLTR zuerst.
> **Neue App-Seite „US-Tech“** (Menü „Für dich“): 50 US-Tech-Werte mit Einschätzung, Kurs/Trend/RS, Analysten-Anteil Kaufen, KGV erw., Marge, EPS-Überraschungen,
> nächster Zahlentermin, neueste News; Gruppen (KI & Chips, Infrastruktur, Software, Cyber, Plattformen, Fintech), Sortierung. Nutzer-Wunsch: Analysen künftig
> in der App, nicht im Chat. **Nachtrag ≈ 22:30:** SEC-Daten (XBRL, 8-K, Form 4) für die 20 geholt, **20 Akten-Entwürfe** angelegt (118 Akten); **PLTR-Akte mit These,
> Risiken, Urteil** (Wachstum +96 % J/J, Prognose angehoben, EV/Umsatz 60 = höchstes der US-Werte; **Thiel-Kauf 122 Mio. $ am 20.11.**, Form 4). US-Tech-Seite zeigt
> Insider-Käufe/-Verkäufe 90 Tage je Wert. Offen für Aufbau: These/Risiken der übrigen 19 Tech-Akten.
> **17.12.2026 ≈ 20:30 Berlin – Haupt-Sitzung:** BMW-Verdacht bestätigt (IR-Eventseite-Pfad `…/2027/3/11/bmw-group-bericht-2026`, Finnhub 07.01. falsch).
> Neu `desk/termin_zweifel.csv` + Sperre „Zahlentermin zweifelhaft – erst bestätigen“ (BMW, ALV, DBK, IFX: Quellen widersprechen; entspricht der Aufbau-Notiz
> 14.12. in kalender.md). Aufbau: Termin bestätigen → in kalender.md eintragen → Zeile aus termin_zweifel.csv löschen (Löschen ist hier erlaubt, keine Append-only-Datei).
> **17.12.2026 ≈ 15:30 Berlin – Haupt-Sitzung, Liste 17.12. (Nutzer: „Liste erstellen und selbständig abarbeiten“):** (1) **Gegenprobe ADR-Termine:**
> 10/10 bestätigte Termine aus `desk/kalender.md` stimmen exakt (SAN.PA, OR.PA, SIE, BAYN, DTE, MUV2, BAS, CON, ADS, DHL). **Verdächtig: BMW.DE**
> (Finnhub 07.01. und 12.04.2027 – Jahreszahlen sonst März) → vor jeder BMW-Idee IR-Termin bestätigen. (2) +7 Zuordnungen (G24, PGHN, KOG, HOT,
> SEB-A, G1A, INVE-B; 141 Paare), Horizont 150 → 200 Tage (SOON/PRX/SSE melden erst Mai/Juni). „Zahlentermin unbekannt“ nur noch **BA.L, BATS.L**;
> Signale gesperrt 65 → 57. (3) Ideen-Dossier: offener Punkt „Zahlentermin nur aus Zweitquelle – auf IR-Seite bestätigen“. (4) London-Kerzen 02.03.:
> **keine freie Zweitquelle** – Stooq verlangt eine JavaScript-Browserprüfung (nicht umgangen), Twelve Data: LSE nicht im kostenlosen Plan → bleibt offen.
> **17.12.2026 ≈ 12:40 Berlin – Haupt-Sitzung (Nutzer: „selbständig weiterarbeiten“):** **Europa-Zahlentermine über US-Kürzel** (KONZEPT-Nachtrag
> 17.12. (1)): `desk/adr_map.csv` (134 geprüfte Paare), `desk_termine.fetch_finnhub_adr` im Tageslauf. 129 EU-Werte haben jetzt Termine
> (sekundär). Radar-Sperre „Zahlentermin unbekannt“ 129 → 12; Signale gesperrt 109 → 65, „mittel“ 55 → 99. Größter Rest: **Scalable nicht
> bestätigt (72, UK/CH/Nordics)** – braucht den Nutzer. Sperr-Text nennt jetzt die echte Kalenderquelle statt fest „Alpha Vantage“.
> **17.12.2026 ≈ 12:40 Berlin – Aufbau:** Akten DB1.DE, VNA.DE, BEI.DE, HNR1.DE (EU 29/155; keine 2027-Termine gefunden → gesperrt). Tageslauf (Kurse bis
> 16.12.), DQ 4 Fehler (London-Kerzen 02.03., bekannt) / 3 Warnungen (Krypto-Kalender, UMCSENT 77 Tage – FRED-Verzug). App **Version 63** (data.json + 164 Kursdateien).
> Hinweis Veröffentlichung: Hat eine andere Sitzung Kursdateien ersetzt, lehnt das Artifact-Werkzeug ab → `action list scope files` einmal aufrufen (und prüfen,
> dass die Live-Hashes dem Start-Commit entsprechen), dann erneut veröffentlichen. **Nächster Schritt:** Tagesanalyse 13:39 (Shorts erlaubt).
> **17.12.2026 ≈ 05:55 Berlin – Haupt-Sitzung:** Die Läufer-Sitzung hatte das **wöchentliche Nutzungslimit** erreicht (Status „weekly limit,
> resets 23:00 UTC“) → Tages-/Abendanalyse 15./16.12., News-Pulse und Aufbau 16.12. sind ausgefallen (keine Ideen, keine Journale).
> Nachgeholt: `desk_daily --no-radar --ohne-scout --art nachholen` (Kurse bis 16.12.; ✗ nur arXiv-Zeitüberschreitung), Commit 7f6c786,
> App-Daten + 230 Kursdateien aktualisiert. Hinweis: ORCL-Zahlen 14.12. (+38 % Umsatz J/J, 15.12. +9,9 %); AVGO-Watchlist B1 erfüllt.
> **14.12.2026 ≈ 20:55 Berlin – Läufer (Nutzer: „Warum geht es nicht, bitte fixen“):** Veröffentlichen ging nicht, weil die geplanten Läufe
> `mcp__claude-artifacts__*` aufrufen – die gibt es in dieser Sitzung nicht. Behoben: Die App ist über das Werkzeug **Artifact** erreichbar
> (https://claude.ai/artifact/DTifeZEKsLKBjswzkm2Tqk, gleiche App). Test-Puls um 20:5x Berlin veröffentlicht (**Version 56**, nur data.json). Prompts von
> News-Puls, Aufbau, Tages- und Abendanalyse umgestellt (publish mit url + index.html + data.json + geänderte kurse/*.json; bei neuerer Live-Seite nie erzwingen).
> **14.12.2026 ≈ 11:50 Berlin – Aufbau:** 14 DAX-Akten neu (SIE, ALV, DTE, IFX, RHM, MUV2, BAS, BMW, MBG, DBK, ADS, DHL, EOAN, RWE; EU jetzt 25/155).
> **IR-Seiten sind aus dieser Umgebung nicht abrufbar** (DNS-Sperre für siemens.com usw., Abruf direkt wurde abgelehnt) → Zahlen/Termine aus Suchauszügen der
> Firmenseiten, in Akten und Kalender als „per Suchauszug“ gekennzeichnet. Termine bestätigt: Siemens 11.02., Telekom 25.02., Munich Re 25.02., BASF 26.02.,
> adidas 03.03., DHL 05.03.2027 (diese Werte sind im Radar nicht mehr wegen „Termin unbekannt“ gesperrt). Watchlist neu: **IFX.DE** (Rekordzahlen, Kurs −49 % vom Hoch –
> Ursache klären) und **MUV2.DE** (Ziel 6,6 Mrd. €, RS +13 %). Datenqualität: NVO/SPOT (20-F) und H.10-Wechselkurse keine Warnung mehr; **offen: 4 Fehler**
> GLEN.L/RKT.L/SSE.L/TSCO.L (Yahoo-Kerze 02.03.2026, Eröffnung über Hoch – keine freie Zweitquelle). README: Short-Regel (5) korrekt beschrieben.
> App nicht veröffentlicht (Artifact-Werkzeuge fehlen in dieser Sitzung). **Nächster Schritt:** Tagesanalyse 13:39 (Shorts ab heute erlaubt; ORCL abends).
> **14.12.2026 ≈ 08:00 Berlin – Entwickler-Sitzung (Nutzer: „3 besten Ideen für heute … nutze unsere App“):** Box **Top 3 für heute** auf Start
> und Signale (`desk_signale.top3`, data.json quant.top3, KONZEPT-Nachtrag 14.12. (1)). Heute: BAYN.DE Long, SPOT Long, CHYM Long; bester Short
> A3GMKD. Ampel ROT → App sagt klar: beste Kandidaten, keine Desk-Ideen. Vorher im Chat von Hand genannt: LLY/NFLX/BA (nicht regelbasiert).
> **13.12.2026 ≈ 21:00 Berlin – Entwickler-Sitzung (Nutzer: „intuitiver, direkt Long/Short, News-Auswirkung sehen“):** Nur App-Oberfläche, keine Regeländerung.
> Signale-Tabelle hat die Spalte **Neueste News & Auswirkung** je Aktie (aus quant.news, bevorzugt positiv/negativ/Risiko) mit Hinweis
> „News stützt die Richtung“ / „News gegen die Richtung“, Filter News: egal/mit News/stützt/dagegen; Kopfkarten „Long/Short umsetzbar · davon stark“.
> Start beginnt mit Karten **Long · Short · News – das Wichtigste** (Desk-Idee, Depot, Papierdepot, dann umsetzbare mit News); Wert-Seite zeigt die
> neueste News in der Einschätzung. News-Einordnung bleibt stichwortbasiert (desk_news) – Schlagzeilen wie „2 ETFs …“ können grob eingeordnet sein.
> **13.12.2026 ≈ 19:00 Berlin – Entwickler-Sitzung:** News-Abdeckung erweitert: Finnhub-Schlagzeilen jetzt auch für offene **Papierdepot**-Werte
> (`wichtige_werte`), neu **allgemeine Marktnachrichten** (Finnhub general → `data/desk/finnhub/allgemein.csv`, in News & Auswirkung nur mit
> Markt-Stichwort: Fed, Inflation, Zölle, Konjunktur, Öl, Geopolitik …), und der **Frühlauf 07:37** holt vor der Eröffnung frische Schlagzeilen.
> Lucide-Icons in der App. Depot-Werte des Nutzers liegen im privaten App-Speicher – der Server sieht sie nicht (für Firmen-Schlagzeilen bräuchte es eine Ticker-Liste).
> **13.12.2026 17:43 Berlin – Wochenbericht KW 50:** `docs/desk/wochenberichte/2026-12-13.md`. 1/40 abgeschlossen (ULTA −6,4 %), S offen −3,3 %;
> Papierdepot 9.944 € (−0,6 %) gegen SPY −2,7 %; Bitcoin 0/4; Research `desk/research/2026-12-13.md`. **Nächster Schritt:** Abendanalyse Mo 14.12. ORCL
> (Messlatte EPS ≥ 1,93 $, Umsatz ≥ 21,75 Mrd. $); OR.PA-Kauf im Papierdepot zur Eröffnung Paris.
> **13.12.2026 ≈ 17:30 Berlin – Entwickler-Sitzung (Nutzer: „detaillierte Analyse für den nächsten Börsentag, damit ich sehe, was beim Öffnen abgeht“):**
> Neu **Nächster Börsentag** (`#morgen`, Befehl MORGEN, 2. Menüpunkt), `tools/desk_vorschau.py` (Tageslauf g_rest + desk_app → quant.vorschau):
> Handelstag mit NYSE/Xetra-Feiertagen, Ablauf in Berliner Zeit, US-Daten aus dem **FRED-Veröffentlichungskalender** (robots erlaubt, Crawl-delay
> eingehalten), Quartalszahlen aus **Finnhub `/calendar/earnings`** (frei; `/calendar/economic` ist kostenpflichtig → 403, nicht benutzt),
> Vorbörse Yahoo (ES/NQ/YM/RTY-Futures, Asien, EUR/USD, Öl, Gold, 10J, Bitcoin), normale Tagesschwankung (VIX/√252, 20-Tage-σ), je Position
> Spanne ±1σ, Stop/Ziel in σ, Modellzahl „Stop berührt“ (Spiegelungsprinzip, nicht getestet), Marken. Termin-Widerspruch NKE: Finnhub 16.12. ↔ Desk 17.12.
> **Geplanter Frühlauf** werktags 07:37 Berlin eingerichtet (Nutzer „ja“ 13.12.; trig_012CDefup8oshCtMRX9cypPu): desk_vorschau + desk_app, Commit, data.json veröffentlichen.
> **13.12.2026 ≈ 16:30 Berlin – Entwickler-Sitzung (Nutzer: „Weltkarte interaktiv“ + „Seite direkt am Anfang mit ALLEN relevanten News und Impact“):**
> Neu **News & Auswirkung** (`#news`, erster Menüpunkt, Befehl NEWS, Teaser oben auf Start): `tools/desk_news.py` sammelt Feed (8-K, Form 4,
> Fed/EZB, Makro, GDELT), Pressemitteilungen, Finnhub-Schlagzeilen, Zahlentermine (≤ 21 T) und Wirtschaftskalender (≤ 10 T) und gibt jeder Meldung
> eine **regelbasierte** Einschätzung (Richtung, Stärke 1–3, Begründung; Regeln offen in der App) – **keine Prognose, nicht auf Trefferquote getestet**.
> Bezug: Depot (privater App-Speicher data/users/<id>, nicht Browser – Korrektur 13.12.) > Idee/Papier > Markt > Watchlist > gleiche Branche. Karten je Position, Filter, „Team fragen“.
> Neu **Weltkarte** in Weltmärkte (`app/desk/weltkarte.json`, Natural Earth 110m gemeinfrei über world-atlas/ISC, vorprojiziert mit
> `tools/geo/weltkarte_build.mjs`): Färbung Börse 1 T/1 M/seit 1.1./1 J oder Weltbank BIP/Inflation/Arbeitslosigkeit, Hover + Klick-Details.
> Tests 190 grün, kein Überlauf 1280/390, keine Konsolenfehler. Offene Idee: Schlagzeilen-Regeln später gegen Kursreaktion am Folgetag auswerten.
> **13.12.2026 ≈ 14:30 Berlin – Entwickler-Sitzung (Nutzer am PC; „selbständig weiterarbeiten, nicht immer aufhören“):** Freigaben erledigt:
> **api.worldbank.org, markets.newyorkfed.org nutzbar und eingebaut** (`tools/desk_geldmarkt.py`, Tageslauf g_rest, Makro-Seite „Geldmarkt USA“
> SOFR/EFFR + Zielband + Verlauf 1 J, „Länder im Vergleich“ BIP/Inflation/Arbeitslosigkeit 12 Länder + Leitindex seit 1.1./1 J aus Weltmärkte).
> **Cboe** (Seite 403) und **BaFin-Portal** (robots.txt `Disallow: /`) freigegeben, aber **nicht nutzbar – nicht umgehen**. Finnhub-Schlüssel erneuert
> (Abruf ok). **Short-Produkt entschieden:** Knock-out (Turbo Short), Hebel ≤ 10, KONZEPT-Nachtrag 13.12. (2), Rechenhilfe `tools/desk_ko.py`.
> Handy: kein Überlauf, lange Tabellen/Listen auf 15 Zeilen + „alle zeigen“. Remote Control zum PC besprochen, nicht eingerichtet (bringt wenig).
> **13.12.2026 11:53 Berlin – Aufbau + Läufer (Nutzer: „Daten wie Bloomberg, nur kostenlos“, GitHub absuchen):** EU-Akten BAYN.DE, CON.DE,
> QIA.DE, MRK.DE, HEN3.DE, ZAL.DE, FRE.DE, SHL.DE; Termine Bayer 24.02./Continental 02.03.2027 bestätigt; **Qiagen = Übernahmeziel (EQT 46,50 €) → „prüfen“**.
> Neu: **Weltmärkte** (45 Märkte, `desk_welt`), **US-Zinskurve 1 M–30 J** (`desk_kurve`), **Dividenden** (`desk_dividenden`), Lückenliste
> `docs/desk/bloomberg_luecken.md`. **Nächster Schritt:** Freigaben cdn.cboe.com / api.worldbank.org / markets.newyorkfed.org (Nutzer), sonst Euro-Zinskurve (EZB).
> **13.12.2026 11:29 Berlin – Läufer (Nutzer: Andra Markets als Vorbild, GitHub absuchen, offenen Code nutzen):** Startseite **Marktbreite &
> Bewegungen** (gestiegen/gefallen, über 50T/200T, nahe Hoch/Tief, stärkste/schwächste des Tages). **Trend-Vorlage (Minervini)** Long + Short
> (`desk_quant.trend_vorlage`, RS-Rang, nur Anzeige) im Radar und Kursmonitor. Quellen/Lizenzen/Entscheidungen in der Recherche-Liste.
> **Offen:** Freigabe andramarkets.com / api.worldbank.org / gamma-api.polymarket.com (Anfrage zweimal unterbrochen).
> **13.12.2026 10:45 Berlin – Läufer (Nutzer: „Interface weiter“, „auch Short-Ideen scouten“, Video „larpable“):**
> **Short-Ideen ab heute** (KONZEPT-Nachtrag 13.12.): `desk_eval` gespiegelt (Stop über/Ziel unter Einstieg, Kosten × 2, Überrendite = Netto + SPY),
> `desk_quant.radar` mit `score_short` + Short-Basisrate, `desk_check` zählt Shorts in Limits; App: Radar Long/Short-Umschalter, Kursmonitor
> „Short-Kandidaten“, Ideenkarten für Short. Erstbefund: alle Short-Basisraten unter Break-even. Neuer Darstellungsmodus **Terminal**
> (Hell → Dunkel → Terminal). **Offen (QUESTIONS):** über welches Produkt würde der Nutzer Shorts umsetzen (für echte Kosten).
> **12.12.2026 21:50 Berlin – Läufer (Nutzer: „Mach weiter“):** Wertseite: **Firmenkopf** (Kurs/Tag, Börsenwert, KGV erw., nächste Zahlen
> + letzte 8-K, Radar, Analysten) und **Vergleichs-Netz** (Finnhub-Peers im Kreis, Farbe 1 M, Größe Börsenwert, Linien = gegenseitige Peers).
> Kursmonitor: **Schnellmenü** je Ticker (⋯ oder Rechtsklick → DES/GP/FA/ERN/HDS/CN). **Nächster Schritt:** Wochenbericht So; Abendanalyse Mo ORCL.
> **12.12.2026 21:26 Berlin – Läufer (Nutzer: Quant-Ampel „anders lösen“, Referenzbilder/-video):** Markt-Ampel neu: Urteil des Teams vorn mit
> wörtlicher Begründung, „seit“ und Anlass aus dem Journal (`desk_app.ampel_grund`, Test), darunter das Rechenmodell als Zählung (6 Messgrößen,
> Balken, Abweichung zum Team); Makro-Seite zeigt Schwellen + Zählregel. Neue Seite **Kursmonitor** `#kurse` (Liste + Kerzenchart, folgt der Zeile;
> `quant.werte[T].tag` = Schluss/Vortag/Volumen). Vorbilder in `docs/desk/recherche_2026-12-12_app_daten.md`. **Offen:** Vergleichs-Netz auf der Wertseite.
> **12.12.2026 21:16 Berlin – Läufer (Nutzer: „übersichtlicher, nicht gequetscht, wie eine bezahlte App“):** Gestaltungssystem `ds2` (Abstände, Karten,
> Tabellen, Seitenleiste ohne Kürzel), Startseite neu geordnet (Ideen direkt unter Marktlage), Desk-Idee mit 4 großen Kernzahlen + aufklappbaren Details,
> Papierdepot/Kandidaten als aufklappbare Zeilen. Kein Inhalt entfernt. Doku: Abschnitt „Gestaltung 2“ in `docs/desk/ui_pruefung_2026-12-12.md`.
> **12.12.2026 ≈ 21:00 Berlin – Läufer (Nutzer: „ausführlicher und genauer am Interface“):** Gründliche Prüfung aller 22 Ansichten in Hell/Dunkel × 1300/390 px,
> 12 Mängel behoben (Diagramme in echter Pixelbreite statt verkleinert, Handy-Tabellen, Navigation als eine wischbare Zeile, Ampel-Titel, ERN-Grafik, Radar-Karte,
> Monte-Carlo-Achsen, geschützte Leerzeichen vor %/Einheit, Pressemitteilungs-Kopfzeilen, Ersatz-Markdown). Prüfliste mit Vorher/Nachher:
> `docs/desk/ui_pruefung_2026-12-12.md`. Schlusslauf 4 × 22 Ansichten ohne JS-Fehler/Überlauf. **Nächster Schritt:** Wochenbericht So; Abendanalyse Mo ORCL.
> **12.12.2026 20:41 Berlin (Commit-Zeit; vorher fälschlich „≈ 21:15“) – Läufer, Interface Stufe 2:** Sektor-Rotation (Startseite), Wertpapier-Seite ERN mit Überraschungs-Balken + Analysten-Ring,
> Bewertung gegenüber Vergleichswerten (KGV erw.), Makro: interaktiver Zins-Chart (US 2/10 J, EZB 2/10 J) und COT-Verläufe (3 J, `desk_positionierung.app_daten`
> liefert jetzt Verläufe). Hell/Dunkel/390 px ohne JS-Fehler. **Nächster Schritt:** Wochenbericht So; Abendanalyse Mo ORCL.
> **12.12.2026 20:09 Berlin (Commit-Zeit; vorher fälschlich „≈ 20:30“) – Läufer (Nutzer: Interface professionell, Grafiken, interaktive Modelle):** Startseite **Markt-Heatmap** (Treemap, Klick → Wert);
> neue Seite **Modelle** (`#modelle`, Kürzel MOD): Ideen-Rechner (EV, Break-even, Position, exakte Binomialverteilung nach 40 Ideen), **Monte-Carlo der Annahme-Regel**
> (Fächer, Bestanden/Weiter/Abbruch), **Klumpenrisiko** (Korrelation 60 T, `desk_app._korrelation`); Papierdepot-Chart interaktiv; Radar-Landkarte. Daten-Ereignis
> `desk-data` (window.D) für spätere Module. Geprüft in Hell/Dunkel/390 px, keine JS-Fehler. **Nächster Schritt:** Wochenbericht So; Abendanalyse Mo ORCL.
> **12.12.2026 ≈ 18:30 Berlin – Läufer (selbständig):** Datenqualität **0 Fehler** (A3GPMN-OHLC 21 Kerzen protokolliert korrigiert, Krypto-Kerzen beim Abruf
> begrenzt; Monatsreihen; XBRL-Umsatz-Tag für CRWD/TJX). 8-K-Leser: Spannen nur mit to/–/between (MSFT-Fehltreffer behoben), Entwürfe neu erzeugt.
> Thesen von Hand: MCD, PANW, LOW, META, DOCU, AMZN, AAPL, MSFT (+ HOOD/NVDA/CAT). Akten SAN.PA, OR.PA (Primärquellen). ZAL/QIA/HEN3/G24-Termine ohne
> Firmenbestätigung → gesperrt. **Nächster Schritt:** Wochenbericht So; Abendanalyse Mo ORCL; OR.PA-Kauf Mo (Papierdepot).
> **12.12.2026 ≈ 17:40 Berlin – Läufer (selbständig):** **ZS ist Übernahmeziel** (CRWD, 1,135 Aktien je ZS, 8-K 23.11.) → Universum-Status „pruefen“;
> neuer **Übernahme-Wächter** im Tageslauf (SEC 425/14A/TO/S-4; 12.12.: CRWD, MRVL als Käufer, ZS als Ziel). 8-K-Leser: Kostenprognose gesenkt ≠ negativ
> (HOOD war fälschlich „gesenkt“), zurückgezogene Prognose eigene Kategorie; 131 Mitteilungen neu gelesen. Thesen HOOD/NVDA/CAT von Hand.
> **Nächster Schritt:** Wochenbericht So 13.12.; Abendanalyse Mo ORCL; Aufbau: Thesen weiterer Entwürfe.
> **12.12.2026 ≈ 17:00 Berlin – Läufer (Nutzer: „selbständiger weiterarbeiten“, in CLAUDE.md vermerkt):** 8-K-Leser liest Prognose-Spannen im Wortlaut
> (`prognose_zahlen`, 65 von 131 Mitteilungen); **Akten-Generator** `tools/desk_akte.py` → alle 69 US-Werte haben eine Akte (39 Entwürfe, These offen –
> in Aufbau-Läufen von Hand ergänzen, Entwurf-Hinweis dann entfernen; NVDA/AMAT/DE: XBRL-Quartal älter als Mitteilung). Finnhub-Bewertung für alle 69 Werte
> (eigener Wochenplan), Radar-Ansicht zeigt Ist>Konsens / Kaufanteil / KGV erw.; Scout-Top-5 mit Finnhub-Daten. EU-Werte: Finnhub kostenlos ohne Europa.
> **Nächster Schritt:** Wochenbericht So; Abendanalyse Mo ORCL; Aufbau: Thesen für Entwürfe (zuerst Watchlist-Werte HOOD, NVDA, CAT).
> **12.12.2026 ≈ 16:20 Berlin – Läufer:** Punkt 7 weiter: Akten für die stärksten Radarwerte ohne Akte – ABBV, LLY, CMG (alle im Papierdepot), DIS (Schatten),
> WMT, HD, TGT, V, MA (SEC + Finnhub). Jetzt 31 Akten. SPOT fehlt (Auslandsemittent ohne XBRL). **Nächster Schritt:** Wochenbericht So; Abendanalyse Mo ORCL.
> **12.12.2026 ≈ 15:50 Berlin – Läufer:** Finnhub zusätzlich Bewertung (KGV, EV/EBITDA …), Vergleichswerte, Firmennachrichten (App: Wertpapier-Seite).
> Vorschau **MU** (Konsens 39,39 $ / 63,82 Mrd. $ **über** der eigenen Prognose-Oberkante) und **NKE** (0,38 $ / 11,22 Mrd. $; Finnhub-Datum 16.12. falsch,
> bestätigt 17.12.) in den Akten. **Bitcoin B1/B4 automatisch** (`tools/desk_bitcoin.py`): 12.12. 0/4; Nachtrag: Schluss 09.12. 50.420 $ > 50.000 $.
> Gegenprobe Finnhub-EPS vs. SEC verworfen (bereinigt vs. GAAP). Krypto-Flüsse: CoinGlass kostet Geld (ausgeschlossen), SoSoValue nur falls kostenlos.
> **Nächster Schritt:** Wochenbericht So 13.12.; Abendanalyse Mo ORCL.
> **12.12.2026 ≈ 15:20 Berlin – Läufer, Liste 12.12.(2):** (1+2) Finnhub Ist/Konsens (4 Quartale) + Analysten-Empfehlungen je US-Wert
> (`tools/desk_finnhub.py`; Earnings-Vorlage zeigt „EPS Ist / Konsens“, App ERN; wöchentlich alle, sonst Werte mit frischen Zahlen). (3) Börsenkalender
> begründet verworfen (Auswertung läuft schon auf echten Kurstagen). (4) Akten GE, ISRG, BA. (5) **B11 COT-Extreme: nicht bestanden** (OOS 35 Trades
> Ø +0,16 % < Placebo-95 % +1,99 %) → Positionierung bleibt Information; 13 Varianten. **Nächster Schritt:** Abendanalyse Mo ORCL (Messlatte in der Akte).
> **12.12.2026 ≈ 14:45 Berlin – Läufer (Nutzer: „fang jetzt schon an weiterzuarbeiten“; MT5-Bot-Arbeit pausiert, Desk läuft):** Finnhub (Termine +
> EPS/Umsatz-Konsens) und Tiingo (Kurs-Ersatz) aktiv; App „Kalender“ zeigt den Konsens je Termin, bestätigte Termine behalten Vorrang (Anbieter-
> Abweichung wird markiert, z. B. NKE 16. vs. 17.12.). **ORCL Mo 14.12.:** Konsens Finnhub 1,93 $ (= Oberkante der eigenen non-GAAP-Prognose) / 21,75 Mrd. $;
> Nasdaq 1,56 $ = GAAP-EPS Q1 → nicht verwenden (Akte). Neue Akten UNH, JNJ, INTC. **Nächster Schritt:** Abendanalyse Mo ORCL nach Messlatte in der Akte;
> Aufbau: weitere Akten (Punkt 7), UNH/JNJ-Termine bestätigen.
> **12.12.2026 ≈ 13:30 Berlin – Läufer (Nutzer: Prompts selbst ausbauen, GitHub/Web nach Bausteinen absuchen):** Arbeitsweise in CLAUDE.md
> festgehalten. **Neu:** CFTC-Positionierung (COT, 9 Kontrakte, 3-J-Perzentil) + EZB-Zinskurve (`tools/desk_positionierung.py`, Hosts
> freigegeben, Tageslauf, App „Markt & Makro“); **Kerzenchart** (TradingView Lightweight Charts, Apache-2.0) auf der Wertpapier-Seite mit
> Stop/Ziel; Kursdateien der App jetzt mit Eröffnung/Hoch/Tief. Recherche `docs/desk/recherche_2026-12-12_app_daten.md`. Offen beim Nutzer:
> Freigabe kostenloser API-Schlüssel (Finnhub u. a.) – nur über das sichere Formular, keine Passwörter.
> **12.12.2026 ≈ 12:45 Berlin – Läufer, Verbesserungsliste 12.12. (Nutzer: „passt alles“, Krypto „starten, spread passt“):**
> **Krypto-ETPs freigegeben** (KONZEPT-Nachtrag 12.12.; A3GPMN/BITC.AS, A3GMKD/ZETH.DE, A3GSS0/ASOL.DE; Kosten weiter 2 % je Runde; Radar 12.12. alle drei
> Score 0, Abwärtstrend). **Messungen neu (nur Messung):** B9-Vorwärtsmessung (`tools/desk_b9.py`, trägt Schattenzeilen automatisch ein) und
> FOMC-/CPI-Folgetag (`tools/desk_makrotage.py`, 2 laufende Fälle AVGO/DIS). **B10 Rückkauf: nicht bestanden** (OOS +0,89 % < Placebo-95 % +1,58 %),
> Scout-Bonus Rückkauf 0,5 → 0,25; 12 Varianten. Neu: Kurslücken-Nachladen, Scout-Messung je Merkmal, ATR-Abstand offener Ideen (S: 1,14 ATR
> über Stop, Schluss 31,07 $ am 11.12.) + automatische Post-Mortem-Vorlagen, Wirtschaftskalender (CPI Nov −0,1 % m/m, SPY −2,9 %), edgartools-Gegenprobe
> (17/17 gleich; **frische Umgebung: `pip install -r requirements.txt`**), Akte MS, Kalender MS 14.01./Arbeitsmarkt 08.01. 144 Tests grün.
> **Nächster Schritt:** Liste Punkt 7 fortsetzen (5 Akten je Aufbau; UNH/JNJ-Termine prüfen); Mo 14.12. ORCL nach Schluss (Abend voll).
> **12.12.2026 ≈ 11:50 Berlin – Aufbau-Nachtrag (Läufer, Nutzer: „mache weiter, was sinnvoll ist“):** **B9 Zahlen-Reaktion (PEAD/EAR):
> knapp nicht bestanden** – OOS 236 Trades Ø +2,20 % netto, PF 1,73 bei 1,5× Kosten, aber Placebo-95 % +2,25 % (Placebo-Mittel +1,00 %)
> (`docs/desk/backtest_b9.md`). Vorschlag Vorwärtsmessung im Schattenbuch steht in QUESTIONS (12.12.) – **ohne Nutzer-Zustimmung nichts
> einführen**. App: Tests-Ansicht zeigt jetzt auch B7–B9 (`backtests_zusatz`). 11 Varianten gezählt. 131 Tests grün.
> **Nächster Schritt (Aufbau 13.12.):** B10 Rückkauf/Verwässerung – PREREG-Nachtrag zuerst committen, dann Lauf.
> **12.12.2026 ≈ 12:10 Berlin – Aufbau (Läufer):** **B8 13D-Erstmeldungen: nicht bestanden** (PREREG-Nachtrag vor dem Lauf, Umsetzungsvermerk zur
> Aktenzeichen-Gruppierung vor dem Lauf; OOS 57 Trades Ø −4,23 %, unter Placebo und SPY; 74 % der Ereignisse nicht handelbar) → Scout-Gewicht 13D datiert
> 1,5 → 0,75 (`docs/desk/backtest_b8.md`). **Universum +CHYM** (Chime, Akte aus SEC 8-K). GitHub-Liste: Börsenkalender geprüft und begründet zurückgestellt
> (Einstieg rechnet schon auf echten Kurstagen), PEAD-Methodik in `desk/research/pead.md`. DDOG 11.12. OHLC-Widerspruch protokolliert korrigiert. 127 Tests grün.
> **Nächster Schritt (Aufbau 13.12.):** eigene PEAD-Messung als PREREG-Test B9 (Universum, Pressemitteilungs-Historie + XBRL-SUE) – PREREG zuerst committen.
> **11.12.2026 ≈ 16:30 Berlin – Entwickler-Sitzung (Nutzer: „ja ja ja“ zu den drei offenen Fragen):** (1) **Abendanalyse voll/kurz**
> ab heute Abend: Tageslauf druckt „Abendanalyse: VOLL/KURZ“ (`tools/desk_abend.py`, feste Regel, desk/README.md) – **befolgen**.
> (2) **Starke Scout-Funde** als eigene Push-Zeile (`desk_scout.starke_funde`, Protokoll `data/desk/scout/push_gemeldet.csv`). (3) BaFin-Host
> beantragt; bis zur Freigabe kein Abruf. 124 Tests grün.
> **11.12.2026 ≈ 12:00 Berlin – Aufbau (Läufer):** Terminal Punkt 5 **Nachrichten-Leiste** (zweite Zeile unter der Kurszeile, Feed + 6-K, Fed/EZB, GDELT,
> Börsengänge, Sektor-Filter; „gesehen“ übernimmt frühere Protokollzeiten); App liest die **letzte** Ampel des Tages (jetzt ROT). Kalender: **ORCL Mo 14.12.**
> nach Schluss bestätigt (Akte mit Vorschau), SAN.PA 28.01.2027 und OR.PA 11.02.2027 bestätigt. Scout-Akten **RELY**, **GKOS** (`desk/coverage/scout/`,
> Validator verlangt Universum für `desk/coverage/`), beide auf der Watchlist mit Alarm. 120 Tests grün, Datenqualität 0 Fehler.
> **Nächster Schritt (Aufbau 12.12.):** B8 13D-Ereignisse – PREREG-Nachtrag zuerst committen, dann Lauf (PLAN_SITZUNGEN Aufbau-Reihenfolge Punkt 2).
> **10.12.2026 ≈ 23:00 Berlin – B7 nicht bestanden:** Insider-Cluster marktweit 2016–2026, OOS Ø −0,14 % netto je Trade (273 Trades), unter
> Placebo und SPY (`docs/desk/backtest_b7.md`). Scout-Gewichte datiert gesenkt (Cluster 1,5–2,5, 13D 1,5). Transparenz: Ein Neulauf der
> Kandidaten nach der Gewichtsänderung hatte 7 weitere Protokollzeilen für den 10.12. angehängt (über der Grenze 10/Tag); sie waren noch
> nicht committet und wurden verworfen, `protokoll()` begrenzt jetzt auf 10 je Tag (Test).
> **10.12.2026 ≈ 22:30 Berlin – Entwickler-Sitzung:** **Plan für alle automatischen Sitzungen: `docs/desk/PLAN_SITZUNGEN.md` (ab 11.12. lesen
> und befolgen).** Neu: Scout-Vorwärtstest (Kurse nachführen, 20-T-Auswertung gegen SPY), Steckbriefe Top 5, Zusatzmerkmale Rückkauf/
> Verwässerung/Marge; Scout-Abruf nur in Aufbau und Abend (Tagesanalyse liest, Frist 15:25). B7 (Insider-Cluster historisch, PREREG-Nachtrag
> 10.12.) läuft – Ergebnis in `docs/desk/backtest_b7.md`. Vorschlagsliste: `docs/desk/VORSCHLAEGE_2026-12-10.md`.
> **10.12.2026 ≈ 20:30 Berlin – Entwickler-Sitzung: Scout (FIRMA §5, Nutzer: „Datenquellen, Qualität und Umfang, um Ideen zu scouten“):**
> `tools/desk_scout.py` durchsucht ≈ 6.000 US-Firmen (SEC): Form-4-Käufe marktweit (14 Tage: 5.342 Meldungen, 1.039 Kaufzeilen, 0 Lesefehler),
> neue 13D-Beteiligungen (88 in 30 Tagen), Umsatzwachstum aus XBRL Frames (4.400 Firmen; Gegenprobe 49/49 ohne Abweichung > 2 Pp.).
> Kandidaten mit Kurslage → App-Reiter SCOUT, Protokoll `desk/scout_log.csv` (erste 10 Einträge, nur anhängen, desk_check). Tageslauf
> braucht dafür bis ≈ 20 min länger (Insider-Teil max. 15 min). **Tagesanalyse: die ersten 5 handelbaren Scout-Kandidaten ansehen
> (desk/README.md); gute erst ins Universum, dann Watchlist – nie direkt als Idee.** Erste Spitze: RELY, FIVN, SEI (Insider-Cluster).
> **10.12.2026 ≈ 14:30 Berlin – Entwickler-Sitzung (Liste):** (1) Alle Seiten im hellen Design geprüft; Markdown-Ersatz `mdLite`, falls das CDN
> (marked/DOMPurify) nicht lädt. (2) Kompakt-Modus (Taste K, Knopf in der Seitenleiste) und Tasten 1–9 für die Reiter. (3) Risiko je Depot
> (PAPIER und DEPOT): Beta gegen SPY aus bis zu 120 Handelstagen (`kurse/*.json`), Sektor-Klumpen, größte Position, Szenario „SPY −5 %“.
> Es handelt sich um eine Schätzung; Schwellen sind rot markiert (Sektor >40 %, Einzelwert >25 %). Stand Papierdepot: LLY und ABBV, 100 % Gesundheit, Beta ≈ 0.
> FIRMA §5 abgehakt. Getestet: Playwright ohne JS-Fehler, 390 px ohne Überlauf, 109 Tests, desk_check ok.
> **10.12.2026 ≈ 12:45 Berlin – Entwickler-Sitzung:** Screener `FILTER` (Ansicht + Befehl, FIRMA §5 abgehakt), Hell/Dunkel-Knopf (Taste T),
> Fix „Nächste Termine“ (Datum im Stand war deutsch formatiert → vergangene Termine). Veröffentlichung der App jetzt nur noch 14:53 und 23:53
> (Wochenlimit; Ausfall 08.12. abends–09.12. wegen Limit). **Aufbau macht weiter mit Terminal Punkt 5 (Nachrichten-Leiste); Screener nicht doppelt bauen.**
> **10.12.2026 ≈ 12:00 Berlin – Aufbau (Terminal-Richtung Punkte 2–4, FIRMA §5):** (2) Wertpapier-Unterseiten per Befehl `TICKER DES/GP/FA/ERN/HDS/CN`
> (GP: Kurs gegen SPY, 1M–1J), Reiter auf der Seite; (3) Monitor `MON` (Indizes, Sektor-ETFs, Zinsen, Dollar, Öl – 1T/1W/1M als Farbtabelle;
> Gold/Bitcoin ohne freie Reihe → Lücke); (4) Börsengänge `tools/desk_ipo.py` (SEC 424B4 + S-1, Handelstage ab Prospekt; ARXS, ANT 14 Tage).
> Datenqualität: AI.PA 08.12. OHLC-Widerspruch der Quelle protokolliert korrigiert → 0 Fehler, 4 Warnungen. Ampel-Zeile im Journal 09.12. ergänzt
> (App las sonst „leer“). Geprüft im Browser (Playwright, Dateien direkt geladen). 109 Tests grün.
> **Nächster Schritt (Aufbau 11.12.):** Terminal Punkt 5 – Nachrichten-Leiste (laufende Liste aller Quellen mit Zeitstempel, Filter je Wert/Sektor).
> **10.12.2026 ≈ 06:30 Berlin – Verbesserungsliste 10.12. abgearbeitet (Nutzer: „Liste schreiben und selbständig abarbeiten“, FIRMA §5):**
> (1) Ausfallsicherheit: Zwischen-Commits Pflicht, Nachhol-Läufe `--art "… (nachgeholt …)"`, `desk_health` zeigt „verspätet“. (2) Yahoo-Drosselung:
> Wiederholung mit Wartezeit, query1/query2, zweite Runde. (3) AV-Ersatzkerzen: Plausibilitätsprüfung + protokollierte Umstellung auf Yahoo
> (`kurs_korrekturen.csv`): SPY 07.12. (Tief 690,65 → 718,92), S/LLY/ULTA 07.–08.12. – **Einstieg S jetzt 32,00 $** (vorher AV 32,09 $), kein Stop/Ziel
> berührt. (4) 8-K-Leser: LULU jetzt „gesenkt“. (5) `tools/desk_earnings.py` (Earnings-Vorlage im Tageslauf). (6) `tools/desk_alarme.py` +
> `desk/watchlist_alarme.csv` → App „Neu seit gestern“; **erster Alarm: NFLX B1 erfüllt** (Schluss 09.12. 59,94 $ > 59,68 $, Watchlist 1/3).
> 105 Tests grün. **Nächster Schritt:** Tagesanalyse 10.12. (CPI 14:30 Berlin, COST abends) nutzt Alarme + Earnings-Vorlage; Aufbau 10.12. Terminal Punkt 2.
> **10.12.2026 ≈ 05:10 UTC – Ausfall 09.12. (Läufer-Sitzung neu gestartet):** Aufbau, Tagesanalyse und Abendanalyse vom 09.12. kamen erst am
> 10.12. ≈ 05:00 UTC an. Nachgeholt: Commit der Abendanalyse 08.12. (LULU, keine Idee) und Abendanalyse 09.12. (Fed +25 bp; AVGO → Schatten
> X-20261209-1 + Watchlist; ADBE archiviert). **Nicht nachgeholt:** Tagesanalyse und Papier-Tagesidee 09.12. (wären verspätet), Aufbau 09.12.
> Vermerk in `desk/journal/2026-12-09.md`. **Nächster Schritt:** Aufbau 10.12. wie geplant (Terminal-Richtung Punkt 2); Tagesanalyse 10.12. (CPI, COST abends).
> **08.12.2026 ≈ 11:00 – Aufbau (Läufer-Sitzung):** Arbeitsliste 08.12. Punkte 1–4 erledigt (FIRMA §5): Läufe-Protokoll ok (erster
> Läufer-Eintrag 07.12. 21:41); **B6-Prüfung** im Tageslauf (`desk_geo.b6_status`, heute kein Signal: 131,2 < 185,6); **Europa über SEC 6-K**
> (SAP/FME/Qiagen, 41 Ergebnis-Meldungen, SAP mit echtem Veröffentlichungsdatum) → Terminschätzungen nur als zusätzliche Sperre
> (KONZEPT-Nachtrag 08.12.); Akten LULU/ADBE/AVGO/COST mit „Vorschau 08.12.“. 95 Tests grün. Datenqualität: 0 Fehler, 5 Warnungen
> (neu: FRED DEXUSEU 15 Tage alt – H.10 erscheint wöchentlich, an der Quelle nicht behebbar; 4× XBRL ohne Umsatzreihe wie bisher).
> Abendanalyse 07.12.: Yahoo 429 → AV-Ersatz (4 Abrufe); heute lief Yahoo wieder (147 Werte). Kein Artifact-Werkzeug in der Sitzung.
> **Nächster Schritt (Aufbau 09.12.):** Terminal-Richtung Punkt 2 – Wert-Ansicht mit Unterseiten per Befehl (`TICKER DES/GP/FA/ERN`).
> **08.12.2026 – App-Veröffentlichung automatisch:** Geplante Aufgabe „App veröffentlichen“ (täglich 11:53, 14:53, 18:53, 23:53 Berlin, Entwickler-Sitzung) holt `main` und veröffentlicht nur geänderte Dateien aus `app/desk/` (`tools/app_diff.py`). Läufe müssen also nur `app/desk/` aktualisieren und auf `main` pushen. Neues Design: dunkles Terminal, Kurszeile, Kürzel-Menü.
> **08.12.2026 – Mitarbeiter-Agenten angelegt** (`.claude/agents/`: red-team, earnings, makro, flow, risiko; FIRMA §1). Ab Do 10.12. in Tages-/Abendanalyse: Red Team vor jeder Idee, Earnings-Analyst abends (≤ 2). Prompts der geplanten Aufgaben sind entsprechend ergänzt.
> **08.12.2026 – Terminal-Richtung (Nutzer):** Befehlszeile in der App (Suchfeld: TOP, ECO, WEI, Ticker, „?“). Ausbauplan „Terminal-Richtung“ in FIRMA §5 – **Aufbau arbeitet ihn ab 08.12. von oben ab** (nach den Punkten der Arbeitsliste 08.12.).
> **ARBEITSLISTE Di 08.12.2026 (geschrieben 07.12. abends; jeder Lauf hakt seinen Teil im Journal ab)**
> *Aufbau 10:47:* (1) Ab heute laufen die geplanten Aufgaben über die Läufer-Sitzung – erste Zeile in `desk/laeufe.csv` prüfen
> (App → Daten → „Läufe“). (2) B6 (GPR-Spitze) als Schattenbuch-Vorwärtstest vorbereiten: Prüfschritt in `desk_daily`, der die
> Kreuzung des 7-T-Mittels über das 90-%-Quantil (2.520 T) meldet (`quant.geo.gpr`, Stand 07.12.: 61. Perzentil = kein Signal),
> mit Test. (3) Europa: SEC-6-K-Pressemitteilungen für SAP, Fresenius Medical Care, Qiagen in `desk_8k` (einzige freie und
> klar erlaubte Quelle, s. QUESTIONS 07.12.). (4) Coverage-Akten LULU, ADBE, AVGO, COST vor ihren Zahlen auffrischen.
> *Tagesanalyse 13:39:* Papier-Tagesidee vor 15:25 pushen. Offene Desk-Ideen **ULTA** (Einstieg 07.12. 675,00 $, Stop 634,50 $,
> Ziel 742,50 $) und **S** (32,00 $, Stop 29,12 $, Ziel 36,80 $) – Stand und Nachrichten. Papier P-20261207-1 LLY (Eröffnung
> 07.12. 1.437,00 $). Schatten LLY/HOOD. Bitcoin x/4 (Bedingung 1 erst nach der Fed 09.12. erfüllbar; 07.12. ≈ 48.056 $, Tief
> 40.864 $). Vor Fed (09.12., 20:00 Berlin) und CPI (10.12., 14:30 Berlin): neue Ideen nur mit Haltedauer-Risiko im Red Team.
> *Abendanalyse 22:41:* **LULU Q3** nach US-Schluss (Call 16:30 ET) – Watchlist-Bedingung: Überraschung + Guidance in dieselbe
> Richtung **und** nachbörsliche Reaktion ≥ 1 ATR **und** zweites Muster; Pressemitteilung über SEC 8-K (`desk_8k`, Leser seit
> 07.12. korrigiert), Transkript am Folgetag (`python -m tools.desk_av plan`). Vorschau Mi 09.12.: ADBE + AVGO nach Schluss, FOMC.
> *Budget:* Die Läufer-Sitzung meldete am 07.12. eine Warnung zum 7-Tage-Nutzungslimit (zurückgesetzt 10.12. 00:00 Berlin) – Läufe
> knapp halten (keine großen Backfills, Backtest-Labor erst wieder Montag).
> **07.12.2026 ≈ 18:30 – Zusatzquellen (Nutzer: „implementiere die komplette liste“; KONZEPT-Nachtrag 07.12. – nur Information):**
> Neue Werkzeuge `tools/desk_8k.py` (8-K-Pressemitteilungen lesen: 131 Meldungen, Prognose angehoben 33 / gesenkt 3 / bestätigt 5),
> `desk_geo.py` (GPR 167,1, 7-T-Mittel 131,2 = 61. Perzentil 10 J; GDELT-Themen + Schlagzeilen; SPY-Prüfung ohne Filterwirkung),
> `desk_cb.py` (Fed/EZB-RSS, arXiv q-fin – beide nur anhängen, desk_check prüft), `desk_finra.py` (Leerverkaufsvolumen 67 Tage),
> `desk_13f.py` (13F je Universumswert, Stichtag 30.06.2026 vs. 31.03.; Meldefehler der Fonds bereinigt, Split-Hinweis),
> `desk_av.py` (AV-Transkripte; LLY Q3: Firma 0,38, Analysten 0,11). Alles im Tageslauf (`desk_daily`, GDELT ≤ 3 min, 13F monatlich),
> in der App (Makro → Geopolitik & Notenbanken, Meldungen → Pressemitteilungen, Research → arXiv, Wert → Weitere Quellen) und in
> README/FIRMA §5. **Nicht genutzt:** AV-Nachrichtenstimmung (Premium, kostet Geld). **Grenzen:** GDELT aus der Cloud oft 429;
> 8-K-Auslesung per Muster (Stichprobe; „keines“ ≠ keine Prognose). **Nächster Schritt:** Montags-Forschung 14.12. nutzt die
> arXiv-Liste; ein Filter aus diesen Quellen nur mit Vorab-Registrierung + Backtest.
> **07.12.2026 ≈ 16:40 – Geplante Läufe konnten nicht pushen (403):** Den am 06.12. neu angelegten geplanten Aufgaben fehlt der Repo-Zugriff
> (kein Connector Claude_Code_Remote, kein add_repo in der Sitzung). Aufbau 10:47 und Tagesanalyse 13:39 liefen, ihre Commits blieben im Container.
> Die interaktive Sitzung hat die Tagesanalyse aus dem Verlauf übernommen (Journal, Forschung, Watchlist +HOOD +Kühlung, Schattenbuch LLY/HOOD mit
> Übertragungszeit, Vermerk im Journal). Der Aufbau-Lauf von heute ist verloren. Außerdem: `requirements.txt` + Einrichtungsskript (tabulate fehlte);
> `tools/desk_scalable.py` (Scalable-Connector nur lesend, Handelsfunktionen gesperrt). **Lösung (Nutzer-OK 07.12.):** Neue geplante Aufgaben
> feuern in die Läufer-Sitzung `session_01Pxo6QWue2WDXQfLGtWUMCG` (Repo angehängt, Push-Probe ok): Aufbau trig_01JpneK4zX8yWz6r2URdmwsA,
> Tagesanalyse trig_0117qstNLCaxsXfaZyNa9ZcG, Abendanalyse trig_01SfyqvrUsyKQVxVGona1zSc, Wochenbericht trig_01Nvc4Pbag4QLxDAfd9Nudx3. Die alten
> (…(analyst-desk)) sind deaktiviert. **Nächster Schritt:** Abendanalyse 07.12. 22:41 – prüfen, ob ihr Commit auf main ankommt.
> **07.12.2026 ≈ 13:50 – Tagesanalyse Mo 07.12. (geplanter Lauf, um ≈ 16:35 übertragen):** Heute keine Idee (Ampel ROT-GELB, FOMC 09.12./CPI 10.12.
> in jeder Haltedauer, alle Radar-Basisraten 0,20–0,34 < Break-even 0,385–0,42). Schattenbuch X-20261207-1 LLY, -2 HOOD. Watchlist +HOOD (Direktor
> Malka ≈ 15 Mio. $, 25.11., SEC Form 4), +Thema Rechenzentrums-Kühlung (Samsung/Modexus). Bitcoin 0/4. Forschung `desk/research/2026-12-07.md`
> (nur [S]). finviz/yahoo/stocktwits/arxiv/nber per Seitenabruf gesperrt (nur Websuche). **Nächster Schritt:** Di 08.12. Tagesanalyse, Mi/Do
> LULU-/ADBE-Earnings-Analyse.
> **07.12.2026 ≈ 14:00 – Papierdepot mit Tagesidee (Nutzer: „ständig Ideen liefern, eine pro Tag mindestens … selbständig
> simuliert kaufen“):** KONZEPT-Nachtrag 07.12. (eigenes Buch, Annahme-Regel unverändert), `tools/desk_paper.py`,
> `desk/papier.csv`. Der Tageslauf legt jeden Handelstag `P-JJJJMMTT-1` an; Ausführung und Depotwert werden nachgerechnet.
> Erste Idee P-20261207-1 **LLY** (Radar 96 Punkte, Basisrate 34 % < Break-even 40 % – als Risiko vermerkt), Kauf
> simuliert zur US-Eröffnung 07.12. App: „Idee des Tages“ auf Heute, Ansicht „Papierdepot“. 62 Tests grün.
> **Nächster Schritt:** Die Tagesanalyse nennt die Tagesidee in der Push-Nachricht. Ein Urteil über das Papierdepot gibt es
> erst nach 40 abgeschlossenen Trades.
> **07.12.2026 ≈ 11:15 – Trading-Desk-Ausbau mit Ideen aus dem Bot (Nutzerauftrag, QUESTIONS 07.12.):** Backtest-Labor
> `tools/desk_backtest.py` nach Bot-Regeln (PREREG vor dem Lauf committet, IS/OOS, Placebo, 1,5× Kosten, Varianten-Zähler).
> **Ergebnis: B1 RSI(2), B2 RSI(2)+HMM, B3 Turn-of-Month, B4 52-W-Hoch – alle nicht bestanden** (`docs/desk/backtests.md`).
> B4 hat zwar OOS-PF 1,30, liegt aber unter dem Placebo derselben Aktien – das ist Survivorship, kein Signal. Dazu:
> Instrumenten-Stamm + Indizes (`tools/desk_instruments.py`), Ordervorschau und manuelle Übergabe ohne jede Ausführung
> (`tools/desk_order.py`, `desk/broker.json`, `docs/desk/BROKER.md`), Meldungs-Feed mit Herkunft und neu/bekannt
> (`tools/desk_feed.py`, `data/desk/feed_gesehen.csv`, nur anhängen). App: neue Ansichten Instrumente, Meldungen, Tests; Lagebild
> auf Heute; Idee → „Warum hier · Risiken · offene Fragen · Ordervorschau“. desk_check prüft auch `desk/backtest_varianten.csv`
> und `feed_gesehen.csv` auf Nur-Anhängen. 58 Tests grün. Keine Regeländerung.
> Korrigiert: Die Depotkurve im Backtest hatte das Engagement nicht gedeckelt (MaxDD überzeichnet); NaN machte data.json
> ungültig. Beides behoben, mit Tests.
> **Nächster Schritt:** Tagesanalyse wie gewohnt. Neue Varianten nur nach einem PREREG-Nachtrag. Nutzerantworten zu
> broker.json und Handelbarkeit abwarten (QUESTIONS 07.12.).
> **06.12.2026 ≈ 22:00 – Kurse aus Yahoo (Nutzer: „nutze auch andere Quellen als Alpha Vantage“, Wahl „Nasdaq + Yahoo“):**
> 147/150 Werte mit 2 Jahren Tageskerzen (`python -m tools.desk_sources prices`, im Tageslauf täglich 1 Monat). AV-Bestand
> unverändert (Abgleich 0,0 %). Radar jetzt 131 Werte, Stärke gegen Börsen-Maßstab, Nicht-US ohne Zahlentermin gesperrt,
> Basisrate ≤ 50 % Empirie (FIRMA §5). Datenqualität: 0 Fehler, 4 Warnungen. **Nächster Schritt:** Tagesanalyse Mo 07.12.
> mit `python -m tools.desk_daily`; Zahlentermine für DAX/EU-Kandidaten in `desk/kalender.md` eintragen, damit das Radar sie freigibt.
> **06.12.2026 ≈ 21:30 – Oberfläche (Nutzer: „mach weiter, denke auch an das Interface“):** Wertpapier-Ansicht `#wert/TICKER`
> für alle 150 Werte (Chart, Kennzahlen, Quartalszahlen vs. Branchen-Median, Insider, Zahlen, Ideen, Akte), Suche (Taste „/“),
> Ticker überall verlinkt, Datenstand je Quelle im Kopf, Navigation zweistufig. `desk_app` liefert dafür `quant.werte` und
> `quant.quellen_stand` (data.json ≈ 500 KB). Keine Regeländerung. **Nächster Schritt:** Tagesanalyse Mo 07.12. (`desk_daily`).
> **06.12.2026 ≈ 21:00 – Evaluations-Ausbau (Nutzer: „weitere Evaluationsprozesse und Daten, Liste abarbeiten“), Liste 1–9 in
> FIRMA §5 erledigt:** `tools/desk_dq.py` (Datenqualität, 0 Fehler/4 Warnungen/4 Hinweise), `tools/desk_stats.py` (MAE/MFE,
> Beta/Alpha, Bootstrap, nötige Ideenzahl ≈ 891 bei 6 % Streuung, Ergebnis nach Ampel, Merkmals-Labor), `desk/regime_log.csv`
> (Marktlage je Tag, nur anhängen, desk_check prüft), `tools/desk_snapshot.py` (`data/desk/snapshots/`, täglich, nie überschreiben),
> SUE + Aktienzahl-Änderung aus SEC XBRL (`fundamentals.csv`), FRED +NFCI/IG-Aufschlag/DTB3/UMCSENT. Alles im Tageslauf und in der App
> (Empfehlungen → „Vertiefte Auswertung“, Daten → „Datenqualität“, SUE/Aktien J/J in Radar und Fundamentaldaten). 40 Tests grün.
> Keine Regeländerung; SUE/Rückkäufe nur Anzeige, bis das Merkmals-Labor (ab Jan. 2027) Vorhersagekraft zeigt.
> **Nächster Schritt (genau einer):** Tagesanalyse Mo 07.12. mit `python -m tools.desk_daily`, dann Plan-Kurse laden.
> **06.12.2026 ≈ 20:00 – Bausteinliste abgearbeitet (Nutzer: „arbeite deine Liste selbständig ab“):** (2) Insider-Einstufung
> Routine/opportunistisch (`data/desk/insider/kaeufer.csv`, 12 Käufer, alle opportunistisch); (3) Kalibrierung nach Prognose-Bändern;
> (4) Earnings-Reaktion aus SEC 8-K 2.02 (`data/desk/earnings_8k.csv`, 2.115 Meldungen; S +20,0 %, ULTA +5,9 % am 04.12. stimmen
> mit dem Journal) + geschätzte nächste Termine (Vorjahresquartal + 52 Wochen) als Radar-Sperre; (5) Makro-Termine (FOMC/CPI/
> Arbeitsmarkt) in `desk/kalender.md`; (7) Monatsbilanz in der App. Kurse +LULU, +ADBE (AV, protokolliert 4 heute in dieser Sitzung).
> Fehler behoben: CIK→Ticker-Umkehrung war mehrdeutig (BA/ORCL fehlten). Offen: (1) Kursabdeckung (8/68), (6) Kongress per AV nur
> je Ticker → nur für Kandidaten; 13F später, (8) BaFin nicht erreichbar. 34 Tests grün.
> **06.12.2026 ≈ 19:00 – Radar-Protokoll + Tageslauf:** `desk/radar_log.csv` (nur anhängen, desk_check prüft; erste Einträge
> R-20261206-1 S, -2 ULTA, Einstieg Mo 07.12.), Branchenstärke im Radar, `python -m tools.desk_daily`. Geplante Bausteine 1–8 in
> FIRMA §5. 31 Tests grün. **Nächster Schritt (genau einer):** Tagesanalyse Mo 07.12. mit `python -m tools.desk_daily`, dann
> Abrufplan-Kurse laden (QQQ, IWM, LULU, ADBE, BA, CAT, INTC, AVGO), `--offline --no-radar` erneut, Basisrate je Kandidat ins Journal.
> **06.12.2026 ≈ 19:00 – Datensammler + Quant-Werkbank + App-Ausbau (Nutzer: „vollständige Analysten-App mit Empfehlungen, so viele
> Daten wie geht“):** Neue Cloud-Umgebung **„analyst-desk“** (Hosts fred.stlouisfed.org, www.sec.gov, data.sec.gov – vom Nutzer
> freigegeben). `tools/desk_sources.py`: 15 FRED-Makroreihen (`data/desk/macro/`), SEC Form 4 für 68 US-Werte (`data/desk/insider/`,
> 1.551 Meldungen/4.476 Transaktionen, inkrementell), SEC-XBRL-Quartalszahlen (`data/desk/fundamentals.csv`, 66/68 Werte).
> `tools/desk_data.py`: AV-Antwort einspielen + Abrufprotokoll `data/desk/abrufe.csv` + Abrufplan. `tools/desk_quant.py`: Basisrate,
> Stop/Ziel-Vorschlag, Break-even, Radar, Insider-Cluster, Quant-Ampel, Prognose-Labor (`docs/desk/quant.md`). App: Ansichten
> Empfehlungen / Markt & Makro / Daten, „jetzt“-Punkt auf den Leitern. Kurse neu: NFLX, GS (AV compact, 2 Abfragen). Watchlist +3
> (Insider: BA-Cluster, CAT-Cluster, INTC-CEO-Kauf). 30 Tests grün, desk_check ok. Befund: Basisrate ohne Drift ≈ 32–36 % vs.
> Break-even ≈ 39–40 % → Ideen brauchen echten Informationsvorsprung, sonst verlieren sie nach Kosten.
> Stooq ist aus der Cloud nicht nutzbar (Browser-Prüfung) → Kurse weiter über AV nach `python -m tools.desk_data plan`.
> **Nächster Schritt (genau einer):** Tagesanalyse Mo 07.12.: `python -m tools.desk_sources all`, Plan-Kurse (QQQ, IWM, LULU, ADBE,
> BA, CAT, INTC …) laden, Basisrate je Kandidat im Journal nennen; danach Radar-Protokoll (FIRMA §5) bauen.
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

## 19.12.2026 (später) – ANT-Analyse (Nutzer: „Weiter“)
- **ANT-Akte mit Kennzahlen, These, Risiken, Bewertung** aus dem 424B4: Umsatz je Quartal Q1 25 – Q3 26 (Q3 26: 16.956 Mio. $, +1.127 % J/J, +47 % Q/Q), op. Ergebnis Q2 26 +974 / Q3 26 −567 Mio. $, op. Cashflow 9 M +6,6 Mrd. $, Liquidität pro forma 232 Mrd. $; GAAP-Verlust fast ganz aus Neubewertung der Wandelanleihen (−94,3 Mrd. $). EV ≈ 22× Q3-Jahresrate / ≈ 43× Umsatz 12 M (eigene Rechnung, Börsenwert Finnhub). These falsifiziert bei Umsatz Q4 < Q3 oder Rechenkosten > 70 % vom Umsatz. Keine Idee (Radar erst ab 30 Tagen, Termin offen, Watchlist 2/4).
- **CEG-Warnung geklärt:** 10-Q Q3 am 09.11. eingereicht, aber SEC-companyfacts enthält die Zahlen noch nicht (Quelle, kein Leserfehler) – Warnung bleibt.

## 19.12.2026 – Datenqualität neue Werte (Nutzer: „Ok dann weiter arbeiten“)
- **ANT-Sperrfrist korrigiert (Primärquelle 424B4, „Shares Eligible for Future Sale“):** keine 90-Tage-Frist, sondern gestaffelte Freigaben ab Prospektdatum 18.11.2026 – 15.12.2026 (303 Mio.), **05.01.2027** (303 Mio.), **19.01.** (353 Mio.), **02.02.** (353 Mio.), 2. Handelstag nach den Jahreszahlen GJ26 (1,7 Mrd.), danach alle 14 Tage je 480 Mio.; Rest nach Q1-Zahlen bzw. spätestens 17.05./18.11.2027. Tabelle in `desk/coverage/ANT.md`. **Watchlist: B4 nicht erfüllt → ANT 2/4** (datierte Korrektur in der Zeile; die Abendanalyse 18.12. hatte B4 auf Basis der falschen 90 Tage als erfüllt gewertet).
- **Umsatz-Fehler im XBRL-Leser behoben** (`desk_sources._quarterly`): Bei gleichem letzten Quartal gewann der Teilumsatz „RevenueFromContractWithCustomer…“. Jetzt zählen „Revenues“ bzw. „RevenuesNetOfInterestExpense“, wenn > 5 % größer. Betroffen: CRCL (207 Mio. → 864,9 Mio. $; op. Marge 100 % → 24 %), SOFI (163 Mio. → 1,385 Mrd. $; Nettomarge 147 % → 17 %), AFRM, MELI, CEG, VST, COP. Banken unverändert. 4 Tests (`tests/test_desk_sources_umsatz.py`).
- **App:** Margen über ±100 % mit ⚠ und Erklärung (`MGW`, z. B. MSTR – Bitcoin-Bewertungsgewinne, IONQ – Optionsschein-Neubewertung; echte GAAP-Werte, aber verzerrt). App „19.12. a“.
- **NBIS-Akte:** Q3-2026-Zahlen aus SEC 6-K (Umsatz 980,8 Mio. $, +571 %, Bruttomarge 77,6 %, bereinigtes EBITDA 465,8 Mio. $); XBRL enthält nur Yandex-Altdaten in Rubel. ANT: noch kein 10-Q.
- DQ 0 Fehler / 6 Warnungen (ANT/NBIS ohne XBRL-Reihe, CEG Quartal 06/2026, IONQ/MSTR Margen), 237 Tests, desk_check ok, 27 Seiten PC/Handy 0 Fehler.

## 18.12.2026 ≈15:30 – Mehr Werte + Termine (Nutzer: „mehr Aktien und Werte in der App … Anthropic fehlt“; „Ja“ zur Host-Freigabe)
- **Universum +27 US-Werte (250 → 277), US-Tech-Seite 50 → 76:** ANT (Anthropic, Nasdaq seit 19.11.2026, SEC 424B4), CRWV, NBIS, ALAB, CRDO, SNDK, COHR, LITE, CIEN, HPE, WDC, STX, APH, VST, CEG, IONQ, TTD, AXON, RDDT, RBLX, DASH, ABNB, MELI, SOFI, AFRM, CRCL, MSTR – alle Ticker/Namen gegen SEC `company_tickers_exchange.json` geprüft. Kurse 2 J. (Yahoo; ANT 20 Tage, Abgleich mit Watchlist ok), Finnhub (Überraschungen, Empfehlungen, Kennzahlen, News), SEC (XBRL, Form 4, 8-K), 27 Akten-Entwürfe. US-Tech-Gruppen in der App ergänzt (`TCX`).
- **ANT:** nicht im Radar bis 30 Handelstage (≈ Anfang Jan.); erster Quartalstermin unbestätigt → `desk/termin_zweifel.csv` (gesperrt). Akte mit IPO-Fakten. Watchlist-Bedingung 1 (≥ 20 Handelstage) ist seit 17.12. erfüllt – prüft die nächste Analyse.
- **DQ jetzt 0 Fehler / 9 Warnungen** (alle neue Werte): ANT/NBIS ohne XBRL-Umsatzreihe (ANT: noch kein 10-Q; NBIS: 20-F/6-K-Emittent), CEG letztes Quartal 06/2026, unplausible Margen aus XBRL bei CRCL, IONQ, MSTR (Bitcoin-Bewertungsgewinne) – vor Verwendung an der Quelle prüfen.
- **Termine:** baesystems.com, investors.baesystems.com, www.bat.com freigegeben (Nutzer) – beide liefern Bot-Abwehr (Imperva 403), nicht umgangen. **BATS.L bestätigt: Preliminary Statement 2026 am 11.02.2027** (Finanzkalender im BAT-Halbjahresbericht, SEC 6-K 30.07.2026) → Sperre aufgehoben. BA.L bleibt gesperrt (keine Firmenbestätigung erreichbar).
- Prüfung: Konsolen-/Textprüfung inkl. #wert/ANT, CRWV, MSTR, CRCL bei 1920/1100/390 px 0 Fehler; 27 Seiten PC/Handy 0; 233 Tests; desk_check ok.

## 18.12.2026 ≈14:00 – Weiter selbständig (Nutzer: „Weiter selbständig arbeiten“)
- **Startseite straffer:** Watchlist zeigt je Wert nur den letzten Stand-Eintrag (≤ 110 Zeichen, voller Text als Tooltip); ist „Neu seit gestern“ eingeklappt, nimmt die Watchlist die ganze Breite; eingeklappte Abschnitte schlanker.
- **Signal-Tabelle am PC kompakter** (Zeilenhöhe), mehr Werte ohne Scrollen.
- **Neuer App-Test** `tests/test_app_ui.py`: alle Script-Blöcke parsen, keine alten $/€-Regeln, keine Broker-/Order-Aufrufe in der App.
- **BA.L / BATS.L Zahlentermine:** Finanzkalender bei baesystems.com und bat.com sind im Netz der Sitzung nicht freigegeben – kein Termin eingetragen (nichts erfunden); beide bleiben wegen „Zahlentermin unbekannt“ gesperrt. Freigabe der Hosts wäre Nutzer-Entscheidung.
- Prüfung: Konsolen-/Textprüfung 1920/1100/390 px 0 Fehler, 27 Seiten PC/Handy 0 Fehler, 233 Tests grün, desk_check ok.

## 18.12.2026 ≈13:15 – Oberfläche & Qualität (Nutzer: „weiter selbständig an interface und qualität“)
- **Währung korrigiert (Quelle):** `desk_instruments` führte UK/CH/Nordics als „USA/USD“ → jetzt Währung aus `universe.csv` (GBp, CHF, SEK, NOK, DKK), Regionen Großbritannien/Schweiz/Schweden/Norwegen/Dänemark/Finnland; Liquiditätsstufe für Fremdwährungen über den letzten FRED-Kurs in EUR (`umsatz_vergleichbar`, ohne Kurs „unbekannt“). Vorher z. B. Glencore-Umsatz in Pence als Dollar gezählt.
- **App-Währung zentral:** `CURW`/`CURT` (Universum → Instrumente) statt elf verstreuter $/€-Regeln: Kursmonitor, Wert-Seite, Top-3-Karten, Kennzahl-Raster, Papierdepot. Straumann zeigt „114,00 CHF“ statt „$“, Glencore „461,00 p“.
- **Kursmonitor:** Filterknopf zeigte rohen SVG-Code („<svg class=…>Short-Kandidaten“) – behoben. Prüfskript sucht jetzt auch nach sichtbarem HTML.
- **Ersatz-Chart:** Lädt die Chart-Bibliothek (cdn.jsdelivr.net) nicht, zeigen Kursmonitor und Wert-Seite einen SVG-Chart (Schluss, 50/200 T) statt „nicht erreichbar“.
- **US-Tech PC:** ↑ ↓ auf eine ausgeblendete Zeile klappt die Tabelle auf. Gesperrte Werte nennen den Sperrgrund unter „Dagegen“.
- **Einheitlich:** alle Kennzahl-Kacheln im Stil der KPI-Leiste (ohne Mono); ISO-Datum in Tabellen deutsch (17.12.2026), Sortierung bleibt über `data-v`.
- Messung lokal: Signale sichtbar nach 0,76 s, Seitenwechsel < 0,12 s. Tests 228 grün, desk_check ok.

## 18.12.2026 ≈12:30 – Fehlerbehebung (Nutzer: „bug fixing und fehlerbehebung“)
- **Datenqualität 4 Fehler → 0:** London-Kerzen 02.03.2026 (GLEN.L, RKT.L, SSE.L, TSCO.L) mit Eröffnung > Hoch (Yahoo) – Hoch auf Eröffnung gesetzt über `desk_data.correct_day`, protokolliert in `data/desk/kurs_korrekturen.csv` (Regel wie DDOG 12.12.).
- **Warnungen 3 → 0:** UMCSENT erscheint bei FRED einen Monat verzögert → Grenze 100 statt 75 Tage (`desk_dq.LAG1M`). Krypto-ETPs unter WKN (A3GMKD …) laufen jetzt im Xetra-Kalender statt im US-Kalender.
- **„Läufe: Lauf fehlt“ war Fehlalarm:** Der Wochenbericht 13.12. wurde von `desk_daily.lauf_art` als „Tagesanalyse“ protokolliert. `lauf_art` nutzt jetzt `desk_health.art_von` (So 15–21 Uhr = Wochenbericht); `desk_health` wertet eine Art an einem ungeplanten Wochentag nach der Uhrzeit. Status jetzt grün.
- **Nachrichtenleiste:** 8-K-Items lesbar („Quartalszahlen“ statt „Items 2.02,9.01“, `desk_feed.items_text`).
- **App:** doppelte Sektor/Branche im Kopf der Wert-Seite entfernt; kleine Bewegungen mit einer Nachkommastelle („+0,4 %“ statt „+0 %“).
- Prüfung: Konsolen-/Textprüfung (undefined/NaN) über alle Seiten und Unterseiten bei 1920/1100/390 px: 0 Fehler; Tests grün; desk_check ok.

## 18.12.2026 ≈12:00 – PC-Optimierung + Pro/Contra-Analyse (Nutzer: „interface und datenanalyse optimieren … auf pc nutzung optimiert“)
- **Breite Bildschirme:** Inhalt bis 1640 px (ab 1500 px), 1780 px (ab 1900 px); Top-3-Karten füllen die Zeile.
- **Signale und US-Tech ab 1400 px als Liste + feste Detailspalte rechts:** 6-Monats-Chart aus `kurse/<T>.json` mit 50/200-Tage-Linie, Stop und Ziel als Linien; Pro/Contra, Dafür/Dagegen, neueste Firmennews, „Analyse öffnen“. Tastatur: ↑ ↓ wechselt die Aktie, Enter öffnet die Analyse. Unter 1400 px bleibt das Aufklappen in der Zeile.
- **Neue Analyse „Pro / Contra“:** `t3Fak(x)` zählt die unabhängigen Faktoren für/gegen die Richtung (relative Stärke, Trend 50/200, 52-Wochen-Hoch, Wochenschwung, Umsatz SEC, Insider, KGV, Zahlentermin, Trefferquote, Ampel). Spalte in der Signal-Tabelle, Zeichen auf den Top-3-Karten, neue Reihenfolge „Pro − Contra“ und „Trefferquote“. Nur Darstellung – die Annahme-Regel (Trefferquote ≥ Break-even) bleibt allein maßgeblich.
- **Wert-Seite:** Dafür/Dagegen ab 1400 px nebeneinander, Trefferquote-Balken begrenzt.
- Prüfung: 27 Ansichten bei 1360/1440/1920 px und Handy fehlerfrei; 219 Tests; desk_check ok.

## 18.12.2026 ≈11:00 – Alle Seiten im ruhigen Stil (Nutzer: „Alles umbauen und optimieren“)
- **Klappen auf allen Seiten** (außer Signale, News, Welt): ab 4 Abschnitten sind die hinteren zu; Zustand in localStorage `desk-zu`.
- **Ordnung:** Tabellen > 15 Zeilen zeigen 12 + „Alle N Zeilen zeigen“; Absätze ≥ 300 Zeichen auf 3 Zeilen + „mehr“.
- **Markdown-Akkordeon** für lange Berichte (Team, Research): je h2 ein Aufklapper, erster offen.
- **US-Tech:** KPI-Leiste, kompakte Zeilen mit Aufklappen (Einschätzung, Kurs & Trend, Analysten, Zahlen & News), Streudiagramm zugeklappt.
- **Watchlist-Karten:** Fortschritt + Bedingungen sichtbar, Rest unter „Hintergrund & Verlauf“.
- **Kalender:** vergangene Termine ausgeblendet (Knopf), nur die nächsten 10 sichtbar + „Alle kommenden“.
- **Ideen:** Kennzahlen als KPI-Leiste; lange Zellen in Ideen/Schattenbuch auf 2 Zeilen (Klick klappt auf).
- Prüfung: alle 27 Ansichten PC+Handy fehlerfrei, 219 Tests, desk_check ok. Seitenhöhen z. B. Empfehlungen 36 439 → 1 716 px, Meldungen 32 363 → 2 850 px.

## 18.12.2026 ≈10:00 – Ruhige Ansicht + Europa-News über Yahoo (Nutzer: „zu viel Text … Infos nur auf Wunsch“, „cleaner und übersichtlicher“)
- **Europa-Firmennews**: GDELT trennt aus der Cloud jede Verbindung (Verbindungsabbruch, nicht nur 429). `desk_firmennews.eu_yahoo()` nutzt jetzt zuerst die Yahoo-Finanzsuche (gleiche inoffizielle Schnittstelle wie die Kurse, Desk-Kennname): nur Meldungen, die Yahoo dem Kürzel zuordnet oder deren Titel den Namen nennt, max. 30 Werte je Lauf reihum, Kontingent „yahoo/news“. GDELT nur noch Ersatz. Erster Lauf: 30 Werte, 63 Meldungen. 2 neue Tests (219 passed).
- **Signale-Seite**: Top-3-Karten kompakt (Trefferquote als Balken mit Strich = nötig, Stop/Schluss/Ziel in einer Zeile, Red-Team- und News-Abzeichen; Begründung, Red-Team-Text und Tabelle im Aufklapper). Statusbox mit Kurzsätzen, Rechnung „Warum so wenige Ideen?“ im Aufklapper. Kennzahlen als schmale Leiste (Desk-Ampel statt Quant-Regime – vorher widersprüchlich GELB/ROT). Tabelle: eine Zeile je Aktie (Richtung, Status, Trefferquote/nötig, News-Symbol), Zeile antippen = Details (Stop/Ziel, Warum, News, Analyse öffnen), 30 Zeilen + „weitere zeigen“, Filter als Auswahllisten. Seitenhöhe ≈ 25.700 → deutlich kürzer.
- **Überall**: lange Untertitel hinter Info-Symbol (ⓘ), Quellen-/Methoden-Absätze (`.dnote`) hinter „Quellen & Methode“; Schalter „Erklärungen an/aus“ in der Seitenleiste (localStorage `desk-info`).
- **Startseite**: Abschnitte auf-/zuklappbar, standardmäßig zu: Marktbreite, Heatmap, Sektor-Rotation, Scout (localStorage `desk-zu`).
- **Wert-Seite**: oben Kasten „Urteil“ (Richtung, Status, Stop/Ziel, Trefferquote-Balken, Dafür/Dagegen aus `t3Begr`, Urteil-Absatz der Akte); Einschätzung/News-Detail im Aufklapper; Akte als „Analysten-Akte lesen“ eingeklappt; Insider, Nachrichten, Zahlen standardmäßig zu.
- **News-Seite**: eine Zeile je Meldung (Richtung, Kürzel, Schlagzeile); „Mögliche Auswirkung“ + Quelle + Team fragen erst nach Antippen; 40 Meldungen + „weitere zeigen“; Filterleisten am Handy seitlich wischbar; Quellenhinweis Europa = Yahoo-Suche.

## 18.12.2026 ≈08:10 – Interface-Überarbeitung (Nutzer: „einheitlich, professionelle Icons, Weltkarte, interaktiv, easy to use“)
- **Weltkarte neu** (`weltKarte()` in app/desk/index.html): Regionen-Zoom (Welt/Europa/Amerika/Asien & Pazifik) mit Animation, Zoom-Knöpfe, Doppelklick-Zoom, Ziehen zum Verschieben, Werte direkt auf der Karte (Beschriftung am größten Landesteil), Rangfolge daneben mit Balken und Hover-Kopplung zur Karte, Klick auf Land/Rangzeile wählt und zoomt, Esc hebt Auswahl auf, durchgehende Verlaufs-Legende mit Werten. Alte Rangliste #wm-rk entfernt (doppelt).
- **Icons**: Lucide-Sprite um ~35 Symbole ergänzt (lucide-static 0.460.0, ISC); `ICI(name)` für Inline-Icons. ⚠/☀/☾/▤/◐/▣/✓ und ▲/▼ in Bedienelementen durch Icons ersetzt; US-Tech hat jetzt Icon (cpu).
- **Top 3**: drei gestapelte Hinweise → eine Statusbox mit Icons (keine Position / Ampel ROT / Kursstand), abgelehnte Werte als Chips.
- **Zahlen**: `.num` ohne Monospace (nur tabellarische Ziffern), Monospace bleibt im Terminal-Skin.
- **Alle Tabellen `.t` sortierbar** per Klick auf die Spaltenüberschrift (deutsches Zahlenformat), außer Tabellen mit eigener Sortierung.
- Geprüft: 27 Ansichten PC + Handy ohne Seitenfehler und ohne seitliches Scrollen, Dunkel-Modus; 217 Tests, desk_check ok.

## 13.12.2026 abends – Signale, Short frei, Menü (Nachtrag 13.12. (5))
- `tools/desk_signale.py` → data.json `quant.signale`; App-Seite `#signale` (erste im Menü), Kasten „Signale“ auf Start und in jeder Wertansicht.
- Stand jetzt: 211 Werte; LONG 99 (28 umsetzbar, 70 gesperrt, 1 Desk-Idee S), SHORT 72 (30 umsetzbar, 42 gesperrt), NEUTRAL 40.
  **Kein** umsetzbarer Wert hat „stark“: Basisrate unter Break-even (Ø 29 % vs. nötig ~41 %) – wird in der App offen gesagt.
- Viele Sperren = „Zahlentermin unbekannt“ (Nicht-US ohne Kalender) → Verbesserung: freie Quelle für EU-Zahlentermine suchen.
- Short-Ideen ab 14.12. in signals.csv erlaubt (`desk_check.SHORT_FREI_AB`). Menü: „Für dich“, „Markt“, „Mehr“ (aufklappbar).

## 13.12.2026 – Europa außerhalb Euro (Nachtrag 13.12. (4))
- Universum +78: 72 × `EUROPA` (.L/.SW/.CO/.ST/.OL), 6 × Finnland (.HE) unter `EU`; neue Spalte `waehrung`; Maßstab `EXSA.DE`.
- Ashtead (AHT.L) fehlt bei Yahoo (404), Roche läuft als `ROP.SW` (Genussschein; ROG.SW 404), Compass (CPG.L in USD notiert) und
  Novo Nordisk (schon als NVO) bewusst nicht aufgenommen.
- Währung: `desk_order.fx_je_eur()` (FRED-Kreuzkurse), Papierdepot rechnet je Währung; Umsatz für Spread-Stufe in EUR (nur neue Währungen).
- Scalable-Pflicht ab 14.12.: `desk_check` und `desk_paper.pick` nutzen `desk/scalable_handelbarkeit.csv` (noch leer!) →
  in `EUROPA` gibt es erst Ideen, wenn Werte dort „bestätigt“ sind. Radar zeigt die neuen Werte schon (z. B. SOON.SW, IMB.L, LONN.SW).

## 13.12.2026 – Kontingent-Buch (Nutzer: „selbst organisieren, dass das Kontingent für News und Marktanalyse reicht“)
- `tools/desk_kontingent.py`: zählt Abrufe je Quelle und Zweck (news/analyse) pro Tag; Analyse hat Vorrang (Reserve je Quelle).
  Finnhub 4000/Tag (Anbieter: 60/min; Tagesdeckel eigene Vorsicht), Reserve 1500 · GDELT 600, nach 429 60 min Pause für alle · Yahoo 1500 (eigene Vorsicht), Reserve 500 · Alpha Vantage 25 (Anbieter), Reserve 20.
  Eingebaut in desk_finnhub._get, desk_geo._gdelt, desk_sources.yahoo_get, desk_vorschau; desk_newslauf läuft als „news“.
- Zählung liegt in data/desk/kontingent/ (nicht im Repo, je Umgebung; dort jetzt auch der Europa-Reihum-Stand). App: Datenstatus → „Kontingent heute“.
- Claude-Nutzung: News-Puls nur noch 8–12 und 14–21 Uhr (13 Läufe/Tag); in den Stunden der Tages-/Abendanalyse (13:39, 22:41) holt die Analyse die News selbst.

## 13.12.2026 – News-Puls (Nutzer: „die news müssen live sein“)
- Geplante Aufgabe „News-Puls“ trig_012e2yW4xwE7F749KS2v6Vz1: stündlich Mo–Fr 08–22 Uhr Berlin (kürzer erlaubt die Plattform nicht), läuft in der Läufer-Sitzung:
  `python -m tools.desk_newslauf` → data.json veröffentlichen → Arbeitskopie zurücksetzen (kein Commit).
- App zeigt „News-Stand HH:MM (vor X Min)“ mit Ampelpunkt. Live direkt aus der App geht nicht (Plattform sperrt fremde Server).
- Twelve Data/Alpha Vantage als News-Quelle geprüft: unbrauchbar bzw. kostenpflichtig (siehe recherche_2026-12-12_app_daten.md).

## 13.12.2026 abends – Firmen-News für alle Werte (Nutzer: „firmennews von allen erfasst“)
- Neu `tools/desk_firmennews.py`: US-Werte (Depot, Ideen, Watchlist, Papierdepot, ganzes US-Universum; 68) über Finnhub company-news;
  Europa-Werte (Depot außerhalb USA, XETRA/EU-Universum; 62) über GDELT per Firmenname, reihum mit Zeitbudget (Stand `data/desk/finnhub/eu_reihum.json`).
  GDELT drosselt diese Umgebung derzeit (HTTP 429) → Lauf bricht nach 2 Ablehnungen ab und macht beim nächsten Mal an derselben Stelle weiter.
- Depot: Meine geplanten Läufe lesen den App-Speicher (db_list) und schreiben nur Kürzel;Name nach `desk/depot_ticker.txt` (keine Mengen/Preise).
  `desk_news._positionen()` kennt jetzt `depot`; die News-Seite markiert diese Werte als „Depot“.
- Deutsche Schlagzeilen-Stichwörter (senkt Prognose, Gewinnwarnung, Großauftrag …) in `desk_news`.
- Eingebunden: desk_daily (ersetzt den alten Finnhub-Nachrichtenschritt), desk_vorschau.laden (Frühlauf), Trigger-Prompts „App veröffentlichen“ und „Frühlauf“.
- Stand: 736 News-Einträge, 72 Werte mit Schlagzeilen. pytest 202 ok, desk_check ok, keine Konsolenfehler, kein Überlauf.

## 07.12.2026 abends – App-Test, Ideen-Check, Backtest B5/B6
- App-Test: alle neuen Bausteine in `data.json` und allen Ansichten, keine JS-Fehler. 8-K-Leser verwechselte Marge mit Umsatz (ULTA +40,5 % statt +7,8 %) → korrigiert, `python -m tools.desk_8k --neu-lesen`.
- Ideen-Check (ULTA, S, LLY, HOOD, Bitcoin 0/4, Anthropic nicht börsennotiert – Amazon-Beteiligung laut 10-Q): `desk/journal/2026-12-07_ideen-check.md`.
- Backtest: B5/B5v nicht bestanden, **B6 GPR-Spitze bestanden, aber nur ≈ 24 unabhängige Episoden** → nur Schattenbuch-Vorwärtstest bei der nächsten Kreuzung (PREREG-Ergebnis-Abschnitt). Tagesanalyse: GPR-Perzentil in `quant.geo.gpr` prüfen.
- Offen: Europa-Quelle (EQS-RSS braucht Host-Freigabe durch den Nutzer).
