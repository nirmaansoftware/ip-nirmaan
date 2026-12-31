"""From system intent to resolved addresses (M95, roadmap G1.1).

The intent names a CPU, clocks and the devices of one control window, each in a
slot. ``resolve`` works out every address and interrupt, or raises
``IntentError`` with every problem it found, each at its path in the intent. It
writes nothing, so a bad intent leaves no partial design behind.

The same intent gives the same bytes from ``System.text``. Byte ranges are half
open: ``end`` is the first address past the instance. See docs/SYSTEM_INTENT.md.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, MutableMapping
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from nirmaan import strict_json
from nirmaan.registry import Registry

_STRICT = ConfigDict(frozen=True, extra="forbid", strict=True)
_NAME = re.compile(r"^[a-z][a-z0-9_]*$")
_ADDRESS_SPACE = 1 << 32
_MAX_SLOTS = 32  # what the APB decoder takes
_IRQS = range(1, 32)  # what the interrupt controller takes; 0 means no interrupt

#: Each preset, with the number of clocks its devices may be spread over.
PRESETS = {"mcu32-sim": 1, "mcu32-dma-sim": 2}
#: The CPUs an intent may name; :func:`register_cpu` adds one.
CPUS: MutableMapping[str, str] = Registry("soc.cpus")


class IntentError(ValueError):
    """The intent cannot be built. ``problems`` lists every reason."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("\n".join(problems))
        self.problems = problems


class DeviceKind(BaseModel):
    """What the resolver must know about a kind of device."""

    model_config = _STRICT

    bytes: int  # the address window it decodes
    interrupts: bool = False  # it raises an interrupt, which needs a number
    controller: bool = False  # it collects the interrupts for the CPU
    movable: bool = True  # it may have another clock than the window


_DEVICES: MutableMapping[str, DeviceKind] = Registry("soc.devices")


def register_device(name: str, kind: DeviceKind) -> None:
    if _DEVICES.get(name, kind) != kind:
        raise ValueError(f"Device kind {name!r} is already registered")
    _DEVICES[name] = kind


def register_cpu(name: str) -> None:
    """Let an intent name this CPU. What it is made of is registered where the system is built."""
    CPUS[name] = name


register_cpu("picorv32")
register_cpu("serv")
for _name in ("apb_uart", "apb_timer", "apb_gpio", "apb_spi", "apb_i2c", "apb_watchdog"):
    register_device(_name, DeviceKind(bytes=4096, interrupts=True))
register_device("apb_intc", DeviceKind(bytes=4096, controller=True, movable=False))
register_device("axi_dma", DeviceKind(bytes=4096, interrupts=True, movable=False))  # one clock with the memory it copies


# --- Intent -----------------------------------------------------------------------------------------


class Clock(BaseModel):
    model_config = _STRICT
    hz: Annotated[int, Field(ge=1)]


class Bridge(BaseModel):
    model_config = _STRICT
    kind: Literal["axil_to_apb"]
    timeout_cycles: Annotated[int, Field(ge=0)]


class Decoder(BaseModel):
    model_config = _STRICT
    kind: Literal["apb_decoder"]
    timeout_cycles: Annotated[int, Field(ge=0)]


class Device(BaseModel):
    model_config = _STRICT
    name: str
    kind: str
    slot: int
    irq: int | None = None
    output: Literal["cpu_irq"] | None = None
    clock: str | None = None  # None: the clock of the window


class Control(BaseModel):
    model_config = _STRICT
    clock: str
    base: Annotated[int, Field(ge=0)]
    size: Annotated[int, Field(ge=1)]
    slot_bytes: Annotated[int, Field(ge=1)]
    bridge: Bridge
    decoder: Decoder
    devices: Annotated[list[Device], Field(min_length=1)]


class Intent(BaseModel):
    model_config = _STRICT
    version: Annotated[int, Field(alias="schema", ge=1, le=1)]
    preset: str
    cpu: str
    clocks: dict[str, Clock]
    control: Control


def loads(text: str) -> Intent:
    try:
        data = strict_json.loads(text)
    except ValueError as error:
        raise IntentError([str(error)]) from error
    try:
        return Intent.model_validate(data)
    except ValidationError as error:
        raise IntentError([_explain(e, data) for e in error.errors()]) from error


def _explain(error: Any, data: Any) -> str:
    """A shape error at its path; inside a device, with the device's name too."""
    path, device = "", ""
    for step in error["loc"]:
        path += f"[{step}]" if isinstance(step, int) else f".{step}" if path else str(step)
        data = data[step] if isinstance(data, list) or (isinstance(data, dict) and step in data) else None
        if isinstance(step, int) and isinstance(data, dict):
            device = f" ({data.get('name')})"
    given = "" if error["type"] == "missing" else f", not {error['input']!r}"
    return f"{path or 'intent'}{device}: {error['msg']}{given}"


# --- Resolved system --------------------------------------------------------------------------------


class Instance(BaseModel):
    """One device, placed. ``path`` stays the same however the devices are arranged."""

    model_config = _STRICT
    path: str
    kind: str
    revision: str | None  # of the component's source; None while nobody has pinned it
    clock: str
    slot: int
    base: int
    end: int
    irq: int | None


class System(BaseModel):
    model_config = _STRICT
    version: Literal[1] = 1
    intent_sha256: str
    preset: str
    cpu: str
    clocks: dict[str, int]
    base: int
    end: int
    slot_bytes: int
    bridge: Bridge
    decoder: Decoder
    interrupt_controller: str
    instances: list[Instance]

    def text(self) -> str:
        """The canonical form: the same system is always the same bytes."""
        return json.dumps(self.model_dump(), indent=2, sort_keys=True) + "\n"


def resolve(intent: Intent, revisions: Mapping[str, str] | None = None) -> System:
    problems = [*_references(intent), *_window(intent.control), *_timeouts(intent.control), *_devices(intent.control),
                *_clocks(intent)]
    if problems:
        raise IntentError(problems)
    c, revisions = intent.control, revisions or {}
    canonical = json.dumps(intent.model_dump(by_alias=True, exclude_unset=True), sort_keys=True, separators=(",", ":"))
    instances = [Instance(path=f"control.{d.name}", kind=d.kind, revision=revisions.get(d.kind), clock=d.clock or c.clock, slot=d.slot,
                          base=c.base + d.slot * c.slot_bytes, end=c.base + (d.slot + 1) * c.slot_bytes, irq=d.irq)
                 for d in c.devices]
    return System(intent_sha256=hashlib.sha256(canonical.encode()).hexdigest(), preset=intent.preset, cpu=intent.cpu,
                  clocks={name: clock.hz for name, clock in intent.clocks.items()}, base=c.base, end=c.base + c.size,
                  slot_bytes=c.slot_bytes, bridge=c.bridge, decoder=c.decoder,
                  interrupt_controller=next(i.path for i in instances if _DEVICES[i.kind].controller), instances=instances)


def _references(intent: Intent) -> list[str]:
    problems = []
    for path, value, known in (("preset", intent.preset, PRESETS), ("cpu", intent.cpu, CPUS),
                               ("control.clock", intent.control.clock, tuple(intent.clocks))):
        if value not in known:
            problems.append(f"{path}: {value!r} is not one of {', '.join(known) or 'none'}")
    return problems


def _clocks(intent: Intent) -> list[str]:
    """A device on another clock than the window is reached through a crossing, which the preset must have."""
    problems, window = [], intent.control.clock
    for i, d in enumerate(intent.control.devices):
        path = f"control.devices[{i}].clock ({d.name})"
        if d.clock is None or d.clock == window:
            continue
        if d.clock not in intent.clocks:
            problems.append(f"{path}: {d.clock!r} is not one of {', '.join(intent.clocks) or 'none'}")
        elif d.kind in _DEVICES and not _DEVICES[d.kind].movable:
            problems.append(f"{path}: {d.clock!r}, but {d.kind} must have the clock of the window, {window!r}")
    used = {window, *(d.clock for d in intent.control.devices if d.clock)}
    if len(used) > PRESETS.get(intent.preset, len(used)):
        problems.append(f"control.devices: clocks {', '.join(sorted(used))} are used, and preset {intent.preset!r} has {PRESETS[intent.preset]}")
    return problems


def _window(c: Control) -> list[str]:
    problems = []
    for name, value in (("size", c.size), ("slot_bytes", c.slot_bytes)):
        if value & (value - 1):
            problems.append(f"control.{name}: {value} is not a power of two")
    if c.size < c.slot_bytes:
        problems.append(f"control.size: {c.size} is smaller than one slot of {c.slot_bytes}")
    if c.base % c.size:
        problems.append(f"control.base: {c.base:#x} is not a multiple of the size {c.size:#x}")
    if c.base + c.size > _ADDRESS_SPACE:
        problems.append(f"control: {c.base:#x} plus {c.size:#x} is beyond the 32-bit address space")
    return problems


def _timeouts(c: Control) -> list[str]:
    """Exactly one of the two ends a transfer that a device never answers."""
    owners = bool(c.bridge.timeout_cycles) + bool(c.decoder.timeout_cycles)
    where = "control.bridge.timeout_cycles and control.decoder.timeout_cycles"
    if owners == 0:
        return [f"{where}: both are 0, so the CPU could wait for ever"]
    return [f"{where}: only one may be set, or two answers could race"] if owners == 2 else []


def _devices(c: Control) -> list[str]:
    problems: list[str] = []
    slots = c.size // c.slot_bytes
    taken: dict[tuple[str, Any], str] = {}
    for i, d in enumerate(c.devices):
        path = f"control.devices[{i}]"
        me = f"{path} ({d.name})"
        if not _NAME.match(d.name):
            problems.append(f"{path}.name: {d.name!r} is not a lower-case identifier")
        elif d.name.startswith("soc_"):
            problems.append(f"{path}.name: {d.name!r} starts with soc_, which the generated header keeps for itself")
        if not 0 <= d.slot < slots:
            problems.append(f"{path}.slot ({d.name}): {d.slot} is outside slots 0 to {slots - 1}")
        elif d.slot >= _MAX_SLOTS:
            problems.append(f"{path}.slot ({d.name}): {d.slot}, but the decoder has {_MAX_SLOTS} at most")
        for what, value in (("name", d.name), ("slot", d.slot), ("irq", d.irq)):
            if value is None:
                continue
            first = taken.setdefault((what, value), me)
            if first != me:
                problems.append(f"{me}: {what} {value} is already used by {first}")
        kind = _DEVICES.get(d.kind)
        if kind is None:
            problems.append(f"{path}.kind ({d.name}): {d.kind!r} is not one of {', '.join(sorted(_DEVICES))}")
            continue
        if kind.bytes > c.slot_bytes:
            problems.append(f"control.slot_bytes: {c.slot_bytes} is too small for {me}, which decodes {kind.bytes}")
        if kind.interrupts and d.irq is None:
            problems.append(f"{path}.irq ({d.name}): missing, and {d.kind} raises an interrupt")
        elif not kind.interrupts and d.irq is not None:
            problems.append(f"{path}.irq ({d.name}): {d.irq}, but {d.kind} raises none")
        elif d.irq is not None and d.irq not in _IRQS:
            problems.append(f"{path}.irq ({d.name}): {d.irq} is outside {_IRQS[0]} to {_IRQS[-1]}")
        if kind.controller != (d.output is not None):
            problems.append(f"{path}.output ({d.name}): " + ("missing, and an interrupt controller drives the CPU" if kind.controller
                                                             else f"{d.output}, but {d.kind} is no interrupt controller"))
    controllers = [d.name for d in c.devices if d.kind in _DEVICES and _DEVICES[d.kind].controller]
    if len(controllers) != 1:
        problems.append(f"control.devices: one interrupt controller is needed, found {', '.join(controllers) or 'none'}")
    return problems
