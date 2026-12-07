# Ideen-Check 07.12.2026 (Abend, Nutzerauftrag) – erste Ideen, Bitcoin, Anthropic

Stand der Kurse: Yahoo Finance Chart-API, Abruf 07.12.2026 ≈ 18:23 UTC (**intraday, US-Handel läuft noch** – kein
Tagesschluss). Offizielle Auswertung macht `tools/desk_eval` mit den Tagesdaten; diese Notiz ändert keine Regel und kein
Buch. Keine Handlungsempfehlung, Vorwärtstest.

## Desk-Ideen (signals.csv) – Einstieg heute zur US-Eröffnung

| Idee | Einstieg (Eröffnung 07.12.) | Stop / Ziel (Kurs) | Stand ≈ 18:23 UTC | Tagesspanne |
|---|---|---|---|---|
| D-20261205-1 **ULTA** | 675,00 $ | 634,50 $ / 742,50 $ | 663,34 $ (−1,7 %) | 660,10–687,52 $ |
| D-20261205-2 **S** (SentinelOne) | 32,00 $ | 29,12 $ / 36,80 $ | 32,56 $ (+1,8 %) | 31,89–33,57 $ |
| Vergleich SPY | 724,86 $ | – | 720,81 $ (−0,6 %) | 718,98–725,64 $ |

Stop/Ziel = Einstieg × (1 − 6 %/9 %) bzw. × (1 + 10 %/15 %) laut `desk/signals.csv` (eigene Rechnung).

**ULTA** – neue Daten seit der Idee:
- Pressemitteilung Q3 (SEC 8-K, [Ex. 99.1](https://www.sec.gov/Archives/edgar/data/1403568/000110465926134325/ulta-ex99d1.htm)):
  Umsatz +7,8 % auf 3.081,5 Mio. $, vergleichbare Umsätze +5,8 %, verwässertes EPS 5,90 $ (Vorjahr 5,14 $),
  Jahresprognose angehoben (Umsatzwachstum 7,9–8,0 % statt 6,7–7,2 %).
- **Fehler gefunden und behoben:** Der Pressemitteilungs-Leser zeigte in der App „Umsatz +40,5 %“ – das war die
  Bruttomarge („As a percentage of net sales, gross profit increased to 40.5%“). Leser korrigiert
  (`tools/desk_8k.revenue_yoy`, Test `test_revenue_marge_ist_kein_wachstum`), alle 122 gespeicherten Meldungen neu gelesen:
  Umsatz-Treffer gegen SEC XBRL 27 → 29 von 43 (`docs/desk/pruefung_8k.md`).
- Telefonkonferenz Q3 (Alpha Vantage Transkript, 43 Beiträge): Stimmung Unternehmen 0,66, Analysten 0,23 (Skala −1…+1).
- Leerverkaufsanteil am Volumen 49,4 % (FINRA, 04.12.), z-Wert 5 Tage −0,72 → unauffällig.
- 13F (Stichtag 30.06.): 1.019 Melder (−76 ggü. 31.03.), gehaltene Stück +5,4 % – Zahl der Melder sinkt, Bestand steigt.
- Nächste Zahlen geschätzt ≈ 11.03.2027 (SEC-8-K-Rhythmus) → außerhalb der 20 Handelstage.
- Einordnung: Der Erholungstag nach den Zahlen (+5,9 % am 04.12.) läuft heute leicht zurück; Abstand zum Stop 4,3 %.

**SentinelOne (S)** – neue Daten:
- Pressemitteilung Q3 ([Ex. 99.1](https://www.sec.gov/Archives/edgar/data/1583708/000158370826000062/sentineloneq327exhibit991.htm)):
  ARR +21 % auf 1.276,1 Mio. $, Umsatz +21,5 % auf 314,7 Mio. $ (SEC XBRL, Quartal bis 31.10.), verwässertes EPS −0,12 $ (Vorjahr −0,18 $), Prognose angehoben.
- Leerverkaufsanteil 41,2 % (FINRA 04.12.) unter dem 20-Tage-Mittel 50,8 %; 13F 486 Melder (+33), Stück +6,9 %.
- Risiko: Kurs lief vor dem Einstieg schon +26 % in einer Woche (Radar r_1w) – Rücksetzer-Gefahr; Sektor-RS −5 %.
- Nächste Zahlen geschätzt ≈ 11.03.2027 → außerhalb der Haltedauer.

## Schattenbuch und Papierdepot (zählen nicht für das Urteil)

- **X-20261207-1 LLY** (verworfen: Basisrate 0,344 < Break-even 0,40) und Papierdepot **P-20261207-1 LLY** (feste
  Radar-Regel, Score 0,961): Eröffnung heute 1.437,00 $, Stand 1.426,29 $ (−0,7 %).
- **X-20261207-2 HOOD** (verworfen: einzelner Insider, Abwärtstrend): Eröffnung 67,81 $, Stand 68,71 $ (+1,3 %);
  Watchlist-Bedingungen 0/4 (Tief 25.11. 61,26 $ hält, Hoch 01.12. 75,87 $ weit weg, Fed/CPI erst 09./10.12.).

## Bitcoin (Watchlist, Bedingungen 0/4)

| | Wert | Quelle |
|---|---|---|
| Kurs 07.12. ≈ 18:23 UTC | 48.056 $ | Yahoo BTC-USD |
| Tief seit 04.12. | 40.863,93 $ (05.12., Yahoo) bzw. 40.810,66 $ (AV) | Yahoo / Alpha Vantage |
| Hoch 12 Monate | 96.929 $ (Schluss 14.01.2026) | Yahoo, eigene Rechnung |
| Abstand zum Hoch / seit 01.01. | −50 % / −46 % (01.01. 88.732 $) | eigene Rechnung |
| RSI(14, Wilder) | 11,5 (05.12.) → 27,5 (07.12.) | eigene Rechnung aus Yahoo-Schlusskursen |
| 50-/200-Tage-Mittel | 68.448 $ / 70.555 $ | eigene Rechnung |
| in EUR | 42.717 € (07.12., Tagesverlauf), 01.01. 75.540 € (−43 %) | AV DIGITAL_CURRENCY_DAILY |

Bedingungen: 1) höheres Tief über 41.700 $ **nach** der Fed 09.12. – kann vor dem 09.12. per Definition nicht erfüllt
sein; 2) ETF-Zuflüsse an 3 Tagen in Folge – nicht belegt (letzte bekannte Werte Abflüsse, s. Journal 07.12.);
3) Liquidationen < 300 Mio. $/Tag – heute nicht geprüft; 4) Tagesschluss > 50.000 $ – nein (Tageshoch 48.651 $).
**Ergebnis 0/4.** Die Erholung vom Tief beträgt +17,6 %, die Überverkauft-Lage hat sich gelöst (RSI 27,5) – das ist noch
kein höheres Tief. Kursquelle für den späteren Kauf wäre ein Krypto-ETP bei Scalable (0,99 % Aufschlag je Seite, FREE).

## Anthropic

Anthropic, PBC ist **nicht börsennotiert** → weder Desk-Idee noch Kauf über Scalable möglich; kein Wert im Universum.
Kein Börsengang angekündigt, soweit die Quellen des Desks reichen (Amazon beschreibt einen Börsengang nur als
Vertragsfall „in the event Anthropic consummates an IPO“).

Börsennotierte Beteiligung, belegt im Amazon-10-Q Q3 2026
([amzn-20260930.htm](https://www.sec.gov/Archives/edgar/data/1018724/000101872426000040/amzn-20260930.htm), Note
„Non-Marketable Investments“):
- Q3 2023 – Q4 2025: 8,0 Mrd. $ Wandelanleihen; Q2 2026: je 5,0 Mrd. $ Series-G- und Series-H-Vorzugsaktien (ohne
  Stimmrecht); Finanzierungszusage bis 20 Mrd. $ (davon noch 15 Mrd. $), gebunden an Rechenleistungs-Meilensteine.
- Q2 2026: AWS-Vertrag mit Anthropic um > 100 Mrd. $ über 10 Jahre erweitert.
- Aufwertungen der Anthropic-Vorzugsaktien in 9 Monaten 2026: ≈ 62,8 Mrd. $ (in „Other income“, nicht operativ);
  Buchwert privater Beteiligungen (v. a. Anthropic und OpenAI) 143,7 Mrd. $ am 30.09.2026.
- Alphabet nennt in seinem 10-Q Q3 2026 den Namen nicht („a private company“) → für Alphabet keine belegte Zuordnung.

Folgerung für den Desk: Ein „Anthropic-Ersatz“ über AMZN wäre eine **Amazon**-Idee (Handel, AWS, Werbung) mit
Bewertungseffekt aus Anthropic-Finanzierungsrunden, kein reiner Anthropic-Zugang. AMZN steht im Universum; Radar 04.12.:
0,62 (RS 3M +4 %, −11 % vom Hoch, unter 50-Tage-Linie) – kein Kandidat nach der Annahme-Regel. Nächste Zahlen geschätzt
≈ 04.02.2027. Ein möglicher Börsengang von Anthropic gehört in den Kalender, sobald eine Primärquelle (S-1 bei der SEC)
existiert.

## KORREKTUR 07.12.2026 abends – Anthropic ist börsennotiert

Der Abschnitt „Anthropic“ oben ist **falsch** („nicht börsennotiert, kein Börsengang angekündigt“). Ich hatte nur den Amazon-10-Q
(Stand 30.09., eingereicht 30.10.) geprüft. Der Nutzer wies darauf hin; Prüfung an der Primärquelle:
- SEC: Anthropic, PBC, CIK 2130357, Ticker **ANT**, Nasdaq ([Einreichungen](https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0002130357)).
  Prospekt 424B4 vom 18.11.2026 ([anthropicpbc-424b4.htm](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm)):
  Ausgabepreis **83,00 $**, 956.351.354 Class-A-Aktien neu + 23.648.646 von Altaktionären; Google kauft parallel 120.481.927 Class-N-Aktien
  (ohne Stimmrecht) zu 83 $. Sperrfristen: Rule-701-Aktien (Mitarbeiter) 90 Tage → ≈ 16.02.2027; Market-Standoff 180 Tage → ≈ 17.05.2027
  (eigene Rechnung ab 18.11.2026; „subject to certain exceptions“).
- Kurse (Yahoo, Nasdaq): erster Schluss 19.11. 97,17 $ (Eröffnung 111,50 $), Tief 73,85 $ (25.11.), Schluss 04.12. 126,00 $, 07.12.
  intraday 116,46 $. Tagesrenditen seit Notiz: Standardabweichung 7,4 %, Ø Tagesspanne 11,2 % (eigene Rechnung, 13 Handelstage).
- Folge für den Desk: ANT auf die Watchlist (s. dort). Keine Idee: < 20 Handelstage Historie (Radar/ATR/Basisrate nicht berechenbar),
  Sperrfrist-Termine, KONZEPT „kein Hebel“. Lernpunkt: Bei „nicht börsennotiert“ immer zuerst `sec.gov/files/company_tickers.json`
  prüfen, nicht aus einem älteren Bericht schließen.
