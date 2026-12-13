# Daten-Abgleich mit einem Bloomberg-Terminal (Stand 13.12.2026)

Ziel (Nutzer 13.12.2026): „Von den Daten her soll das Terminal dem Bloomberg-Terminal in nichts nachstehen – nur mit Daten aus
kostenlosen Quellen.“ Grundsatz: nur kostenlose Quellen ohne Konto bzw. mit vom Nutzer freigegebenem Gratis-Schlüssel (Finnhub,
Tiingo); keine Marke/Oberfläche nachgebaut, nur die Funktionsbereiche. Bloomberg-Kürzel nur als Orientierung.

| Bereich (Bloomberg) | Desk heute | Quelle (kostenlos) | Lücke / nächster Schritt |
|---|---|---|---|
| **DES** Firmenbeschreibung | Wertseite mit Firmenkopf, Akte (80 Werte) | SEC, Firmen-IR, Finnhub | Firmenbeschreibung als Text für EU (54 ohne Akte) – Aufbau 5–10/Lauf |
| **GP** Kurschart | Linien- + Kerzenchart, 50/200 T, Zeitraum, Kursmonitor | Yahoo (Tageskerzen), Tiingo (Ersatz) | Intraday fehlt (kostenlos nur verzögert/gedrosselt) – bewusst nicht |
| **FA** Finanzanalyse | Quartalszahlen US aus SEC XBRL, Branchenvergleich | SEC XBRL | EU-Zahlen nur aus Pressemitteilungen (6-K für SAP/FME/Qiagen); IFRS-Filer NVO/SPOT ohne XBRL-Umsatz |
| **ERN / EE** Ergebnisse, Schätzungen | Ist gegen Konsens (4 Q), Reaktion, Termine + EPS-/Umsatz-Konsens | Finnhub (frei), SEC 8-K | Mehrjahres-Schätzungen sind bei Finnhub/Yahoo nur kostenpflichtig bzw. mit Sitzungs-Token |
| **DVD** Dividenden | **neu 13.12.:** Rendite 12 M, letzte Ausschüttung, Summe je Jahr (104/133 Werte) | Yahoo (events=div) | Zahltag/Beschluss fehlen (Quelle liefert nur Ex-Tag) |
| **ANR** Analystenempfehlungen | Kauf/Halten/Verkauf (Finnhub) | Finnhub | Kursziele nur kostenpflichtig (Finnhub 403) |
| **HDS** Insider, Institutionen | Form 4 (Kauf/Verkauf), 13F, Insider-Einstufung | SEC | EU-Directors' Dealings nicht angebunden (BaFin-Datenbank prüfen) |
| **SI** Leerverkauf | FINRA-Leerverkaufsvolumen (Tagesvolumen, nicht Short Interest) | FINRA | Short Interest (zweiwöchentlich) – Quelle mit freiem Abruf suchen |
| **OMON** Optionen, IV | **fehlt** | Cboe verzögerte Optionsdaten (cdn.cboe.com, ohne Schlüssel) | **Host-Freigabe nötig**; Yahoo-Optionen verlangen Sitzungs-Token (401) |
| **WEI** Weltindizes | **neu 13.12.:** 23 Indizes Amerika/Europa/Asien, Matrix 1T–1J + Rangliste | Yahoo | – |
| **FX / WCRS** Devisen | **neu 13.12.:** Dollar-Index + 6 Paare | Yahoo, EZB | – |
| **CMDTY / GLCO** Rohstoffe | **neu 13.12.:** WTI, Brent, Erdgas, Gold, Silber, Kupfer, Weizen, Mais | Yahoo (Terminkontrakte) | – |
| **GC** Zinskurve | **neu 13.12.:** US 1 M–30 J (heute/vor 1 M/vor 1 J) + **Euroraum AAA 3 M–30 J** im selben Chart | FRED, EZB | – |
| **ECO** Wirtschaftskalender | Fed/BLS/BEA-Termine mit Ist (FRED) | Fed, BLS, BEA, FRED | Euroraum-Termine (EZB/Eurostat) ergänzen |
| **COT** Positionierung | 9 Kontrakte, 3 J Verlauf | CFTC | – |
| **CN / TOP** Nachrichten | SEC-Meldungen, Finnhub-Firmennachrichten, Notenbanken, GDELT | SEC, Finnhub, Fed/EZB, GDELT | – |
| **EQS** Screener | Screener, Radar Long/Short, Scout ganzer US-Markt, Trend-Vorlage | eigene Berechnung | – |
| **PORT** Depot | Papierdepot, Mein Depot, Korrelation, Beta | eigene Berechnung | – |
| **MOV / Marktbreite** | **neu 13.12.:** gestiegen/gefallen, über 50/200 T, Hoch/Tief, Gewinner/Verlierer | Yahoo | – |
| Prognosemärkte | fehlt | Polymarket (öffentlich) | Host-Freigabe nötig |
| Länder-Makro (BIP, Inflation, Arbeitslosigkeit, 50 Länder) | fehlt | Weltbank, IMF, DBnomics (alle ohne Schlüssel) | Host-Freigabe nötig (api.worldbank.org bzw. api.db.nomics.world) |
| Geldmarkt (SOFR, Repo) | Fed Funds, 3 M | NY Fed Markets API (ohne Schlüssel) | Host-Freigabe nötig (markets.newyorkfed.org) |

**Freigaben, die die größten Lücken schließen würden** (alle kostenlos, ohne Konto): `cdn.cboe.com` (Optionen/IV),
`api.worldbank.org` oder `api.db.nomics.world` (Länder-Makro), `markets.newyorkfed.org` (SOFR/Repo), `gamma-api.polymarket.com`
(Prognosemärkte). Hinweise zu weiteren freien Quellen: [awesome-quant](https://github.com/wilsonfreitas/awesome-quant),
[awesome-finance-apis](https://github.com/rahul-ai-studio/awesome-finance-apis).

**Stand Freigaben 13.12.2026 (Nutzer am PC, Freigabe über die Umgebung):**
- `api.worldbank.org` – freigegeben, Abruf geprüft (HTTP 200). **Eingebaut** (`tools/desk_geldmarkt.py`, Makro-Seite „Länder im Vergleich“: BIP, Inflation, Arbeitslosigkeit für 12 Volkswirtschaften).
- `markets.newyorkfed.org` – freigegeben, Abruf geprüft (HTTP 200). **Eingebaut** (`tools/desk_geldmarkt.py`, Makro-Seite „Geldmarkt USA“: SOFR, EFFR mit Zielband, Abstand, Verlauf 1 J). Nur Lagebild, keine Regel.
- `cdn.cboe.com` (+ Weiterleitung `cdn-api.cboe.com`) – freigegeben, aber die Seite selbst verweigert den Abruf
  (`AccessDenied`, HTTP 403). **Nicht nutzbar**; keine Umgehung (z. B. fremder User-Agent), Regel „keine Zugriffsbeschränkungen umgehen“.
- `portal.mvp.bafin.de` – freigegeben, aber `robots.txt` = `User-agent: * / Disallow: /` → automatischer Abruf nicht erlaubt.
  **Nicht nutzbar** für den Desk; Leerverkaufspositionen höchstens manuell im Browser ansehen.
- `gamma-api.polymarket.com`, `andramarkets.com` – nicht beantragt (Läufer nennt sie in der letzten Meldung nicht mehr).

**Nachtrag 13.12.2026 (Entwickler-Sitzung) – Leerverkauf/Short Interest:**
- **Eingebaut:** SEC **Fails-to-Deliver** (`tools/desk_ftd.py`, www.sec.gov, frei, erklärte Kennung): Saldo nicht gelieferter Aktien je
  Abwicklungstag, zweimal im Monat; je Wert „Tage mit Ausfällen“ und Höchststand in Tagesvolumen (≥ 0,5 = Hinweis bei Short-Ideen).
  Wertseite, Kasten „Lieferausfälle“. SEC-Hinweis: kein Beleg für ungedeckte Leerverkäufe. Erster Stand (bis 13.11.): im US-Universum
  nichts Auffälliges (höchster Wert S 0,14 Tagesvolumen).
- **Short Interest** (Bestand, zweiwöchentlich) bleibt **Lücke**: Nasdaq-Schnittstelle (api.nasdaq.com/…/short-interest) antwortet mit
  erklärter Kennung nicht; ein vorgetäuschter Browser wäre eine Umgehung → nicht genutzt. Freie Alternative weiter offen.
- Hinweis zur Prüfung: `tools/desk_termine.py` ruft den Nasdaq-Kalender mit Kennung „Mozilla/5.0“ ab (Stand vor 13.12.). Ob das zulässig
  ist, sollte geprüft werden (Nutzungsbedingungen Nasdaq); bis dahin unverändert.


_13.12.2026 (Läufer): Prüfhinweis erledigt – `desk_termine.fetch_nasdaq` gab sich als Browser aus; der Live-Abruf ist deaktiviert (lief nicht im Tageslauf). Zahlentermine: Finnhub + Firmen-Finanzkalender._
