# Recherche 12.12.2026 (2): Oberfläche, freie Datenquellen, Quellen mit kostenlosem Schlüssel

Nutzerauftrag 12.12.2026: „GitHub und das Web absuchen, um Ideen für die App zu finden … Bausteine implementieren und testen, auch fürs
Interface und Datenquellen; Quellen mit Anmeldung schicken.“ Ergänzt `docs/desk/github_recherche_2026-12-12.md` (edgartools, Kalender, alphalens …).

## Sofort umgesetzt (getestet, im Tageslauf)
| Baustein | Quelle / Lizenz | Was der Desk jetzt hat |
|---|---|---|
| **CFTC Commitments of Traders (Traders in Financial Futures)** | [publicreporting.cftc.gov](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ExplanatoryNotes/index.htm), US-Behörde, frei, ohne Schlüssel | `tools/desk_positionierung.py`: Netto-Position von Vermögensverwaltern/Hebel-Fonds in 9 Kontrakten (S&P 500, Nasdaq-100, Russell, US-Anleihen 2/10 J, Euro, Yen, VIX, Bitcoin), 3-Jahres-Perzentil, App „Markt & Makro“. 08.12.: Hebel-Fonds S&P/Nasdaq im obersten Zehntel (96./95.), Euro im untersten (1.). **Nur Information** – B11 (12.12.) nicht bestanden (`docs/desk/backtest_b11.md`). |
| **EZB-Zinsstrukturkurve** | [EZB Data Portal API](https://data.ecb.europa.eu/help/api/overview) (SDMX, frei) | 2 J/10 J AAA-Euroraum, Steigung, 20-Tage-Veränderung (10.12.: 2,98 % / 3,20 %). |
| Netzwerk | Umgebung | Hosts `publicreporting.cftc.gov`, `data-api.ecb.europa.eu` freigegeben (Nutzer-Bestätigung 12.12.). |

## Oberfläche – Vorschläge (nächste Aufbau-Schritte)
| # | Projekt | Nutzen | Lizenz | Empfehlung |
|---|---|---|---|---|
| 1 | [TradingView Lightweight Charts](https://www.tradingview.com/lightweight-charts/) (npm `lightweight-charts`, v5) | Echte Kerzencharts mit Zoom, Stop/Ziel als Linien, Volumen – ersetzt die eigenen SVG-Linien auf der Wertpapier-Seite | Apache-2.0, **Namensnennung TradingView Pflicht** | **Umgesetzt 12.12.** – Wertpapier-Seite „GP“: Kerzen, 50/200-Tage-Linie, Einstieg/Stop/Ziel offener Ideen; lädt v5.0.8 von cdn.jsdelivr.net erst bei Bedarf, Namensnennung unter dem Chart |
| 2 | [OpenBB](https://techcrunch.com/2024/10/07/fintech-openbb-aims-to-be-more-than-an-open-source-bloomberg-terminal/) Workspace-Ideen | Widgets frei anordnen, Befehlsleiste – Muster für unsere Startseite | laut Repo prüfen | Nur Ideen übernehmen |
| 3 | [Equibles](https://github.com/daniel3303/equibles), [OpenTerminalUI](https://github.com/Hitheshkaranth/OpenTerminalUI), [openterm](https://github.com/cartmanny/openterm), [Gloomberb](https://openalternative.co/gloomberb) | „Mini-Bloomberg“ auf freien Daten (SEC, Insider, 13F, Kongress, Short) – Vorbild für Ansichten (Peers-Vergleich, Leerverkauf-Historie) | Equibles AGPL-3.0 (kein Code übernehmen), übrige prüfen | Ansichten als Vorbild, kein Code |

## Freie Datenquellen ohne Anmeldung – weitere Kandidaten
| Quelle | Lücke | Stand |
|---|---|---|
| Cboe Tagesstatistik (Put/Call-Verhältnis) [cboe.com](https://www.cboe.com/markets/us/options/market-statistics/daily/) | Stimmung Optionen | nur Tagesseiten, kein CSV → Leser nötig; Host prüfen |
| US-Treasury Fiscal Data / Auktionen | Anleihe-Nachfrage | offen |
| Eurostat / Bundesbank SDMX | Europa-Makro (HVPI, ifo nicht frei) | offen |

## Quellen mit kostenlosem Schlüssel (Anmeldung durch den Nutzer nötig) – Entscheidung offen
| Quelle | Füllt welche Lücke | Kostenlos laut Quelle | Hinweis |
|---|---|---|---|
| [Finnhub](https://finnhub.io/pricing) | **Zahlentermine** (1 Monat, US) inkl. EPS-Schätzung im Kalender | ja, Basisplan | Konsens-Historie wohl kostenpflichtig – mit Testabruf prüfen |
| Financial Modeling Prep | Konsensschätzungen, Termine | Basisplan begrenzt | prüfen |
| Tiingo | zuverlässige Tageskurse (Ersatz bei Yahoo-Drosselung) | Basisplan | prüfen |
| EIA (Energie), BLS API v2 | Öl-/Gasbestände, BLS-Reihen mit mehr Abrufen | ja | nur bei Bedarf |
Ablauf, falls gewünscht: Nutzer legt das Konto selbst an (eigene E-Mail), der Schlüssel wird über das **sichere Schlüssel-Formular** der
Umgebung gespeichert (Proxy setzt ihn ein, er landet nie im Repo oder Chat). Passwörter oder E-Mail-Zugänge werden nie verwendet.
CLAUDE.md verlangt „keine Zugangsdaten“ → nur mit ausdrücklicher Nutzer-Freigabe je Quelle.

## Nachtrag 12.12.2026 nachmittags – Finnhub-Umfang und Krypto-Quellen
- **Finnhub (kostenloser Schlüssel, geprüft):** frei = Ergebniskalender, Ist/Konsens (4 Quartale), Empfehlungen, Firmennachrichten, Insider-Stimmung,
  Vergleichswerte, Bewertungskennzahlen (/stock/metric) → eingebaut (`tools/desk_finnhub.py`, App: Bewertung, Nachrichten, Ist gegen Konsens).
  Kostenpflichtig (HTTP 403): Kursziele, Hoch-/Herabstufungen.
- **Bitcoin-Bedingungen 2 und 3** (ETF-Zuflüsse, Liquidationen/Finanzierungssätze) sind seit Tagen „nicht belegt“:
  - [CoinGlass](https://coinglass.com/pricing): kein offizieller Gratis-Plan (ab 29 $/Monat) → **ausgeschlossen** (nichts, was Geld kostet).
  - [SoSoValue ETF-API](https://sosovalue.gitbook.io/soso-value-api-doc/api-document/get-etf-historical-inflow-chart): tägliche Netto-Zuflüsse der US-Bitcoin-ETFs,
    Schlüssel nötig; 2025 für die ersten Nutzer kostenlos, aktueller Preis unklar → nur, wenn der Nutzer beim Anlegen „kostenlos“ bestätigt.

## Oberfläche: Vorbilder (Nutzer-Referenzen 12.12.2026 abends + Websuche)
Nur **Muster** übernommen, kein Aussehen eines bestimmten Produkts nachgebaut.
- Nutzer-Bilder (Fluere Terminal, TikTok): „Ticker anklicken → ganze Firma“ (Chart, Bewertung, Vergleichswerte, Nachrichten auf
  einer Seite), Kursmonitor-Liste, bei der der Chart der gewählten Zeile folgt, Schnellmenü je Ticker.
  → umgesetzt: **Kursmonitor** `#kurse` (Liste links, Kerzenchart rechts, ↑/↓, Sektor-Filter, Sortierung, Tages-Farbton).
- Nutzer-Video (Bloomberg-artige Bildschirme): farbcodierte Markt-Matrix, Nachrichtenliste, Lieferketten-/Vergleichsnetz, Weltkarten.
  → offen: Vergleichs-Netz auf der Wertseite (Finnhub-Peers liegen vor); Weltkarte nur sinnvoll mit mehr Länderindizes.
- [OpenBB Workspace – verknüpfte Widgets](https://docs.openbb.co/workspace/analysts/widgets/overview): Widgets mit gleichem Ticker
  aktualisieren sich gemeinsam (AGPL – nur Muster, kein Code).
- [Gloomberb](https://alternativeto.net/software/gloomberb/about/) (MIT): Befehlszeile mit Kurzbefehlen, Kursmonitor, Rasterfenster.
- [alphai-tui](https://docs.rs/alphai-tui): Kurszeile blendet bei schmaler Breite Felder aus, Kürzel und Kurs bleiben zuletzt
  → so auch im Kursmonitor (Spalten fallen stufenweise weg).

## Vorbilder und offener Code (13.12.2026, Nutzer: „Andra Markets als Beispiel“, „GitHub ausführlich absuchen, Teile benutzen“)
Regel: Code nur mit passender Lizenz (MIT/Apache/BSD, mit Quellenangabe); AGPL/GPL/BSL nur als Ideengeber. Keine fremde Marke nachbauen.

| Quelle | Lizenz | Was es hat | Entscheidung |
|---|---|---|---|
| [Andra Markets – Live Markets](https://andramarkets.com/live-markets/) | – (Website) | Kurse, Gewinner/Verlierer, Heatmaps, Screener, Firmenzahlen, CFTC-Positionierung, Prognosemarkt-Quoten (Fed, S&P) | **Übernommen als Muster:** Marktbreite + Gewinner/Verlierer (Startseite). CFTC-Positionierung gab es schon. Seite selbst hier nicht abrufbar (Host nicht freigegeben) – Angaben laut Websuche. |
| [Andra Markets – World](https://andramarkets.com/world/) | – | 50 Märkte auf 8 gleichen Maßen (Aktien, Währung, Anleihen, Wachstum, Inflation, Arbeitslosigkeit) | **Idee, offen:** braucht Länderdaten (Weltbank-API, kostenlos) → Freigabe des Hosts nötig. |
| Prognosemärkte (Polymarket, öffentliche API) | – | Quoten zu Fed-Entscheid u. a. | **Idee, offen:** Host-Freigabe nötig; nur Stimmungsbild, kein Signal. |
| [OpenTerminal (ErTasselli)](https://github.com/ErTasselli/OpenTerminal) | MIT | Widgets, Screener, Sektor-Heatmap (D3), Optionskette, Kalender, Befehlspalette | Muster bestätigt (haben wir weitgehend); Heatmap haben wir eigen (Squarified). Kein Code nötig. |
| [openterm (ma67-ex)](https://github.com/ma67-ex/openterm) | MIT | Befehlszeile `AAPL`, `CHART TSLA`, `NEWS NVDA`, Backtest-Labor, EZB-Kurse | Befehls-Muster haben wir (DES/GP/FA/ERN/HDS/CN). |
| [OpenTerminalUI](https://github.com/Hitheshkaranth/OpenTerminalUI) | MIT | Python/FastAPI + React, Themes, Screener, Alerts | Idee: Themes → umgesetzt als Darstellung „Terminal“. |
| [alphai-tui](https://github.com/makeev/alphai-tui) | MIT | Kurszeile blendet Felder bei schmaler Breite aus | umgesetzt im Kursmonitor. |
| [RyanJHamby/stock-screener](https://github.com/RyanJHamby/stock-screener), [stoneidev/stock-screener](https://github.com/stoneidev/stock-screener) | lt. README offen | Minervini-Trend-Vorlage (8 Kriterien), RS gegen SPY | **Verfahren übernommen** (öffentlich beschrieben, eigener Code): `desk_quant.trend_vorlage` Long **und gespiegelt Short**, RS-Rang im Universum; nur Anzeige. |
| [VinhHa3723/Stock-Options-Screener](https://github.com/VinhHa3723/Stock-Options-Screener) | ungeprüft | Short-Kandidaten über RSI ≥ 70 + Bollinger | nicht übernommen: Überkauft-Short widerspricht unserem Trend-Short-Ansatz; ungeprüftes Verfahren. |
| [Neuberg](https://github.com/KoNananachan/Neuberg) | BSL 1.1 | 516 Panels | nein (Lizenz). |
| Finviz-artige Heatmaps ([boriskozak/stock-heatmap](https://github.com/boriskozak/stock-heatmap), [misterchlee7/market-heatmap](https://github.com/misterchlee7/market-heatmap)) | ungeprüft | Treemap | nicht nötig – eigene Treemap vorhanden. |

Hinweis: Die GitHub-Code-Suche über `gh api search` erreicht von hier nur die eigenen Repositories; die Suche lief über die Websuche.

## Oberfläche 13.12.2026 nachmittags (Nutzer: „alles in der App übernehmen, Interface muss besser werden, Referenzen im Web ansehen“)
Quellen (Websuche, überwiegend Agentur-/Anbieter-Leitfäden – nur Muster übernommen):
[AFP – Finanz-Dashboards](https://www.financialprofessionals.org/training-resources/resources/articles/Details/how-to-optimize-your-financial-dashboard-for-faster-more-confident-decision-making),
[pixel-show – datendichte Dashboards](https://pixel-show.com/blog/designing-data-dense-dashboards), [Domo 2026](https://www.domo.com/learn/article/dashboard-design-examples-best-practices),
[lollypop – Investment-Dashboard-UX](https://lollypop.design/blog/2026/may/investment-dashboard-ux-design-guide/?p=25057), [AdminLTE – 25 Beispiele](https://adminlte.io/blog/25-best-dashboard-design-examples-for-2026-real-products-principles/).
| Muster | Umsetzung |
|---|---|
| Wichtigstes zuerst, Dashboard beantwortet eine Frage | Startseite „Heute“: **Auf einen Blick** (6 kompakte Kacheln) → **Ideen** → Marktlage → Breite/Heatmap/Rotation … |
| Vertrauenssignale (Zeitstempel, Quelle) | bleibt: Stand je Kachel/Kasten, Quelle unter jeder Grafik |
| Handy: umordnen statt schrumpfen | Kacheln 6 → 3 → 2 Spalten; lange Tabellen auf 15 Zeilen + „alle zeigen“ |
| Leere Flächen vermeiden | Vergleichs-Netz nur mit ≥ 2 Vergleichswerten mit Kursdaten; „keine Dividende“ als eine Zeile |
| Alles Gesammelte zeigen | neu sichtbar: **Broker & Kostenannahmen** (Instrumente), **Analystenkonferenzen** (Research) – damit nutzt die App alle Teile von data.json |

## Nachtrag 13.12.2026 – Weltkarte und News-Auswirkung
- **world-atlas 2.0.2** (npm, ISC, Mike Bostock) – TopoJSON aus Natural Earth 1:110m (gemeinfrei); **d3-geo 3** (ISC) Projektion Natural Earth I.
  Nur beim Bau benutzt (`tools/geo/weltkarte_build.mjs`), die App lädt fertige SVG-Pfade (`app/desk/weltkarte.json`, ≈ 117 KB) – kein Code von außen zur Laufzeit.
- News-Auswirkung: eigene Stichwortregeln (Englisch) statt eines Sentiment-Modells; offen gelegt in `tools/desk_news.py` (`REGELN`, `NEG`, `POS`).
- **FRED Release Calendar** (fred.stlouisfed.org/releases/calendar?vs=…&ve=…): freie HTML-Tabelle aller US-Veröffentlichungen mit Uhrzeit (US-Central), kein Schlüssel nötig; robots.txt erlaubt, Crawl-delay 1.
- **Finnhub `/calendar/earnings`** im freien Kontingent nutzbar (Datum, bmo/amc, EPS-/Umsatzschätzung); `/calendar/economic` nur bezahlt (HTTP 403).
- **Lucide-Icons v0.460.0** (npm lucide-static, ISC): 32 Symbole als eingebettetes SVG-Sprite in `app/desk/index.html` – keine Laufzeit-Abhängigkeit, Farbe über `currentColor` (hell/dunkel).

## 13.12.2026 – Live-News: geprüfte Quellen
- App-Seite darf keine fremden Server abrufen (CSP der Artifact-Plattform) → live nur über Connectoren der Nutzerin/des Nutzers oder über häufige Server-Läufe.
- Alpha Vantage NEWS_SENTIMENT (Connector): Antwort „premium endpoint / rate limit“ am 13.12. → derzeit nicht nutzbar.
- Twelve Data (Connector, Basic-Plan, 800 Credits/Tag): get_company_news für AAPL lieferte fremde Pressemitteilungen (nicht zu Apple) → unbrauchbar; SAP an XETR erst ab Grow-Plan (kostet) → nicht nutzbar.
- Finnhub company-news (frei, Server): aktuell, US-Werte ok; Europa 403. GDELT (frei): Europa per Name, derzeit gedrosselt (429).
- Vorgeschlagen (Kosten vor Nutzung prüfen, nur kostenlose Stufe): Bigdata.com, Financial Datasets, MT Newswires.
- Neu `tools/desk_newslauf.py`: nur News holen + data.json bauen, 2:22 min im Test (100 Markt-, 531 Firmenmeldungen).
