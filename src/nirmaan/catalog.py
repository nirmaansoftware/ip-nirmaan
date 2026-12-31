"""The component catalog (M94, roadmap G0.1): what is on record for one exact configuration.

A record belongs to one component, revision, set of parameters, target and
claim. ``Catalog.lookup`` compares all five and never falls back to a near size
or a newer revision, so evidence for a 64-word memory says nothing about 128
words. The answer is ``match``, ``excluded`` (with the reason) or ``unknown``.
A match carries the record's own result, which may be a failure.

``reconcile`` answers for a list of wanted configurations at once, checks that
each report still has the recorded bytes, and lists the records nobody asked
for. Nothing here writes a file. See docs/COMPONENT_CATALOG.md.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable
from pathlib import Path, PurePosixPath
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

_Text = Annotated[str, Field(min_length=1)]
_STRICT = ConfigDict(frozen=True, extra="forbid", strict=True)


class CatalogError(ValueError):
    """The file is not a catalog that can be answered from."""


class Key(BaseModel):
    """One configuration and one claim about it: the whole identity of a record."""

    model_config = _STRICT

    component: _Text
    revision: _Text
    parameters: dict[_Text, Annotated[int, Field(ge=0)]]
    target: _Text
    claim: _Text


class Evidence(BaseModel):
    """One run of one tool, bound to the bytes of its report."""

    model_config = _STRICT

    report: _Text
    sha256: Annotated[str, Field(pattern="^[a-f0-9]{64}$")]
    tool: _Text
    version: _Text
    command: Annotated[list[_Text], Field(min_length=1)]
    result: Literal["pass", "fail", "inconclusive", "skipped"]

    @field_validator("report")
    @classmethod
    def _inside(cls, value: str) -> str:
        path = PurePosixPath(value)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("a report is named by its path inside the catalog's folder")
        return value

    def problem(self, folder: Path) -> str | None:
        """Why the report in ``folder`` is not the one recorded, or None."""
        path = folder / self.report
        if not path.is_file():
            return f"report {self.report} is missing"
        if hashlib.sha256(path.read_bytes()).hexdigest() != self.sha256:
            return f"report {self.report} has changed since it was recorded"
        return None


class Record(Key):
    fixture_id: _Text | None = None
    evidence: Evidence | None = None
    excluded_reason: _Text | None = None

    @model_validator(mode="after")
    def _says_something(self) -> "Record":
        if self.fixture_id is None and self.evidence is None and self.excluded_reason is None:
            raise ValueError("a record needs a fixture_id, evidence or an excluded_reason")
        return self

    @property
    def key(self) -> Key:
        return Key(**{name: getattr(self, name) for name in Key.model_fields})


class Answer(BaseModel):
    model_config = _STRICT

    result: Literal["match", "excluded", "unknown"]
    key: Key
    fixture_id: str | None = None
    evidence: Evidence | None = None
    reason: str | None = None


class Inventory(BaseModel):
    """An answer for each wanted configuration, in the order asked, and the records nobody asked for."""

    model_config = _STRICT

    answers: list[Answer]
    extra: list[Key]


class Catalog(BaseModel):
    model_config = _STRICT

    version: Literal[1]
    synthetic: bool
    records: list[Record]
    queries: list[dict[str, Any]] = []  # the fixture's own test cases; not read here

    @model_validator(mode="after")
    def _one_record_per_key(self) -> "Catalog":
        for i, record in enumerate(self.records):
            if any(record.key == earlier.key for earlier in self.records[:i]):
                raise ValueError(f"two records for {record.key!r}")
        return self

    @model_validator(mode="after")
    def _fixtures_only_when_synthetic(self) -> "Catalog":
        for record in self.records:
            if record.fixture_id is not None and not self.synthetic:
                raise ValueError(f"fixture {record.fixture_id!r} is not evidence: the catalog is not synthetic")
        return self

    def lookup(self, key: Key) -> Answer:
        for record in self.records:
            if record.key == key:
                if record.excluded_reason is not None:
                    return Answer(result="excluded", key=key, reason=record.excluded_reason)
                return Answer(result="match", key=key, fixture_id=record.fixture_id, evidence=record.evidence)
        return Answer(result="unknown", key=key, reason=self._why_unknown(key))

    def _why_unknown(self, key: Key) -> str:
        """The first part of the key at which no record is left."""
        left: list[Record] = self.records
        for name in Key.model_fields:
            left = [record for record in left if getattr(record, name) == getattr(key, name)]
            if not left:
                return f"no record with {name} {getattr(key, name)!r}"
        raise AssertionError("a record with this key exists")


def reconcile(wanted: Iterable[Key], known: Catalog, reports: Path) -> Inventory:
    """Answer for every wanted key, trusting a record only while its report in ``reports`` is unchanged."""
    keys = list(wanted)
    answers = []
    for key in keys:
        answer = known.lookup(key)
        problem = answer.evidence.problem(reports) if answer.evidence else None
        answers.append(Answer(result="unknown", key=key, reason=problem) if problem else answer)
    extra = [record.key for record in known.records if record.key not in keys]
    return Inventory(answers=answers, extra=sorted(extra, key=lambda k: json.dumps(k.model_dump(), sort_keys=True)))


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
