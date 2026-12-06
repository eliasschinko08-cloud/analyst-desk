# Analysten-Revisionen & Empfehlungsänderungen

Stand 06.12.2026 · Legende: **[P]** im Paper belegt · **[S]** Sekundärquelle · **[R]** Replikation/Zerfall · **[H]** Desk-Hypothese · **[NG]** nicht geprüft

## Kernpaper
- **[P]** Womack, K. L. (1996): „Do Brokerage Analysts' Recommendations Have Investment Value?“, *Journal of Finance* 51(1), 137–167. [RePEc](https://ideas.repec.org/a/bla/jfinan/v51y1996i1p137-67.html)
  - Daten: neue Buy-/Sell-Empfehlungen großer US-Broker; Zeitraum **[NG]**.
  - Effekt (Abstract): Initiale Reaktion groß, aber unvollständig; Drift nach **Buy +2,4 %** („modest … short-lived“), nach **Sell −9,1 %**, über sechs Monate.
- **[P]** Barber, Lehavy, McNichols & Trueman (2001): „Can Investors Profit from the Prophets? Security Analyst Recommendations and Stock Returns“, *JF* 56(2), 531–563. [doi 10.1111/0022-1082.00336](https://doi.org/10.1111/0022-1082.00336)
  - Effekt: Konsens-Long/Short > 4 % p. a. brutto abnormal; aber hoher Umschlag → „abnormal net returns … not reliably greater than zero“.
- **[P]** Chan, Jegadeesh & Lakonishok (1996): „Momentum Strategies“, *JF* 51(5), 1681–1713. [RePEc](https://ideas.repec.org/a/bla/jfinan/v51y1996i5p1681-1713.html)
  - Earnings-Momentum (Überraschung + Revisionen) prognostiziert Drift; „Security analysts' earnings forecasts also respond sluggishly to past news“. Konkrete Renditezahlen **[NG]**.
- Jegadeesh, Kim, Krische & Lee (2004), „Analyzing the Analysts: When Do Recommendations Add Value?“, *JF* – Inhalt/Zahlen **[NG]** (Abruf blockiert).

## Replikationen / Zerfall
- **[R][P]** Altınkılıç, Hansen & Ye (2016): „Can analysts pick stocks for the long-run?“, *JFE* 119(2), 371–398. [doi 10.1016/j.jfineco.2015.09.004](https://doi.org/10.1016/j.jfineco.2015.09.004) – Post-Revision-Drift (PRD) **2003–2010 im Mittel nicht mehr von null verschieden**; Erklärung: gesunkene Handelskosten-Ineffizienzen („supercomputer era“).
- **[R][P]** Barber et al. (2001) selbst: nach Kosten kein verlässlicher Netto-Alpha.
- **[R][P]** Allgemeiner Zerfall: McLean & Pontiff (2016, [doi](https://doi.org/10.1111/jofi.12365)) −58 % nach Publikation; Hou/Xue/Zhang (2020, *RFS* 33(5), [doi 10.1093/rfs/hhy131](https://doi.org/10.1093/rfs/hhy131)) – 65 % von 452 Anomalien |t| < 1,96. Status speziell der Revisions-Faktoren in HXZ: **[NG]**.

## Umsetzbarkeit nach Kosten (Großwerte)
- Upgrade-Drift war schon bei Womack klein (+2,4 %, kurzlebig); seit 2003 statistisch ~0 (Altınkılıç et al.). Die Information steckt im **Ankündigungstag**, der für uns nicht handelbar ist (Vorbörse/Gap).
- Sell-Seite (Downgrade-Drift) war größer, für einen Long-only-Desk ohne Hebel aber nur als **Ausschlussfilter** nutzbar.
- DAX/Europa: **[NG]**.

## Desk-Regeln [H]
1. Einzelnes Up-/Downgrade ist **kein** Einstiegssignal.
2. **Ausschluss**: kein Long-Einstieg innerhalb von 20 Handelstagen nach Downgrade-Cluster (≥ 2 Häuser) ohne Gegenbestätigung.
3. **Bestätigung**: Revisionen der EPS-Schätzungen (nicht nur Rating) in Richtung der Idee, über ≥ 2 Häuser, ≥ 5 Tage nach Earnings → nur als Plus-Faktor zu einem anderen Signal.
4. Rating-Wechsel am Tag 0 mit Gap > 3 % → nicht verfolgen (Reaktion bereits eingepreist, Drift laut Literatur verschwunden).
5. Datenquelle muss Revisions-Zeitstempel liefern (Point-in-Time); sonst Lookahead-Gefahr im Backtest.
