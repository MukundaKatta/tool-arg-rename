# tool-arg-rename

[![PyPI - Python Version](https://img.shields.io/pypi/pyversions/tool-arg-rename.svg)](https://pypi.org/project/tool-arg-rename/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**Convert kwarg key names between conventions** (snake_case ↔ camelCase ↔ PascalCase ↔ kebab-case) or via an explicit mapping. Zero deps.

```python
from tool_arg_rename import rename

# LLM emitted camelCase; schema wants snake_case
rename({"userId": 1, "fullName": "x"}, style="snake_case")
# {"user_id": 1, "full_name": "x"}

# Or the other way
rename({"user_id": 1}, style="camelCase")
# {"userId": 1}

# Explicit mapping (overrides style)
rename({"u_id": 1}, mapping={"u_id": "user_id"})

# Recurse into nested dicts and list-of-dicts
rename(
    {"data": {"userId": 1, "items": [{"itemId": 2}]}},
    style="snake_case",
    recursive=True,
)
# {"data": {"user_id": 1, "items": [{"item_id": 2}]}}

# Skip specific keys (e.g. wire-format raw IDs)
rename({"userId": 1, "rawId": 2}, style="snake_case", skip=["rawId"])
```

Single-string converters: `to_snake`, `to_camel`, `to_pascal`, `to_kebab`.

## Why

Half the LLM bugs at the JSON-binding layer are case typos. The model trained on `userId` reflexively produces `userId` even when your schema declares `user_id`. Strict validation rejects; a wasted turn follows.

`tool-arg-rename` is the small fix you reach for. It does case conversion (single-string and walk-the-dict), explicit mapping, and recursive descent — and stops there. No globals, no auto-converters at the boundary.

## Install

```bash
pip install tool-arg-rename
```

## API

```python
from tool_arg_rename import (
    rename,             # top-level walker
    to_snake, to_camel, to_pascal, to_kebab,
    VALID_STYLES,
)

rename(
    value,
    *,
    style: "snake_case" | "camelCase" | "PascalCase" | "kebab-case" | None = None,
    mapping: dict[str, str] | None = None,
    recursive: bool = False,
    skip: Iterable[str] | None = None,
) -> Any
```

`mapping` is applied after `style`, so explicit entries override style conversions. Original input is never mutated.

## Companion libraries

The LLM-args repair pipeline:

```
LLM args
  ↓ tool-arg-rename.rename       (fix case typos)
  ↓ tool-arg-defaults.apply      (fill missing kwargs)
  ↓ tool-arg-coerce-py.coerce    (fix type mistakes)
  ↓ tool-arg-fuzzy.coerce_enums  (fix enum typos)
  ↓ agentvet.validate            (strict schema check)
  ↓ tool(...)
```

## License

MIT
