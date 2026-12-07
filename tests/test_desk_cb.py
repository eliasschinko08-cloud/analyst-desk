from tools import desk_cb as C

RSS = """﻿<?xml version="1.0"?><rss><channel><item><title>FOMC statement</title>
<link><![CDATA[https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm]]></link>
<pubDate>Wed, 09 Dec 2026 19:00:00 GMT</pubDate></item></channel></rss>"""

ATOM = """<?xml version='1.0'?><feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
<entry><id>http://arxiv.org/abs/2612.00001v1</id><title>Post-earnings
 drift</title><published>2026-12-03T15:04:17Z</published><summary>We study PEAD.</summary>
<author><name>A. B</name></author><arxiv:primary_category term="q-fin.TR"/></entry></feed>"""


def test_parse_rss_with_bom():
    r = C.parse_rss(RSS, "Fed")
    assert r[0]["titel"] == "FOMC statement" and r[0]["veroeffentlicht_utc"] == "2026-12-09T19:00:00Z"


def test_parse_arxiv_and_append_only(tmp_path):
    rows = C.parse_arxiv(ATOM)
    assert rows[0]["id"] == "2612.00001v1" and rows[0]["titel"] == "Post-earnings drift" and rows[0]["kategorie"] == "q-fin.TR"
    p = tmp_path / "ax.csv"
    assert C._append(rows, p, C.AX_COLS) == 1
    assert C._append(rows, p, C.AX_COLS) == 0
    assert len(p.read_text().strip().splitlines()) == 2
