"""Risiko-/Rendite-Kennzahlen einer Tageskurve mit dem freien Paket `quantstats` (Nutzer 19.12.2026, Punkt 5).

Eingabe: Tageskurve als Liste {datum, depot, spy} (so liefert sie `tools.desk_paper.simulate_book()["verlauf"]`).
Ausgabe: Sharpe, Sortino, Volatilität, maximaler Rückgang, Calmar, Beta/Alpha gegen SPY, Anteil positiver Tage – jeweils
für Depot und SPY. Unter MIN_TAGE Tagen wird ausdrücklich „statistisch nicht belastbar“ vermerkt; die Annahme-Regel
(KONZEPT) bleibt allein maßgeblich, diese Zahlen sind nur Beschreibung.

    python -m tools.desk_kennzahlen          # Papierdepot gegen SPY als Markdown
"""
from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd

MIN_TAGE = 60          # darunter: Kennzahlen nur zur Orientierung
TAGE_JAHR = 252


def _serie(verlauf: list[dict], spalte: str) -> pd.Series:
    d = pd.DataFrame(verlauf)
    s = pd.Series(d[spalte].astype(float).values, index=pd.to_datetime(d["datum"]))
    return s.pct_change().dropna()


def kennzahlen(verlauf: list[dict]) -> dict:
    if not verlauf or len(verlauf) < 3:
        return {"tage": len(verlauf or []), "belastbar": False}
    import quantstats as qs
    r, b = _serie(verlauf, "depot"), _serie(verlauf, "spy")
    out = {"tage": int(len(r)), "belastbar": len(r) >= MIN_TAGE}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for name, s in (("depot", r), ("spy", b)):
            flat = s.std() == 0
            out[name] = {
                "rendite": float((1 + s).prod() - 1),
                "volatilitaet": float(qs.stats.volatility(s, periods=TAGE_JAHR)),
                "sharpe": None if flat else float(qs.stats.sharpe(s, periods=TAGE_JAHR)),
                "sortino": None if flat else float(qs.stats.sortino(s, periods=TAGE_JAHR)),
                "max_rueckgang": float(qs.stats.max_drawdown(s)),
                "positive_tage": float((s > 0).mean()),
            }
        if r.std() > 0 and b.std() > 0:
            g = qs.stats.greeks(r, b, periods=TAGE_JAHR)
            out["beta"], out["alpha_jahr"] = float(g["beta"]), float(g["alpha"])
            out["korrelation"] = float(np.corrcoef(r, b)[0, 1])
    return out


def _p(x, pct=True):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "–"
    return f"{x:+.2%}" if pct else f"{x:.2f}"


def markdown(k: dict, titel: str = "Papierdepot gegen SPY (quantstats)") -> list[str]:
    L = [f"## {titel}", ""]
    if k.get("tage", 0) < 3 or "depot" not in k:
        return L + ["Noch zu wenige Tage für Kennzahlen.", ""]
    zeilen = [("Rendite ab 1. Schlusskurs", "rendite", True), ("Volatilität p. a.", "volatilitaet", True), ("Sharpe", "sharpe", False),
              ("Sortino", "sortino", False), ("Max. Rückgang", "max_rueckgang", True), ("Positive Tage", "positive_tage", True)]
    L += ["| Kennzahl | Papierdepot | SPY |", "|---|---:|---:|"]
    L += [f"| {n} | {_p(k['depot'][s], p)} | {_p(k['spy'][s], p)} |" for n, s, p in zeilen]
    if "beta" in k:
        L += ["", f"Beta {k['beta']:.2f} · Alpha p. a. {_p(k['alpha_jahr'])} · Korrelation {k['korrelation']:.2f}"]
    L += ["", f"{k['tage']} Tagesrenditen." + ("" if k["belastbar"] else
          f" **Statistisch nicht belastbar** (unter {MIN_TAGE} Tagen; Jahreswerte hochgerechnet). Maßgeblich bleibt die "
          "Annahme-Regel."), ""]
    return L


def main(argv=None) -> int:
    from tools import desk_paper as P
    k = kennzahlen(P.simulate_book()["verlauf"])
    print("\n".join(markdown(k)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
