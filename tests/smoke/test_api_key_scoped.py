"""Scoped API key smoke tests; this file sorts before test_pull_zone.py, which deletes the zone."""

from __future__ import annotations

import contextlib
import time
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

import pytest

from bunny_cdn_sdk import BunnyAPIError, CoreClient
from bunny_cdn_sdk._exceptions import BunnyNotFoundError

from .conftest import _http

if TYPE_CHECKING:
    from bunny_cdn_sdk.models.core import PullZoneModel


def _wait_for_access(key: str, zone_id: int) -> None:
    deadline = time.monotonic() + 30
    with _http() as http, CoreClient(key, client=http) as scoped:
        while True:
            try:
                assert scoped.get_pull_zone(zone_id)["Id"] == zone_id
            except BunnyAPIError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(3)
            else:
                return


def test_scoped_api_key_lifecycle(core: CoreClient, zone: PullZoneModel, zone_name: str) -> None:
    permissions = core.get_scoped_api_key_permissions()
    pull_zone_type = next(
        (k for k, v in permissions.items() if "PullZone.Read" in (v.get("Permissions") or {})),
        None,
    )
    assert pull_zone_type, f"no resource type grants PullZone.Read: {sorted(permissions)}"

    expiry = (datetime.now(tz=UTC) + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    created = core.create_scoped_api_key(
        Name=zone_name,
        Expiry=expiry,
        Permissions=["PullZone.Read"],
        Resources={pull_zone_type: [str(zone["Id"])]},
    )
    key_id, copy_id = created["Id"], None
    assert key_id
    assert created["Key"]
    try:
        assert core.get_scoped_api_key(key_id)["Name"] == zone_name
        assert key_id in [k["Id"] for k in core.iter_scoped_api_keys()]
        _wait_for_access(created["Key"], zone["Id"])

        copy_id = core.copy_scoped_api_key(key_id, Name=f"{zone_name}-copy")["Id"]
        assert copy_id
        assert copy_id != key_id
        assert core.get_scoped_api_key(copy_id)["Permissions"] == ["pullzone.read"]
    finally:
        for kid in filter(None, (copy_id, key_id)):
            with contextlib.suppress(BunnyNotFoundError):
                core.delete_scoped_api_key(kid)

    with pytest.raises(BunnyNotFoundError):
        core.get_scoped_api_key(key_id)
