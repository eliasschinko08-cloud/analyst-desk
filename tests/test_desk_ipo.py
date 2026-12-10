from tools import desk_ipo as I

FEED = """<feed><entry><title>424B4 - Arxis, Inc. (0002093536) (Filer)</title>
<link rel="alternate" type="text/html" href="https://www.sec.gov/Archives/x-index.htm"/>
<updated>2026-12-09T17:02:47-05:00</updated></entry>
<entry><title>8-K - Other (0000000001) (Filer)</title></entry></feed>"""


def test_parse_feed():
    r = I.parse_feed(FEED)
    assert len(r) == 1 and r[0]["cik"] == 2093536 and r[0]["prospekt_utc"] == "2026-12-09T22:02:47Z"


def test_classify():
    assert I.classify(["424B4", "EFFECT", "S-1/A", "S-1"]) == "S-1"
    assert I.classify(["424B4", "F-1"]) == "F-1"
    assert I.classify(["424B4", "S-1", "10-K"]) is None        # schon börsennotiert → Folgeemission
    assert I.classify(["424B4", "S-3"]) is None


def test_kandidaten_count_from_prospectus(tmp_path):
    import pandas as pd
    out = tmp_path / "b.csv"
    pd.DataFrame([{"cik": 1, "name": "X", "ticker": "XX", "boerse": "Nasdaq", "prospekt_utc": "2026-12-09T22:00:00Z",
                   "prospekt_url": "u", "erstregistrierung": "S-1", "erkannt_utc": "2026-12-10T00:00:00Z"}]).to_csv(out, index=False)
    uni = tmp_path / "u.csv"
    pd.DataFrame({"ticker": ["AAA"]}).to_csv(uni, index=False)
    (tmp_path / "k").mkdir()
    pd.DataFrame({"date": ["2026-12-01", "2026-12-08", "2026-12-10"], "close": [1, 1, 1]}).to_csv(tmp_path / "k" / "XX.csv", index=False)
    k = I.kandidaten(out, uni, tmp_path / "k")
    assert k[0]["kurstage"] == 1
