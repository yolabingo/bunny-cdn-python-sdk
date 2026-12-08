"""Storage zone CLI sub-app."""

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

storage_zone_app = App(name="storage-zone", help="Manage Bunny CDN storage zones.")
_COLUMNS = ["Name", "Region", "Id"]


@storage_zone_app.command(name="list")
def list_zones(*, state: Injected) -> None:
    """List all storage zones."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        zones = sorted(client.iter_storage_zones(), key=lambda z: z.get("Name") or "")
        output_result(zones, columns=_COLUMNS, json_mode=state.json_output)


@storage_zone_app.command(name="get")
def get_zone(id: Annotated[int, Parameter(help="Storage zone ID")], /, *, state: Injected) -> None:
    """Get a storage zone by ID."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        zone = client.get_storage_zone(id)
        output_result(zone, columns=_COLUMNS, json_mode=state.json_output)


@storage_zone_app.command(
    name="create",
    help_epilogue=examples("bunnycdn storage-zone create --name my-assets"),
)
def create_zone(
    *,
    name: Annotated[
        str,
        Parameter(
            help="Storage zone name: lowercase letters, numbers and hyphens, globally unique"
        ),
    ],
    state: Injected,
) -> None:
    """Create a new storage zone."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        result = client.create_storage_zone(Name=name)
        output_result(result, columns=_COLUMNS, json_mode=state.json_output)


@storage_zone_app.command(name="delete")
def delete_zone(
    id: Annotated[int, Parameter(help="Storage zone ID")], /, *, yes: Yes = False, state: Injected
) -> None:
    """Delete a storage zone (prompts for confirmation)."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        zone = client.get_storage_zone(id)
        name = zone.get("Name", "")
        if not yes:
            confirm(f"Delete storage zone {id} ({name})?")
        client.delete_storage_zone(id)
        echo(f"Deleted storage zone {id} ({name}).")


@storage_zone_app.command(
    name="update",
    help_epilogue=examples(
        "bunnycdn storage-zone update 12345 --set Rewrite404To200=true",
        "bunnycdn storage-zone update 12345 \\",
        "  --set Custom404FilePath=/404.html --set Rewrite404To200=false",
    ),
)
def update_zone(
    id: Annotated[int, Parameter(help="Storage zone ID")], /, *, set_: Set = (), state: Injected
) -> None:
    """Update storage zone fields using --set KEY=VALUE.

    Only the fields you pass change; the output lists what differed.
    """
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        updates = parse_set_pairs(set_)  # ValueError is caught by sdk_errors
        # D-12: fetch before state
        before = client.get_storage_zone(id)
        # Apply update
        after = client.update_storage_zone(id, **updates)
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
