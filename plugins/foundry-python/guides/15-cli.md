# Guide 15: Command-Line Tools — Built for People and Agents

## Scope

Building a command-line tool: one command with subcommands, in the shape of `git` or `gh`. Command
layout, what goes to stdout and what goes to stderr, machine-readable output, exit codes, settings
and stored credentials, packaging, and testing.

**Typer is the default.** It builds options and arguments from type hints, so a command's signature
is its interface. It is built from Click's code — since Typer 0.26.0 it carries its own copy rather
than installing Click — so the context object, `CliRunner`, and `ctx.call_on_close` used below are
Click's design under Typer's names. Use `argparse` only where the tool must have no dependencies
outside the standard library.

**Declare options with `Annotated`.** `Annotated[int, typer.Option(min=1)]` is a standard Python way
of attaching extra information to a type hint: the type stays `int`, and Typer reads the
`typer.Option(...)` beside it. The default goes back to being an ordinary Python default:

```python
# Older style — the default is a typer.Option object, not 25
def search(limit: int = typer.Option(25, min=1)) -> None: ...

# Annotated style — the default is 25, and the Typer details sit beside the type
def search(limit: Annotated[int, typer.Option(min=1)] = 25) -> None: ...
```

In the older style, a test that calls `search()` directly gets a `typer.Option` object as `limit`,
not `25`. In the `Annotated` style the function behaves like any other Python function when called
without the command line. An `Annotated` type can also be named once and reused, which the examples
below do for `--json`.

**The rule that shapes everything below: an agent is a first-class user.** A person can read around
a stray progress message or guess what a vague failure meant. An agent parsing the output cannot.
Every rule here exists so a calling program gets data it can parse and a failure it can tell apart
from the others — without making the tool worse for a person at a terminal.

---

## The Shape

**A command is a thin layer over a service.** It turns options into a command model, calls the
service, and renders the result. It holds no business logic, so the same service is reachable from a
test, a worker, or a web endpoint without going through the command line — see
[06-command-pattern.md](06-command-pattern.md).

Group by domain, as everywhere else. Each domain carries a `cli.py` holding its subcommands, and one
root module assembles them:

```
src/ops/
    cli.py                  # root: the Typer app, global options, the composition root
    output.py               # rendering and exit codes — the only module that writes results
    settings.py
    mail/
        client.py           # MailClient Protocol
        client_http.py      # HttpMailClient
        service.py
        cli.py              # `ops mail …` subcommands
    tracker/
        client.py
        client_graphql.py
        service.py
        cli.py              # `ops tracker …` subcommands
```

```python
# src/ops/cli.py
import typer

from ops.mail.cli import mail_app
from ops.tracker.cli import tracker_app

app = typer.Typer(no_args_is_help=True)
app.add_typer(mail_app, name="mail")
app.add_typer(tracker_app, name="tracker")
```

That gives `ops mail search …` and `ops tracker item create …`. Name subcommands **noun, then
verb**: the noun groups what the tool can act on, so `ops tracker --help` lists every action on the
tracker in one place.

---

## stdout Is for Data; stderr Is for Everything Else

| Stream | Carries | Never carries |
|---|---|---|
| stdout | The result — the thing the caller asked for | Progress, warnings, log lines, "Done!" |
| stderr | Errors, warnings, progress, log output | The result |

This is what makes `ops mail search --json | jq …` work. One "Fetching…" line on stdout and the
caller's JSON parser fails.

**Logging goes to stderr.** Configure the root handler once, at the entry point:

```python
import logging
import sys

logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
```

A `--verbose` option lowers the level. It never moves log output to stdout.

**`print()` stays banned** (L1-16). Results go through `typer.echo()`, which writes to stdout, and
`typer.echo(..., err=True)`, which writes to stderr. ruff's `T20` rules flag `print` and `pprint` but
not `typer.echo`, so the tool needs no `per-file-ignores` exemption — and a forgotten debug `print`
is still caught by the gate. Keep every `typer.echo` call in `output.py`, so one module decides what
a result looks like.

---

## Machine-Readable Output

Every command that returns data takes `--json`. Without it, the output is for a person: a table, a
summary. With it, the output is one JSON document on stdout, and nothing else.

```python
# src/ops/output.py
import json
from typing import Annotated, Any

import typer
from pydantic import BaseModel

JsonFlag = Annotated[bool, typer.Option("--json", help="Print one JSON document instead of a table.")]


def emit(result: BaseModel | list[BaseModel], *, as_json: bool, human: str) -> None:
    """Write a command's result to stdout. The only place results are written."""
    if as_json:
        typer.echo(json.dumps(_to_jsonable(result)))
        return
    typer.echo(human)


def _to_jsonable(result: BaseModel | list[BaseModel]) -> Any:
    if isinstance(result, list):
        return [item.model_dump(mode="json") for item in result]
    return result.model_dump(mode="json")
```

```python
# src/ops/mail/cli.py
from typing import Annotated

import typer

from ops.output import JsonFlag, emit

mail_app = typer.Typer(no_args_is_help=True)

DEFAULT_LIMIT = 25
MAX_LIMIT = 500


@mail_app.command("search")
def search(
    ctx: typer.Context,
    query: str,
    limit: Annotated[int, typer.Option(min=1, max=MAX_LIMIT)] = DEFAULT_LIMIT,
    as_json: JsonFlag = False,
) -> None:
    """Search mail. Prints matching messages, newest first."""
    services = ctx.obj
    messages = services.mail.search(query, limit=limit)
    emit(messages, as_json=as_json, human=_table(messages))
```

`JsonFlag` is declared once in `output.py`, so every command spells `--json` the same way and shows
the same help text. `query: str` needs no `Annotated` at all — a parameter with no default is a
required positional argument.

Four rules:

- **`--json` is asked for, never guessed.** Do not switch format by checking whether stdout is a
  terminal. The same command must produce the same output whether a person or an agent runs it, or a
  test that passes in a terminal fails in CI.
- **The JSON shape is a public interface.** A field an agent reads is a field you cannot rename
  without breaking that agent. Build it from a Pydantic model, so the shape is declared in one place
  and a change shows up in review.
- **Bound every list.** A `--limit` with a default and a maximum, as above. An agent that asks for
  everything should get a clear limit, not a hung process.
- **`model_dump(mode="json")`, not `json.dumps` on a raw model.** It turns `Decimal`, `datetime`, and
  `UUID` into JSON-safe values. A money amount comes out as a string, which keeps it exact (L0-13).

---

## Exit Codes

The exit code is how a calling program learns *what kind* of failure happened, without parsing a
message. Declare them once:

```python
# src/ops/output.py
from enum import IntEnum


class ExitCode(IntEnum):
    OK = 0
    FAILURE = 1          # unexpected — a bug, or a failure nothing below names
    USAGE = 2            # bad arguments; Typer already uses 2 for its own usage errors
    NOT_FOUND = 3
    AUTH_REQUIRED = 4    # no stored credential, or it was revoked — run `ops auth login`
    UNAVAILABLE = 5      # the service could not be reached; worth retrying later
    REJECTED = 6         # the service refused the request; retrying will not help
```

Map domain exceptions to codes **in one place**, the same way guide 13 translates HTTP errors in one
place. Give guide 13's per-service exceptions two shared parents — `IntegrationUnavailableError` for
"could not reach it" and `IntegrationRejectedError` for "it said no" — so one mapping covers every
service the tool talks to:

```python
# src/ops/output.py
import json

import typer

from ops.auth.exceptions import AuthRequiredError
from ops.integrations.exceptions import IntegrationRejectedError, IntegrationUnavailableError
from ops.shared.exceptions import NotFoundError

EXIT_CODE_FOR: dict[type[Exception], ExitCode] = {
    NotFoundError: ExitCode.NOT_FOUND,
    AuthRequiredError: ExitCode.AUTH_REQUIRED,
    IntegrationUnavailableError: ExitCode.UNAVAILABLE,
    IntegrationRejectedError: ExitCode.REJECTED,
}


def fail(exc: Exception, *, as_json: bool) -> typer.Exit:
    """Report a known failure on stderr and return the Exit to raise."""
    code = next(
        (code for kind, code in EXIT_CODE_FOR.items() if isinstance(exc, kind)),
        ExitCode.FAILURE,
    )
    if as_json:
        body = {"error": {"code": code.name.lower(), "message": str(exc)}}
        typer.echo(json.dumps(body), err=True)
    else:
        typer.echo(f"error: {exc}", err=True)
    return typer.Exit(code=code)
```

```python
@mail_app.command("get")
def get(ctx: typer.Context, message_id: str, as_json: JsonFlag = False) -> None:
    """Show one message."""
    try:
        message = ctx.obj.mail.get(message_id)
    except (NotFoundError, AuthRequiredError, IntegrationUnavailableError,
            IntegrationRejectedError) as exc:
        raise fail(exc, as_json=as_json) from exc
    emit(message, as_json=as_json, human=_detail(message))
```

Catch only the named exceptions. An unexpected exception should still crash with a traceback and
exit code 1 — that is a bug report, and hiding it behind a tidy message hides the bug (L0-03).

Document the codes in the root command's help text, so an agent can read them with `ops --help`.

---

## No Prompts an Agent Cannot Answer

An agent cannot type "y". A command that stops to ask a question hangs the agent until it times out.

- **Every input has an option.** Interactive prompts are a convenience on top, never the only way in.
- **Destructive commands take `--yes`.** Without it, ask — but only when stdin is a terminal. When it
  is not, refuse with `ExitCode.USAGE` and say that `--yes` is required.
- **Commands that change something take `--dry-run`.** It reports what would change and changes
  nothing. An agent can check its plan before it acts.

```python
import sys

import typer

from ops.output import ExitCode


def confirm_or_refuse(question: str, *, yes: bool) -> None:
    if yes:
        return
    if not sys.stdin.isatty():
        typer.echo("error: refusing to continue without --yes", err=True)
        raise typer.Exit(code=ExitCode.USAGE)
    typer.confirm(question, abort=True)
```

---

## Wiring: One Composition Root per Run

A run of the tool is one process, so the composition root from [05-di-ioc.md](05-di-ioc.md) runs
once, in the root callback, and every subcommand reads what it built from the Typer context.

```python
# src/ops/cli.py
from dataclasses import dataclass
from typing import Annotated

import httpx
import typer

from ops.mail.client_http import HttpMailClient
from ops.mail.service import MailService
from ops.settings import get_settings
from ops.tracker.client_graphql import GraphqlTrackerClient
from ops.tracker.service import TrackerService

CONNECT_TIMEOUT_SECONDS = 5.0
READ_TIMEOUT_SECONDS = 30.0


@dataclass(frozen=True)
class Services:
    mail: MailService
    tracker: TrackerService


def build_services(http: httpx.Client) -> Services:
    """The only place that names concrete classes."""
    settings = get_settings()
    return Services(
        mail=MailService(HttpMailClient(http, settings.mail_base_url)),
        tracker=TrackerService(GraphqlTrackerClient(http, settings.tracker_url)),
    )


@app.callback()
def main(
    ctx: typer.Context,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Operations tooling. Exit codes: 0 ok, 2 usage, 3 not found, 4 auth required,
    5 unavailable (retry later), 6 rejected (do not retry), 1 anything else."""
    configure_logging(verbose)
    if ctx.obj is not None:          # a test supplied its own Services
        return
    http = httpx.Client(
        timeout=httpx.Timeout(
            connect=CONNECT_TIMEOUT_SECONDS,
            read=READ_TIMEOUT_SECONDS,
            write=READ_TIMEOUT_SECONDS,
            pool=CONNECT_TIMEOUT_SECONDS,
        ),
    )
    ctx.call_on_close(http.close)
    ctx.obj = build_services(http)
```

Three things to notice:

- **The CLI is synchronous, so the client is `httpx.Client`**, not `AsyncClient`. Guide 13's rules
  are unchanged: one client per process, all four timeouts set, errors translated inside the client.
  Do not wrap async code in `asyncio.run()` to share it — see
  [13-http-clients.md](13-http-clients.md#sync-contexts).
- **`ctx.call_on_close(http.close)`** closes the client when the command finishes, however it
  finishes (L0-16).
- **`if ctx.obj is not None: return`** is the seam for tests. A test passes its own `Services`
  holding fakes, and the callback leaves it alone.

**Declare the exceptions.** L1-25 requires `async def` for I/O unless a documented reason says
otherwise, and a command-line tool is one of the reasons it names. Record it once in the project's
`## Python Standards` scope table rather than at each function:

```markdown
| CLI | [`src/ops/`] | [L0, L1, L2] | [L1-25: a synchronous command-line tool; one process per run, so async gains nothing] |
```

A small tool may also need an exception to L0-07, which asks for a log line at the start, end and
failure of each operation. It can make sense where one person runs the tool and sees the result at
once. A tool that runs unattended, on a schedule or for an agent, should keep its logs. The
exception covers the log lines only: keeping secrets and personal data out of logs still applies.
Add it to the same cell, with its reason:

```markdown
| CLI | [`src/ops/`] | [L0, L1, L2] | [L1-25: a synchronous command-line tool; one process per run, so async gains nothing. L0-07, log lines only: one person runs it and sees the result at once] |
```

---

## Settings and Secrets

Settings come from `BaseSettings`, exactly as in [09-api-fastapi.md](09-api-fastapi.md): required
fields have no default, so a missing value fails at startup with a clear message. Give the tool an
environment prefix so its variables cannot collide with another tool's:

```python
# src/ops/settings.py
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    tracker_url: str
    tracker_token: str
    mail_base_url: str = "https://mail.example.com"

    model_config = SettingsConfigDict(env_prefix="OPS_", env_file=".env")


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

**A secret is never a command-line option.** Arguments are visible to every other process on the
machine through the process list, and they are saved in shell history. Secrets come from the
environment, a `.env` file that is gitignored, or the stored credential below (L0-01).

---

## Stored Credentials (OAuth)

Some services sign in through a browser once and hand back a token the tool keeps and refreshes. The
tool has to store that token somewhere between runs.

| Rule | Why |
|---|---|
| A separate `ops auth login` command runs the browser sign-in | Every other command stays non-interactive; an agent never meets a browser |
| Store the token in the user's config directory, never the project directory | A token inside a repository is one careless commit away from its history |
| Create the file with permissions `0600` — owner read and write only | Other accounts on the machine cannot read it |
| Write a refreshed token to a temporary file, then rename it into place | A crash halfway through a write cannot leave a corrupt token |
| Give each write its own temporary file | With a shared name, two saves at once can leave an empty token file |
| `ops auth status` reports whether a token exists and which account it is for — never the token | The status command is safe to paste into a bug report |
| Ask for the narrowest scope the commands need | A read-only scope unless a command writes (L0-17) |
| A missing or revoked token raises `AuthRequiredError` | The caller gets exit code 4 and knows to run `ops auth login` |

```python
# src/ops/auth/store.py
import contextlib
import json
import os
import tempfile
from pathlib import Path

from platformdirs import user_config_path

APP_NAME = "ops"


class FileTokenStore:
    """Keeps one service's OAuth token in the user's config directory."""

    def __init__(self, service: str, directory: Path | None = None) -> None:
        self._path = (directory or user_config_path(APP_NAME)) / f"{service}-token.json"

    def load(self) -> dict[str, str] | None:
        if not self._path.exists():
            return None
        return json.loads(self._path.read_text(encoding="utf-8"))

    def save(self, token: dict[str, str]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        # A new file with a name nobody else is using, readable only by its owner (0600).
        descriptor, name = tempfile.mkstemp(
            dir=self._path.parent, prefix=f"{self._path.name}.", suffix=".tmp"
        )
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                json.dump(token, handle)
                handle.flush()
                os.fsync(handle.fileno())    # on a Mac, see "Saving a File Safely"
            temporary.replace(self._path)
        finally:
            # Gone already after a rename. An error here must not hide the one that got us here.
            with contextlib.suppress(OSError):
                temporary.unlink()
```

`tempfile.mkstemp` creates the file with owner-only permissions from the start. Writing it first and
calling `chmod` afterwards leaves a moment where anyone could read it.

**Escalate to the operating system's keychain** (the `keyring` package) when more than one person
signs in on the same machine account, or a security policy requires it. Put the store behind a
`TokenStore` Protocol from the start, so that change touches the composition root and nothing else.

---

## Saving a File Safely

This applies to any file the tool rewrites, not only a token. Write a temporary file in the same
folder, then rename it over the real one, and check these:

- **Give each save its own temporary name** (`tempfile.mkstemp`). Two runs sharing `data.json.tmp`
  write into each other's file.
- **Wait for the disk before the rename:** `flush()`, then `os.fsync()`. On macOS, `fsync` hands the
  data to the drive, which may still hold it in its own memory. The call that waits for the drive is
  `fcntl.F_FULLFSYNC`:

  ```python
  def wait_for_disk(descriptor: int) -> None:
      os.fsync(descriptor)
      if sys.platform == "darwin":    # import `fcntl` under the same test: Windows has none
          fcntl.fcntl(descriptor, fcntl.F_FULLFSYNC)
  ```

  A drive that does not support the call raises `OSError`. Decide whether that fails the save.
- **Keep what the person set.** The rename puts a new file in place, so copy the old file's
  permissions onto the temporary one (`shutil.copymode`), and `resolve()` the path first so that a
  symbolic link stays a link. A token file is the exception on permissions: it stays owner-only.
- **Do not let a cleanup error hide the first one.** Removing the temporary file after a failure can
  fail too. Suppress that error, so the caller sees why the save failed.

A unique name stops two saves from corrupting the file. It does not stop the later one from
discarding the earlier one's change. If that matters, lock the file around the read and the write.

---

## Packaging

Declare the command in `pyproject.toml`, and installing the project puts it on the `PATH`:

```toml
[project.scripts]
ops = "ops.cli:app"
```

The value is `module:object` — the Typer app object itself is callable, so it can be the entry point
directly.

Add a version option, so a bug report can say which build it came from:

```python
from importlib.metadata import version


def _show_version(value: bool) -> None:
    if value:
        typer.echo(version("ops"))
        raise typer.Exit()


@app.callback()
def main(
    ctx: typer.Context,
    show_version: Annotated[
        bool, typer.Option("--version", callback=_show_version, is_eager=True)
    ] = False,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    ...                                  # the body shown under Wiring
```

`is_eager=True` makes `--version` run before anything else, so it works even when settings are
missing.

---

## Testing

**Most tests never touch the command line.** The services are tested with fakes, exactly as in
[13-http-clients.md](13-http-clients.md#testing) and [08-testing.md](08-testing.md). The command-line
tests check the layer this guide adds: option parsing, output format, exit codes.

```python
# tests/test_mail_cli.py
import json

from typer.testing import CliRunner

from ops.cli import Services, app
from ops.output import ExitCode
from tests.fakes import FakeMailService, FakeTrackerService

runner = CliRunner()


def test_search_json_is_one_document_on_stdout() -> None:
    services = Services(mail=FakeMailService(messages=[SAMPLE]), tracker=FakeTrackerService())

    result = runner.invoke(app, ["mail", "search", "invoice", "--json"], obj=services)

    assert result.exit_code == ExitCode.OK
    assert json.loads(result.stdout)[0]["id"] == SAMPLE.id
    assert result.stderr == ""


def test_get_missing_message_exits_not_found() -> None:
    services = Services(mail=FakeMailService(messages=[]), tracker=FakeTrackerService())

    result = runner.invoke(app, ["mail", "get", "missing", "--json"], obj=services)

    assert result.exit_code == ExitCode.NOT_FOUND
    assert result.stdout == ""
    assert json.loads(result.stderr)["error"]["code"] == "not_found"


def test_delete_without_yes_refuses_when_not_a_terminal() -> None:
    services = Services(mail=FakeMailService(messages=[SAMPLE]), tracker=FakeTrackerService())

    result = runner.invoke(app, ["mail", "delete", SAMPLE.id], obj=services)

    assert result.exit_code == ExitCode.USAGE
```

`obj=services` passes the fakes in as the context object, which is why the root callback checks
`ctx.obj` before building anything. `result.stdout` and `result.stderr` are kept apart; that was
checked against Typer 0.29.1, so pin at least that version in the lockfile.

Each named exit code gets a test that produces it (L0-18).

---

## Pitfalls

| Pitfall | Consequence |
|---|---|
| A progress or status line on stdout | Breaks every caller parsing the output |
| Switching to JSON when stdout is not a terminal | Output differs between a terminal and CI; tests pass locally and fail there |
| Renaming a JSON field | Breaks every agent and script that reads it |
| Exit code 1 for every failure | The caller cannot tell "retry later" from "fix your input" |
| Catching every exception to print a tidy message | Bugs hidden behind a message; no traceback to fix them from |
| A prompt with no option to answer it | An agent hangs until it times out |
| A secret as a command-line option | Visible in the process list and saved in shell history |
| An OAuth token stored in the project directory | One careless commit away from the repository history |
| Writing the token file, then `chmod` | A moment where the token is readable by anyone |
| One fixed temporary file name | Two saves at once write into the same file |
| Business logic inside the command function | Reachable only through the command line; tested only through `CliRunner` |
| A new `httpx.Client` per command call | No connection reuse — see [13-http-clients.md](13-http-clients.md) |
| A list command with no limit | Hangs, or floods the caller's context |
