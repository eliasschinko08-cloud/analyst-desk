"""Claude-Code-Hook (PreToolUse, Bash): vor jedem `git commit` muss `python -m tools.desk_check` ok sein.

Nutzer 19.12.2026 (Punkt 1 „Commit-Schutz“): gilt für jede Sitzung in diesem Repo – Läufer, geplante Aufgaben,
Unter-Agenten –, auch wenn der Git-Hook (.githooks/pre-commit) im Klon nicht aktiviert ist. Exit 2 blockiert den Aufruf
und gibt die Meldung an Claude zurück. Alle anderen Befehle laufen unverändert.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMIT = re.compile(r"(^|[;&|(\s])git(\s+-C\s+\S+)?\s+commit\b")


def ist_commit(befehl: str) -> bool:
    return bool(COMMIT.search(befehl or ""))


def main() -> int:
    try:
        daten = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    befehl = (daten.get("tool_input") or {}).get("command", "")
    if not ist_commit(befehl):
        return 0
    r = subprocess.run([sys.executable, "-m", "tools.desk_check"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print("Commit blockiert: python -m tools.desk_check ist nicht ok.\n" + (r.stdout + r.stderr)[-1500:], file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
