"""JSON that a design is built from: a name written twice in one object is an error, not the last one winning."""

from __future__ import annotations

import json
from typing import Any


def loads(text: str) -> Any:
    """Raises ValueError, which json.JSONDecodeError also is."""
    return json.loads(text, object_pairs_hook=_object)


def _object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    seen: dict[str, Any] = {}
    for name, value in pairs:
        if name in seen:
            raise ValueError(f"{name!r} is written twice in one object")
        seen[name] = value
    return seen
