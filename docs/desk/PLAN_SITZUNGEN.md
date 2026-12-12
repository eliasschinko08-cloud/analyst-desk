# Plan für die automatischen Sitzungen (Stand 10.12.2026 spät, Entwickler-Sitzung)

Gilt ab 11.12.2026, bis ein neuer Plan ihn ersetzt. Die Läufer-Sitzungen lesen HANDOFF.md oben; dort steht der Verweis auf diese Datei.
Grundsätze unverändert: CLAUDE.md, KONZEPT (Annahme-Regel), nichts erfinden, nichts was Geld kostet, keine Orders.
Zeiten Berlin. Laufzeit-Hinweis: Der Tageslauf `python -m tools.desk_daily` dauert online ≈ 15 min (Tagesanalyse 10.12.: 13:39–13:54),
mit Scout-Abruf (Aufbau, Abend) bis ≈ 35 min.

## Feste Abläufe je Sitzung

### Aufbau – täglich 10:47 (fertig bis 13:30)
1. Tageslauf online **mit Scout** (Standard außerhalb der Tagesanalyse): Insider-Käufe marktweit (5 Tage), 13D, Wachstum, Kandidaten,
   Kurse des Scout-Protokolls, Steckbriefe. Prüfen: `✗`-Zeilen, `docs/desk/datenqualitaet.md` (Bereich „Scout“).
2. Aufbauplan FIRMA §5 von oben (Liste unten „Aufbau-Reihenfolge“).
3. Coverage: für jeden Scout-Kandidaten der ersten 5, der ins Universum kommen soll, eine Akte `desk/coverage/<TICKER>.md` (Primärquellen
   aus dem Steckbrief: 8-K, 10-Q, Form 4). Aufnahme ins Universum = eigene Zeile in `desk/universe.csv` + Commit **vor** jeder Idee.
4. HANDOFF oben, App veröffentlichen.

### Tagesanalyse – Mo–Fr 13:39 (Papierdepot-Idee und Ideen vor 15:25 gepusht)
1. Tageslauf online **ohne Scout-Abruf** (automatisch), dann sofort committen/pushen (Papierdepot-Beleg).
2. Pflichtteile wie bisher (Ampel, Nachrichten, Zahlen, Flows, Technik, Red Team, Risiko-Freigabe, Bitcoin x/4).
3. **Neu – Scout-Durchsicht im Journal (Abschnitt „Scout“):** die ersten 5 handelbaren Kandidaten aus App → SCOUT bzw.
   `data/desk/scout/steckbriefe.json`. Je Wert 2–3 Sätze: Warum kauften die Insider (Kurs seit Kauf, Anlass im 8-K?), ist das Wachstum
   eigen oder gekauft (8-K Item 2.01), Verwässerung? Ergebnis: verwerfen / Watchlist (mit Bedingung, Ablauf) / Aufnahme ins Universum
   vorschlagen (Aufbau legt Akte an). **Nie direkt als Idee.**
4. Radar und Scout getrennt halten: Radar = Universum, Scout = ganzer US-Markt.

### Abendanalyse – Mo–Fr 22:41
1. Tageslauf online **mit Scout** (holt die Form-4-Meldungen des Tages). **Seit 11.12.: Zeile „Abendanalyse: VOLL/KURZ“ am Ende
   befolgen** (desk/README.md); im Kurzlauf nur Daten, offene Ideen/Papierdepot/Alarme, kurzer Journal-Abschnitt, Push.
2. (nur voll) Zahlen nach Börsenschluss (nächste Woche siehe Kalender unten), Ideen 0–3 für die Eröffnung morgen.
3. Neue Scout-Kandidaten mit Insider-Cluster **nach** einem Zahlentermin besonders ansehen (Kauf nach Zahlen = Management sieht Wert).

### Wochenbericht – So 17:34
Zusätzlich zu den bisherigen Teilen:
- **Scout-Protokoll:** Einträge, abgeschlossene (20 Handelstage), Ø gegen SPY mit 90-%-Band (App → SCOUT, `desk_scout.auswertung`).
- B7 ist nicht bestanden (10.12.): Scout-Protokoll ist der einzige Beleg, der zählen kann – Stand nennen.
- Datenqualität „Scout“ der Woche (Gegenprobe Frames ↔ Quartalszahlen).

## Termine der nächsten Wochen (aus `desk/kalender.md`, dort Status prüfen)
| Datum | Was | Wer |
|---|---|---|
| Do 10.12. abends | COST Q1 (sekundär) | Abendanalyse 10.12. |
| Mo 14.12. abends | ORCL Q2 (bestätigt 11.12., Oracle IR; Call 16:00 ET) | Abendanalyse 14.12. |
| Do 17.12. abends | MU Q1, NKE Q2 (bestätigt) | Abendanalyse 17.12. |
| Mo 21.12. | Befesa in den MDAX (kein Universumswert) | – |
| ≈ 18.12. | ANT (Börsengang 19.11.) erreicht 20 Kurstage → Aufnahme prüfen | Aufbau |
| Mi 13.01.2027 | CPI Dezember | Tagesanalyse |
| 14./15./19.01. | JPM, BAC, GS Q4 | Tages-/Abendanalyse |
| Mi 27.01.2027 | FOMC | Tagesanalyse |
| Anfang Jan. | Arbeitsmarktbericht Dezember – Termin auf bls.gov prüfen (vor 04.01.) | Aufbau |

## Aufbau-Reihenfolge (ab 11.12., je Lauf so weit es geht; Haken in FIRMA §5)
1. ~~Terminal Punkt 5: Nachrichten-Leiste~~ erledigt 11.12. (FIRMA §5).
2. ~~B7 auswerten~~ erledigt 10.12. spät: **nicht bestanden**, Scout-Gewichte datiert gesenkt (FIRMA §5 Scout Punkt 7). Nächster Test:
   ~~B8 13D-Ereignisse~~ erledigt 12.12.: **nicht bestanden** (OOS Ø −4,23 %, 57 Trades), Scout-Gewicht 13D datiert auf 0,75 gesenkt. **B9 Drift nach Zahlen-Reaktion erledigt 12.12.: knapp nicht bestanden** (Vorschlag Vorwärtsmessung in QUESTIONS). Nächster Test:
   ~~B10 Rückkauf/Verwässerung~~ erledigt 12.12.: **nicht bestanden** (OOS +0,89 % < Placebo-95 % +1,58 %), Scout-Bonus Rückkauf 0,5 → 0,25.
   Danach **Verbesserungsliste 12.12. in FIRMA §5** abarbeiten (Reihenfolge dort). Neue historische Tests nur mit neuem Anlass (Variantenzähler 12).
3. **Scout-Kandidaten → Coverage:** 3–5 Akten je Lauf für die stärksten Scout-Werte (Primärquellen). 11.12.: RELY, GKOS (`desk/coverage/scout/`); **CHYM am 12.12. ins Universum aufgenommen** (Akte `desk/coverage/CHYM.md`); SEI/FIVN verworfen (Journal 11.12.).
4. ~~Wirtschaftskalender mit Erwartung/Ist~~ erledigt 12.12. – Termine in `desk/wirtschaftskalender.csv` pflegen, Erwartung nur mit Quelle.
5. Coverage-Akten für Universumswerte ohne Akte (bisher 14 Akten bei 150 Werten).
6. DAX/EU-Zahlentermine (IR-Seiten) – ohne Termin bleiben Nicht-US-Werte im Radar gesperrt. 11.12.: SAN.PA 28.01., OR.PA 11.02. bestätigt; MRK.DE/FRE.DE ohne bestätigten Termin; nächste QIA.DE, HEN3.DE, SHL.DE, IBE.MC.

## Push-Nachricht (alle Läufe, seit 11.12.)
Starke Scout-Funde aus dem Tageslauf als eigene Zeile „Scout-Fund (Kandidat, keine Idee): …“; ohne Fund keine Zeile.

## Was die Sitzungen NICHT tun
Keine Ideen aus Scout-Werten ohne Universumszeile und Akte; keine Änderung von Scout-Gewichten ohne datierten Nachtrag;
kein Abruf von gesperrten Hosts; keine Orders; keine Zugangsdaten.
