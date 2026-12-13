"""Ordervorschau und manuelle Orderübergabe (Scalable Capital) – der Desk handelt NIE selbst.

Nutzerauftrag 07.12.2026: „Die App darf keine echten Orders eigenständig auslösen. Eine Live-Order muss vor der Übermittlung
von mir ausdrücklich geprüft und bestätigt werden.“ und „Speichere oder protokolliere keine Zugangsdaten im Klartext.“

Darum:
- Dieses Modul rechnet nur (Stückzahl, Gegenwert, Kosten, Verlust bis Stop) und erzeugt einen Übergabetext.
- Es ruft keine Broker-Schnittstelle auf, öffnet keine Netzverbindung und liest keine Zugangsdaten.
- Der vorgeschlagene CLI-Befehl der offiziellen Scalable-CLI (`sc`, github.com/ScalableCapital/scalable-cli) ist nur der
  erste Schritt (Vorschau). Der Bestätigungsschritt (`--confirm <ID>`) wird nie erzeugt: den führt allein der Nutzer
  nach eigener Prüfung aus – oder er gibt die Order direkt in der Scalable-App ein.
- Konditionen aus desk/broker.json (öffentlich, „bestaetigt": false bis der Nutzer sie mit dem Preisverzeichnis abgleicht).

    python -m tools.desk_order D-20261205-1          # Vorschau für eine Idee aus desk/signals.csv
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / "desk" / "broker.json"
HANDEL = ROOT / "desk" / "scalable_handelbarkeit.csv"
FX = ROOT / "data" / "desk" / "macro" / "DEXUSEU.csv"
FORBIDDEN = ("--confirm",)          # wird nie erzeugt (Test prüft das)


def load_cfg(path: Path = CFG) -> dict:
    cfg = json.loads(path.read_text())
    bad = [k for k in cfg if re.search(r"pass|token|secret|key|pin|login", k, re.I)]
    if bad:
        raise ValueError(f"broker.json enthält verdächtige Schlüssel {bad} – Zugangsdaten gehören nicht ins Repo")
    return cfg


def _de(x: float, d: int) -> str:
    """Zahl im deutschen Format (Tausenderpunkt, Dezimalkomma)."""
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def isin_valid(isin: str) -> bool:
    """ISO 6166: 2 Buchstaben + 9 alphanumerisch + Prüfziffer (Luhn über Ziffernfolge)."""
    if not isinstance(isin, str) or not re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}[0-9]", isin):
        return False
    digits = "".join(str(int(c, 36)) for c in isin[:-1])
    s = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 0:
            d *= 2
            d = d - 9 if d > 9 else d
        s += d
    return (10 - s % 10) % 10 == int(isin[-1])


def liquidity_tier(turnover: float | None) -> str:
    if turnover is None or not math.isfinite(turnover):
        return "niedrig"
    return "hoch" if turnover >= 5e8 else "mittel" if turnover >= 5e7 else "niedrig"


# 13.12.2026: Fremdwährungen Europa außerhalb Euro. FRED liefert je USD; Kreuzkurs = Einheiten je EUR.
FX_FRED = {"GBP": ("DEXUSUK", "usd_je"), "CHF": ("DEXSZUS", "je_usd"), "SEK": ("DEXSDUS", "je_usd"),
           "DKK": ("DEXDNUS", "je_usd"), "NOK": ("DEXNOUS", "je_usd")}


def _reihe(sid: str) -> pd.Series:
    p = FX.parent / f"{sid}.csv"
    if not p.exists():
        return pd.Series(dtype=float)
    d = pd.read_csv(p)
    d.iloc[:, 1] = pd.to_numeric(d.iloc[:, 1], errors="coerce")
    d = d.dropna()
    return pd.Series(d.iloc[:, 1].to_numpy(float), index=pd.to_datetime(d.iloc[:, 0]).dt.date).sort_index()


def fx_je_eur(waehrung: str) -> pd.Series:
    """Einheiten der Währung je 1 EUR als Tagesreihe (USD: DEXUSEU; GBp = Pence: GBP×100). EUR → leere Reihe."""
    usd = _reihe("DEXUSEU")
    if waehrung == "USD":
        return usd
    w = "GBP" if waehrung == "GBp" else waehrung
    if w not in FX_FRED or not len(usd):
        return pd.Series(dtype=float)
    sid, art = FX_FRED[w]
    r = _reihe(sid)
    if not len(r):
        return r
    df = pd.concat([usd.rename("u"), r.rename("r")], axis=1).sort_index().ffill().dropna()
    s = df["u"] / df["r"] if art == "usd_je" else df["u"] * df["r"]
    return s * (100.0 if waehrung == "GBp" else 1.0)


def waehrung_von(ticker: str, uni: pd.DataFrame | None = None) -> str:
    """Handelswährung der Kursdatei: Spalte `waehrung` im Universum, sonst alte Regel (Punkt im Kürzel = EUR)."""
    try:
        u = uni if uni is not None else pd.read_csv(ROOT / "desk" / "universe.csv")
        if "waehrung" in u.columns:
            w = u.set_index("ticker")["waehrung"].get(ticker)
            if isinstance(w, str) and w:
                return w
    except Exception:
        pass
    return "EUR" if "." in ticker else "USD"


def eurusd(path: Path = FX) -> tuple[float | None, str | None]:
    """USD je EUR (FRED DEXUSEU), letzter Wert und Datum."""
    if not path.exists():
        return None, None
    d = pd.read_csv(path).dropna()
    d = d[pd.to_numeric(d.iloc[:, 1], errors="coerce").notna()]
    if not len(d):
        return None, None
    return float(d.iloc[-1, 1]), str(d.iloc[-1, 0])


def order_preview(ticker: str, price: float, stop_pct: float, target_pct: float, *, currency: str = "EUR",
                  fx_usd_per_eur: float | None = None, isin: str = "", turnover: float | None = None,
                  price_date: str = "", cfg: dict | None = None, venue: str | None = None,
                  scalable_status: str = "unbestätigt") -> dict:
    """Rechnet eine Kauf-Vorschau nach KONZEPT-Positionsregel (Risiko 0,75 % ÷ Stop-Abstand, max. 15 %).
    Keine Ausführung. Ergebnis enthält Hinweise, offene Fragen und einen Übergabetext."""
    cfg = cfg or load_cfg()
    venue = venue or cfg["handelsplatz_standard"]
    hinweise, offen = [], []
    if not (price > 0 and 0 < stop_pct < 1 and target_pct > 0):
        raise ValueError("Preis, Stop und Ziel müssen positiv sein (Stop < 100 %)")
    px_eur = price
    if currency != "EUR":                                         # fx_usd_per_eur = Einheiten der Währung je EUR
        if not fx_usd_per_eur:
            raise ValueError(f"{currency}-Wert ohne Wechselkurs – keine Vorschau")
        px_eur = price / fx_usd_per_eur
        hinweise.append(f"Kurs in {currency} an der Heimatbörse; bei Scalable wird in EUR an deutschen Plätzen gehandelt – "
                        "Ausführungskurs weicht um Wechselkurs und Spread ab.")
    cap = float(cfg["kapital_eur"])
    pos_eur = min(cap * cfg["risiko_je_idee"] / stop_pct, cap * cfg["max_position"])
    limit = px_eur * (1 + cfg["limit_puffer"])
    stueck = int(pos_eur // limit)
    if stueck < 1:
        offen.append(f"Positionsgröße {pos_eur:.0f} € reicht nicht für ein Stück zu {limit:.2f} € – keine Order sinnvoll.")
    wert = stueck * limit
    fee = float(cfg["gebuehr_je_order_eur"].get(venue, max(cfg["gebuehr_je_order_eur"].values())))
    tier = liquidity_tier(turnover)
    spread = cfg["spread_je_seite"][tier]
    kosten_runde = 2 * fee + 2 * spread * wert
    stop_px = limit * (1 - stop_pct)
    ziel_px = limit * (1 + target_pct)
    verlust = stueck * (limit - stop_px) + kosten_runde
    gewinn = stueck * (ziel_px - limit) - kosten_runde
    if not cfg.get("bestaetigt"):
        hinweise.append("Gebühren nicht mit dem aktuellen Preis-Leistungs-Verzeichnis bestätigt (Quelle: Sekundärquellen, "
                        "Stand " + cfg["stand"] + ").")
    if not isin_valid(isin):
        offen.append("ISIN fehlt oder ungültig – in der Scalable-App oder mit `sc broker search \"<Name>\" --json` "
                     "ermitteln und in desk/scalable_handelbarkeit.csv eintragen.")
    if scalable_status != "bestätigt":
        offen.append("Handelbarkeit bei Scalable nicht bestätigt (keine offizielle Gesamtliste verfügbar).")
    if tier == "niedrig":
        hinweise.append("Geringe Liquidität: Spread kann deutlich über dem Ansatz liegen – nur Limit-Order.")
    if price_date:
        hinweise.append(f"Kurs vom Handelsschluss {price_date} – vor der Eingabe aktuellen Kurs prüfen.")
    hinweise += ["Stop ist ein Analyse-Niveau; ob ein Stop-Auftrag gesetzt wird, entscheidet der Nutzer.",
                 "Totalverlust einzelner Aktien möglich; Kurslücken können über den Stop hinaus gehen.",
                 "Analyse aus dem Vorwärtstest, keine Anlageberatung und keine Prognose."]
    amt = round(wert, 2)
    cli = None
    if isin_valid(isin) and stueck >= 1:
        cli = (f"sc broker trade buy --isin {isin} --amount {amt:.2f} --order-type limit --limit-price {limit:.2f}")
    res = {
        "ticker": ticker, "isin": isin or None, "richtung": "Kauf (nur Long, ohne Hebel)", "ordertyp": "Limit",
        "handelsplatz": venue, "kurs_basis": round(price, 4), "waehrung": currency, "kurs_eur": round(px_eur, 4),
        "limit_eur": round(limit, 2), "stueck": stueck, "gegenwert_eur": amt,
        "positionsregel": (f"{_de(cfg['risiko_je_idee'] * 100, 2)} % Risiko ÷ Stop {_de(stop_pct * 100, 1)} %, max. "
                           f"{_de(cfg['max_position'] * 100, 0)} % von {_de(cap, 0)} €"),
        "gebuehr_je_order_eur": fee, "spread_ansatz_je_seite": spread, "liquiditaet": tier,
        "kosten_runde_eur": round(kosten_runde, 2), "stop_eur": round(stop_px, 2), "ziel_eur": round(ziel_px, 2),
        "verlust_bis_stop_eur": round(verlust, 2), "gewinn_bis_ziel_eur": round(gewinn, 2),
        "hinweise": hinweise, "offene_fragen": offen, "scalable": scalable_status,
        "cli_vorschau": cli,
        "cli_hinweis": ("Nur Vorschau-Schritt der offiziellen CLI. Bedeutung von --amount (Betrag/Stück) vor Nutzung mit "
                        "`sc broker trade --help` prüfen. Die Bestätigung führst ausschließlich du nach eigener Prüfung "
                        "aus; der Desk erzeugt sie nie."),
    }
    res["uebergabe"] = handoff_text(res)
    for f in FORBIDDEN:
        assert f not in json.dumps(res), "Bestätigungsschritt darf nie erzeugt werden"
    return res


def handoff_text(p: dict) -> str:
    L = [f"ORDER-ÜBERGABE (manuell, vom Nutzer zu prüfen) – {p['ticker']}",
         f"ISIN: {p['isin'] or 'FEHLT – vor Eingabe ermitteln'}",
         f"Kauf {p['stueck']} Stück, Limit {p['limit_eur']:.2f} €, Handelsplatz {p['handelsplatz']}",
         f"Gegenwert ≈ {p['gegenwert_eur']:.2f} € · Kosten Runde ≈ {p['kosten_runde_eur']:.2f} € (Ansatz)",
         f"Analyse-Stop {p['stop_eur']:.2f} € (Verlust ≈ {p['verlust_bis_stop_eur']:.2f} €) · "
         f"Analyse-Ziel {p['ziel_eur']:.2f} € (Gewinn ≈ {p['gewinn_bis_ziel_eur']:.2f} €)"]
    if p["offene_fragen"]:
        L.append("Offen: " + " | ".join(p["offene_fragen"]))
    L.append("Keine Anlageberatung. Der Desk hat nichts ausgeführt.")
    return "\n".join(L)


def tradability(path: Path = HANDEL) -> dict:
    if not path.exists():
        return {}
    d = pd.read_csv(path, dtype=str).fillna("")
    return {r["ticker"]: r for r in d.to_dict("records")}


def preview_for_signal(sig_id: str, signals: Path = ROOT / "desk" / "signals.csv",
                       prices: Path = ROOT / "data" / "desk" / "prices") -> dict:
    s = pd.read_csv(signals).set_index("id").loc[sig_id]
    t = s["ticker"]
    px = pd.read_csv(prices / f"{t}.csv")
    last = px.iloc[-1]
    to = float((px["close"] * px["volume"]).tail(60).median())
    tr = tradability().get(t, {})
    cur = waehrung_von(t)
    fxs = fx_je_eur(cur) if cur != "EUR" else pd.Series(dtype=float)
    fx = float(fxs.iloc[-1]) if len(fxs) else None
    if fx and cur not in ("EUR", "USD"):                           # Umsatz in EUR für die Liquiditätsstufe
        to = to / fx
    return order_preview(t, float(last["close"]), float(s["stop_pct"]), float(s["target_pct"]), currency=cur,
                         fx_usd_per_eur=fx, isin=tr.get("isin", ""), turnover=to, price_date=str(last["date"]),
                         scalable_status=tr.get("status") or "unbestätigt")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("signal_id")
    a = ap.parse_args(argv)
    p = preview_for_signal(a.signal_id)
    print(p["uebergabe"])
    if p["cli_vorschau"]:
        print("\nCLI (nur Vorschau):", p["cli_vorschau"])
    print("\n" + p["cli_hinweis"])


if __name__ == "__main__":
    main()
