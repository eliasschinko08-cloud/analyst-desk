import pandas as pd

from tools import desk_scout as S


def test_merkmale_aus_text():
    assert S.merkmale("Insider-Cluster 2 Käufer, 1,189 T$ (inkl. CEO/CFO) · Umsatz +22% CY2026Q3") == ["insider_cluster", "chef", "umsatz"]
    assert S.merkmale("13D neu (1×, zuletzt 2026-12-01): X · Rückkauf: Aktienzahl -4% zum Vorjahr") == ["13d", "rueckkauf"]


def test_nach_merkmal_zaehlt_fertige():
    d = pd.DataFrame([{"id": "a", "status": "fertig", "rendite": 0.05, "ueber_spy": 0.02},
                      {"id": "b", "status": "offen", "rendite": 0.01, "ueber_spy": 0.0}])
    lg = pd.DataFrame([{"id": "a", "signale": "Insider-Cluster 2 Käufer"}, {"id": "b", "signale": "Insider-Cluster 3 Käufer"}])
    m = S.nach_merkmal(d, lg)["insider_cluster"]
    assert m["protokolliert"] == 2 and m["fertig"] == 1 and abs(m["ueber_spy_mittel"] - 0.02) < 1e-12 and not m["urteil_moeglich"]
