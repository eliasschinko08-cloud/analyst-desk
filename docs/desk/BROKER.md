# Broker-Anbindung (Scalable Capital) – Stand 07.12.2026

**Kurz:** Der Desk handelt nicht. Er rechnet für jede Idee eine **Ordervorschau** und erzeugt einen **Übergabetext**. Daneben
steht der *Vorschau*-Befehl der offiziellen Scalable-CLI. Prüfen, eingeben und bestätigen kannst nur du. Der Desk erzeugt
nie den Bestätigungsschritt, meldet sich nie bei Scalable an und speichert keine Zugangsdaten.

## 1. Was Scalable offiziell anbietet (geprüft 07.12.2026)

| Punkt | Stand | Quelle |
|---|---|---|
| Offizielle Schnittstelle | „Agentic Investing“, gestartet 25.08.2026: MCP-Server `https://mcp.scalable.capital/mcp` und Kommandozeile `sc` (Apache-2.0) | [Scalable – Agentic Investing](https://de.scalable.capital/en/agentic-investing), [Newsroom](https://de.scalable.capital/en/newsroom/agentic-investing), [GitHub scalable-cli](https://github.com/ScalableCapital/scalable-cli) |
| Freischaltung | im Web-Konto unter Profil → Sicherheit → Agentic Investing | [GitHub scalable-cli](https://github.com/ScalableCapital/scalable-cli), [Hilfe: MCP vs. CLI](https://help.scalable.capital/en/agentic-investing-aac939f8/what-is-the-difference-between-scalable-mcp-and-the-scal-29529003) |
| Anmeldung | `sc login` = Gerätecode-Verfahren (OAuth) im Browser. Laut Anbieter soll man sich selbst im Browser anmelden, nicht über einen KI-Agenten. Sitzung im Schlüsselbund des Rechners, keine API-Schlüssel. Zugriffstoken gilt ca. 20 Min.; neue Anmeldung spätestens nach 7 Tagen. Es gibt auch `sc login --local-read-only` (nur lesen). | GitHub scalable-cli (README) |
| Lesen | `sc broker overview/holdings/transactions/chart --json`, `sc broker search "<Name>" --json`, `sc broker quote --isin … --json`, `sc broker candlesticks …`, `sc broker order-venues`, `sc broker savings-plans` | GitHub scalable-cli |
| Order | zweistufig: `sc broker trade buy --isin … --amount … --order-type market\|limit\|stop\|stop-limit [--limit-price] [--stop-price]` liefert eine Vorschau mit ID. Erst danach und nach ausdrücklicher Zustimmung des Nutzers folgt derselbe Befehl mit Bestätigungs-ID (gilt 15 Min.). Eventuell muss ein Angemessenheitshinweis bestätigt werden. Bei einem Übertragungsfehler kann der Ausgang unklar sein: erst in der App nachsehen, dann neu versuchen. | GitHub scalable-cli |
| Gesamtliste handelbarer Wertpapiere | **nicht vorhanden** (nur Suche und Kurs je ISIN) | GitHub scalable-cli; keine Liste im Hilfe-Center gefunden |
| Abfragegrenzen | nicht veröffentlicht | – |
| Technische Grenze | Linux-Programmdateien brauchen glibc ≥ 2.38 | GitHub scalable-cli |
| Inoffizielle Zugänge | Es gibt inoffizielle GraphQL-Nachbauten. **Nicht genutzt**: nicht freigegeben und Umgehung der vorgesehenen Anmeldung. | – |
| Multibanking/Fremd-Apps | Scalable nennt Einschränkungen für Drittprogramme | [Hilfe: Multibanking](https://help.scalable.capital/kontoverwaltung-f3197dc7/kann-ich-scalable-mit-multibanking-programmen-nutzen-bzw-35784fe3) |

Presse zum Start: [Handelsblatt](https://www.handelsblatt.com/vergleich/scalable-capital-agentic-investing/),
[neuebanken.de](https://www.neuebanken.de/scalable-agentic-investing/),
[Finovate](https://finovate.com/scalable-capital-enables-agentic-investing-opening-platform-to-chatgpt-claude-and-grok/).

## 2. Warum der Desk trotzdem nicht ausführt
- **Nutzerauftrag 07.12.2026:** „Die App darf keine echten Orders eigenständig auslösen. Eine Live-Order muss vor der
  Übermittlung von mir ausdrücklich geprüft und bestätigt werden.“ CLAUDE.md und KONZEPT („nie handeln, keine Konten, keine
  Zugangsdaten“) gelten unverändert.
- Die Cloud-Umgebung des Desks erreicht `scalable.capital` nicht (Netzregel). Eine Anmeldung durch einen Agenten wäre
  gegen die Empfehlung des Anbieters.
- Die Ideen sind ein Vorwärtstest. Echtgeld ist erst nach dem Urteil (≥ 40 Ideen, KONZEPT) überhaupt ein Thema, und dann
  entscheidest du.

## 3. Was der Desk liefert (`tools/desk_order.py`, App: Idee → „Warum hier · Risiken · offene Fragen · Ordervorschau“)
- Instrument, ISIN (falls gepflegt), Status der Handelbarkeit bei Scalable, Ordertyp **Limit** mit 0,5 % Puffer über dem
  letzten Schluss, Handelsplatz (Standard gettex).
- Stückzahl nach der KONZEPT-Positionsregel: 0,75 % von 10.000 € Risiko ÷ Stop-Abstand, höchstens 15 %.
- Geschätzter Gegenwert. Bei US-Werten wird mit FRED DEXUSEU in Euro umgerechnet; der Ausführungskurs weicht ab.
- Kosten: Gebühr je Order und Spread nach Liquidität, Analyse-Stop und -Ziel mit Verlust bzw. Gewinn in €.
- Risikohinweise, offene Fragen und ein Übergabetext zum Kopieren.
- Optional der **Vorschau**-Befehl `sc broker trade buy --isin … --amount … --order-type limit --limit-price …`, nur wenn
  eine gültige ISIN gepflegt ist. Prüfe vor der Nutzung mit `sc broker trade --help`, ob `--amount` ein Betrag oder eine
  Stückzahl ist; die Doku nennt nur das Beispiel. Den Bestätigungsschritt führst nur du aus.
- Ein Test (`tests/test_desk_lab.py`) stellt sicher, dass nie ein Bestätigungsschritt erzeugt wird und dass `desk/broker.json`
  keine Schlüssel wie password/token/secret/key/pin/login enthält.

## 4. Konditionen (`desk/broker.json`, `"bestaetigt": false`)
| Posten | Ansatz | Herkunft |
|---|---|---|
| FREE Broker, gettex/EIX | 0,99 € je Order | KONZEPT 05.12.2026; [Finanztip](https://www.finanztip.de/wertpapierdepot/scalable-capital/), [biallo](https://www.biallo.de/depot/test/scalable/) (sekundär) |
| Xetra | 1,99 € je Order (eine ältere Quelle nennt 3,99 €) | [mydealz](https://www.mydealz.de/deals/scalable-capital-pauschal-199-pro-xetra-order-2808137) (sekundär, unsicher) |
| PRIME | 0 € ab 250 € Ordervolumen (laut Factsheet für ETFs) | [Factsheet 09/2026](https://de.scalable.capital/assets/kcbf79ije7q7/4MLozomWin1KDsZ505S01v/4da5f643fe8d82585b917b49879d3539/202609_Scalable_Capital_Factsheet_DE.pdf) – vom Desk nicht abrufbar (Netzregel), bitte prüfen |
| Spread je Seite | 0,05 / 0,10 / 0,20 % nach Liquidität | Annahme des Desks, nicht gemessen |

Sekundärquellen erwähnen eine mögliche Änderung der gettex-Gebühren ab 01.09.2026. Bis du die Werte mit dem aktuellen
Preis-Leistungs-Verzeichnis abgleichst, zeigt jede Vorschau „unbestätigt“.

## 5. Handelbarkeit pflegen (`desk/scalable_handelbarkeit.csv`)
Spalten `ticker,isin,status,geprueft_am,quelle,handelsplaetze,notiz`. Status `bestätigt` oder `nicht handelbar`.
Quelle: Scalable-App oder eigener Aufruf von `sc broker search "<Name>" --json` auf deinem Rechner. Die ISIN wird geprüft
(Prüfziffer); eine ungültige ISIN erzeugt keinen CLI-Befehl.

## 6. Sicherheit
- Keine Zugangsdaten im Repo, in Logs oder in der App. `.gitignore` sperrt `.env`, `*.secret`, `*.token` und
  `desk/*.local.json`.
- Der Desk macht keine Netzverbindung zu Scalable.
- Möchtest du später lesend anbinden (z. B. Depotbestand für „Mein Depot“): nur auf deinem eigenen Rechner mit
  `sc login --local-read-only`, Export als JSON und manueller Import. Das wäre ein eigener, datierter Schritt mit deiner
  Zustimmung.

## 7. Scalable-Connector in Claude (Stand 07.12.2026)
- Im claude.ai-Konto ist ein eigener Connector „scalable“ angelegt, die Anmeldung ist aber nicht abgeschlossen
  („connect_incomplete“). Deshalb sind seine Werkzeuge in den Desk-Sitzungen nicht geladen. Geplante Aufgaben können
  ohnehin keine Connectoren nutzen.
- Erlaubt wäre nur Lesen: Suche (ISIN) und Kurse, um `desk/scalable_handelbarkeit.csv` zu füllen
  (`python -m tools.desk_scalable liste` bzw. `eintragen <datei.json>`). Gesperrt sind alle Funktionen zum Handeln,
  Bestätigen, Stornieren und für Sparpläne (`tool_erlaubt`, Test in `tests/test_desk_scalable.py`).
- Nutzen ist begrenzt: Er ersetzt nur das Nachschlagen von ISIN und Handelbarkeit. Kurse, Ideen und Papierdepot laufen
  ohne ihn. `desk_scalable eintragen` nimmt auch eine JSON-Datei an, die du selbst mit der App oder `sc` erstellt hast.
