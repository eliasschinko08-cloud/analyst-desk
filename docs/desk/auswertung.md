# Analyst-Desk – Auswertung

Stand: 18.12.2026 23:11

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
| D-20261205-2 | S        | offen    | long        | 2026-12-07 |    32.0000 | 2026-12-17  |      32.0600 |      -0.0021 |   29.1200 |   36.8000 |     0.1010 |     0.1478 |      9 |     11 | 1.7173 |     1.7100 |     2.7600 |           |

## Depot-Simulation 10.000 € (0,75 % Risiko je Idee, max. 15 % je Position)

- depot_start: 10,000.00
- depot_ende: 9,920.52
- gewinn_eur: -79.48
- max_drawdown_pct: -0.01
- o_positionsgroesse_eur: 1,250.00

## Kalibrierung (Brier-Score; kleiner = besser, Vergleich: naive Prognose = Zielquote)

- prognosen: 0

## Schattenbuch (verworfene Kandidaten – zeigt, ob die Auswahl Wert hat)

- ideen: 15
- abgeschlossen: 7
- offen: 8
- ohne_kurse: 0
- treffer: 0.2857
- pf: 1.0187
- avg_net: 0.0007
- avg_excess: 0.0207
- t_excess: 0.6140
- placebo_avg: 0.0019
- placebo_rang: 0.4080
- long_n: 7
- long_avg_excess: 0.0207
- long_treffer: 0.2857

| id           | ticker   | markt   | category   | direction   |   conviction | status   | entry      | exit       | reason   |         net |          spy |      excess |   cost |
|:-------------|:---------|:--------|:-----------|:------------|-------------:|:---------|:-----------|:-----------|:---------|------------:|-------------:|------------:|-------:|
| X-20261207-1 | LLY      | US      | other      | long        |            1 | closed   | 2026-12-08 | 2026-12-15 | stop     |  -0.06      |  -0.0473443  |  -0.0126557 |  0.004 |
| X-20261207-2 | HOOD     | US      | flow       | long        |            1 | open     | 2026-12-08 |            |          | nan         | nan          | nan         |  0.004 |
| X-20261207-3 | ABBV     | US      | other      | long        |            1 | open     | 2026-12-08 |            |          | nan         | nan          | nan         |  0.004 |
| X-20261208-1 | TGT      | US      | other      | long        |            1 | closed   | 2026-12-08 | 2026-12-10 | stop_gap |  -0.0717823 |  -0.0266882  |  -0.0450941 |  0.004 |
| X-20261209-1 | AVGO     | US      | earnings   | long        |            1 | closed   | 2026-12-10 | 2026-12-17 | ziel     |   0.196     |   0.00164355 |   0.194356  |  0.004 |
| X-20261210-1 | DIS      | US      | other      | long        |            1 | closed   | 2026-12-10 | 2026-12-16 | stop     |  -0.046     |  -0.0303777  |  -0.0156223 |  0.004 |
| X-20261210-2 | COST     | US      | earnings   | long        |            1 | closed   | 2026-12-11 | 2026-12-14 | stop     |  -0.038     |  -0.00769734 |  -0.0303027 |  0.004 |
| X-20261214-1 | BAYN.DE  | XETRA   | other      | long        |            1 | closed   | 2026-12-14 | 2026-12-14 | ziel     |   0.088     |  -0.00214951 |   0.0901495 |  0.004 |
| X-20261214-2 | SPOT     | US      | other      | long        |            1 | closed   | 2026-12-14 | 2026-12-15 | stop     |  -0.063     |  -0.026825   |  -0.036175  |  0.004 |
| X-20261217-1 | CHYM     | US      | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| X-20261217-2 | G1A.DE   | XETRA   | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| X-20261217-3 | LLY      | US      | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| X-20261217-4 | PLTR     | US      | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| X-20261217-5 | ABI.BR   | EU      | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| X-20261217-6 | MRK.DE   | XETRA   | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |

Ideen minus Schatten (Ø netto): -0.0647

## Radar-Protokoll (Quant-Vorauswahl ohne Analysten – zählt nicht für die Annahme-Regel)

- ideen: 32
- abgeschlossen: 14
- offen: 18
- ohne_kurse: 0
- treffer: 0.0000
- pf: 0.0000
- avg_net: -0.0539
- avg_excess: -0.0285
- t_excess: -7.4558
- placebo_avg: 0.0041
- placebo_rang: 0.0000
- long_n: 14
- long_avg_excess: -0.0285
- long_treffer: 0.0000

| id           | ticker    | markt   | category   | direction   |   conviction | status   | entry      | exit       | reason   |         net |          spy |      excess |   cost |
|:-------------|:----------|:--------|:-----------|:------------|-------------:|:---------|:-----------|:-----------|:---------|------------:|-------------:|------------:|-------:|
| R-20261206-1 | S         | US      | other      | long        |            1 | open     | 2026-12-07 |            |          | nan         | nan          | nan         |  0.004 |
| R-20261206-2 | ULTA      | US      | other      | long        |            1 | closed   | 2026-12-07 | 2026-12-10 | stop     |  -0.065     |  -0.0294678  |  -0.0355322 |  0.004 |
| R-20261208-1 | LLY       | US      | other      | long        |            1 | closed   | 2026-12-08 | 2026-12-15 | stop     |  -0.06      |  -0.0473443  |  -0.0126557 |  0.004 |
| R-20261208-2 | ABBV      | US      | other      | long        |            1 | open     | 2026-12-08 |            |          | nan         | nan          | nan         |  0.004 |
| R-20261208-3 | TGT       | US      | other      | long        |            1 | closed   | 2026-12-08 | 2026-12-10 | stop_gap |  -0.0717823 |  -0.0266882  |  -0.0450941 |  0.004 |
| R-20261208-4 | DIS       | US      | other      | long        |            1 | closed   | 2026-12-08 | 2026-12-16 | stop     |  -0.057     |  -0.0368572  |  -0.0201428 |  0.004 |
| R-20261208-5 | SPOT      | US      | other      | long        |            1 | closed   | 2026-12-08 | 2026-12-15 | stop     |  -0.065     |  -0.0473443  |  -0.0176557 |  0.004 |
| R-20261210-1 | CMG       | US      | other      | long        |            1 | closed   | 2026-12-10 | 2026-12-14 | stop     |  -0.06      |  -0.0285949  |  -0.0314051 |  0.004 |
| R-20261210-2 | WMT       | US      | other      | long        |            1 | closed   | 2026-12-10 | 2026-12-16 | stop_gap |  -0.0502229 |  -0.0303777  |  -0.0198451 |  0.004 |
| R-20261210-3 | SBUX      | US      | other      | long        |            1 | closed   | 2026-12-10 | 2026-12-16 | stop     |  -0.053     |  -0.0303777  |  -0.0226223 |  0.004 |
| R-20261210-4 | VRTX      | US      | other      | long        |            1 | open     | 2026-12-10 |            |          | nan         | nan          | nan         |  0.004 |
| R-20261210-5 | HD        | US      | other      | long        |            1 | closed   | 2026-12-10 | 2026-12-15 | stop     |  -0.051     |  -0.0409354  |  -0.0100646 |  0.004 |
| R-20261211-1 | OR.PA     | EU      | other      | long        |            1 | closed   | 2026-12-14 | 2026-12-17 | stop     |  -0.034     |  -0.00874919 |  -0.0252508 |  0.004 |
| R-20261211-2 | SAN.PA    | EU      | other      | long        |            1 | open     | 2026-12-14 |            |          | nan         | nan          | nan         |  0.004 |
| R-20261211-3 | COST      | US      | other      | long        |            1 | closed   | 2026-12-11 | 2026-12-15 | stop     |  -0.04      |  -0.0203033  |  -0.0196967 |  0.004 |
| R-20261211-4 | V         | US      | other      | long        |            1 | open     | 2026-12-11 |            |          | nan         | nan          | nan         |  0.004 |
| R-20261211-5 | MA        | US      | other      | long        |            1 | closed   | 2026-12-11 | 2026-12-16 | stop     |  -0.043     |  -0.00951852 |  -0.0334815 |  0.004 |
| R-20261214-1 | CON.DE    | XETRA   | other      | long        |            1 | open     | 2026-12-15 |            |          | nan         | nan          | nan         |  0.004 |
| R-20261214-2 | BAYN.DE   | XETRA   | other      | long        |            1 | open     | 2026-12-15 |            |          | nan         | nan          | nan         |  0.004 |
| R-20261214-3 | MCD       | US      | other      | long        |            1 | closed   | 2026-12-14 | 2026-12-17 | stop_gap |  -0.0450696 |   0.0163805  |  -0.0614501 |  0.004 |
| R-20261214-4 | GE        | US      | other      | long        |            1 | closed   | 2026-12-14 | 2026-12-16 | stop     |  -0.06      |  -0.0161119  |  -0.0438881 |  0.004 |
| R-20261214-5 | PANW      | US      | other      | long        |            1 | open     | 2026-12-14 |            |          | nan         | nan          | nan         |  0.004 |
| R-20261217-1 | LONN.SW   | EUROPA  | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| R-20261217-2 | STMN.SW   | EUROPA  | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| R-20261217-3 | CARL-B.CO | EUROPA  | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| R-20261217-4 | ALC.SW    | EUROPA  | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| R-20261217-5 | MRK.DE    | XETRA   | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| R-20261218-1 | SOON.SW   | EUROPA  | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| R-20261218-2 | IMB.L     | EUROPA  | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| R-20261218-3 | SHL.DE    | XETRA   | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| R-20261218-4 | ITX.MC    | EU      | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |
| R-20261218-5 | HEN3.DE   | XETRA   | other      | long        |            1 | open     |            |            |          | nan         | nan          | nan         |  0.004 |

Ideen minus Radar (Ø netto): -0.0101

## FOMC-/CPI-Folgetag-Messung (nur Messung, Urteil nach 40 Fällen)

Fälle: 2 (abgeschlossen 1) · Ø Vorteil Folgetag -0.21% · Folgetag besser in 0%
- Schatten X-20261209-1 AVGO: Einstieg 2026-12-10 (CPI) · Termintag +19.60% · Folgetag – · laufend
- Schatten X-20261210-1 DIS: Einstieg 2026-12-10 (CPI) · Termintag -4.60% · Folgetag -4.81% · abgeschlossen

## B9-Vorwärtsmessung (Zahlen-Reaktion ≥ 2 ATR, nur Messung, Urteil nach 40 Fällen)

Fälle 0 · abgeschlossen 0
