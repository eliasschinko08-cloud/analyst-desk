# B11 – Positionierungs-Extreme der Hebel-Fonds (CFTC COT, historischer Test)

Stand 2026-12-12 15:17 · Regeln vorab: `docs/desk/PREREG_2026-12-07_backtests.md` (Nachtrag 12.12.2026 ≈ 15:00) · Werkzeug `tools/desk_cot_test.py`

COT-Daten: SPY 861 Wochen (2010-06-15 bis 2026-12-08), Perzentil ≤ 10 %: 119×, ≥ 90 %: 108×; QQQ 861 Wochen (2010-06-15 bis 2026-12-08), Perzentil ≤ 10 %: 137×, ≥ 90 %: 75×. Kurse Yahoo 2016-12-05 bis 2026-12-04 (Daten-Hash 5f3f3f1942af).

| Regel | IS Trades | IS Ø netto | OOS Trades | OOS Ø netto | PF OOS | PF 1,5× | Placebo-95 % | Ø über SPY (OOS) | Urteil |
|---|---|---|---|---|---|---|---|---|---|
| B11 `cot_hebel_tief` (Kauf, Hebel-Fonds extrem short) | 29 | +0,82 % | 35 | +0,16 % | 1,08 | 0,98 | +1,99 % | +0,05 % | **nicht bestanden** |
| `cot_hebel_hoch` (Kauf, Hebel-Fonds extrem long – nur beschreibend) | 21 | +1,05 % | 16 | +0,39 % | 1,20 | 1,09 | +2,87 % | +0,30 % | **nicht bestanden** (zählt nicht) |

- B11 Gründe: nur 35 OOS-Trades (< 40); PF OOS bei 1,5× Kosten 0.98 (≤ 1,1); Ø OOS +0.16% nicht über Placebo-95 % +1.99%; Nettogewinn ≤ 0 oder ein Trade > 50 % davon

Gezählte Varianten insgesamt (alle Backtests): 13.
Grenzen (vorab benannt): nur SPY/QQQ (wenige, stark korrelierte Trades); Hebel-Fonds-Positionen enthalten Basisgeschäfte. Kein Einfluss auf die Annahme-Regel.
