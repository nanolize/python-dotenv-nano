import re
from typing import Iterator, Mapping, Optional

_reference = re.compile(r"\$\{([^\}:]*)(?::-([^\}]*))?\}")


class Atom:
    def __repr__(self) -> str:
        fields = ", ".join(f"{name}={value}" for name, value in vars(self).items())
        return f"{type(self).__name__}({fields})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, self.__class__):
            return NotImplemented
        return vars(self) == vars(other)

    def __hash__(self) -> int:
        return hash((self.__class__, *vars(self).values()))


class Literal(Atom):
    def __init__(self, value: str) -> None:
        self.value = value

    def resolve(self, env: Mapping[str, Optional[str]]) -> str:
        return self.value


class Variable(Atom):
    def __init__(self, name: str, default: Optional[str]) -> None:
        self.name = name
        self.default = default

    def resolve(self, env: Mapping[str, Optional[str]]) -> str:
        return env.get(self.name, self.default) or ""


def parse_variables(value: str) -> Iterator[Atom]:
    # split() gives literal, name, default, literal, name, default, ..., literal
    parts = _reference.split(value)
    for i in range(0, len(parts), 3):
        if parts[i]:
            yield Literal(parts[i])
        if i + 1 < len(parts):
            yield Variable(parts[i + 1], parts[i + 2])
