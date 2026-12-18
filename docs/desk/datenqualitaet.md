# Datenqualität

Stand: 18.12.2026 23:11 · Prüfregeln: `tools/desk_dq.py`

**0 Fehler · 9 Warnungen · 87 Hinweise**

| stufe   | bereich        | datei                              | text                                                                                                                     |
|:--------|:---------------|:-----------------------------------|:-------------------------------------------------------------------------------------------------------------------------|
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | ANT: keine Umsatzreihe in XBRL (andere Tags?)                                                                            |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | CEG: letztes Quartal 2026-06-30 (171 Tage alt)                                                                           |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | CRCL: op_marge 101% unplausibel                                                                                          |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | CRCL: netto_marge 109% unplausibel                                                                                       |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | IONQ: netto_marge 324% unplausibel                                                                                       |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | MSTR: op_marge 16671% unplausibel                                                                                        |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | MSTR: netto_marge 15573% unplausibel                                                                                     |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | NBIS: keine Umsatzreihe in XBRL (andere Tags?)                                                                           |
| Warnung | Quartalszahlen | data/desk/fundamentals.csv         | SOFI: netto_marge 147% unplausibel                                                                                       |
| Hinweis | Insider        | data/desk/insider/form4.csv        | 445 gleichlautende Zeilen (oft echte Mehrfach-Teilgeschäfte, prüfen)                                                     |
| Hinweis | Kurse          | data/desk/prices/A3GMKD.csv        | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/A3GPMN.csv        | 1 Handelstage der Börse fehlen, z. B. 2026-03-06 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/A3GSS0.csv        | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/ALAB.csv          | Tagesbewegung 28% am 2025-01-27 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/ALAB.csv          | Tagesbewegung 29% am 2025-08-06 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/APP.csv           | Tagesbewegung 31% am 2026-11-05 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/BARC.L.csv        | 1 Handelstage der Börse fehlen, z. B. 2025-10-27 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/BP.L.csv          | 1 Handelstage der Börse fehlen, z. B. 2025-02-27 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/CEG.csv           | Tagesbewegung 25% am 2025-01-10 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/CRCL.csv          | Tagesbewegung 29% am 2025-06-06 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/CRCL.csv          | Tagesbewegung 25% am 2025-06-13 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/CRCL.csv          | Tagesbewegung 34% am 2025-06-18 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/CRCL.csv          | Tagesbewegung 35% am 2026-02-25 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/CRDO.csv          | Tagesbewegung 31% am 2025-01-27 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/CRWV.csv          | Tagesbewegung 42% am 2025-04-01 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/CRWV.csv          | Tagesbewegung 25% am 2025-06-03 (Zahlentag/Split? prüfen)                                                                |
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
| Hinweis | Kurse          | data/desk/prices/IONQ.csv          | Tagesbewegung 39% am 2025-01-08 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/IONQ.csv          | Tagesbewegung 33% am 2025-01-15 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/IONQ.csv          | Tagesbewegung 37% am 2025-05-22 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/IQQH.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/KNEBV.HE.csv      | Tagesbewegung 30% am 2025-07-29 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/MDB.csv           | Tagesbewegung 27% am 2025-03-06 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/MDB.csv           | Tagesbewegung 38% am 2025-08-27 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/MRVL.csv          | Tagesbewegung 33% am 2026-06-02 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/MSTR.csv          | Tagesbewegung 26% am 2026-02-06 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/NBIS.csv          | Tagesbewegung 37% am 2025-01-27 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/NBIS.csv          | Tagesbewegung 49% am 2025-09-09 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/NBIS.csv          | Tagesbewegung 27% am 2026-07-30 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/NBIS.csv          | Tagesbewegung 34% am 2026-08-12 (Zahlentag/Split? prüfen)                                                                |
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
| Hinweis | Kurse          | data/desk/prices/RBLX.csv          | Tagesbewegung 27% am 2026-07-31 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/RDDT.csv          | Tagesbewegung 29% am 2026-10-30 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/RIO.L.csv         | 1 Handelstage der Börse fehlen, z. B. 2025-10-27 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/RR.L.csv          | 1 Handelstage der Börse fehlen, z. B. 2025-10-27 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/SMCI.csv          | Tagesbewegung 33% am 2026-03-20 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/SMCI.csv          | Tagesbewegung 28% am 2026-06-10 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/SNDK.csv          | Tagesbewegung 29% am 2025-02-18 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/SNDK.csv          | Tagesbewegung 28% am 2026-01-06 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/SNDK.csv          | Tagesbewegung 26% am 2026-07-30 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/SNOW.csv          | Tagesbewegung 36% am 2026-05-28 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/SNPS.csv          | Tagesbewegung 36% am 2025-09-10 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/SXR8.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/TTD.csv           | Tagesbewegung 33% am 2025-02-13 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/TTD.csv           | Tagesbewegung 39% am 2025-08-08 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/VOD.L.csv         | 1 Handelstage der Börse fehlen, z. B. 2026-07-30 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/VRT.csv           | Tagesbewegung 30% am 2025-01-27 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/VST.csv           | Tagesbewegung 28% am 2025-01-27 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Kurse          | data/desk/prices/VVSM.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/XDWT.DE.csv       | 2 Handelstage der Börse fehlen, z. B. 2025-10-24 (andere Börse/Feiertag möglich)                                         |
| Hinweis | Kurse          | data/desk/prices/ZS.csv            | Tagesbewegung 32% am 2026-05-27 (Zahlentag/Split? prüfen)                                                                |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | COHR: Aktienzahl +25% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                                   |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | CRM: Aktienzahl -15% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                                    |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | IONQ: Aktienzahl +22% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                                   |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | LITE: Aktienzahl +28% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                                   |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | NVO: ausländischer Emittent (20-F/6-K, IFRS) – keine Quartalsreihe in SEC-XBRL; Quartalszahlen aus der Firmenmitteilung  |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | PANW: Aktienzahl +18% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                                   |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | SPOT: ausländischer Emittent (20-F/6-K, IFRS) – keine Quartalsreihe in SEC-XBRL; Quartalszahlen aus der Firmenmitteilung |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | TSLA: Aktienzahl +19% in ≈ 1 Jahr (Übernahme/Ausgabe/Rückkauf? prüfen)                                                   |
| Hinweis | Quartalszahlen | data/desk/fundamentals.csv         | TSM: ausländischer Emittent (20-F/6-K, IFRS) – keine Quartalsreihe in SEC-XBRL; Quartalszahlen aus der Firmenmitteilung  |
| Hinweis | Scout          | data/desk/scout/insider_kaeufe.csv | LOOP: Kauf 3,226 Mio. $ – Tippfehler in der Meldung? (0001733547-26-000004)                                              |
| Hinweis | Scout          | data/desk/scout/wachstum.csv       | 24 Firmen mit Umsatzänderung über 300 % (Zukauf, Abspaltung, Konzeptwechsel? z. B. XNCR, USO, FF, PGEN, PTGX)            |
| Hinweis | Scout          | data/desk/scout/wachstum.csv       | Gegenprobe mit Universums-Quartalszahlen: 91 gleiche Quartale, 0 Abweichungen > 2 Pp.                                    |

