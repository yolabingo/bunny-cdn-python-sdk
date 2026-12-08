"""Pull zone CLI sub-app."""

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

pull_zone_app = App(name="pull-zone", help="Manage Bunny CDN pull zones.")
_COLUMNS = ["Name", "OriginUrl", "Enabled", "Id"]


@pull_zone_app.command(name="list")
def list_zones(*, state: Injected) -> None:
    """List all pull zones."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        zones = sorted(client.iter_pull_zones(), key=lambda z: z.get("Name") or "")
        output_result(zones, columns=_COLUMNS, json_mode=state.json_output)


@pull_zone_app.command(name="get")
def get_zone(id: Annotated[int, Parameter(help="Pull zone ID")], /, *, state: Injected) -> None:
    """Get a pull zone by ID."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        zone = client.get_pull_zone(id)
        output_result(zone, columns=_COLUMNS, json_mode=state.json_output)


@pull_zone_app.command(
    name="create",
    help_epilogue=examples(
        "bunnycdn pull-zone create --name my-site \\",
        "  --origin-url https://origin.example.com",
    ),
)
def create_zone(
    *,
    name: Annotated[
        str,
        Parameter(
            help="Pull zone name: lowercase letters, numbers and hyphens; becomes NAME.b-cdn.net"
        ),
    ],
    origin_url: Annotated[
        str,
        Parameter(help="Origin server URL the zone pulls from, e.g. https://origin.example.com"),
    ],
    state: Injected,
) -> None:
    """Create a new pull zone."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        result = client.create_pull_zone(Name=name, OriginUrl=origin_url)
        output_result(result, columns=_COLUMNS, json_mode=state.json_output)


@pull_zone_app.command(name="delete")
def delete_zone(
    id: Annotated[int, Parameter(help="Pull zone ID")], /, *, yes: Yes = False, state: Injected
) -> None:
    """Delete a pull zone (prompts for confirmation)."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        zone = client.get_pull_zone(id)
        name = zone.get("Name", "")
        if not yes:
            confirm(f"Delete pull zone {id} ({name})?")
        client.delete_pull_zone(id)
        echo(f"Deleted pull zone {id} ({name}).")


@pull_zone_app.command(
    name="purge",
    help_epilogue=examples(
        "bunnycdn pull-zone purge 12345",
        "bunnycdn pull-zone purge 12345 --tag product-images",
        "bunnycdn pull-zone purge 12345 --tag a --tag b",
    ),
)
def purge_zone(
    id: Annotated[int, Parameter(help="Pull zone ID")],
    /,
    *,
    tag: Annotated[
        tuple[str, ...],
        Parameter(
            help="Purge only files with this cache tag; repeat for several tags", show_default=False
        ),
    ] = (),
    state: Injected,
) -> None:
    """Purge cache for a pull zone: everything, or only files with a cache tag.

    A full purge counts toward Bunny's stricter prefix purge rate limit
    (about 30 per minute); a tag purge counts toward the exact limit
    (about 300 per minute). Tag purging is not supported on zones with
    Perma-Cache.
    """
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        if not tag:
            client.purge_pull_zone_cache(id)
            echo(f"Purged cache for pull zone {id}.")
        for t in tag:
            client.purge_pull_zone_cache(id, CacheTag=t)
            echo(f"Purged cache tag {t!r} for pull zone {id}.")


@pull_zone_app.command(
    name="update",
    help_epilogue=examples(
        "bunnycdn pull-zone update 12345 --set EnableLogging=true",
        "bunnycdn pull-zone update 12345 --set OriginUrl=https://o.example.com",
        "bunnycdn pull-zone update 12345 --set CacheControlMaxAgeOverride=86400",
    ),
)
def update_zone(
    id: Annotated[int, Parameter(help="Pull zone ID")], /, *, set_: Set = (), state: Injected
) -> None:
    """Update pull zone fields using --set KEY=VALUE.

    Only the fields you pass change; the output lists what differed.
    """
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        updates = parse_set_pairs(set_)  # ValueError is caught by sdk_errors
        # D-12: fetch before state
        before = client.get_pull_zone(id)
        # Apply update
        after = client.update_pull_zone(id, **updates)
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


# --- edge rules ------------------------------------------------------------

edge_rule_app = App(name="edge-rule", help="Manage pull zone edge rules.")
pull_zone_app.command(edge_rule_app)
_EDGE_COLUMNS = ["Guid", "Description", "ActionType", "Enabled"]


@edge_rule_app.command(name="list")
def list_edge_rules(
    pull_zone_id: Annotated[int, Parameter(help="Pull zone ID")], /, *, state: Injected
) -> None:
    """List edge rules of a pull zone."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        rules = client.get_pull_zone(pull_zone_id).get("EdgeRules") or []
        output_result(rules, columns=_EDGE_COLUMNS, json_mode=state.json_output)


@edge_rule_app.command(
    name="set",
    help_epilogue=examples(
        "# add a rule: no Guid",
        "bunnycdn pull-zone edge-rule set 12345 --set Enabled=true \\",
        "  --set Description=Block-bots --set OrderIndex=0",
        "# update a rule: pass its Guid (from edge-rule list)",
        "bunnycdn pull-zone edge-rule set 12345 --set Guid=<guid> \\",
        "  --set Enabled=false",
    ),
)
def set_edge_rule(
    pull_zone_id: Annotated[int, Parameter(help="Pull zone ID")],
    /,
    *,
    set_: Set = (),
    state: Injected,
) -> None:
    """Add an edge rule, or update one when --set Guid=... is given.

    Without Guid a new rule is added; with the Guid of an existing rule
    (shown by `edge-rule list`) that rule is updated.
    """
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        fields = parse_set_pairs(set_)
        result = client.add_or_update_edge_rule(pull_zone_id, **fields)
        output_result(result, json_mode=state.json_output)


@edge_rule_app.command(name="delete")
def delete_edge_rule(
    pull_zone_id: Annotated[int, Parameter(help="Pull zone ID")],
    guid: Annotated[str, Parameter(help="Edge rule GUID")],
    /,
    *,
    yes: Yes = False,
    state: Injected,
) -> None:
    """Delete an edge rule (prompts for confirmation)."""
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        if not yes:
            confirm(f"Delete edge rule {guid} from pull zone {pull_zone_id}?")
        client.delete_edge_rule(pull_zone_id, guid)
        echo(f"Deleted edge rule {guid}.")


def _toggle(state: Injected, pull_zone_id: int, guid: str, *, enabled: bool) -> None:
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        client.set_edge_rule_enabled(pull_zone_id, guid, enabled=enabled)
        echo(f"{'Enabled' if enabled else 'Disabled'} edge rule {guid}.")


@edge_rule_app.command(name="enable")
def enable_edge_rule(
    pull_zone_id: Annotated[int, Parameter(help="Pull zone ID")],
    guid: Annotated[str, Parameter(help="Edge rule GUID")],
    /,
    *,
    state: Injected,
) -> None:
    """Enable an edge rule."""
    _toggle(state, pull_zone_id, guid, enabled=True)


@edge_rule_app.command(name="disable")
def disable_edge_rule(
    pull_zone_id: Annotated[int, Parameter(help="Pull zone ID")],
    guid: Annotated[str, Parameter(help="Edge rule GUID")],
    /,
    *,
    state: Injected,
) -> None:
    """Disable an edge rule."""
    _toggle(state, pull_zone_id, guid, enabled=False)
