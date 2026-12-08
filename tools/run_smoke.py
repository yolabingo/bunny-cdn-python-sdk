"""Run the live smoke tests (`poe test-smoke`).

The API key comes from BUNNYCDN_API_PYTEST, or from stdin with ``--stdin`` (a hidden
prompt on a terminal, else the first line, e.g. ``op read ... | uv run poe test-smoke --stdin``).
Every other argument goes to pytest.
"""

from __future__ import annotations

import getpass
import os
import subprocess  # noqa: S404 - runs pytest, a fixed command
import sys

ENV = "BUNNYCDN_API_PYTEST"
MISSING = f"""\
✗ {ENV} is not set or is empty: set it to a Bunny API key for a test account.
  The run creates and deletes a pytest-smoke-* pull zone, so do not use a production account.
    {ENV}=... uv run poe test-smoke
    op run -- uv run poe test-smoke   # or: ksm exec -- uv run poe test-smoke
    uv run poe test-smoke --stdin     # paste the key at a hidden prompt, or pipe it in"""


def read_key() -> str:
    """The key from stdin: a hidden prompt on a terminal, else the first line."""
    if sys.stdin.isatty():
        return getpass.getpass("Bunny API key (test account): ")
    return sys.stdin.readline()


def main(argv: list[str]) -> int:
    args = [a for a in argv if a != "--stdin"]
    env = dict(os.environ)
    if len(args) != len(argv):
        try:
            env[ENV] = read_key().strip()
        except (KeyboardInterrupt, EOFError):
            return 130
    if not env.get(ENV, "").strip():
        print(MISSING, file=sys.stderr)
        return 1
    pytest = [sys.executable, "-m", "pytest", "tests/smoke", "-m", "smoke", "--no-cov", "-v"]
    return subprocess.call([*pytest, *args], env=env)  # noqa: S603 - argv list, no shell


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
