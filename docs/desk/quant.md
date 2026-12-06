# Quant-Werkbank (Information für das Team – keine Ideen, keine Regeländerung)

Stand: 06.12.2026 18:43

## Makro-Regime (FRED + SPY): **gelb**

- gelb: VIX 18.5 (< 18 ruhig, ≥ 25 Stress) (Stand 2026-12-03)
- grün: HY-Aufschlag 3.48 %, 1 Monat +0.08 Pp. (Stand 2026-12-03)
- gelb: 10J–2J +0.22 Pp. (Stand 2026-12-04)
- grün: 10J 5.08 %, 1 Monat +0.13 Pp. (schneller Anstieg belastet Aktien) (Stand 2026-12-03)
- gelb: Dollar 1 Monat +1.8% (Stand 2026-11-27)
- gelb: SPY 728.08 vs. 50T 753.89 / 200T 734.65 (Stand 2026-12-04)

## Kandidaten-Radar (Quant-Vorauswahl für die Analysten)

| ticker   |   score | sperre   | begruendung                                          |   vorschlag_stop_pct |   vorschlag_target_pct |   vorschlag_p_basis |   vorschlag_breakeven_p |   tage |
|:---------|--------:|:---------|:-----------------------------------------------------|---------------------:|-----------------------:|--------------------:|------------------------:|-------:|
| S        |   0.986 |          | RS 3M +70% · -1% vom Hoch (100 T) · Trend über 50T   |                0.113 |                  0.189 |               0.317 |                   0.387 |    100 |
| ULTA     |   0.984 |          | RS 3M +26% · -1% vom Hoch (100 T) · Trend über 50T   |                0.061 |                  0.102 |               0.326 |                   0.399 |    100 |
| GS       |   0.041 |          | RS 3M -17% · -29% vom Hoch (100 T) · Trend unter 50T |                0.074 |                  0.124 |               0.139 |                   0.394 |    100 |
| NFLX     |   0.000 |          | RS 3M -22% · -31% vom Hoch (100 T) · Trend unter 50T |                0.067 |                  0.112 |               0.236 |                   0.397 |    100 |

## Prognose-Labor (Analyst vs. Basisrate)

| id           | ticker   |   p_analyst |   p_basis | methode                                              |   be_p | status   | ziel   |   brier_analyst |   brier_basis |
|:-------------|:---------|------------:|----------:|:-----------------------------------------------------|-------:|:---------|:-------|----------------:|--------------:|
| D-20261205-1 | ULTA     |         nan |     0.340 | 32% empirisch (80 Fälle) + 68% Simulation ohne Drift |  0.400 | open     |        |             nan |           nan |
| D-20261205-2 | S        |         nan |     0.362 | 32% empirisch (80 Fälle) + 68% Simulation ohne Drift |  0.392 | open     |        |             nan |           nan |

## Insider (SEC Form 4, 90 Tage; Käufe = Code P)

| ticker   |   kaeufe |   kaeufer |   kauf_usd |   verkaeufe |   verkauf_usd | cluster   | ceo_cfo_kauf   | letzter_kauf   |
|:---------|---------:|----------:|-----------:|------------:|--------------:|:----------|:---------------|:---------------|
| UBER     |        3 |         2 | 15,314,016 |           3 |     4,491,121 | True      | True           | 2026-09-10     |
| BA       |        3 |         3 |  2,008,915 |           1 |       523,666 | True      | False          | 2026-11-18     |
| CAT      |        2 |         2 |    829,025 |           0 |             0 | True      | False          | 2026-11-13     |
| HOOD     |        2 |         1 | 14,996,970 |          37 |   124,152,635 | False     | False          | 2026-11-30     |
| INTC     |        1 |         1 |  9,709,680 |           0 |             0 | False     | True           | 2026-11-04     |
| ORCL     |        1 |         1 |  3,483,800 |           3 |     5,342,123 | False     | False          | 2026-10-01     |
| CRM      |        1 |         1 |    999,451 |           0 |             0 | False     | False          | 2026-09-21     |
| TJX      |        1 |         1 |    199,823 |           0 |             0 | False     | False          | 2026-11-20     |
| AAPL     |        0 |         0 |          0 |          37 |   169,232,995 | False     | False          |                |
| ABBV     |        0 |         0 |          0 |           1 |    11,925,738 | False     | False          |                |
| ADBE     |        0 |         0 |          0 |          12 |    31,344,876 | False     | False          |                |
| AMAT     |        0 |         0 |          0 |           2 |       859,807 | False     | False          |                |
| AMD      |        0 |         0 |          0 |          71 |   111,814,259 | False     | False          |                |
| AMZN     |        0 |         0 |          0 |          55 |    18,529,723 | False     | False          |                |
| AVGO     |        0 |         0 |          0 |          16 |   250,006,184 | False     | False          |                |
| BAC      |        0 |         0 |          0 |           0 |             0 | False     | False          |                |
| BKNG     |        0 |         0 |          0 |          11 |     8,626,282 | False     | False          |                |
| CMG      |        0 |         0 |          0 |           0 |             0 | False     | False          |                |
| COP      |        0 |         0 |          0 |           4 |       807,171 | False     | False          |                |
| COST     |        0 |         0 |          0 |           5 |     5,607,022 | False     | False          |                |
| CRWD     |        0 |         0 |          0 |         766 |   467,520,681 | False     | False          |                |
| CVX      |        0 |         0 |          0 |           7 |    41,235,995 | False     | False          |                |
| DDOG     |        0 |         0 |          0 |         136 |   125,534,004 | False     | False          |                |
| DE       |        0 |         0 |          0 |           0 |             0 | False     | False          |                |
| DECK     |        0 |         0 |          0 |           0 |             0 | False     | False          |                |
| DIS      |        0 |         0 |          0 |          13 |    46,124,613 | False     | False          |                |
| DOCU     |        0 |         0 |          0 |          24 |    10,922,384 | False     | False          |                |
| GE       |        0 |         0 |          0 |           5 |     8,276,184 | False     | False          |                |
| GEV      |        0 |         0 |          0 |           0 |             0 | False     | False          |                |
| GOOGL    |        0 |         0 |          0 |           4 |       165,462 | False     | False          |                |
| GS       |        0 |         0 |          0 |          11 |    11,624,259 | False     | False          |                |
| HD       |        0 |         0 |          0 |           5 |    12,109,512 | False     | False          |                |
| INTU     |        0 |         0 |          0 |           2 |       122,636 | False     | False          |                |
| ISRG     |        0 |         0 |          0 |          24 |    20,245,290 | False     | False          |                |
| JNJ      |        0 |         0 |          0 |           1 |     3,717,546 | False     | False          |                |
| JPM      |        0 |         0 |          0 |           1 |       882,026 | False     | False          |                |
| LLY      |        0 |         0 |          0 |           1 |     7,012,600 | False     | False          |                |
| LOW      |        0 |         0 |          0 |           0 |             0 | False     | False          |                |
| LRCX     |        0 |         0 |          0 |           5 |    19,891,956 | False     | False          |                |
| LULU     |        0 |         0 |          0 |           0 |             0 | False     | False          |                |
| MA       |        0 |         0 |          0 |           6 |     8,653,167 | False     | False          |                |
| MCD      |        0 |         0 |          0 |           2 |       417,180 | False     | False          |                |
| META     |        0 |         0 |          0 |         116 |   120,145,358 | False     | False          |                |
| MRVL     |        0 |         0 |          0 |           8 |    11,701,913 | False     | False          |                |
| MS       |        0 |         0 |          0 |           1 |       454,348 | False     | False          |                |
| MSFT     |        0 |         0 |          0 |          12 |    31,380,781 | False     | False          |                |
| MU       |        0 |         0 |          0 |          31 |    31,573,676 | False     | False          |                |
| NFLX     |        0 |         0 |          0 |          10 |     5,843,554 | False     | False          |                |
| NKE      |        0 |         0 |          0 |           3 |       371,239 | False     | False          |                |
| NOW      |        0 |         0 |          0 |           3 |       425,223 | False     | False          |                |
| NVDA     |        0 |         0 |          0 |          27 |   554,761,909 | False     | False          |                |
| PANW     |        0 |         0 |          0 |          87 |    79,068,267 | False     | False          |                |
| PYPL     |        0 |         0 |          0 |          13 |     1,292,650 | False     | False          |                |
| QCOM     |        0 |         0 |          0 |          33 |     6,507,198 | False     | False          |                |
| S        |        0 |         0 |          0 |          18 |    22,391,565 | False     | False          |                |
| SBUX     |        0 |         0 |          0 |           4 |       694,874 | False     | False          |                |
| SNOW     |        0 |         0 |          0 |         116 |   478,806,524 | False     | False          |                |
| SPOT     |        0 |         0 |          0 |          41 |    41,062,030 | False     | False          |                |
| TGT      |        0 |         0 |          0 |           3 |    11,550,995 | False     | False          |                |
| TSLA     |        0 |         0 |          0 |           1 |       938,419 | False     | False          |                |
| ULTA     |        0 |         0 |          0 |           2 |     1,414,153 | False     | False          |                |
| UNH      |        0 |         0 |          0 |           0 |             0 | False     | False          |                |
| V        |        0 |         0 |          0 |          19 |    53,935,687 | False     | False          |                |
| VRTX     |        0 |         0 |          0 |           6 |    20,053,805 | False     | False          |                |
| WMT      |        0 |         0 |          0 |          23 |    35,808,360 | False     | False          |                |
| XOM      |        0 |         0 |          0 |           0 |             0 | False     | False          |                |
| ZS       |        0 |         0 |          0 |          48 |    12,383,162 | False     | False          |                |
