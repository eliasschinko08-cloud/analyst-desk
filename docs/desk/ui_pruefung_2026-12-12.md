# Oberflächen-Prüfung 12.12.2026 (Terminal `app/desk/index.html`)

Vorgehen: alle 22 Ansichten (Start, Modelle, Scout, Screener, Radar, Desk-Ideen, Papierdepot, Mein Depot, Watchlist,
Instrumente, Meldungen, Strategietests, Analysen, Akten, Research, Markt & Makro, Termine, Daten & Läufe, Regeln & Team,
Wertseiten ORCL / SAN.PA / RELY) automatisch im Browser (Playwright/Chromium) geöffnet, je **Hell 1300 px**, **Dunkel 1300 px**,
**Hell 390 px** und **Dunkel 390 px** ganzseitig fotografiert und geprüft auf: JS-Fehler, seitliches Scrollen, Elemente
außerhalb des Bildschirms, leere Felder, „NaN/undefined“. Danach jedes Bild von Hand angesehen.

Ergebnis Schlusslauf (nach den Korrekturen): **4 × 22 Ansichten, 0 JS-Fehler, 0 × seitliches Scrollen, 0 leere Felder.**
(„null“ in Research ist das deutsche Wort im Text, kein Fehler.) Tests: 158 bestanden, `desk_check` ok.

## Mängel und Behebung

| # | Mangel (vorher) | Wo | Behebung | Geprüft |
|---|---|---|---|---|
| 1 | Diagramme wurden auf dem Handy nur verkleinert → Schrift 5–9 px, Achsen abgeschnitten (Sektor-Rotation: „ımmunikation“) | Start, Modelle, Radar, Wertseite | Diagramme werden jetzt in echter Pixelbreite gezeichnet, wenn der Platz schmaler als die Vorgabe ist (`fitW`/`scrW`); die pauschale 20-px-Regel entfällt; Neuzeichnen bei Breitenänderung | 390 + 1300 px |
| 2 | Sektor-Rotation: Werte-Spalte rechts überlappte die Balken | Start | eigene Werte-Spalte; auf dem Handy nur 1 M (3 M bleibt als dünner Balken) | ja |
| 3 | „Ist gegen Konsens“: am Desktop winzige Balken neben großem Ring; auf dem Handy Ring bildschirmfüllend, Beschriftungen überlappend | Wertseite | untereinander angeordnet, Ring max. 170 px, Beschriftung zweizeilig (Quartal / EPS) | ja (Bild) |
| 4 | Radar-Landkarte auf dem Handy unlesbar, Kürzel rechts abgeschnitten | Radar | Pixelbreite, Kürzel am rechten Rand links vom Punkt, auf dem Handy 6 statt 10 Beschriftungen, keine Beschriftung unter der Eckenbeschriftung | ja (Bild) |
| 5 | Monte-Carlo und Ideen-Rechner: y-Achse abgeschnitten, Achsentext überlappend | Modelle | Pixelbreite, kürzere Achsenbeschriftung bei < 480 px, Preisleiter skaliert mit | ja |
| 6 | Handy-Tabellen (Karten-Darstellung): Etikett klebte am Wert („MarktS&P 500“), mehrteilige Zellen zerfielen in Spalten (Insider, Kauf/Datum, Basisrate „27,9 % 50%BE“), Quelle ragte 2 px über den Rand | alle Tabellen mit Karten-Darstellung | Etikett links, Wert rechts (Block statt Flex), erste Zelle als Kopf ohne Etikett, lange Texte (Warum, Titel, Feststellung …) linksbündig unter dem Etikett, Umbruch langer Wörter | ja |
| 7 | Monitor (Markt & Makro): Spalten 1 T / 1 W / 1 M auf dem Handy ohne Etikett | Markt & Makro | Etiketten „1 Tag / 1 Woche / 1 Monat“ | ja |
| 8 | Navigation auf dem Handy: vier umbrochene Reihen, rechts abgeschnitten („Watchli“, „Scout (ganzer US-Markt“) | alle | eine wischbare Zeile; der aktive Bereich wird automatisch in Sicht gerollt | ja |
| 9 | Ampel-Karte: Titel lief unter die drei Lampen | Start | Abstand rechts 68 px | Hell + Dunkel |
| 10 | Prozentzeichen und Einheiten brachen allein in die nächste Zeile („39,2⏎%“, „Mrd.⏎$“) | überall | geschütztes Leerzeichen in `pct`, `pc`, `usd` | ja |
| 11 | Wertseite „Letzte Pressemitteilung“: Kernsatz zeigte Kopfzeilen der SEC-Anlage (Dateiname, Kontakt-Telefon, E-Mail) | Wertseite | Kopfzeilen werden übersprungen; ohne brauchbaren Satz entfällt die Zeile | ja |
| 12 | Ersatz-Markdown (wenn cdnjs nicht lädt): harte Zeilenumbrüche mitten im Satz | Akten, Analysen | einfache Zeilenumbrüche wie Markdown als Leerzeichen, zwei Leerzeichen = Umbruch | ja |

## Bewusst offen
- Kennzahl-Kacheln der Ideen brechen auf dem Handy zweizeilig um („Über 50T · über 200T“) – lesbar, kein Fehler.
- Journal-Tabellen in Analysen sind auf dem Handy breiter als der Bildschirm und **innerhalb des Feldes** seitlich wischbar (Absicht; Seite selbst scrollt nicht seitlich).
- Radar-Landkarte: im dichten Bündel oben rechts überdecken sich Punkte; Details per Maus/Antippen-Titel. Eine Zoom-Funktion wäre ein eigener Ausbau.

## Bilder (vorher | nachher, 390 px)
- `ui_pruefung/handy_start_vorher_nachher.png` – Sektor-Rotation und Ideen-Kacheln
- `ui_pruefung/handy_wert_ern_vorher_nachher.png` – Ist gegen Konsens (ORCL)
- `ui_pruefung/handy_radarkarte_vorher_nachher.png` – Radar-Landkarte

## Gestaltung 2 (12.12.2026 abends, Nutzer: „übersichtlicher, nicht gequetscht, wie eine App, für die man zahlt“)

Prinzip: eine klare Rangordnung je Seite, großzügige Abstände, wenige große Zahlen vorn, Details aufklappbar. **Kein Inhalt
entfernt** – Quellen, Risiken, Kennzahlen und „noch keine Idee“-Hinweise stehen weiter auf der Seite, nur eine Ebene tiefer.

- **Gestaltungssystem** (eigener Block `<style id="ds2">`): Abstände 4–60 px, Abschnitte deutlich getrennt, Karten mit 14 px Radius
  und weichem Schatten, Überschriften ruhiger, Tabellenköpfe klein in Großbuchstaben, Zeilen mit mehr Luft, Hover-Hervorhebung.
- **Startseite:** Reihenfolge Marktlage → **Ideen** → Heatmap → Rotation → Neu/Watchlist → Scout → Lagebild → Frag das Team.
  „Desk in Zahlen“ entfällt hier (doppelt zum Lagebild; die Kennzahlen stehen weiter unter Desk-Ideen).
- **Desk-Idee:** Kopf mit Status-Pille, **vier große Kernzahlen** (letzter Kurs, seit Einstieg, Stop, Ziel), schlanke Stop–Ziel-Leiste,
  Begründung, Kursverlauf; alle übrigen 17 Kennzahlen, Quellen und Ordervorschau unter „Alle Kennzahlen …“ aufklappbar.
- **Papierdepot und Kandidaten auf der Startseite:** statt je einer großen Karte eine **Zeile** (Art, Kürzel, Name, Mini-Leiste,
  Ergebnis); ein Klick klappt die bisherige vollständige Karte auf.
- **Seitenleiste:** ohne Terminal-Kürzel (die erscheinen im Kompakt-Modus weiter), abgerundete Auswahl, eigene Fläche über die ganze Höhe.
- Wertseite: KGV-Vergleich auf 600 px begrenzt; Strategietests: Spalte „Strategie“ breiter; Papierdepot: Spalte „Warum“ breiter.

Prüfung: 4 × 22 Ansichten (Hell/Dunkel × 1300/390 px) ohne JS-Fehler und ohne seitliches Scrollen; Tests 158 bestanden.
Bild: `ui_pruefung/desktop_ideen_vorher_nachher.png`.
