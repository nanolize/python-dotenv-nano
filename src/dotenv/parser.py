import codecs
import re
from typing import IO, Iterator, NamedTuple, Optional

_space = re.compile(r"\s*")
_blank = re.compile(r"[^\S\r\n]*")
_export = re.compile(r"(?:export[^\S\r\n]+)?")
_quoted_key = re.compile(r"'([^']+)'")
_key = re.compile(r"([^=\#\s]+)")
_equals = re.compile(r"=([^\S\r\n]*)")
# Per quote character: the quoted value, and the escapes decoded inside it.
_quoted = {
    quote: (
        re.compile(rf"{quote}((?:\\.|[^{quote}\\])*){quote}", re.DOTALL),
        re.compile(rf"\\[\\'{escapes}]"),
    )
    for quote, escapes in (("'", ""), ('"', '"abfnrtv'))
}
_rest = re.compile(r"[^\r\n]*")
_inline_comment = re.compile(r"\s+#.*")
_end = re.compile(r"[^\S\r\n]*(?:#[^\r\n]*)?(?:\r\n|\n|\r|$)")
_line = re.compile(r"[^\r\n]*(?:\r\n|\n|\r)?")
_newline = re.compile(r"\r\n|\n|\r")


class Original(NamedTuple):
    string: str
    line: int


class Binding(NamedTuple):
    key: Optional[str]
    value: Optional[str]
    original: Original
    error: bool


class _Invalid(Exception):
    pass


def _unescape(match: re.Match) -> str:
    return codecs.decode(match[0], "unicode-escape")


def parse_stream(stream: IO[str]) -> Iterator[Binding]:
    text = stream.read().removeprefix("﻿")
    pos, line = 0, 1

    def take(regex: re.Pattern) -> re.Match:
        nonlocal pos
        match = regex.match(text, pos)
        if not match:
            raise _Invalid
        pos = match.end()
        return match

    while pos < len(text):
        start = pos
        key = value = None
        error = False
        try:
            take(_space)
            if pos < len(text):
                take(_export)
                if not text.startswith("#", pos):
                    key = take(_quoted_key if text[pos : pos + 1] == "'" else _key)[1]
                take(_blank)
                if text.startswith("=", pos):
                    blank = take(_equals)[1]
                    if text[pos : pos + 1] in _quoted:
                        quoted, escapes = _quoted[text[pos]]
                        value = escapes.sub(_unescape, take(quoted)[1])
                    else:
                        # `KEY= # x` is an empty value, `KEY=#x` is the value `#x`.
                        value = _inline_comment.sub("", blank + take(_rest)[0]).strip()
                take(_end)
        except _Invalid:
            key = value = None
            error = True
            take(_line)
        string = text[start:pos]
        yield Binding(key, value, Original(string, line), error)
        line += len(_newline.findall(string))
