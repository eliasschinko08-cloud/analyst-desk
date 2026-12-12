from tools import desk_paper as P, desk_sources as S


class _R:
    status_code = 200


def test_yahoo_symbol_map_for_crypto_etps():
    seen = []
    S.yahoo_get("A3GPMN", "1mo", get=lambda u: seen.append(u) or _R())
    S.yahoo_get("AAPL", "1mo", get=lambda u: seen.append(u) or _R())
    assert "BITC.AS" in seen[0] and "A3GPMN" not in seen[0]
    assert "AAPL" in seen[1]


def test_paper_crypto_costs_conservative():
    cfg = {"gebuehr_je_order_eur": {"x": 0.99}, "handelsplatz_standard": "x", "spread_je_seite": {"hoch": 0.0005, "mittel": 0.001, "niedrig": 0.003}}
    assert abs(P._costs(cfg, 1000, 1e9, "KRYPTO-ETP") - (0.99 + 10)) < 1e-9
    assert P._costs(cfg, 1000, 1e9, "US") < 2
