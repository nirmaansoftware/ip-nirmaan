"""The component catalog (M94, roadmap G0.1): what is on record for one exact configuration.

A record belongs to one component, revision, set of parameters, target and
claim. ``Catalog.lookup`` compares all five and never falls back to a near size
or a newer revision, so evidence for a 64-word memory says nothing about 128
words. The answer is ``match``, ``excluded`` (with the reason) or ``unknown``.
A match names a record; it does not say that the hardware passed.

This reads the synthetic format of docs/technical-roadmap/catalog-cases.json and
writes nothing. See docs/COMPONENT_CATALOG.md.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

_Text = Annotated[str, Field(min_length=1)]
_STRICT = ConfigDict(frozen=True, extra="forbid", strict=True)


class CatalogError(ValueError):
    """The file is not a catalog that can be answered from."""


class Key(BaseModel):
    """One configuration and one claim about it: the whole identity of a record."""

    model_config = _STRICT

    component: _Text
    revision: _Text
    parameters: Annotated[dict[_Text, int], Field(min_length=1)]
    target: _Text
    claim: _Text


class Record(Key):
    fixture_id: _Text | None = None
    excluded_reason: _Text | None = None

    @model_validator(mode="after")
    def _says_something(self) -> "Record":
        if self.fixture_id is None and self.excluded_reason is None:
            raise ValueError("a record needs a fixture_id or an excluded_reason")
        return self

    @property
    def key(self) -> Key:
        return Key(**{name: getattr(self, name) for name in Key.model_fields})


class Answer(BaseModel):
    model_config = _STRICT

    result: Literal["match", "excluded", "unknown"]
    key: Key
    fixture_id: str | None = None
    reason: str | None = None


class Catalog(BaseModel):
    model_config = _STRICT

    version: Literal[1]
    synthetic: Literal[True]
    records: list[Record]
    queries: list[dict[str, Any]] = []  # the fixture's own test cases; not read here

    @model_validator(mode="after")
    def _one_record_per_key(self) -> "Catalog":
        for i, record in enumerate(self.records):
            if any(record.key == earlier.key for earlier in self.records[:i]):
                raise ValueError(f"two records for {record.key!r}")
        return self

    def lookup(self, key: Key) -> Answer:
        for record in self.records:
            if record.key == key:
                if record.excluded_reason is not None:
                    return Answer(result="excluded", key=key, reason=record.excluded_reason)
                return Answer(result="match", key=key, fixture_id=record.fixture_id)
        return Answer(result="unknown", key=key)


def load(path: Path | str) -> Catalog:
    try:
        return Catalog.model_validate(json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=_object))
    except (json.JSONDecodeError, UnicodeDecodeError, ValidationError) as error:
        raise CatalogError(f"{path}: {error}") from error


def _object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    seen: dict[str, Any] = {}
    for name, value in pairs:
        if name in seen:
            raise CatalogError(f"{name!r} is written twice in one object")
        seen[name] = value
    return seen
