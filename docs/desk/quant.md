# Quant-Werkbank (Information für das Team – keine Ideen, keine Regeländerung)

Stand: 06.12.2026 19:36

## Makro-Regime (FRED + SPY): **gelb**

- gelb: VIX 18.5 (< 18 ruhig, ≥ 25 Stress) (Stand 2026-12-03)
- grün: HY-Aufschlag 3.48 %, 1 Monat +0.08 Pp. (Stand 2026-12-03)
- gelb: 10J–2J +0.22 Pp. (Stand 2026-12-04)
- grün: 10J 5.08 %, 1 Monat +0.13 Pp. (schneller Anstieg belastet Aktien) (Stand 2026-12-03)
- gelb: Dollar 1 Monat +1.8% (Stand 2026-11-27)
- gelb: SPY 728.08 vs. 50T 753.89 / 200T 734.65 (Stand 2026-12-04)

## Kandidaten-Radar (Quant-Vorauswahl für die Analysten)

| ticker   |   score | sperre            | begruendung                                                           |   vorschlag_stop_pct |   vorschlag_target_pct |   vorschlag_p_basis |   vorschlag_breakeven_p |   tage |
|:---------|--------:|:------------------|:----------------------------------------------------------------------|---------------------:|-----------------------:|--------------------:|------------------------:|-------:|
| S        |   0.990 |                   | RS 3M +70% · -1% vom Hoch (100 T) · Trend über 50T · Sektor RS +28%   |                0.113 |                  0.189 |               0.317 |                   0.387 |    100 |
| ULTA     |   0.970 |                   | RS 3M +26% · -1% vom Hoch (100 T) · Trend über 50T · Sektor RS +17%   |                0.061 |                  0.102 |               0.326 |                   0.399 |    100 |
| LULU     |   0.736 | Zahlen 2026-12-08 | RS 3M +8% · -20% vom Hoch (100 T) · Trend über 50T · Sektor RS +17%   |                0.090 |                  0.150 |               0.258 |                   0.392 |    100 |
| ADBE     |   0.327 | Zahlen 2026-12-09 | RS 3M -13% · -26% vom Hoch (100 T) · Trend unter 50T · Sektor RS +28% |                0.080 |                  0.134 |               0.278 |                   0.393 |    100 |
| GS       |   0.041 |                   | RS 3M -17% · -29% vom Hoch (100 T) · Trend unter 50T                  |                0.074 |                  0.124 |               0.139 |                   0.394 |    100 |
| NFLX     |   0.000 |                   | RS 3M -22% · -31% vom Hoch (100 T) · Trend unter 50T                  |                0.067 |                  0.112 |               0.236 |                   0.397 |    100 |

## Prognose-Labor (Analyst vs. Basisrate)

| id           | ticker   |   p_analyst |   p_basis | methode                                              |   be_p | status   | ziel   |   brier_analyst |   brier_basis |
|:-------------|:---------|------------:|----------:|:-----------------------------------------------------|-------:|:---------|:-------|----------------:|--------------:|
| D-20261205-1 | ULTA     |         nan |     0.340 | 32% empirisch (80 Fälle) + 68% Simulation ohne Drift |  0.400 | open     |        |             nan |           nan |
| D-20261205-2 | S        |         nan |     0.362 | 32% empirisch (80 Fälle) + 68% Simulation ohne Drift |  0.392 | open     |        |             nan |           nan |

## Insider (SEC Form 4, 90 Tage; Käufe = Code P)

| ticker   |   kaeufe |   kaeufer |   kauf_usd |   verkaeufe |   verkauf_usd | cluster   | ceo_cfo_kauf   | letzter_kauf   | opportunistisch   |
|:---------|---------:|----------:|-----------:|------------:|--------------:|:----------|:---------------|:---------------|:------------------|
| UBER     |        3 |         2 | 15,314,016 |           3 |     4,491,121 | True      | True           | 2026-09-10     | True              |
| BA       |        3 |         3 |  2,008,915 |           1 |       523,666 | True      | False          | 2026-11-18     | True              |
| CAT      |        2 |         2 |    829,025 |           0 |             0 | True      | False          | 2026-11-13     | True              |
| HOOD     |        2 |         1 | 14,996,970 |          37 |   124,152,635 | False     | False          | 2026-11-30     | True              |
| INTC     |        1 |         1 |  9,709,680 |           0 |             0 | False     | True           | 2026-11-04     | True              |
| ORCL     |        1 |         1 |  3,483,800 |           3 |     5,342,123 | False     | False          | 2026-10-01     | True              |
| CRM      |        1 |         1 |    999,451 |           0 |             0 | False     | False          | 2026-09-21     | True              |
| TJX      |        1 |         1 |    199,823 |           0 |             0 | False     | False          | 2026-11-20     | True              |
| AAPL     |        0 |         0 |          0 |          37 |   169,232,995 | False     | False          |                | True              |
| ABBV     |        0 |         0 |          0 |           1 |    11,925,738 | False     | False          |                | True              |
| ADBE     |        0 |         0 |          0 |          12 |    31,344,876 | False     | False          |                | True              |
| AMAT     |        0 |         0 |          0 |           2 |       859,807 | False     | False          |                | True              |
| AMD      |        0 |         0 |          0 |          71 |   111,814,259 | False     | False          |                | True              |
| AMZN     |        0 |         0 |          0 |          55 |    18,529,723 | False     | False          |                | True              |
| AVGO     |        0 |         0 |          0 |          16 |   250,006,184 | False     | False          |                | True              |
| BAC      |        0 |         0 |          0 |           0 |             0 | False     | False          |                | True              |
| BKNG     |        0 |         0 |          0 |          11 |     8,626,282 | False     | False          |                | True              |
| CMG      |        0 |         0 |          0 |           0 |             0 | False     | False          |                | True              |
| COP      |        0 |         0 |          0 |           4 |       807,171 | False     | False          |                | True              |
| COST     |        0 |         0 |          0 |           5 |     5,607,022 | False     | False          |                | True              |
| CRWD     |        0 |         0 |          0 |         766 |   467,520,681 | False     | False          |                | True              |
| CVX      |        0 |         0 |          0 |           7 |    41,235,995 | False     | False          |                | True              |
| DDOG     |        0 |         0 |          0 |         136 |   125,534,004 | False     | False          |                | True              |
| DE       |        0 |         0 |          0 |           0 |             0 | False     | False          |                | True              |
| DECK     |        0 |         0 |          0 |           0 |             0 | False     | False          |                | True              |
| DIS      |        0 |         0 |          0 |          13 |    46,124,613 | False     | False          |                | True              |
| DOCU     |        0 |         0 |          0 |          24 |    10,922,384 | False     | False          |                | True              |
| GE       |        0 |         0 |          0 |           5 |     8,276,184 | False     | False          |                | True              |
| GEV      |        0 |         0 |          0 |           0 |             0 | False     | False          |                | True              |
| GOOGL    |        0 |         0 |          0 |           4 |       165,462 | False     | False          |                | True              |
| GS       |        0 |         0 |          0 |          11 |    11,624,259 | False     | False          |                | True              |
| HD       |        0 |         0 |          0 |           5 |    12,109,512 | False     | False          |                | True              |
| INTU     |        0 |         0 |          0 |           2 |       122,636 | False     | False          |                | True              |
| ISRG     |        0 |         0 |          0 |          24 |    20,245,290 | False     | False          |                | True              |
| JNJ      |        0 |         0 |          0 |           1 |     3,717,546 | False     | False          |                | True              |
| JPM      |        0 |         0 |          0 |           1 |       882,026 | False     | False          |                | True              |
| LLY      |        0 |         0 |          0 |           1 |     7,012,600 | False     | False          |                | True              |
| LOW      |        0 |         0 |          0 |           0 |             0 | False     | False          |                | True              |
| LRCX     |        0 |         0 |          0 |           5 |    19,891,956 | False     | False          |                | True              |
| LULU     |        0 |         0 |          0 |           0 |             0 | False     | False          |                | True              |
| MA       |        0 |         0 |          0 |           6 |     8,653,167 | False     | False          |                | True              |
| MCD      |        0 |         0 |          0 |           2 |       417,180 | False     | False          |                | True              |
| META     |        0 |         0 |          0 |         116 |   120,145,358 | False     | False          |                | True              |
| MRVL     |        0 |         0 |          0 |           8 |    11,701,913 | False     | False          |                | True              |
| MS       |        0 |         0 |          0 |           1 |       454,348 | False     | False          |                | True              |
| MSFT     |        0 |         0 |          0 |          12 |    31,380,781 | False     | False          |                | True              |
| MU       |        0 |         0 |          0 |          31 |    31,573,676 | False     | False          |                | True              |
| NFLX     |        0 |         0 |          0 |          10 |     5,843,554 | False     | False          |                | True              |
| NKE      |        0 |         0 |          0 |           3 |       371,239 | False     | False          |                | True              |
| NOW      |        0 |         0 |          0 |           3 |       425,223 | False     | False          |                | True              |
| NVDA     |        0 |         0 |          0 |          27 |   554,761,909 | False     | False          |                | True              |
| PANW     |        0 |         0 |          0 |          87 |    79,068,267 | False     | False          |                | True              |
| PYPL     |        0 |         0 |          0 |          13 |     1,292,650 | False     | False          |                | True              |
| QCOM     |        0 |         0 |          0 |          33 |     6,507,198 | False     | False          |                | True              |
| S        |        0 |         0 |          0 |          18 |    22,391,565 | False     | False          |                | True              |
| SBUX     |        0 |         0 |          0 |           4 |       694,874 | False     | False          |                | True              |
| SNOW     |        0 |         0 |          0 |         116 |   478,806,524 | False     | False          |                | True              |
| SPOT     |        0 |         0 |          0 |          41 |    41,062,030 | False     | False          |                | True              |
| TGT      |        0 |         0 |          0 |           3 |    11,550,995 | False     | False          |                | True              |
| TSLA     |        0 |         0 |          0 |           1 |       938,419 | False     | False          |                | True              |
| ULTA     |        0 |         0 |          0 |           2 |     1,414,153 | False     | False          |                | True              |
| UNH      |        0 |         0 |          0 |           0 |             0 | False     | False          |                | True              |
| V        |        0 |         0 |          0 |          19 |    53,935,687 | False     | False          |                | True              |
| VRTX     |        0 |         0 |          0 |           6 |    20,053,805 | False     | False          |                | True              |
| WMT      |        0 |         0 |          0 |          23 |    35,808,360 | False     | False          |                | True              |
| XOM      |        0 |         0 |          0 |           0 |             0 | False     | False          |                | True              |
| ZS       |        0 |         0 |          0 |          48 |    12,383,162 | False     | False          |                | True              |
