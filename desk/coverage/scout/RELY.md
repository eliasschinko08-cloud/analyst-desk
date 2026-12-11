# RELY – Remitly Global (Finanzen · Zahlungsdienste/Auslandsüberweisungen) · zuletzt aktualisiert: 2026-12-11

**Status:** (Ablage `desk/coverage/scout/` bis zur Aufnahme ins Universum) – Scout-Kandidat (Platz 1 der Scout-Liste 10.12.), **nicht im Universum** – eine Idee setzt erst eine Universumszeile mit Commit voraus
(FIRMA §6, PLAN_SITZUNGEN). Akte angelegt im Aufbau 11.12. aus Primärquellen (SEC).

## These (falsifizierbar)
Wachstumsunternehmen mit frischer Profitabilität (Nettogewinn Q3 67,6 Mio. $ nach 8,8 Mio. $) hebt die Jahresprognose an, erhöht den Rückkauf auf
500 Mio. $, und CEO plus ein Direktor kaufen danach am offenen Markt. Hält das Wachstum ≥ 20 % und kommt der Kurs nicht unter die Kaufkurse der
Insider (≈ 21,8 $) zurück, ist die Neubewertung nicht abgeschlossen. Widerlegt bei Prognosekürzung im Q4-Bericht oder Schluss unter 21,78 $.

## Kennzahlen Q3 2026 (bis 30.09.2026, gemeldet 04.11.2026 – [SEC 8-K Ex. 99.1](https://www.sec.gov/Archives/edgar/data/1782170/000162828026070130/rely3q26-earningspr.htm))
| Umsatz | Wachstum J/J | Sendevolumen | aktive Kunden | Nettogewinn | Adj. EBITDA |
|---|---|---|---|---|---|
| 509,8 Mio. $ | +22 % | 24,4 Mrd. $ (+25 %) | 10,3 Mio. (+17 %) | 67,6 Mio. $ (Vj. 8,8) | 120,8 Mio. $ (+97 %) |
XBRL-Gegenprobe (Scout, CY2026Q3): Umsatz 509,839 Mio. $, Wachstum +21,5 % (Vorquartal +20,2 %) – Beschleunigung.

## Ausblick (04.11.2026, gleiche Quelle)
GJ26: Umsatz 1,989–1,991 Mrd. $ (+22 %), Adj. EBITDA 441–443 Mio. $; Q4: Umsatz 531–533 Mio. $ (+20–21 %), Adj. EBITDA 104–106 Mio. $. Prognose
**angehoben** (Überschrift der Mitteilung). Rückkaufprogramm von 200 auf 500 Mio. $ erhöht.

## Bewertung
Offen (kein freier Konsens im Desk). Börsenwert nicht geprüft.

## Katalysatoren & Termine
- Q4/GJ26-Zahlen: Termin offen (Vorjahresmuster: Q3 am 04.11., Q2 am 05.08. → Q4 vermutlich Ende Feb. 2027, **zu bestätigen**).
- 8-K 30.10.2026 (Items 1.01/2.03: Kreditvertrag) – Inhalt nicht gelesen.

## Flows
- **Insider-Cluster:** CEO Sebastian Gunningham kauft 50.000 St. à 21,78 $ ≈ 1,09 Mio. $ (30.11.2026, [Form 4](https://www.sec.gov/Archives/edgar/data/1782170/0001392259-26-000009.txt));
  Direktorin Margaret Smyth 4.384 St. à 22,80 $ ≈ 0,10 Mio. $ (03.12.2026, [Form 4](https://www.sec.gov/Archives/edgar/data/1782170/0001321591-26-000007.txt)).
- Einordnung: Test B7 (Insider-Cluster marktweit 2016–2026) **nicht bestanden** – ein Cluster allein ist kein belegter Vorteil (`docs/desk/backtest_b7.md`).

## Technik (Yahoo, Schluss 09.12.2026)
24,55 $, über 50T (23,29 $) und 200T (21,74 $), −12 % vom 52-W-Hoch, 3 M +12 %; ATR 4,5 % je Tag; Umsatz ≈ 68 Mio. $ je Tag (20 T).
Radar-Vorschlag (eigene Rechnung, `desk_quant.suggest_levels`): Stop 8,9 % / Ziel 14,9 % / 20 Tage, **Basisrate 0,329 gegen Break-even 0,391**.

## Risiken / Invalidierung
Regulierung von Auslandsüberweisungen (US-Remittance-Steuer, Migrationspolitik), Wettbewerb (Wise, Western Union), Wechselkurse; Schluss unter
dem CEO-Kaufkurs 21,78 $; Prognosesenkung.

## Desk-Historie
Scout-Protokoll (Vorwärtstest der Scout-Liste, `desk/scout_log.csv`); keine Desk-Idee.
