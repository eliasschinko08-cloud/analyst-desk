# Datenqualität

Stand: 17.12.2026 23:10 · Prüfregeln: `tools/desk_dq.py`

**4 Fehler · 4 Warnungen · 55 Hinweise**

| stufe   | bereich        | datei                              | text                                                                                                                     |
|:--------|:---------------|:-----------------------------------|:-------------------------------------------------------------------------------------------------------------------------|
| Fehler  | Kurse          | data/desk/prices/GLEN.L.csv        | 1 Kerzen mit OHLC-Widerspruch, z. B. 2026-03-02                                                                          |
| Fehler  | Kurse          | data/desk/prices/RKT.L.csv         | 1 Kerzen mit OHLC-Widerspruch, z. B. 2026-03-02                                                                          |
| Fehler  | Kurse          | data/desk/prices/SSE.L.csv         | 1 Kerzen mit OHLC-Widerspruch, z. B. 2026-03-02                                                                          |
| Fehler  | Kurse          | data/desk/prices/TSCO.L.csv        | 1 Kerzen mit OHLC-Widerspruch, z. B. 2026-03-02                                                                          |
| Warnung | Kurse          | data/desk/prices/A3GMKD.csv        | 12 Handelstage der Börse fehlen, z. B. 2024-12-24                                                                        |
| Warnung | Kurse          | data/desk/prices/A3GSS0.csv        | 12 Handelstage der Börse fehlen, z. B. 2024-12-24                                                                        |
| Warnung | Makro          | data/desk/macro/UMCSENT.csv        | letzter Wert 2026-10-01 (77 Tage, Grenze 75)                                                                             |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | TSM: keine Umsatzreihe in XBRL (andere Tags?)                                                                            |
| Hinweis | Insider        | data/desk/insider/form4.csv        | 322 gleichlautende Zeilen (oft echte Mehrfach-Teilgeschäfte, prüfen)                                                     |
| Hinweis | Kurse          | data/desk/prices/A3GPMN.csv        | 3 Handelstage der Börse fehlen, z. B. 2026-03-06 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/APP.csv           | Tagesbewegung 31% am 2026-11-05 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/BARC.L.csv        | 1 Handelstage der Börse fehlen, z. B. 2025-10-27 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/BP.L.csv          | 1 Handelstage der Börse fehlen, z. B. 2025-02-27 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/DDOG.csv          | Tagesbewegung 31% am 2026-05-07 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/DELL.csv          | Tagesbewegung 33% am 2026-05-29 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/DGE.L.csv         | 1 Handelstage der Börse fehlen, z. B. 2024-12-17 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/DOCU.csv          | Tagesbewegung 28% am 2024-12-06 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/EUNL.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/EXPN.L.csv        | 1 Handelstage der Börse fehlen, z. B. 2026-07-29 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/EXS1.DE.csv       | 1 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/EXSA.DE.csv       | 1 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/EXV1.DE.csv       | 1 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/EXW1.DE.csv       | 1 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/GLEN.L.csv        | 2 Handelstage der Börse fehlen, z. B. 2025-07-22 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/HOLN.SW.csv       | Tagesbewegung 48% am 2025-06-16 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/HSBA.L.csv        | 1 Handelstage der Börse fehlen, z. B. 2026-04-13 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/IBM.csv           | Tagesbewegung 25% am 2026-07-14 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/INTC.csv          | Tagesbewegung 29% am 2026-10-30 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/IQQH.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/KNEBV.HE.csv      | Tagesbewegung 30% am 2025-07-29 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/MDB.csv           | Tagesbewegung 27% am 2025-03-06 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/MDB.csv           | Tagesbewegung 38% am 2025-08-27 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/MRVL.csv          | Tagesbewegung 33% am 2026-06-02 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/NOW.csv           | Tagesbewegung 27% am 2026-10-29 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/NVDA.csv          | Tagesbewegung 31% am 2026-11-23 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/ORCL.csv          | Tagesbewegung 36% am 2025-09-10 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/ORSTED.CO.csv     | Tagesbewegung 30% am 2025-08-11 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/ORSTED.CO.csv     | Tagesbewegung 45% am 2025-09-08 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/PLTR.csv          | Tagesbewegung 29% am 2026-08-04 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/QDVE.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/QDVF.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/QDVG.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/QDVH.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/RIO.L.csv         | 1 Handelstage der Börse fehlen, z. B. 2025-10-27 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/RR.L.csv          | 1 Handelstage der Börse fehlen, z. B. 2025-10-27 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/SMCI.csv          | Tagesbewegung 33% am 2026-03-20 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/SMCI.csv          | Tagesbewegung 28% am 2026-06-10 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/SNOW.csv          | Tagesbewegung 36% am 2026-05-28 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/SNPS.csv          | Tagesbewegung 36% am 2025-09-10 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/SXR8.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/VOD.L.csv         | 1 Handelstage der Börse fehlen, z. B. 2026-07-30 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/VRT.csv           | Tagesbewegung 30% am 2025-01-27 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/VVSM.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/XDWT.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/ZS.csv            | Tagesbewegung 32% am 2026-05-27 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | CRM: Aktienzahl -15% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                                    |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | NVO: ausländischer Emittent (20-F/6-K, IFRS) – keine Quartalsreihe in SEC-XBRL; Quartalszahlen aus der Firmenmitteilung  |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | PANW: Aktienzahl +18% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                                   |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | SPOT: ausländischer Emittent (20-F/6-K, IFRS) – keine Quartalsreihe in SEC-XBRL; Quartalszahlen aus der Firmenmitteilung |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | TSLA: Aktienzahl +19% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                                   |
| Hinweis | Scout          | data/desk/scout/insider_kaeufe.csv | LOOP: Kauf 3,226 Mio. $ – Tippfehler in der Meldung? (0001733547-26-000004)                                              |
| Hinweis | Scout          | data/desk/scout/wachstum.csv       | 24 Firmen mit Umsatzänderung über 300 % (Zukauf, Abspaltung, Konzeptwechsel? z. B. XNCR, USO, FF, PGEN, PTGX)            |
| Hinweis | Scout          | data/desk/scout/wachstum.csv       | Gegenprobe mit Universums-Quartalszahlen: 69 gleiche Quartale, 0 Abweichungen > 2 Pp.                                    |

