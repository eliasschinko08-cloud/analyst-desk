# Insider-Käufe

Stand 06.12.2026 · Legende: **[P]** im Paper belegt · **[S]** Sekundärquelle · **[R]** Replikation/Zerfall · **[H]** Desk-Hypothese · **[NG]** nicht geprüft

## Kernpaper
- **[P]** Lakonishok, J. & Lee, I. (2001): „Are Insider Trades Informative?“, *Review of Financial Studies* 14(1), 79–111. [RePEc](https://ideas.repec.org/a/oup/rfinst/v14y2001i1p79-111.html)
  - Daten: alle NYSE/AMEX/Nasdaq-Unternehmen **1975–1995**.
  - Befund: kaum Kursbewegung bei Trade/Meldung; Vorhersagekraft im Querschnitt **v. a. in kleineren Firmen**; Information kommt aus **Käufen**, Verkäufe ohne Vorhersagekraft. Renditezahlen im Abstract nicht genannt → **[NG]**.
- **[P]** Jeng, Metrick & Zeckhauser (2003): „Estimating the Returns to Insider Trading: A Performance-Evaluation Perspective“, *Review of Economics and Statistics* 85(2), 453–471. [doi 10.1162/003465303765299936](https://doi.org/10.1162/003465303765299936)
  - Insider-Käufe: **> 6 % p. a.** abnormal; Verkäufe nicht signifikant. Achtung: gemessen ab Trade-Datum der Insider, **nicht** ab Veröffentlichung → für Nachahmer nur Obergrenze.
- **[P]** Cohen, Malloy & Pomorski (2012): „Decoding Inside Information“, *Journal of Finance* 2012 (Band/Seiten **[NG]**). [NBER w16454](https://www.nber.org/papers/w16454)
  - „Opportunistische“ (nicht-routinemäßige) Insider-Trades: **82 Bp/Monat** value-weighted abnormal; Routine-Trader ≈ 0.

## Replikationen / Zerfall
- **[R][S]** Brochet, F., „Information Content of Insider Trades before and after the Sarbanes-Oxley Act“, *The Accounting Review* (Jahr/Band **[NG]**); laut Zusammenfassung im Harvard Law Forum (2009): 3-Tages-CAR um Form-4-Eingang bei Käufen **0,59 % vor SOX vs. 1,89 % nach SOX** (signifikant). [Harvard Forum](https://corpgov.law.harvard.edu/2009/10/30/sox-and-insider-trades/)
- **[R][S]** Hossain (2010, SSRN-WP) laut CXO Advisory: 2-Tages-CAR nach Käufen 0,32 % → 1,13 % post-SOX. [CXO](https://cxoadvisory.com/investing-expertise/evolving-informativeness-of-insider-trading) – Sekundärquelle, kurzfristiges Fenster.
- **[H]** Diese Zahlen zeigen eher **schnellere** Einpreisung am Meldetag (2 Geschäftstage Meldefrist seit SOX) – der Teil nach unserem frühestmöglichen Einstieg ist dadurch kleiner, nicht größer.
- Allgemeiner Publikationszerfall (McLean & Pontiff 2016: −58 %) gilt vermutlich auch hier; spezifische Post-2012-Replikation für Large Caps: **[NG]**.

## Umsetzbarkeit nach Kosten (Großwerte)
- **[P]** Effekt konzentriert in kleineren Firmen (Lakonishok & Lee). Bei Mega-Caps sind Insider-Käufe selten und betragsmäßig oft symbolisch.
- Für 2–20 Tage relevant: Signal ist ereignisbasiert, Meldung öffentlich (SEC Form 4; DE: Art. 19 MAR Directors' Dealings) → zeitlich gut zur Haltedauer passend. Netto-Edge nach 0,2–0,3 % je Runde bei Large Caps: **[NG]**, eigener Test nötig.

## Desk-Regeln [H]
1. Nur **Open-Market-Käufe** (SEC Code „P“); keine Optionsausübungen, Zuteilungen, 10b5-1-Plan-Trades.
2. **Opportunistisch** statt Routine (Cohen et al.): Insider, der nicht jedes Jahr im selben Monat handelt.
3. Bevorzugt: CEO/CFO oder **Cluster** (≥ 2 Insider binnen 10 Tagen); Kaufbetrag relevant zum Gehalt/Bestand (Schwelle festlegen, z. B. ≥ 100 Tsd. USD – Desk-Annahme).
4. Einstieg frühestens am Handelstag **nach** Veröffentlichung; Gap am Meldetag > 3 % → Einstieg nur nach Pullback.
5. Ausschluss: Käufe kurz vor bekannten Katalysatoren mit Blackout-Logik prüfen; keine Signale aus Penny-/Microcaps (Spread).
6. Zeitstopp 20 Handelstage; Verkäufe von Insidern **nicht** als Short-Signal nutzen.

## Eigener Test (10.12.2026)
- **[H→geprüft]** B7 (docs/desk/backtest_b7.md): Cluster ≥ 2 Insider, Kauf am offenen Markt, ab 2016, Einstieg nach Meldedatum,
  20 Tage, Kosten wie KONZEPT. IS 2016–2021 Ø +0,73 % je Trade, **OOS 2022–2026 Ø −0,14 %** (273 Trades), unter Placebo und SPY →
  nicht bestanden. Mit CEO/CFO (B7c) nicht besser. Der Literatur-Vorteil ist für Nachahmer nach Veröffentlichung derzeit nicht messbar.
