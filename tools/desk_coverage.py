"""Coverage-Übersicht Analyst-Desk: welche Werte aus desk/universe.csv haben eine Coverage-Akte, wie alt ist sie?

    python -m tools.desk_coverage [--stale 30]

Akte = desk/coverage/<TICKER>.md, erste Zeile „# <TICKER> – … · zuletzt aktualisiert: JJJJ-MM-TT“.
Meldet: Abdeckung je Markt/Sektor, veraltete Akten (> --stale Tage), Akten ohne Universum-Eintrag oder ohne gültiges Datum.
Rückgabe 1 nur bei Formfehlern (Akte ohne Universum-Eintrag/Datum), fehlende Akten sind kein Fehler (Aufbau läuft).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATE_RE = re.compile(r"zuletzt aktualisiert:\s*(\d{4}-\d{2}-\d{2})")


def read_files(cov_dir: Path) -> dict[str, str | None]:
    out = {}
    for f in sorted(cov_dir.glob("*.md")):
        if f.name.startswith("_"):
            continue
        first = f.read_text(encoding="utf-8").splitlines()[:1]
        m = DATE_RE.search(first[0]) if first else None
        out[f.stem] = m.group(1) if m else None
    return out


def report(universe: pd.DataFrame, files: dict, today: pd.Timestamp, stale: int) -> tuple[list[str], list[str]]:
    err = [f"{t}: Akte ohne Universum-Eintrag" for t in files if t not in set(universe["ticker"])]
    err += [f"{t}: kein Datum „zuletzt aktualisiert: JJJJ-MM-TT“ in Zeile 1" for t, d in files.items() if d is None]
    u = universe.assign(akte=universe["ticker"].isin(files.keys()))
    lines = [f"Coverage: {int(u['akte'].sum())}/{len(u)} Werte mit Akte", ""]
    grp = "markt" if "markt" in u else "sector"
    g = u.groupby(grp)["akte"].agg(["sum", "count"])
    lines += [f"- {k}: {int(r['sum'])}/{int(r['count'])}" for k, r in g.iterrows()]
    old = [(t, d) for t, d in files.items() if d and (today - pd.Timestamp(d)).days > stale]
    if old:
        lines += ["", f"Veraltet (> {stale} Tage): " + ", ".join(f"{t} ({d})" for t, d in old)]
    return lines, err


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--universe", default=str(ROOT / "desk" / "universe.csv"))
    ap.add_argument("--coverage", default=str(ROOT / "desk" / "coverage"))
    ap.add_argument("--stale", type=int, default=30)
    a = ap.parse_args(argv)
    lines, err = report(pd.read_csv(a.universe), read_files(Path(a.coverage)), pd.Timestamp.now().normalize(), a.stale)
    print("\n".join(lines))
    if err:
        print("FORMFEHLER:\n- " + "\n- ".join(err))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
