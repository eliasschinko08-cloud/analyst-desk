# B8 – 13D-Erstmeldungen marktweit (historischer Test)

Stand 2026-12-12 11:05 · Regeln vorab: `docs/desk/PREREG_2026-12-07_backtests.md` (Nachtrag 12.12.2026) · Werkzeug `tools/desk_13d_test.py`

Daten: SEC Full-Index ab 2016Q1, 13340 Erstmeldungen (SC 13D / SCHEDULE 13D); Zielfirma nicht bestimmbar: 5645 ohne Kürzel, 341 mehrdeutig. Kurse Yahoo 2016-12-12 bis 2026-12-11 (Daten-Hash 2ba78c842979). Stichprobe 500 Kürzel (Seed 7), davon 442 mit Kursen. IS bis 31.12.2021, OOS ab 2022-01-01.

| ID | Ereignisse | ohne Kurse | nicht handelbar | IS Trades | IS Ø netto | OOS Trades | OOS Ø netto | PF OOS | PF 1,5× | Placebo-95 % | Ø über SPY (OOS) | Urteil |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B8 `dreizehn_d` | 853 | 98 | 629 | 68 | +1,32 % | 57 | -4,23 % | 0,37 | 0,34 | +6,74 % | -3,14 % | **nicht bestanden** |

- Gründe: PF OOS bei 1,5× Kosten 0.34 (≤ 1,1); Ø OOS -4.23% nicht über Placebo-95 % +6.74%; Nettogewinn ≤ 0 oder ein Trade > 50 % davon; IS und OOS mit unterschiedlichem Vorzeichen

Gezählte Varianten insgesamt (alle Backtests): 10.
Grenzen (vorab benannt): Survivorship doppelt (Tickerliste von heute, Yahoo ohne gestrichene Kürzel) → eher zu gut; Zielfirma per Kürzel-Regel geschätzt; Ankündigungstag nicht im Trade; Kurse nicht dividendenbereinigt. Kein Einfluss auf die Annahme-Regel.
