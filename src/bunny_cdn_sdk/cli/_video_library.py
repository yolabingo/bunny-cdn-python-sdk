"""Video library CLI sub-app."""

from __future__ import annotations

from typing import Annotated

from cyclopts import App, Parameter
from rich.table import Table
from rich.text import Text

from bunny_cdn_sdk import core
from bunny_cdn_sdk.cli._options import Set, Yes, examples
from bunny_cdn_sdk.cli._output import (
    Injected,
    api_client,
    confirm,
    console,
    echo,
    output_result,
    parse_set_pairs,
    sdk_errors,
)

video_library_app = App(name="video-library", help="Manage Bunny CDN video libraries.")
_COLUMNS = ["Name", "VideoCount", "Id"]


@video_library_app.command(name="list")
def list_libs(*, state: Injected) -> None:
    """List all video libraries."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        libs = sorted(client.iter_video_libraries(), key=lambda v: v.get("Name") or "")
        output_result(libs, columns=_COLUMNS, json_mode=state.json_output)


@video_library_app.command(name="get")
def get_lib(id: Annotated[int, Parameter(help="Video library ID")], /, *, state: Injected) -> None:
    """Get a video library by ID."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        lib = client.get_video_library(id)
        output_result(lib, columns=_COLUMNS, json_mode=state.json_output)


@video_library_app.command(
    name="create",
    help_epilogue=examples("bunnycdn video-library create --name my-videos"),
)
def create_lib(
    *,
    name: Annotated[
        str, Parameter(help="Name for the new video library (any text, e.g. my-videos)")
    ],
    state: Injected,
) -> None:
    """Create a new video library."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        result = client.create_video_library(Name=name)
        output_result(result, columns=_COLUMNS, json_mode=state.json_output)


@video_library_app.command(name="delete")
def delete_lib(
    id: Annotated[int, Parameter(help="Video library ID")], /, *, yes: Yes = False, state: Injected
) -> None:
    """Delete a video library (prompts for confirmation)."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        lib = client.get_video_library(id)
        name = lib.get("Name", "")
        if not yes:
            confirm(f"Delete video library {id} ({name})?")
        client.delete_video_library(id)
        echo(f"Deleted video library {id} ({name}).")


@video_library_app.command(
    name="update",
    help_epilogue=examples(
        "bunnycdn video-library update 12345 --set EnableMP4Fallback=true",
        "bunnycdn video-library update 12345 --set AllowDirectPlay=false",
        "bunnycdn video-library update 12345 --set PlayerVersion=2",
    ),
)
def update_lib(
    id: Annotated[int, Parameter(help="Video library ID")], /, *, set_: Set = (), state: Injected
) -> None:
    """Update video library fields using --set KEY=VALUE.

    Only the fields you pass change; the output lists what differed.
    """
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        updates = parse_set_pairs(set_)  # ValueError is caught by sdk_errors
        # D-12: fetch before state
        before = client.get_video_library(id)
        # Apply update
        after = client.update_video_library(id, **updates)
        # D-15: json mode outputs updated resource
        if state.json_output:
            output_result(after, json_mode=True)
            return
        # D-13, D-14: diff table with only changed rows in red italic
        changed_keys = [k for k in updates if str(before.get(k, "")) != str(after.get(k, ""))]
        if not changed_keys:
            echo("No fields changed.")
            return
        table = Table("Field", "Before", "After")
        for k in changed_keys:
            table.add_row(
                k,
                Text(str(before.get(k, "")), style="bold red italic"),
                Text(str(after.get(k, "")), style="bold red italic"),
            )
        console.print(table)
