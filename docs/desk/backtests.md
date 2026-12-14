# Backtest-Labor (historische Tests, keine Prognose)

Stand Daten 2026-12-11 · Beginn 2016-12-05 · OOS ab 2022-01-01 · 147 Werte · Daten-Hash `0bb6a8cd35cf` · Regeln: `docs/desk/PREREG_2026-12-07_backtests.md` · Quelle: Yahoo Finance (Tageskerzen, 10 Jahre, um Splits bereinigt, nicht um Dividenden).

**Bisher gezählte Varianten: 13** (`desk/backtest_varianten.csv`). Je mehr Varianten, desto eher ist ein gutes Ergebnis Zufall.

**Verzerrungen:** Survivorship-Bias (heutiges Universum, Pleiten fehlen → zu gute Ergebnisse, v. a. Momentum), Dividenden fehlen (Long leicht unterschätzt), Kosten modelliert, nicht gemessen; Positionen je 10 % des Kapitals, bei mehr als 10 offenen kleiner gewichtet; Gewinn am Ausstiegstag gebucht (Drawdown offener Positionen nicht enthalten).

| ID | Strategie | Herkunft | IS Trades | IS Ø netto | IS PF | OOS Trades | OOS Treffer | OOS Ø netto | OOS PF | OOS PF 1,5× | OOS Rendite p. a. | OOS MaxDD | Placebo-95 % | Urteil |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | rsi2_trend | Bot K4/K36 (Connors RSI(2)) | 3644 | -0.15% | 0.89 | 4118 | 58% | -0.08% | 0.94 | 0.78 | -10.15% | 55.9% | -0.12% | **nicht bestanden** |
| B2 | rsi2_regime | Bot K36 + K61 HMM-Regime | 1648 | -0.15% | 0.87 | 3229 | 58% | -0.16% | 0.89 | 0.73 | -11.64% | 55.1% | -0.11% | **nicht bestanden** |
| B3 | tom | Bot K21 Turn-of-Month | 420 | -0.08% | 0.90 | 413 | 46% | -0.35% | 0.66 | 0.46 | -3.08% | 19.1% | -0.22% | **nicht bestanden** |
| B4 | hoch52 | Desk-Radar Momentum / 52-W-Hoch | 1421 | +0.40% | 1.13 | 1540 | 52% | +0.89% | 1.30 | 1.21 | +8.09% | 24.6% | +1.56% | **nicht bestanden** |
| B5 | prognose_hoch | SEC 8-K Anlage 99 (tools/desk_8k) | 74 | +0.77% | 1.30 | 147 | 59% | +1.57% | 1.57 | 1.47 | +4.28% | 5.9% | +2.57% | **nicht bestanden** |
| B5v | prognose_alle | SEC 8-K Anlage 99 – Vergleich | 686 | +1.76% | 1.62 | 1148 | 50% | +0.56% | 1.15 | 1.09 | +6.69% | 29.1% | +1.47% | **nicht bestanden** |
| B6 | gpr_spitze | GPR-Index Caldara/Iacoviello | 136 | +1.50% | 4.28 | 182 | 69% | +1.56% | 2.63 | 2.22 | +5.20% | 6.3% | +0.98% | **bestanden** |

## B1 rsi2_trend – nicht bestanden

Regel: RSI2 < 10 und Schluss > SMA200 → Kauf Eröffnung t+1; Ausstieg Schluss > SMA5 oder nach 10 Tagen · Universum: Einzelaktien (131 Werte mit Trades) · Parameter `{"rsi_th": 10, "sma": 200, "exit_sma": 5, "max_days": 10}`

Gründe: PF OOS bei 1,5× Kosten 0.78 (≤ 1,1); Nettogewinn ≤ 0 oder ein Trade > 50 % davon.

| Jahr | Trades | Ø netto | Treffer |
|---|---|---|---|
| 2017 | 238 | +0.07% | 49% |
| 2018 | 744 | -0.51% | 53% |
| 2019 | 724 | -0.19% | 58% |
| 2020 | 794 | -0.57% | 59% |
| 2021 | 1144 | +0.36% | 64% |
| 2022 | 439 | -1.35% | 50% |
| 2023 | 962 | +0.14% | 62% |
| 2024 | 1060 | +0.09% | 58% |
| 2025 | 822 | -0.22% | 56% |
| 2026 | 837 | +0.27% | 60% |

## B2 rsi2_regime – nicht bestanden

Regel: wie B1, nur wenn der Markt-Maßstab im ruhigen Zustand ist (P(Hoch-Varianz) < 0,5, HMM walk-forward) · Universum: Einzelaktien (131 Werte mit Trades) · Parameter `{"rsi_th": 10, "sma": 200, "exit_sma": 5, "max_days": 10, "hmm_p": 0.5}`

Gründe: PF OOS bei 1,5× Kosten 0.73 (≤ 1,1); Ø OOS -0.16% nicht über Placebo-95 % -0.11%; Nettogewinn ≤ 0 oder ein Trade > 50 % davon.

| Jahr | Trades | Ø netto | Treffer |
|---|---|---|---|
| 2019 | 502 | -0.42% | 55% |
| 2020 | 248 | -0.41% | 55% |
| 2021 | 898 | +0.07% | 61% |
| 2022 | 203 | -2.19% | 39% |
| 2023 | 736 | -0.01% | 61% |
| 2024 | 941 | +0.04% | 58% |
| 2025 | 664 | -0.47% | 55% |
| 2026 | 687 | +0.33% | 61% |

## B3 tom – nicht bestanden

Regel: Kauf Eröffnung letzter Handelstag des Monats, Verkauf Schluss 3. Handelstag des Folgemonats · Universum: Index-ETFs (7 Werte mit Trades) · Parameter `{"last_n": 1, "first_n": 3}`

Gründe: PF OOS bei 1,5× Kosten 0.46 (≤ 1,1); Ø OOS -0.35% nicht über Placebo-95 % -0.22%; Nettogewinn ≤ 0 oder ein Trade > 50 % davon.

| Jahr | Trades | Ø netto | Treffer |
|---|---|---|---|
| 2017 | 84 | -0.19% | 48% |
| 2018 | 84 | -0.84% | 38% |
| 2019 | 84 | -0.09% | 65% |
| 2020 | 84 | +0.65% | 62% |
| 2021 | 84 | +0.05% | 49% |
| 2022 | 84 | -0.63% | 40% |
| 2023 | 84 | +0.11% | 50% |
| 2024 | 84 | -1.22% | 27% |
| 2025 | 84 | -0.54% | 43% |
| 2026 | 84 | +0.49% | 67% |

## B4 hoch52 – nicht bestanden

Regel: Schluss auf 252-Tage-Hoch und 126-Tage-Rendite über Maßstab → 20 Tage halten · Universum: Einzelaktien (131 Werte mit Trades) · Parameter `{"lookback": 252, "rs": 126, "hold": 20}`

Gründe: Ø OOS +0.89% nicht über Placebo-95 % +1.56%.

| Jahr | Trades | Ø netto | Treffer |
|---|---|---|---|
| 2018 | 320 | -0.26% | 47% |
| 2019 | 298 | +0.10% | 54% |
| 2020 | 375 | +0.62% | 56% |
| 2021 | 428 | +0.91% | 53% |
| 2022 | 138 | -2.46% | 41% |
| 2023 | 314 | +0.07% | 48% |
| 2024 | 458 | +1.85% | 58% |
| 2025 | 354 | +1.23% | 55% |
| 2026 | 300 | +1.02% | 48% |

## B5 prognose_hoch – nicht bestanden

Regel: Pressemitteilung mit Prognose „angehoben“ → Kauf Eröffnung nach der Meldung, Verkauf Eröffnung 20 Tage später · Universum: US-Einzelaktien (36 Werte mit Trades) · Parameter `{"signal": "angehoben", "hold": 20}`

Gründe: Ø OOS +1.57% nicht über Placebo-95 % +2.57%.

| Jahr | Trades | Ø netto | Treffer |
|---|---|---|---|
| 2017 | 10 | +0.56% | 60% |
| 2018 | 15 | +4.55% | 80% |
| 2019 | 17 | -0.98% | 59% |
| 2020 | 4 | +10.71% | 75% |
| 2021 | 28 | -1.53% | 46% |
| 2022 | 21 | -0.53% | 52% |
| 2023 | 27 | +2.51% | 70% |
| 2024 | 26 | +3.05% | 65% |
| 2025 | 30 | -0.82% | 47% |
| 2026 | 44 | +2.75% | 61% |

## B5v prognose_alle – nicht bestanden

Regel: jede Ergebnis-Pressemitteilung, gleiche Ausführung (Vergleich zu B5) · Universum: US-Einzelaktien (66 Werte mit Trades) · Parameter `{"signal": "alle", "hold": 20}`

Gründe: PF OOS bei 1,5× Kosten 1.09 (≤ 1,1); Ø OOS +0.56% nicht über Placebo-95 % +1.47%.

| Jahr | Trades | Ø netto | Treffer |
|---|---|---|---|
| 2017 | 83 | +1.33% | 64% |
| 2018 | 100 | +1.80% | 58% |
| 2019 | 143 | +1.79% | 59% |
| 2020 | 165 | +3.15% | 58% |
| 2021 | 195 | +0.73% | 50% |
| 2022 | 203 | -2.20% | 40% |
| 2023 | 226 | +1.91% | 54% |
| 2024 | 239 | +2.64% | 61% |
| 2025 | 242 | -0.48% | 47% |
| 2026 | 249 | +0.27% | 45% |

## B6 gpr_spitze – bestanden

Regel: 7-T-Mittel kreuzt 90-%-Quantil der vorangehenden 2.520 Tage → Kauf t+6 Handelstage, 20 Tage halten · Universum: Index-ETFs (7 Werte mit Trades) · Parameter `{"q": 0.9, "win": 2520, "lag_bd": 6, "hold": 20}`


| Jahr | Trades | Ø netto | Treffer |
|---|---|---|---|
| 2017 | 59 | +0.66% | 66% |
| 2018 | 28 | +1.28% | 79% |
| 2019 | 35 | +2.83% | 94% |
| 2020 | 7 | +1.77% | 71% |
| 2021 | 7 | +2.48% | 71% |
| 2022 | 49 | +0.19% | 45% |
| 2023 | 14 | +4.50% | 100% |
| 2024 | 49 | +1.79% | 65% |
| 2025 | 42 | +1.92% | 79% |
| 2026 | 35 | +1.23% | 77% |

Ein „bestanden“ bedeutet nur: Kandidat für das Schattenbuch (Vorwärtstest). Kein Handelssignal, keine Änderung der Annahme-Regel, kein Echtgeld.
