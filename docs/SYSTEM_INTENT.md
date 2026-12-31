# System intent

Roadmap package G1 (`technical-roadmap.md`), milestone M95.

One JSON file says what a small system contains: the CPU, the clocks, and the
devices of one control window, each in a slot. `src/nirmaan/soc.py` turns it into
a resolved system, in which every device has its addresses and interrupt number.
Everything built later (decoder, C header, tables) is made from the resolved
system, so none of them can disagree with the others.

```python
from nirmaan import soc
system = soc.resolve(soc.loads(text))
system.text()   # canonical JSON: the same system is always the same bytes
```

## Rules

- A device in slot `n` owns the bytes from `base + n * slot_bytes` up to, but not
  including, `end`. The window is a power of two, its base is a multiple of its
  size, and it fits in 32 bits.
- A device that raises an interrupt has a number from 1 to 31, used once. Exactly
  one interrupt controller drives the CPU.
- Exactly one of the bridge and the decoder has a timeout. With none the CPU could
  wait for ever; with two, both could answer.
- An instance's path is `control.<name>`. It does not depend on order or slot.
- `intent_sha256` covers the intent with its object keys sorted. The order of the
  devices is kept, and counts.

## Refusals

`IntentError` lists every problem, each with its path and value, and with the
device's name: `control.devices[2] (gpio0): slot 1 is already used by
control.devices[1] (timer0)`. Only when the JSON itself or the shape of a field is
wrong are the other rules not reached. Nothing is written by `resolve`, so a
refused intent leaves nothing behind.

## Adding a device

`register_device(name, DeviceKind(...))` adds a kind. The resolver names none. A
test adds one and places it.

## Limits

- One control window, one clock for it, and the preset `mcu32-sim`. ROM, RAM and
  the CPU's adapter come with S0.
- `revision` is empty until a caller names the source of each component. A release
  must refuse an empty one; there is no release step yet.
