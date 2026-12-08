"""Load balancer CLI sub-app."""

from __future__ import annotations

from typing import Annotated, Any

from cyclopts import App, Parameter, validators

from bunny_cdn_sdk import core
from bunny_cdn_sdk.cli._options import (
    From,
    Set,
    To,
    Yes,
    date_range,
    examples,
)
from bunny_cdn_sdk.cli._output import (
    Injected,
    api_client,
    confirm,
    echo,
    output_result,
    parse_set_pairs,
    sdk_errors,
)

load_balancer_app = App(name="load-balancer", help="Manage Bunny CDN load balancers.")
origin_group_app = App(name="origin-group", help="Manage load balancer origin groups.")
origin_app = App(name="origin", help="Manage origins within an origin group.")
load_balancer_app.command(origin_group_app)
load_balancer_app.command(origin_app)

_COLUMNS = ["Id", "Name", "Enabled"]  # origin groups and origins
_LB_COLUMNS = ["LoadBalancerId", "Name", "OriginGroupLoadBalancingMethod"]


def _range(from_: str, to: str) -> dict[str, Any]:
    start, end = date_range(from_, to)
    return {"from": start.date().isoformat(), "to": end.date().isoformat()}  # API rounds to days


@load_balancer_app.command(name="list")
def list_load_balancers(
    *,
    page: Annotated[int, Parameter(help="Page number")] = 1,
    count: Annotated[int, Parameter(help="Items per page")] = 50,
    state: Injected,
) -> None:
    """List load balancers."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        output_result(
            client.list_load_balancers(page=page, count=count),
            columns=_LB_COLUMNS,
            json_mode=state.json_output,
        )


@load_balancer_app.command(name="get")
def get_load_balancer(
    id: Annotated[int, Parameter(help="Load balancer ID")], /, *, state: Injected
) -> None:
    """Get a load balancer by ID."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        output_result(
            client.get_load_balancer(id), columns=_LB_COLUMNS, json_mode=state.json_output
        )


@load_balancer_app.command(
    name="create",
    help_epilogue=examples(
        "bunnycdn load-balancer create --name my-lb",
        "bunnycdn load-balancer create --name my-lb --set StickySessionType=1",
    ),
)
def create_load_balancer(
    *,
    name: Annotated[str, Parameter(help="Load balancer name, e.g. my-lb")],
    set_: Set = (),
    state: Injected,
) -> None:
    """Create a load balancer."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        fields = parse_set_pairs(set_)
        result = client.create_load_balancer(Name=name, **fields)
        output_result(result, columns=_LB_COLUMNS, json_mode=state.json_output)


@load_balancer_app.command(
    name="update",
    help_epilogue=examples(
        "bunnycdn load-balancer update 12345 --set Name=my-lb-2",
    ),
)
def update_load_balancer(
    id: Annotated[int, Parameter(help="Load balancer ID")], /, *, set_: Set = (), state: Injected
) -> None:
    """Update load balancer fields using --set KEY=VALUE.

    Only the fields you pass change.
    """
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        result = client.update_load_balancer(id, **parse_set_pairs(set_))
        output_result(result, columns=_LB_COLUMNS, json_mode=state.json_output)


@load_balancer_app.command(name="delete")
def delete_load_balancer(
    id: Annotated[int, Parameter(help="Load balancer ID")], /, *, yes: Yes = False, state: Injected
) -> None:
    """Delete a load balancer (prompts for confirmation)."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        name = client.get_load_balancer(id).get("Name", "")
        if not yes:
            confirm(f"Delete load balancer {id} ({name})?")
        client.delete_load_balancer(id)
        echo(f"Deleted load balancer {id} ({name}).")


@load_balancer_app.command(
    name="stats",
    help_epilogue=examples(
        "bunnycdn load-balancer stats 12345                       # last 7d",
        "bunnycdn load-balancer stats 12345 --from 30d --hourly",
        "bunnycdn load-balancer stats 12345 --from 2026-10-01 --to 2026-10-31",
    ),
)
def load_balancer_stats(
    id: Annotated[int, Parameter(help="Load balancer ID")],
    /,
    *,
    from_: From = "7d",
    to: To = "today",
    hourly: Annotated[bool, Parameter(help="Hourly instead of daily data points")] = False,
    state: Injected,
) -> None:
    """Get load balancer statistics."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        query = _range(from_, to)
        if hourly:
            query["hourly"] = True
        output_result(client.get_load_balancer_statistics(id, **query), json_mode=state.json_output)


@load_balancer_app.command(
    name="pull-zones",
    help_epilogue=examples(
        "bunnycdn load-balancer pull-zones 12345",
        "bunnycdn load-balancer pull-zones 12345 --from 30d",
        "bunnycdn load-balancer pull-zones 12345 --from 2026-10-01 --to 2026-10-31",
    ),
)
def load_balancer_pull_zones(
    id: Annotated[int, Parameter(help="Load balancer ID")],
    /,
    *,
    from_: From = "7d",
    to: To = "today",
    state: Injected,
) -> None:
    """Get pull zones attached to a load balancer."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        result = client.get_load_balancer_pull_zones(id, **_range(from_, to))
        output_result(result, json_mode=state.json_output)


@load_balancer_app.command(
    name="account-stats",
    help_epilogue=examples(
        "bunnycdn load-balancer account-stats",
        "bunnycdn load-balancer account-stats --from 30d",
        "bunnycdn load-balancer account-stats --from 2026-10-01 --to 2026-10-31",
    ),
)
def load_balancer_account_stats(*, from_: From = "7d", to: To = "today", state: Injected) -> None:
    """Get account-wide load balancer statistics."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        result = client.get_load_balancer_account_statistics(**_range(from_, to))
        output_result(result, json_mode=state.json_output)


@load_balancer_app.command(
    name="usage",
    help_epilogue=examples(
        "bunnycdn load-balancer usage 12345",
        "bunnycdn load-balancer usage 12345 --year 2026 --month 10",
    ),
)
def load_balancer_usage(
    id: Annotated[int, Parameter(help="Load balancer ID")],
    /,
    *,
    year: Annotated[int | None, Parameter(help="Year, e.g. 2026 (default: this year, UTC)")] = None,
    month: Annotated[
        int | None,
        Parameter(
            help="Month 1-12 (default: this month, UTC)", validator=validators.Number(gte=1, lte=12)
        ),
    ] = None,
    state: Injected,
) -> None:
    """Get load balancer usage."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        query = {k: v for k, v in (("year", year), ("month", month)) if v is not None}
        output_result(client.get_load_balancer_usage(id, **query), json_mode=state.json_output)


# --- origin groups ---------------------------------------------------------


@origin_group_app.command(
    name="add",
    help_epilogue=examples(
        "bunnycdn load-balancer origin-group add 12345 --set Name=eu \\",
        "  --set Enabled=true --set Priority=0",
    ),
)
def add_origin_group(
    lb_id: Annotated[int, Parameter(help="Load balancer ID")], /, *, set_: Set = (), state: Injected
) -> None:
    """Add an origin group."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        output_result(
            client.add_origin_group(lb_id, **parse_set_pairs(set_)), json_mode=state.json_output
        )


@origin_group_app.command(
    name="update",
    help_epilogue=examples(
        "bunnycdn load-balancer origin-group update 12345 8 --set Weight=50",
    ),
)
def update_origin_group(
    lb_id: Annotated[int, Parameter(help="Load balancer ID")],
    group_id: Annotated[int, Parameter(help="Origin group ID")],
    /,
    *,
    set_: Set = (),
    state: Injected,
) -> None:
    """Update an origin group using --set KEY=VALUE."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        result = client.update_origin_group(lb_id, group_id, **parse_set_pairs(set_))
        output_result(result, json_mode=state.json_output)


@origin_group_app.command(name="delete")
def delete_origin_group(
    lb_id: Annotated[int, Parameter(help="Load balancer ID")],
    group_id: Annotated[int, Parameter(help="Origin group ID")],
    /,
    *,
    yes: Yes = False,
    state: Injected,
) -> None:
    """Delete an origin group (prompts for confirmation)."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        if not yes:
            confirm(f"Delete origin group {group_id} from load balancer {lb_id}?")
        client.delete_origin_group(lb_id, group_id)
        echo(f"Deleted origin group {group_id}.")


# --- origins ---------------------------------------------------------------


@origin_app.command(
    name="add",
    help_epilogue=examples(
        "bunnycdn load-balancer origin add 12345 8 --set Name=origin-1 \\",
        "  --set Enabled=true --set Weight=100",
    ),
)
def add_origin(
    lb_id: Annotated[int, Parameter(help="Load balancer ID")],
    group_id: Annotated[int, Parameter(help="Origin group ID")],
    /,
    *,
    set_: Set = (),
    state: Injected,
) -> None:
    """Add an origin to a group."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        result = client.add_origin(lb_id, group_id, **parse_set_pairs(set_))
        output_result(result, json_mode=state.json_output)


@origin_app.command(
    name="update",
    help_epilogue=examples(
        "bunnycdn load-balancer origin update 12345 8 21 --set Enabled=false",
    ),
)
def update_origin(
    lb_id: Annotated[int, Parameter(help="Load balancer ID")],
    group_id: Annotated[int, Parameter(help="Origin group ID")],
    origin_id: Annotated[int, Parameter(help="Origin ID")],
    /,
    *,
    set_: Set = (),
    state: Injected,
) -> None:
    """Update an origin using --set KEY=VALUE."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        result = client.update_origin(lb_id, group_id, origin_id, **parse_set_pairs(set_))
        output_result(result, json_mode=state.json_output)


@origin_app.command(name="delete")
def delete_origin(
    lb_id: Annotated[int, Parameter(help="Load balancer ID")],
    group_id: Annotated[int, Parameter(help="Origin group ID")],
    origin_id: Annotated[int, Parameter(help="Origin ID")],
    /,
    *,
    yes: Yes = False,
    state: Injected,
) -> None:
    """Delete an origin (prompts for confirmation)."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        if not yes:
            confirm(f"Delete origin {origin_id} from group {group_id}?")
        client.delete_origin(lb_id, group_id, origin_id)
        echo(f"Deleted origin {origin_id}.")
