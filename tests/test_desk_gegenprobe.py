import pandas as pd

from tools import desk_gegenprobe as G


def test_vergleich_form4_gleich_und_abweichend():
    eigen = pd.DataFrame({"shares": [100.0, 50.0], "price": [10.0, 11.0]})
    fremd = pd.DataFrame({"Code": ["P", "P", "S"], "Shares": [100, 50, 999], "Price": [10.0, 11.0, 1.0]})
    assert G.vergleich_form4(eigen, fremd)["gleich"]
    fremd2 = pd.DataFrame({"Code": ["P"], "Shares": [140], "Price": [10.0]})
    assert not G.vergleich_form4(eigen, fremd2)["gleich"]


def test_ohne_edgartools_kein_absturz(monkeypatch):
    def boom():
        raise ImportError
    monkeypatch.setattr(G, "_edgar", boom)
    assert "nicht installiert" in G.lauf(1)["status"]
