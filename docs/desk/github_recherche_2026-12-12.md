# GitHub-Recherche: nützliche Open-Source-Projekte für den Desk (12.12.2026)

Nutzerauftrag 12.12.2026: „Durchsuche auch mal genau GitHub nach Repos, welche nützlich sind für uns.“
Methode: Websuche (README-, PyPI- und Doku-Seiten). **Nichts installiert, kein Code ausgeführt.** Lizenzen und Pflegezustand stehen so, wie
die Quellen sie angeben; vor einer Übernahme im Aufbau prüfen: LICENSE-Datei, letzter Commit/Release, Tests im Desk.
Grenzen des Desks gelten weiter: nur kostenlos, keine Konten/Zugangsdaten, keine gesperrten Hosts, Annahme-Regel unverändert.

## Bewertung (nach Nutzen für den Desk)

| # | Projekt | Wofür beim Desk | Lizenz (laut Quelle) | Empfehlung |
|---|---|---|---|---|
| 1 | **[dgunning/edgartools](https://github.com/dgunning/edgartools)** ([Doku](https://edgartools.readthedocs.io/), [PyPI](https://pypi.org/project/edgartools/)) | SEC EDGAR in einem Paket: Form 3/4/5 (Insider), 13F-HR, XBRL-Abschlüsse, 8-K. Könnte unsere eigenen Leser (`desk_sources` Form 4, `desk_8k`, `desk_13f`) **gegenprüfen** oder teils ersetzen. | MIT | **Prüfen und als Gegenprobe einbauen** – nicht blind ersetzen (eigene Leser sind getestet; der Autor warnt selbst, dass SEC-Formatänderungen das Parsen brechen können). Braucht nur eine SEC-Kennung (Name/E-Mail im User-Agent) – wie unser Abruf heute; **keine** persönliche E-Mail verwenden, Desk-Kennung wie bisher. |
| 2 | **[rsheftel/pandas_market_calendars](https://github.com/rsheftel/pandas_market_calendars)** ([PyPI](https://pypi.org/project/pandas-market-calendars)) | Echte Börsenkalender (NYSE, Xetra, Euronext …) mit Feiertagen, verkürzten Tagen. Behebt unsere Näherung `BDay` (Einstiegstag t+6 bei B6, Haltedauer, Kurslücken-Prüfung der Datenqualität). | MIT (laut PyPI) | **Übernehmen** (klein, reines Rechenwerkzeug, keine Netzabhängigkeit). |
| 3 | **[stefan-jansen/alphalens-reloaded](https://github.com/stefan-jansen/alphalens-reloaded)** ([PyPI](https://pypi.org/project/alphalens-reloaded)) | Faktor-Auswertung (IC nach Spearman, Quantil-Renditen, Umschlag) – genau das, was unser „Merkmals-Labor“ (Schnappschüsse, ab Jan. 2027) braucht. Gepflegter Fork des Quantopian-Originals. | Apache-2.0 (Original) | **Prüfen** – erst sinnvoll, wenn ≥ 20 Schnappschuss-Tage vorliegen; bis dahin eigene einfache IC-Rechnung behalten. |
| 4 | **[ranaroussi/quantstats](https://github.com/ranaroussi/quantstats)** bzw. Fork **[Lumiwealth/quantstats_lumi](https://github.com/Lumiwealth/quantstats_lumi)** | Kennzahlen/Tear-Sheets für Papierdepot und Ideen (Sharpe, Sortino, MaxDD, Monatsrenditen) als Gegenprobe zu `desk_stats`/`desk_monat`. | Apache-2.0 | **Optional** – laut Fork ist das Original kaum noch gepflegt; nur als Gegenprobe, die Annahme-Regel rechnet weiter `desk_eval`. |
| 5 | **[iangow – far_book, Kapitel PEAD](https://iangow.github.io/far_book/pead.html)** und [Ball-&-Brown-Replikation](https://iangow.github.io/notes/published/bb68.html) | Saubere, offene Methodik für die eigene PEAD-Messung (unser Earnings-Reaktionsmodul + SUE). Vorlage für B-Tests mit Vorab-Registrierung. | offen (Lehrbuch/Notizen) | **Für die Research-Bibliothek lesen** (`desk/research/pead.md` ergänzen); Daten (WRDS) haben wir nicht – nur Methode übernehmen. |
| 6 | **[vgreg/earnings_news_jar](https://github.com/vgreg/earnings_news_jar)** | Code zu Grégoire/Martineau (JAR): Ankündigungszeitpunkte und Überraschungen. | laut Repo prüfen | **Nur lesen** – nutzt IBES (kostenpflichtig) → für uns nur Methodik. |
| 7 | **[OpenBB-finance/OpenBB](https://github.com/OpenBB-finance/OpenBB)** | Plattform mit vielen Datenanbietern (FRED, SEC, Yahoo …). | laut Repo prüfen (AGPL-Vergangenheit) | **Nicht übernehmen** – deckt sich mit unseren freien Quellen, zieht viele Abhängigkeiten und API-Schlüssel nach sich; Quelle sagt selbst „Daten nicht notwendigerweise korrekt“. Nur als Ideenquelle für die Terminal-Richtung. |
| 8 | **[polakowo/vectorbt](https://github.com/polakowo/vectorbt)** | Schnelles Backtesting. | Apache-2.0 **mit Commons Clause** (nicht frei im Sinne von OSI) | **Nicht nötig** – unser Backtest-Labor mit PREREG/Placebo reicht; Lizenz einschränkend. |
| 9 | **[ProsusAI/finBERT](https://github.com/ProsusAI/finBERT)** ([Modell](https://huggingface.co/ProsusAI/finbert)) | Lokale Stimmungsanalyse von Pressemitteilungen/Transkripten ohne bezahlte API. | Code Apache-2.0, **Modellgewichte CC BY-NC-SA 4.0** (nicht kommerziell) | **Später prüfen** – privat/nicht kommerziell vermutlich zulässig, aber großes Modell (Rechenzeit in der Cloud) und Hugging-Face-Host müsste erreichbar sein; erst mit PREREG testen, bevor es irgendeine Rolle spielt. |
| 10 | **[pandas-datareader – Fama/French](https://pandas-datareader.readthedocs.io/en/latest/readers/famafrench.html)** | Faktorrenditen (Markt, Größe, Value, Momentum) → Zerlegung unserer Ideen-Renditen über Beta hinaus (Ist es nur Momentum?). | BSD (pandas-datareader) | **Prüfen** – Host der Ken-French-Bibliothek (Dartmouth) ist in der Umgebung vermutlich nicht freigegeben; dann Nutzer fragen. |
| 11 | **[wilsonfreitas/awesome-quant](https://github.com/wilsonfreitas/awesome-quant)** | Kuratierte Liste aller Quant-Bibliotheken. | – | **Nachschlagewerk** für spätere Suchen. |

## Vorschlag für die Umsetzung (Aufbau, je ein Schritt mit Test)
1. `pandas_market_calendars` einführen: Handelstage für US/Xetra/Euronext statt `BDay` (Einstieg, Haltedauer, B6, Datenqualität) – vorher datierter
   KONZEPT-Nachtrag, da sich Einstiegstage an Feiertagen ändern können (nur vorwärts).
2. `edgartools` als **Gegenprobe**: tägliche Stichprobe Form 4 und 8-K gegen unsere Leser; Abweichungen in `docs/desk/datenqualitaet.md`.
3. Research: PEAD-Methodik nach Gow in `desk/research/pead.md`; dann eigene PEAD-Messung als PREREG-Test (B-Nummer).
4. Später (ab Jan. 2027): `alphalens-reloaded` für das Merkmals-Labor; Fama/French nur nach Klärung des Hosts.

Keine dieser Bibliotheken ändert Regeln oder die Annahme-Regel; sie liefern Werkzeuge und Gegenproben.
