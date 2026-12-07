"""Tests for storage-zone CLI commands."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest

from bunny_cdn_sdk._exceptions import BunnyAPIError, BunnyAuthenticationError, BunnyNotFoundError
from bunny_cdn_sdk.cli import app

STORAGE_ZONE = {"Id": 2, "Name": "my-storage", "Region": "DE"}


def _mock_exc(cls: type, status_code: int = 400, message: str = "err") -> object:
    return cls(status_code=status_code, message=message, response=MagicMock())


# ---------------------------------------------------------------------------
# list / get / create
# ---------------------------------------------------------------------------

CREATED = {**STORAGE_ZONE, "Name": "new-storage"}
CASES = [
    (
        "list",
        "iter_storage_zones",
        STORAGE_ZONE,
        True,
        "my-storage",
        BunnyAuthenticationError,
        401,
        None,
    ),
    ("get 2", "get_storage_zone", STORAGE_ZONE, False, "my-storage", BunnyNotFoundError, 404, None),
    (
        "create --name new-storage",
        "create_storage_zone",
        CREATED,
        False,
        "new-storage",
        BunnyAPIError,
        422,
        {"Name": "new-storage"},
    ),
]
IDS = [c[0] for c in CASES]


def _invoke(runner, args: str, *, json_mode: bool = False, key: bool = True):
    argv = (["--api-key", "k"] if key else []) + (["--output-format", "json"] if json_mode else [])
    return runner.invoke(app, [*argv, "storage-zone", *args.split()])


def _ret(ret, is_iter):
    return iter([ret]) if is_iter else ret


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_crud_success(runner, case) -> None:
    args, method, ret, is_iter, needle, _exc, _status, call_kw = case
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        getattr(MockClient.return_value, method).return_value = _ret(ret, is_iter)
        result = _invoke(runner, args)
    assert result.exit_code == 0
    assert needle in result.output
    if call_kw:
        getattr(MockClient.return_value, method).assert_called_once_with(**call_kw)


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_crud_error(runner, case) -> None:
    args, method, _ret, _is_iter, _needle, exc, status, _call_kw = case
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        getattr(MockClient.return_value, method).side_effect = _mock_exc(exc, status)
        result = _invoke(runner, args)
    assert result.exit_code == 1


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_crud_missing_auth(runner, case) -> None:
    args = case[0]
    assert _invoke(runner, args, key=False).exit_code == 1


@pytest.mark.parametrize("case", CASES, ids=IDS)
def test_crud_json(runner, case) -> None:
    args, method, ret, is_iter, _needle, _exc, _status, call_kw = case
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        getattr(MockClient.return_value, method).return_value = _ret(ret, is_iter)
        result = _invoke(runner, args, json_mode=True)
    assert result.exit_code == 0
    assert json.loads(result.output) == ([ret] if is_iter else ret)
    if call_kw:
        getattr(MockClient.return_value, method).assert_called_once_with(**call_kw)


# ---------------------------------------------------------------------------
# delete
# ---------------------------------------------------------------------------


def test_storage_zone_delete_with_yes(runner) -> None:
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_storage_zone.return_value = STORAGE_ZONE
        MockClient.return_value.delete_storage_zone.return_value = {}
        result = runner.invoke(app, ["--api-key", "k", "storage-zone", "delete", "2", "--yes"])
    assert result.exit_code == 0
    assert "Deleted storage zone 2" in result.output
    MockClient.return_value.delete_storage_zone.assert_called_once_with(2)


def test_storage_zone_delete_prompt_confirmed(runner) -> None:
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_storage_zone.return_value = STORAGE_ZONE
        MockClient.return_value.delete_storage_zone.return_value = {}
        result = runner.invoke(app, ["--api-key", "k", "storage-zone", "delete", "2"], input="y\n")
    assert result.exit_code == 0
    MockClient.return_value.delete_storage_zone.assert_called_once_with(2)


def test_storage_zone_delete_prompt_aborted(runner) -> None:
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_storage_zone.return_value = STORAGE_ZONE
        result = runner.invoke(app, ["--api-key", "k", "storage-zone", "delete", "2"], input="n\n")
    assert result.exit_code != 0


def test_storage_zone_delete_not_found(runner) -> None:
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_storage_zone.side_effect = _mock_exc(BunnyNotFoundError, 404)
        result = runner.invoke(app, ["--api-key", "k", "storage-zone", "delete", "999", "--yes"])
    assert result.exit_code == 1


# ---------------------------------------------------------------------------
# update
# ---------------------------------------------------------------------------


def test_storage_zone_update_success_shows_diff(runner) -> None:
    before = {**STORAGE_ZONE, "Region": "DE"}
    after = {**STORAGE_ZONE, "Region": "UK"}
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_storage_zone.return_value = before
        MockClient.return_value.update_storage_zone.return_value = after
        result = runner.invoke(
            app, ["--api-key", "k", "storage-zone", "update", "2", "--set", "Region=UK"]
        )
    assert result.exit_code == 0
    assert "Region" in result.output
    MockClient.return_value.update_storage_zone.assert_called_once_with(2, Region="UK")


def test_storage_zone_update_json(runner) -> None:
    after = {**STORAGE_ZONE, "Region": "UK"}
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_storage_zone.return_value = STORAGE_ZONE
        MockClient.return_value.update_storage_zone.return_value = after
        result = runner.invoke(
            app,
            [
                "--api-key",
                "k",
                "--output-format",
                "json",
                "storage-zone",
                "update",
                "2",
                "--set",
                "Region=UK",
            ],
        )
    assert result.exit_code == 0
    parsed = json.loads(result.output)
    assert parsed["Region"] == "UK"
    MockClient.return_value.update_storage_zone.assert_called_once_with(2, Region="UK")


def test_storage_zone_update_malformed_set(runner) -> None:
    result = runner.invoke(
        app, ["--api-key", "k", "storage-zone", "update", "2", "--set", "NOEQUALS"]
    )
    assert result.exit_code == 1


def test_storage_zone_update_error_on_get(runner) -> None:
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_storage_zone.side_effect = _mock_exc(BunnyNotFoundError, 404)
        result = runner.invoke(
            app, ["--api-key", "k", "storage-zone", "update", "2", "--set", "Name=x"]
        )
    assert result.exit_code == 1


def test_storage_zone_update_no_fields_changed(runner) -> None:
    # Same before and after — should show "No fields changed"
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_storage_zone.return_value = STORAGE_ZONE
        MockClient.return_value.update_storage_zone.return_value = STORAGE_ZONE
        result = runner.invoke(
            app, ["--api-key", "k", "storage-zone", "update", "2", "--set", "Region=DE"]
        )
    assert result.exit_code == 0
    assert "No fields changed" in result.output
    MockClient.return_value.update_storage_zone.assert_called_once_with(2, Region="DE")
