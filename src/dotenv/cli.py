import json
import os
import shlex
import shutil
import sys
from typing import Any

if sys.platform == "win32":
    from subprocess import Popen

try:
    import click
except ImportError:
    sys.stderr.write(
        "It seems python-dotenv is not installed with cli option. \n"
        'Run pip install "python-dotenv[cli]" to fix this.'
    )
    sys.exit(1)

from .main import DotEnv, dotenv_values, set_key, unset_key
from .version import __version__


def _default_file():
    try:
        return os.path.join(os.getcwd(), ".env")
    except FileNotFoundError:
        return None


@click.group()
@click.option(
    "-f",
    "--file",
    default=_default_file(),
    type=click.Path(file_okay=True),
    help="Location of the .env file, defaults to .env file in current working directory.",
)
@click.option(
    "-q",
    "--quote",
    default="always",
    type=click.Choice(["always", "never", "auto"]),
    help="Whether to quote or not the variable values. Default mode is always. This does not affect parsing.",
)
@click.option(
    "-e",
    "--export",
    default=False,
    type=click.BOOL,
    help="Whether to write the dot file as an executable bash script.",
)
@click.version_option(version=__version__)
@click.pass_context
def cli(ctx: click.Context, file: Any, quote: Any, export: Any) -> None:
    """This script is used to set, get or unset values from a .env file."""
    if file is not None:
        file = os.path.expanduser(file)
    ctx.obj = {"QUOTE": quote, "EXPORT": export, "FILE": file}


def _read(ctx) -> dict:
    try:
        with open(ctx.obj["FILE"]) as stream:
            return dotenv_values(stream=stream)
    except OSError as exc:
        print(f"Error opening env file: {exc}", file=sys.stderr)
        sys.exit(2)


def _write(ctx, edit, message, *args):
    # edit is set_key or unset_key; message is formatted with what follows the
    # success flag in its result.
    try:
        success, *changed = edit(ctx.obj["FILE"], *args)
    except OSError as exc:
        print(f"Error writing env file: {exc}", file=sys.stderr)
        sys.exit(2)
    if not success:
        sys.exit(1)
    click.echo(message.format(*changed))


@cli.command(name="list")
@click.pass_context
@click.option(
    "--format",
    "output_format",
    default="simple",
    type=click.Choice(["simple", "json", "shell", "export"]),
    help="The format in which to display the list. Default format is simple, "
    "which displays name=value without quotes.",
)
def list_values(ctx: click.Context, output_format: str) -> None:
    """Display all the stored key/value."""
    values = _read(ctx)
    if output_format == "json":
        click.echo(json.dumps(values, indent=2, sort_keys=True))
        return
    prefix = "export " if output_format == "export" else ""
    for key, value in sorted(values.items()):
        if value is not None:
            if output_format in ("export", "shell"):
                value = shlex.quote(value)
            click.echo(f"{prefix}{key}={value}")


@cli.command(name="set")
@click.pass_context
@click.argument("key", required=True)
@click.argument("value", required=True)
def set_value(ctx: click.Context, key: Any, value: Any) -> None:
    """
    Store the given key/value.

    This doesn't follow symlinks, to avoid accidentally modifying a file at a
    potentially untrusted path.
    """
    _write(ctx, set_key, "{}={}", key, value, ctx.obj["QUOTE"], ctx.obj["EXPORT"])


@cli.command()
@click.pass_context
@click.argument("key", required=True)
def get(ctx: click.Context, key: Any) -> None:
    """Retrieve the value for the given key."""
    value = _read(ctx).get(key)
    if value is None:
        sys.exit(1)
    click.echo(value)


@cli.command()
@click.pass_context
@click.argument("key", required=True)
def unset(ctx: click.Context, key: Any) -> None:
    """
    Removes the given key.

    This doesn't follow symlinks, to avoid accidentally modifying a file at a
    potentially untrusted path.
    """
    _write(ctx, unset_key, "Successfully removed {}", key, ctx.obj["QUOTE"])


@cli.command(
    context_settings={
        "allow_extra_args": True,
        "allow_interspersed_args": False,
        "ignore_unknown_options": True,
    }
)
@click.pass_context
@click.option(
    "--override/--no-override",
    default=True,
    help="Override variables from the environment file with those from the .env file.",
)
@click.argument("commandline", nargs=-1, type=click.UNPROCESSED)
def run(ctx: click.Context, override: bool, commandline: tuple[str, ...]) -> None:
    """Run command with environment variables present."""
    file = ctx.obj["FILE"]
    if not os.path.isfile(file):
        raise click.BadParameter(
            f"Invalid value for '-f' \"{file}\" does not exist.", ctx=ctx
        )
    env = os.environ.copy()
    env.update(
        (key, value)
        for key, value in DotEnv(file, override=override, encoding="utf-8").dict().items()
        if value is not None and (override or key not in os.environ)
    )

    if not commandline:
        click.echo("No command given.")
        sys.exit(1)
    command = [*commandline, *ctx.args]

    try:
        if sys.platform == "win32":
            # execvpe returns at once on Windows, so the command runs as a child.
            process = Popen(
                command,
                executable=shutil.which(command[0], path=env.get("PATH")),
                universal_newlines=True,
                bufsize=0,
                shell=False,
                env=env,
            )
            process.communicate()
            sys.exit(process.returncode)
        os.execvpe(command[0], args=command, env=env)
    except FileNotFoundError:
        print(f"Command not found: {command[0]}", file=sys.stderr)
        sys.exit(1)
