# Research-Bibliothek des Desks

Stand 06.12.2026 · Mandat: Swing-Ideen 2–20 Handelstage, US-/DAX-Aktien, ohne Hebel, Kosten ≈ 0,2–0,3 % je Runde.

Legende in allen Dateien: **[P]** im Paper belegt (Abstract/Volltext geprüft) · **[S]** Sekundärquelle · **[R]** Replikation/Zerfall · **[H]** Desk-Folgerung (Hypothese) · **[NG]** nicht geprüft.
Alle Zahlen stammen aus den verlinkten Quellen; nichts davon ist eigener Backtest. Ein Desk-Vorteil gilt erst nach eigenem Forward-Test (Shadow-Log) als belegt.

| Datei | Thema | Kernbefund für Großwerte heute |
|---|---|---|
| [insider.md](insider.md) | Insider-Käufe | Käufe informativ, v. a. opportunistische (82 Bp/Monat VW, Cohen et al. 2012); Effekt stärker in kleineren Firmen |
| [hoch52.md](hoch52.md) | 52-Wochen-Hoch | Robuste Anker-Unterreaktion, keine Umkehr; aber Monats-Horizont, OOS schwach (Sekundärquelle) |
| [pead.md](pead.md) | Post-Earnings-Drift | Bei großen Aktien seit 2006 nicht mehr vorhanden (Martineau 2022) |
| [revisionen.md](revisionen.md) | Analysten-Revisionen | Post-Revision-Drift 2003–2010 ≈ 0 (Altınkılıç et al. 2016) |
| [sentiment.md](sentiment.md) | News-/LLM-Sentiment | Effekt Tag 0/1 und Small Caps, Lookahead-Risiko, zerfällt mit Adoption |
| [2026-12-06.md](2026-12-06.md) | Wochenbericht: FOMC, Earnings-Sprünge, LLM-Earnings-Calls | Pre-FOMC-Drift seit 2011 nicht signifikant; Large-Cap-Earnings nach 2016 in Sekunden eingepreist; LLM erklärt Tag-0/1-Reaktion (R² 5 → 17 %), kein Swing-Signal |

## Übergreifender Zerfall (gilt für alle Muster)
- McLean & Pontiff (2016), *JF* 71(1), [doi 10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365): 97 Prädiktoren; Renditen **26 % niedriger out-of-sample, 58 % niedriger nach Publikation** [P].
- Chordia, Subrahmanyam & Tong (2014), *JAE* 58(1), 41–58, [doi 10.1016/j.jacceco.2014.06.001](https://doi.org/10.1016/j.jacceco.2014.06.001): Anomalie-Portfolio-Renditen nach Dezimalisierung **etwa halbiert** [P].
- Hou, Xue & Zhang (2020), „Replicating Anomalies“, *RFS* 33(5), 2019–2133, [doi 10.1093/rfs/hhy131](https://doi.org/10.1093/rfs/hhy131): **65 % von 452 Anomalien** scheitern an |t| ≥ 1,96, **82 %** an 2,78 (Microcap-bereinigt) [P]. Einzelstatus der fünf Muster dort: [NG].

## Checkliste „Welche Muster bevorzugt der Desk“ [H]
Rangfolge nach (a) belegter Stärke **nach Kosten** bei Großwerten, (b) Passung zur Haltedauer 2–20 Tage, (c) Zerfall seit Veröffentlichung. Keines der Muster ist für US-/DAX-Großwerte nach Kosten **out-of-sample bestätigt**; die Rangfolge ist relativ.

### 1. Insider-Käufe (opportunistisch, Cluster) – bevorzugt
- (a) mittel: mehrfach belegt, Post-SOX-Kurzfensterreaktion eher größer [S]; (b) gut: Ereignis + Meldung passen zu 2–20 Tagen; (c) kein dokumentierter Zerfall gefunden, aber auch keine Large-Cap-Replikation nach 2012 [NG].
- Bedingungen: Open-Market-Kauf · nicht-routinemäßiger Insider · CEO/CFO oder ≥ 2 Insider in 10 Tagen · Einstieg ab Tag nach Meldung · Kurs nicht > 3 % gegappt · Trend nicht im Abwärtsmodus (unter 200-Tage-Linie nur mit Zusatzbestätigung).
- Fallen: Effekt v. a. Small Caps (Lakonishok & Lee 2001) · Jeng et al. messen ab Insider-Tradedatum (für Nachahmer zu optimistisch) · 10b5-1-Pläne, Optionsausübungen, symbolische Mini-Käufe.

### 2. 52-Wochen-Hoch-Nähe (mit Branchenstärke) – als Filter
- (a) mittel-schwach: in-sample robust, keine Umkehr; OOS laut Sekundärquelle schwach, international oft nicht nach Kosten; (b) schwach-mittel: Literatur misst Monate; (c) Zerfall wahrscheinlich [S].
- Bedingungen: Kurs ≥ 90–95 % des 52W-Hochs · Branche/Sektor-ETF ebenfalls nahe Hoch · Ausbruch nur auf Schlusskursbasis mit Volumen > 1,5× Schnitt.
- Fallen: Kauf intraday am Hoch (Fehlausbrüche) · Gesamtmarkt am Allzeithoch (Li & Yu 2012: negatives Marktsignal) · als Einzeltrigger zu schwach für 0,3 % Kosten.

### 3. PEAD – nur als Richtungsfilter
- (a) schwach: Large Caps seit 2006 ohne Drift (Martineau 2022), ohne Microcaps t = 1,43 (Subrahmanyam 2025, via [S]); liquideste Aktien 0,04 %/Monat (Chordia et al. 2009); (b) Passung theoretisch gut (60 Tage); (c) stark zerfallen.
- Bedingungen: EPS **und** Umsatz **und** Guidance gleichgerichtet · Einstieg ab Tag +1 · nur zusammen mit Muster 1 oder 2.
- Fallen: Microcap-getriebene Studien · Day-0-Gap hinterherlaufen · Fade gegen starke Überraschung.

### 4. Analysten-Revisionen – nur Bestätigung/Veto
- (a) schwach: Barber et al. 2001 netto nicht > 0; PRD 2003–2010 ≈ 0 (Altınkılıç et al. 2016); (b) Information steckt im nicht handelbaren Tag 0; (c) stark zerfallen.
- Bedingungen: EPS-Schätzungsrevisionen (nicht nur Rating) von ≥ 2 Häusern in Ideenrichtung · Point-in-Time-Daten.
- Fallen: Einzel-Upgrade als Trigger · Downgrade-Cluster ignorieren (Womack: Sell-Drift −9,1 %, länger anhaltend).

### 5. News-/LLM-Sentiment – Werkzeug, kein Signal
- (a) sehr schwach nach Kosten: Folgetagseffekt ≈ 0,13 % je Seite vor Kosten (Lopez-Lira & Tang v1); (b) schlecht: Effekt am Tag 0/1; (c) Zerfall durch Adoption von Autoren selbst berichtet.
- Bedingungen: nur Triage/Klassifikation; Bestätigung zu 1–3; Backtests nur nach Modell-Cutoff, Namen anonymisiert.
- Fallen: Lookahead durch Trainingsdaten (Glasserman & Lin 2023; Sarkar & Vafa 2025) · Small-Cap-/Negativ-News-Konzentration · kurze OOS-Fenster.

### Allgemeine Mindestanforderungen an jede Idee [H]
- Erwarteter Bruttoeffekt ≥ 2× Rundenkosten (≥ 0,6 %) mit Quellenangabe der Effektgröße.
- Mindestens **zwei unabhängige** Muster bzw. ein Muster + Preis-/Volumenbestätigung.
- Klar definierter Zeitstopp (≤ 20 Tage), Stop-Loss vorab, kein Earnings-Termin im Haltezeitraum ohne bewusste Entscheidung.
- Jede Idee ins Shadow-Log; Muster erst nach ≥ 30 eigenen Fällen neu gewichten.
