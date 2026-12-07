import json

import pytest

from tools import desk_av as A

T = {"symbol": "XYZ", "quarter": "2026Q3", "transcript": [
    {"speaker": "Op", "title": "Operator", "content": "Welcome", "sentiment": "0.0"},
    {"speaker": "CEO", "title": "Chief Executive Officer", "content": "Demand may face headwinds but growth is strong", "sentiment": "0.6"},
    {"speaker": "Ann", "title": "Analyst", "content": "Question on margins", "sentiment": "0.1"}]}


def test_summary_splits_company_and_analysts(tmp_path):
    p = tmp_path / "t.json"; p.write_text(json.dumps(T))
    s = A.ingest_transcript(p, base=tmp_path)
    assert s["stimmung_unternehmen"] == 0.6 and s["stimmung_analysten"] == 0.1 and s["unsicherheit_pro_1000"] > 0
    assert A.overview(tmp_path)["transkripte"][0]["ticker"] == "XYZ"


def test_empty_response_rejected(tmp_path):
    p = tmp_path / "t.json"; p.write_text(json.dumps({"Information": "rate limit"}))
    with pytest.raises(ValueError):
        A.ingest_transcript(p, base=tmp_path)


def test_plan_nur_fokus_und_neu(tmp_path, monkeypatch):
    import pandas as pd
    from tools import desk_av as A
    ev = tmp_path / "data" / "desk"; ev.mkdir(parents=True)
    pd.DataFrame([{"ticker": "LULU", "accepted_utc": "2026-12-08T21:05:00Z", "form": "8-K"},
                  {"ticker": "XYZ", "accepted_utc": "2026-12-08T21:05:00Z", "form": "8-K"},
                  {"ticker": "ADBE", "accepted_utc": "2026-11-01T21:05:00Z", "form": "8-K"}]).to_csv(ev / "earnings_8k.csv", index=False)
    monkeypatch.setattr(A, "ROOT", tmp_path)
    p = A.plan(now="2026-12-09T08:00:00Z", base=tmp_path / "av", focus={"LULU", "ADBE"})
    assert p == [("LULU", "2026Q4 / 2026Q3 / 2027Q4", "Zahlen am 08.12.")]
    assert A.kandidaten("ULTA", pd.Timestamp("2027-03-05"), ["2026Q3"]) == ["2026Q4"]
