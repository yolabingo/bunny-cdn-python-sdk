"""Machine-readable description of the CLI (``bunnycdn schema``), built on cyclopts's public API."""

from __future__ import annotations

from enum import Enum
from types import UnionType
from typing import TYPE_CHECKING, Any, Union, get_args, get_origin

if TYPE_CHECKING:
    from cyclopts import App, Argument

SCHEMA_VERSION = 1  # same shape as the Typer-era schema; choices now list the accepted spellings


def _jsonable(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if value is None or isinstance(value, str | int | float | bool):
        return value
    if isinstance(value, list | tuple):
        return [_jsonable(v) for v in value]
    return str(value)


def _param(arg: Argument) -> dict[str, Any]:
    hint = arg.hint
    if get_origin(hint) in {Union, UnionType}:  # X | None -> X
        hint = next(a for a in get_args(hint) if a is not type(None))
    multiple = get_origin(hint) in {list, tuple}
    item = get_args(hint)[0] if multiple else hint
    choices = [_jsonable(c) for c in arg.get_choices() or ()]  # enums and Literals
    type_name = "choice" if choices else getattr(item, "__name__", str(item))
    is_option = not arg.is_positional_only()
    default = arg.field_info.default
    return {
        "name": next((n for n in arg.names if n.startswith("--")), arg.names[0])
        if is_option
        else arg.names[0].lower(),
        "kind": "option" if is_option else "argument",
        "type": {"bool": "boolean"}.get(type_name, type_name),
        "required": arg.required,
        "multiple": multiple,
        "is_flag": arg.is_flag(),
        "default": None if arg.required or default is arg.field_info.empty else _jsonable(default),
        "envvar": next(iter(arg.parameter.env_var or ()), None),
        "choices": choices or None,
        "help": arg.parameter.help,
    }


def _params(app: App) -> list[dict[str, Any]]:
    args = app.assemble_argument_collection(parse_docstring=True)
    return [_param(a) for a in args if a.show and a.parameter.parse is not False]


def _leaves(app: App, path: str) -> list[dict[str, Any]]:
    subs = {
        name: sub
        for name, sub in sorted(app.resolved_commands().items())
        if sub.show and not name.startswith("-")  # skip the built-in --help/--version
    }
    if not subs:
        return [
            {"command": path, "help": (app.help or "").split("\n", 1)[0], "params": _params(app)}
        ]
    return [leaf for name, sub in subs.items() for leaf in _leaves(sub, f"{path} {name}")]


def build_schema(core_app: App, version: str) -> dict[str, Any]:
    """Describe ``core_app``: global options (from its meta app) plus one entry per command."""
    name = core_app.name[0]
    return {
        "schema_version": SCHEMA_VERSION,
        "name": name,
        "version": version,
        "usage": f"{name} [GLOBAL OPTIONS] COMMAND [ARGS]...",
        "global_options": _params(core_app.meta),
        "commands": _leaves(core_app, name),
    }
