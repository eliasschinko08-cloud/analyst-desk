# Prüfung des Pressemitteilungs-Lesers (tools/desk_8k.py)

Stand 18.12.2026. Vergleich der jüngsten gelesenen Ergebnis-Pressemitteilung je Wert mit den
strukturierten SEC-XBRL-Zahlen desselben Quartals (tools/desk_sources, `data/desk/fundamentals.csv`).
Toleranz: Umsatz J/J ± 1,5 Prozentpunkte, verwässertes EPS ± 0,02 $ bzw. ± 2 %.

| | Ergebnis |
|---|---|
| Vergleichbare Werte | 109 |
| Umsatz J/J übereinstimmend | 42 von 64 (66 %) |
| Umsatz nicht gelesen (XBRL hat ihn) | 45 |
| EPS übereinstimmend | 33 von 42 (79 %) |
| EPS nicht gelesen (XBRL hat ihn) | 57 |

**Folgerung:** Der Textmuster-Leser trifft beim EPS meist, wenn er einen Wert findet, liest ihn aber oft nicht. Beim Umsatz
greift er manchmal eine Sparte (Cloud, vergleichbare Flächen) statt des Gesamtumsatzes. Auch XBRL ist nicht fehlerfrei
(einzelne Quartalswerte werden aus Jahreszahlen abgeleitet). Deshalb zeigt die App Umsatz und EPS **vorrangig aus SEC XBRL**;
aus der Pressemitteilung kommen das **Prognose-Signal** und die Kernsätze (mit Link zur Quelle). Vor jeder Verwendung im
Urteil die Quelle öffnen.

## Abweichungen (29)

| ticker   | quartal_ende   |   pm_umsatz |   xbrl_umsatz |   pm_eps |   xbrl_eps |
|:---------|:---------------|------------:|--------------:|---------:|-----------:|
| APH      | 2026-09-30     |        65   |         65.14 |     0.81 |       0.79 |
| CDNS     | 2026-09-30     |        18   |         21.99 |     1.63 |       1.05 |
| COHR     | 2026-09-30     |        50   |         49.89 |     2.37 |       1.9  |
| CRCL     | 2026-09-30     |        17   |        626.78 |   nan    |       0.84 |
| CRM      | 2026-10-31     |         8   |         13.36 |   nan    |       2.47 |
| CVX      | 2026-09-30     |        -9   |         35.43 |   nan    |       5.06 |
| DIS      | 2026-10-03     |         8   |         15.5  |     1.51 |     nan    |
| GE       | 2026-09-30     |        20   |         15.9  |   nan    |       2.2  |
| GOOGL    | 2026-09-30     |        25   |         24.65 |     0.55 |       2.12 |
| HD       | 2026-11-01     |         2.2 |          4.95 |     3.72 |       3.72 |
| HPE      | 2026-10-31     |        68.6 |         50.29 |     0.42 |     nan    |
| JNJ      | 2026-09-27     |         7.9 |          5.86 |   nan    |       0.09 |
| LITE     | 2026-09-26     |       nan   |        136.53 |     1.57 |       3.54 |
| MCD      | 2026-09-30     |         4   |          1.12 |   nan    |       3.51 |
| MS       | 2026-09-30     |         2   |         11.6  |     3.03 |       3.03 |
| NET      | 2026-09-30     |        39   |         39.23 |     0.38 |      -0.1  |
| PLTR     | 2026-09-30     |       148   |         95.87 |   nan    |       0.44 |
| SBUX     | 2026-09-27     |         7.2 |         -4.47 |   nan    |     nan    |
| SNDK     | 2026-10-02     |        23   |        377.95 |    52.6  |      52.6  |
| SNOW     | 2026-10-31     |       126   |         43.08 |   nan    |      -0.65 |
| SNPS     | 2026-07-31     |       nan   |         42.37 |     3.91 |       2.84 |
| SOFI     | 2026-09-30     |        44   |          4.21 |     0.18 |       0.18 |
| STX      | 2026-10-02     |       nan   |         61.01 |     9.2  |       7.59 |
| TGT      | 2026-10-31     |         5.6 |          7.11 |    10.65 |       2.65 |
| TJX      | 2026-10-31     |         4   |          5.52 |     1.39 |       1.39 |
| TXN      | 2026-09-30     |        11   |         27.69 |   nan    |       2.62 |
| UNH      | 2026-09-30     |       -10   |         -0.41 |   nan    |       4.56 |
| V        | 2026-09-30     |        15   |         13.19 |   nan    |     nan    |
| VRTX     | 2026-09-30     |        10   |         11.85 |   nan    |       2.56 |
