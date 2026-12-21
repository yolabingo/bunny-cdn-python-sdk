"""Tests for the dependency-updates skill's spec_diff.py (loaded by path; it is not a package)."""

import gzip
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

_path = (
    Path(__file__).resolve().parent.parent
    / ".claude/skills/dependency-updates/scripts/spec_diff.py"
)
_spec = importlib.util.spec_from_file_location("spec_diff", _path)
sd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sd)

OLD = {
    "paths": {"/zone": {"get": {"summary": "List", "security": []}}, "/old": {"delete": {}}},
    "components": {
        "schemas": {"Zone": {"properties": {"Id": {"type": "integer"}, "Gone": {}}}, "Dropped": {}}
    },
}
NEW = {
    "paths": {
        "/zone": {"get": {"summary": "List", "security": [{"bearer": []}]}},
        "/new": {"post": {"summary": "Add"}},
    },
    "components": {
        "schemas": {"Zone": {"properties": {"Id": {"type": "string"}, "Ftp": {}}}, "Added": {}}
    },
}


def test_diff_reports_operations_fields_and_schemas() -> None:
    assert sd.diff(OLD, NEW) == [
        "+ POST /new  Add",
        "- DELETE /old",
        "~ security changed on 1 operation(s): GET /zone",
        "+ schema Added",
        "- schema Dropped",
        "~ schema Zone: +['Ftp'] -['Gone'] ~['Id']",
    ]


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    def git(*args: str) -> None:
        subprocess.run(  # noqa: S603 - fixed git arguments in a temp repo
            [  # noqa: S607
                "git",
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@t",
                "-c",
                "commit.gpgsign=false",
                *args,
            ],
            cwd=tmp_path,
            check=True,
            capture_output=True,
        )

    apis = tmp_path / "docs/apis"
    apis.mkdir(parents=True)
    for name in ("core", "gone"):
        with gzip.open(apis / f"{name}.json.gz", "wt") as f:
            json.dump(OLD, f)
    git("init", "-q")
    git("add", ".")
    git("commit", "-qm", "specs")
    (apis / "gone.json.gz").unlink()
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.mark.usefixtures("repo")
def test_main_reports_a_removed_spec(capsys: pytest.CaptureFixture[str]) -> None:
    assert sd.main([]) == 0
    out = capsys.readouterr().out
    assert "== gone (removed spec)" in out
    assert "- DELETE /old" in out
    assert "== core" not in out


@pytest.mark.usefixtures("repo")
def test_main_rejects_an_unknown_ref_or_spec(capsys: pytest.CaptureFixture[str]) -> None:
    assert sd.main(["no-such-ref"]) == 2
    assert "no spec named 'no-such-ref'" in capsys.readouterr().err
