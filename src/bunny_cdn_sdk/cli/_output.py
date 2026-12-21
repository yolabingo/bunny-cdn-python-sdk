"""Output helpers: sdk_errors() context manager, output_result(), _cell()."""

from __future__ import annotations

import json
import sys
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Any, NoReturn, Protocol

from cyclopts import CycloptsError, Parameter
from cyclopts.panel import CycloptsPanel
from rich.console import Console
from rich.segment import Segments
from rich.table import Column, Table

if TYPE_CHECKING:
    from collections.abc import Generator, Iterable

from bunny_cdn_sdk._exceptions import (
    BunnyAPIError,
    BunnyAuthenticationError,
    BunnyConnectionError,
    BunnyNotFoundError,
    BunnyRateLimitError,
    BunnySDKError,
    BunnyServerError,
    BunnyTimeoutError,
)

console = Console()
err_console = Console(stderr=True)


class OutputFormat(StrEnum):
    """``--output-format`` choices."""

    human = "human"
    json = "json"
    jsonl = "jsonl"
    json_file = "json-file"


# Set by the meta-app launcher on every run (one CLI run per process); ``fail`` and
# ``_write_json_file`` read it so they work without being handed the State.
_format = OutputFormat.human
_output_file = ""
_command_path: tuple[str, ...] = ()


@dataclass
class State:
    """Global options and the running command's name, built by the meta-app launcher."""

    api_key: str = ""
    partner_api_key: str = ""
    storage_key: str = ""
    zone_name: str = ""
    region: str = "falkenstein"
    output_format: OutputFormat = OutputFormat.human
    output_file: str = ""
    command: tuple[str, ...] = ()

    @property
    def json_output(self) -> bool:
        """True for every format but ``human``: commands emit JSON instead of tables."""
        return self.output_format != OutputFormat.human


# Annotate a command parameter with this and the launcher injects the run's State.
Injected = Annotated[State, Parameter(parse=False)]


def set_state(state: State) -> None:
    """Record this run's output format and command path (called by the launcher)."""
    global _format, _output_file, _command_path
    _format, _output_file, _command_path = state.output_format, state.output_file, state.command


def echo(text: object = "", *, err: bool = False) -> None:
    """Print a line to stdout, or to stderr with ``err``."""
    print(text, file=sys.stderr if err else sys.stdout)


def confirm(message: str) -> None:
    """Ask ``message [y/N]`` on stdin; anything but y/yes aborts with exit 1."""
    try:
        answer = input(f"{message} [y/N]: ")
    except (EOFError, KeyboardInterrupt):  # no stdin or Ctrl-C: same as "no"
        answer = ""
    if answer.strip().lower() not in {"y", "yes"}:
        echo("Aborted!", err=True)
        sys.exit(1)


def _file_prefix() -> str:
    """``bunnycdn-partner-customer-list``: the running command's names, no argument values."""
    return "-".join(["bunnycdn", *_command_path])


TEMPFILE = "TEMPFILE"


def _write_json_file(data: Any, *, sort_keys: bool) -> None:
    """Write ``data`` to ``--output-file`` (created or overwritten) and print its path.

    An empty ``--output-file`` or ``TEMPFILE`` writes a new uniquely named temp file instead.
    """
    target = None if _output_file in ("", TEMPFILE) else Path(_output_file)
    tmp = ""
    try:
        # A named target is written beside itself, then swapped in, so a failed write
        # never truncates the file it would replace.
        with tempfile.NamedTemporaryFile(
            "w",
            prefix=f"{_file_prefix()}-",
            suffix=".json",
            dir=target.parent if target else None,
            delete=False,
            encoding="utf-8",
        ) as f:
            tmp = f.name
            json.dump(data, f, indent=2, default=str, sort_keys=sort_keys)
        if target:
            Path(tmp).replace(target)
    except OSError as exc:
        if tmp:
            Path(tmp).unlink(missing_ok=True)
        fail("output_error", f"Cannot write {target or 'temp file'}: {exc.strerror or exc}")
    echo(target or tmp)


def report_error(
    code: str, message: str, *, status: int | None = None, retryable: bool = False
) -> None:
    """Write an error to stderr: plain text in ``human`` format, else one JSON line.

    The JSON is ``{"error": {"code", "message", "status", "retryable"}}`` so scripts and
    agents can branch on ``code`` and retry only when ``retryable`` is true.
    """
    if _format != OutputFormat.human:
        payload = {"code": code, "message": message, "status": status, "retryable": retryable}
        echo(json.dumps({"error": payload}), err=True)
    else:
        echo(message, err=True)  # plain: messages hold user input and API text, never markup


def fail(
    code: str, message: str, *, status: int | None = None, retryable: bool = False
) -> NoReturn:
    """Report an error (see ``report_error``) and exit 1."""
    report_error(code, message, status=status, retryable=retryable)
    sys.exit(1)


def format_input_error(e: CycloptsError) -> Any:
    """Cyclopts ``error_formatter``: bad input is a ``usage_error`` JSON line in json formats.

    shortcut: errors in the global options themselves are parsed before the output format
    is known, so they stay a text panel; handle them here if agents hit them in practice.
    """
    if _format == OutputFormat.human:
        return CycloptsPanel(e)
    report_error("usage_error", str(e).strip())
    return Segments([])  # cyclopts prints the return value; JSON is already written


def require_api_key(state: Any, *, partner: bool = False) -> str:
    """Return the API key to use; exit 1 with a message if none was supplied.

    With ``partner``, the partner key wins and the account key is the fallback.
    """
    key = (state.partner_api_key or state.api_key) if partner else state.api_key
    if not key:
        fail(
            "missing_api_key",
            "Missing partner API key. Use --partner-api-key or set BUNNY_PARTNER_API_KEY "
            "(or --api-key / BUNNY_API_KEY)."
            if partner
            else "Missing API key. Use --api-key or set BUNNY_API_KEY.",
        )
    return key


class _KeyedClient(Protocol):
    def __init__(self, api_key: str) -> None: ...


def api_client[C: _KeyedClient](state: State, cls: type[C], *, partner: bool = False) -> C:
    """Return ``cls(api_key=...)`` for a command; exit 1 if no API key."""
    return cls(api_key=require_api_key(state, partner=partner))


def require_storage_auth(state: Any) -> None:
    """Exit 1 with a message if storage zone name or key is missing."""
    if not state.zone_name or not state.storage_key:
        fail(
            "missing_storage_auth",
            "Missing storage auth. Use --zone-name/--storage-key "
            "or set BUNNY_STORAGE_ZONE/BUNNY_STORAGE_KEY.",
        )


def _classify(exc: Exception) -> tuple[str, str, bool]:  # noqa: PLR0911
    """Return ``(code, message, retryable)`` for an error raised inside a command."""
    status = getattr(exc, "status_code", None)
    message = getattr(exc, "message", None) or str(exc)
    if isinstance(exc, BunnyAuthenticationError):
        return "authentication_failed", "Authentication failed. Check your API key.", False
    if isinstance(exc, BunnyNotFoundError):
        return "not_found", f"Not found: {message}", False
    if isinstance(exc, BunnyRateLimitError):
        return "rate_limited", "Rate limited. Try again later.", True
    if isinstance(exc, BunnyServerError):
        return "server_error", f"Server error: {message}", True
    if isinstance(exc, BunnyAPIError):
        return "api_error", f"API error {status}: {message}", False
    if isinstance(exc, BunnyTimeoutError):
        return "timeout", f"Timeout: {exc}", True
    if isinstance(exc, BunnyConnectionError):
        return "connection_error", f"Connection error: {exc}", True
    if isinstance(exc, BunnySDKError):
        return "sdk_error", f"SDK error: {exc}", False
    return "invalid_argument", f"Invalid argument: {exc}", False


@contextmanager
def sdk_errors() -> Generator[None, None, None]:
    """Wrap a command body — maps SDK errors (and ValueError) to ``fail()``."""
    try:
        yield
    except (BunnySDKError, ValueError) as exc:
        code, message, retryable = _classify(exc)
        fail(code, message, status=getattr(exc, "status_code", None), retryable=retryable)


def _emit_json(data: Any, *, sort_keys: bool) -> None:
    """Print ``data`` in the run's JSON format (``json``, ``jsonl`` or ``json-file``)."""
    if _format == OutputFormat.json_file:
        _write_json_file(data, sort_keys=sort_keys)
    elif _format == OutputFormat.jsonl:  # one compact object per line; a dict is one line
        for item in data if isinstance(data, list) else [data]:
            echo(json.dumps(item, default=str, sort_keys=sort_keys))
    else:
        echo(json.dumps(data, indent=2, default=str, sort_keys=sort_keys))


def output_result(
    data: Any,
    *,
    columns: list[str] | None = None,
    json_mode: bool = False,
    highlight_col: str | None = None,
    footer_row: dict[str, Any] | None = None,
    sort_keys: bool = True,
    _console: Console | None = None,
) -> None:
    """Emit command output — JSON if json_mode, Rich table otherwise.

    JSON keys are sorted (at every depth) so saved resource state diffs cleanly in git;
    commands that print activity rather than state (logs, stats, billing) pass ``sort_keys=False``.
    """
    con = _console or console

    if json_mode:
        _emit_json(data, sort_keys=sort_keys)
        return

    # Passthrough for plain strings and other non-dict/list scalars
    if not isinstance(data, dict | list):
        echo(data)
        return

    # Normalize single dict to list so all rendering uses the same code path
    rows: list[dict[str, Any]] = [data] if isinstance(data, dict) else data  # type: ignore[assignment]

    # Guard: list of scalars — render each element as a plain line
    if rows and not isinstance(rows[0], dict):
        for item in rows:
            echo(item)
        return

    if not rows:
        # Empty list — print empty table with headers if columns provided, else nothing
        if columns:
            table = Table(*columns)
            con.print(table)
        return

    # Derive column order: explicit list takes priority; fallback to first row's keys
    col_names: list[str] = columns if columns is not None else list(rows[0].keys())

    col_specs: list[Column | str] = [
        Column(header=f"{name} \u2193", header_style="yellow bold", no_wrap=True)
        if name == highlight_col
        else name
        for name in col_names
    ]
    table = Table(*col_specs)
    for row in rows:
        table.add_row(*[_cell(row.get(col)) for col in col_names])

    if footer_row is not None:
        table.add_section()
        table.add_row(*[_cell(footer_row.get(col)) for col in col_names])

    con.print(table)


def _cell(value: object) -> str:
    """Format a dict/list/scalar value as a single table cell string."""
    if value is None:
        return ""
    if isinstance(value, dict):
        return ", ".join(f"{k}={v}" for k, v in value.items())
    if isinstance(value, list):
        return f"[{len(value)} items]"
    return str(value)


def parse_set_pairs(pairs: Iterable[str]) -> dict[str, Any]:
    """Parse repeated ``--set KEY=VALUE`` options into an update dict.

    Values are read as JSON when possible (``false`` -> False, ``600`` -> 600), so
    booleans and numbers reach the API with the right type; anything else stays a
    string. Quote a value to force a string: ``--set Name='"123"'``.
    """
    updates: dict[str, Any] = {}
    for pair in pairs:
        if "=" not in pair:
            msg = f"Invalid --set value: '{pair}' (expected KEY=VALUE)"
            raise ValueError(msg)
        key, value = pair.split("=", 1)
        try:
            updates[key] = json.loads(value)
        except ValueError:
            updates[key] = value
    return updates
