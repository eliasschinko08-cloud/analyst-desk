# Backtest-Labor (historische Tests, keine Prognose)

Stand Daten 2026-12-04 · Beginn 2016-12-05 · OOS ab 2022-01-01 · 147 Werte · Daten-Hash `fa5c4be9b236` · Regeln: `docs/desk/PREREG_2026-12-07_backtests.md` · Quelle: Yahoo Finance (Tageskerzen, 10 Jahre, um Splits bereinigt, nicht um Dividenden).

**Bisher gezählte Varianten: 4** (`desk/backtest_varianten.csv`). Je mehr Varianten, desto eher ist ein gutes Ergebnis Zufall.

**Verzerrungen:** Survivorship-Bias (heutiges Universum, Pleiten fehlen → zu gute Ergebnisse, v. a. Momentum), Dividenden fehlen (Long leicht unterschätzt), Kosten modelliert, nicht gemessen; Positionen je 10 % des Kapitals, bei mehr als 10 offenen kleiner gewichtet; Gewinn am Ausstiegstag gebucht (Drawdown offener Positionen nicht enthalten).

| ID | Strategie | Herkunft | IS Trades | IS Ø netto | IS PF | OOS Trades | OOS Treffer | OOS Ø netto | OOS PF | OOS PF 1,5× | OOS Rendite p. a. | OOS MaxDD | Placebo-95 % | Urteil |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | rsi2_trend | Bot K4/K36 (Connors RSI(2)) | 3644 | -0.15% | 0.89 | 4109 | 58% | -0.08% | 0.94 | 0.78 | -10.32% | 55.9% | -0.14% | **nicht bestanden** |
| B2 | rsi2_regime | Bot K36 + K61 HMM-Regime | 1648 | -0.15% | 0.87 | 3222 | 57% | -0.16% | 0.88 | 0.73 | -11.90% | 55.1% | -0.12% | **nicht bestanden** |
| B3 | tom | Bot K21 Turn-of-Month | 420 | -0.08% | 0.90 | 413 | 46% | -0.35% | 0.66 | 0.46 | -3.09% | 19.1% | -0.22% | **nicht bestanden** |
| B4 | hoch52 | Desk-Radar Momentum / 52-W-Hoch | 1421 | +0.40% | 1.13 | 1536 | 52% | +0.89% | 1.30 | 1.21 | +8.15% | 24.6% | +1.54% | **nicht bestanden** |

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
| 2026 | 828 | +0.27% | 60% |

## B2 rsi2_regime – nicht bestanden

Regel: wie B1, nur wenn der Markt-Maßstab im ruhigen Zustand ist (P(Hoch-Varianz) < 0,5, HMM walk-forward) · Universum: Einzelaktien (131 Werte mit Trades) · Parameter `{"rsi_th": 10, "sma": 200, "exit_sma": 5, "max_days": 10, "hmm_p": 0.5}`

Gründe: PF OOS bei 1,5× Kosten 0.73 (≤ 1,1); Ø OOS -0.16% nicht über Placebo-95 % -0.12%; Nettogewinn ≤ 0 oder ein Trade > 50 % davon.

| Jahr | Trades | Ø netto | Treffer |
|---|---|---|---|
| 2019 | 502 | -0.42% | 55% |
| 2020 | 248 | -0.41% | 55% |
| 2021 | 898 | +0.07% | 61% |
| 2022 | 203 | -2.19% | 39% |
| 2023 | 736 | -0.01% | 61% |
| 2024 | 941 | +0.04% | 58% |
| 2025 | 664 | -0.47% | 55% |
| 2026 | 680 | +0.32% | 61% |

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

Gründe: Ø OOS +0.89% nicht über Placebo-95 % +1.54%.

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
| 2026 | 296 | +1.05% | 48% |

Ein „bestanden“ bedeutet nur: Kandidat für das Schattenbuch (Vorwärtstest). Kein Handelssignal, keine Änderung der Annahme-Regel, kein Echtgeld.
