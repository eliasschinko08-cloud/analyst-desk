import pandas as pd

from tools import desk_coverage as C


def test_report_counts_and_errors(tmp_path):
    (tmp_path / "AAA.md").write_text("# AAA – A (T · S) · zuletzt aktualisiert: 2026-10-01\n", encoding="utf-8")
    (tmp_path / "BBB.md").write_text("# BBB – ohne Datum\n", encoding="utf-8")
    (tmp_path / "ZZZ.md").write_text("# ZZZ – x · zuletzt aktualisiert: 2026-12-01\n", encoding="utf-8")
    (tmp_path / "_VORLAGE.md").write_text("# <TICKER>\n", encoding="utf-8")
    uni = pd.DataFrame({"ticker": ["AAA", "BBB", "CCC"], "markt": ["US", "US", "XETRA"]})
    files = C.read_files(tmp_path)
    assert "_VORLAGE" not in files and files["AAA"] == "2026-10-01" and files["BBB"] is None
    lines, err = C.report(uni, files, pd.Timestamp("2026-12-05"), 30)
    txt = "\n".join(lines)
    assert "2/3" in txt and "US: 2/2" in txt and "XETRA: 0/1" in txt and "AAA (2026-10-01)" in txt
    assert any("ZZZ" in e for e in err) and any("BBB" in e for e in err)


def test_real_coverage_files_valid():
    _, err = C.report(pd.read_csv(C.ROOT / "desk" / "universe.csv"), C.read_files(C.ROOT / "desk" / "coverage"),
                      pd.Timestamp("2026-12-05"), 30)
    assert err == []
