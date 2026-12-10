# B7 – Insider-Cluster marktweit (historischer Test)

Stand 2026-12-10 21:53 · Regeln vorab: `docs/desk/PREREG_2026-12-07_backtests.md` (Nachtrag 10.12.2026) · Werkzeug `tools/desk_insider_test.py`

Daten: SEC Insider Transactions Data Sets ab 2016Q4 (276.068 Kaufzeilen Code P). Kurse Yahoo 2016-12-05 bis 2026-12-09 (Daten-Hash 50c444210773). Stichprobe 500 Kürzel (Seed 7). davon 340 mit Kursen. IS bis 31.12.2021. OOS ab 2022-01-01.

| ID | Ereignisse | ohne Kurse | nicht handelbar | IS Trades | IS Ø netto | OOS Trades | OOS Ø netto | PF OOS | PF 1,5× | Placebo-95 % | Ø über SPY (OOS) | Urteil |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B7 `insider_cluster` | 1409 | 360 | 531 | 232 | +0,73 % | 273 | -0,14 % | 0,96 | 0,89 | +0,99 % | -0,50 % | **nicht bestanden** |
| B7c `insider_cluster_chef` | 799 | 212 | 308 | 122 | +0,97 % | 147 | -0,36 % | 0,91 | 0,85 | +1,20 % | -0,47 % | **nicht bestanden** |

- B7: PF OOS bei 1,5× Kosten 0.89 (≤ 1,1); Ø OOS -0.14% nicht über Placebo-95 % +0.99%; Nettogewinn ≤ 0 oder ein Trade > 50 % davon; IS und OOS mit unterschiedlichem Vorzeichen
- B7 OOS nach Größe: klein (< 50 Mio. $/Tag): 166 Trades, Ø -0,43 %, über SPY -0,63 % · groß (≥ 50 Mio. $/Tag): 107 Trades, Ø +0,32 %, über SPY -0,30 %
- B7c: PF OOS bei 1,5× Kosten 0.85 (≤ 1,1); Ø OOS -0.36% nicht über Placebo-95 % +1.20%; Nettogewinn ≤ 0 oder ein Trade > 50 % davon; IS und OOS mit unterschiedlichem Vorzeichen
- B7c OOS nach Größe: klein (< 50 Mio. $/Tag): 88 Trades, Ø -0,00 %, über SPY -0,23 % · groß (≥ 50 Mio. $/Tag): 59 Trades, Ø -0,89 %, über SPY -0,83 %

Gezählte Varianten insgesamt (alle Backtests): 9.
Grenzen (vorab benannt): Survivorship – gestrichene Kürzel fehlen bei Yahoo (Spalte „ohne Kurse“), Ergebnis dadurch eher zu gut; Kurse nicht dividendenbereinigt; Kürzel zur Meldezeit. Kein Einfluss auf die Annahme-Regel.
