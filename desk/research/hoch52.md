# 52-Wochen-Hoch-Effekt

Stand 06.12.2026 · Legende: **[P]** im Paper belegt · **[S]** Sekundärquelle · **[R]** Replikation/Zerfall · **[H]** Desk-Hypothese · **[NG]** nicht geprüft

## Kernpaper
- **[P]** George, T. J. & Hwang, C.-Y. (2004): „The 52-Week High and Momentum Investing“, *Journal of Finance* 59, 2145–2176. [doi 10.1111/j.1540-6261.2004.00695.x](https://doi.org/10.1111/j.1540-6261.2004.00695.x)
  - Signal: Nähe des Kurses zum 52-Wochen-Hoch (Kurs / 52W-Hoch).
  - Befund (Abstract): erklärt einen großen Teil der Momentum-Gewinne; dominiert vergangene Renditen (Einzel- und Branchen-Momentum); **keine Umkehr** auf lange Sicht.
  - Zeitraum **[S]**: NYSE/AMEX/Nasdaq 1963–2001 (laut Alpha Architect). Monatliche Long-Short-Rendite und Haltedauer: **[NG]** (Volltext-Abruf blockiert).
- **[P]** Li, J. & Yu, J. (2012): „Investor attention, psychological anchors, and stock return predictability“, *JFE* 104(2), 401–419. [doi 10.1016/j.jfineco.2011.04.003](https://doi.org/10.1016/j.jfineco.2011.04.003)
  - Markt-Ebene: Nähe des Dow zum 52W-Hoch prognostiziert **positive** künftige Marktrenditen, Nähe zum **Allzeithoch negative**; robust über G7.

## Replikationen / Zerfall
- **[R][P]** Hong, Jordan & Liu (2015): „Industry information and the 52-week high effect“, *Pacific-Basin Finance Journal* 32, 111–130. [doi 10.1016/j.pacfin.2015.02.011](https://doi.org/10.1016/j.pacfin.2015.02.011) – nicht durch Risikofaktoren erklärt; Anker-Unterreaktion; **vor allem Branchen-Information**, stärker bei positiver Branchen-News.
- **[R][S]** Quantpedia (Sekundärquelle) zitiert für Hong et al. 0,93 %/Monat Long-Short (3 Monate Haltedauer, 1963–2009) und vermerkt **leicht negative Out-of-Sample-Performance**; Liu/Liu/Ma: in 18 von 20 Ländern positiv, nur 10 signifikant, meist **nicht mehr nach Kosten**. [Quantpedia](https://quantpedia.com/strategies/52-weeks-high-effect-in-stocks) – Zahlen nicht im Original geprüft.
- **[R][P]** Allgemein: McLean & Pontiff (2016) −58 % nach Publikation; Chordia/Subrahmanyam/Tong (2014) Anomalie-Renditen etwa halbiert. Status in Hou/Xue/Zhang (2020): **[NG]**.

## Umsetzbarkeit nach Kosten (Großwerte)
- Literatur misst Monate (3–12) mit monatlichem Rebalancing → **Haltedauer-Passung zu 2–20 Tagen schwach**. Pro 2–20-Tage-Trade ist der anteilige Effekt klein gegenüber 0,2–0,3 % Kosten **[H]**.
- Vorteil: Signal ist trivial, frei verfügbar, bei Large Caps gut messbar; kein Datenrisiko.

## Desk-Regeln [H]
1. 52W-Hoch-Nähe als **Filter/Regime**, nicht als Einzeltrigger: Long-Ideen bevorzugt bei Kurs ≥ 90–95 % des 52W-Hochs.
2. **Branche zuerst**: Branche/Sektor-ETF selbst nahe 52W-Hoch (Hong et al.).
3. Ausbruch über 52W-Hoch nur mit Volumen > 1,5× 20-Tage-Schnitt und Schlusskurs über dem Hoch; kein Kauf intraday am Hoch.
4. Vorsicht bei **Allzeithoch des Gesamtmarkts** (Li & Yu: negatives Marktsignal) → Positionsgröße reduzieren.
5. Keine Shorts „weit unter 52W-Hoch“ (kein Hebel/Short-Mandat; Effekt auf Long-Seite ohnehin nicht getrennt geprüft).
