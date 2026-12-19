"""Kennzahlen europäischer Universumswerte aus ESEF-Berichten (filings.xbrl.org, frei, ohne Schlüssel).

Quelle: https://filings.xbrl.org – Sammlung der ESEF-Jahres-(und vereinzelt Halbjahres-)Finanzberichte börsennotierter
Firmen in EU/EWR (+ UK-Berichte im ESEF-Format), je Bericht als xBRL-JSON (OIM) abrufbar. API im JSON:API-Format:
  GET /api/entities?...   → Firmen (attributes: name, identifier = LEI)
  GET /api/filings?...    → Berichte (attributes: period_end, country, fxo_id = „<LEI>-<Stichtag>-ESEF-<Land>-<n>“,
                             json_url (relativ), report_url, package_url, date_added; relationships.entity)

Regeln der Seite (robots.txt, geprüft 19.12.2026): Crawl-delay 2 → zwischen zwei Anfragen mindestens 2 s (hier 2,5 s);
keine Verzeichnislisten (/*/$, /*/?), kein /filing/*/validation. User-Agent offen „AnalystDesk research-bot@example.org“.

Ablauf:
1. Europa-Werte aus desk/universe.csv (markt ∈ EUROPA, XETRA, EU).
2. Ticker → LEI über die Entity-Suche nach Firmenname. Treffer zählt nur, wenn der normierte Name (ohne Rechtsform wie
   AG/SE/N.V./plc/S.A., ohne Akzente) **genau** gleich ist und genau eine LEI übrig bleibt – sonst weglassen statt raten.
   Ergebnis data/desk/esef/lei.csv (ticker,name,lei,quelle). Bereits zugeordnete Ticker werden nicht neu gesucht.
3. Je LEI der neueste Bericht (größtes period_end); ist er ein Halbjahresbericht (längste Umsatz-/Ergebnisperiode < 10
   Monate), zusätzlich der neueste Jahresbericht davor.
4. Aus dem xBRL-JSON nur Fakten **ohne Dimensionen** (= Konzern gesamt, keine Segmente/Eigenkapitalkomponenten) zu
   festen IFRS-Elementen (KENNZAHLEN), mit Periode, Dauer, Einheit/Währung und decimals. Werte wie berichtet (volle
   Einheit, nicht skaliert). Firmeneigene Erweiterungselemente (z. B. „sap:...“) werden bewusst nicht gelesen.
5. Ausgabe data/desk/esef/kennzahlen.csv (ticker,lei,periode_ende,dauer,kennzahl,wert,waehrung,quelle_url,
   abgerufen_utc,decimals). Zeilen anderer Ticker bleiben bei Teilläufen erhalten.

Cache: data/desk/esef/cache/ (API-Antworten und xBRL-JSON gzip-komprimiert, je Datei + .meta mit Abrufzeit) – nicht im Repo (.gitignore).
Ein geladener Bericht wird nie neu geholt; API-Listen gelten 7 Tage.

Grenzen (ehrlich):
- Schweizer Firmen (.SW) berichten nicht nach ESEF → dort keine Daten zu erwarten. UK nur, soweit filings.xbrl.org
  UK-Berichte führt.
- Banken/Versicherer berichten oft keinen „Revenue“ und kein operatives Ergebnis → Lücken sind normal, nicht Fehler.
- Finanzschulden: nur die IFRS-Standardelemente einzeln (Borrowings, Long-/Short-term, kurzfristiger Anteil), nie
  aufsummiert; viele Firmen nutzen eigene Elemente → oft leer.
- Periodenende im xBRL-JSON ist exklusiv („2025-01-01T00:00:00“ = Ende 31.12.2024) und wird entsprechend umgerechnet.

CLI: python -m tools.desk_esef [--ticker SAP.DE ...] [--max N]
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
import re
import sys
import time
import unicodedata
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UNIVERSE = ROOT / "desk" / "universe.csv"
OUT = ROOT / "data" / "desk" / "esef"
CACHE = OUT / "cache"
LEI_CSV = OUT / "lei.csv"
KZ_CSV = OUT / "kennzahlen.csv"
BASE = "https://filings.xbrl.org"
UA = {"User-Agent": "AnalystDesk research-bot@example.org", "Accept": "application/vnd.api+json, application/json"}
ABSTAND_S = 2.5          # robots.txt: Crawl-delay 2
API_TTL_S = 7 * 86400
VERSUCHE = 5             # je Abruf; Wartezeit 5 s, 10 s, 20 s, 40 s
MAERKTE = {"EUROPA", "XETRA", "EU"}
LEI_RE = re.compile(r"^[A-Z0-9]{18}[0-9]{2}$")

KZ_FELDER = ["ticker", "lei", "periode_ende", "dauer", "kennzahl", "wert", "waehrung", "quelle_url", "abgerufen_utc",
             "decimals"]
LEI_FELDER = ["ticker", "name", "lei", "quelle"]

# kennzahl → IFRS-Element(e); bei mehreren gilt das erste vorhandene je Periode (Ersatzelement, kein Summieren).
KENNZAHLEN: dict[str, list[str]] = {
    "umsatz": ["ifrs-full:Revenue", "ifrs-full:RevenueFromContractsWithCustomers"],
    "operatives_ergebnis": ["ifrs-full:ProfitLossFromOperatingActivities"],
    "jahresergebnis": ["ifrs-full:ProfitLoss"],
    "ergebnis_aktionaere": ["ifrs-full:ProfitLossAttributableToOwnersOfParent"],
    "operativer_cashflow": ["ifrs-full:CashFlowsFromUsedInOperatingActivities"],
    "eigenkapital": ["ifrs-full:Equity"],
    "eigenkapital_aktionaere": ["ifrs-full:EquityAttributableToOwnersOfParent"],
    "zahlungsmittel": ["ifrs-full:CashAndCashEquivalents"],
    "finanzschulden": ["ifrs-full:Borrowings"],
    "finanzschulden_langfristig": ["ifrs-full:LongtermBorrowings", "ifrs-full:NoncurrentPortionOfNoncurrentBorrowings"],
    "finanzschulden_kurzfristig": ["ifrs-full:ShorttermBorrowings"],
    "finanzschulden_kurzfr_anteil_lang": ["ifrs-full:CurrentPortionOfLongtermBorrowings"],
}
# Kerndimensionen von OIM – alles andere ist eine echte Dimension (Segment, Achse) → Fakt wird ignoriert.
KERN_DIMS = {"concept", "entity", "period", "unit", "language", "noteId"}

# Rechtsformen/Füllwörter, die beim Namensvergleich wegfallen.
RECHTSFORM = {"ag", "se", "sa", "nv", "plc", "spa", "asa", "ab", "as", "oyj", "abp", "kgaa", "co", "kg", "gmbh",
              "aktiengesellschaft", "group", "groupe", "gruppe", "holding", "holdings", "the", "publ", "and", "und",
              "ltd", "limited", "se&co", "societe", "anonyme", "europaea", "societas", "company", "inc", "corp",
              "bv", "sca", "na", "vz", "de", "genussschein", "a/s", "nyrt", "sab", "aktiebolag", "aktiebolaget",
              "public", "kommanditgesellschaft", "auf", "aktien", "societa", "per", "azioni"}
# Vollständige Firmennamen, wo das Universum nur eine Kurzform führt (nur Suchhilfe – die LEI kommt immer vom Server).
NAMENSHINWEIS = {
    "BMW.DE": "Bayerische Motoren Werke",
    "MUV2.DE": "Münchener Rückversicherungs-Gesellschaft Aktiengesellschaft in München",
    "RACE.MI": "FERRARI N.V.",                  # nicht „FERRARI GROUP PLC“ (anderes Unternehmen)
    "RR.L": "ROLLS-ROYCE HOLDINGS PLC",         # Konzernmutter; „ROLLS-ROYCE PLC“ ist die Tochter
    "OR.PA": "L'Oreal",
    "RMS.PA": "Hermes International",
    "HEN3.DE": "Henkel",
    "VOW3.DE": "Volkswagen",
    "ABI.BR": "Anheuser-Busch InBev",
    "HM-B.ST": "H & M Hennes & Mauritz",
    "MAERSK-B.CO": "A.P. Møller - Mærsk",
    "DHL.DE": "Deutsche Post",
    "ITX.MC": "Industria de Diseño Textil",
    "SEB-A.ST": "Skandinaviska Enskilda Banken",
    "NDA-FI.HE": "Nordea Bank",
    "RKT.L": "Reckitt Benckiser",
    "VWS.CO": "Vestas Wind Systems",
    "ERIC-B.ST": "Telefonaktiebolaget LM Ericsson",
    "DNB.OL": "DNB Bank",
    "YAR.OL": "Yara International",
    "MC.PA": "LVMH Moët Hennessy Louis Vuitton",
    "AI.PA": "L'Air Liquide",
}


# ---------------------------------------------------------------- Hilfen
def jetzt_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def norm_name(s: str) -> str:
    s = str(s or "").replace("ø", "o").replace("Ø", "O").replace("æ", "ae").replace("Æ", "AE").replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = s.replace("a/s", " as ").replace("&", " ").replace(".", "").replace("'", "").replace("’", "")
    w = [t for t in re.split(r"[^a-z0-9]+", s) if t and t not in RECHTSFORM]
    return " ".join(w)


def lies_europa(pfad: Path | None = None) -> list[dict]:
    with open(pfad or UNIVERSE, newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if (r.get("markt") or "").strip().upper() in MAERKTE]


def lies_csv(pfad: Path) -> list[dict]:
    if not pfad.exists():
        return []
    with open(pfad, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def schreib_csv(pfad: Path, felder: list[str], zeilen: list[dict]) -> None:
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=felder, extrasaction="ignore")
        w.writeheader()
        w.writerows(zeilen)


# ---------------------------------------------------------------- Netz mit Abstand + Cache
class Client:
    def __init__(self, cache: Path = CACHE, abstand: float = ABSTAND_S, session=None):
        self.cache = cache
        self.abstand = abstand
        self._letzt = 0.0
        self._s = session
        self.anfragen = 0

    def _session(self):
        if self._s is None:
            import requests
            self._s = requests.Session()
            self._s.headers.update(UA)
        return self._s

    def _pfad(self, url: str) -> Path:
        h = hashlib.sha1(url.encode()).hexdigest()[:16]
        art = "bericht" if "/api/" not in url else "api"
        return self.cache / art / f"{h}.json.gz"

    def hole_json(self, url: str, ttl: float | None = None) -> tuple[dict, str]:
        """→ (JSON, Abrufzeit UTC). ttl=None: Cache gilt für immer (Berichte ändern sich nicht)."""
        if url.startswith("/"):
            url = BASE + url
        p = self._pfad(url)
        meta = p.with_name(p.name.replace(".json.gz", ".meta"))
        if p.exists() and meta.exists():
            m = json.loads(meta.read_text())
            alter = time.time() - m.get("ts", 0)
            if ttl is None or alter < ttl:
                return json.loads(gzip.decompress(p.read_bytes()).decode("utf-8")), m.get("abgerufen_utc", "")
        warte = self.abstand - (time.monotonic() - self._letzt)
        if warte > 0:
            time.sleep(warte)
        letzter_fehler = None
        for versuch in range(VERSUCHE):
            try:
                self._letzt = time.monotonic()
                self.anfragen += 1
                r = self._session().get(url, timeout=120)
                if r.status_code in (429, 503):
                    time.sleep(10 * (versuch + 1))
                    continue
                if 400 <= r.status_code < 500:   # Client-Fehler (404 …): Wiederholen bringt nichts
                    raise RuntimeError(f"HTTP {r.status_code}: {url}")
                r.raise_for_status()
                daten = r.json()
                break
            except Exception as e:  # Netzfehler (Verbindungsabbrüche kommen vor) → warten mit wachsendem Abstand
                if str(e).startswith("HTTP 4"):
                    raise
                letzter_fehler = e
                if versuch < VERSUCHE - 1:
                    time.sleep(min(60.0, self.abstand * 2 ** (versuch + 1)))
        else:
            raise RuntimeError(f"Abruf fehlgeschlagen: {url}: {letzter_fehler}")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(gzip.compress(json.dumps(daten, ensure_ascii=False).encode("utf-8")))
        stempel = jetzt_utc()
        meta.write_text(json.dumps({"url": url, "abgerufen_utc": stempel, "ts": time.time()}))
        return daten, stempel


def api_url(pfad: str, params: dict) -> str:
    return BASE + pfad + "?" + urllib.parse.urlencode(params, safe="[]")


# ---------------------------------------------------------------- LEI-Zuordnung
def _lei_aus_entity(e: dict) -> str:
    a = e.get("attributes") or {}
    for k in ("identifier", "lei", "entity_identifier"):
        v = str(a.get(k) or "").strip().upper()
        if LEI_RE.match(v):
            return v
    v = str(e.get("id") or "").strip().upper()
    return v if LEI_RE.match(v) else ""


def entity_kandidaten(client: Client, such: str) -> list[dict]:
    """Entity-Suche: Teilstring im Namen, Groß/Klein egal (Flask-REST-JSONAPI-Filter „ilike“, geprüft 19.12.2026).
    Die Kurzform filter[name]=… vergleicht nur exakt und hilft hier nicht."""
    p = {"filter": json.dumps([{"name": "name", "op": "ilike", "val": f"%{such.replace(chr(34), '')}%"}],
                              ensure_ascii=False), "page[size]": "100"}
    try:
        d, _ = client.hole_json(api_url("/api/entities", p), ttl=API_TTL_S)
    except Exception as e:
        raise RuntimeError(f"Entity-Suche nicht erreichbar: {e}") from e
    return (d.get("data") if isinstance(d, dict) else None) or []


def waehle_lei(ziele, kandidaten: list[dict]) -> str:
    """Normierter Entity-Name gleich einem Zielnamen und genau eine LEI → LEI, sonst '' (lieber keine als eine
    falsche)."""
    ziele = {norm_name(z) for z in ([ziele] if isinstance(ziele, str) else ziele)} - {""}
    if not ziele:
        return ""
    leis = {_lei_aus_entity(e) for e in kandidaten
            if norm_name((e.get("attributes") or {}).get("name", "")) in ziele}
    leis.discard("")
    return leis.pop() if len(leis) == 1 else ""


def suchbegriffe(name: str, hinweis: str | None) -> list[str]:
    """Voller Hinweisname, Universumsname, dann deren erstes Wort (fängt Akzent-/Schreibvarianten im Rest ab)."""
    voll = [n for n in (hinweis, name) if n]
    erste = [n.split()[0].strip(",") for n in voll if len(n.split()[0]) >= 3]
    return list(dict.fromkeys(voll + erste))


def ordne_lei_zu(client: Client, werte: list[dict], bestehend: dict[str, dict],
                 fehler: dict[str, str] | None = None, zustand: dict | None = None) -> dict[str, dict]:
    """Fehlt das Netz dreimal in Folge, bricht die Suche ab (kein Dauerfeuer auf einen toten Dienst).
    zustand: zählt Netzausfälle über mehrere Aufrufe hinweg (Lauf ruft je Firma einzeln auf)."""
    erg = dict(bestehend)
    fehler = {} if fehler is None else fehler
    zustand = {} if zustand is None else zustand
    in_folge = zustand.get("in_folge", 0)
    for w in werte:
        t = w["ticker"]
        if t in erg and erg[t].get("lei"):
            continue
        if in_folge >= 3:
            fehler[t] = "übersprungen: filings.xbrl.org mehrfach nicht erreichbar"
            continue
        hinweis = NAMENSHINWEIS.get(t)
        ziele = {w["name"]} | ({hinweis} if hinweis else set())
        for n in suchbegriffe(w["name"], hinweis):
            try:
                kand = entity_kandidaten(client, n)
                in_folge = 0
            except RuntimeError as e:
                fehler[t] = str(e)[:200]
                in_folge += 1
                break
            # Hinweisname wörtlich (Groß/Klein egal) vorhanden → genau dieser; sonst normierter Vergleich
            wortgleich = {_lei_aus_entity(e) for e in kand if hinweis
                          and str((e.get("attributes") or {}).get("name", "")).casefold() == hinweis.casefold()} - {""}
            lei = wortgleich.pop() if len(wortgleich) == 1 else waehle_lei(ziele, kand)
            if lei:
                treffer = next(e["attributes"]["name"] for e in kand if _lei_aus_entity(e) == lei)
                erg[t] = {"ticker": t, "name": w["name"], "lei": lei,
                          "quelle": f"filings.xbrl.org/api/entities Suche '{n}' → '{treffer}' (Name exakt, eindeutig)"}
                break
    zustand["in_folge"] = in_folge
    return erg


# ---------------------------------------------------------------- Berichte
def filings_fuer_lei(client: Client, lei: str) -> list[dict]:
    """Berichte über die Entity-Beziehung /api/entities/<LEI>/filings (Filter auf /api/filings nach Entity oder
    fxo_id lieferten am 19.12.2026 immer 0 Treffer)."""
    d, _ = client.hole_json(api_url(f"/api/entities/{lei}/filings", {"page[size]": "100"}), ttl=API_TTL_S)
    return [f for f in (d.get("data") or []) if str((f.get("attributes") or {}).get("fxo_id", "")).startswith(lei)]


def sortiere_berichte(filings: list[dict]) -> list[dict]:
    """Nur Berichte mit xBRL-JSON; neuester zuerst (period_end, dann date_added, dann fxo_id-Lauf-Nr.)."""
    gut = [f for f in filings if (f.get("attributes") or {}).get("json_url") and (f["attributes"].get("period_end"))]
    return sorted(gut, key=lambda f: (str(f["attributes"]["period_end"]), str(f["attributes"].get("date_added") or ""),
                                      str(f["attributes"].get("fxo_id") or "")), reverse=True)


# ---------------------------------------------------------------- xBRL-JSON lesen
def _datum(s: str, ende: bool) -> dt.date:
    s = s.strip()
    if "T" in s:
        d, t = s.split("T", 1)
        tag = dt.date.fromisoformat(d)
        # OIM: Endzeitpunkt 00:00:00 ist exklusiv → Vortag ist der letzte Tag der Periode.
        if ende and t.startswith("00:00:00"):
            tag -= dt.timedelta(days=1)
        return tag
    return dt.date.fromisoformat(s)


def periode(p: str) -> tuple[str, str]:
    """→ (periode_ende ISO, dauer). dauer = 'stichtag' oder '<n>M'."""
    if "/" in p:
        a, e = p.split("/", 1)
        start = _datum(a, ende=False)
        ende = _datum(e, ende=True)
        monate = round(((ende - start).days + 1) / 30.44)
        return ende.isoformat(), f"{monate}M"
    return _datum(p, ende=True).isoformat(), "stichtag"


def lies_fakten(doc: dict) -> list[dict]:
    """Konsolidierte Fakten (ohne Dimensionen) der Ziel-Elemente → Liste von Zeilen (ohne ticker/quelle)."""
    facts = doc.get("facts") or {}
    gesucht = {c: k for k, cs in KENNZAHLEN.items() for c in cs}
    roh: dict[tuple, dict] = {}
    for f in facts.values():
        dims = f.get("dimensions") or {}
        c = dims.get("concept")
        if c not in gesucht or set(dims) - KERN_DIMS:
            continue
        v = f.get("value")
        if v is None or "period" not in dims:
            continue
        try:
            wert = float(v)
        except (TypeError, ValueError):
            continue
        pe, dauer = periode(dims["period"])
        unit = str(dims.get("unit") or "")
        waehrung = unit.split(":", 1)[1] if unit.startswith("iso4217:") else unit
        dec = f.get("decimals")
        schluessel = (c, pe, dauer, waehrung)
        alt = roh.get(schluessel)
        if alt is not None:
            # Doppelte Fakten: gleicher Wert → genaueren behalten; widersprüchlich → markieren und verwerfen.
            if abs(alt["_wert"] - wert) > 0.5 * 10 ** (-min(_dec(alt["decimals"]), _dec(dec))):
                alt["_konflikt"] = True
            elif _dec(dec) > _dec(alt["decimals"]):
                alt.update(_wert=wert, wert=_wert_text(v, wert), decimals=dec)
            continue
        roh[schluessel] = {"_c": c, "_wert": wert, "wert": _wert_text(v, wert), "periode_ende": pe, "dauer": dauer,
                           "waehrung": waehrung, "decimals": "" if dec is None else dec}
    # Ersatzelemente: je Kennzahl+Periode nur das erste Element der Liste.
    zeilen: dict[tuple, dict] = {}
    for r in roh.values():
        if r.get("_konflikt"):
            continue
        k = gesucht[r["_c"]]
        rang = KENNZAHLEN[k].index(r["_c"])
        key = (k, r["periode_ende"], r["dauer"], r["waehrung"])
        if key not in zeilen or rang < zeilen[key]["_rang"]:
            zeilen[key] = {**r, "kennzahl": k, "_rang": rang}
    aus = [{k: v for k, v in z.items() if not k.startswith("_")} for z in zeilen.values()]
    return sorted(aus, key=lambda z: (z["kennzahl"], z["periode_ende"], z["dauer"]))


def _wert_text(v, wert: float) -> str:
    """Ganze Zahlen ohne „.0“ (xBRL-JSON liefert teils Zahlen statt Text)."""
    return str(int(wert)) if wert.is_integer() and abs(wert) < 1e18 else str(v)


def _dec(d) -> float:
    if d in (None, "", "INF"):
        return 99.0
    try:
        return float(d)
    except (TypeError, ValueError):
        return 99.0


def ist_halbjahr(zeilen: list[dict], period_end: str) -> bool:
    """Bericht gilt als unterjährig, wenn die längste Fluss-Periode zum Berichtsstichtag < 10 Monate ist."""
    monate = [int(z["dauer"][:-1]) for z in zeilen if z["dauer"] != "stichtag" and z["periode_ende"] == period_end]
    return bool(monate) and max(monate) < 10


# ---------------------------------------------------------------- Ablauf je Firma
def kennzahlen_fuer(client: Client, ticker: str, lei: str) -> list[dict]:
    berichte = sortiere_berichte(filings_fuer_lei(client, lei))
    if not berichte:
        return []
    zeilen: list[dict] = []
    for i, f in enumerate(berichte[:4]):
        a = f["attributes"]
        url = BASE + a["json_url"] if a["json_url"].startswith("/") else a["json_url"]
        doc, abgerufen = client.hole_json(url)
        z = lies_fakten(doc)
        for r in z:
            r.update(ticker=ticker, lei=lei, quelle_url=url, abgerufen_utc=abgerufen)
        zeilen.extend(z)
        if not ist_halbjahr(z, str(a["period_end"])[:10]):
            break  # Jahresbericht erreicht (der neueste oder der nach einem Halbjahresbericht)
    # gleiche Kennzahl/Periode aus zwei Berichten (Vorjahreszahl im neueren Bericht) → neuester Bericht gewinnt
    eindeutig: dict[tuple, dict] = {}
    for r in zeilen:
        eindeutig.setdefault((r["kennzahl"], r["periode_ende"], r["dauer"], r["waehrung"]), r)
    return list(eindeutig.values())


def lauf(ticker: list[str] | None = None, max_n: int | None = None, client: Client | None = None,
         verbose: bool = False) -> dict:
    client = client or Client()
    werte = lies_europa()
    if ticker:
        wanted = {t.upper() for t in ticker}
        werte = [w for w in werte if w["ticker"].upper() in wanted]
    if max_n:
        werte = werte[:max_n]
    leis = {r["ticker"]: r for r in lies_csv(LEI_CSV) if r.get("lei")}
    fehler: dict[str, str] = {}
    zustand: dict = {}
    mit, ohne, n_zeilen = [], [], 0
    # Je Firma sofort schreiben: ein abgebrochener Lauf verliert nichts, der Cache macht den nächsten schnell.
    for i, w in enumerate(werte, 1):
        t = w["ticker"]
        if not (leis.get(t) or {}).get("lei"):
            leis = ordne_lei_zu(client, [w], leis, fehler, zustand)
            schreib_csv(LEI_CSV, LEI_FELDER, sorted(leis.values(), key=lambda r: r["ticker"]))
        lei = (leis.get(t) or {}).get("lei")
        z: list[dict] = []
        if lei and zustand.get("in_folge", 0) < 3:
            try:
                z = kennzahlen_fuer(client, t, lei)
            except Exception as e:  # einzelne Firma darf scheitern
                fehler[t] = str(e)[:200]
        (mit if z else ohne).append(t)
        n_zeilen += len(z)
        alt = [r for r in lies_csv(KZ_CSV) if r.get("ticker") != t]
        schreib_csv(KZ_CSV, KZ_FELDER, sorted(alt + z, key=lambda r: (r["ticker"], r["kennzahl"], r["periode_ende"],
                                                                      r["dauer"])))
        if verbose:
            print(f"[{i}/{len(werte)}] {t}: LEI {lei or '–'}, {len(z)} Zeilen", flush=True)
    return {"werte": len(werte), "mit_lei": sum(1 for w in werte if (leis.get(w["ticker"]) or {}).get("lei")),
            "mit_daten": mit, "ohne_daten": ohne, "fehler": fehler, "zeilen": n_zeilen, "anfragen": client.anfragen}


# ---------------------------------------------------------------- Zusammenfassung für die App (19.12.2026)
APP_FLUSS = ("umsatz", "operatives_ergebnis", "jahresergebnis", "operativer_cashflow")
APP_STICHTAG = ("eigenkapital", "eigenkapital_aktionaere", "zahlungsmittel", "finanzschulden_langfristig")


def app_daten(pfad: Path | None = None, jahre: int = 3) -> dict:
    """Je Ticker die letzten `jahre` Geschäftsjahre (Dauer 12M) mit Umsatz, op. Ergebnis, Jahresergebnis, op. Cashflow,
    den neuesten Stichtag (Eigenkapital, Zahlungsmittel, langfristige Finanzschulden) und – falls jünger als das letzte
    Geschäftsjahr – die neueste unterjährige Periode (3M/6M/9M). Werte unverändert aus kennzahlen.csv, je Zeile die
    Bericht-URL. Margen rechnet die App selbst (gekennzeichnet als eigene Rechnung)."""
    zeilen = lies_csv(pfad or KZ_CSV)
    je: dict[str, list[dict]] = {}
    for r in zeilen:
        je.setdefault(r["ticker"], []).append(r)
    out: dict = {}
    for t, rs in je.items():
        def gruppe(dauer: str, namen) -> dict[str, dict]:
            g: dict[str, dict] = {}
            for r in rs:
                if r["dauer"] == dauer and r["kennzahl"] in namen:
                    x = g.setdefault(r["periode_ende"], {"periode_ende": r["periode_ende"], "waehrung": r["waehrung"],
                                                         "quelle_url": r["quelle_url"]})
                    x[r["kennzahl"]] = float(r["wert"])
            return g
        gj = sorted(gruppe("12M", APP_FLUSS).values(), key=lambda x: x["periode_ende"], reverse=True)[:jahre]
        st = sorted(gruppe("stichtag", APP_STICHTAG).values(), key=lambda x: x["periode_ende"], reverse=True)
        uj = None
        for d in ("9M", "6M", "3M"):
            for x in gruppe(d, APP_FLUSS).values():
                if (not gj or x["periode_ende"] > gj[0]["periode_ende"]) and (uj is None or x["periode_ende"] > uj["periode_ende"]):
                    uj = dict(x, dauer=d)
        if not gj and not st and not uj:
            continue
        out[t] = {"lei": rs[0]["lei"], "jahre": gj, "stichtag": st[0] if st else None, "unterjahr": uj,
                  "abgerufen_utc": max(r["abgerufen_utc"] for r in rs)}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="ESEF-Kennzahlen europäischer Universumswerte (filings.xbrl.org)")
    ap.add_argument("--ticker", nargs="*", help="nur diese Ticker (z. B. SAP.DE)")
    ap.add_argument("--max", type=int, default=None, help="höchstens N Werte")
    a = ap.parse_args(argv)
    erg = lauf(a.ticker, a.max, verbose=True)
    print(f"ESEF: {erg['werte']} Europa-Werte, {erg['mit_lei']} mit LEI, {len(erg['mit_daten'])} Firmen mit Daten, "
          f"{len(erg['ohne_daten'])} ohne; {erg['zeilen']} Kennzahl-Zeilen, {erg['anfragen']} Netzabrufe.")
    for t, e in erg["fehler"].items():
        print(f"  Fehler {t}: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
