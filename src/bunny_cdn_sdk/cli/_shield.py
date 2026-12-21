"""Shield (WAF) CLI sub-app."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Annotated, Any

from cyclopts import App, Parameter

from bunny_cdn_sdk import shield
from bunny_cdn_sdk.cli._options import WHEN_FORMATS, Set, UsageError, Yes, examples, when
from bunny_cdn_sdk.cli._output import (
    Injected,
    api_client,
    confirm,
    echo,
    output_result,
    parse_set_pairs,
    sdk_errors,
)

if TYPE_CHECKING:
    from collections.abc import Callable


shield_app = App(name="shield", help="Manage Bunny Shield (WAF) zones and rules.")
zone_app = App(name="zone", help="Shield zones.")
waf_app = App(name="waf", help="WAF rules, profiles and triggered rules.")
custom_rule_app = App(name="custom-rule", help="Custom WAF rules.")
rate_limit_app = App(name="rate-limit", help="Rate limit rules.")
access_list_app = App(name="access-list", help="Access lists.")
bot_app = App(name="bot-detection", help="Bot detection settings.")
event_log_app = App(name="event-log", help="Shield event logs.")
shield_app.command(zone_app)
shield_app.command(waf_app)
waf_app.command(custom_rule_app)
shield_app.command(rate_limit_app)
shield_app.command(access_list_app)
shield_app.command(bot_app)
shield_app.command(event_log_app)

_ZONE_COLS = ["shieldZoneId", "pullZoneId", "wafEnabled", "wafExecutionMode"]
_RULE_COLS = ["id", "shieldZoneId", "ruleName", "ruleDescription"]
_ACCESS_COLS = ["id", "name", "type", "entryCount"]


_REVIEW_ACTIONS = {"ignore": 0, "log-only": 1, "disable-rule": 2}


def _review_action(value: str) -> int:
    """Map an --action name (any case) or number 0-2 to the API's integer."""
    key = value.strip().lower()
    if key in _REVIEW_ACTIONS:
        return _REVIEW_ACTIONS[key]
    if key in {"0", "1", "2"}:
        return int(key)
    choices = ", ".join(f"{n} ({i})" for n, i in _REVIEW_ACTIONS.items())
    msg = f"{value!r} is not valid; choose one of: {choices}"
    raise UsageError(msg, "--action")


def _run(
    state: Injected,
    call: Callable[[shield.ShieldClient], Any],
    columns: list[str] | None = None,
    *,
    raw: bool = False,
    sort_keys: bool = True,
) -> None:
    """Run ``call(client)`` and print the envelope's ``data`` (all of it if ``raw``)."""
    client = api_client(state, shield.ShieldClient)
    with sdk_errors():
        result = call(client)
        if not isinstance(result, list) and not raw and isinstance(result, dict):
            result = result.get("data", result)
        if isinstance(result, dict | list) and not result and not state.json_output:
            echo("(none)")
            return
        # Nested/irregular shapes (no columns) go out as JSON.
        output_result(
            result,
            columns=columns,
            json_mode=state.json_output or columns is None,
            sort_keys=sort_keys,
        )


def _delete(
    state: Injected, what: str, yes: bool, call: Callable[[shield.ShieldClient], Any]
) -> None:
    client = api_client(state, shield.ShieldClient)
    with sdk_errors():
        if not yes:
            confirm(f"Delete {what}?")
        call(client)
        echo(f"Deleted {what}.")


# --- zone -------------------------------------------------------------------


@zone_app.command(name="list")
def zone_list(*, state: Injected) -> None:
    """List all Shield zones."""
    _run(state, lambda c: list(c.iter_shield_zones()), _ZONE_COLS)


@zone_app.command(name="get")
def zone_get(id: Annotated[int, Parameter(help="Shield zone ID")], /, *, state: Injected) -> None:
    """Get a Shield zone by ID."""
    _run(state, lambda c: c.get_shield_zone(id), _ZONE_COLS)


@zone_app.command(name="get-by-pull-zone")
def zone_get_by_pull_zone(
    pull_zone_id: Annotated[int, Parameter(help="Pull zone ID")], /, *, state: Injected
) -> None:
    """Get the Shield zone mapped to a pull zone."""
    _run(state, lambda c: c.get_shield_zone_by_pull_zone(pull_zone_id), _ZONE_COLS)


@zone_app.command(
    name="create",
    help_epilogue=examples(
        "bunnycdn shield zone create 12345",
        "bunnycdn shield zone create 12345 --set wafEnabled=true \\",
        "  --set learningMode=true",
    ),
)
def zone_create(
    pull_zone_id: Annotated[int, Parameter(help="Pull zone ID")],
    /,
    *,
    set_: Set = (),
    state: Injected,
) -> None:
    """Create a Shield zone for a pull zone."""
    _run(state, lambda c: c.create_shield_zone(pull_zone_id, **parse_set_pairs(set_)))


@zone_app.command(
    name="update",
    help_epilogue=examples(
        "bunnycdn shield zone update 7 --set wafEnabled=true",
        "bunnycdn shield zone update 7 --set wafExecutionMode=1 \\",
        "  --set requestBodyLoggingEnabled=false",
    ),
)
def zone_update(
    id: Annotated[int, Parameter(help="Shield zone ID")], /, *, set_: Set, state: Injected
) -> None:
    """Update a Shield zone."""
    _run(state, lambda c: c.update_shield_zone(id, **parse_set_pairs(set_)))


# --- waf --------------------------------------------------------------------


@waf_app.command(name="rules")
def waf_rules(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, state: Injected
) -> None:
    """List WAF rules."""
    _run(state, lambda c: c.list_waf_rules(zone_id))


@waf_app.command(name="profiles")
def waf_profiles(*, state: Injected) -> None:
    """List WAF profiles."""
    _run(state, lambda c: c.list_waf_profiles())


@waf_app.command(name="enums")
def waf_enums(*, state: Injected) -> None:
    """Show WAF enum values."""
    _run(state, lambda c: c.get_waf_enums())


@waf_app.command(name="engine-config")
def waf_engine_config(*, state: Injected) -> None:
    """Show WAF engine configuration."""
    _run(state, lambda c: c.get_waf_engine_config())


@waf_app.command(name="triggered")
def waf_triggered(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, state: Injected
) -> None:
    """List triggered WAF rules."""
    _run(state, lambda c: c.list_triggered_waf_rules(zone_id), sort_keys=False)


@waf_app.command(
    name="review",
    help_epilogue=examples(
        "bunnycdn shield waf review 7 920100 --action ignore",
        "bunnycdn shield waf review 7 920100 --action log-only",
        "bunnycdn shield waf review 7 920100 --action 2   # disable-rule",
    ),
)
def waf_review(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")],
    rule_id: Annotated[
        str, Parameter(help="Triggered rule ID, as listed by `shield waf triggered`")
    ],
    /,
    *,
    action: Annotated[
        str,
        Parameter(help="What to do with the rule: ignore (0), log-only (1) or disable-rule (2)"),
    ],
    state: Injected,
) -> None:
    """Review a triggered WAF rule.

    Choose a decision for a rule listed by `shield waf triggered`: ignore
    the trigger, keep the rule but only log matches, or disable the rule.
    """
    code = _review_action(action)
    _run(state, lambda c: c.review_triggered_waf_rule(zone_id, rule_id, code), sort_keys=False)


@custom_rule_app.command(name="list")
def custom_rule_list(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, state: Injected
) -> None:
    """List custom WAF rules."""
    _run(state, lambda c: list(c.iter_custom_waf_rules(zone_id)), _RULE_COLS)


@custom_rule_app.command(name="get")
def custom_rule_get(id: Annotated[int, Parameter(help="Rule ID")], /, *, state: Injected) -> None:
    """Get a custom WAF rule."""
    _run(state, lambda c: c.get_custom_waf_rule(id), _RULE_COLS)


@custom_rule_app.command(
    name="create",
    help_epilogue=examples(
        "bunnycdn shield waf custom-rule create 7 \\",
        "  --set ruleName=block-admin \\",
        "  --set ruleDescription='Block /admin' \\",
        '  --set ruleConfiguration=\'{"value":"/admin"}\'',
    ),
)
def custom_rule_create(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, set_: Set, state: Injected
) -> None:
    """Create a custom WAF rule (e.g. --set ruleName=x --set ruleConfiguration='{...}')."""
    _run(state, lambda c: c.create_custom_waf_rule(zone_id, **parse_set_pairs(set_)))


@custom_rule_app.command(
    name="update",
    help_epilogue=examples(
        "bunnycdn shield waf custom-rule update 99 --set ruleName=new-name",
        "bunnycdn shield waf custom-rule update 99 \\",
        "  --set ruleConfiguration='{\"isNegated\":true}'",
    ),
)
def custom_rule_update(
    id: Annotated[int, Parameter(help="Rule ID")], /, *, set_: Set, state: Injected
) -> None:
    """Update a custom WAF rule."""
    _run(state, lambda c: c.update_custom_waf_rule(id, **parse_set_pairs(set_)))


@custom_rule_app.command(name="delete")
def custom_rule_delete(
    id: Annotated[int, Parameter(help="Rule ID")], /, *, yes: Yes = False, state: Injected
) -> None:
    """Delete a custom WAF rule (prompts for confirmation)."""
    _delete(state, f"custom WAF rule {id}", yes, lambda c: c.delete_custom_waf_rule(id))


# --- rate-limit -------------------------------------------------------------


@rate_limit_app.command(name="list")
def rate_limit_list(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, state: Injected
) -> None:
    """List rate limits."""
    _run(state, lambda c: list(c.iter_rate_limits(zone_id)), _RULE_COLS)


@rate_limit_app.command(name="get")
def rate_limit_get(
    id: Annotated[int, Parameter(help="Rate limit ID")], /, *, state: Injected
) -> None:
    """Get a rate limit."""
    _run(state, lambda c: c.get_rate_limit(id), _RULE_COLS)


@rate_limit_app.command(
    name="create",
    help_epilogue=examples(
        "bunnycdn shield rate-limit create 7 --set ruleName=api-limit \\",
        "  --set ruleConfiguration='{\"requestCount\":100}'",
    ),
)
def rate_limit_create(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, set_: Set, state: Injected
) -> None:
    """Create a rate limit."""
    _run(state, lambda c: c.create_rate_limit(zone_id, **parse_set_pairs(set_)))


@rate_limit_app.command(
    name="update",
    help_epilogue=examples(
        "bunnycdn shield rate-limit update 55 --set ruleName=api-limit-2",
        "bunnycdn shield rate-limit update 55 \\",
        "  --set ruleConfiguration='{\"requestCount\":200}'",
    ),
)
def rate_limit_update(
    id: Annotated[int, Parameter(help="Rate limit ID")], /, *, set_: Set, state: Injected
) -> None:
    """Update a rate limit."""
    _run(state, lambda c: c.update_rate_limit(id, **parse_set_pairs(set_)))


@rate_limit_app.command(name="delete")
def rate_limit_delete(
    id: Annotated[int, Parameter(help="Rate limit ID")], /, *, yes: Yes = False, state: Injected
) -> None:
    """Delete a rate limit (prompts for confirmation)."""
    _delete(state, f"rate limit {id}", yes, lambda c: c.delete_rate_limit(id))


# --- access-list ------------------------------------------------------------


@access_list_app.command(name="list")
def access_list_list(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, state: Injected
) -> None:
    """List access lists (managed and custom)."""
    _run(state, lambda c: c.list_access_lists(zone_id))


@access_list_app.command(name="get")
def access_list_get(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")],
    id: Annotated[int, Parameter(help="Access list ID")],
    /,
    *,
    state: Injected,
) -> None:
    """Get an access list."""
    _run(state, lambda c: c.get_access_list(zone_id, id), _ACCESS_COLS)


@access_list_app.command(
    name="create",
    help_epilogue=examples(
        "bunnycdn shield access-list create 7 --set name=office \\",
        "  --set description='Office IPs'",
    ),
)
def access_list_create(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, set_: Set, state: Injected
) -> None:
    """Create a custom access list."""
    _run(state, lambda c: c.create_access_list(zone_id, **parse_set_pairs(set_)))


@access_list_app.command(
    name="update",
    help_epilogue=examples(
        "bunnycdn shield access-list update 7 31 --set name=office-vpn",
    ),
)
def access_list_update(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")],
    id: Annotated[int, Parameter(help="Access list ID")],
    /,
    *,
    set_: Set,
    state: Injected,
) -> None:
    """Update a custom access list."""
    _run(state, lambda c: c.update_access_list(zone_id, id, **parse_set_pairs(set_)))


@access_list_app.command(
    name="configure",
    help_epilogue=examples(
        "bunnycdn shield access-list configure 7 31 --set isEnabled=true",
        "bunnycdn shield access-list configure 7 31 --set action=1",
    ),
)
def access_list_configure(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")],
    id: Annotated[int, Parameter(help="Access list configuration ID")],
    /,
    *,
    set_: Set,
    state: Injected,
) -> None:
    """Update an access list's configuration (isEnabled, action)."""
    _run(state, lambda c: c.update_access_list_configuration(zone_id, id, **parse_set_pairs(set_)))


@access_list_app.command(name="delete")
def access_list_delete(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")],
    id: Annotated[int, Parameter(help="Access list ID")],
    /,
    *,
    yes: Yes = False,
    state: Injected,
) -> None:
    """Delete a custom access list (prompts for confirmation)."""
    _delete(state, f"access list {id}", yes, lambda c: c.delete_access_list(zone_id, id))


# --- bot-detection ----------------------------------------------------------


@bot_app.command(name="get")
def bot_get(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, state: Injected
) -> None:
    """Get bot detection configuration."""
    _run(state, lambda c: c.get_bot_detection(zone_id))


@bot_app.command(
    name="update",
    help_epilogue=examples(
        "bunnycdn shield bot-detection update 7 --set executionMode=1",
    ),
)
def bot_update(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, set_: Set, state: Injected
) -> None:
    """Update bot detection configuration."""
    _run(state, lambda c: c.update_bot_detection(zone_id, **parse_set_pairs(set_)))


# --- event-log / metrics ----------------------------------------------------


@event_log_app.command(
    name="get",
    help_epilogue=examples(
        "bunnycdn shield event-log get 7 today _",
        "bunnycdn shield event-log get 7 10-15-2026 _",
    ),
)
def event_log_get(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")],
    date: Annotated[str, Parameter(help=f"Day: {WHEN_FORMATS}, or MM-dd-yyyy")],
    continuation_token: Annotated[
        str, Parameter(help="Continuation token from the previous response (first page: try _)")
    ],
    /,
    *,
    state: Injected,
) -> None:
    """Get event logs for a date.

    DATE may also be the API's own MM-dd-yyyy. Pass the continuation token
    from the previous response to page on.
    """
    if not re.fullmatch(r"\d{2}-\d{2}-\d{4}", date):  # the API's own MM-dd-yyyy passes through
        date = when(date, hint="DATE").strftime("%m-%d-%Y")
    _run(
        state,
        lambda c: c.get_event_logs(zone_id, date, continuation_token),
        raw=True,
        sort_keys=False,
    )


@event_log_app.command(
    name="search",
    help_epilogue=examples(
        "bunnycdn shield event-log search 7 --set query=blocked",
        "bunnycdn shield event-log search 7 --set pageSize=50 --set page=1",
    ),
)
def event_log_search(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, set_: Set, state: Injected
) -> None:
    """Search event logs.

    Body fields include query, page, pageSize, groupBy and buckets. `from`
    and `to` are passed through unchanged; the API does not document their
    units.
    """
    _run(
        state,
        lambda c: c.search_event_logs(zone_id, **parse_set_pairs(set_)),
        raw=True,
        sort_keys=False,
    )


@shield_app.command(name="metrics")
def metrics(
    zone_id: Annotated[int, Parameter(help="Shield zone ID")], /, *, state: Injected
) -> None:
    """Show the metrics overview for a Shield zone."""
    _run(state, lambda c: c.get_metrics_overview(zone_id), sort_keys=False)
