# Vertiefte Auswertung (Verlauf, Zerlegung, statistische Sicherheit, Marktlage)

Stand: 12.12.2026 12:22 · Ergänzt `docs/desk/auswertung.md`; die Annahme-Regel bleibt allein maßgeblich.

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

- Einträge 7, abgeschlossen 1
- Bootstrap ab 3 abgeschlossenen Fällen
- Für den Nachweis von +0,5 % Ø-Überrendite (95 % Sicherheit, 80 % Trennschärfe) nötig: **≈ 891 Ideen** (Streuung 6.0%, Annahme bis 5 Fälle vorliegen).

Verlauf (MAE/MFE):

| id           | ticker   | grund    |    net |    mae |   mfe |   stop_verbraucht |   ziel_erreicht_anteil |   tage |
|:-------------|:---------|:---------|-------:|-------:|------:|------------------:|-----------------------:|-------:|
| X-20261208-1 | TGT      | stop_gap | -0.072 | -0.076 | 0.002 |             1.186 |                  0.020 |      3 |

Ø verbrauchter Stop-Abstand 119%; Ø erreichter Ziel-Anteil 2%.

Zerlegung Markt/Alpha:

| id           | ticker   |   beta |    spy |   markt_anteil |    net |   alpha |
|:-------------|:---------|-------:|-------:|---------------:|-------:|--------:|
| X-20261208-1 | TGT      |  0.258 | -0.027 |         -0.007 | -0.072 |  -0.065 |

Ø Alpha -6.49% · Ø Marktanteil -0.69%

Nach Quant-Ampel am Einstiegstag:

| ampel   |   count |    mean |
|:--------|--------:|--------:|
| gelb    |       1 | -0.0718 |

## Radar-Protokoll

- Einträge 17, abgeschlossen 2
- Bootstrap ab 3 abgeschlossenen Fällen
- Für den Nachweis von +0,5 % Ø-Überrendite (95 % Sicherheit, 80 % Trennschärfe) nötig: **≈ 891 Ideen** (Streuung 6.0%, Annahme bis 5 Fälle vorliegen).

Verlauf (MAE/MFE):

| id           | ticker   | grund    |    net |    mae |   mfe |   stop_verbraucht |   ziel_erreicht_anteil |   tage |
|:-------------|:---------|:---------|-------:|-------:|------:|------------------:|-----------------------:|-------:|
| R-20261206-2 | ULTA     | stop     | -0.065 | -0.065 | 0.019 |             1.072 |                  0.182 |      4 |
| R-20261208-3 | TGT      | stop_gap | -0.072 | -0.076 | 0.002 |             1.186 |                  0.020 |      3 |

Ø verbrauchter Stop-Abstand 113%; Ø erreichter Ziel-Anteil 10%.

Zerlegung Markt/Alpha:

| id           | ticker   |   beta |    spy |   markt_anteil |    net |   alpha |
|:-------------|:---------|-------:|-------:|---------------:|-------:|--------:|
| R-20261206-2 | ULTA     |  0.400 | -0.029 |         -0.012 | -0.065 |  -0.053 |
| R-20261208-3 | TGT      |  0.258 | -0.027 |         -0.007 | -0.072 |  -0.065 |

Ø Alpha -5.91% · Ø Marktanteil -0.93%

Nach Quant-Ampel am Einstiegstag:

| ampel   |   count |    mean |
|:--------|--------:|--------:|
| gelb    |       2 | -0.0684 |

## Merkmals-Labor (Schnappschüsse → Überrendite 20 Handelstage)

6 Schnappschuss-Tage gespeichert, noch keiner reif (braucht 20 Handelstage Zukunft und Kurse für ≥ 8 Ticker). Erste Auswertung frühestens Anfang Januar 2027.

