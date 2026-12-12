# Datenqualität

Stand: 12.12.2026 15:02 · Prüfregeln: `tools/desk_dq.py`

**1 Fehler · 8 Warnungen · 29 Hinweise**

| stufe   | bereich        | datei                              | text                                                                                                          |
|:--------|:---------------|:-----------------------------------|:--------------------------------------------------------------------------------------------------------------|
| Fehler  | Kurse          | data/desk/prices/A3GPMN.csv        | 21 Kerzen mit OHLC-Widerspruch, z. B. 2026-01-12                                                              |
| Warnung | Kurse          | data/desk/prices/A3GMKD.csv        | 12 Handelstage der Börse fehlen, z. B. 2024-12-24                                                             |
| Warnung | Kurse          | data/desk/prices/A3GSS0.csv        | 12 Handelstage der Börse fehlen, z. B. 2024-12-24                                                             |
| Warnung | Makro          | data/desk/macro/CPILFESL.csv       | letzter Wert 2026-11-01 (41 Tage, Grenze 7)                                                                   |
| Warnung | Makro          | data/desk/macro/PAYEMS.csv         | letzter Wert 2026-11-01 (41 Tage, Grenze 7)                                                                   |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | CRWD: keine Umsatzreihe in XBRL (andere Tags?)                                                                |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | NVO: keine Umsatzreihe in XBRL (andere Tags?)                                                                 |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | SPOT: keine Umsatzreihe in XBRL (andere Tags?)                                                                |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | TJX: keine Umsatzreihe in XBRL (andere Tags?)                                                                 |
| Hinweis | Insider        | data/desk/insider/form4.csv        | 197 gleichlautende Zeilen (oft echte Mehrfach-Teilgeschäfte, prüfen)                                          |
| Hinweis | Kurse          | data/desk/prices/A3GPMN.csv        | 3 Handelstage der Börse fehlen, z. B. 2026-03-06 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/DDOG.csv          | Tagesbewegung 31% am 2026-05-07 (Zahlentag/Split? prüfen)                                                     |
| Hinweis | Kurse          | data/desk/prices/DOCU.csv          | Tagesbewegung 28% am 2024-12-06 (Zahlentag/Split? prüfen)                                                     |
| Hinweis | Kurse          | data/desk/prices/EUNL.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/EXS1.DE.csv       | 1 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/EXV1.DE.csv       | 1 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/EXW1.DE.csv       | 1 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/INTC.csv          | Tagesbewegung 29% am 2026-10-30 (Zahlentag/Split? prüfen)                                                     |
| Hinweis | Kurse          | data/desk/prices/IQQH.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/MRVL.csv          | Tagesbewegung 33% am 2026-06-02 (Zahlentag/Split? prüfen)                                                     |
| Hinweis | Kurse          | data/desk/prices/NOW.csv           | Tagesbewegung 27% am 2026-10-29 (Zahlentag/Split? prüfen)                                                     |
| Hinweis | Kurse          | data/desk/prices/NVDA.csv          | Tagesbewegung 31% am 2026-11-23 (Zahlentag/Split? prüfen)                                                     |
| Hinweis | Kurse          | data/desk/prices/ORCL.csv          | Tagesbewegung 36% am 2025-09-10 (Zahlentag/Split? prüfen)                                                     |
| Hinweis | Kurse          | data/desk/prices/QDVE.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/QDVF.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/QDVG.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/QDVH.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/SNOW.csv          | Tagesbewegung 36% am 2026-05-28 (Zahlentag/Split? prüfen)                                                     |
| Hinweis | Kurse          | data/desk/prices/SXR8.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/VVSM.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/XDWT.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                              |
| Hinweis | Kurse          | data/desk/prices/ZS.csv            | Tagesbewegung 32% am 2026-05-27 (Zahlentag/Split? prüfen)                                                     |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | CRM: Aktienzahl -15% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                         |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | PANW: Aktienzahl +18% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                        |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | TSLA: Aktienzahl +19% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                        |
| Hinweis | Scout          | data/desk/scout/insider_kaeufe.csv | LOOP: Kauf 3,226 Mio. $ – Tippfehler in der Meldung? (0001733547-26-000004)                                   |
| Hinweis | Scout          | data/desk/scout/wachstum.csv       | 24 Firmen mit Umsatzänderung über 300 % (Zukauf, Abspaltung, Konzeptwechsel? z. B. XNCR, USO, FF, PGEN, PTGX) |
| Hinweis | Scout          | data/desk/scout/wachstum.csv       | Gegenprobe mit Universums-Quartalszahlen: 49 gleiche Quartale, 0 Abweichungen > 2 Pp.                         |

