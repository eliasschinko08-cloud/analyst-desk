# Nacht-Arbeitsblock 19./20.12.2026 – Arbeitsliste (Stand wird hier abgehakt)

Grundlage: QUESTIONS.md (14 Fragen, Stilwahl A4, Elemente der Oberfläche, Regeln für den Nacht-Arbeitsblock).
Stilvorlage: `docs/desk/stil/A4_dunkel.html` (dunkel, Standard) und `docs/desk/stil/A5_hell.html` (Hellmodus).
Tokens A4: Grund #121110, Flächen #1C1B19, Linien #2C2A26, Gold-Akzent #E8B54A, Text #CFC8BA, gedämpft #A49D8F;
Schrift Inter, Zahlen JetBrains Mono; Grün/Rot mit Pfeilen.

Abnahme je Abschnitt: `python -m pytest -q`, `python -m tools.desk_check`, Screenshot-Prüfung aller Ansichten
(Skript `alle.js` im Scratchpad bzw. `tools/`-Nachbau), `new Function`-Prüfung aller Skriptblöcke. Erst dann
Push (HEAD:main und HEAD:claude/beautiful-goodall-xxbo0b), App aktualisieren, Läufer informieren.

## Teil 1 – Oberfläche
- [ ] U1 Gestaltungssystem A4: Tokens, Schrift, Hellmodus (Umschalter in den Einstellungen)
- [ ] U2 Seitenleiste (einklappbar, Symbole, Gruppen) + Kopfleiste (große Suche, Ampel, Börsenstatus, Uhrzeit; keine Glocke)
- [ ] U3 Startseite: Depot oben, beste Ideen 5–8, nächste Zahlen, Heute wichtig, Watchlist-Kacheln, Sektor-Heatmap, neue Akten, Vorwärtstest kurz (keine Markt-Kacheln)
- [ ] U4 Aktien-Seite: eine lange Seite mit Sprungleiste (Chart → Urteil → Geschäftszahlen → Bewertung gegen Branche → News & Termine → Akte), Kennzahlen-Kopf, Werkzeug-Leiste, „Kursalarm setzen“, Geschäftszahlen als Grafik + Tabelle, Kerzen mit Volumen
- [ ] U5 Ideen & Radar (Desk-Ideen mit Stand, filterbares Radar, „Warum gesperrt?“, Scalable-Prüfliste) + Vorwärtstest-Bilanz als eigene Seite mit 3 Kennzahlen
- [ ] U6 Märkte (Weltkarte, Markt-Kacheln, Makro, große Heatmap) + Zahlenkalender mit Karte je Firma (Konsens, frühere Kursreaktionen, wichtigste Kennzahl/Thema)
- [ ] U7 Depot (Positionen, Verlauf gegen Index, News je Position, Aufteilung) + Kursalarme (in der App; Handy-Meldung nur Depotwerte über geplanten Lauf; keine Echtzeit)
- [ ] U8 Bereich „Mehr“: Terminal-Befehlszeile, Prognose-Labor/Statistik, Datenbestand/Abrufe, Krypto

## Teil 2 – Daten und Kern
- [ ] D1 Universum: Nasdaq-100 komplett (aus SEC-N-PORT von QQQ), US-Wachstum/KI/Börsengänge ≥ 500 Mio. $; Ticker gegen SEC-Liste prüfen
- [ ] D2 Akten-Entwürfe ausarbeiten
- [ ] D3 GLEIF für fehlende LEI, OpenFIGI ISIN→Ticker, efts.sec.gov für Börsengänge/Ereignisse
- [ ] D4 weitere Datenverbesserungen nach eigenem Urteil

## Protokoll
