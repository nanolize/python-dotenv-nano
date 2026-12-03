from typing import Any, Optional

from .main import dotenv_values, find_dotenv, get_key, load_dotenv, set_key, unset_key

__all__ = [
    "get_cli_string", "load_dotenv", "dotenv_values", "get_key",
    "set_key", "unset_key", "find_dotenv", "load_ipython_extension",
]


def load_ipython_extension(ipython: Any) -> None:
    from .ipython import load_ipython_extension

    load_ipython_extension(ipython)


def get_cli_string(
    path: Optional[str] = None,
    action: Optional[str] = None,
    key: Optional[str] = None,
    value: Optional[str] = None,
    quote: Optional[str] = None,
):
    words = ["dotenv"]
    if quote:
        words.append(f"-q {quote}")
    if path:
        words.append(f"-f {path}")
    if action:
        words.append(action)
        if key:
            words.append(key)
            if value:
                words.append(f'"{value}"' if " " in value else value)
    return " ".join(words).strip()
