# Recherche 19.12.2026 – freie Quelle für Jahreszahlen deutscher Werte

Anlass: Der ESEF-Leser (`tools/desk_esef.py`, filings.xbrl.org) findet für deutsche Firmen keine Berichte – die Entities
(SAP, Siemens, Allianz …) existieren dort, haben aber 0 Berichte. Gesucht: frei, ohne Schlüssel, ohne Sperren zu umgehen.

| Kandidat | Ergebnis | Entscheidung |
|---|---|---|
| filings.xbrl.org | 0 DE-Berichte (Filter `country=DE` → 0 Treffer, kein Syntaxfehler) | bleibt Primärquelle für übriges Europa |
| Unternehmensregister / Bundesanzeiger | Pflichtablage der ESEF-Berichte, aber keine dokumentierte Schnittstelle, Captcha | nein (Desk-Entscheidung 07.12.2026) |
| Investor-Relations-Seiten der Firmen (ESEF-ZIP) | Primärquelle, aber ~38 einzelne Hosts mit eigenen robots/Bedingungen, Hosts nicht freigegeben | später möglich, nur nach Freigabe je Host |
| **SEC EDGAR companyfacts** (data.sec.gov, erlaubt) | 20-F mit IFRS-XBRL: **SAP** (CIK 1000184, GJ 2025 vom 26.02.2026), **Deutsche Bank** (1159508), **Fresenius Medical Care** (1333141). Telekom, Infineon, Daimler: alte, abgemeldete Einträge ohne aktuelle Zahlen | **ja – Primärquelle** für diese 3 |
| **Yahoo Finance Fundamentals-Zeitreihen** (query1.finance.yahoo.com, erlaubt, schon für Kurse genutzt) | alle 38 übrigen DAX-Werte, Jahres- und Quartalswerte, ohne Schlüssel, offener User-Agent reicht | **ja – als gekennzeichnete Sekundärquelle** |
| Finnhub (Schlüssel vorhanden) | `financials-reported` nur SEC; Grundkennzahlen nur als Quoten, keine absoluten Beträge | nein |

## Qualität der Sekundärquelle (gemessen, nicht geschätzt)
`tools/desk_de_zahlen.py` holt Yahoo zusätzlich für alle Werte mit Primärdaten (82 ESEF + 3 SEC) und vergleicht gleiche
Perioden in gleicher Währung (`data/desk/de_zahlen/abgleich.csv`). Anteil der Fälle mit |Abweichung| ≤ 1 %:

| Kennzahl | Vergleiche | ≤ 1 % |
|---|---|---|
| Eigenkapital | 290 | 96,6 % |
| Jahresergebnis | 198 | 96,5 % |
| Operativer Cashflow | 184 | 96,7 % |
| Umsatz | 165 | 80,6 % – Rest meist Definitionsfragen (Diageo brutto/netto Verbrauchsteuern, AXA, Investor AB, Banken) |
| Operatives Ergebnis | 136 | 21,3 % – Median-Abweichung 5,1 %; Yahoo rechnet nach eigener Definition |

**Folge für die App:** Bei Yahoo-Werten werden operatives Ergebnis und Marge **nicht** gezeigt; Feld trägt die gelbe Marke
„Sekundärquelle Yahoo“, die Fußnote nennt die Messwerte. Stichproben: SAP 2024 Umsatz 34,18 Mrd. €, op. Ergebnis 4,67 Mrd. €
(SEC 20-F); Siemens GJ bis 30.09.2025 Umsatz 78,91 Mrd. € (Yahoo) – beides passt zu den Geschäftsberichten.

Auffrischen: `python -m tools.desk_de_zahlen` (≈ 3–4 min mit Abgleich, `--ohne-abgleich` ≈ 1 min). Nicht im Tageslauf.
