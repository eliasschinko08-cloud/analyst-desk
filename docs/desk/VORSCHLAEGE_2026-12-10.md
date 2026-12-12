# Verbesserungsvorschläge (10.12.2026 spät, Entwickler-Sitzung)

Alle kostenlos. **A** = kann der Desk selbst umsetzen (ständige Erlaubnis FIRMA §4b), **N** = braucht deine Entscheidung.

## Daten und Analyse
1. **A – SUE marktweit:** Gewinnüberraschung ohne Analystenschätzung (saisonaler Zufallspfad, wie im Universum) für alle US-Firmen aus
   SEC XBRL Frames (Gewinn je Aktie je Quartal) → weiteres Scout-Merkmal. Bedingung: erst historisch testen; Frames tragen kein
   Meldedatum, daher Meldedatum aus dem Quartalsindex (10-Q/10-K) zuordnen, sonst Look-ahead.
2. **A – Kurs-Screen marktweit:** Yahoo-Kurse für die ≈ 1.500 liquidesten US-Werte, verteilt über die Woche (Drosselung), dann
   Momentum/52-Wochen-Hoch/Trend für den ganzen Markt statt nur für die besten 60 Scout-Signale.
3. **A – 8-K-Ereignisse marktweit:** neue 8-K mit Items 1.01 (großer Vertrag), 2.01 (Zukauf), 5.02 (Chefwechsel) aus dem
   Quartalsindex + SEC submissions → Ereignisliste im Scout; zuerst als Information, Test wie B5.
4. **A – Leerverkaufsvolumen marktweit:** Die FINRA-Tagesdatei (schon freigegeben) enthält alle US-Kürzel → Zusatzmerkmal
   „Leerverkaufsanteil weicht stark ab“ für Scout-Kandidaten (Risiko-Hinweis, kein Kaufsignal).
5. **A – Merkmals-Labor für den Scout:** Nach 40 abgeschlossenen Scout-Einträgen je Signal (Insider, 13D, Wachstum, Rückkauf, Marge)
   den Rang-Zusammenhang mit der 20-Tage-Überrendite messen; Gewichte erst danach (datiert, vorwärts) anpassen.
6. **A – Scout-Schattenbuch:** die ersten 3 Scout-Kandidaten je Tag zusätzlich mit festen Stop/Ziel aus dem Radar-Vorschlag
   (2 ATR / 1,67×) simulieren – vergleichbar mit Ideen, Radar und Papierdepot.
7. **N – Europa-Insider (Directors' Dealings):** BaFin-Datenbank ist in der Umgebung gesperrt. Freigabe des Hosts würde die
   DAX-Werte gleichwertig zum US-Scout machen – vorher Nutzungsbedingungen prüfen (du im Browser).
8. **A – Historische Tests für weitere Scout-Signale** (nach B7): 13D-Ereignisse (B8, gleiche Datensätze, frei) und
   Rückkäufe/Verwässerung (B9, mit Meldedatum aus dem Index).

## Abläufe und Zuverlässigkeit
9. **N – Wochenlimit schonen:** Am 08./09.12. fielen Läufe wegen des Wochenlimits aus. Vorschlag: Abendanalyse nur an Tagen mit
   Zahlen im Universum oder großer Nachrichtenlage voll, sonst Kurzlauf (Daten + Watchlist + Papierdepot, ≈ ein Drittel der Arbeit).
10. **A – Ausfall-Alarm:** Fehlt ein geplanter Lauf im Gesundheitsprotokoll länger als 3 Stunden, meldet die nächste Sitzung das
    oben in der Push-Nachricht (heute nur in der App sichtbar).
11. **A – Tageslauf schneller:** unabhängige Quellen parallel abrufen (FRED, SEC, FINRA, GDELT) – spart ≈ 5–8 min je Lauf.

## App
12. **A – Wertpapier-Seite für Scout-Werte:** Kurschart, Insiderkäufe, Steckbrief auch für Werte außerhalb des Universums
    (heute nur Link zur SEC-Meldung).
13. **A – Startseite:** „Scout: 3 stärkste Kandidaten“ als eigene Kachel unter den Ideen (klar als Kandidat, nicht Idee, markiert).
14. **N – Benachrichtigung:** Sollen starke Scout-Funde (z. B. ≥ 3 Insider-Käufer inkl. CEO) eine eigene Push-Zeile bekommen?

## Entscheidungen des Nutzers (11.12.2026)
- Punkt 7 (BaFin): **ja** – Host-Freigabe `portal.mvp.bafin.de` beantragt; Abruf erst nach Freigabe und Prüfung der Nutzungsbedingungen/robots.txt.
- Punkt 9 (Kurzlauf am Abend): **ja** – umgesetzt (`tools/desk_abend.py`, desk/README.md).
- Punkt 14 (Push-Zeile Scout): **ja** – umgesetzt (`desk_scout.starke_funde`).

## Umgesetzt (12.12.2026, Entwickler-Sitzung)
- Punkt 10 Ausfall-Alarm: Startzeile im Laufprotokoll, `desk_health` meldet „abgebrochen“, Tageslauf druckt Hinweis für die Push-Nachricht.
- Punkt 11 Tageslauf schneller: Quellen in drei Gruppen parallel (Yahoo | SEC | übrige).
- Punkt 12 Wertpapier-Seite für Scout-Werte: Kurschart (50/200 Tage) und Scout-Signale für die 20 besten handelbaren Kandidaten, Links aus SCOUT.
- Punkt 13 Startseite: Kachel „Scout: stärkste Kandidaten“ (3 handelbare, klar als Kandidat markiert).
