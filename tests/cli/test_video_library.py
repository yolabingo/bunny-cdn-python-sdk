"""Tests for video-library CLI commands."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest

from bunny_cdn_sdk._exceptions import BunnyAPIError, BunnyAuthenticationError, BunnyNotFoundError
from bunny_cdn_sdk.cli import app

VIDEO_LIB = {"Id": 5, "Name": "my-videos", "VideoCount": 42}


def _mock_exc(cls: type, status_code: int = 400, message: str = "err") -> object:
    return cls(status_code=status_code, message=message, response=MagicMock())


# ---------------------------------------------------------------------------
# list / get / create
# ---------------------------------------------------------------------------

CREATED = {**VIDEO_LIB, "Name": "new-lib"}
CASES = [
    (
        "list",
        "iter_video_libraries",
        VIDEO_LIB,
        True,
        "my-videos",
        BunnyAuthenticationError,
        401,
        None,
    ),
    ("get 5", "get_video_library", VIDEO_LIB, False, "my-videos", BunnyNotFoundError, 404, None),
    (
        "create --name new-lib",
        "create_video_library",
        CREATED,
        False,
        "new-lib",
        BunnyAPIError,
        422,
        {"Name": "new-lib"},
    ),
]
IDS = [c[0] for c in CASES]


def _invoke(runner, args: str, *, json_mode: bool = False, key: bool = True):
    argv = (["--api-key", "k"] if key else []) + (["--output-format", "json"] if json_mode else [])
    return runner.invoke(app, [*argv, "video-library", *args.split()])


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


def test_video_library_delete_with_yes(runner) -> None:
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_video_library.return_value = VIDEO_LIB
        MockClient.return_value.delete_video_library.return_value = {}
        result = runner.invoke(app, ["--api-key", "k", "video-library", "delete", "5", "--yes"])
    assert result.exit_code == 0
    assert "Deleted video library 5 (my-videos)." in result.output
    MockClient.return_value.delete_video_library.assert_called_once_with(5)


def test_video_library_delete_prompt_aborted(runner) -> None:
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_video_library.return_value = VIDEO_LIB
        result = runner.invoke(app, ["--api-key", "k", "video-library", "delete", "5"], input="n\n")
    assert result.exit_code != 0


# ---------------------------------------------------------------------------
# update
# ---------------------------------------------------------------------------


def test_video_library_update_success(runner) -> None:
    before = {**VIDEO_LIB, "Name": "old-name"}
    after = {**VIDEO_LIB, "Name": "new-name"}
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_video_library.return_value = before
        MockClient.return_value.update_video_library.return_value = after
        result = runner.invoke(
            app,
            ["--api-key", "k", "video-library", "update", "5", "--set", "Name=new-name"],
        )
    assert result.exit_code == 0
    MockClient.return_value.update_video_library.assert_called_once_with(5, Name="new-name")


def test_video_library_update_json(runner) -> None:
    after = {**VIDEO_LIB, "Name": "new-name"}
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_video_library.return_value = VIDEO_LIB
        MockClient.return_value.update_video_library.return_value = after
        result = runner.invoke(
            app,
            [
                "--api-key",
                "k",
                "--output-format",
                "json",
                "video-library",
                "update",
                "5",
                "--set",
                "Name=new-name",
            ],
        )
    assert result.exit_code == 0
    parsed = json.loads(result.output)
    assert parsed["Name"] == "new-name"
    MockClient.return_value.update_video_library.assert_called_once_with(5, Name="new-name")


def test_video_library_update_malformed_set(runner) -> None:
    result = runner.invoke(
        app, ["--api-key", "k", "video-library", "update", "5", "--set", "NOEQUALS"]
    )
    assert result.exit_code == 1
