"""--output-format human|json|jsonl|json-file and --output-file."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from bunny_cdn_sdk.cli import app

_OVERVIEW = {"CustomerUserId": "u1", "Email": "a@b.c"}


def _get(runner, *fmt: str, env: dict | None = None):
    with patch("bunny_cdn_sdk.partner.PartnerClient", autospec=True) as M:
        M.return_value.get_customer_overview.return_value = _OVERVIEW
        return runner.invoke(
            app, [*fmt, "--api-key", "k", "partner", "customer", "get", "secret-id"], env=env
        )


def test_json_file_writes_temp_file_and_prints_path(runner) -> None:
    result = _get(runner, "--output-format", "json-file")
    assert result.exit_code == 0, result.output
    path = Path(result.stdout.strip())
    try:
        assert path.name.startswith("bunnycdn-partner-customer-get-")
        assert path.suffix == ".json"
        assert "secret-id" not in path.name  # argument values stay out of the name
        assert json.loads(path.read_text(encoding="utf-8")) == _OVERVIEW
    finally:
        path.unlink()


def test_json_file_names_are_unique(runner) -> None:
    paths = [Path(_get(runner, "--output-format", "json-file").stdout.strip()) for _ in range(2)]
    try:
        assert paths[0] != paths[1]
    finally:
        for p in paths:
            p.unlink()


@pytest.mark.parametrize("fmt", ["json", "JSON"])
def test_json_to_stdout_case_insensitive(runner, fmt) -> None:
    result = _get(runner, "--output-format", fmt)
    assert json.loads(result.stdout) == _OVERVIEW


def test_output_format_from_env(runner) -> None:
    result = _get(runner, env={"BUNNY_OUTPUT_FORMAT": "json"})
    assert json.loads(result.stdout) == _OVERVIEW


def test_invalid_output_format_is_usage_error(runner) -> None:
    result = runner.invoke(app, ["--output-format", "xml", "schema"])
    assert result.exit_code == 2


@pytest.mark.parametrize("name", ["TEMPFILE", ""])
def test_json_file_tempfile_name_writes_temp_file(runner, name) -> None:
    result = _get(runner, "--output-format", "json-file", "--output-file", name)
    assert result.exit_code == 0, result.output
    path = Path(result.stdout.strip())
    try:
        assert path.name.startswith("bunnycdn-partner-customer-get-")
    finally:
        path.unlink()


def test_json_file_writes_given_path_and_overwrites(runner, tmp_path) -> None:
    path = tmp_path / "out.json"
    path.write_text("old", encoding="utf-8")
    result = _get(runner, "--output-format", "json-file", "--output-file", str(path))
    assert result.exit_code == 0, result.output
    assert result.stdout.strip() == str(path)
    assert json.loads(path.read_text(encoding="utf-8")) == _OVERVIEW


def test_json_file_unwritable_path_is_json_error(runner, tmp_path) -> None:
    path = tmp_path / "missing-dir" / "out.json"
    result = _get(runner, "--output-format", "json-file", "--output-file", str(path))
    assert result.exit_code == 1
    assert json.loads(result.stderr)["error"]["code"] == "output_error"


def test_json_file_failed_write_keeps_old_file(runner, tmp_path) -> None:
    path = tmp_path / "out.json"
    path.write_text("old", encoding="utf-8")
    with patch("bunny_cdn_sdk.cli._output.json.dump", side_effect=OSError(28, "No space left")):
        result = _get(runner, "--output-format", "json-file", "--output-file", str(path))
    assert result.exit_code == 1
    assert json.loads(result.stderr)["error"]["code"] == "output_error"
    assert path.read_text(encoding="utf-8") == "old"
    assert list(tmp_path.iterdir()) == [path]  # the partial temp file is removed


@pytest.mark.parametrize(
    ("args", "needle"),
    [
        (["--output-format", "json-file", "--output-file", "out.txt"], "must end in .json"),
        (["--output-format", "json", "--output-file", "out.json"], "needs --output-format"),
        (["--output-format", "jsonl", "--output-file", ""], "needs --output-format"),
    ],
)
def test_bad_output_file_is_usage_error(runner, args, needle) -> None:
    result = _get(runner, *args)
    assert result.exit_code == 2
    assert needle in result.stderr


def test_jsonl_prints_one_object_per_line(runner) -> None:
    rows = [{"b": 1, "a": {"y": 2, "x": 3}}, {"a": 4}]
    with patch("bunny_cdn_sdk.partner.PartnerClient", autospec=True) as M:
        M.return_value.list_customers.return_value = rows
        result = runner.invoke(
            app, ["--output-format", "jsonl", "--api-key", "k", "partner", "customer", "list"]
        )
    assert result.exit_code == 0, result.output
    assert [json.loads(line) for line in result.stdout.splitlines()] == rows


def test_jsonl_dict_is_one_line(runner) -> None:
    result = _get(runner, "--output-format", "jsonl")
    assert result.stdout.splitlines() == [json.dumps(_OVERVIEW, sort_keys=True)]
