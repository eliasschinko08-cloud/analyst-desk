# B10 – Netto-Rückkauf (historischer Test)

Stand 2026-12-12 12:28 · Regeln vorab: `docs/desk/PREREG_2026-12-07_backtests.md` (Nachtrag 12.12.2026 abends) · Werkzeug `tools/desk_b10_test.py`

Daten: SEC XBRL Deckblatt-Aktienzahl (10-Q/10-K) von 61 US-Universumswerten, Kurse Yahoo 2016-12-05 bis 2026-12-04 (68 Werte, Daten-Hash 61de3c3ad4a5). Signal: Aktienzahl ≤ −2 % gegen ≈ 12 Monate früher; Einstieg Eröffnung am 2. Handelstag nach der Meldung, 20 Handelstage. IS bis 31.12.2021, OOS ab 2022-01-01.

| Regel | Meldungen mit Vorjahr | ausgeschl. (>40 %) | Signale | IS Trades | IS Ø netto | OOS Trades | OOS Ø netto | PF OOS | PF 1,5× | Placebo-95 % | Ø über SPY (OOS) | Urteil |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B10 `rueckkauf` | 3253 | 123 | 669 | 326 | +0,78 % | 334 | +0,89 % | 1,30 | 1,23 | +1,58 % | +0,74 % | **nicht bestanden** |
| `verwaesserung` ≥ +3 % (nur beschreibend) | 3253 | 123 | 213 | 124 | +2,31 % | 84 | +1,45 % | 1,35 | 1,30 | +3,90 % | +2,10 % | **nicht bestanden** (zählt nicht) |

- B10 Gründe: Ø OOS +0.89% nicht über Placebo-95 % +1.58%

Gezählte Varianten insgesamt (alle Backtests): 12.
Grenzen (vorab benannt): starke Survivorship (heutige Großwerte) → eher zu gut; 20 Tage kurz für einen Rückkauf-Effekt; Deckblatt-Stichtage je Firma verschieden; Kurse nicht dividendenbereinigt. Kein Einfluss auf die Annahme-Regel.
