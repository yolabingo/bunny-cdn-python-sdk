"""Agent-facing docs: llms.txt links resolve, and skills follow the Agent Skills spec."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/yolabingo/bunny-cdn-python-sdk/main/"
SKILLS = sorted({*ROOT.glob(".github/skills/*/SKILL.md"), *ROOT.glob(".claude/skills/*/SKILL.md")})


def test_llms_txt_links_point_to_existing_files() -> None:
    text = (ROOT / "llms.txt").read_text(encoding="utf-8")
    paths = re.findall(re.escape(RAW) + r"([^)\s]+)", text)
    assert paths, "llms.txt links no repo files"
    missing = [p for p in paths if not (ROOT / p).is_file()]
    assert not missing, f"llms.txt links missing files: {missing}"


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: str(p.relative_to(ROOT)))
def test_skill_follows_agent_skills_spec(path: Path) -> None:
    """https://agentskills.io/specification: frontmatter limits and a short body."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.DOTALL)
    assert m, "SKILL.md must start with YAML frontmatter"
    fields = dict(line.split(": ", 1) for line in m[1].splitlines() if ": " in line)
    name = fields.get("name", "")
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name), f"bad name {name!r}"
    assert len(name) <= 64
    assert name == path.parent.name, "name must match the skill's directory"
    assert 1 <= len(fields.get("description", "")) <= 1024
    assert len(fields.get("compatibility", "")) <= 500
    assert len(m[2].splitlines()) < 500, "keep SKILL.md under 500 lines"
