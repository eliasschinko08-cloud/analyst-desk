import io
import zipfile

from tools import desk_ftd as F


def _zip(text: str) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("cnsfails202611a.txt", text)
    return b.getvalue()


def test_links_neueste_zuerst():
    html = '<a href="/files/x/cnsfails202610a.zip"></a><a href="/files/x/cnsfails202611a.zip"></a><a href="/files/x/cnsfails202610b.zip"></a>'
    assert [u.rsplit("/", 1)[-1] for u in F.links(html, 2)] == ["cnsfails202611a.zip", "cnsfails202610b.zip"]


def test_parse_zip_filtert_universum_und_trailer():
    t = ("SETTLEMENT DATE|CUSIP|SYMBOL|QUANTITY (FAILS)|DESCRIPTION|PRICE\n"
         "20261102|1|AAPL|1000|APPLE INC|200.5\n20261102|2|XYZ|5|X|1\n20261103|1|AAPL|3000|APPLE INC|201\n"
         "Trailer record count 3\n")
    d = F.parse_zip(_zip(t), {"AAPL"}, "cnsfails202611a.zip")
    assert list(d["ticker"]) == ["AAPL", "AAPL"] and list(d["fails"]) == [1000, 3000] and d["datum"].iloc[0] == "2026-11-02"


def test_uebersicht_mit_volumen(tmp_path):
    p = tmp_path / "ftd.csv"
    p.write_text("datei,datum,ticker,fails,preis\na,2026-11-02,AAPL,1000,200\na,2026-11-03,AAPL,3000,201\n")
    pr = tmp_path / "prices"
    pr.mkdir()
    (pr / "AAPL.csv").write_text("date,volume\n" + "".join(f"2026-10-{d:02d},6000\n" for d in range(1, 21)))
    u = F.uebersicht(p, prices=pr)["AAPL"]
    assert u["tage_mit_fails"] == 2 and u["max_stueck"] == 3000 and u["max_datum"] == "2026-11-03" and u["max_tagesvol"] == 0.5
