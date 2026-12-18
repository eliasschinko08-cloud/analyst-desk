# Vertiefte Auswertung (Verlauf, Zerlegung, statistische Sicherheit, Marktlage)

Stand: 18.12.2026 23:11 · Ergänzt `docs/desk/auswertung.md`; die Annahme-Regel bleibt allein maßgeblich.

## Desk-Ideen

- Einträge 2, abgeschlossen 1
- Bootstrap ab 3 abgeschlossenen Fällen
- Für den Nachweis von +0,5 % Ø-Überrendite (95 % Sicherheit, 80 % Trennschärfe) nötig: **≈ 891 Ideen** (Streuung 6.0%, Annahme bis 5 Fälle vorliegen).

Verlauf (MAE/MFE):

| id           | ticker   | grund   |    net |    mae |   mfe |   stop_verbraucht |   ziel_erreicht_anteil |   tage |
|:-------------|:---------|:--------|-------:|-------:|------:|------------------:|-----------------------:|-------:|
| D-20261205-1 | ULTA     | stop    | -0.064 | -0.065 | 0.019 |             1.090 |                  0.185 |      4 |

Ø verbrauchter Stop-Abstand 109%; Ø erreichter Ziel-Anteil 19%.

Zerlegung Markt/Alpha:

| id           | ticker   |   beta |    spy |   markt_anteil |    net |   alpha |
|:-------------|:---------|-------:|-------:|---------------:|-------:|--------:|
| D-20261205-1 | ULTA     |  0.400 | -0.029 |         -0.012 | -0.064 |  -0.052 |

Ø Alpha -5.22% · Ø Marktanteil -1.18%

Nach Quant-Ampel am Einstiegstag:

| ampel   |   count |    mean |
|:--------|--------:|--------:|
| gelb    |       1 | -0.0640 |

## Schattenbuch

- Einträge 15, abgeschlossen 7
- Ø Überrendite +2.07%, 90-%-Bandbreite -2.78% … +7.27%, P(Ø > 0) 74%
- Für den Nachweis von +0,5 % Ø-Überrendite (95 % Sicherheit, 80 % Trennschärfe) nötig: **≈ 1962 Ideen** (Streuung 8.9%).

Verlauf (MAE/MFE):

| id           | ticker   | grund    |    net |    mae |   mfe |   stop_verbraucht |   ziel_erreicht_anteil |   tage |
|:-------------|:---------|:---------|-------:|-------:|------:|------------------:|-----------------------:|-------:|
| X-20261207-1 | LLY      | stop     | -0.060 | -0.062 | 0.015 |             1.105 |                  0.159 |      6 |
| X-20261208-1 | TGT      | stop_gap | -0.072 | -0.076 | 0.002 |             1.186 |                  0.020 |      3 |
| X-20261209-1 | AVGO     | ziel     |  0.196 | -0.006 | 0.203 |             0.048 |                  1.015 |      6 |
| X-20261210-1 | DIS      | stop     | -0.046 | -0.065 | 0.017 |             1.542 |                  0.242 |      5 |
| X-20261210-2 | COST     | stop     | -0.038 | -0.036 | 0.003 |             1.057 |                  0.058 |      2 |
| X-20261214-1 | BAYN.DE  | ziel     |  0.088 | -0.006 | 0.097 |             0.116 |                  1.054 |      1 |
| X-20261214-2 | SPOT     | stop     | -0.063 | -0.066 | 0.001 |             1.126 |                  0.013 |      2 |

Ø verbrauchter Stop-Abstand 88%; Ø erreichter Ziel-Anteil 37%.

Zerlegung Markt/Alpha:

| id           | ticker   |   beta |    spy |   markt_anteil |    net |   alpha |
|:-------------|:---------|-------:|-------:|---------------:|-------:|--------:|
| X-20261207-1 | LLY      |  0.069 | -0.047 |         -0.003 | -0.060 |  -0.057 |
| X-20261208-1 | TGT      |  0.258 | -0.027 |         -0.007 | -0.072 |  -0.065 |
| X-20261209-1 | AVGO     |  2.097 |  0.002 |          0.003 |  0.196 |   0.193 |
| X-20261210-1 | DIS      |  0.285 | -0.030 |         -0.009 | -0.046 |  -0.037 |
| X-20261210-2 | COST     | -0.160 | -0.008 |          0.001 | -0.038 |  -0.039 |
| X-20261214-2 | SPOT     | -0.005 | -0.027 |          0.000 | -0.063 |  -0.063 |

Ø Alpha -1.15% · Ø Marktanteil -0.23%

Nach Quant-Ampel am Einstiegstag:

| ampel   |   count |   mean |
|:--------|--------:|-------:|
| gelb    |       7 | 0.0007 |

## Radar-Protokoll

- Einträge 32, abgeschlossen 14
- Ø Überrendite -2.85%, 90-%-Bandbreite -3.47% … -2.27%, P(Ø > 0) 0%
- Für den Nachweis von +0,5 % Ø-Überrendite (95 % Sicherheit, 80 % Trennschärfe) nötig: **≈ 51 Ideen** (Streuung 1.4%).

Verlauf (MAE/MFE):

| id           | ticker   | grund    |    net |    mae |   mfe |   stop_verbraucht |   ziel_erreicht_anteil |   tage |
|:-------------|:---------|:---------|-------:|-------:|------:|------------------:|-----------------------:|-------:|
| R-20261206-2 | ULTA     | stop     | -0.065 | -0.065 | 0.019 |             1.072 |                  0.182 |      4 |
| R-20261208-1 | LLY      | stop     | -0.060 | -0.062 | 0.015 |             1.105 |                  0.159 |      6 |
| R-20261208-3 | TGT      | stop_gap | -0.072 | -0.076 | 0.002 |             1.186 |                  0.020 |      3 |
| R-20261208-4 | DIS      | stop     | -0.057 | -0.074 | 0.007 |             1.401 |                  0.075 |      7 |
| R-20261208-5 | SPOT     | stop     | -0.065 | -0.066 | 0.032 |             1.086 |                  0.312 |      6 |
| R-20261210-1 | CMG      | stop     | -0.060 | -0.087 | 0.020 |             1.545 |                  0.212 |      3 |
| R-20261210-2 | WMT      | stop_gap | -0.050 | -0.047 | 0.014 |             1.015 |                  0.178 |      5 |
| R-20261210-3 | SBUX     | stop     | -0.053 | -0.059 | 0.004 |             1.194 |                  0.046 |      5 |
| R-20261210-5 | HD       | stop     | -0.051 | -0.055 | 0.006 |             1.170 |                  0.082 |      4 |
| R-20261211-1 | OR.PA    | stop     | -0.034 | -0.034 | 0.012 |             1.127 |                  0.235 |      4 |
| R-20261211-3 | COST     | stop     | -0.040 | -0.054 | 0.003 |             1.501 |                  0.055 |      3 |
| R-20261211-5 | MA       | stop     | -0.043 | -0.042 | 0.013 |             1.069 |                  0.197 |      4 |
| R-20261214-3 | MCD      | stop_gap | -0.045 | -0.042 | 0.007 |             1.165 |                  0.119 |      4 |
| R-20261214-4 | GE       | stop     | -0.060 | -0.059 | 0.019 |             1.046 |                  0.198 |      3 |

Ø verbrauchter Stop-Abstand 119%; Ø erreichter Ziel-Anteil 15%.

Zerlegung Markt/Alpha:

| id           | ticker   |   beta |    spy |   markt_anteil |    net |   alpha |
|:-------------|:---------|-------:|-------:|---------------:|-------:|--------:|
| R-20261206-2 | ULTA     |  0.400 | -0.029 |         -0.012 | -0.065 |  -0.053 |
| R-20261208-1 | LLY      |  0.069 | -0.047 |         -0.003 | -0.060 |  -0.057 |
| R-20261208-3 | TGT      |  0.258 | -0.027 |         -0.007 | -0.072 |  -0.065 |
| R-20261208-4 | DIS      |  0.304 | -0.037 |         -0.011 | -0.057 |  -0.046 |
| R-20261208-5 | SPOT     |  0.006 | -0.047 |         -0.000 | -0.065 |  -0.065 |
| R-20261210-1 | CMG      |  0.126 | -0.029 |         -0.004 | -0.060 |  -0.056 |
| R-20261210-2 | WMT      | -0.058 | -0.030 |          0.002 | -0.050 |  -0.052 |
| R-20261210-3 | SBUX     |  0.446 | -0.030 |         -0.014 | -0.053 |  -0.039 |
| R-20261210-5 | HD       |  0.392 | -0.041 |         -0.016 | -0.051 |  -0.035 |
| R-20261211-3 | COST     | -0.160 | -0.020 |          0.003 | -0.040 |  -0.043 |
| R-20261211-5 | MA       |  0.291 | -0.010 |         -0.003 | -0.043 |  -0.040 |
| R-20261214-3 | MCD      |  0.005 |  0.016 |          0.000 | -0.045 |  -0.045 |
| R-20261214-4 | GE       |  0.979 | -0.016 |         -0.016 | -0.060 |  -0.044 |

Ø Alpha -4.93% · Ø Marktanteil -0.62%

Nach Quant-Ampel am Einstiegstag:

| ampel   |   count |    mean |
|:--------|--------:|--------:|
| gelb    |      14 | -0.0539 |

## Merkmals-Labor (Schnappschüsse → Überrendite 20 Handelstage)

10 Schnappschuss-Tage gespeichert, noch keiner reif (braucht 20 Handelstage Zukunft und Kurse für ≥ 8 Ticker). Erste Auswertung frühestens Anfang Januar 2027.

