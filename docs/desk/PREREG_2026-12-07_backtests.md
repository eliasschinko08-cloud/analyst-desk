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

## Ergebnis 07.12.2026 19:41 – B5, B5v, B6 (Lauf nach dem Nachtrag oben, Daten-Hash fa5c4be9b236)

| ID | OOS-Trades | Ø netto | PF | PF 1,5× Kosten | Placebo-95 % | Urteil |
|---|---|---|---|---|---|---|
| B5 `prognose_hoch` | 147 | +1,57 % | 1,57 | 1,48 | +2,61 % | nicht bestanden (nicht über Placebo) |
| B5v `prognose_alle` | 1.148 | +0,56 % | 1,15 | 1,09 | +1,52 % | nicht bestanden |
| B6 `gpr_spitze` | 182 | +1,56 % | 2,63 | 2,22 | +0,96 % | **bestanden** (nach der Regel) |

Quelle: `docs/desk/backtests.md`, `data/desk/backtests.json`; Pressemitteilungs-Historie `data/desk/pressemitteilungen_historie.csv`
(2.043 Meldungen, 66 Werte, 2015–2026).

**Einschränkung zu B6 (nachträgliche Prüfung, ändert das Urteil nicht, aber seine Aussagekraft):** Die 182 OOS-Trades
stammen aus nur **29 Einstiegstagen** (7 eng verbundene Index-ETFs kaufen am selben Tag) bzw. ≈ **24 nicht überlappenden
Episoden**. Je Einstiegstag: Ø +1,68 % netto, 72 % positiv; zum Vergleich SPY über *alle* 20-Tage-Fenster seit 2022:
Ø +0,88 % brutto, 62 % positiv (eigene Rechnung, Yahoo-Kurse im Desk). Der Vorsprung (≈ 0,8 Pp.) liegt bei ≈ 24 unabhängigen
Fällen und ≈ 4 % Streuung je Trade grob bei **einem Standardfehler** – statistisch nicht belastbar. Dazu kommt Mehrfachtesten:
7 gezählte Varianten, eine besteht.

**Folge (wie vorab festgelegt):** B6 ist nur Kandidat für den **Vorwärtstest im Schattenbuch**. Bei der nächsten Kreuzung
(7-T-Mittel des GPR über dem 90-%-Quantil der vorangehenden 2.520 Tage; Stand 07.12.: 61. Perzentil, kein Signal) trägt
die Tagesanalyse einen Schatteneintrag „B6“ auf SPY ein (Einstieg Eröffnung t + 6 Handelstage, 20 Tage halten). Erst nach
≥ 10 unabhängigen Vorwärts-Episoden wird über eine Annahme geredet. Keine Änderung der Annahme-Regel, kein Echtgeld.

## Nachtrag 10.12.2026 abends – B7 Insider-Cluster marktweit (vor dem ersten Lauf committet)
Anlass: Scout (FIRMA §5, 10.12.) gewichtet Insider-Cluster am höchsten, gestützt nur auf Literatur (`desk/research/insider.md`).
Eigener Test, ob das Signal nach Veröffentlichung, nach Kosten und gegen Zufall etwas bringt. Ausführung, Kosten, IS/OOS-Grenze
(31.12.2021 / 01.01.2022), Placebo (200 Ziehungen, Seed 7) und Bestehens-Kriterien **wie oben, unverändert**.

**Daten:** SEC „Insider Transactions Data Sets“ (Quartals-ZIP, frei; Tabellen SUBMISSION, REPORTINGOWNER, NONDERIV_TRANS),
Quartale 2016Q4 bis zum letzten veröffentlichten. Kurse Yahoo 10 Jahre (`data/desk/history/`, wie B1–B6).

**Ereignis (Cluster):** Form 4, Transaktionscode P (Kauf am offenen Markt), Kurs ≥ 5 $, je Insider Summe ≥ 10.000 $ im Fenster;
≥ 2 verschiedene meldende Personen desselben Emittenten mit Handelstag innerhalb von 10 Kalendertagen. 10b5-1-gekennzeichnete
Meldungen (Feld AFF10B5ONE, erst seit 2023 befüllt) werden ausgeschlossen. Nur Personen, die nicht ausschließlich
„TenPercentOwner“ sind. **Ereignistag = Meldedatum (FILING_DATE) der Meldung, mit der das Cluster vollständig wird**
(Uhrzeit fehlt im Datensatz → Einstieg Eröffnung des **nächsten** Handelstags nach dem Meldedatum, konservativ).
Nach einem Ereignis zählt für denselben Emittenten erst wieder ein neues Cluster nach Ablauf der Haltedauer (keine Überlappung).

**Handel:** Kauf Eröffnung erster Handelstag nach dem Meldedatum, Verkauf Eröffnung 20 Handelstage später. Handelbarkeit vor
dem Einstieg aus Kursen bis zum Vortag: Schluss ≥ 5 $ und Median-Umsatz 60 Tage ≥ 5 Mio. $; sonst Ereignis verworfen.

**Stichprobe (wegen Kursabruf):** aus allen Emittenten mit ≥ 1 Ereignis eine Zufallsauswahl von höchstens 500 Kürzeln
(numpy default_rng, Seed 7, alphabetisch sortierte Liste) – alle Ereignisse dieser Kürzel zählen.

**Varianten:** B7 `insider_cluster` (Regel oben); B7c `insider_cluster_chef` (wie B7, mindestens eine Person mit Titel
CEO/CFO/President/Chief Executive/Chief Financial). Beide zählen im Varianten-Zähler.

**Zusätzlich berichtet (kein Bestehens-Kriterium):** Überrendite gegen SPY im selben Fenster; Ergebnis nach Firmengröße
(Median-Umsatz 60 T unter/über 50 Mio. $).

**Grenzen, vorab benannt:** Survivorship – Yahoo kennt viele inzwischen gestrichene Kürzel nicht; solche Ereignisse fallen weg
(Anteil wird berichtet; Richtung: eher zu gutes Ergebnis). Kürzel im Datensatz = Kürzel zur Meldezeit; spätere Umbenennungen
fehlen ebenso. Kurse nicht dividendenbereinigt. Wachstums-Signal des Scouts (XBRL Frames) ist hier **nicht** testbar
(Frames tragen kein Meldedatum je Wert → Look-ahead-Gefahr).

## Ergebnis 10.12.2026 21:55 – B7, B7c (Lauf nach dem Nachtrag oben, Daten-Hash 50c444210773)
| ID | Ereignisse (Stichprobe) | ohne Kurse | nicht handelbar | OOS-Trades | Ø netto | PF 1,5× | Placebo-95 % | Ø über SPY | Urteil |
|---|---|---|---|---|---|---|---|---|---|
| B7 `insider_cluster` | 1.409 | 360 | 531 | 273 | −0,14 % | 0,89 | +0,99 % | −0,50 % | nicht bestanden |
| B7c `insider_cluster_chef` | 799 | 212 | 308 | 147 | −0,36 % | 0,85 | +1,20 % | −0,47 % | nicht bestanden |

IS (2016–2021) war positiv (B7 +0,73 %, B7c +0,97 % netto je Trade), OOS (ab 2022) nicht – passt zum Zerfall nach Veröffentlichung
(desk/research/insider.md). Survivorship: 160 der 500 Kürzel ohne Yahoo-Kurse (meist gestrichen) → wahres Ergebnis eher schlechter.
Bericht `docs/desk/backtest_b7.md`. **Folge (datiert, vorwärts):** Scout-Gewicht für Insider-Cluster von 3–5 auf 1,5–2,5 gesenkt
(tools/desk_scout.signale); Scout bleibt Vorauswahl zum Lesen. 9 gezählte Varianten, eine (B6) besteht.

## Nachtrag 12.12.2026 – B8 13D-Erstmeldungen marktweit (vor dem ersten Lauf committet)
Anlass: Scout (FIRMA §5) gewichtet neue 13D-Beteiligungen mit 1,5 Punkten (seit 10.12.), gestützt nur auf Literatur (aktivistische
Investoren, z. B. Brav/Jiang/Partnoy/Thomas 2008: positive Ankündigungsrendite). Eigener Test, ob ein Kauf **nach** der Veröffentlichung nach Kosten
und gegen Zufall etwas bringt. Ausführung, Kosten, IS/OOS-Grenze (31.12.2021 / 01.01.2022), Placebo (200 Ziehungen, Seed 7), Handelbarkeit
(Kurs ≥ 5 $, Ø-Umsatz 60 T ≥ 5 Mio. $), Stichprobe (≤ 500 Kürzel, Seed 7) und Bestehens-Kriterien **wie B7, unverändert**.

**Daten:** SEC EDGAR Full-Index `form.idx` je Quartal 2016Q1 bis zum letzten vollständigen Quartal; Formulartypen „SC 13D“ und „SCHEDULE 13D“
(Erstmeldung, **keine** Änderungen /A). Kurse Yahoo 10 J. (wie B7).

**Ereignis:** Jede Meldung (Dateiname) listet im Index alle beteiligten Parteien. **Zielfirma** = die einzige beteiligte CIK, die in der
heutigen SEC-Tickerliste (`company_tickers.json`) ein Kürzel hat; haben null oder mehrere Parteien ein Kürzel → Meldung verworfen (Anteil wird
berichtet). Ereignistag = Einreichungsdatum (Uhrzeit fehlt) → Einstieg Eröffnung des **nächsten** Handelstags, 20 Handelstage halten.
Je Zielfirma erst wieder nach 28 Kalendertagen (Nicht-Überlappung wie B7).

**Variante (genau eine):** B8 `dreizehn_d`. Zählt im Varianten-Zähler.

**Grenzen, vorab benannt:** Survivorship doppelt – die Tickerliste ist von heute (übernommene/gestrichene Firmen fehlen ganz) und Yahoo kennt
gestrichene Kürzel nicht → Ergebnis eher zu gut. Zielfirma per Kürzel-Regel geschätzt (Fehlzuordnung möglich, wenn der Melder selbst börsennotiert
ist und die Zielfirma nicht mehr). Die Ankündigungsreaktion am Meldetag selbst ist bei Einreichung während der Handelszeit nicht Teil des Trades
(konservativ). Kurse nicht dividendenbereinigt. Kein Einfluss auf die Annahme-Regel; Scout-Gewicht wird nur nach einem datierten Nachtrag geändert.
*Umsetzungsvermerk 12.12.2026 (vor dem ersten Lauf):* „Meldung“ = Aktenzeichen (Accession-Nummer). Der Index führt dieselbe Meldung je Partei unter
`edgar/data/<CIK der Partei>/…` – die erste Fassung des Werkzeugs gruppierte nach vollem Pfad und fand so keine Mehrparteien-Meldungen; vor jedem
Kursabruf/Lauf korrigiert (Test). Danach: 13.340 Meldungen, 5.645 ohne Kürzel, 341 mehrdeutig, 5.790 Ereignisse bei 3.351 Zielfirmen. Regel unverändert.

## Ergebnis 12.12.2026 11:05 – B8 (Lauf nach dem Nachtrag oben, Daten-Hash 2ba78c842979)
| ID | Ereignisse (Stichprobe) | ohne Kurse | nicht handelbar | OOS-Trades | Ø netto | PF 1,5× | Placebo-95 % | Ø über SPY | Urteil |
|---|---|---|---|---|---|---|---|---|---|
| B8 `dreizehn_d` | 853 | 98 | 629 | 57 | −4,23 % | 0,34 | +6,74 % | −3,14 % | nicht bestanden |

IS (2016–2021, 68 Trades) +1,32 % netto, OOS negativ – Vorzeichenwechsel wie bei B7. 74 % der Ereignisse nicht handelbar (Kurs < 5 $ oder Umsatz < 5 Mio. $/Tag):
13D-Ziele sind überwiegend kleine Werte. Survivorship → wahres Ergebnis eher schlechter. Bericht `docs/desk/backtest_b8.md`. **Folge (datiert, vorwärts):**
Scout-Gewicht „13D neu“ von 1,5 auf 0,75 gesenkt (`tools/desk_scout.signale`). 10 gezählte Varianten, eine (B6) besteht.

## Nachtrag 12.12.2026 nachmittags – B9 Drift nach starker Zahlen-Reaktion (vor dem ersten Lauf committet)
Anlass: Earnings-Ideen des Desks (ULTA, S) kaufen nach einer starken Reaktion auf Zahlen; Research-Notiz `desk/research/pead.md` erwartet bei Großwerten
**keinen** Drift nach Kosten (Martineau 2022), die Desk-Regel „Lücke > 2 ATR → nicht hinterherlaufen“ ist bisher nur Literatur. Eigener Test.
Ausführung, Kosten, IS/OOS-Grenze (31.12.2021 / 01.01.2022), Placebo (200 Ziehungen, Seed 7), Handelbarkeit und Bestehens-Kriterien **wie oben, unverändert**.

**Daten:** SEC 8-K mit Item 2.02 (`data/desk/earnings_8k.csv`, Annahmezeit der SEC) der US-Einzelaktien des Universums; Kurse Yahoo 10 J.
(`data/desk/history/`, wie B1–B6).

**Ereignis:** Reaktionstag i = erster Handelstag, dessen Handel die Meldung einschließt (`desk_quant.reaction_day`: Annahme vor 09:30 New York → derselbe Tag,
sonst nächster). Überrendite am Reaktionstag AR = Schluss i / Schluss i−1 − SPY desselben Tages. Schwankungsmaß = ATR(14) bis einschließlich i−1 geteilt
durch Schluss i−1. **Signal, wenn AR ≥ 2 × ATR-Anteil** (starke positive Reaktion). Einstieg Eröffnung i+1, 20 Handelstage halten.

**Variante (genau eine):** B9 `ear_hoch`. Zählt im Varianten-Zähler.

**Zusätzlich berichtet (kein Bestehens-Kriterium):** dieselbe Rechnung für AR ≤ −2 × ATR (Kauf nach starker negativer Reaktion, „Gegenbewegung“) – nur
beschreibend, **zählt nicht** als Variante und darf nicht nachträglich zur Hauptregel werden.

**Grenzen, vorab benannt:** Survivorship stark – das Universum sind die **heutigen** Großwerte (Gewinner der letzten 10 Jahre) → Ergebnis eher zu gut.
Kurse nicht dividendenbereinigt. 8-K-Annahmezeiten der SEC können bei sehr alten Meldungen ungenau sein. Kein Einfluss auf die Annahme-Regel.

## Ergebnis 12.12.2026 11:09 – B9 (Lauf nach dem Nachtrag oben, Daten-Hash 61de3c3ad4a5)
| ID | Signale | OOS-Trades | Ø netto | PF | PF 1,5× | Placebo Ø / 95 % | Ø über SPY | Urteil |
|---|---|---|---|---|---|---|---|---|
| B9 `ear_hoch` | 379 | 236 | +2,20 % | 1,83 | 1,73 | +1,00 % / +2,25 % | +1,28 % | **nicht bestanden** (knapp: 0,05 Pp. unter der Placebo-Hürde) |
| `ear_tief` (beschreibend, zählt nicht) | 349 | 241 | +0,25 % | 1,07 | 1,01 | +0,83 % / +2,01 % | −0,56 % | – |

IS +2,86 % netto (136 Trades), OOS +2,20 % – gleiches Vorzeichen, aber nicht über 95 % des Zufalls in denselben Aktien; starke Survivorship (heutige Großwerte)
spricht dafür, dass das wahre Ergebnis schlechter ist. **Folgerung (keine Regeländerung):** (1) Das Urteil bleibt „nicht bestanden“, die Hürde wird nicht
verschoben. (2) Die Desk-Regel „Lücke > 2 ATR → nicht hinterherlaufen“ (`desk/research/pead.md`) wird von diesen Daten **nicht gestützt** – Käufe nach
starker positiver Reaktion waren nicht schlechter als Zufall, eher besser; Käufe nach starker negativer Reaktion („Gegenbewegung“) brachten nichts.
Eine Änderung dieser Regel nur mit eigenem Vorwärtstest (Vorschlag in QUESTIONS.md). 11 gezählte Varianten, eine (B6) besteht.

## Nachtrag 12.12.2026 abends – B10 Rückkauf/Verwässerung (vor dem ersten Lauf committet)
Anlass: Verbesserungsliste 12.12. Punkt 1 (Nutzer „passt alles“); Scout und Akten nutzen Rückkäufe (z. B. RELY, NFLX, AVGO) als Pluspunkt –
bisher ohne eigenen Beleg. Ausführung, Kosten, IS/OOS-Grenze (31.12.2021 / 01.01.2022), Placebo (200 Ziehungen, Seed 7), Handelbarkeit und
Bestehens-Kriterien **wie oben, unverändert**.

**Daten:** SEC XBRL companyfacts (`dei:EntityCommonStockSharesOutstanding`, Deckblatt-Aktienzahl) der aktiven US-Einzelaktien des Universums,
nur Formulare 10-Q und 10-K (inkl. /A nicht), je Meldung (Aktenzeichen `accn`) die Summe über alle Aktiengattungen; Datum = SEC-Feld `filed`.
Kurse Yahoo 10 J. (`data/desk/history/`, wie B1–B9).

**Ereignis:** Aktienzahl-Veränderung = Aktienzahl dieser Meldung / Aktienzahl der Meldung desselben Werts, deren `filed` 300–430 Tage
früher liegt (die mit dem Abstand am nächsten an 365 Tagen) − 1. Ausgeschlossen: |Veränderung| > 40 % (Aktiensplit/Fusion, kein Rückkauf).
**Signal, wenn Veränderung ≤ −2 %** (Netto-Rückkauf über 12 Monate). Einstieg Eröffnung des **zweiten** Handelstags nach `filed`
(Uhrzeit der Meldung unbekannt → konservativ), 20 Handelstage halten; je Wert keine Überlappung (wie strat_dates).

**Variante (genau eine):** B10 `rueckkauf`. Zählt im Varianten-Zähler (danach 12).

**Zusätzlich berichtet (kein Bestehens-Kriterium):** Veränderung ≥ +3 % (Verwässerung) mit derselben Rechnung – nur beschreibend, zählt nicht.

**Grenzen, vorab benannt:** Survivorship stark (heutige Großwerte; Rückkäufer sind oft die Gewinner → eher zu gut). 20 Tage sind kurz für einen
Rückkauf-Effekt (Literatur misst über Jahre, Ikenberry et al. 1995) – ein Durchfallen heißt nur „kein Swing-Signal“. Deckblatt-Zahl weicht je Firma
im Stichtag ab; Kurse nicht dividendenbereinigt. Kein Einfluss auf die Annahme-Regel.

## Ergebnis 12.12.2026 12:28 – B10 (Lauf nach dem Nachtrag oben, Daten-Hash 61de3c3ad4a5)
Zeitangabe korrigiert: Der Nachtrag oben trägt im Titel „abends“, committet wurde er tatsächlich um 12:26 Berlin (Git-Zeit 11:26 UTC), vor dem Lauf.
| ID | Meldungen mit Vorjahr | Signale | OOS-Trades | Ø netto | PF | PF 1,5× | Placebo-95 % | Ø über SPY | Urteil |
|---|---|---|---|---|---|---|---|---|---|
| B10 `rueckkauf` | 3.253 (123 ausgeschl.) | 669 | 334 | +0,89 % | 1,30 | 1,23 | +1,58 % | +0,74 % | **nicht bestanden** |
| `verwaesserung` (beschreibend, zählt nicht) | – | 213 | 84 | +1,45 % | 1,35 | 1,30 | +3,90 % | +2,10 % | – |

61 von 68 US-Werten mit Deckblatt-Aktienzahl (z. B. GOOGL ohne dei-Wert). IS +0,78 % (326 Trades), OOS +0,89 % – positiv, aber nicht besser als
zufällige Tage in denselben Aktien. **Folgerung:** Scout-Bonus „Rückkauf“ datiert 0,5 → 0,25 (`tools/desk_scout.py`); der Malus „Verwässerung ≥ 10 %“
bleibt (vorsichtig, die beschreibende Zeile zählt nicht und ist durch Survivorship geschönt). 12 gezählte Varianten, eine (B6) besteht.

## Nachtrag 12.12.2026 (≈ 15:00 Berlin) – B11 Positionierungs-Extreme der Hebel-Fonds (vor dem ersten Lauf committet)
Anlass: neue Quelle CFTC COT (`tools/desk_positionierung.py`, 12.12.); am 08.12. lagen Hebel-Fonds bei S&P 500/Nasdaq-100 im obersten Zehntel. Die App zeigt
das nur als Information; ob Extreme etwas vorhersagen, wird hier geprüft. Ausführung, Kosten, IS/OOS-Grenze (31.12.2021 / 01.01.2022), Placebo (200 Ziehungen,
Seed 7), Handelbarkeit und Bestehens-Kriterien **wie oben, unverändert**.

**Daten:** CFTC Traders in Financial Futures (Socrata gpe5-46if), Kontrakte „S&P 500 Consolidated“ (13874+) → SPY und „NASDAQ-100 Consolidated“ (20974+) → QQQ,
alle verfügbaren Wochen; Kurse Yahoo 10 J. (`data/desk/history/`). Stichtag Dienstag, Veröffentlichung Freitag 15:30 ET.

**Ereignis:** Netto-Position der Hebel-Fonds (lev_money long − short) / offenes Interesse. Perzentil der aktuellen Woche innerhalb der **vorangehenden** 156 Wochen
(ohne die aktuelle; mindestens 104 Wochen Historie). **Signal (Gegenposition, nur Kauf): Perzentil ≤ 10 %** (Hebel-Fonds extrem netto-short).
Einstieg Eröffnung des ersten Handelstags **nach** dem Veröffentlichungs-Freitag (Stichtag + 4 Kalendertage, dann nächster Kurstag), 20 Handelstage halten;
je Wert keine Überlappung (strat_dates).

**Variante (genau eine):** B11 `cot_hebel_tief` (SPY und QQQ zusammen). Zählt im Varianten-Zähler (danach 13).

**Zusätzlich berichtet (kein Bestehens-Kriterium):** Perzentil ≥ 90 % (Hebel-Fonds extrem netto-long) mit Kauf zur gleichen Ausführung – nur beschreibend.

**Grenzen, vorab benannt:** nur zwei Indizes → wenige Trades (Mindestzahl 40 im OOS möglicherweise verfehlt = nicht bestanden); Hebel-Fonds-Positionen enthalten
Basis-/Arbitragegeschäfte (keine reine Meinung); Placebo zieht zufällige Tage in SPY/QQQ (stark korreliert). Kein Einfluss auf die Annahme-Regel.

## Ergebnis 12.12.2026 15:17 – B11 (Lauf nach dem Nachtrag oben, Daten-Hash 5f3f3f1942af)
| ID | OOS-Trades | Ø netto | PF | PF 1,5× | Placebo-95 % | Ø über SPY | Urteil |
|---|---|---|---|---|---|---|---|
| B11 `cot_hebel_tief` | 35 | +0,16 % | 1,08 | 0,98 | +1,99 % | +0,05 % | **nicht bestanden** (alle vier Kriterien verfehlt) |
| `cot_hebel_hoch` (beschreibend, zählt nicht) | 16 | +0,39 % | 1,20 | 1,09 | +2,87 % | +0,30 % | – |

COT-Historie 2010-06-15 bis 2026-12-08 (861 Wochen je Index). **Folgerung:** Positionierungs-Extreme bleiben in der App reine Information, kein Signal und kein
Filter. 13 gezählte Varianten, eine (B6) besteht.
