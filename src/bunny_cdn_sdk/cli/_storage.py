"""Storage file CLI sub-app."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

from cyclopts import App, Parameter

from bunny_cdn_sdk.cli._options import Yes, examples
from bunny_cdn_sdk.cli._output import (
    Injected,
    confirm,
    echo,
    output_result,
    require_storage_auth,
    sdk_errors,
)

storage_app = App(name="storage", help="Manage Bunny CDN storage files.")
_COLUMNS = ["ObjectName", "Length", "IsDirectory", "LastChanged"]


@storage_app.command(
    name="list",
    help_epilogue=examples(
        "bunnycdn storage list",
        "bunnycdn storage list images/2026/",
    ),
)
def list_files(
    path: Annotated[
        str,
        Parameter(
            help="Directory to list, relative to the zone root and ending with / (default: root)"
        ),
    ] = "/",
    /,
    *,
    state: Injected,
) -> None:
    """List files and directories at a storage path.

    Paths are relative to the root of the storage zone
    (BUNNY_STORAGE_ZONE); directory paths end with /.
    """
    from bunny_cdn_sdk.storage import StorageClient

    require_storage_auth(state)
    with sdk_errors():
        client = StorageClient(state.zone_name, state.storage_key, region=state.region)
        files = client.list(path)
        output_result(files, columns=_COLUMNS, json_mode=state.json_output, sort_keys=False)


@storage_app.command(
    name="upload",
    help_epilogue=examples(
        "bunnycdn storage upload ./logo.png images/logo.png",
        "bunnycdn storage upload ./site.css css/site.css",
    ),
)
def upload_file(
    local_path: Annotated[str, Parameter(help="Local file to upload, e.g. ./logo.png")],
    remote_path: Annotated[
        str, Parameter(help="Destination file path relative to the zone root, e.g. images/logo.png")
    ],
    /,
    *,
    state: Injected,
) -> None:
    """Upload a local file to storage.

    Replaces any existing file at the destination.
    """
    from bunny_cdn_sdk.storage import StorageClient

    require_storage_auth(state)
    with sdk_errors():
        if not Path(local_path).is_file():
            msg = f"Local file not found: {local_path!r}"
            raise ValueError(msg)
        client = StorageClient(state.zone_name, state.storage_key, region=state.region)
        with Path(local_path).open("rb") as fh:
            client.upload(remote_path, fh)
        echo(f"Uploaded {local_path!r} -> {remote_path!r}")


@storage_app.command(
    name="download",
    help_epilogue=examples(
        "bunnycdn storage download images/logo.png ./logo.png",
    ),
)
def download_file(
    remote_path: Annotated[
        str, Parameter(help="File to download, relative to the zone root, e.g. images/logo.png")
    ],
    local_path: Annotated[str, Parameter(help="Local file to write; overwritten if it exists")],
    /,
    *,
    state: Injected,
) -> None:
    """Download a storage file to local filesystem. Overwrites local_path if it exists."""
    from bunny_cdn_sdk.storage import StorageClient

    require_storage_auth(state)
    with sdk_errors():
        client = StorageClient(state.zone_name, state.storage_key, region=state.region)
        data = client.download(remote_path)
        try:
            Path(local_path).write_bytes(data)
        except OSError as exc:
            raise ValueError(str(exc)) from exc
        echo(f"Downloaded {remote_path!r} -> {local_path!r}")


@storage_app.command(
    name="delete",
    help_epilogue=examples(
        "bunnycdn storage delete images/old.png",
        "bunnycdn storage delete images/old.png --yes",
    ),
)
def delete_file(
    remote_path: Annotated[str, Parameter(help="File to delete, relative to the zone root")],
    /,
    *,
    yes: Yes = False,
    state: Injected,
) -> None:
    """Delete a file from storage (prompts for confirmation)."""
    from bunny_cdn_sdk.storage import StorageClient

    require_storage_auth(state)
    with sdk_errors():
        if not yes:
            confirm(f"Delete {remote_path!r} from storage zone?")
        client = StorageClient(state.zone_name, state.storage_key, region=state.region)
        client.delete(remote_path)
        echo(f"Deleted {remote_path!r}.")
