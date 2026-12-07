# Vorab-Registrierung 07.12.2026 – Backtest-Labor des Desks (vor dem ersten Lauf festgelegt)

Übernommen aus dem Bot-Repo `smc-gamma-bot` (Forschungsregeln dort: Vorab-Registrierung je Thema, Varianten-Zähler,
IS/OOS getrennt, Placebo-Vergleich, 1,5×-Kostenprüfung, „nichts mit nicht bestandenem Ergebnis geht live“). Diese Datei
wird **vor** dem ersten Lauf committet; der Git-Verlauf belegt die Reihenfolge. Änderungen nur als datierter Nachtrag unten,
jede neue Parameterkombination zählt als neue Variante in `desk/backtest_varianten.csv`.

## Zweck und Grenze
Historische Tests liefern **Basisraten** und Plausibilitätsprüfungen für die Ideenarbeit. Sie ändern **nicht** die
Annahme-Regel (KONZEPT) und führen nie direkt zu Echtgeld. Ein bestandener Test macht eine Strategie höchstens zum
Kandidaten für das Schattenbuch (`desk/shadow.csv`, Vorwärtstest).

## Daten
- Tageskerzen Yahoo Finance (`query1.finance.yahoo.com/v8/finance/chart`, 10 Jahre), gespeichert in `data/desk/history/`
  (getrennt von `data/desk/prices/`, mit denen Ideen ausgewertet werden). Um Splits bereinigt, **nicht um Dividenden** →
  Long-Renditen leicht unterschätzt; Ex-Tage können als Kursrückgang erscheinen.
- Universum = `desk/universe.csv` vom Dezember 2026 → **Survivorship-Bias** (heutige Großwerte, Pleiten/Absteiger fehlen).
  Ergebnisse sind dadurch eher zu gut, besonders für Trend/Momentum.
- In-Sample (IS): Datenbeginn bis 31.12.2021. Out-of-Sample (OOS): 01.01.2022 bis Datenende. Fest, nicht verschiebbar.

## Ausführung (gegen Look-ahead)
Signal nur aus Daten bis einschließlich Schluss Tag t; Einstieg zur **Eröffnung t+1**; Ausstieg zur Eröffnung des Tages nach
dem Ausstiegssignal bzw. zum angegebenen Schluss. Keine Überlappung je Wert (neues Signal erst nach dem Ausstieg).

## Kosten je Seite (Basis; Stress = 1,5×)
Gebühr 0,99 € bei 1.000 € Position (0,099 %) + halber Spread nach Liquidität (Median-Umsatz 60 Tage in Heimatwährung:
≥ 500 Mio. → 0,05 %, ≥ 50 Mio. → 0,10 %, sonst 0,20 %) + Slippage 0,05 %. Hochliquide Runde ≈ 0,40 % = KONZEPT-Ansatz.
Wechselkurskosten bei US-Werten (Handel in EUR an deutschen Plätzen) stecken nur pauschal im Spread.

## Hypothesen (feste Richtung, nur Long)
| ID | Herkunft (Bot) | Regel | Universum |
|---|---|---|---|
| B1 `rsi2_trend` | K4/K36 Connors RSI(2) | RSI2(Wilder) < 10 und Schluss > SMA200 → Einstieg; Ausstieg wenn Schluss > SMA5 oder nach 10 Tagen | Einzelaktien |
| B2 `rsi2_regime` | K36 + K61 HMM-Regime | wie B1, zusätzlich Markt-Maßstab im ruhigen Zustand: P(Hoch-Varianz) < 0,5 aus 2-Zustands-HMM, Parameter je Jahr nur aus Daten bis Vorjahresende (≥ 500 Tage) | Einzelaktien |
| B3 `tom` | K21 Turn-of-Month | Einstieg Eröffnung letzter Handelstag des Monats, Ausstieg Schluss 3. Handelstag des Folgemonats | Index-ETFs |
| B4 `hoch52` | Momentum/52-W-Hoch (Desk-Radar) | Schluss ≥ höchster Schluss der 252 Vortage und 126-Tage-Rendite > Maßstab → 20 Tage halten | Einzelaktien |

Nicht getestet (fehlende Daten, offen): K40 Nachrichten-/Zahlen-Überraschung (keine kostenfreie Historie der
Zahlentermine und Erwartungen für 10 Jahre im Desk).

## Bestehen (alle nötig, gemessen OOS)
1. ≥ 40 Trades; 2. Profit-Faktor nach **1,5× Kosten** > 1,1; 3. Ø Netto-Rendite je Trade über dem 95-%-Quantil des Placebos
(gleiche Werte, gleiche Anzahl, gleiche Haltedauern, zufällige Einstiegstage, 200 Ziehungen, fester Seed 7);
4. kein einzelner Trade > 50 % des Nettogewinns; 5. IS-Ergebnis (Basis-Kosten) mit gleichem Vorzeichen.
Sonst „nicht bestanden“ – wird genauso berichtet. Mehrfachtest-Hinweis: Zahl aller bisher gezählten Varianten steht im Bericht.

## Nachtrag 07.12.2026 abends – Zusatzquellen testen (vor dem ersten Lauf von B5/B6 committet)
Anlass: KONZEPT-Nachtrag 07.12. „Zusatzquellen“ – eine Quelle darf erst Filter/Signal werden, wenn sie hier besteht.
Daten, Ausführung, Kosten, IS/OOS-Grenze (31.12.2021 / 01.01.2022), Placebo und Bestehens-Kriterien **wie oben, unverändert**.

| ID | Quelle | Regel | Universum |
|---|---|---|---|
| B5 `prognose_hoch` | SEC 8-K 2.02, Anlage 99, gelesen mit `tools/desk_8k.parse_release` (Stand dieses Commits) | Pressemitteilung mit Prognose-Signal „angehoben“ → Einstieg Eröffnung des ersten Handelstags **nach** der Annahmezeit (SEC acceptance, New York: vor 09:30 → derselbe Tag, sonst nächster Tag), Ausstieg Eröffnung 20 Handelstage später | US-Einzelaktien des Universums |
| B5v `prognose_alle` (Vergleich) | wie B5 | jede Ergebnis-Pressemitteilung, gleiche Ausführung – nur als Vergleich, ob „angehoben“ mehr bringt als „Zahlen kamen“ (zählt als Variante) | wie B5 |
| B6 `gpr_spitze` | GPR-Tagesindex (Caldara/Iacoviello), 7-Tage-Mittel | Kreuzung des 7-T-Mittels über das 90-%-Quantil der vorangehenden 2.520 Tage (nur Vergangenheit) am Tag t → Einstieg Eröffnung t + 6 Handelstage (5 Tage Veröffentlichungsverzug angenommen), 20 Handelstage halten; Richtung long („Kauf nach geopolitischer Spitze“) | Index-ETFs wie B3 |

Grenzen, vorab benannt: B5 nutzt einen Textmuster-Leser (Trefferquote siehe docs/desk/pruefung_8k.md), ältere
Pressemitteilungen haben andere Formate → Signal wird eher verfehlt (weniger Trades), nicht erfunden. Die Ankündigungsreaktion
selbst (Lücke am Tag nach der Meldung) ist bei B5 nicht Teil des Trades, wenn die Meldung nach Börsenschluss kam.
B6 hat voraussichtlich wenige Ereignisse (< 40 OOS-Trades möglich → dann „nicht bestanden“, so berichtet).
**Nicht testbar (offen):** FINRA-Leerverkaufsvolumen (Historie im Desk nur ≈ 1 Jahr), 13F (Quartalsdateien ≈ 100 MB je
Quartal, 10 Jahre ≈ 4 GB), Telefonkonferenz-Stimmung (Kontingent 25 Abfragen/Tag).
