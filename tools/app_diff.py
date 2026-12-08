"""Vergleicht app/desk/ mit der veröffentlichten Artifact-Version.

Eingabe: JSON-Antwort von list_files (Datei-Pfad als Argument).
Ausgabe: JSON-Liste [{"as": ..., "path": ...}] der neuen oder geänderten Dateien.
Veröffentlicht selbst nichts.
"""
import hashlib, json, sys
from pathlib import Path

APP = Path(__file__).resolve().parent.parent / "app" / "desk"


def geaendert(online: dict) -> list[dict]:
    alt = {f["path"]: f.get("sha256") for f in online.get("files", [])}
    out = []
    for p in sorted(APP.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(APP).as_posix()
        if alt.get(rel) != hashlib.sha256(p.read_bytes()).hexdigest():
            out.append({"as": rel, "path": str(p)})
    return out


if __name__ == "__main__":
    print(json.dumps(geaendert(json.loads(Path(sys.argv[1]).read_text())), indent=0))
