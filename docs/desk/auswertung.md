# Analyst-Desk – Auswertung

Stand: 14.12.2026 13:57

- ideen: 2
- abgeschlossen: 1
- offen: 1
- ohne_kurse: 0
- treffer: 0.0000
- pf: 0.0000
- avg_net: -0.0640
- avg_excess: -0.0345
- t_excess: nan
- placebo_avg: -0.0071
- placebo_rang: 0.0000
- long_n: 1
- long_avg_excess: -0.0345
- long_treffer: 0.0000

**Urteil:** Zu früh für ein Urteil (1/40 abgeschlossene Ideen, Mindestdauer 8 Wochen).

| id           | ticker   | markt   | category   | direction   |   conviction | status   | entry      | exit       | reason   |     net |         spy |      excess |   cost |
|:-------------|:---------|:--------|:-----------|:------------|-------------:|:---------|:-----------|:-----------|:---------|--------:|------------:|------------:|-------:|
| D-20261205-1 | ULTA     | US      | earnings   | long        |            2 | closed   | 2026-12-07 | 2026-12-10 | stop     |  -0.064 |  -0.0294678 |  -0.0345322 |  0.004 |
| D-20261205-2 | S        | US      | earnings   | long        |            2 | open     | 2026-12-07 |            |          | nan     | nan         | nan         |  0.004 |

Nach markt:

| markt   |   count |   mean |
|:--------|--------:|-------:|
| US      |       1 | -0.064 |

Nach category:

| category   |   count |   mean |
|:-----------|--------:|-------:|
| earnings   |       1 | -0.064 |

Nach conviction:

|   conviction |   count |   mean |
|-------------:|--------:|-------:|
|            2 |       1 | -0.064 |

## Offene Ideen zum letzten Schluss (Anzeige, nicht Teil der Annahme-Regel)

| id           | ticker   | status   | direction   | entry      |   entry_px | last_date   |   last_close |   unreal_net |   stop_px |   ziel_px |   zum_stop |   zum_ziel |   tage |   rest |    atr |   stop_atr |   ziel_atr | hinweis   |
|:-------------|:---------|:---------|:------------|:-----------|-----------:|:------------|-------------:|-------------:|----------:|----------:|-----------:|-----------:|-------:|-------:|-------:|-----------:|-----------:|:----------|
| D-20261205-2 | S        | offen    | long        | 2026-12-07 |    32.0000 | 2026-12-11  |      31.0700 |      -0.0331 |   29.1200 |   36.8000 |     0.0670 |     0.1844 |      5 |     15 | 1.7090 |     1.1400 |     3.3500 |           |

## Depot-Simulation 10.000 € (0,75 % Risiko je Idee, max. 15 % je Position)

- depot_start: 10,000.00
- depot_ende: 9,920.52
- gewinn_eur: -79.48
- max_drawdown_pct: -0.01
- o_positionsgroesse_eur: 1,250.00

## Kalibrierung (Brier-Score; kleiner = besser, Vergleich: naive Prognose = Zielquote)

- prognosen: 0

## Schattenbuch (verworfene Kandidaten – zeigt, ob die Auswahl Wert hat)

- ideen: 9
- abgeschlossen: 1
- offen: 8
- ohne_kurse: 0
- treffer: 0.0000
- pf: 0.0000
- avg_net: -0.0718
- avg_excess: -0.0451
- t_excess: nan
- placebo_avg: 0.0292
- placebo_rang: 0.0000
- long_n: 1
- long_avg_excess: -0.0451
- long_treffer: 0.0000

| id           | ticker   | markt   | category   | direction   |   conviction | status   | entry      | exit       | reason   |         net |         spy |      excess |   cost |
|:-------------|:---------|:--------|:-----------|:------------|-------------:|:---------|:-----------|:-----------|:---------|------------:|------------:|------------:|-------:|
| X-20261207-1 | LLY      | US      | other      | long        |            1 | open     | 2026-12-08 |            |          | nan         | nan         | nan         |  0.004 |
| X-20261207-2 | HOOD     | US      | flow       | long        |            1 | open     | 2026-12-08 |            |          | nan         | nan         | nan         |  0.004 |
| X-20261207-3 | ABBV     | US      | other      | long        |            1 | open     | 2026-12-08 |            |          | nan         | nan         | nan         |  0.004 |
| X-20261208-1 | TGT      | US      | other      | long        |            1 | closed   | 2026-12-08 | 2026-12-10 | stop_gap |  -0.0717823 |  -0.0266882 |  -0.0450941 |  0.004 |
| X-20261209-1 | AVGO     | US      | earnings   | long        |            1 | open     | 2026-12-10 |            |          | nan         | nan         | nan         |  0.004 |
| X-20261210-1 | DIS      | US      | other      | long        |            1 | open     | 2026-12-10 |            |          | nan         | nan         | nan         |  0.004 |
| X-20261210-2 | COST     | US      | earnings   | long        |            1 | open     | 2026-12-11 |            |          | nan         | nan         | nan         |  0.004 |
| X-20261214-1 | BAYN.DE  | XETRA   | other      | long        |            1 | open     |            |            |          | nan         | nan         | nan         |  0.004 |
| X-20261214-2 | SPOT     | US      | other      | long        |            1 | open     |            |            |          | nan         | nan         | nan         |  0.004 |

Ideen minus Schatten (Ø netto): +0.0078

## Radar-Protokoll (Quant-Vorauswahl ohne Analysten – zählt nicht für die Annahme-Regel)

- ideen: 22
- abgeschlossen: 2
- offen: 20
- ohne_kurse: 0
- treffer: 0.0000
- pf: 0.0000
- avg_net: -0.0684
- avg_excess: -0.0403
- t_excess: nan
- placebo_avg: 0.0018
- placebo_rang: 0.0000
- long_n: 2
- long_avg_excess: -0.0403
- long_treffer: 0.0000

| id           | ticker   | markt   | category   | direction   |   conviction | status   | entry      | exit       | reason   |         net |         spy |      excess |   cost |
|:-------------|:---------|:--------|:-----------|:------------|-------------:|:---------|:-----------|:-----------|:---------|------------:|------------:|------------:|-------:|
| R-20261206-1 | S        | US      | other      | long        |            1 | open     | 2026-12-07 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261206-2 | ULTA     | US      | other      | long        |            1 | closed   | 2026-12-07 | 2026-12-10 | stop     |  -0.065     |  -0.0294678 |  -0.0355322 |  0.004 |
| R-20261208-1 | LLY      | US      | other      | long        |            1 | open     | 2026-12-08 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261208-2 | ABBV     | US      | other      | long        |            1 | open     | 2026-12-08 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261208-3 | TGT      | US      | other      | long        |            1 | closed   | 2026-12-08 | 2026-12-10 | stop_gap |  -0.0717823 |  -0.0266882 |  -0.0450941 |  0.004 |
| R-20261208-4 | DIS      | US      | other      | long        |            1 | open     | 2026-12-08 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261208-5 | SPOT     | US      | other      | long        |            1 | open     | 2026-12-08 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261210-1 | CMG      | US      | other      | long        |            1 | open     | 2026-12-10 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261210-2 | WMT      | US      | other      | long        |            1 | open     | 2026-12-10 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261210-3 | SBUX     | US      | other      | long        |            1 | open     | 2026-12-10 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261210-4 | VRTX     | US      | other      | long        |            1 | open     | 2026-12-10 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261210-5 | HD       | US      | other      | long        |            1 | open     | 2026-12-10 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261211-1 | OR.PA    | EU      | other      | long        |            1 | open     |            |            |          | nan         | nan         | nan         |  0.004 |
| R-20261211-2 | SAN.PA   | EU      | other      | long        |            1 | open     |            |            |          | nan         | nan         | nan         |  0.004 |
| R-20261211-3 | COST     | US      | other      | long        |            1 | open     | 2026-12-11 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261211-4 | V        | US      | other      | long        |            1 | open     | 2026-12-11 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261211-5 | MA       | US      | other      | long        |            1 | open     | 2026-12-11 |            |          | nan         | nan         | nan         |  0.004 |
| R-20261214-1 | CON.DE   | XETRA   | other      | long        |            1 | open     |            |            |          | nan         | nan         | nan         |  0.004 |
| R-20261214-2 | BAYN.DE  | XETRA   | other      | long        |            1 | open     |            |            |          | nan         | nan         | nan         |  0.004 |
| R-20261214-3 | MCD      | US      | other      | long        |            1 | open     |            |            |          | nan         | nan         | nan         |  0.004 |
| R-20261214-4 | GE       | US      | other      | long        |            1 | open     |            |            |          | nan         | nan         | nan         |  0.004 |
| R-20261214-5 | PANW     | US      | other      | long        |            1 | open     |            |            |          | nan         | nan         | nan         |  0.004 |

Ideen minus Radar (Ø netto): +0.0044

## FOMC-/CPI-Folgetag-Messung (nur Messung, Urteil nach 40 Fällen)

Fälle: 2 (abgeschlossen 0)
- Schatten X-20261209-1 AVGO: Einstieg 2026-12-10 (CPI) · Termintag – · Folgetag – · laufend
- Schatten X-20261210-1 DIS: Einstieg 2026-12-10 (CPI) · Termintag – · Folgetag – · laufend

## B9-Vorwärtsmessung (Zahlen-Reaktion ≥ 2 ATR, nur Messung, Urteil nach 40 Fällen)

Fälle 0 · abgeschlossen 0
