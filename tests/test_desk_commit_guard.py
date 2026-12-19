import io
import json
import subprocess

from tools import desk_commit_guard as g


def test_erkennt_commit():
    assert g.ist_commit("git commit -m 'x'")
    assert g.ist_commit("git add a && git commit -m x")
    assert g.ist_commit("cd repo; git -C /x commit -q")
    assert not g.ist_commit("git status")
    assert not g.ist_commit("echo commit")
    assert not g.ist_commit("git log --grep commit")


def _lauf(monkeypatch, befehl, rc):
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps({"tool_input": {"command": befehl}})))
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, rc, "COMPLIANCE: Fehler", ""))
    return g.main()


def test_blockiert_bei_fehler(monkeypatch):
    assert _lauf(monkeypatch, "git commit -m x", 1) == 2


def test_laesst_durch(monkeypatch):
    assert _lauf(monkeypatch, "git commit -m x", 0) == 0
    assert _lauf(monkeypatch, "ls -la", 1) == 0
