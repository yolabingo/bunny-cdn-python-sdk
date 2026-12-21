"""Tests for CLI scaffold — app, help, auth wiring, sdk_errors(), output helpers."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from io import StringIO
from unittest.mock import MagicMock

import pytest
from rich.console import Console

from bunny_cdn_sdk._exceptions import (
    BunnyAPIError,
    BunnyAuthenticationError,
    BunnyConnectionError,
    BunnyNotFoundError,
    BunnyRateLimitError,
    BunnyServerError,
    BunnyTimeoutError,
)
from bunny_cdn_sdk.cli import app
from bunny_cdn_sdk.cli._output import _cell, output_result, sdk_errors

# ---------------------------------------------------------------------------
# App — help and no-args
# ---------------------------------------------------------------------------


def test_help_exits_zero(runner) -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0


def test_help_contains_bunny(runner) -> None:
    result = runner.invoke(app, ["--help"])
    assert "bunny" in result.output.lower()


def test_no_args_shows_help(runner) -> None:
    # a group with no sub-command shows its help
    result = runner.invoke(app, [])
    assert result.exit_code in {0, 2}
    assert "usage" in result.output.lower() or "bunny" in result.output.lower()


@pytest.mark.parametrize("group", ["partner", "partner customer", "shield waf"])
def test_nested_group_no_args_shows_help(runner, group) -> None:
    result = runner.invoke(app, group.split())
    assert "usage" in result.output.lower()


def test_plain_output_for_machine_use() -> None:
    # README "Scripts and other machine use": NO_COLOR + BUNNY_PLAIN_HELP=1 give plain help.
    # Subprocess because the help formatter is chosen at import time.
    env = {**os.environ, "NO_COLOR": "1", "BUNNY_PLAIN_HELP": "1", "COLUMNS": "200"}
    code = "from bunny_cdn_sdk.cli import app; app()"
    out = subprocess.run(  # noqa: S603
        [sys.executable, "-c", code, "partner", "--help"],
        capture_output=True,
        text=True,
        env=env,
        check=True,
    ).stdout
    assert "Usage:" in out
    assert "\x1b[" not in out
    assert "╭" not in out
    assert "bunnycdn schema" in out  # footer still shown, without literal Rich markup
    assert "[dim]" not in out


# ---------------------------------------------------------------------------
# Auth options visible in --help
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# sdk_errors() — exception-to-exit-code mapping
# ---------------------------------------------------------------------------


def _mock_exc(
    cls: type[BunnyAPIError], status_code: int = 400, message: str = "test error"
) -> BunnyAPIError:
    """Helper: create an API exception with a mock response."""
    return cls(status_code=status_code, message=message, response=MagicMock())


def test_sdk_errors_catches_authentication_error() -> None:
    with pytest.raises(SystemExit) as exc_info:
        with sdk_errors():
            raise _mock_exc(BunnyAuthenticationError, 401, "Unauthorized")
    assert exc_info.value.code == 1


def test_sdk_errors_catches_not_found_error() -> None:
    with pytest.raises(SystemExit) as exc_info:
        with sdk_errors():
            raise _mock_exc(BunnyNotFoundError, 404, "Zone not found")
    assert exc_info.value.code == 1


def test_sdk_errors_catches_rate_limit_error() -> None:
    with pytest.raises(SystemExit) as exc_info:
        with sdk_errors():
            raise _mock_exc(BunnyRateLimitError, 429, "Too Many Requests")
    assert exc_info.value.code == 1


def test_sdk_errors_catches_server_error() -> None:
    with pytest.raises(SystemExit) as exc_info:
        with sdk_errors():
            raise _mock_exc(BunnyServerError, 500, "Internal Server Error")
    assert exc_info.value.code == 1


def test_sdk_errors_catches_api_error() -> None:
    with pytest.raises(SystemExit) as exc_info:
        with sdk_errors():
            raise _mock_exc(BunnyAPIError, 422, "Unprocessable Entity")
    assert exc_info.value.code == 1


def test_sdk_errors_catches_connection_error() -> None:
    with pytest.raises(SystemExit) as exc_info:
        with sdk_errors():
            raise BunnyConnectionError("connection refused")
    assert exc_info.value.code == 1


def test_sdk_errors_catches_timeout_error() -> None:
    with pytest.raises(SystemExit) as exc_info:
        with sdk_errors():
            raise BunnyTimeoutError("timed out")
    assert exc_info.value.code == 1


def test_sdk_errors_catches_value_error() -> None:
    with pytest.raises(SystemExit) as exc_info:
        with sdk_errors():
            raise ValueError("bad argument")
    assert exc_info.value.code == 1


def test_sdk_errors_passes_through_success() -> None:
    # No exception raised — context manager should not interfere
    with sdk_errors():
        result = 1 + 1
    assert result == 2


# ---------------------------------------------------------------------------
# Tests for output_result()
# ---------------------------------------------------------------------------


def test_output_result_json_mode_valid_json(capsys) -> None:
    output_result({"key": "val", "num": 42}, json_mode=True)
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert parsed["key"] == "val"
    assert parsed["num"] == 42


def test_output_result_json_mode_list(capsys) -> None:
    output_result([{"id": 1}, {"id": 2}], json_mode=True)
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert len(parsed) == 2


def test_output_result_json_sorts_keys_at_every_depth(capsys) -> None:
    output_result([{"b": 1, "a": {"z": 1, "y": 2}}], json_mode=True)
    assert capsys.readouterr().out == json.dumps([{"a": {"y": 2, "z": 1}, "b": 1}], indent=2) + "\n"


def test_output_result_json_sort_keys_false_keeps_api_order(capsys) -> None:
    output_result({"b": 1, "a": 2}, json_mode=True, sort_keys=False)
    assert list(json.loads(capsys.readouterr().out)) == ["b", "a"]


def test_output_result_plain_mode(capsys) -> None:
    output_result("hello world", json_mode=False)
    captured = capsys.readouterr()
    assert "hello world" in captured.out


# ---------------------------------------------------------------------------
# Tests for _cell()
# ---------------------------------------------------------------------------


def test_cell_none_returns_empty_string() -> None:
    assert not _cell(None)


def test_cell_dict_formats_key_value() -> None:
    assert _cell({"a": 1}) == "a=1"


def test_cell_list_shows_item_count() -> None:
    assert _cell([1, 2, 3]) == "[3 items]"


def test_cell_string_passthrough() -> None:
    assert _cell("hello") == "hello"


def test_cell_int_converts_to_string() -> None:
    assert _cell(42) == "42"


# ---------------------------------------------------------------------------
# output_result() — Rich table rendering (Phase 09)
# ---------------------------------------------------------------------------


def _make_console() -> tuple[Console, StringIO]:
    """Return a (Console, buf) pair for capturing Rich output in tests."""
    buf = StringIO()
    con = Console(file=buf, highlight=False)
    return con, buf


def test_output_result_table_list_shows_column_headers() -> None:
    con, buf = _make_console()
    output_result([{"Id": 1, "Name": "a"}], columns=["Id", "Name"], json_mode=False, _console=con)
    out = buf.getvalue()
    assert "Id" in out
    assert "Name" in out


def test_output_result_table_list_shows_row_values() -> None:
    con, buf = _make_console()
    output_result(
        [{"Id": 42, "Name": "test"}], columns=["Id", "Name"], json_mode=False, _console=con
    )
    out = buf.getvalue()
    assert "42" in out
    assert "test" in out


def test_output_result_table_single_dict_renders_single_row() -> None:
    con, buf = _make_console()
    output_result({"Id": 99, "Name": "solo"}, columns=["Id", "Name"], json_mode=False, _console=con)
    out = buf.getvalue()
    assert "99" in out
    assert "solo" in out


def test_output_result_table_columns_filters_fields() -> None:
    con, buf = _make_console()
    output_result(
        [{"Id": 1, "Name": "a", "Hidden": "secret"}],
        columns=["Id", "Name"],
        json_mode=False,
        _console=con,
    )
    out = buf.getvalue()
    assert "Hidden" not in out
    assert "secret" not in out


def test_output_result_table_auto_columns() -> None:
    con, buf = _make_console()
    output_result([{"Alpha": "v1", "Beta": "v2"}], columns=None, json_mode=False, _console=con)
    out = buf.getvalue()
    assert "Alpha" in out
    assert "Beta" in out


def test_output_result_json_mode_datetime_no_crash(capsys) -> None:
    from datetime import UTC, datetime

    output_result({"ts": datetime(2025, 1, 1, tzinfo=UTC)}, json_mode=True)
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert "2025" in parsed["ts"]


def test_parse_set_pairs_keeps_json_types() -> None:
    """--set values reach the API as bool/int when they look like JSON, else as strings."""
    import pytest

    from bunny_cdn_sdk.cli._output import parse_set_pairs

    assert parse_set_pairs(["Enabled=false", "Ttl=600", "OriginUrl=https://o.example.com/a=b"]) == {
        "Enabled": False,
        "Ttl": 600,
        "OriginUrl": "https://o.example.com/a=b",
    }
    assert parse_set_pairs(['Name="123"']) == {"Name": "123"}
    with pytest.raises(ValueError, match="expected KEY=VALUE"):
        parse_set_pairs(["oops"])


def test_top_level_commands_listed_by_panel(runner) -> None:
    out = runner.invoke(app, ["--help"], env={"COLUMNS": "200"}).output
    panels = ["CDN", "Storage", "DNS & Load Balancing", "Stream", "Security", "Account"]
    panels += ["Partner (uses --partner-api-key)", "CLI LLM Tools"]
    positions = [out.index(f" {p} ") for p in panels]  # panel titles; ANSI-styled borders
    assert positions == sorted(positions)
    assert out.index("pull-zone") < out.index("storage-zone") < out.index("schema")


def test_debug_flag_enables_sdk_debug_logging(runner, monkeypatch) -> None:
    import logging

    from bunny_cdn_sdk.cli import app

    sdk_logger = logging.getLogger("bunny_cdn_sdk")
    monkeypatch.setattr(sdk_logger, "level", logging.NOTSET)
    assert runner.invoke(app, ["schema"]).exit_code == 0
    assert sdk_logger.level == logging.NOTSET
    assert runner.invoke(app, ["--debug", "schema"]).exit_code == 0
    assert sdk_logger.level == logging.DEBUG


@pytest.mark.parametrize("var", ["BUNNY_OUTPUT_FORMAT", "BUNNY_DEBUG"])
def test_empty_env_var_is_unset(runner, var) -> None:
    result = runner.invoke(app, ["schema"], env={var: ""})
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["schema_version"]


@pytest.mark.parametrize(
    ("args", "needle"),
    [
        (["pull-zon"], 'Did you mean "pull-zone"'),  # cyclopts parse error
        (["pull-zone", "get", "abc"], "Invalid value for ID"),  # cyclopts conversion error
        (["logs", "1", "--from", "nonsense"], "Invalid value for --from"),  # our UsageError
    ],
)
@pytest.mark.parametrize("fmt", ["json", "jsonl", "json-file"])
def test_input_errors_are_json_in_json_formats(runner, args, needle, fmt) -> None:
    result = runner.invoke(app, ["--api-key", "k", "--output-format", fmt, *args])
    assert result.exit_code == 2
    assert not result.stdout
    (line,) = result.stderr.splitlines()  # exactly one JSON line, nothing else
    error = json.loads(line)["error"]
    assert error["code"] == "usage_error"
    assert needle in error["message"]


def test_input_errors_stay_text_in_human_format(runner) -> None:
    result = runner.invoke(app, ["--api-key", "k", "pull-zon"])
    assert result.exit_code == 2
    assert "Did you mean" in result.stderr
    assert not result.stderr.lstrip().startswith("{")


def test_docs_prints_markdown_reference(runner) -> None:
    result = runner.invoke(app, ["docs"])
    assert result.exit_code == 0, result.output
    assert result.stdout.startswith("# bunnycdn\n")
    assert "bunnycdn pull-zone list" in result.stdout
    assert "BUNNY_API_KEY" in result.stdout
