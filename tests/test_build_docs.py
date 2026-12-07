"""docs/BUILD.md must list every poe task, and only real ones."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_TASKS = set(
    tomllib.loads((_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["poe"]["tasks"]
)
_BUILD_MD = (_ROOT / "docs/BUILD.md").read_text(encoding="utf-8")
_DOCUMENTED = set(re.findall(r"uv run poe ([a-z][\w-]*)", _BUILD_MD))



def test_every_task_is_documented() -> None:
    assert not _TASKS - _DOCUMENTED, f"missing from docs/BUILD.md: {sorted(_TASKS - _DOCUMENTED)}"


def test_every_documented_task_exists() -> None:
    assert not _DOCUMENTED - _TASKS, f"not a poe task: {sorted(_DOCUMENTED - _TASKS)}"
