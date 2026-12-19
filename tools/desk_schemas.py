"""Feste Datenregeln je Tabelle mit dem freien Paket `pandera` (Nutzer 19.12.2026, Punkt 4).

Jede Regel beschreibt, was eine Zahl sein *muss* (Typ, Bereich, Pflichtfeld, Eindeutigkeit). Verstöße werden nicht
korrigiert, sondern von `tools/desk_dq.py` als Fehler gemeldet – die betroffene Zahl soll dann nicht ungeprüft in Radar,
Akten oder App wandern. Bewusst weit gefasst: z. B. Margen −50 … +1 sind „möglich“ (Biotech, Bitcoin-Bestände); was
darüber hinaus „unplausibel“ ist, bleibt eine Warnung im bisherigen desk_dq-Teil.

    python -m tools.desk_schemas          # alle Tabellen prüfen, Verstöße drucken
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pandera.pandas as pa
from pandera.pandas import Check, Column, DataFrameSchema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
TICKER = r"^[A-Z0-9][A-Z0-9.\-^=]{0,14}$"

KURSE = DataFrameSchema({
    "date": Column(str, Check.str_matches(r"^\d{4}-\d{2}-\d{2}$"), unique=True),
    "open": Column(float, Check.gt(0), coerce=True),
    "high": Column(float, Check.gt(0), coerce=True),
    "low": Column(float, Check.gt(0), coerce=True),
    "close": Column(float, Check.gt(0), coerce=True),
    "volume": Column(float, Check.ge(0), nullable=True, coerce=True, required=False),
}, checks=[Check(lambda d: d["high"] >= d["low"] - 1e-9, error="Hoch unter Tief")], strict=False)

QUARTALE = DataFrameSchema({
    "ticker": Column(str, Check.str_matches(TICKER)),
    # Platzhalterzeilen ohne Quartals-XBRL (6-K/20-F-Emittenten wie ASML, TSM, NBIS) haben kein Quartal → erlaubt,
    # aber dann darf auch keine Zahl ohne Quartal dastehen (Tabellenregel unten)
    "quartal_ende": Column(str, Check.str_matches(r"^\d{4}-\d{2}-\d{2}$"), nullable=True),
    "umsatz_q": Column(float, Check.ge(0), nullable=True, coerce=True),
    # Margen > 100 % sind echt möglich (MSTR: Bitcoin-Bewertung im operativen Ergebnis) → hier nur Größenordnungs-
    # bzw. Einheitenfehler (|Marge| > 500 = 50.000 %); „unplausibel“ bleibt Warnung im desk_dq-Teil
    "op_marge": Column(float, Check.in_range(-500, 500), nullable=True, coerce=True),
    "netto_marge": Column(float, Check.in_range(-500, 500), nullable=True, coerce=True),
    "aktien": Column(float, Check.gt(0), nullable=True, coerce=True),
    "quelle": Column(str, Check.str_length(min_value=3)),
    "abruf": Column(str, Check.str_matches(r"^\d{4}-\d{2}-\d{2}")),
}, checks=[Check(lambda d: ~(d["quartal_ende"].isna() & d["umsatz_q"].notna()), error="Umsatz ohne Quartal")],
   unique=["ticker"], strict=False)

INSIDER = DataFrameSchema({
    "ticker": Column(str, Check.str_matches(TICKER)),
    "filed": Column(str, Check.str_matches(r"^\d{4}-\d{2}-\d{2}$")),
    "trade_date": Column(str, Check.str_matches(r"^\d{4}-\d{2}-\d{2}$"), nullable=True),
    "ad": Column(str, Check.isin(["A", "D"]), nullable=True),
    "shares": Column(float, Check.ge(0), nullable=True, coerce=True),
    "price": Column(float, Check.ge(0), nullable=True, coerce=True),
    "url": Column(str, Check.str_startswith("https://www.sec.gov/")),
}, strict=False)

TERMINE = DataFrameSchema({
    "ticker": Column(str, Check.str_matches(TICKER)),
    "datum": Column(str, Check.str_matches(r"^\d{4}-\d{2}-\d{2}$")),
    "quelle": Column(str, Check.str_length(min_value=2)),
}, strict=False)

MAKRO = DataFrameSchema({
    "date": Column(str, Check.str_matches(r"^\d{4}-\d{2}-\d{2}$"), unique=True),
    "value": Column(float, nullable=True, coerce=True),
}, strict=False)


def pruefen(schema: DataFrameSchema, df: pd.DataFrame, max_meldungen: int = 3) -> list[str]:
    """Liste lesbarer Verstöße (leer = ok)."""
    try:
        schema.validate(df, lazy=True)
        return []
    except pa.errors.SchemaErrors as e:
        fc = e.failure_cases
        out = []
        for (spalte, regel), g in fc.groupby(["column", "check"], dropna=False, sort=False):
            bsp = ", ".join(str(x) for x in g["failure_case"].head(max_meldungen))
            zeilen = g["index"].dropna().astype(int).head(max_meldungen).tolist() if "index" in g else []
            out.append(f"{spalte if pd.notna(spalte) else 'Tabelle'}: {regel} – {len(g)}× (z. B. {bsp}"
                       + (f"; Zeile {', '.join(str(z + 2) for z in zeilen)}" if zeilen else "") + ")")
        return out


def _lies(p: Path) -> pd.DataFrame:
    return pd.read_csv(p, dtype={"date": str, "filed": str, "trade_date": str, "datum": str, "quartal_ende": str,
                                 "abruf": str, "ad": str})


def alle(data: Path = DATA) -> list[tuple[str, str]]:
    """(Datei, Verstoß) für alle bekannten Tabellen."""
    ziele = [(data / "fundamentals.csv", QUARTALE), (data / "insider" / "form4.csv", INSIDER),
             (data / "termine.csv", TERMINE)]
    ziele += [(p, KURSE) for p in sorted((data / "prices").glob("*.csv"))]
    ziele += [(p, MAKRO) for p in sorted((data / "macro").glob("*.csv"))]
    out = []
    for p, s in ziele:
        if not p.exists():
            continue
        try:
            fehler = pruefen(s, _lies(p))
        except Exception as e:   # unlesbare Datei ist selbst ein Befund
            fehler = [f"nicht lesbar: {type(e).__name__}: {e}"]
        out += [(str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p), f) for f in fehler]
    return out


def main(argv=None) -> int:
    v = alle()
    for d, f in v:
        print(f"{d}: {f}")
    print(f"{len(v)} Regelverstöße")
    return 1 if v else 0


if __name__ == "__main__":
    sys.exit(main())
