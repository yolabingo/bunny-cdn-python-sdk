"""CDN request logs CLI command."""

from __future__ import annotations

from datetime import datetime, timedelta
from enum import StrEnum
from itertools import islice
from typing import Annotated

from cyclopts import Parameter, validators

from bunny_cdn_sdk import logs
from bunny_cdn_sdk.cli import _options
from bunny_cdn_sdk.cli._options import (
    From,
    To,
    UsageError,
    date_range,
    examples,
)
from bunny_cdn_sdk.cli._output import Injected, api_client, output_result, sdk_errors

_COLUMNS = ["timestamp", "statusCode", "cacheStatus", "countryCode", "remoteIp", "url"]
_RETENTION = timedelta(days=3)  # the API keeps 3 days and serves at most a 3-day range

EPILOG = examples(
    "bunnycdn logs 12345                         # last 24h, newest first",
    "bunnycdn logs 12345 --from 2h --status 5xx  # recent server errors",
    "bunnycdn logs 12345 --status 404,403 --cache-status MISS --country US",
    "bunnycdn logs 12345 --from 2026-11-16T08:00Z --to 2026-11-16T09:00Z",
    "bunnycdn logs 12345 --from 1h --order asc --limit 1000",
)


class _Order(StrEnum):
    asc = "asc"
    desc = "desc"


def _utc(dt: datetime) -> str:
    return dt.isoformat().replace("+00:00", "Z")


def logs_cmd(
    pull_zone_id: Annotated[int, Parameter(help="Pull zone ID")],
    /,
    *,
    from_: From = "24h",
    to: To = "now",
    status: Annotated[
        str | None, Parameter(help="Comma-separated codes or classes (OR-ed), e.g. 200,404,5xx")
    ] = None,
    cache_status: Annotated[str | None, Parameter(help="Cache status, e.g. HIT or MISS")] = None,
    country: Annotated[str | None, Parameter(help="Two-letter country code, e.g. US")] = None,
    search: Annotated[str | None, Parameter(help="Free-text search")] = None,
    limit: Annotated[
        int, Parameter(help="Max rows to show", validator=validators.Number(gte=1))
    ] = 100,
    order: Annotated[_Order, Parameter(help="By timestamp")] = _Order.desc,
    state: Injected,
) -> None:
    """Show CDN request logs for a pull zone (kept for 3 days; at most 3 days per query)."""
    now = _options.utcnow()  # one clock for parsing and the retention check
    start, end = date_range(from_, to, now=now)
    if end - start > _RETENTION:
        msg = "the range can be at most 3 days"
        raise UsageError(msg, "--from/--to")
    if start < now - _RETENTION:
        msg = f"logs are kept for 3 days; {from_!r} is older"
        raise UsageError(msg, "--from")
    client = api_client(state, logs.LoggingClient)
    params = {
        "from": _utc(start),
        "to": _utc(end),
        "status": status,
        "cacheStatus": cache_status,
        "country": country,
        "search": search,
        "order": order.value,
    }
    params = {k: v for k, v in params.items() if v is not None}
    with sdk_errors():
        rows = list(islice(client.iter_logs(pull_zone_id, limit=min(limit, 1000), **params), limit))
        output_result(rows, columns=_COLUMNS, json_mode=state.json_output, sort_keys=False)
