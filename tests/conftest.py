import pytest


@pytest.fixture(autouse=True)
def _kontingent_im_tmp(tmp_path, monkeypatch):
    """Tests buchen nie ins echte Kontingent-Buch (data/desk/kontingent)."""
    from tools import desk_kontingent as K
    monkeypatch.setattr(K, "DIR", tmp_path / "kontingent")
