# B9 – Drift nach starker Zahlen-Reaktion (historischer Test)

Stand 2026-12-12 11:09 · Regeln vorab: `docs/desk/PREREG_2026-12-07_backtests.md` (Nachtrag 12.12.2026 nachmittags) · Werkzeug `tools/desk_pead_test.py`

Daten: SEC 8-K 2.02 der US-Universumswerte, Kurse Yahoo 2016-12-05 bis 2026-12-04 (68 Werte, Daten-Hash 61de3c3ad4a5). Signal: Überrendite am Reaktionstag ≥ 2 × ATR-Anteil; Einstieg Eröffnung am Folgetag, 20 Handelstage. IS bis 31.12.2021, OOS ab 2022-01-01.

| Regel | Meldungen | Signale | IS Trades | IS Ø netto | OOS Trades | OOS Ø netto | PF OOS | PF 1,5× | Placebo-95 % | Ø über SPY (OOS) | Urteil |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B9 `ear_hoch` | 2114 | 379 | 136 | +2,86 % | 236 | +2,20 % | 1,83 | 1,73 | +2,25 % | +1,28 % | **nicht bestanden** |
| `ear_tief` (nur beschreibend) | 2114 | 349 | 104 | +0,95 % | 241 | +0,25 % | 1,07 | 1,01 | +2,01 % | -0,56 % | **nicht bestanden** (zählt nicht) |

- B9 Gründe: Ø OOS +2.20% nicht über Placebo-95 % +2.25%

Gezählte Varianten insgesamt (alle Backtests): 11.
Grenzen (vorab benannt): starke Survivorship (heutige Großwerte) → eher zu gut; Kurse nicht dividendenbereinigt; alte 8-K-Zeiten ggf. ungenau. Kein Einfluss auf die Annahme-Regel.
