# QUESTIONS – Nutzer-Entscheidungen und offene Fragen (neueste gehen vor)

## 05.12.2026 – Nutzer-Entscheidungen
- 09:31: Analyst-Desk (Nachrichten-/Marktanalyse → Signale, Ausführung durch den Nutzer bei Scalable) und SwingBot parallel;
  „keine halbherzige Research, sondern wirklich wie ein Team aus Analysten (Markt, Paper, Quartalszahlen)“.
- 09:33: Hauptfokus auf den Analyst-Desk; SwingBot läuft mit den besten Strategien weiter (unverändert K40, K36+HMM, K21).
- Erledigt 05.12.: Bot-Sitzungen 12:00/21:41 pausiert; eigene Desk-Abendanalyse Mo–Fr 22:41 angelegt; Wochenbericht auf Desk
  umgestellt (Nutzer 11:42 „Wochenbericht umstellen“).

## Analyst-Desk: Krypto-ETP-Kosten bei Scalable (Info/Bitte, 05.12.2026, keine Eile)
Krypto-ETPs sind im Desk-Universum, aber für Ideen **gesperrt**, bis die Handelskosten belegt sind (KONZEPT-Nachtrag 05.12. 10:57;
bis dahin rechnet die Auswertung konservativ mit 2 % je Runde). Die Scalable-Webseite nennt nur Produkte und TER, keine Spreads/Aufschläge.
Falls du magst: in der Scalable-App bei einem Krypto-ETP (z. B. CoinShares Physical Bitcoin, ISIN GB00BLD4ZL17) Ordergebühr und
angezeigten Spread notieren und hier eintragen. Ohne Antwort bleibt Krypto einfach gesperrt – XETRA-/EU-Aktien sind freigegeben.
- 11:38: Alle interessanten Funde automatisch auf die Watchlist und per Push melden (umgesetzt: desk/watchlist.md, Push-Abschnitt „Neu auf der Watchlist“).
- 11:41: „Arbeite ab jetzt selbständig in den Sitzungen weiter daran, um es zu verbessern und die Empfehlungen zu testen, ob sie
  funktionieren.“ → Sitzungen arbeiten eigenständig (Aufbau täglich, Tages-/Abendanalyse werktags); Tests der Empfehlungen
  über tools/desk_eval.py (SPY, Placebo, Schattenbuch, Brier, Depot 10.000 €) nach der festen Annahme-Regel.

## Analyst-Desk: Was die Forschung zu Earnings-Ideen sagt (Info, 06.12.2026, keine Entscheidung nötig)
Die neue Research-Bibliothek (`desk/research/README.md`) zeigt: Der klassische „Drift nach Quartalszahlen“ (PEAD) ist bei großen
US-Aktien seit etwa 2006 kaum noch nachweisbar (Martineau 2022), Analysten-Revisionen ebenso (Altınkılıç et al. 2016); am besten belegt
sind gehäufte Insider-Käufe. Der Desk nutzt Zahlen daher ab jetzt nur noch als Richtungsfilter zusammen mit einem zweiten Muster
(Insider-Käufe oder Branchenstärke) – das steht so auf der Watchlist. Die feste Annahme-Regel bleibt unverändert; falls sich das
bewährt, folgt ein datierter KONZEPT-Nachtrag. Wenn du lieber weiter reine Zahlen-Ideen sehen willst: hier kurz eintragen.

## Analyst-Desk: Wochenbericht 06.12.2026 – Vorschlag FOMC-/CPI-Filter (❓, keine Eile)
Bericht: `docs/desk/wochenberichte/2026-12-06.md`. Vorschlag: Ideen mit Einstieg an einem FOMC- oder CPI-Tag zusätzlich mit
„Einstieg am Folgetag“ im Schattenbuch führen (nur Messung, keine Regeländerung); nach 40 Fällen entscheiden. Grundlage: Knox &
Vissing-Jorgensen (FEDS 2026-023), `desk/research/2026-12-06.md`. ❓ Einverstanden? (Antwort hier eintragen.)

## 06.12.2026
- 17:38/17:46: App weiter ausbauen (Datenbank, Trades, alles drum und dran), selbständig ohne Rückfragen.
- 17:48/17:49: Eigenes Projekt/Repo für den Desk; Umzug automatisch.
- 17:29: Privates ETF-Fundament 7.000 € im Vanguard FTSE All-World (IE00BK5BQT80); Trading-Budget 10.000 €.
