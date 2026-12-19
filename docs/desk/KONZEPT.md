# Analyst-Desk – Konzept und Vorab-Festlegung (05.12.2026)

Nutzer 05.12.2026 09:31: „Ja so machen wirs – diese beiden Projekte sollen parallel aufgebaut werden, aber keine halbherzige
Research, sondern wirklich wie ein Team aus Analysten, die den Markt analysieren, Paper lesen, Quartalszahlen usw.“
Projekt 1 = SwingBot/K40 in der MT5-Demo (unverändert). Projekt 2 = **Analyst-Desk** (dieses Dokument).

## Ziel und Prüfprinzip
Ein Analysten-Team (Claude in einer täglichen Cloud-Sitzung) bewertet Nachrichten, Quartalszahlen, Makrolage, Insider-/
Politiker-Käufe und Marktstruktur und veröffentlicht daraus **0–3 Swing-Ideen pro Handelstag** für echte US-Aktien/ETFs
(ausführbar bei Scalable Capital über gettex, **ohne Hebel, nur Long**).
- **Ein Rückwärts-Backtest ist unmöglich** (das Modell kennt den Ausgang vergangener Nachrichten). Deshalb **reiner Vorwärtstest**:
  Jede Idee steht mit Zeitstempel im Git-Verlauf, bevor der Einstiegskurs feststeht. Nachträgliches Ändern ist verboten;
  Korrekturen nur als neue Zeile mit Verweis.
- Echtgeld erst nach bestandener Auswertung (unten) und ausdrücklicher Nutzer-Entscheidung.

## Das Team (Ablauf jeder Sitzung, Ergebnis in `desk/journal/JJJJ-MM-TT.md`)
1. **Makro-/Marktlage** – Termine des Tages, Zinsen/Renditen, USD, VIX, Trend und Breite der US-Indizes, Regime
   (Risk-on/-off). Ergebnis: Markt-Ampel (grün/gelb/rot). Bei Rot nur Ideen mit sehr starkem Einzelkatalysator.
2. **Nachrichten** – Unternehmens- und Branchenmeldungen der letzten 24 h (Websuche, Alpha Vantage NEWS_SENTIMENT),
   Analysten-Änderungen, Übernahmen, Regulierung; Aussagen einflussreicher Personen (Politiker, Notenbank).
3. **Quartalszahlen** – Meldungen der letzten 1–2 Tage (EARNINGS_CALENDAR, Pressemitteilung, Präsentation, Transkript):
   Umsatz/EPS gegen Erwartung, Margen, Ausblick (Guidance), Cashflow. Kurzfassung nach dem FP&A-Raster des Nutzers
   (Kennzahlen, Abweichungen, Cashflow/Working Capital, Szenario, drei unbequeme Fragen).
4. **Kapitalflüsse** – Insider-Käufe (INSIDER_TRANSACTIONS), Kongress-Trades (CONGRESS_TRADES), auffällige Optionsdaten,
   13F, ETF-Zuflüsse – soweit kostenlos verfügbar.
5. **Technik/Marktstruktur** – Trend (50/200 Tage), Abstand zu Hoch/Tief, Gap-Verhalten nach der Meldung, Liquidität
   (nur Aktien mit Marktkapitalisierung ≥ 500 Mio. USD – bis 20.12.2026: 2 Mrd., Nachtrag 19.12.2026 (1) – und Tagesumsatz ≥ 20 Mio. USD), ATR für Stop.
6. **Risiko-Manager** – Freigabe nur, wenn: ≥ 2 unabhängige Säulen (z. B. Zahlen + Ausblick + Kursreaktion), klarer
   Katalysator, Invalidierung benannt, keine Quartalszahlen innerhalb der Haltedauer, ≤ 10 offene Ideen, ≤ 3 je Sektor,
   keine zwei Ideen auf denselben Haupttreiber.
7. **Forschung (montags zusätzlich)** – 2–3 aktuelle Paper/Studien (SSRN, arXiv, NBER, Fachpresse) zu Nachrichten-,
   Earnings- und Flow-Effekten lesen, Kernaussage und Belastbarkeit in `desk/research/` festhalten; ableiten, ob der
   Desk-Prozess angepasst wird (Änderungen nur mit Datum, gelten nur für spätere Ideen).
Keine Idee ist auch ein Ergebnis („heute nichts mit Vorteil“) – kein Zwang zu Signalen.

## Signalformat (`desk/signals.csv`, nur anhängen)
`id, published_utc, ticker, name, direction, stop_pct, target_pct, max_days, conviction, category, thesis, sources`
- direction = long (Short-Ideen nur im Journal, nicht gewertet).
- **Einstieg:** US-Eröffnungskurs des Veröffentlichungstags, wenn vor 09:25 New York (15:25 Berlin) committet, sonst nächster
  Handelstag. **Ausstieg:** Stop (stop_pct unter Einstieg), Ziel (target_pct über Einstieg) oder Schlusskurs nach max_days
  Handelstagen (5–30). Bewertung auf Tageskerzen; Stop und Ziel am selben Tag → Stop; Kurslücke über die Marke → Eröffnungskurs.
- conviction 1–3 (wird separat ausgewertet), category ∈ earnings, news, macro, flow, other.

## Kosten (Scalable FREE-Tarif, konservativ)
0,99 € je Order (2× auf 1.000 € Positionsgröße = 0,20 %) + 0,10 % Spread je Seite (gettex) → **0,40 % je Runde**.
Wechselkurs EUR/USD wird nicht modelliert (wirkt auf alle Ideen und den Vergleichsmaßstab gleich).

## Auswertung (`python -m tools.desk_eval`)
- Je Idee: Netto-Rendite, Rendite des S&P 500 (SPY) im selben Zeitraum, Überrendite.
- **Placebo:** dieselbe Aktie mit denselben Regeln an 20 zufälligen Einstiegstagen der vorangegangenen 250 Handelstage
  (misst, ob der Zeitpunkt/die Analyse etwas bringt oder nur die Aktienauswahl).
- Kennzahlen: Anzahl, Trefferquote, PF, Ø Netto-Rendite, Ø Überrendite gegen SPY (mit t-Wert), Placebo-Rang, je Kategorie und
  Überzeugung.

## Annahme-Regel (fest, vor der ersten Idee)
Frühestens nach **8 Wochen und ≥ 40 abgeschlossenen Ideen**:
- **Bestanden** (→ Vorschlag Echtgeld mit kleiner Positionsgröße, Nutzer entscheidet): Ø Überrendite gegen SPY > 0,5 % je
  Idee **und** PF netto ≥ 1,3 **und** Placebo-Rang ≥ 90 %.
- **Abbruch/Umbau:** Ø Überrendite ≤ 0 nach 40 Ideen.
- Dazwischen: weiter beobachten bis 80 Ideen, dann endgültig nach denselben Schwellen.
- Hebel (Knock-outs) wird frühestens nach bestandener Auswertung **und** 3 Monaten Echtgeld ohne Hebel besprochen.

## Datenquellen (alle kostenlos)
Websuche/Webseiten (Pressemitteilungen, SEC-EDGAR, Investor-Relations, Fachpresse, Paper), Alpha Vantage (Gratis-Kontingent,
sparsam: ≤ 20 Abfragen je Sitzung), vorhandene Repo-Daten. Kursdaten für die Auswertung: Alpha Vantage TIME_SERIES_DAILY
→ `data/desk/prices/<TICKER>.csv` (date,open,high,low,close). Zusatzquellen seit 07.12.2026: s. Nachtrag 07.12.2026 –
Zusatzquellen (nur Information).

## Abgrenzung zum SwingBot
Unabhängig: andere Instrumente, anderer Broker, keine gemeinsamen Signale. Der SwingBot bleibt unverändert in der Demo.

## Nachtrag 05.12.2026 10:30 (gilt für alle Ideen ab diesem Zeitpunkt, nicht rückwirkend)
Nutzer 10:25: „Wenn du selbst noch Verbesserungsideen hast, einfach selbst implementieren.“ Drei Qualitätsbausteine:
1. **Red Team:** Vor jeder Freigabe schreibt ein Analyst im Journal den stärksten Gegenfall (3–5 Sätze: warum die Idee scheitert,
   was der Markt schon eingepreist hat). Die Freigabe muss darauf antworten.
2. **Kalibrierte Prognose:** Zu jeder Idee im selben Commit eine Zeile in `desk/forecasts.csv` (`id,p_target`) = geschätzte
   Wahrscheinlichkeit, dass das Ziel vor Stop/Zeitablauf erreicht wird (0,05–0,95). Auswertung mit Brier-Score gegen die
   naive Prognose. Zeigt, ob die Analysten ihre eigene Treffsicherheit richtig einschätzen; Überzeugung 1–3 bleibt.
3. **Schattenbuch:** Die 1–3 besten **verworfenen** Kandidaten des Tages kommen mit denselben Feldern in `desk/shadow.csv`
   (nur anhängen; ID-Präfix `X-`). Gleiche Auswertung. Liegen die Ideen nach 40 Fällen nicht über dem Schattenbuch, hat die
   Auswahl/Risiko-Freigabe keinen Wert – dann wird der Freigabeprozess überarbeitet.
`tools/desk_check.py` erzwingt 2. (fehlende Prognose = Verstoß) und das Nur-Anhängen für alle drei Dateien.

## Nachtrag 05.12.2026 10:40 – Budget und Positionsgröße (gilt vorwärts)
Nutzer 10:33: „Mein Budget wird 10k sein.“ → Depot 10.000 € (erst nach bestandener Auswertung und Nutzer-Entscheidung).
- **Positionsgröße je Idee = 0,75 % des Depots (75 €) ÷ Stop-Abstand**, höchstens 15 % des Depots (1.500 €).
  Beispiele: Stop 6 % → 1.250 €, Stop 9 % → 833 €. Risiko bis zum Stop ≈ 75 € je Idee (Kurslücken können mehr kosten).
- Höchstens 10 offene Ideen → Gesamtrisiko ≤ 7,5 % des Depots; Investitionsgrad meist 60–100 %, **kein Hebel, keine Kredite**.
- Ab 15 % Drawdown des Depots: Positionsgrößen halbieren; ab 25 %: Pause und Prüfung mit dem Nutzer.
- Kosten FREE-Tarif: 0,99 € je Order ≈ 0,08–0,24 % je Runde je nach Positionsgröße + Spread. Die Auswertung rechnet weiter
  konservativ mit 0,40 % je Runde; `tools.desk_eval` zeigt zusätzlich eine Depot-Simulation mit echter Gebühr.
- Zur Information (Entscheidung des Nutzers, kostet Geld): PRIME+ (4,99 €/Monat) lohnt sich erst ab ≈ 6 Orders pro Monat
  über 250 € – nur relevant, wenn Echtgeld startet.
- Steuern (Abgeltungsteuer) werden nicht modelliert.

## Nachtrag 05.12.2026 10:55 – Markt-Freigabe im Universum (gilt vorwärts)
- `desk/universe.csv` hat die Spalten `markt` (US / US-ETF / XETRA / EU / ETF / KRYPTO-ETP) und `status` (aktiv / pruefen /
  benchmark). Ideen nur für `status=aktiv` **und** einen Markt, für den Einstieg, Kosten und Vergleichsmaßstab hier festgelegt sind –
  derzeit nur **US**. Weitere Märkte erst nach eigenem, vorab geschriebenem Nachtrag (FIRMA-Aufbauplan).
- SPY/QQQ/IWM sind nur Vergleichsmaßstab: US-domizilierte ETFs sind für EU-Privatkunden mangels PRIIPs-Basisinformationsblatt in
  der Regel nicht kaufbar; eine Idee darauf wäre nicht ausführbar. Bestehende Ideen sind nicht betroffen (keine ETF-Idee bisher).

## Nachtrag 05.12.2026 10:57 – Auswertung für Nicht-US-Märkte (gilt nur für Ideen ab diesem Commit)
Vorab festgelegt, bevor es eine einzige Nicht-US-Idee gibt (umgesetzt in `tools/desk_eval.py`, `MARKETS`):
| markt | Einstieg | Vergleichsmaßstab | Kosten je Runde | für Ideen freigegeben |
|---|---|---|---|---|
| US | US-Eröffnung, wenn vor 09:25 New York committet, sonst nächster Handelstag (unverändert) | SPY | 0,40 % | ja |
| XETRA | Xetra-Eröffnung (09:00 Berlin), wenn vor **08:55 Berlin** committet, sonst nächster Handelstag | iShares Core DAX (`EXS1.DE`) | 0,40 % | ja |
| EU | Eröffnung der Heimatbörse (09:00 MEZ), wenn vor **08:55 Berlin** committet, sonst nächster Handelstag | iShares Core EURO STOXX 50 (`EXW1.DE`) | 0,40 % | ja |
| KRYPTO-ETP | wie XETRA | keiner (nur Placebo und Netto) – eigene Auswertungsspalte `markt` | **2,0 %** (konservativ; Spread/Gebühr bei Scalable noch nicht belegt) | **ja seit 12.12.2026** (Nachtrag 12.12.); vorher nein – erst nach Beleg der Kosten aus einer Primärquelle (Scalable-Preisverzeichnis) |
- Kurse der Heimatbörse in Euro, Tageskerzen; Stop/Ziel/Zeit wie bisher. Kursdatei `data/desk/prices/<TICKER>.csv` mit dem
  Universum-Ticker (z. B. `SAP.DE`). Alpha-Vantage-Symbol per SYMBOL_SEARCH ermitteln (Xetra = Endung `.DEX`; belegt für EXS1:
  „EXS1.DEX, iShares Core DAX UCITS ETF (DE) EUR (Acc), XETRA“, Abfrage 05.12.2026). **Vor der ersten XETRA-/EU-Idee** muss die
  Sitzung prüfen, dass Tageskurse für Wert **und** Maßstab abrufbar sind (sonst keine Idee in diesem Markt – nicht auswertbar).
- Die Annahme-Regel gilt unverändert für die Gesamtheit aller Ideen; die Auswertung zeigt zusätzlich die Aufteilung nach `markt`.
  Überrendite = gegen den Maßstab des jeweiligen Marktes. Sektor- und Gesamtlimits gelten marktübergreifend.
- Wechselkurse werden nicht modelliert (US-Ideen in USD gegen SPY in USD; Europa in EUR gegen EUR-Maßstab).

## Nachtrag 07.12.2026 – Papierdepot mit Tagesidee (Nutzer 07.12.2026; gilt vorwärts, ändert die Annahme-Regel nicht)
Nutzerauftrag: „…ständig Ideen liefern, eine pro Tag mindestens … vorschlagen und dann selbständig in der Datenbank kaufen,
um es zu simulieren, also ohne Geld, nur theoretisch, um zu testen, ob es funktioniert.“
- **Eigenes Buch:** Das Papierdepot (`desk/papier.csv`, nur anhängen) ist getrennt von `desk/signals.csv`. Die Annahme-Regel
  und das Urteil nach 40 Desk-Ideen gelten unverändert und nur für Desk-Ideen. Kein echtes Geld, keine Broker-Verbindung.
- **Tagesidee (Mo–Fr, mindestens eine je Handelstag):** Die erste Sitzung des Tages hängt genau eine Zeile `P-JJJJMMTT-1` an.
  Ist am selben Tag eine Desk-Idee veröffentlicht worden, wird sie übernommen. Sonst gilt die feste Auswahlregel: höchste
  Radar-Punktzahl unter den freien Kandidaten (keine Sperre, Punkte ≥ 0,6, ≥ 60 Kurstage), nicht schon offen im
  Papierdepot, höchstens 3 offene je Sektor. Stop, Ziel und 20 Handelstage kommen aus dem Radar-Vorschlag. Gibt es keinen
  Kandidaten, wird der Grund protokolliert; erfunden wird keine Idee. Jede Zeile nennt Begründung, Risiken und Basisrate
  gegen Break-even.
- **Simulierter Kauf:** Kauf zur Eröffnung des ersten zulässigen Handelstags (Stichzeiten wie oben, je Börse), dann Stop,
  Ziel oder Zeitablauf wie in der Auswertung (Kurslücken zum Eröffnungskurs). Stückzahl ganzzahlig nach der Regel vom
  05.12. 10:40 (0,75 % des **aktuellen** Depotwerts ÷ Stop, höchstens 15 %), nur aus vorhandenem Bargeld, höchstens 10
  offene Positionen. Kosten wie die Ordervorschau (`desk/broker.json`: Gebühr je Order + Spread nach Liquidität).
  US-Werte werden zum FRED-Kurs DEXUSEU des Einstiegstags umgerechnet; Wechselkursänderungen während der Haltedauer werden
  nicht modelliert.
- **Messung:** Depotwert gegen 10.000 € in SPY und im eigenen Börsen-Maßstab, Trefferquote, Ø netto, MaxDD, Profit-Faktor.
  Eine Aussage über die Auswahl gibt es frühestens nach 40 abgeschlossenen Papier-Trades (wie bei den Desk-Ideen).

## Nachtrag 07.12.2026 – Zusatzquellen (Nutzerauftrag 07.12.2026; nur Information, ändert keine Regel)
Nutzer: „implementiere die komplette liste“ (Datenquellen: Pressemitteilungen lesen, Geopolitik/Nachrichten, Notenbanken,
Forschung, Leerverkäufe, Institutionen, Telefonkonferenzen). Alle Quellen sind kostenlos und öffentlich, ohne Konto.
- **Neue Werkzeuge:** `tools/desk_8k.py` (SEC 8-K Anlage 99 lesen: Umsatz J/J, EPS, Prognose-Signal), `tools/desk_geo.py`
  (GPR-Index Caldara/Iacoviello, GDELT-Nachrichtenlage und Schlagzeilen), `tools/desk_cb.py` (Fed/EZB-RSS, arXiv q-fin),
  `tools/desk_finra.py` (FINRA Reg SHO Leerverkaufsvolumen), `tools/desk_13f.py` (SEC 13F Institutionen, monatlich),
  `tools/desk_av.py` (Alpha-Vantage-Transkripte, nur in Sitzungen mit dem AV-Werkzeug; Nachrichten-Stimmung ist Premium
  und wird nicht genutzt).
- **Status:** Diese Daten sind **nur Information** für Akten, Analysen und Forschung. Sie gehen weder in die Annahme-Regel
  noch in Radar-Punkte, Ampel oder Papierdepot-Auswahl ein. Wer sie als Filter oder Signal nutzen will, braucht zuerst eine
  Vorab-Registrierung und einen Backtest wie im Backtest-Labor (IS/OOS, Placebo, Kosten) und dann einen datierten Nachtrag.
- **Erste eigene Prüfung (07.12.):** SPY 20 Tage nach Tagen im obersten Zehntel des GPR-7-Tage-Mittels (2016–2026):
  +1,27 % gegen +1,03 % an den übrigen Tagen, positiv 65,2 % gegen 68,2 % (überlappende Fenster, beschreibend). Daraus folgt
  kein Filter.
- **Grenzen:** 8-K-Auslesung per Textmuster (Stichprobe prüfen, „keines“ = nichts Eindeutiges gefunden); GDELT aus der
  Cloud oft gedrosselt; FINRA-Anteil ist Tagesvolumen, nicht Short Interest; 13F bis 45 Tage verzögert, mit Meldefehlern der
  Fonds (bereinigt, s. Werkzeug).

## Nachtrag 07.12.2026 abends – Messung verbessert (ändert keine Annahme-Regel, keine Auswahlregel)
- **Zahlentermine:** Die bestehende Sperre „Zahlen in den nächsten 20 Handelstagen“ (Radar, Papierdepot-Auswahl) nutzt ab
  jetzt als Datenquelle zuerst `desk/kalender.md`, dann den Alpha-Vantage-Ergebniskalender (`data/desk/termine.csv`,
  `tools/desk_termine.py`), erst danach die Schätzung aus SEC 8-K. Die Regel selbst bleibt gleich; nur das Datum wird genauer.
  Gilt für Radar-Einträge und Tagesideen ab diesem Commit.
- **Papierdepot-Wechselkurs:** USD-Positionen werden ab jetzt täglich und beim Verkauf zum FRED-Kurs DEXUSEU des jeweiligen
  Tages bewertet (vorher nur zum Einstiegskurs). Der Wechselkurs-Anteil wird getrennt ausgewiesen. Bisher ist kein
  Papier-Trade abgeschlossen; es wird also kein bestehendes Ergebnis verändert.
- **Auswertung nach Herkunft:** Das Papierdepot zeigt Treffer und Ø netto getrennt für übernommene Desk-Ideen und
  Radar-Ideen (feste Regel). Ein Urteil gibt es weiterhin erst nach 40 abgeschlossenen Trades je Buch.


## Nachtrag 12.12.2026 – Krypto-ETPs freigegeben (Nutzer 12.12.2026: „krypto kannst du schon starten, spread passt“; gilt vorwärts)
- **Freigabe:** `KRYPTO-ETP` ist ab diesem Commit ein freigegebener Markt (`tools/desk_check.FREIGEGEBENE_MAERKTE`); die drei ETPs im
  Universum (A3GPMN CoinShares Physical Bitcoin, A3GMKD Bitwise Physical Ethereum, A3GSS0 21Shares Solana Staking) stehen auf `aktiv`.
- **Kosten bleiben konservativ 2,0 % je Runde** (Tabelle Nachtrag 05.12. 10:57, unverändert). Der Nutzer hat den Spread bei Scalable
  als passend bestätigt, aber keine Zahl genannt; die Watchlist-Regel nennt einen Krypto-Aufschlag von 0,99 % je Seite im FREE-Tarif –
  2 % je Runde deckt das ab. Papierdepot: 1 % je Seite + Ordergebühr (`desk_paper.KRYPTO_SEITE`). Eine Senkung nur per neuem Nachtrag
  mit Zahl aus der Scalable-App.
- **Kurse:** Yahoo-Tageskerzen in EUR, Symbol je ETP in `desk_sources.YAHOO_SYMBOL` (BITC.AS = Euronext Amsterdam, gleiche ISIN
  GB00BLD4ZL17; ZETH.DE, ASOL.DE = Xetra). Einstieg wie XETRA (vor 08:55 Berlin committet → Eröffnung). Kein Vergleichsmaßstab
  (nur Placebo und Netto, wie 05.12. festgelegt); Radar-RS rechnet ersatzweise gegen SPY und ist bei Krypto nur grob.
- **Unverändert:** Annahme-Regel, Basisrate ≥ Break-even, Positionsgröße (0,75-%-Regel, Stop ≈ 2 ATR), kein Hebel. Bitcoin-Ideen
  weiter nur nach den Watchlist-Bedingungen (4/4), dann aber regulär in `desk/signals.csv` auf A3GPMN.

## Nachtrag 08.12.2026 – Europa-Zahlentermine über SEC 6-K, B6-Prüfung (ändert keine Annahme-Regel, keine Auswahlregel)
- **Datenquelle Zahlentermine:** Für SAP, Fresenius Medical Care und Qiagen liest der Tageslauf ab jetzt die Ergebnis-Mitteilungen
  aus SEC 6-K (`desk_sources.fetch_earnings_6k`, frei, ohne Konto). Bei SAP gilt das im Text genannte Veröffentlichungsdatum,
  nicht das spätere SEC-Datum. Die Schätzung des nächsten Termins (`next_earnings_estimate`) nutzt diese Daten **nur als
  zusätzliche Sperre**. Ein Nicht-US-Wert bleibt im Radar gesperrt, bis ein bestätigter Termin in `desk/kalender.md` steht
  (Regel vom 06.12. unverändert). Gilt für Radar-Einträge und Tagesideen ab diesem Commit.
- **B6 (GPR-Spitze):** Der Tageslauf prüft täglich die vorab registrierte Kreuzung (`desk_geo.b6_status`). Ein Signal führt nur
  zu einem Schatteneintrag auf SPY (desk/README.md), nie zu einer Desk-Idee.

## Nachtrag 13.12.2026 – Short-Ideen werden gescoutet und gewertet (Nutzer 13.12.2026: „es sollen auch short ideen gescouted werden nicht nur long beides“; gilt vorwärts)
Ersetzt ab diesem Commit die Zeile „direction = long (Short-Ideen nur im Journal, nicht gewertet)“. Frühere Ideen bleiben unverändert.
- **direction = long oder short.** Short = auf fallende Kurse. Gleiche Säulen, Limits, Termin-Sperren, Red Team und Risiko-Freigabe wie Long.
- **Wertung gespiegelt** (`desk_eval.simulate(short=True)`): Stop **über** dem Einstieg, Ziel **darunter**; am selben Tag zählt zuerst der
  Stop (wie bei Long, vorsichtig). Überrendite Short = Netto − (−SPY), also gegen eine gleich große Short-Position im Markt.
- **Kosten Short = 2 × Long-Kosten** (`SHORT_KOSTEN_FAKTOR`). Grund: Scalable kann Aktien nicht direkt leerverkaufen; umsetzbar nur über
  Derivate/Short-Produkte, deren Kosten (Spread, Finanzierung) noch nicht geprüft sind. Die Annahme ist absichtlich vorsichtig und wird
  erst gesenkt, wenn ein konkretes, kostenloses bzw. bezahlbares Produkt mit Quelle geprüft ist.
- **Annahme-Regel unverändert:** 40 abgeschlossene Ideen, Long und Short **zusammen**; zusätzlich werden beide Seiten getrennt angezeigt.
- **Short-Radar** (`desk_quant.radar`, Felder `score_short`, `vorschlag_short_*`): schwache RS 3M, Nähe zum 52-W-Tief, Trend unter 50T/200T,
  schwacher Sektor. Basisrate gespiegelt (gleiche Methode, Short-Kosten). Insider-Verkäufe zählen nicht (meist kein Signal).
- Papierdepot (feste Regel vom 07.12.) bleibt **nur Long**; das Radar-Protokoll (B-Test des Radars) bleibt Long.

## Nachtrag 13.12.2026 (2) – Short-Produkt: Knock-out, Hebel höchstens 10 (Nutzer 13.12.2026: „ja dann machen wir knockouts bis 10x hebel“; gilt vorwärts)
Beantwortet die offene Frage aus dem Nachtrag 13.12.2026 (welches Produkt für Short-Ideen). Frühere Ideen bleiben unverändert.
- **Umsetzung einer Short-Idee (nur als manuelle Übergabe, nie automatisch):** Open-End-Knock-out (Turbo Short) auf den Basiswert,
  **Hebel beim Einstieg höchstens 10**. Faktor-Zertifikate werden für Short-Ideen nicht verwendet (tägliche Hebel-Anpassung → wegabhängig,
  passt nicht zu Stop/Ziel über Tage bis Wochen).
- **Knock-out-Schwelle liegt über dem Stop, nicht davor.** Der Hebel wird so gewählt, dass der Abstand Einstieg → Knock-out-Schwelle
  mindestens **1,5 × der Abstand Einstieg → Stop** ist; ergibt das einen Hebel über 10, gilt 10. Ist der Stop so weit weg, dass nur ein
  sehr kleiner Hebel passt, wird der kleinere Hebel genommen – der Stop wird nie enger gelegt, um mehr Hebel zu bekommen.
- **Wertung unverändert im Basiswert** (gespiegelt, wie oben); der Hebel ändert die Ideen-Bewertung und die Annahme-Regel nicht.
  Positionsgröße weiter nach dem Risiko bis zum Stop – der Hebel senkt nur den Kapitaleinsatz, nicht das Risiko.
- **Kosten bleiben vorerst 2 × Long-Kosten**, bis Spread und Finanzierung eines konkreten Turbo-Short mit Quelle geprüft sind
  (Emittenten-Produktseite/Basisprospekt). Erst dann wird der Faktor ersetzt – datiert, vorwärts.
- **Risiko-Hinweis bei jeder Übergabe:** Kurslücke über die Knock-out-Schwelle (z. B. nach Zahlen) = Totalverlust des Einsatzes;
  deshalb gilt die Termin-Sperre vor Zahlen für Shorts genauso.
- Rechenhilfe: `python -m tools.desk_ko <Einstieg> <Stop>` (Hebel, Schwelle, Übergabe-Text).

## Nachtrag 13.12.2026 (3) – Short-Seite zuerst nur im Schattenbuch (Nutzer 13.12.2026: „ja nur im schatten buch“; gilt vorwärts)
Beantwortet die Frage aus dem Wochenbericht KW 50 (Vorschlag 2). Frühere Ideen und die Annahme-Regel bleiben unverändert.
- **Vorerst keine veröffentlichte Short-Idee in `desk/signals.csv`.** Short-Kandidaten, die die Regeln erfüllen (z. B. Trend-Vorlage Short 8/8),
  werden mit denselben Feldern (`direction` = short, Stop/Ziel/Haltedauer wie eine Idee) nur in `desk/shadow.csv` angehängt
  (ID-Präfix `X-`, in `thesis` „Short-Probe“). Auswertung gespiegelt im Basiswert, Kosten 2 × Long wie im Nachtrag 13.12.2026.
- **Probezeit:** mindestens **4 Wochen und mindestens 20 abgeschlossene Short-Schatteneinträge**. Danach Bericht (Trefferquote, Ø netto,
  Vergleich mit Break-even und mit den Long-Schatteneinträgen); die erste echte Short-Idee erst nach diesem Bericht **und ausdrücklicher
  Freigabe durch den Nutzer**. Ohne Freigabe bleibt es bei der Schattenmessung.
- Kein Ausweichen: Wo ein Short-Kandidat die Annahme-Regel erfüllen würde, wird er trotzdem nur im Schattenbuch geführt.

## Nachtrag 13.12.2026 (4) – Europa außerhalb des Euro; Pflicht „bei Scalable handelbar“ (Nutzer 13.12.2026: Auswahl „Europa außerhalb Euro“ und „es muss auf scalable handelbar sein“; gilt vorwärts)
- **Neuer Markt `EUROPA`:** London, Zürich, Kopenhagen, Stockholm, Oslo (72 große Werte). Finnland (Euro, 6 Werte) läuft unter `EU`.
  Jeder Wert ist am 13.12.2026 über die Yahoo-Kursdaten geprüft (Name, Börse, Währung). Kurse der Heimatbörse in Landeswährung
  (Pence, CHF, SEK, DKK, NOK), Tageskerzen.
- **Auswertung:** Einstieg zur Eröffnung 09:00 Berlin, wenn vor 08:55 Berlin committet; Vergleichsmaßstab iShares STOXX Europe 600
  (`EXSA.DE`); Kosten 0,40 % je Runde wie XETRA/EU. Überrendite in Landeswährung gegen den Maßstab in EUR – Wechselkurse werden in
  der Auswertung wie bisher nicht modelliert. Das Papierdepot rechnet in EUR (Kreuzkurse aus FRED: DEXUSEU mit DEXUSUK, DEXSZUS,
  DEXSDUS, DEXDNUS, DEXNOUS; Pence ÷ 100).
- **Pflicht Scalable (für Ideen ab 14.12.2026, alle Märkte):** Ein Wert mit „nicht handelbar“ in `desk/scalable_handelbarkeit.csv`
  ist nie eine Idee. Im Markt `EUROPA` braucht jede Idee dort den Status „bestätigt“ (Quelle: Scalable-App, Scalable-Connector nur
  lesend oder `sc broker search`). Gilt auch für die Tagesidee des Papierdepots. `desk_check` prüft das.
- Annahme-Regel unverändert; die Auswertung zeigt `EUROPA` zusätzlich als eigene Spalte.

## Nachtrag 13.12.2026 (5) – Short-Ideen freigegeben; klare Einschätzung je Aktie (Nutzer 13.12.2026: „klare empfehlungen für long oder short … nehme short ideen jetzt auch auf“; gilt vorwärts)
- **Short-Ideen ab 14.12.2026 in `desk/signals.csv` erlaubt.** Die ausdrückliche Freigabe des Nutzers ersetzt die Probezeit aus Nachtrag (3);
  die Short-Probe im Schattenbuch läuft als Vergleich weiter. Alles andere bleibt: gleiche Säulen, Limits, Termin-Sperre, Red Team,
  Risiko-Freigabe; Wertung gespiegelt, Kosten 2 × Long; Umsetzung nur als manuelle Übergabe per Turbo Short, Hebel ≤ 10 (Nachtrag (2)).
  Scalable-Pflicht (Nachtrag (4)) gilt auch für Shorts.
- **Einschätzung je Aktie (`tools/desk_signale.py`, App-Seite „Signale“):** feste Anzeigeregel, kein Ersatz für den Ideen-Prozess.
  Offene Desk-Idee geht vor; sonst LONG ab 0,6 Long-Radarpunkten (und ≥ Short-Punkte), SHORT ab 0,6 Short-Punkten (und größer), sonst
  NEUTRAL. „Gesperrt“ bei Radar-Sperre (Zahlen, unbekannter Termin), < 60 Kurstagen oder fehlender Scalable-Handelbarkeit.
  „Stark“ nur, wenn die Basisrate des Setups den Break-even nach Kosten erreicht; sonst „Statistik dagegen“ – sichtbar angezeigt.
- Annahme-Regel unverändert (40 abgeschlossene Ideen, Long und Short zusammen).

## Nachtrag 14.12.2026 (1) – Top 3 für den Tag (Nutzer 14.12.2026: „liste von den 3 besten ideen für heute … nutze dafür unsere app“; gilt vorwärts)
- **Feste Anzeigeregel** in `tools/desk_signale.py` (`top3`), App: oben auf Start und Signale. Kandidaten = Einschätzungen
  LONG/SHORT mit Stärke „stark“ oder „mittel“ (umsetzbar, keine Sperre, keine schon offene Desk-Idee). Raus, wenn die neueste
  gerichtete Firmennews der letzten 3 Tage gegen die Richtung spricht. Rang nach Basisrate ÷ Break-even, bei Gleichstand nach
  Radar-Punkten; höchstens eine Aktie je Sektor. Stop/Ziel in Preisen = letzter Schluss × Radar-Abstand.
- Die Liste ist **kein Ersatz** für Team, Red Team und Risiko-Freigabe und keine Desk-Idee in `desk/signals.csv`. Bei
  Markt-Ampel ROT zeigt die App ausdrücklich, dass die Rot-Regel (nur sehr starker Einzelanlass) nicht erfüllt ist.
- Annahme-Regel unverändert.

## Nachtrag 17.12.2026 (1) – Zahlentermine Europa über das US-Kürzel (Datenquelle; gilt vorwärts)
- Finnhub (kostenloser Plan) gibt Ergebnistermine je Symbol nur für US-Kürzel heraus; über das ADR-/OTC-Kürzel liefert es die Zeilen
  der **Heimatnotiz** (z. B. SAP → SAP.DE). Zuordnung in `desk/adr_map.csv`, jedes Paar am 17.12. über das Finnhub-Firmenprofil geprüft
  (134 Werte; 129 mit Termin). Tageslauf-Schritt „Zahlentermine Europa über ADR-Kürzel“ (`desk_termine.fetch_finnhub_adr`, ≤ 40 Werte je Lauf,
  je Wert höchstens wöchentlich).
- Ein künftiger Termin aus dieser Quelle hebt die Sperre „Zahlentermin unbekannt“ auf; ein Termin in ≤ 20 Handelstagen **sperrt** wie
  bisher. Die Quelle ist **sekundär**: Vor einer Desk-Idee in einem solchen Wert den Termin auf der IR-Seite bzw. per Suchauszug bestätigen
  und in `desk/kalender.md` eintragen (bestätigte Termine gehen vor).
- Annahme-Regel, Säulen und Limits unverändert.
- Ergänzung 17.12.2026 (abends): Widersprechen sich Terminquellen (ADR-Termin gegen IR-Hinweis, Prognose oder Vorjahr), steht der Wert in
  `desk/termin_zweifel.csv` und bleibt **gesperrt**, bis ein bestätigter Termin in `desk/kalender.md` steht (aktuell BMW, ALV, DBK, IFX).

## Nachtrag 17.12.2026 (2) – Top-3-Anzeige und Red Team (gilt vorwärts)
- Ein Wert, den das Red Team in den letzten 14 Kalendertagen mit „Einwand schwer“ abgelehnt hat (Eintrag in `desk/shadow.csv`), erscheint nicht
  in den Top 3; das Urteil je Kandidat steht in `desk/top3_pruefung.csv` (nur anhängen) und auf der Karte.
- Hat kein umsetzbarer Kandidat eine Basisrate ≥ Break-even, zeigt die App „Heute keine Position“ und die Top 3 nur als Beobachtung.
- Firmen-Schlagzeilen (Finnhub-Feed) zählen für den News-Ausschluss nur, wenn sie den Wert nennen; SEC-/Insider-Meldungen immer.
- Annahme-Regel, Säulen und Limits unverändert.

## Nachtrag 18.12.2026 (1) – Insider-Sammelkäufe (Datenqualität; gilt vorwärts)
- Kaufen ≥ 5 verschiedene Insider am selben Tag zum selben Preis, gilt das als Programm (z. B. TSMC-Mitarbeiterkäufe zu 70,14 $ = Taiwan-Aktie,
  1 ADR = 5 Aktien) und zählt nicht als Insider-Kauf/Cluster (`desk_quant.SAMMEL_MIN`). Anlass: TSM stand mit „98 Käufe – Cluster“ im Radar.
- Annahme-Regel, Säulen und Limits unverändert.

## Nachtrag 19.12.2026 (1) – Börsenwert-Grenze und neue Börsengänge (Nutzer 19.12.2026 abends; gilt vorwärts ab Handelstag 21.12.2026)
Nutzer: „Regeln bisschen lockern in Bezug vor allem auf Marktkapitalisierung … auch neue Aktien, wie zum Beispiel jetzt Anthropic, die jetzt
erst den Börsengang vor kurzem hatten, auch sofort mit einbeziehen“. Auswahl im Dialog: „Ideen ab 500 Mio. $“ und „Ab 20 Tagen, volles Risiko“.
- **Börsenwert:** Säule 5 (Liquidität) verlangt für Ideen nur noch **≥ 500 Mio. USD Marktkapitalisierung** (vorher 2 Mrd.); der
  **Tagesumsatz ≥ 20 Mio. USD** bleibt. Für das Universum gibt es keine Börsenwert-Grenze mehr (der frühere US-Tech-Richtwert 10 Mrd. $
  entfällt; HUBS bleibt).
- **Neue Börsengänge:** sofort ins Universum (Kurse, Akte, Chart, News, Termine). Einschätzung, Radar und Papierdepot-Auswahl ab
  **20 Handelstagen** (vorher 60 bzw. 30; `MIN_TAGE`/`MIN_HIST`/`MIN_DAYS` in desk_signale, desk_quant, desk_paper). Bis 60 Handelstage
  steht „Börsengang – ohne Statistik“ an der Einschätzung; sie wird nie „stark“ (keine belastbare Basisrate). **Volles Risiko** 0,75 % je Idee.
- **Unverändert:** Annahme-Regel (40 abgeschlossene Ideen), Basisrate gegen Break-even (wird angezeigt), Sperre bei Quartalszahlen in der
  Haltedauer, Sperre bei Lock-up-Freigaben in der Haltedauer (`desk/sperrfristen.csv`), Red Team, Risiko-Freigabe, Scalable-Pflicht, kein Hebel
  bei Börsengängen ohne Statistik. Das Radar-Protokoll (`desk/radar_log.csv`) misst weiter erst ab 60 Kurstagen, damit der laufende
  Vorwärtstest des Radars vergleichbar bleibt.
