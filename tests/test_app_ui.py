"""Schnelle Grundprüfung der Web-App app/desk/index.html (18.12.2026) – läuft ohne Browser.

Fängt Fehler ab, die schon vorkamen: Syntaxfehler in einem Skriptblock, Währung pauschal als $/€ statt je Wert
(Straumann in „$“), Icons durch esc() als roher Code sichtbar, fehlender Doctype (Artifact lehnt die Seite dann ab).
"""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

HTML = Path(__file__).resolve().parents[1] / "app" / "desk" / "index.html"
SRC = HTML.read_text(encoding="utf-8")
SKRIPTE = re.findall(r"<script>([\s\S]*?)</script>", SRC)


def test_doctype_und_version():
    assert SRC.lstrip().lower().startswith("<!doctype html>")
    assert re.search(r"App \d\d\.\d\d\. [a-z]", SRC), "Versionsangabe im Kopf fehlt"


@pytest.mark.skipif(not shutil.which("node"), reason="node fehlt")
def test_alle_skriptbloecke_parsen(tmp_path):
    js = "const fs=require('fs');const L=JSON.parse(fs.readFileSync(process.argv[1],'utf8'));let i=0;" \
         "for(const s of L){try{new Function(s)}catch(e){console.error('Block '+i+': '+e.message);process.exit(1)}i++}"
    f = tmp_path / "s.json"
    import json
    f.write_text(json.dumps(SKRIPTE), encoding="utf-8")
    r = subprocess.run(["node", "-e", js, str(f)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    assert len(SKRIPTE) >= 10


def test_waehrung_nur_zentral():
    # Seit 18.12.2026 nur CURW/CURT; alte Muster zeigten CHF/Pence/Kronen-Werte als „$“ oder „€“
    for muster in ("waehrung==='USD'?' $'", "markt==='US'?' $':' €'", "waehrung==='EUR'?' €':I.waehrung==='USD'"):
        assert muster not in SRC, muster
    assert "window.CURW=" in SRC and "window.CURT=" in SRC


def test_icons_nicht_escaped():
    # esc(ICI(...)) oder esc(l) über Text mit Icon macht das SVG als Text sichtbar
    assert not re.search(r"esc\(\s*ICI\(", SRC)
    assert not re.search(r"esc\(\s*''\s*\+\s*ICI\(", SRC)


def test_keine_order_ausloesung():
    # Nutzer-Vorgabe: Die App löst keine Order aus – keine Aufrufe an Broker-APIs
    for wort in ("api.scalable", "placeOrder", "submitOrder", "/orders"):
        assert wort not in SRC, wort
