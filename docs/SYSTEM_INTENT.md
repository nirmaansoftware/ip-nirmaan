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
- A device sits in one of the first 32 slots, which is what `apb_decoder` takes. Its
  name is a lower-case identifier that does not start with `soc_`: the C header uses
  that beginning for the window and the clocks.
- A device may name a `clock` of its own, where the preset has two (`mcu32-dma-sim`). It
  keeps its slot and address; the hardware needs a crossing in front of it. The interrupt
  controller and the DMA controller stay on the clock of the window.
- An instance's path is `control.<name>`. It does not depend on order or slot.
- `intent_sha256` covers the intent with its object keys sorted. The order of the
  devices is kept, and counts.

## Refusals

`IntentError` lists every problem, each with its path and value, and with the
device's name: `control.devices[2] (gpio0): slot 1 is already used by
control.devices[1] (timer0)`. Only when the JSON itself or the shape of a field is
wrong are the other rules not reached. Nothing is written by `resolve`, so a
refused intent leaves nothing behind.

## What is made from it

```sh
nirmaan soc build docs/technical-roadmap/picorv32.json --out build/soc
nirmaan soc check docs/technical-roadmap/picorv32.json build/soc
```

| File | Contents |
|---|---|
| `resolved.json` | The resolved system, canonical |
| `address_map.h` | Base, size and interrupt of every device |
| `address_map.md` | The same as a table, with every hole |
| `control_decode.v` | A wrapper that gives each device its own named ports on `apb_decoder` |

An empty slot between devices has no device to answer, so the wrapper answers for it
at once, with an error. Behind the last device `apb_decoder` does the same.

`check` makes the files again and names the first line of each that differs, so a
file that is stale or was edited by hand is found. An output is one function in the
registry `soc.outputs`; `build` names none.

`apb_decoder` itself is not in this repository. The tests simulate the wrapper on a
small stand-in, `tests/fixtures/soc/apb_decoder_model.v`.

## Adding a device or a CPU

`register_device(name, DeviceKind(...))` adds a kind. The resolver names none. A
test adds one and places it. `register_cpu(name)` does the same for a CPU; what it
is made of is registered where the system is built (`register_core`).

## Limits

- One control window, one clock for it, and the preset `mcu32-sim`. ROM, RAM and
  the CPU's adapter come with S0.
- `revision` is empty until a caller names the source of each component. A release
  must refuse an empty one; there is no release step yet.
