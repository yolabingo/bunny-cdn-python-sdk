"""Tests for api-key (scoped API key) CLI commands."""

from __future__ import annotations

import json
from unittest.mock import patch

import pytest

from bunny_cdn_sdk.cli import app

KEY = {
    "Id": "abc",
    "Name": "ci",
    "Expiry": None,
    "GlobalAllow": False,
    "Permissions": ["PullZone.Read"],
    "Resources": {"PullZone": ["*"]},
    "ValidIps": [],
}
NEW = {"Id": "new1", "Key": "bnyscpd_secret"}
PERMS = {
    "PullZone": {
        "DisplayName": "CDN",
        "Permissions": {
            "PullZone.Read": {"WildcardOnly": False},
            "PullZone.Create": {"WildcardOnly": True},
        },
    }
}


def _run(runner, *args: str, **returns):
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        client = MockClient.return_value
        for name, value in returns.items():
            getattr(client, name).return_value = value
        result = runner.invoke(app, ["--api-key", "k", *args])
    return result, client


def test_list(runner) -> None:
    result, c = _run(runner, "api-key", "list", iter_scoped_api_keys=iter([KEY]))
    assert result.exit_code == 0
    assert "ci" in result.output
    c.iter_scoped_api_keys.assert_called_once_with()


def test_get_json(runner) -> None:
    result, c = _run(
        runner, "--output-format", "json", "api-key", "get", "abc", get_scoped_api_key=KEY
    )
    assert json.loads(result.output)["Id"] == "abc"
    c.get_scoped_api_key.assert_called_once_with("abc")


def test_permissions_flattened_and_json(runner) -> None:
    result, _ = _run(runner, "api-key", "permissions", get_scoped_api_key_permissions=PERMS)
    assert result.exit_code == 0
    assert "PullZone.Create" in result.output
    assert "PullZone" in result.output
    result, _ = _run(
        runner,
        "--output-format",
        "json",
        "api-key",
        "permissions",
        get_scoped_api_key_permissions=PERMS,
    )
    assert json.loads(result.output) == PERMS


def test_create_sends_fields(runner, frozen_now) -> None:
    result, c = _run(
        runner,
        "api-key",
        "create",
        "--name",
        "ci",
        "-p",
        "PullZone.Read",
        "-p",
        "PullZone.Purge",
        "--resource",
        "PullZone=1,2",
        "--resource",
        "PullZone=3",
        "--resource",
        "DnsZone=*",
        "--ip",
        "203.0.113.0/24",
        "--expires",
        "90d",
        "--description",
        "d",
        create_scoped_api_key=NEW,
    )
    assert result.exit_code == 0, result.output
    c.create_scoped_api_key.assert_called_once_with(
        Name="ci",
        Description="d",
        Permissions=["PullZone.Read", "PullZone.Purge"],
        Resources={"PullZone": ["1", "2", "3"], "DnsZone": ["*"]},
        ValidIps=["203.0.113.0/24"],
        Expiry="2026-04-02T12:00:00Z",  # FROZEN_NOW + 90 days
    )
    assert "bnyscpd_secret" in result.output
    assert "only once" in result.output


def test_create_minimal_sends_only_name(runner) -> None:
    result, c = _run(
        runner,
        "--output-format",
        "json",
        "api-key",
        "create",
        "--name",
        "ci",
        create_scoped_api_key=NEW,
    )
    assert json.loads(result.output) == NEW
    c.create_scoped_api_key.assert_called_once_with(Name="ci")


def test_create_global_allow(runner) -> None:
    _, c = _run(
        runner, "api-key", "create", "--name", "a", "--global-allow", create_scoped_api_key=NEW
    )
    c.create_scoped_api_key.assert_called_once_with(Name="a", GlobalAllow=True)


@pytest.mark.parametrize(
    ("args", "hint"),
    [
        (["--global-allow", "-p", "PullZone.Read"], "--global-allow"),
        (["--resource", "PullZone"], "--resource"),
        (["--expires", "2020-01-01"], "--expires"),
        (["--expires", "soon"], "--expires"),
        (["--expires", "999999999999d"], "--expires"),
    ],
)
def test_create_bad_input_is_usage_error(runner, frozen_now, args, hint) -> None:
    result, c = _run(runner, "api-key", "create", "--name", "a", *args)
    assert result.exit_code == 2
    assert hint in result.output
    c.create_scoped_api_key.assert_not_called()


def test_copy_sends_only_given_fields(runner) -> None:
    result, c = _run(
        runner,
        "api-key",
        "copy",
        "abc",
        "--name",
        "ci-2",
        "--resource",
        "PullZone=",
        copy_scoped_api_key=NEW,
    )
    assert result.exit_code == 0, result.output
    c.copy_scoped_api_key.assert_called_once_with("abc", Name="ci-2", Resources={"PullZone": []})


def test_delete_with_yes(runner) -> None:
    result, c = _run(runner, "api-key", "delete", "abc", "--yes", get_scoped_api_key=KEY)
    assert result.exit_code == 0
    assert "Deleted scoped API key abc (ci)" in result.output
    c.delete_scoped_api_key.assert_called_once_with("abc")


def test_delete_declined(runner) -> None:
    with patch("bunny_cdn_sdk.core.CoreClient", autospec=True) as MockClient:
        MockClient.return_value.get_scoped_api_key.return_value = KEY
        result = runner.invoke(app, ["--api-key", "k", "api-key", "delete", "abc"], input="n\n")
    assert result.exit_code == 1
    MockClient.return_value.delete_scoped_api_key.assert_not_called()


def test_copy_any_ip_sends_empty_list(runner) -> None:
    _, c = _run(
        runner, "api-key", "copy", "abc", "--name", "n", "--any-ip", copy_scoped_api_key=NEW
    )
    c.copy_scoped_api_key.assert_called_once_with("abc", Name="n", ValidIps=[])


def test_copy_any_ip_with_ip_is_usage_error(runner) -> None:
    result, c = _run(runner, "api-key", "copy", "abc", "--name", "n", "--any-ip", "--ip", "1.2.3.4")
    assert result.exit_code == 2
    assert "--any-ip" in result.output
    c.copy_scoped_api_key.assert_not_called()


def test_create_warns_about_permission_without_resource(runner) -> None:
    result, c = _run(
        runner,
        "api-key",
        "create",
        "--name",
        "n",
        "-p",
        "PullZone.Read",
        "-p",
        "DnsZone.Read",
        "--resource",
        "pullzone=*",
        "--resource",
        "DnsZone=",
        create_scoped_api_key=NEW,
    )
    assert result.exit_code == 0
    assert "PullZone.Read has no" not in result.output  # type match ignores case
    assert "DnsZone.Read has no --resource DnsZone=ID or DnsZone=*" in result.output
    c.create_scoped_api_key.assert_called_once()
