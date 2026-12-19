# QUESTIONS – Nutzer-Entscheidungen und offene Fragen (neueste gehen vor)

## 19.12.2026 ≈ 21:30 – Regeln für den Nacht-Arbeitsblock (Auswahl-Dialog)
- **Teil 1:** Oberfläche komplett im Stil A4 umbauen (U1–U8). **Teil 2:** Kern/Datenqualität selbständig verbessern – bessere und mehr
  Daten, was sinnvoll ist (D1 Universum, D2 Akten, weitere Datenverbesserungen nach eigenem Urteil).
- **App aktualisieren:** nach jedem fertigen Abschnitt, nur wenn die Abnahme grün ist (Tests, desk_check, alle Ansichten fehlerfrei).
- **Vorrang bei knappem Kontingent:** Oberfläche erst fertig, dann Daten. **Keine Handy-Meldung**, Zusammenfassung im Chat.
- **Neue Quellen (freigegeben 19.12. abends, Umgebung „analyst-desk“):** api.gleif.org (LEI), api.openfigi.com (ISIN↔Ticker),
  efts.sec.gov (SEC-Volltextsuche) – alle erreichbar (HTTP 200). **query.wikidata.org: freigegeben, aber Wikimedia antwortet aus der
  Cloud mit 403** → nicht umgehen; Index-Listen stattdessen aus SEC-Bestandsmeldungen (N-PORT) der Index-ETFs.
- Modell für den Block: Fable 5.2, Effort high (Nutzer stellt selbst um).

## 19.12.2026 ≈ 21:15 – Elemente der Oberfläche (Auswahl-Dialog) und Umsetzungsliste
- **Kopfleiste:** große Suche (Aktie/Seite/Befehl, Taste /) + Ampel-Abzeichen + **Börsenstatus & Uhrzeit** (US/Xetra offen/zu, Kursstand).
  Keine Glocke; Hell/Dunkel-Umschalter bleibt in den Einstellungen.
- **Seitenleiste:** einklappbar auf Symbole; Gruppen Übersicht · Märkte · Analyse · Mehr.
- **Startseite:** Depot oben, dann **Beste Ideen (5–8), Nächste Zahlen, Heute wichtig, Watchlist-Kacheln, Sektor-Heatmap,
  Neue Akten & Analysen, Vorwärtstest kurz** (Markt-Kacheln NICHT auf Start – die stehen unter „Märkte“).
- **Aktie:** eine lange Seite mit Sprungleiste (Chart → Urteil → Geschäftszahlen → Bewertung → News/Termine → Akte);
  dazu Kennzahlen-Kopf, Werkzeug-Leiste, „Kursalarm setzen“, Vergleich mit Branche. Charts: **Kerzen + Volumen** Standard, Umschalter Linie.
- **Ideen & Radar:** Desk-Ideen mit Stand, Radar-Liste filterbar, „Warum gesperrt?“, Scalable-Prüfliste.
- **Märkte:** Weltkarte, Markt-Kacheln & Makro, große Sektor-Heatmap, Zahlenkalender (Karte je Firma).
- **Depot:** Positionen-Tabelle, Depot-Verlauf vs. Index, News je Position, Aufteilung (Sektor/Region/Währung).
- **Farben:** Grün/Rot + Pfeile ▲▼. **Ablauf:** direkt in der App umbauen (keine weiteren Entwürfe).

**Umsetzungsliste Arbeitsblock (Reihenfolge):** U1 Gestaltungssystem A4 (Tokens, Schrift, Hellmodus-Ableitung) · U2 Seitenleiste +
Kopfleiste · U3 Startseite · U4 Aktien-Seite · U5 Ideen & Radar + Vorwärtstest-Bilanz-Seite · U6 Märkte + Zahlenkalender (Zahlensaison) ·
U7 Depot-Seite + Kursalarme (Handy nur Depotwerte) · U8 „Mehr“-Bereich · D1 Universum: Nasdaq-100 + US-Wachstum/KI/IPOs ≥ 500 Mio. $ ·
D2 Akten-Entwürfe ausarbeiten · Abnahme (alle Ansichten, Tests, desk_check) · App aktualisieren.

## 19.12.2026 ≈ 21:00 – Stilwahl Oberfläche: **A4 „Warm-Graphit mit Symbolen“**
Leinwand mit Vorschlägen: https://claude.ai/artifact/NS9SdPQo3xgqrZfmktZsc7 (A–D, Varianten A2–A5). Gewählt **A4**: warmes Graphit (#121110 Grund,
#1C1B19 Flächen, #2C2A26 Linien), Gold-Akzent #E8B54A, Inter + JetBrains Mono (Zahlen), linke Seitenleiste mit Symbolen und Gruppen
(Übersicht · Märkte · Analyse · Mehr), Kopfleiste mit großer Suche und Ampel-Abzeichen, Karten mit feinen Rändern, 30-Tage-Verläufe.
Hellmodus bleibt als Umschalter (Ableitung wie A5). Empfehlung Modell für den Umbau: Fable 5.2, Effort high.

## 19.12.2026 ≈ 20:45 – Arbeitsblock „Inhalt der App“ (Auswahl-Dialog, 14 Fragen)
- **Universum erweitern:** Nasdaq-100 komplett + US-Wachstum/KI inkl. Börsengänge ab 500 Mio. $ (S&P 500 komplett und MDAX: nein).
- **Block-Aufgaben:** Zahlensaison Januar vorbereiten, Vorwärtstest-Bilanz, Akten-Entwürfe ausarbeiten, Oberfläche ausbauen.
- **Interface:** vor dem Umbau gemeinsam besprechen, Nutzer schickt Referenzbilder (Stil). Modellwechsel auf Fable für den Block erwogen.
1. Nutzung: **PC zuerst**, Handy zum Nachsehen.  2. Startseite: **Mein Depot oben**, dann beste Ideen, Ampel/Termine kompakt.
3. Hinter „Mehr“: **Terminal-Befehlszeile, Prognose-Labor & Statistik, Datenbestand & Abrufe, Krypto-Bereich**.
4. Navigation: **Seitenleiste wie Profi-Tool** (linke Leiste mit Bereichen und Unterpunkten).
5. Wert-Seite: **Chart → Urteil → Geschäftszahlen → Bewertung vs. Branche → News & Termine → Akte**.
6. Geschäftszahlen: **Grafik + Tabelle**.  7. Depot zusätzlich: **News je Position, Depot-Verlauf als Grafik** (Pflege bleibt beim Nutzer).
8. Kursalarme: **ja, Handy-Meldung nur bei Depotwerten**.
9. Zahlensaison je Firma: **Konsens, frühere Kursreaktionen, wichtigste Kennzahl & Thema, Kalender mit Karte je Firma**.
10. Vorwärtstest-Bilanz: **eigene Seite, oben 3 Kennzahlen** (Trefferquote, Ø Ergebnis, Vergleich Basisrate), darunter jede Idee.
11. Ideen: **beste 5–8, Rest aufklappbar**.  12. Fokus: **US-Tech vorne**, Europa als Filter.
13. Farbmodus: **nach Referenzbildern** (Umschalter bleibt).  14. Dichte: **mittel** (kompakt, klar gegliedert).

## 19.12.2026 abends – Arbeitsliste während Abwesenheit (2–3 h, Auswahl-Dialog)
- **Reihenfolge:** „Abwechselnd“ – Oberfläche und Daten im Wechsel (Module/Werkzeuge, ESEF, Verknüpfungen, SEC-Lücken in Akten, Volumen im
  Kerzenchart, Zahlentermine aus zwei Quellen, Startseite/leere Zustände, große Abnahme).
- **Extras falls Zeit:** Watchlist-Kacheln (30-Tage-Verlauf) und Sektor-Heatmap neu (Treemap nach Börsenwert).
- **HUBS:** „Drin lassen“ – bleibt im US-Tech-Universum trotz 7,9 Mrd. $ Börsenwert (10-Mrd.-Grenze = Richtwert).
- **Handy-Meldung:** „Nein“ – keine Push-Nachricht zum Ende der Liste; Zusammenfassung im Chat.
- **Regeln lockern (Börsenwert, Börsengänge):** „Ideen ab 500 Mio. $“ (Tagesumsatz ≥ 20 Mio. $ bleibt, Universum ohne Grenze) und
  „Ab 20 Tagen, volles Risiko“ für neue Börsengänge (Kennzeichnung „ohne Statistik“) → KONZEPT-Nachtrag 19.12.2026 (1), gilt ab 21.12.

## 19.12.2026 – Modell, Konsens-Daten, Zahlensaison, Charts (Auswahl-Dialog)
- **Modell/Effort:** „Opus auf high“ – normale Arbeit mit Claude Opus 5.5 auf Effort high (statt medium); Fable 5.2 nur testweise für einzelne
  Earnings-Analysen im Januar, danach Qualitätsvergleich. (Umstellung macht der Nutzer in der App; Unter-Agenten für Analysen auf high.)
- **Konsens-Schätzungen:** „Erst Twelve Data testen“ – vorhandenen Twelve-Data-Connector auf Schätzwerte prüfen; FMP-Schlüssel nur, wenn das nicht reicht.
- **Zahlensaison Januar:** „Depot + US-Tech“ zuerst (Depotwerte, dann die 76 US-Tech-Werte), Rest nach Zeit.
- **Charts:** „Ja, Kerzencharts“ – TradingView Lightweight Charts (Apache-2.0) eingebettet, Kerzen + Volumen + SMA50/200, Zoom.

## 19.12.2026 – Entscheidungen zum Anklicken (Nutzer: „schreibe alle Entscheidungen in eine Liste und frage sie mich zum Anklicken ab“)
1. **Depot:** „Ja, trage ich ein“ – der Nutzer pflegt sein Depot selbst in der App (Seite Depot); Läufe lesen nur Kürzel/Namen.
2. **Scalable-Prüfung EUROPA (UK/CH/Nordics, 72 Werte):** „Prüfliste in der App“ – Liste nach Wichtigkeit zum Abhaken; bestätigte Werte
   gehen nach `desk/scalable_handelbarkeit.csv`. Bis dahin bleiben diese Werte für Ideen gesperrt (KONZEPT 13.12. (4), unverändert).
3. **Handy-Meldungen:** zusätzlich zu neuen Ideen auch **Ampel-Wechsel** und **wichtige Depot-News**; weiterhin keine Markt-Zusammenfassungen.
4. **Kapital/Risiko:** „Stimmt so“ – 10.000 €, 0,75 % Risiko je Idee, max. 15 % je Position bleiben.
5. **Feiertage:** „Ja, aussetzen“ – Tagesläufe (Frühlauf, Tages-/Abendanalyse, News-Puls) setzen aus, wenn NYSE oder Xetra geschlossen hat
   (`python -m tools.desk_boersentage --lauf`); Aufbau, Wochenbericht und „App veröffentlichen“ laufen normal.
6. **Startseite:** Blöcke „Heute wichtig“ (Zahlen des Tages, Sperrfrist-Freigaben, Notenbank-Termine), „Mein Depot kompakt“, „Neue Akten“.
7. **Fluere:** „Streichen“ – wird nicht weiter verfolgt.

## 19.12.2026 – Datenqualität und Bausteine
- Nutzer: „Freigabe beantragen“ → Host `filings.xbrl.org` freigegeben (EU-Jahresberichte im ESEF-Format, robots erlaubt, 2 s Abstand).
- Nutzer: „Punkte 1 bis 6 starten“ → Commit-Schutz-Hook, Börsenkalender (`exchange_calendars`), SEC-Lücken (`edgartools`), feste Regeln
  (`pandera`), Kennzahlen (`quantstats`), ESEF-Leser. Offen, nur mit Freigabe: FMP-Schlüssel (Konsens-Schätzungen, Gratis-Tarif).

## 19.12.2026 – Fahrplan nach Upgrade (Nutzer: „lass uns jetzt richtig starten“, „alles zukünftige besprechen und planen“)
- **Priorität: Analyse-Tiefe** – Akten für alle Werte (These, Kennzahlen aus Primärquellen, Risiken, Bewertung), Earnings-Analyst je Zahlentag,
  Screener und Vergleich in der App. Fahrplan: `docs/desk/FAHRPLAN.md`.
- **Workflows (parallele Agenten): „Ja, bei großen Paketen“** – selbständig nutzen, wenn ein Paket groß ist (viele Akten, Zahlensaison);
  sonst normale Läufe. Unter-Agenten: kein Alpha Vantage, nur zugewiesene Dateien, nicht committen (Hauptsitzung führt zusammen).
- **Scalable-Handelbarkeit: „Annahme US/DE ok“** – große US-, deutsche und Euro-Werte sowie ETFs gelten als handelbar („angenommen“),
  einzeln bestätigt werden nur UK/Schweiz/Skandinavien (Markt `EUROPA`). Das entspricht der bestehenden Pflicht aus KONZEPT-Nachtrag
  13.12.2026 (4) – keine Regeländerung; nur die Anzeige sagt jetzt „angenommen“ statt „unbestätigt“ (`desk_instruments`). Krypto-ETPs bleiben
  „unbestätigt“. Die Orderübergabe verlangt weiterhin die Prüfung in der Scalable-App vor jeder Order.

## 17.12.2026 – Schwerpunkt App und US-Tech
- Nutzer: „besonders jetzt am Vorantreiben der App arbeiten und diese optimieren“ und **„Hauptaugenmerk ab jetzt nur auf App-Analyse von Aktien – nicht hier im Chat
  bzw. Code, sondern alles in der App intern; viel Augenmerk auf US-Tech-Firmen wie Palantir“** → Analysen/Ergebnisse gehören in die App (Seiten, Akten), der Chat
  bleibt kurz. Universum +20 US-Tech, App-Seite „US-Tech“.

## 14.12.2026 – Top 3 für den Tag
- Nutzer: „liste von den 3 besten ideen für heute am montag nach der markteröffnung long oder short egal“ und „nutze dafür natürlich unsere app“
  → Box „Top 3 für heute“ (feste Regel, KONZEPT-Nachtrag 14.12. (1)).

## 13.12.2026 – Klare Empfehlungen, Short-Ideen, Oberfläche
- Nutzer: „bei den aktien … klare empfehlungen für long oder short“ → Seite „Signale“ (LONG/SHORT/NEUTRAL je Aktie, feste Regel).
- Nutzer: **„nehme short ideen jetzt auch auf“** → Short-Ideen ab 14.12.2026 freigegeben (KONZEPT-Nachtrag 13.12. (5)); ersetzt die Probezeit aus (3).
- Nutzer: „klarere Benutzeroberfläche“ → Menü neu: „Für dich“, „Markt“, Rest unter „Mehr“.

## 13.12.2026 – Ideen aus mehr Ländern
- Frage: Welche Regionen zusätzlich zu USA, Deutschland, Eurozone? **Antwort Nutzer: „Europa außerhalb Euro“** (UK, Schweiz, Skandinavien).
- Nutzer: **„es muss auf scalable handelbar sein“** → Pflicht für alle Ideen ab 14.12.2026 (KONZEPT-Nachtrag 13.12. (4)).
- Offen: Handelbarkeit der neuen Werte bestätigen – Scalable-Connector fertig verbinden (nur lesend) oder in der Scalable-App prüfen.

## 13.12.2026 ≈ 17:45 – Short-Seite nur im Schattenbuch (Chat)
Frage aus Wochenbericht KW 50 (Läufer): erst einige Wochen nur Schattenbuch? Nutzer: **„ja nur im schatten buch“** → KONZEPT-Nachtrag 13.12.2026 (3):
keine Short-Idee in signals.csv; Short-Kandidaten nur als `X-`-Einträge (direction short, „Short-Probe“) in shadow.csv; Probezeit ≥ 4 Wochen und
≥ 20 abgeschlossene Fälle, dann Bericht; erste echte Short-Idee nur nach ausdrücklicher Freigabe.
Ebenfalls 13.12.: Frühlauf „Nächster Börsentag“ werktags 07:37 freigegeben („ja“).
Ebenfalls 13.12.: Handy-Meldung – Nutzer: „er soll mir nur die ideen aufs handy schicken, zum beispiel aktie xy long short“ → `tools/desk_push.py`
(nur neue Desk-Ideen aus signals.csv, eine Zeile je Idee, bereits gemeldete in data/desk/push_gemeldet.csv); geprüft in „App veröffentlichen“ (14:53/23:53)
und im Frühlauf (07:37). Keine Markt-Zusammenfassungen, keine Schatteneinträge aufs Handy.

## 13.12.2026 ≈ 14:00 – Arbeitsweise (Nutzer im Chat)
„bitte arbeite selbständig weiter und höre nicht immer auf“ → Arbeitsliste am Stück abarbeiten, nicht nach jedem Punkt anhalten;
nur bei echten Entscheidungen (Freigaben, Regeln, Geld/Konten) zurückfragen; am Ende einmal zusammenfassen.
Ebenfalls 13.12.: Nutzung des PCs per Remote Control besprochen – bringt für den Desk wenig (Läufe laufen in der Cloud), nicht eingerichtet.

## 13.12.2026 – Short-Ideen (Nutzer: „es sollen auch short ideen gescouted werden nicht nur long beides“)
✅ Umgesetzt als KONZEPT-Nachtrag 13.12.2026: Short-Ideen gescoutet und gewertet, gespiegelt, Kosten vorsichtig × 2 (Scalable kann Aktien
nicht direkt leerverkaufen). **Offen für den Nutzer:** Über welches Produkt würdest du Shorts umsetzen (z. B. Knock-out, Faktor-Zertifikat)?
Erst dann lassen sich die echten Kosten prüfen und der Faktor 2 ersetzen.
✅ **Entschieden 13.12.2026 (Chat, Nutzer am PC):** „ja dann machen wir knockouts bis 10x hebel“ → Open-End-Knock-out (Turbo Short), Hebel ≤ 10,
Knock-out-Schwelle ≥ 1,5 × Stop-Abstand über dem Einstieg; KONZEPT-Nachtrag 13.12.2026 (2). Kosten-Faktor 2 bleibt, bis ein konkretes Produkt mit Quelle geprüft ist.

## 12.12.2026 – MT5-SwingBot pausieren (Chat ≈ 14:15)
Nutzer: „Arbeit am MT5-Trading-Bot als geplante Aufgabe pausieren.“ Geprüft: Alle Bot-Aufgaben sind bereits deaktiviert
(„SwingBot Wartung (Cloud, Mittag)“ seit 05.12.); aktiv sind nur die vier Desk-Läufe und „App veröffentlichen“; keine Sitzung arbeitet am Bot.
Der Expert Advisor selbst läuft im MetaTrader auf dem Rechner des Nutzers (Pepperstone-Demokonto) – das kann nur der Nutzer dort stoppen
(Algo-Trading-Knopf aus bzw. EA vom Chart entfernen). CLAUDE.md entsprechend angepasst.

## 12.12.2026 – Freigabe kostenloser API-Schlüssel (Chat ≈ 13:40)
Nutzer: „der der am meisten bringt, gerne auch mehrere, hauptsache kostenlos“. Formulare geöffnet für **Finnhub** (finnhub.io, Header
X-Finnhub-Token) und **Tiingo** (api.tiingo.com, „Authorization: Token“). Schlüssel liegen nur in der Umgebung (Proxy), nie im Repo.
Erster Testabruf 13:45: beide „ungültiger Schlüssel“ (Platzhalter „.“). ✅ Danach echte Schlüssel über das Formular eingetragen:
Finnhub läuft (Tageslauf „Zahlentermine Finnhub“), Tiingo läuft als Kurs-Ersatz (`fetch_prices`). Hinweis an den Nutzer: Der Finnhub-Schlüssel
stand einmal im Chat – bei Bedarf im Finnhub-Dashboard neu erzeugen und erneut über das Formular eintragen.

## 12.12.2026 – Nutzer-Entscheidungen (Chat ≈ 12:15)
- Verbesserungsliste 12.12. (8 Punkte, Reihenfolge 1 → 5 → 2 → 3 → 6 → 4 → 7 → 8): **„passt alles“** → wird abgearbeitet (FIRMA §5).
- **B9-Vorwärtsmessung im Schattenbuch: ja.** **FOMC-/CPI-Folgetag-Messung (Wochenbericht 06.12.): ja.** Beides nur Messung.
- **Krypto: freigegeben** („krypto kannst du schon starten, spread passt“) → KONZEPT-Nachtrag 12.12.; Kosten bleiben 2 % je Runde.

## 12.12.2026 – Vorschlag: B9 als Vorwärtsmessung im Schattenbuch (✅ Nutzer 12.12.: ja)
Test B9 (Kauf am Tag nach einer starken positiven Reaktion auf Quartalszahlen, ≥ 2 ATR) ist **knapp nicht bestanden**: OOS Ø +2,20 % netto je Trade gegen
Zufall +1,00 % (Hürde 95 %: +2,25 %), Bericht `docs/desk/backtest_b9.md`. Historische Daten mit heutigen Großwerten sind geschönt – klären kann das nur die
Zukunft. **Vorschlag:** Solche Fälle im Universum ab jetzt automatisch als Schatteneintrag „B9“ protokollieren (nur Messung, wie B6; keine Desk-Idee,
Annahme-Regel unverändert) und nach 40 Fällen urteilen. ❓ Einverstanden? (Ohne Antwort bleibt es bei der reinen Dokumentation.)

## 07.12.2026 – Nutzer-Entscheidung: Europa-Meldungen „was am besten ist, es muss kostenlos sein“
Geprüft: EQS News (ehem. DGAP) – Nutzungsbedingungen aus der Cloud nicht lesbar (Host gesperrt), daher unklar, ob automatischer
Abruf erlaubt ist; Unternehmensregister – kostenlos, aber keine dokumentierte Schnittstelle (Automatisierung hieße Sperren
umgehen); Börse Frankfurt/BaFin-Datenbank – in der Umgebung gesperrt. **Entscheidung des Desks:** keine Host-Freigabe für EQS,
solange die Bedingungen nicht belegt sind. Stattdessen (kostenlos, klar erlaubt): SEC-6-K-Meldungen der DAX-Werte mit US-Notierung
(SAP, Fresenius Medical Care, Qiagen), GDELT-Schlagzeilen (läuft) und die IR-Finanzkalender (Aufbau). Ehrliche Grenze: für die
übrigen DAX-Werte gibt es damit keine automatische Ad-hoc-Erfassung. Falls du die EQS-Bedingungen selbst im Browser liest und sie
automatische private Nutzung erlauben, kann die Freigabe von ir-api.eqs.com nachgeholt werden.

## 07.12.2026 – Nutzer-Entscheidung: kein DeepSeek
Frage: DeepSeek-Schnittstelle einbinden? Kostenpflichtig, bräuchte einen API-Schlüssel. **Antwort Nutzer: „lass deepseek weg“.** Es wird
kein zweites Sprachmodell angebunden. Der Grundsatz „nichts was Geld kostet“ bleibt unverändert.

## 07.12.2026 – Nutzer-Auftrag Trading-Desk (Scalable), umgesetzt mit Grenzen
- Auftrag: Ideen aus dem Bot nutzen und das Projekt zum Trading-Desk ausbauen. Umfang: Marktbeobachtung, Instrumente,
  Research mit Quellen und Zeitstempeln, Ideen mit Risiken, Strategietests, Ordervorschau bei Scalable. Wörtlich: „Die App darf keine
  echten Orders eigenständig auslösen. Eine Live-Order muss vor der Übermittlung von mir ausdrücklich geprüft und bestätigt
  werden.“ und „Speichere oder protokolliere keine Zugangsdaten im Klartext.“
- Umgesetzt (FIRMA §5, `docs/desk/BROKER.md`): Ordervorschau und Übergabetext je Idee, dazu der *Vorschau*-Befehl der offiziellen
  Scalable-CLI. Keine Ausführung, kein Login, keine Zugangsdaten. KONZEPT/CLAUDE.md („nie handeln“) und die Annahme-Regel
  sind unverändert; die Ideen bleiben ein Vorwärtstest.
- ❓ **Bitte prüfen (keine Eile):** (1) Gebühren in `desk/broker.json` mit dem aktuellen Preis-Leistungs-Verzeichnis abgleichen und
  `"bestaetigt": true` setzen (der Desk kann scalable.capital nicht erreichen). (2) Für Werte, die dich interessieren, ISIN und
  Handelbarkeit in `desk/scalable_handelbarkeit.csv` eintragen (Scalable-App oder eigenes `sc broker search`). (3) Soll der Desk
  später deinen Depotbestand lesen? Nur als manueller JSON-Export von deinem Rechner (`sc login --local-read-only`) – bitte
  ausdrücklich zustimmen, sonst bleibt es aus.

## 05.12.2026 – Nutzer-Entscheidungen
- 09:31: Analyst-Desk (Nachrichten-/Marktanalyse → Signale, Ausführung durch den Nutzer bei Scalable) und SwingBot parallel;
  „keine halbherzige Research, sondern wirklich wie ein Team aus Analysten (Markt, Paper, Quartalszahlen)“.
- 09:33: Hauptfokus auf den Analyst-Desk; SwingBot läuft mit den besten Strategien weiter (unverändert K40, K36+HMM, K21).
- Erledigt 05.12.: Bot-Sitzungen 12:00/21:41 pausiert; eigene Desk-Abendanalyse Mo–Fr 22:41 angelegt; Wochenbericht auf Desk
  umgestellt (Nutzer 11:42 „Wochenbericht umstellen“).

## Analyst-Desk: Krypto-ETP-Kosten bei Scalable (Info/Bitte, 05.12.2026 – ✅ erledigt 12.12.: Nutzer „spread passt“, freigegeben)
Krypto-ETPs sind im Desk-Universum, aber für Ideen **gesperrt**, bis die Handelskosten belegt sind (KONZEPT-Nachtrag 05.12. 10:57;
bis dahin rechnet die Auswertung konservativ mit 2 % je Runde). Die Scalable-Webseite nennt nur Produkte und TER, keine Spreads/Aufschläge.
Falls du magst: in der Scalable-App bei einem Krypto-ETP (z. B. CoinShares Physical Bitcoin, ISIN GB00BLD4ZL17) Ordergebühr und
angezeigten Spread notieren und hier eintragen. Ohne Antwort bleibt Krypto einfach gesperrt – XETRA-/EU-Aktien sind freigegeben.
- 11:38: Alle interessanten Funde automatisch auf die Watchlist und per Push melden (umgesetzt: desk/watchlist.md, Push-Abschnitt „Neu auf der Watchlist“).
- 11:41: „Arbeite ab jetzt selbständig in den Sitzungen weiter daran, um es zu verbessern und die Empfehlungen zu testen, ob sie
  funktionieren.“ → Sitzungen arbeiten eigenständig (Aufbau täglich, Tages-/Abendanalyse werktags); Tests der Empfehlungen
  über tools/desk_eval.py (SPY, Placebo, Schattenbuch, Brier, Depot 10.000 €) nach der festen Annahme-Regel.

## Analyst-Desk: Was die Forschung zu Earnings-Ideen sagt (Info, 06.12.2026, keine Entscheidung nötig)
Die neue Research-Bibliothek (`desk/research/README.md`) zeigt: Der klassische „Drift nach Quartalszahlen“ (PEAD) ist bei großen
US-Aktien seit etwa 2006 kaum noch nachweisbar (Martineau 2022), Analysten-Revisionen ebenso (Altınkılıç et al. 2016); am besten belegt
sind gehäufte Insider-Käufe. Der Desk nutzt Zahlen daher ab jetzt nur noch als Richtungsfilter zusammen mit einem zweiten Muster
(Insider-Käufe oder Branchenstärke) – das steht so auf der Watchlist. Die feste Annahme-Regel bleibt unverändert; falls sich das
bewährt, folgt ein datierter KONZEPT-Nachtrag. Wenn du lieber weiter reine Zahlen-Ideen sehen willst: hier kurz eintragen.

## Analyst-Desk: Wochenbericht 06.12.2026 – Vorschlag FOMC-/CPI-Filter (✅ Nutzer 12.12.: ja)
Bericht: `docs/desk/wochenberichte/2026-12-06.md`. Vorschlag: Ideen mit Einstieg an einem FOMC- oder CPI-Tag zusätzlich mit
„Einstieg am Folgetag“ im Schattenbuch führen (nur Messung, keine Regeländerung); nach 40 Fällen entscheiden. Grundlage: Knox &
Vissing-Jorgensen (FEDS 2026-023), `desk/research/2026-12-06.md`. ❓ Einverstanden? (Antwort hier eintragen.)

## 06.12.2026
- 17:38/17:46: App weiter ausbauen (Datenbank, Trades, alles drum und dran), selbständig ohne Rückfragen.
- 17:48/17:49: Eigenes Projekt/Repo für den Desk; Umzug automatisch.
- 17:29: Privates ETF-Fundament 7.000 € im Vanguard FTSE All-World (IE00BK5BQT80); Trading-Budget 10.000 €.
