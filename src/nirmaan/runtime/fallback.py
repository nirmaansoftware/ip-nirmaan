"""The ``fallback`` runtime: when one model gives no answer, the next one is asked (M92, docs/OTHER_MODELS.md).

A plan's usage limit or an overloaded service ends a call with no answer. This runtime holds other runtimes in order
and moves to the next only then. An answer that is wrong, refused or an escalation is an answer: it stands, and the
tools judge it. Every call, failed ones included, is in the result, so the record shows who was asked and who answered.
"""

from __future__ import annotations

import copy
import dataclasses
import os
import time
from collections.abc import Callable, Sequence
from typing import Any

from nirmaan.runtime.base import AgentRuntime, ReviewResult, WorkResult, get_runtime, register_runtime

#: The order when ``NIRMAAN_FALLBACK`` (comma separated runtime IDs) is not set: the plans a person signs in to.
ORDER = ("claude-code", "codex", "antigravity")
#: Seconds a runtime that gave no answer is left alone while another can be asked.
REST = 900


def answered(result: WorkResult | ReviewResult) -> bool:
    """Whether a model answered: its last call succeeded. No call at all (no program, no key) is no answer."""
    return bool(result.model_calls) and bool(result.model_calls[-1].get("succeeded"))


class FallbackRuntime:
    """Asks each runtime in order until one answers."""

    runtime_id = "fallback"
    #: Any of several models may answer, so an evaluation refuses this seat: its record names one model.
    mixes_models = True

    def __init__(self, runtimes: Sequence[AgentRuntime], clock: Callable[[], float] = time.monotonic) -> None:
        if not runtimes:
            raise ValueError("a fallback needs at least one runtime")
        self._runtimes, self._clock = list(runtimes), clock
        self._resting: dict[str, float] = {}

    def accepts(self, packet: Any) -> bool:
        return any(r.accepts(packet) for r in self._runtimes)

    def __copy__(self) -> FallbackRuntime:
        """For one task of a batch: its own runtimes, since each keeps its calls on itself; the rests are shared."""
        other = FallbackRuntime([copy.copy(r) for r in self._runtimes], self._clock)
        other._resting = self._resting
        return other

    def _order(self, packet: Any) -> list[AgentRuntime]:
        """The runtimes to ask now: those that take the packet and are not resting; if all are resting, all of them."""
        now, able = self._clock(), [r for r in self._runtimes if r.accepts(packet)]
        return [r for r in able if self._resting.get(r.runtime_id, now) <= now] or able

    def _ask(self, packet: Any, ask: Callable[[AgentRuntime], Any]) -> Any:
        calls, why, result = [], [], None
        for runtime in self._order(packet):
            result = ask(runtime)
            calls += result.model_calls
            if answered(result):
                break
            if result.model_calls:  # it was asked and failed; one whose context is too small is not down
                self._resting[runtime.runtime_id] = self._clock() + REST
            why.append(f"{runtime.runtime_id} gave no answer ({result.notes})")
        if result is None:
            raise ValueError("no runtime accepts this packet")
        notes = "; ".join(n for n in (*why, result.notes if answered(result) else "") if n)
        return dataclasses.replace(result, model_calls=tuple(calls), notes=notes)

    def execute(self, packet: Any, tools: Any) -> WorkResult:
        return self._ask(packet, lambda runtime: runtime.execute(packet, tools))

    def review(self, packet: Any) -> ReviewResult:
        return self._ask(packet, lambda runtime: runtime.review(packet))


def _build() -> FallbackRuntime:
    names = [n.strip() for n in os.environ.get("NIRMAAN_FALLBACK", "").split(",") if n.strip()] or list(ORDER)
    if "fallback" in names:
        raise ValueError("NIRMAAN_FALLBACK cannot name fallback itself")
    return FallbackRuntime([get_runtime(name) for name in names])


register_runtime("fallback")(_build)
