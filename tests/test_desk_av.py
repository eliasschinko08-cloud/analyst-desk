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
