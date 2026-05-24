"""tool-arg-rename - convert kwarg key names between conventions.

LLMs trained on JSON sometimes emit `{"userId": 123}` even when your
schema is `user_id`. Or your tool uses `kebab-case` and the LLM emits
`snake_case`. This is a tiny key-renaming primitive that converts
between common conventions or applies an explicit name map.

    from tool_arg_rename import rename, to_snake, to_camel, to_kebab

    rename({"userId": 1, "fullName": "x"}, style="snake_case")
    # {"user_id": 1, "full_name": "x"}

    rename({"user_id": 1, "full_name": "x"}, style="camelCase")
    # {"userId": 1, "fullName": "x"}

    rename({"X": 1}, mapping={"X": "x"})
    # {"x": 1}

    rename(
        {"data": {"userId": 1, "items": [{"itemId": 2}]}},
        style="snake_case",
        recursive=True,
    )
    # {"data": {"user_id": 1, "items": [{"item_id": 2}]}}

Single-token helpers (`to_snake`, `to_camel`, `to_kebab`, `to_pascal`)
operate on plain strings.
"""

from __future__ import annotations

import re
from typing import Any, Iterable

__version__ = "0.1.0"
__all__ = [
    "rename",
    "to_snake",
    "to_camel",
    "to_pascal",
    "to_kebab",
    "VALID_STYLES",
]


VALID_STYLES = ("snake_case", "camelCase", "PascalCase", "kebab-case")


# ---- single-string converters --------------------------------------------


_CAMEL_BOUNDARY = re.compile(r"(?<=[a-z0-9])([A-Z])")
_RUNS = re.compile(r"[_\-\s]+")


def _split(s: str) -> list[str]:
    """Split a string into lowercase word tokens regardless of style."""
    if not s:
        return []
    # split on existing separators
    parts = _RUNS.split(s)
    # further split camel/pascal boundaries within each part
    out: list[str] = []
    for p in parts:
        if not p:
            continue
        # insert boundary before capitals
        with_breaks = _CAMEL_BOUNDARY.sub(r" \1", p)
        for tok in with_breaks.split(" "):
            if tok:
                out.append(tok.lower())
    return out


def to_snake(s: str) -> str:
    return "_".join(_split(s))


def to_kebab(s: str) -> str:
    return "-".join(_split(s))


def to_camel(s: str) -> str:
    parts = _split(s)
    if not parts:
        return ""
    return parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:])


def to_pascal(s: str) -> str:
    parts = _split(s)
    return "".join(p[:1].upper() + p[1:] for p in parts)


_CONVERTERS = {
    "snake_case": to_snake,
    "camelCase": to_camel,
    "PascalCase": to_pascal,
    "kebab-case": to_kebab,
}


# ---- rename --------------------------------------------------------------


def rename(
    value: Any,
    *,
    style: str | None = None,
    mapping: dict[str, str] | None = None,
    recursive: bool = False,
    skip: Iterable[str] | None = None,
) -> Any:
    """Rewrite dict keys via `style`, `mapping`, or both.

    Args:
        value: the value to walk. If not a dict (and recursive is False),
            returned unchanged. With recursive=True, dicts and lists are
            walked; scalars are returned as-is.
        style: one of `snake_case`, `camelCase`, `PascalCase`, `kebab-case`.
            Applied first.
        mapping: explicit `{old_name: new_name}` map applied AFTER style.
            Overrides style for any matching keys.
        recursive: when True, walks nested dicts and the dict-elements of
            lists. Lists of scalars are unchanged.
        skip: iterable of original key names to leave untouched. Useful
            when a few keys must keep their wire format.

    Returns:
        A new value with renamed keys. Original is not mutated.
    """
    if style is not None and style not in _CONVERTERS:
        raise ValueError(
            f"unknown style {style!r}; expected one of {VALID_STYLES}"
        )
    skip_set = frozenset(skip or ())
    return _walk(
        value,
        style=style,
        mapping=mapping or {},
        recursive=recursive,
        skip=skip_set,
    )


def _walk(
    value: Any,
    *,
    style: str | None,
    mapping: dict[str, str],
    recursive: bool,
    skip: frozenset[str],
) -> Any:
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for k, v in value.items():
            if not isinstance(k, str) or k in skip:
                new_key = k
            elif k in mapping:
                new_key = mapping[k]
            elif style is not None:
                new_key = _CONVERTERS[style](k)
            else:
                new_key = k
            if recursive:
                out[new_key] = _walk(
                    v, style=style, mapping=mapping, recursive=True, skip=skip,
                )
            else:
                out[new_key] = v
        return out

    if recursive and isinstance(value, list):
        return [
            _walk(v, style=style, mapping=mapping, recursive=True, skip=skip)
            for v in value
        ]

    return value
