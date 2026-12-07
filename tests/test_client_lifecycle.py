"""Tests for _BaseClient context manager lifecycle (sync, _client_owner=True)."""

from __future__ import annotations

import httpx2

from bunny_cdn_sdk._client import _BaseClient


def test_sync_context_manager_closes_owned_client() -> None:
    with _BaseClient("test-key") as client:
        assert client._client_owner is True
        assert not client._client.is_closed
    assert client._client.is_closed


def test_context_manager_leaves_caller_client_open() -> None:
    http = httpx2.Client()
    with _BaseClient("test-key", client=http):
        pass
    assert not http.is_closed
    http.close()
