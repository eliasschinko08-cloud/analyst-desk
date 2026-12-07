# Prüfung des Pressemitteilungs-Lesers (tools/desk_8k.py)

Stand 07.12.2026. Vergleich der jüngsten gelesenen Ergebnis-Pressemitteilung je Wert mit den
strukturierten SEC-XBRL-Zahlen desselben Quartals (tools/desk_sources, `data/desk/fundamentals.csv`).
Toleranz: Umsatz J/J ± 1,5 Prozentpunkte, verwässertes EPS ± 0,02 $ bzw. ± 2 %.

| | Ergebnis |
|---|---|
| Vergleichbare Werte | 64 |
| Umsatz J/J übereinstimmend | 27 von 43 (63 %) |
| Umsatz nicht gelesen (XBRL hat ihn) | 21 |
| EPS übereinstimmend | 23 von 25 (92 %) |
| EPS nicht gelesen (XBRL hat ihn) | 32 |

**Folgerung:** Der Textmuster-Leser trifft beim EPS meist, wenn er einen Wert findet, liest ihn aber oft nicht. Beim Umsatz
greift er manchmal eine Sparte (Cloud, vergleichbare Flächen) statt des Gesamtumsatzes. Auch XBRL ist nicht fehlerfrei
(einzelne Quartalswerte werden aus Jahreszahlen abgeleitet). Deshalb zeigt die App Umsatz und EPS **vorrangig aus SEC XBRL**;
aus der Pressemitteilung kommen das **Prognose-Signal** und die Kernsätze (mit Link zur Quelle). Vor jeder Verwendung im
Urteil die Quelle öffnen.

## Abweichungen (17)

| ticker   | quartal_ende   |   pm_umsatz |   xbrl_umsatz |   pm_eps |   xbrl_eps |
|:---------|:---------------|------------:|--------------:|---------:|-----------:|
| CRM      | 2026-10-31     |         8   |         13.36 |   nan    |       2.47 |
| CVX      | 2026-09-30     |        -9   |         35.43 |   nan    |       5.06 |
| GE       | 2026-09-30     |        20   |         15.9  |   nan    |       2.2  |
| GOOGL    | 2026-09-30     |        25   |         24.65 |     0.55 |       2.12 |
| HD       | 2026-11-01     |         2.2 |          4.95 |     3.72 |       3.72 |
| JNJ      | 2026-09-27     |         7.9 |          5.86 |   nan    |       0.09 |
| MA       | 2026-09-30     |        11   |         14.01 |   nan    |       5.28 |
| MCD      | 2026-09-30     |         4   |          1.12 |   nan    |       3.51 |
| MS       | 2026-09-30     |         2   |         11.6  |     3.03 |       3.03 |
| NVDA     | 2026-07-26     |        13   |        105.85 |     2.46 |       2.46 |
| SBUX     | 2026-09-27     |         7.2 |         -4.47 |   nan    |     nan    |
| SNOW     | 2026-10-31     |       129   |         43.08 |   nan    |      -0.65 |
| TGT      | 2026-10-31     |         5.6 |          7.11 |    10.65 |       2.65 |
| ULTA     | 2026-10-31     |        40.5 |          7.83 |     5.9  |       5.9  |
| UNH      | 2026-09-30     |       -10   |         -0.41 |   nan    |       4.56 |
| V        | 2026-09-30     |        15   |         13.19 |   nan    |     nan    |
| VRTX     | 2026-09-30     |        10   |         11.85 |   nan    |       2.56 |
