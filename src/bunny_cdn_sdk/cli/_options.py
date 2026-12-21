"""Shared CLI option helpers: dates and ranges, ``--set`` help, and help examples."""

from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from typing import Annotated

from cyclopts import Parameter

WHEN_FORMATS = "YYYY-MM-DD, an ISO timestamp, or relative: now, today, yesterday, 30m, 24h, 7d, 2w"
SET_HELP = (
    "API field as KEY=VALUE (repeatable). Values are read as JSON, so false, 3600 and "
    "'[\"US\"]' keep their types; quote to force a string: Name='\"123\"'"
)

FOOTER = (
    "Scripts and AI agents: `bunnycdn schema` prints every command as JSON; "
    "--output-format json|jsonl|json-file gives JSON output. "
    "BUNNY_PLAIN_HELP=1 gives plain-text help."
)

# Shared parameter types: use as `yes: Yes = False`, `set_: Set = ()`.
Yes = Annotated[bool, Parameter(name=("--yes", "-y"), negative="", help="Skip confirmation prompt")]
Set = Annotated[tuple[str, ...], Parameter(name="--set", help=SET_HELP, show_default=False)]


# `--from`/`--to`: the default (shown in help) comes from the parameter's own default.
From = Annotated[str, Parameter(name="--from", help=f"Start: {WHEN_FORMATS}")]
To = Annotated[str, Parameter(name="--to", help=f"End: {WHEN_FORMATS}")]


class UsageError(Exception):
    """A bad option value found while running a command; the launcher prints it, exit 2."""

    def __init__(self, message: str, hint: str) -> None:
        super().__init__(message)
        self.hint = hint


_RELATIVE = re.compile(r"^(\d+)([mhdw])$")
_UNITS = {"m": "minutes", "h": "hours", "d": "days", "w": "weeks"}


def utcnow() -> datetime:
    """The current time; the one clock CLI date handling reads (tests patch it)."""
    return datetime.now(tz=UTC)


def when(value: str, *, hint: str, now: datetime | None = None) -> datetime:
    """Parse a CLI date/time into an aware UTC datetime (see ``WHEN_FORMATS``)."""
    now = now or utcnow()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    text = value.strip().lower()
    fixed = {"now": now, "today": today, "yesterday": today - timedelta(days=1)}
    if text in fixed:
        return fixed[text]
    if m := _RELATIVE.match(text):
        return now - timedelta(**{_UNITS[m[2]]: int(m[1])})
    try:
        parsed = datetime.fromisoformat(value.strip())
    except ValueError:
        msg = f"can't read {value!r} as a date; use {WHEN_FORMATS}"
        raise UsageError(msg, hint) from None
    return parsed.replace(tzinfo=UTC) if parsed.tzinfo is None else parsed.astimezone(UTC)


def date_range(from_: str, to: str, *, now: datetime | None = None) -> tuple[datetime, datetime]:
    """Parse ``--from``/``--to`` and check the order."""
    start, end = when(from_, hint="--from", now=now), when(to, hint="--to", now=now)
    if start > end:
        msg = f"--from ({from_}) is after --to ({to})"
        raise UsageError(msg, "--from")
    return start, end


def examples(*lines: str) -> str:
    """A help epilogue: example invocations (one per line), then the shared footer."""
    return "Examples:\n\n" + "\n".join(f"  {line}" for line in lines) + f"\n\n{FOOTER}"
