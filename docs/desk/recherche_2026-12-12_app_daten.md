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
