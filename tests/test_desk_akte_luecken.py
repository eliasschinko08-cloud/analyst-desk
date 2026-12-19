"""Akten-Entwurf nutzt neueres 10-Q/6-K-Quartal aus sec_luecken.csv (19.12.2026)."""
from tools import desk_akte as A

CSV = """ticker,form,eingereicht,periode_ende,kennzahl,wert,quelle_url,herleitung
XYZ,10-Q,2026-10-30,2026-09-30,umsatz_q,2000000000,https://www.sec.gov/x.htm,a
XYZ,10-Q,2026-10-30,2026-09-30,op_ergebnis_q,300000000,https://www.sec.gov/x.htm,b
XYZ,10-Q,2026-07-30,2026-06-30,umsatz_q,1900000000,https://www.sec.gov/y.htm,c
"""


def test_neuere_periode(tmp_path):
    p = tmp_path / "l.csv"
    p.write_text(CSV)
    l = A.sec_luecke("XYZ", "2026-03-31", p)
    assert l["periode_ende"] == "2026-09-30" and l["umsatz_q"] == 2e9 and l["op_ergebnis_q"] == 3e8
    z = A.luecke_zeile(l)
    assert "2,00 Mrd. $" in z and "15,0 %" in z and "https://www.sec.gov/x.htm" in z and z.startswith("\n")


def test_nicht_neuer_oder_fehlt(tmp_path):
    p = tmp_path / "l.csv"
    p.write_text(CSV)
    assert A.sec_luecke("XYZ", "2026-09-30", p) is None
    assert A.sec_luecke("ABC", None, p) is None
    assert A.luecke_zeile(None) == ""
