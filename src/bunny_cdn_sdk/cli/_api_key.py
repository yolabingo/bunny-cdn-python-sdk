"""Scoped API key CLI sub-app."""

from __future__ import annotations

from datetime import timedelta
from typing import Annotated, Any

from cyclopts import App, Parameter

from bunny_cdn_sdk import core
from bunny_cdn_sdk.cli import _options
from bunny_cdn_sdk.cli._options import (
    _RELATIVE,
    _UNITS,
    UsageError,
    Yes,
    examples,
    when,
)
from bunny_cdn_sdk.cli._output import (
    Injected,
    api_client,
    confirm,
    echo,
    output_result,
    sdk_errors,
)
from bunny_cdn_sdk.core import scoped_api_key_name

api_key_app = App(
    name="api-key",
    help="Manage scoped API keys (keys limited to permissions, resources, IPs and an expiry).",
)

_COLUMNS = ["Id", "Name", "Expiry", "GlobalAllow", "Permissions", "Resources", "ValidIps"]

Permission = Annotated[
    tuple[str, ...] | None,
    Parameter(
        name=("--permission", "-p"),
        help="Permission to grant, e.g. PullZone.Read (repeatable); "
        "see `bunnycdn api-key permissions`",
        show_default=False,
    ),
]
Resource = Annotated[
    tuple[str, ...] | None,
    Parameter(
        name="--resource",
        help="TYPE=ID[,ID...] or TYPE=* for all of that type (repeatable). TYPE is the "
        "permission's prefix (PullZone for PullZone.Read); each permission needs its type "
        "listed here. TYPE= (empty) denies the type",
        show_default=False,
    ),
]
Ip = Annotated[
    tuple[str, ...] | None,
    Parameter(
        name="--ip",
        help="IP address or CIDR range allowed to use the key (repeatable); default any IP",
        show_default=False,
    ),
]
Expires = Annotated[
    str | None,
    Parameter(
        help="When the key stops working: YYYY-MM-DD, an ISO timestamp (UTC), or from now: "
        "24h, 90d, 2w; default never",
        show_default=False,
    ),
]
Description = Annotated[str | None, Parameter(help="Description", show_default=False)]
NAME_RULE = "a-z, 0-9 and -, starting with a letter or digit"
AppendNameHash = Annotated[
    bool,
    Parameter(
        negative="--no-append-name-hash",
        help="Append - and 8 random a-z0-9 characters to --name, so it's unique "
        "(ci becomes e.g. ci-k35nw2za)",
    ),
]


def _key_name(name: str, append_hash: bool) -> str:
    """The name to send, or a usage error (exit 2) for a bad --name."""
    try:
        return scoped_api_key_name(name, append_hash=append_hash)
    except ValueError as exc:
        raise UsageError(str(exc), "--name") from None


def _resources(pairs: tuple[str, ...]) -> dict[str, list[str]]:
    """Parse ``--resource TYPE=ID,ID`` pairs; a type given twice collects both lists."""
    out: dict[str, list[str]] = {}
    for pair in pairs:
        kind, sep, ids = pair.partition("=")
        if not sep or not kind.strip():
            msg = f"can't read {pair!r}; use TYPE=ID[,ID...] or TYPE=*"
            raise UsageError(msg, "--resource")
        out.setdefault(kind.strip(), []).extend(i.strip() for i in ids.split(",") if i.strip())
    return out


def _expiry(value: str) -> str:
    """``90d`` means 90 days from now (not ago); anything else as ``when``. ISO, UTC."""
    if m := _RELATIVE.match(value.strip().lower()):
        try:
            at = _options.utcnow() + timedelta(**{_UNITS[m[2]]: int(m[1])})
        except OverflowError:
            msg = f"{value!r} is too far in the future"
            raise UsageError(msg, "--expires") from None
    else:
        at = when(value, hint="--expires")
    if at <= _options.utcnow():  # module lookup, so tests can pin the clock
        msg = f"{value!r} is not in the future"
        raise UsageError(msg, "--expires")
    return at.strftime("%Y-%m-%dT%H:%M:%SZ")


def _fields(
    description: str | None,
    permission: tuple[str, ...] | None,
    resource: tuple[str, ...] | None,
    ip: tuple[str, ...] | None,
    expires: str | None,
) -> dict[str, Any]:
    """Request fields for the options that were given; the rest are left out."""
    fields: dict[str, Any] = {}
    if description is not None:
        fields["Description"] = description
    if permission is not None:
        fields["Permissions"] = list(permission)
    if resource is not None:
        fields["Resources"] = _resources(resource)
    if ip is not None:
        fields["ValidIps"] = list(ip)
    if expires is not None:
        fields["Expiry"] = _expiry(expires)
    return fields


def _warn_unscoped(permissions: tuple[str, ...], resources: dict[str, list[str]]) -> None:
    """Warn about permissions whose resource type has no --resource: Bunny won't apply them."""
    types = {kind.lower() for kind, ids in resources.items() if ids}
    for perm in permissions:
        kind = perm.partition(".")[0]
        if kind.lower() not in types:
            echo(
                f"Warning: {perm} has no --resource {kind}=ID or {kind}=*, "
                "so the key won't be able to use it.",
                err=True,
            )


def _show_new_key(result: Any, name: str, json_mode: bool) -> None:
    output_result({**result, "Name": name}, columns=["Id", "Name", "Key"], json_mode=json_mode)
    if not json_mode:
        echo("Store the key now: Bunny shows it only once.", err=True)


@api_key_app.command(name="list")
def list_api_keys(*, state: Injected) -> None:
    """List all scoped API keys (never the secrets)."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        output_result(
            list(client.iter_scoped_api_keys()), columns=_COLUMNS, json_mode=state.json_output
        )


@api_key_app.command(name="get")
def get_api_key(
    id: Annotated[str, Parameter(help="Scoped API key ID")], /, *, state: Injected
) -> None:
    """Get a scoped API key's settings (never the secret)."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        output_result(client.get_scoped_api_key(id), columns=_COLUMNS, json_mode=state.json_output)


@api_key_app.command(name="permissions")
def list_permissions(*, state: Injected) -> None:
    """List the resource types and permissions you can grant.

    Use the resource types with --resource and the permissions with --permission.
    WildcardOnly permissions work only with TYPE=* (specific IDs don't grant them).
    """
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        data = client.get_scoped_api_key_permissions()
        if state.json_output:
            output_result(data, json_mode=True)
            return
        rows = [
            {"Resource type": kind, "Permission": name, "WildcardOnly": info.get("WildcardOnly")}
            for kind, spec in data.items()
            for name, info in (spec.get("Permissions") or {}).items()
        ]
        output_result(rows, columns=["Resource type", "Permission", "WildcardOnly"])


@api_key_app.command(
    name="create",
    help_epilogue=examples(
        "bunnycdn api-key permissions                     # what you can grant",
        "bunnycdn api-key create --name ci-purge -p PullZone.Read -p PullZone.Purge \\\n"
        "      --resource PullZone=123456 --ip 203.0.113.0/24 --expires 90d",
        "bunnycdn api-key create --name stats -p PullZone.Statistics --resource 'PullZone=*'",
        "bunnycdn --output-format json api-key create --name admin-2 --global-allow",
    ),
)
def create_api_key(
    *,
    name: Annotated[str, Parameter(help=f"Key name, unique on the account: {NAME_RULE}")],
    append_name_hash: AppendNameHash = True,
    permission: Permission = None,
    resource: Resource = None,
    ip: Ip = None,
    expires: Expires = None,
    description: Description = None,
    global_allow: Annotated[
        bool,
        Parameter(help="Full admin on every resource, like the account key; no -p/--resource"),
    ] = False,
    state: Injected,
) -> None:
    """Create a scoped API key and print its secret (shown only once).

    Keys can't be edited later: use `copy` to make a changed key, then `delete` the old one.
    """
    if global_allow and (permission or resource):
        msg = "--global-allow grants everything; leave out --permission and --resource"
        raise UsageError(msg, "--global-allow")
    key_name = _key_name(name, append_name_hash)
    with sdk_errors():
        fields = _fields(description, permission, resource, ip, expires)
        if global_allow:
            fields["GlobalAllow"] = True
        _warn_unscoped(permission or (), fields.get("Resources", {}))
        client = api_client(state, core.CoreClient)
        result = client.create_scoped_api_key(Name=key_name, append_name_hash=False, **fields)
        _show_new_key(result, key_name, state.json_output)


@api_key_app.command(
    name="copy",
    help_epilogue=examples(
        "bunnycdn api-key copy KEY_ID --name ci-purge-2 --expires 180d",
        "bunnycdn api-key copy KEY_ID --name ci-purge-3 --resource PullZone=123456,789",
        "bunnycdn api-key copy KEY_ID --name ci-purge-4 --any-ip",
    ),
)
def copy_api_key(
    id: Annotated[str, Parameter(help="ID of the key to copy")],
    /,
    *,
    name: Annotated[
        str, Parameter(help=f"Name for the new key, unique on the account: {NAME_RULE}")
    ],
    append_name_hash: AppendNameHash = True,
    permission: Permission = None,
    resource: Resource = None,
    ip: Ip = None,
    expires: Expires = None,
    description: Description = None,
    any_ip: Annotated[
        bool, Parameter(help="Drop the source key's IP restrictions (allow any IP)")
    ] = False,
    state: Injected,
) -> None:
    """Make a new key from an existing one and print its secret (shown only once).

    Options you leave out are taken from the source key. --permission and --ip replace the
    source's lists; --resource replaces only the resource types you name. The source key
    keeps working until you delete it.
    """
    if any_ip and ip:
        msg = "--any-ip allows every IP; leave out --ip"
        raise UsageError(msg, "--any-ip")
    key_name = _key_name(name, append_name_hash)
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        fields = _fields(description, permission, resource, ip, expires)
        if any_ip:
            fields["ValidIps"] = []
        result = client.copy_scoped_api_key(id, Name=key_name, append_name_hash=False, **fields)
        _show_new_key(result, key_name, state.json_output)


@api_key_app.command(name="delete")
def delete_api_key(
    id: Annotated[str, Parameter(help="Scoped API key ID")], /, *, yes: Yes = False, state: Injected
) -> None:
    """Delete a scoped API key (prompts for confirmation)."""
    with sdk_errors():
        client = api_client(state, core.CoreClient)
        name = client.get_scoped_api_key(id).get("Name", "")
        if not yes:
            confirm(f"Delete scoped API key {id} ({name})?")
        client.delete_scoped_api_key(id)
        echo(
            f"Deleted scoped API key {id} ({name}). Some services may accept it for a few minutes."
        )
