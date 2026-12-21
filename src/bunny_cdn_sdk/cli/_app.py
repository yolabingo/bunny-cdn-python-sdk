"""Root cyclopts application (``core_app``), the meta-app launcher, and top-level commands."""

from __future__ import annotations

import logging
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from enum import StrEnum
from typing import TYPE_CHECKING, Annotated, Any

import cyclopts
from cyclopts import App, Group, Parameter

from bunny_cdn_sdk import __version__, core
from bunny_cdn_sdk.cli._api_key import api_key_app
from bunny_cdn_sdk.cli._dns_zone import dns_zone_app
from bunny_cdn_sdk.cli._load_balancer import load_balancer_app
from bunny_cdn_sdk.cli._logs import EPILOG as LOGS_EPILOG
from bunny_cdn_sdk.cli._logs import logs_cmd
from bunny_cdn_sdk.cli._options import FOOTER, From, To, UsageError, date_range, examples
from bunny_cdn_sdk.cli._output import (
    TEMPFILE,
    Injected,
    OutputFormat,
    State,
    api_client,
    echo,
    format_input_error,
    output_result,
    report_error,
    sdk_errors,
    set_state,
)
from bunny_cdn_sdk.cli._partner import partner_app
from bunny_cdn_sdk.cli._pull_zone import pull_zone_app
from bunny_cdn_sdk.cli._schema import build_schema
from bunny_cdn_sdk.cli._shield import shield_app
from bunny_cdn_sdk.cli._storage import storage_app
from bunny_cdn_sdk.cli._storage_zone import storage_zone_app
from bunny_cdn_sdk.cli._video_library import video_library_app
from bunny_cdn_sdk.storage import REGION_MAP

if TYPE_CHECKING:
    from bunny_cdn_sdk.models.core import PullZoneModel, StatisticsModel

# Help panels group the top-level commands in `bunnycdn --help`, in this order.
_CDN, _STORAGE, _NETWORK, _STREAM, _SECURITY, _ACCOUNT, _PARTNER, _TOOLS = (
    Group(name, sort_key=i)
    for i, name in enumerate(
        (
            "CDN",
            "Storage",
            "DNS & Load Balancing",
            "Stream",
            "Security",
            "Account",
            "Partner (uses --partner-api-key)",
            "CLI LLM Tools",
        )
    )
)


def _blank_is_unset(type_: Any, tokens: Any) -> Any:
    """Converter: an empty env var (``BUNNY_DEBUG=``) means unset, as it did under Click."""
    return cyclopts.convert(type_, tokens) if tokens[0].value else None


core_app = App(
    name="bunnycdn",
    help="Bunny CDN management CLI.",
    help_format="rich",
    help_formatter="plain" if os.environ.get("BUNNY_PLAIN_HELP") else "default",
    help_epilogue=FOOTER,  # sub-apps and commands inherit it; `examples()` adds it to theirs
    error_formatter=format_input_error,
    version=__version__,
    default_parameter=Parameter(negative=""),  # no --no-yes / --empty-tag variants
)
core_app.command(pull_zone_app)
pull_zone_app.group = _CDN
core_app.command(logs_cmd, name="logs", group=_CDN, help_epilogue=LOGS_EPILOG)
core_app.command(storage_zone_app)
storage_zone_app.group = _STORAGE
core_app.command(storage_app)
storage_app.group = _STORAGE
core_app.command(dns_zone_app)
dns_zone_app.group = _NETWORK
core_app.command(load_balancer_app)
load_balancer_app.group = _NETWORK
core_app.command(video_library_app)
video_library_app.group = _STREAM
core_app.command(shield_app)
shield_app.group = _SECURITY
core_app.command(api_key_app)
api_key_app.group = _ACCOUNT
core_app.command(partner_app)
partner_app.group = _PARTNER

# The meta app owns the global options: `bunnycdn [GLOBAL OPTIONS] COMMAND ...`. It is the
# entry point (`bunny_cdn_sdk.cli:app`); `core_app` is the command tree it dispatches into.
app = core_app.meta
app.group_parameters = Group("Global options", sort_key=-1)
app.error_formatter = format_input_error


@app.default
def main(
    *tokens: Annotated[str, Parameter(show=False, allow_leading_hyphen=True)],
    api_key: Annotated[
        str,
        Parameter(
            env_var="BUNNY_API_KEY",
            show_default=False,
            help="Bunny account API key, used by every command except `partner`.",
        ),
    ] = "",
    partner_api_key: Annotated[
        str,
        Parameter(
            env_var="BUNNY_PARTNER_API_KEY",
            show_default=False,
            help="Partner API key, used only by `partner` commands; falls back to --api-key.",
        ),
    ] = "",
    storage_key: Annotated[
        str,
        Parameter(
            env_var="BUNNY_STORAGE_KEY", show_default=False, help="Bunny Storage Zone password."
        ),
    ] = "",
    zone_name: Annotated[
        str,
        Parameter(
            env_var="BUNNY_STORAGE_ZONE", show_default=False, help="Bunny Storage Zone name."
        ),
    ] = "",
    region: Annotated[
        str,
        Parameter(env_var="BUNNY_STORAGE_REGION", help=f"Storage region: {', '.join(REGION_MAP)}."),
    ] = "falkenstein",
    output_format: Annotated[
        OutputFormat,
        Parameter(
            env_var="BUNNY_OUTPUT_FORMAT",
            converter=_blank_is_unset,
            help=(
                "human: tables and text. json: JSON on stdout. jsonl: JSON Lines on stdout, one "
                "object per line. json-file: JSON written to --output-file, whose path is printed. "
                "With any JSON format, errors are JSON on stderr."
            ),
        ),
    ] = OutputFormat.human,
    output_file: Annotated[
        str | None,
        Parameter(
            show_default=False,
            help=(
                "With --output-format json-file: the file to create or overwrite (must end in "
                ".json). Empty or TEMPFILE writes a new temp file."
            ),
        ),
    ] = None,
    debug: Annotated[
        bool,
        Parameter(
            env_var="BUNNY_DEBUG",
            converter=_blank_is_unset,
            show_default=False,
            help="Log SDK debug output to stderr, including API responses that differ from spec.",
        ),
    ] = False,
) -> None:
    """Run a command with the global options applied.

    Commands that declare a ``state: Injected`` parameter receive the run's ``State``.
    """
    # An env var set to "" (e.g. cleared in tests) must mean "unset" for these.
    region = region or "falkenstein"
    output_format = output_format or OutputFormat.human
    command_path, _, _ = core_app.parse_commands(tokens)
    if output_file is not None and output_format != OutputFormat.json_file:
        report_error("usage_error", "--output-file needs --output-format json-file.")
        sys.exit(2)
    output_file = output_file or ""
    if output_file not in ("", TEMPFILE) and not output_file.endswith(".json"):
        report_error("usage_error", f"--output-file must end in .json: {output_file}")
        sys.exit(2)
    state = State(
        api_key, partner_api_key, storage_key, zone_name, region, output_format, output_file
    )
    state.command = tuple(command_path)
    set_state(state)
    if debug:
        logging.basicConfig(format="%(levelname)s %(name)s: %(message)s")
        logging.getLogger("bunny_cdn_sdk").setLevel(logging.DEBUG)
    command, bound, ignored = core_app.parse_args(tokens)
    extra = {"state": state} if "state" in ignored else {}
    try:
        command(*bound.args, **bound.kwargs, **extra)
    except UsageError as exc:
        report_error("usage_error", f"Invalid value for {exc.hint}: {exc}")
        sys.exit(2)


_GB = 1024**3
_K = 1000


def _build_stats_row(name: str, stats: StatisticsModel | None) -> dict:
    """Build a display row dict from a zone name and statistics API response."""
    if stats is None:
        stats = {}
    served = stats.get("TotalRequestsServed", 0) or 0
    err3xx = sum((stats.get("Error3xxChart") or {}).values())
    err4xx = sum((stats.get("Error4xxChart") or {}).values())
    err5xx = sum((stats.get("Error5xxChart") or {}).values())
    total_err = err3xx + err4xx + err5xx
    error_pct = f"{total_err / served * 100:.2f}%" if served else "—"
    bw_used = stats.get("TotalBandwidthUsed", 0) or 0
    bw_cached = sum((stats.get("BandwidthCachedChart") or {}).values())
    return {
        "Name": name,
        "Requests\n(K)": f"{round(served / _K):,}" if served >= _K else str(served),
        "Bandwidth\nUsed (GB)": f"{round(bw_used / _GB):,}",
        "Bandwidth\nCached (GB)": f"{round(bw_cached / _GB):,}",
        "Cache\nHit\nRate (%)": str(round(stats.get("CacheHitRate") or 0)),
        "Error\n(%)": error_pct.rstrip("%") if error_pct != "—" else "—",
        "_requests": served,
        "_bw_used": bw_used,
        "_bw_cached": bw_cached,
    }


@core_app.command(
    name="purge",
    group=_CDN,
    help_epilogue=examples(
        "bunnycdn purge https://cdn.example.com/logo.png    # one file",
        "bunnycdn purge 'https://cdn.example.com/img/*'     # all under /img/",
    ),
)
def purge_url_cmd(
    url: Annotated[
        str,
        Parameter(
            help="Full URL to purge; a trailing * (quote it) purges everything under the path"
        ),
    ],
    /,
    *,
    state: Injected,
) -> None:
    """Purge a URL from the CDN cache.

    Bunny rate-limits purges per account: about 300/minute for exact URLs and 30/minute
    for wildcard purges and whole pull-zone purges.
    """
    client = api_client(state, core.CoreClient)
    with sdk_errors():
        client.purge_url(url)
        echo(f"Purged: {url}")


_STATS_COLUMNS = [
    "Name",
    "Requests\n(K)",
    "Bandwidth\nUsed (GB)",
    "Bandwidth\nCached (GB)",
    "Cache\nHit\nRate (%)",
    "Error\n(%)",
]


class _StatSort(StrEnum):
    Name = "Name"
    RequestsServed = "RequestsServed"
    BandwidthUsed = "BandwidthUsed"
    BandwidthCached = "BandwidthCached"
    CacheHitRate = "CacheHitRate"
    Error = "Error"


def _stats_sort_key(row: dict, field: _StatSort) -> Any:
    if field == _StatSort.Name:
        return row["Name"].lower()
    if field == _StatSort.RequestsServed:
        return -(row.get("_requests", 0) or 0)
    if field == _StatSort.BandwidthUsed:
        return -(row.get("_bw_used", 0) or 0)
    if field == _StatSort.BandwidthCached:
        return -(row.get("_bw_cached", 0) or 0)
    if field == _StatSort.CacheHitRate:
        val = row.get("Cache\nHit\nRate (%)", "0")
        return -(float(str(val)) if val else 0.0)
    # Error — parse "1.60" or "—"
    val = row.get("Error\n(%)", "—")
    return -(float(val) if val != "—" else 0.0)


@core_app.command(
    name="stats",
    group=_CDN,
    help_epilogue=examples(
        "bunnycdn stats                       # last 7 days, all pull zones",
        "bunnycdn stats --from 30d --sort-by BandwidthUsed",
        "bunnycdn stats --pull-zone-id 12345 --from 2026-10-01 --to 2026-10-31",
    ),
)
def stats_cmd(
    *,
    pull_zone_id: Annotated[
        int | None, Parameter(help="Narrow report to a single pull zone ID")
    ] = None,
    from_: From = "7d",
    to: To = "today",
    sort_by: Annotated[
        _StatSort, Parameter(help="Column to sort by (Name sorts A→Z; others sort highest first)")
    ] = _StatSort.Name,
    state: Injected,
) -> None:
    """Display CDN statistics per pull zone.

    Bunny reports statistics per whole UTC day, so the range covers every full day from
    --from's day through --to's day (--from 12h means today, or yesterday and today
    before noon UTC).
    """
    client = api_client(state, core.CoreClient)

    start, end = date_range(from_, to)
    date_from, date_to = start.date().isoformat(), end.date().isoformat()  # whole days

    with sdk_errors():
        if pull_zone_id is not None:
            zone = client.get_pull_zone(pull_zone_id)
            stats = client.get_statistics(pullZone=pull_zone_id, dateFrom=date_from, dateTo=date_to)
            rows = [_build_stats_row(zone.get("Name") or "", stats)]
        else:
            zones = list(client.iter_pull_zones())

            def _fetch_one(z: PullZoneModel) -> dict:
                s = client.get_statistics(pullZone=z["Id"], dateFrom=date_from, dateTo=date_to)
                return _build_stats_row(z.get("Name") or "", s)

            with ThreadPoolExecutor(max_workers=max(1, min(len(zones), 20))) as pool:
                rows = list(pool.map(_fetch_one, zones))

        rows.sort(key=lambda r: _stats_sort_key(r, sort_by))

        # Map enum value to actual column name with newlines
        highlight_map = {
            _StatSort.Name: "Name",
            _StatSort.RequestsServed: "Requests\n(K)",
            _StatSort.BandwidthUsed: "Bandwidth\nUsed (GB)",
            _StatSort.BandwidthCached: "Bandwidth\nCached (GB)",
            _StatSort.CacheHitRate: "Cache\nHit\nRate (%)",
            _StatSort.Error: "Error\n(%)",
        }
        highlight = highlight_map[sort_by]

        # Compute totals from raw numeric values
        total_req = sum(r.get("_requests", 0) or 0 for r in rows)
        total_bw_used = sum(r.get("_bw_used", 0) or 0 for r in rows)
        total_bw_cached = sum(r.get("_bw_cached", 0) or 0 for r in rows)
        footer: dict = {
            "Name": "TOTAL",
            "Requests\n(K)": f"{round(total_req / _K):,}" if total_req >= _K else str(total_req),
            "Bandwidth\nUsed (GB)": f"{round(total_bw_used / _GB):,}",
            "Bandwidth\nCached (GB)": f"{round(total_bw_cached / _GB):,}",
            "Cache\nHit\nRate (%)": "",
            "Error\n(%)": "",
        }

        # Strip internal sort keys before rendering
        clean_rows = [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]

        from datetime import date as _date

        days = (_date.fromisoformat(date_to) - _date.fromisoformat(date_from)).days + 1

        output_result(
            clean_rows,
            columns=_STATS_COLUMNS,
            json_mode=state.json_output,
            highlight_col=None if state.json_output else highlight,
            footer_row=None if state.json_output else footer,
            sort_keys=False,
        )

        if not state.json_output:
            echo(f"  {date_from} → {date_to}  ({days} days)")


_BILLING_COLUMNS = [
    "Balance",
    "ThisMonthCharges",
    "MonthlyChargesStorage",
    "MonthlyChargesDNS",
    "MonthlyChargesEUTraffic",
    "MonthlyChargesUSTraffic",
    "MonthlyChargesASIATraffic",
    "MonthlyChargesAFTraffic",
    "MonthlyChargesSATraffic",
]


@core_app.command(name="billing", group=_ACCOUNT)
def billing_cmd(*, state: Injected) -> None:
    """Display account billing summary."""
    client = api_client(state, core.CoreClient)

    with sdk_errors():
        billing = client.get_billing()
        output_result(
            billing, columns=_BILLING_COLUMNS, json_mode=state.json_output, sort_keys=False
        )


@core_app.command(name="schema", group=_TOOLS)
def schema_cmd() -> None:
    """Print every command, argument, option and env var as JSON (for scripts and AI agents)."""
    output_result(build_schema(core_app, __version__), json_mode=True, sort_keys=False)


@core_app.command(name="docs", group=_TOOLS)
def docs_cmd() -> None:
    """Print the full command reference as Markdown (also saved as docs/CLI.md)."""
    echo(core_app.generate_docs().rstrip("\n"))
