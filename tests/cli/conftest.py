"""Shared fixtures for CLI tests."""

from __future__ import annotations

import os

# Force-disable Rich color output before any Rich imports.
# Rich caches terminal detection at import time; setting these here
# ensures plain text output in CliRunner regardless of CI environment
# (GitHub Actions sets FORCE_COLOR=1 which would otherwise override NO_COLOR).
os.environ["NO_COLOR"] = "1"
os.environ["FORCE_COLOR"] = "0"

import pytest

from tests.cli_runner import CliRunner


@pytest.fixture
def runner() -> CliRunner:
    """Return a CliRunner with auth env vars cleared for test isolation."""
    return CliRunner(
        env={
            "BUNNY_API_KEY": "",
            "BUNNY_STORAGE_KEY": "",
            "BUNNY_STORAGE_ZONE": "",
            "BUNNY_STORAGE_REGION": "",
        }
    )


@pytest.fixture(autouse=True)
def _plain_errors():
    """Reset the output format, which the meta-app launcher sets per run."""
    from bunny_cdn_sdk.cli._output import State, set_state

    set_state(State())
    yield
    set_state(State())


FROZEN_NOW = "2026-01-02T12:00:00+00:00"


@pytest.fixture
def frozen_now(monkeypatch: pytest.MonkeyPatch):
    """Pin the CLI clock (``_options.utcnow``) to ``FROZEN_NOW``."""
    from datetime import datetime

    from bunny_cdn_sdk.cli import _options

    now = datetime.fromisoformat(FROZEN_NOW)
    monkeypatch.setattr(_options, "utcnow", lambda: now)
    return now
