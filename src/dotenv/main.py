import io
import logging
import os
import pathlib
import stat
import sys
import tempfile
from collections import ChainMap, OrderedDict
from typing import IO, Dict, Iterable, Iterator, Optional, Tuple, Union

from .parser import Binding, parse_stream
from .variables import parse_variables

StrPath = Union[str, "os.PathLike[str]"]

logger = logging.getLogger(__name__)


def _expand_user(path: StrPath):
    if isinstance(path, str):
        return os.path.expanduser(path)
    return pathlib.Path(path).expanduser()


def _is_file_or_fifo(path) -> bool:
    try:
        mode = os.stat(path).st_mode
    except OSError:
        return False
    return stat.S_ISREG(mode) or stat.S_ISFIFO(mode)


def _bindings(stream: IO[str]) -> Iterator[Binding]:
    for binding in parse_stream(stream):
        if binding.error:
            logger.warning(
                "python-dotenv could not parse statement starting at line %s",
                binding.original.line,
            )
        yield binding


def _interpolate(values: Iterable[Tuple[str, Optional[str]]], override: bool):
    resolved = {}
    environ = dict(os.environ)
    env = ChainMap(resolved, environ) if override else ChainMap(environ, resolved)
    for name, value in values:
        if value is not None:
            value = "".join(atom.resolve(env) for atom in parse_variables(value))
        resolved[name] = value
    return resolved.items()


class DotEnv:
    def __init__(
        self,
        dotenv_path: Optional[StrPath],
        stream: Optional[IO[str]] = None,
        verbose: bool = False,
        encoding: Optional[str] = None,
        interpolate: bool = True,
        override: bool = True,
    ) -> None:
        self.dotenv_path = None if dotenv_path is None else _expand_user(dotenv_path)
        self.stream = stream
        self._dict: Optional[Dict[str, Optional[str]]] = None
        self.verbose = verbose
        self.encoding = encoding
        self.interpolate = interpolate
        self.override = override

    def dict(self) -> Dict[str, Optional[str]]:
        if self._dict is None:
            values = self.parse()
            if self.interpolate:
                values = _interpolate(values, self.override)
            self._dict = OrderedDict(values)
        return self._dict

    def parse(self) -> Iterator[Tuple[str, Optional[str]]]:
        bindings = ()
        if self.dotenv_path and _is_file_or_fifo(self.dotenv_path):
            with open(self.dotenv_path, encoding=self.encoding) as stream:
                bindings = list(_bindings(stream))
        elif self.stream is not None:
            bindings = _bindings(self.stream)
        elif self.verbose:
            logger.info(
                "python-dotenv could not find configuration file %s.",
                self.dotenv_path or ".env",
            )
        for binding in bindings:
            if binding.key is not None:
                yield binding.key, binding.value

    def set_as_environment_variables(self) -> bool:
        values = self.dict()
        for key, value in values.items():
            if value is not None and (self.override or key not in os.environ):
                os.environ[key] = value
        return bool(values)

    def get(self, key: str) -> Optional[str]:
        values = self.dict()
        if key not in values and self.verbose:
            logger.warning("Key %s not found in %s.", key, self.dotenv_path)
        return values.get(key)


def get_key(
    dotenv_path: StrPath,
    key_to_get: str,
    encoding: Optional[str] = "utf-8",
) -> Optional[str]:
    return DotEnv(dotenv_path, verbose=True, encoding=encoding).get(key_to_get)


def _rewrite(path, key, line, encoding, follow_symlinks) -> bool:
    """Replace each binding of key by line (appended if there is none, unless
    line is empty) in a temporary file that then takes the place of path, so
    a symlink there is replaced, not followed. Return whether key was there."""
    if follow_symlinks:
        path = os.path.realpath(path)
    text, mode = "", None
    try:
        with open(path, encoding=encoding) as source:
            status = os.lstat(path)
            text = source.read()
        if stat.S_ISREG(status.st_mode):
            mode = stat.S_IMODE(status.st_mode)
    except FileNotFoundError:
        pass

    try:
        dest = tempfile.NamedTemporaryFile(
            mode="w",
            encoding=encoding,
            delete=False,
            prefix=".tmp_",
            dir=os.path.dirname(os.path.abspath(path)),
        )
    except OSError as err:
        err.filename = os.fspath(path)
        raise
    temp = pathlib.Path(dest.name)
    try:
        with dest:
            found = False
            last = "\n"
            for binding in _bindings(io.StringIO(text)):
                if binding.key == key:
                    found = True
                    dest.write(line)
                else:
                    last = binding.original.string
                    dest.write(last)
            if line and not found:
                dest.write(line if last.endswith("\n") else "\n" + line)
        if mode is not None:
            os.chmod(temp, mode)
        os.replace(temp, path)
    except BaseException:
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            try:
                # Windows does not unlink a read-only file.
                temp.chmod(stat.S_IWRITE | stat.S_IREAD)
                temp.unlink(missing_ok=True)
            except OSError:
                logger.warning(
                    "python-dotenv could not remove the temporary file %s", temp
                )
        raise
    return found


def set_key(
    dotenv_path: StrPath,
    key_to_set: str,
    value_to_set: str,
    quote_mode: str = "always",
    export: bool = False,
    encoding: Optional[str] = "utf-8",
    follow_symlinks: bool = False,
) -> Tuple[Optional[bool], str, str]:
    dotenv_path = _expand_user(dotenv_path)
    if quote_mode not in ("always", "auto", "never"):
        raise ValueError(f"Unknown quote_mode: {quote_mode}")
    value = value_to_set
    if quote_mode == "always" or quote_mode == "auto" and not value.isalnum():
        value = "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"
    line = f"{'export ' if export else ''}{key_to_set}={value}\n"
    _rewrite(dotenv_path, key_to_set, line, encoding, follow_symlinks)
    return True, key_to_set, value_to_set


def unset_key(
    dotenv_path: StrPath,
    key_to_unset: str,
    quote_mode: str = "always",
    encoding: Optional[str] = "utf-8",
    follow_symlinks: bool = False,
) -> Tuple[Optional[bool], str]:
    dotenv_path = _expand_user(dotenv_path)
    if not os.path.exists(dotenv_path):
        logger.warning("Can't delete from %s - it doesn't exist.", dotenv_path)
    elif _rewrite(dotenv_path, key_to_unset, "", encoding, follow_symlinks):
        return True, key_to_unset
    else:
        logger.warning(
            "Key %s not removed from %s - key doesn't exist.", key_to_unset, dotenv_path
        )
    return None, key_to_unset


def _is_interactive() -> bool:
    if hasattr(sys, "ps1") or hasattr(sys, "ps2"):
        return True
    try:
        return not hasattr(__import__("__main__"), "__file__")
    except ModuleNotFoundError:
        return False


def find_dotenv(
    filename: str = ".env",
    raise_error_if_not_found: bool = False,
    usecwd: bool = False,
) -> str:
    filename = os.path.expanduser(filename)
    if (
        usecwd
        or _is_interactive()
        or sys.gettrace() is not None
        or getattr(sys, "frozen", False)
    ):
        directory = os.getcwd()
    else:
        # Start from the first caller outside this module whose file exists.
        frame = sys._getframe()
        while frame.f_code.co_filename == __file__ or not os.path.exists(
            frame.f_code.co_filename
        ):
            assert frame.f_back is not None
            frame = frame.f_back
        directory = os.path.dirname(os.path.abspath(frame.f_code.co_filename))

    start = pathlib.Path(directory)
    for directory in (start, *start.parents):
        path = os.path.join(directory, filename)
        if _is_file_or_fifo(path):
            return path
    if raise_error_if_not_found:
        raise IOError("File not found")
    return ""


def load_dotenv(
    dotenv_path: Optional[StrPath] = None,
    stream: Optional[IO[str]] = None,
    verbose: bool = False,
    override: bool = False,
    interpolate: bool = True,
    encoding: Optional[str] = "utf-8",
) -> bool:
    disabled = os.environ.get("PYTHON_DOTENV_DISABLED", "").casefold()
    if disabled in ("1", "true", "t", "yes", "y"):
        logger.debug(
            "python-dotenv: .env loading disabled by PYTHON_DOTENV_DISABLED environment variable"
        )
        return False
    if dotenv_path is None and stream is None:
        dotenv_path = find_dotenv()
    return DotEnv(
        dotenv_path, stream, verbose, encoding, interpolate, override
    ).set_as_environment_variables()


def dotenv_values(
    dotenv_path: Optional[StrPath] = None,
    stream: Optional[IO[str]] = None,
    verbose: bool = False,
    interpolate: bool = True,
    encoding: Optional[str] = "utf-8",
) -> Dict[str, Optional[str]]:
    if dotenv_path is None and stream is None:
        dotenv_path = find_dotenv()
    return DotEnv(dotenv_path, stream, verbose, encoding, interpolate).dict()
