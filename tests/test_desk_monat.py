from tools import desk_monat as M


def test_build_hat_alle_abschnitte():
    t = M.build("2026-12")
    for h in ("## 1. Zahlen je Buch", "## 2. Markt", "## 3. Betrieb", "## 4. TEAM:", "## 5. TEAM:", "## 6. TEAM:"):
        assert h in t
    assert "| Desk-Ideen |" in t
