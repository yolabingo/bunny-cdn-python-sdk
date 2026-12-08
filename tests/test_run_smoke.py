"""Tests for tools/run_smoke.py (loaded by path; tools/ is not a package)."""

import importlib.util
import io
from pathlib import Path

_path = Path(__file__).resolve().parent.parent / "tools" / "run_smoke.py"
_spec = importlib.util.spec_from_file_location("run_smoke", _path)
rs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rs)


def _calls(monkeypatch):
    calls = []
    monkeypatch.setattr(rs.subprocess, "call", lambda cmd, env: calls.append((cmd, env)) or 0)
    return calls


def test_missing_key_explains_and_skips_pytest(monkeypatch, capsys):
    monkeypatch.setenv(rs.ENV, " ")
    calls = _calls(monkeypatch)
    assert rs.main(["-k", "x"]) == 1
    assert not calls
    assert "--stdin" in capsys.readouterr().err


def test_stdin_key_reaches_pytest_and_other_args_pass_through(monkeypatch):
    monkeypatch.delenv(rs.ENV, raising=False)
    monkeypatch.setattr(rs.sys, "stdin", io.StringIO("secret-key\n"))
    calls = _calls(monkeypatch)
    assert rs.main(["--stdin", "-k", "purge"]) == 0
    ((cmd, env),) = calls
    assert env[rs.ENV] == "secret-key"
    assert cmd[-2:] == ["-k", "purge"]
    assert "--stdin" not in cmd
