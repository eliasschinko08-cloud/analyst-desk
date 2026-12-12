# PEAD – Post-Earnings-Announcement Drift

Stand 06.12.2026 · Legende: **[P]** im Paper belegt (Abstract/Volltext geprüft) · **[S]** Sekundärquelle · **[R]** Replikation/Zerfall · **[H]** Desk-Folgerung (Hypothese) · **[NG]** nicht geprüft

## Kernpaper
- Bernard, V. L. & Thomas, J. K. (1989): „Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?“, *Journal of Accounting Research* 27, S. 1–36. [doi 10.2307/2491062](https://doi.org/10.2307/2491062) · [RePEc](https://ideas.repec.org/a/bla/joares/v27y1989ip1-36.html)
- Datensatz/Zeitraum: US-Aktien, Quartals-Earnings-Surprise (SUE-Dezile); genauer Zeitraum **[NG]** (Abstract auf RePEc nicht verfügbar, Volltext nicht gelesen).
- Effektgröße **[S]**: laut Übersichtsarbeit Fink (2020, Uni Graz WP) ca. 2 % Drift über 60 Handelstage je Seite (Good/Bad News), Long-Short ≈ 4 % pro Quartal ≈ 18 % annualisiert. [Fink 2020](https://static.uni-graz.at/fileadmin/sowi/Working_Paper/2020-04_Fink.pdf) – Zahl nicht im Originalpaper geprüft.

## Replikationen / Zerfall
- **[R][P]** Chordia, Goyal, Sadka, Sadka & Shivakumar (2009), „Liquidity and the Post-Earnings-Announcement Drift“, *Financial Analysts Journal* 65(4), 18–32: Drift „occurs mainly in highly illiquid stocks“; Long-Short monatlich value-weighted **0,04 %** in den liquidesten vs. **2,43 %** in den illiquidesten Aktien; Transaktionskosten fressen **70–100 %** der Papiergewinne. [CFA Institute](https://rpc.cfainstitute.org/research/financial-analysts-journal/2009/liquidity-and-the-post-earnings-announcement-drift)
- **[R][P]** Martineau, C. (2022), „Rest in Peace Post-Earnings Announcement Drift“, *Critical Finance Review* 11(3–4), 613–646: „For large stocks, PEAD have been non-existent since 2006“; bei Microcaps erst kürzlich verschwunden. [doi 10.1561/104.00000122](https://doi.org/10.1561/104.00000122)
- **[R][S]** Gegenposition (über UCLA Anderson Review, nicht selbst gelesen): Hirshleifer/Peng/Wang (2025, RFS 38(3)) und Dickerson/Julliard/Mueller (JFE, in press) finden weiterhin Drift – jeweils **ohne** Microcap-Filter. Subrahmanyam (2025, SSRN-WP) repliziert 02/2001–12/2024: t = 2,18 mit allen Aktien, **t = 1,43 ohne Microcaps** (nicht signifikant). [Anderson Review](https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again)
- **[R][P]** Allgemein: McLean & Pontiff (2016, *JF* 71(1)) – 97 Prädiktoren, Renditen 26 % niedriger out-of-sample, 58 % niedriger nach Publikation ([doi 10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365)); Chordia/Subrahmanyam/Tong (2014, *JAE* 58(1)) – Anomalie-Renditen nach Dezimalisierung „approximately halved“ ([doi 10.1016/j.jacceco.2014.06.001](https://doi.org/10.1016/j.jacceco.2014.06.001)). Ob PEAD in Hou/Xue/Zhang (2020) besteht: **[NG]**.

## Umsetzbarkeit nach Kosten (Großwerte, 0,2–0,3 % je Runde)
- **[P]** Liquideste Aktien: 0,04 %/Monat brutto (Chordia et al. 2009) – weit unter Kostenhürde.
- **[P]** Große Aktien seit 2006 ohne Drift (Martineau 2022). → Als eigenständiges Long/Short-Signal bei US-/DAX-Großwerten **nicht handelbar**.
- DAX-spezifische Evidenz: **[NG]** – keine geprüfte Studie.

## Desk-Regeln [H]
1. PEAD **nicht** als alleiniger Einstiegsgrund bei Large Caps.
2. Nur als **Richtungsfilter**: keine Gegenposition (Fade) gegen eine starke, fundamental bestätigte Überraschung (EPS **und** Umsatz **und** Guidance gleichgerichtet) in den ersten ~10 Tagen.
3. Einstieg frühestens am Tag +1 nach Veröffentlichung (Day-0-Reaktion ist nicht handelbar); Gap > 2 ATR → nicht hinterherlaufen.
4. Mid-/Small-Caps mit schwacher Liquidität: Spread + Impact explizit schätzen; liegt erwarteter Bruttoeffekt nicht ≥ 2× Kosten → verwerfen.
5. Eigener Forward-Test (Shadow-Log) Pflicht, bevor PEAD-Ideen Gewicht bekommen.

## Nachtrag 12.12.2026 – offene Methodik für die eigene Messung (GitHub-Recherche, `docs/desk/github_recherche_2026-12-12.md`)
- **[P]** Gow, I. D., „Financial Accounting Research“ (offenes Lehrbuch), Kapitel „Post-earnings announcement drift“
  ([iangow.github.io/far_book/pead.html](https://iangow.github.io/far_book/pead.html)) und eine Replikation von Ball & Brown (1968) mit Python/Polars
  ([iangow.github.io/notes/published/bb68.html](https://iangow.github.io/notes/published/bb68.html), Aufbau nach Nichols & Wahlen 2004). Daten dort aus WRDS
  (kostenpflichtig) → für den Desk **nur die Methode**: Überraschung als SUE (saisonaler Random Walk, haben wir aus SEC XBRL), Ereignistag = erster Handelstag
  nach der Meldung, Portfolio nach Dezilen, kumulierte Überrendite Tag +1 bis +60 gegen Markt.
- **[S]** Grégoire & Martineau, Code zum JAR-Aufsatz ([github.com/vgreg/earnings_news_jar](https://github.com/vgreg/earnings_news_jar)): Ankündigungszeitpunkte genau
  bestimmen (vor/nach Börse) – wir haben die SEC-Annahmezeit, das genügt (`desk_quant.reaction_day`).
- **Desk-Schritt [H]:** eigene PEAD-Messung als PREREG-Test (nächste B-Nummer) auf den Universumswerten mit `data/desk/pressemitteilungen_historie.csv` + XBRL-SUE;
  erwartet nach Martineau (2022): kein Effekt bei Großwerten nach Kosten. Erst danach Gewicht für Earnings-Ideen ändern (datierter Nachtrag).

## Eigener Test B9 (12.12.2026, `docs/desk/backtest_b9.md`)
- Kauf am Tag nach einer Reaktion ≥ 2 ATR auf Zahlen (68 heutige US-Großwerte, 2016–2026): OOS 236 Trades, Ø +2,20 % netto in 20 Tagen, aber Zufallseinstiege
  in denselben Aktien +1,00 % im Mittel, 95-%-Hürde +2,25 % → **knapp nicht bestanden**; Survivorship nach oben. Kauf nach starker **negativer** Reaktion: +0,25 % (nichts).
- Für Regel 3 oben („Gap > 2 ATR → nicht hinterherlaufen“): eigene Daten stützen sie **nicht**; sie bleibt bis zu einem Vorwärtstest unverändert.
