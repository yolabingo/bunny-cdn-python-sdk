"""A small stand-in for ``typer.testing.CliRunner``: cyclopts ships no test runner.

``CliRunner(env=...).invoke(app, args, input=...)`` calls the app in-process with stdin, stdout
and stderr captured and the env vars set, and returns a ``Result`` with ``exit_code``,
``output`` (stdout and stderr interleaved), ``stdout``, ``stderr`` and ``stdout_bytes``.
"""

from __future__ import annotations

import io
import os
import sys
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any
from unittest import mock

if TYPE_CHECKING:
    from collections.abc import Sequence

    from cyclopts import App


@dataclass
class Result:
    exit_code: int
    stdout_bytes: bytes
    stderr: str
    output: str
    exception: BaseException | None = None

    @property
    def stdout(self) -> str:
        return self.stdout_bytes.decode()


class _TeeBytes(io.BytesIO):
    """A byte buffer that also copies its writes (text or ``sys.stdout.buffer``) to ``shared``."""

    def __init__(self, shared: io.StringIO) -> None:
        super().__init__()
        self._shared = shared

    def write(self, b: Any, /) -> int:
        self._shared.write(bytes(b).decode("utf-8", errors="replace"))
        return super().write(b)


def _stream(shared: io.StringIO) -> tuple[io.TextIOWrapper, _TeeBytes]:
    raw = _TeeBytes(shared)
    return io.TextIOWrapper(raw, encoding="utf-8", write_through=True), raw


class CliRunner:
    def __init__(self, env: dict[str, str] | None = None) -> None:
        self.env = env or {}

    def invoke(
        self,
        app: App,
        args: Sequence[str],
        input: str = "",  # noqa: A002 - mirrors Click's CliRunner API
        env: dict[str, str] | None = None,
    ) -> Result:
        shared = io.StringIO()
        (out, out_raw), (err, err_raw) = _stream(shared), _stream(shared)
        code: Any = 0
        exc: BaseException | None = None
        with (
            mock.patch.dict(os.environ, {**self.env, **(env or {})}),
            mock.patch.object(sys, "stdout", out),
            mock.patch.object(sys, "stderr", err),
            mock.patch.object(sys, "stdin", io.StringIO(input or "")),
        ):
            try:
                app(list(args))
            except SystemExit as e:
                code = e.code
            except Exception as e:  # noqa: BLE001 - like Click's runner: report, exit 1
                code, exc = 1, e
        code = 0 if code is None else code if isinstance(code, int) else 1
        return Result(code, out_raw.getvalue(), err_raw.getvalue().decode(), shared.getvalue(), exc)
