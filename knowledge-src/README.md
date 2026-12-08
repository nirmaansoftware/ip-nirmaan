# knowledge-src: simulation sources and run records for knowledge lessons

Not deployed. Each lesson that shows a circuit's behaviour keeps its small
example here, in `knowledge-src/<slug>/`, beside its page in
`site/knowledge/<slug>/`. A lesson pull request should add or change only its
own folder here.

A folder holds:

- the Verilog or SystemVerilog files, byte-identical to any snippet on the
  page;
- `run.toml`: the inputs, the outputs to keep, the steps to run, and the
  pictures drawn from them;
- `run-record.json`: written by `scripts/knowledge_record.py`, never by hand;
- the kept outputs (for example a VCD file, with its `$date` emptied) and the
  pictures drawn from them by `scripts/knowledge_draw.py`.

`_example/` is a worked example: a half adder with a self-checking testbench,
and a state machine drawn from data (`detector.toml`).
The leading underscore keeps it out of the lesson namespace.

## run.toml

```toml
inputs = ["half_adder.v", "half_adder_tb.v"]
outputs = ["half_adder.vcd"]
steps = [
  ["verilator", "--lint-only", "-Wall", "-j", "1", "--timing", "half_adder_tb.v", "half_adder.v"],
  ["iverilog", "-g2012", "-Wall", "-o", "half_adder.vvp", "half_adder.v", "half_adder_tb.v"],
  ["vvp", "-n", "half_adder.vvp"],
]

[[picture]]
out = "half_adder-wave.svg"
argv = ["wave", "--vcd", "half_adder.vcd", "--signals", "half_adder_tb.a=a,...", "--id", "ha-wave", "--label", "..."]
```

A step is an argument list, never a shell line. Its first word is one of
`iverilog`, `vvp`, `verilator`, `yosys`. Verilator steps pass `-j 1`.

## Recording a run

```
python3 scripts/knowledge_record.py knowledge-src/<slug>
python3 scripts/knowledge_draw.py folder knowledge-src/<slug>
```

The first command copies the inputs to a temporary folder, runs the steps
there with one thread, `LC_ALL=C` and `TZ=UTC`, and writes the record: the
date, each tool's version line and where it came from, the environment, the
exact commands, exit codes, the sha256 of every input and kept output, and
each step's output with timestamps, wall times and absolute paths stripped.
A step longer than 120 lines keeps its first and last 60 lines as a marked
excerpt; `log_sha256` always covers the full stripped log. Tools come from the
OSS CAD Suite when one is found (`--suite DIR`, `$OSS_CAD_SUITE`,
`/opt/oss-cad-suite`, `~/oss-cad-suite`, `$RUNNER_TEMP/oss-cad-suite`),
otherwise from PATH. When a tool is missing the script says so, exits 3 and
writes nothing. When a step exits non-zero the later steps do not run; the
record is written and shows the failure, and the script exits 4.

The second command regenerates every `[[picture]]` from the kept outputs.

## Checking a run

```
python3 scripts/knowledge_record.py --verify knowledge-src/<slug>
python3 scripts/knowledge_draw.py folder knowledge-src/<slug> --check
```

`--verify` first compares the inputs and kept outputs with the record (no
tools needed), then runs the steps again and fails on any change in tool
version, exit code or stripped output. `--check` fails when a committed
picture differs from what the script draws now. Neither writes anything.

A record made on one machine verifies only where the same tool versions are
installed. Record a lesson's run with the versions CI uses, and copy the
record's tools and the output hash into the lesson's fact-check file. The
`_example` record is the exception for now: it was made with local tools
(Icarus Verilog 13.0, Verilator 5.052), CI checks it by its hashes only, and a
later pull request re-records it with CI's versions and adds a `--verify` step
to CI.

## Drawing without a run

Truth tables, K-maps (below), bit rows and number wheels need no simulator:

```
python3 scripts/knowledge_draw.py truth-table --in a,b --out "sum=a ^ b" --out "carry=a & b" \
    --expect sum=0110 --expect carry=0001 --id ha-tt --label "Truth table of a half adder"
python3 scripts/knowledge_draw.py bits --value -56 --width 8 --signed --id b8 --label "Eight bits holding -56"
python3 scripts/knowledge_draw.py gate --type nand --in a,b --out y --expect y=1110 --id nand --label "A NAND gate"
python3 scripts/knowledge_draw.py gate --type nand --in a,b --out y --expect y=1110 --id nand \
    --label "NAND truth table" --format html
python3 scripts/knowledge_draw.py bit-states --width 4 --id b4 --label "Every pattern of four bits"
```

The truth table is evaluated for every input row; `--expect` fails the command
when a column you wrote down disagrees. Add `--format html` to any command for
the same data as a table, the text equivalent of the picture.

`gate` draws one gate symbol (`and`, `or`, `xor`, `nand`, `nor`, `xnor` with 2
to 4 inputs, `not` with one) showing its first row, every input 0; with
`--format html` it writes that gate's truth table, from the same expression.
`--expect` checks the gate's column in either format.
Truth table rows in HTML carry `data-in`, `data-out` and `data-say` (the row in
words), and the symbol's value slots `data-kit-in` and `data-kit-out`: the
hooks the kit's gates player (`data-kit="gates"`, `site/README.md`) reads.

A lesson with drawings and no simulator run keeps them in `knowledge-src/<slug>/`
too: its `run.toml` holds only `[[picture]]` entries, and `knowledge_draw.py
folder <dir> --check` checks them. Such a folder is never passed to
`knowledge_record.py`, which needs inputs and steps.

`bit-states` writes a table of every pattern of 1 to 8 bits, in counting
order, read unsigned, signed and hex: the stored states of the kit's bit
register (`data-kit="bits"`, `site/README.md`). It costs about 1 KB at 4 bits,
5 KB at 6 and 19 KB at 8, so keep a lesson's register small. A bit row's value
slots carry `data-kit-v` (0 is the top bit) and its reading line
`data-kit-read`, the hooks the register writes the stored row into.

`bits` and `bit-states` both take `--readings`, a comma list drawn from
`unsigned`, `signed` and `hex` (shown in that order, each at most once; default
all three, the same bytes as before the option). A lesson taught before two's
complement draws its row and its table with `--readings unsigned,hex`, so the
reading line, the table's columns and what the register reads aloud carry no
signed value; give both drawings the same list. In a `[[picture]]` the option
goes in `argv` like any other. Unsigned and hex only saves 3,009 bytes on an
8-bit table (about 16 KB instead of 19 KB).

## K-maps

`kmap` draws the K-map of one output from the same truth table data as
`truth-table`: the same `--in`, one `--out NAME=EXPRESSION` and the same
`--expect` check. The worked example of dl-05 (`_example/worked-kmap.svg`):

```
python3 scripts/knowledge_draw.py kmap --in A,B,C \
    --out "F=~A & ~B & ~C | ~A & B & ~C | ~A & B & C | A & B & C" --expect F=10110001 \
    --group 0,2 --group 3,7 --id km --label "K-map of F ..."
```

It takes 2, 3 or 4 inputs. The first half of them (rounded down) name the rows
and the rest the columns, both in Gray order (00, 01, 11, 10), so neighbouring
cells differ in one input and the left and right (and top and bottom) edges are
neighbours. Each cell shows its value and its truth table row (`m3`), and
carries `data-row`, `data-in` and `data-value` from that row.

`--group ROWS` (repeatable; groups are numbered from 0 in the order given)
lists the truth table rows of one group. The command fails, drawing nothing,
unless every group has 1, 2, 4, 8 or 16 cells, forms a rectangle on the map
with the edges wrapping, and covers only 1s. A group is drawn as a rounded loop
(one that wraps is open pieces at the edges it crosses), carries `data-group`,
`data-cells` and `data-term` (its product term, `A'C'`), and the sum of the
terms is written under the map (`F = A'C' + BC`). Groups are not required to
be minimal or to cover every 1, so a page can show a redundant group (dl-05's
Try it). With `--format html` the map is a table (`BC = 00` column heads,
`A = 0` row heads, cells `m3: 1`), then the groups as a list and the sum line.

`kmap --answer K` marks group K and the sum line for a predict moment (below).
`--steps` numbers the SVG's parts for the kit's stepper (`site/README.md`,
"Knowledge kit") with `data-kit-at`: the cell of row k at step k, then group g
at step 2 ** inputs + g. `truth-table --steps` gives row k step k, so a table
drawn beside the map in the same stepper lights the row as its cell lights.
Such a stepper has 2 ** inputs + groups items. `--steps` is refused with
`--format html`, because a stepper's tappable parts outside the picture are
buttons. Without either option the drawing keeps its bytes.

## Marking the answer of a predict moment

A page pastes a drawing byte for byte, so the drawer itself marks the part
that answers a predict question with `data-kit-answer`, the kit's predict
mode (`site/README.md`, "predict mode"). Without these options every drawing
keeps the same bytes as before them.

- `wave --answer NAME` (repeatable): NAME is a drawn signal, as its label
  (the `data-signal` value: `carry` for `half_adder_tb.carry=carry`, `q` for
  a plain `top.q`). The SVG's `g.kd-sig[data-signal="NAME"]` gets
  `data-kit-answer=""`, and with `--format html` that signal's column does:
  its `th` and every `td` under it. Step, time and the other signals stay
  visible. A name that is not drawn is refused (exit 2).
- `bits --answer read` marks only the reading line (`text.kd-read`, with
  `data-kit-read`, in the SVG; `p.kd-read` with `--format html`), so the bits
  stay visible while the reader predicts. `bit-states --answer read` marks
  the reading columns (their `th` and every `td`), never the `bits` column of
  patterns.
- `kmap --answer K` (repeatable): group K (counted from 0) gets the mark,
  its `g.kd-km-group` in the SVG and its `li` with `--format html`, and so
  does the sum line (`kd-read`), which names every term. The cells stay
  visible. K must be a group given with `--group` (exit 2 otherwise).
- `--answer-for ID`, with any `--answer`, writes `data-kit-answer="ID"`
  instead of the bare mark, for a drawing outside the predict player `ID`
  (for example a bit register beside a predict stepper). ID starts with a
  letter, then letters, digits, `-` or `_`; `--answer-for` alone is refused.

In a `[[picture]]` the options go in `argv`, and `folder --check` compares the
marked bytes like any others. Mark the picture and its `--format html` table
the same way, or the table gives the answer away.

## Number wheels

```
python3 scripts/knowledge_draw.py wheel --width 4 --from 6 --add 3 --highlight 1 \
    --id wh4 --label "A 4-bit number wheel"
```

`wheel` draws every pattern of `--width` bits (3, 4 or 5) round a circle,
0000 at the top and counting up clockwise, each labelled with its bits, its
unsigned value and its two's complement value (outer, middle and inner ring;
5-bit labels run along the spokes). Two cuts mark the wraps: unsigned between
all ones and all zeros, signed between the largest positive and the most
negative value. `--highlight` marks values (decimal, `0b` or `0x`; either
reading of a pattern names it). `--from V --add K` draws one step: an arrow K
places round (clockwise when K is positive) and three lines under the wheel,
the sum in bits, then the unsigned and the signed reading with carry out and
overflow. Each place carries `data-bits`, `data-unsigned` and `data-signed`;
the step carries `data-from`, `data-add`, `data-to`, `data-carry` and
`data-overflow`. The spacing assumes monospace text of at most 12 px; the
drawing is at most 390 units wide. With `--format html` the wheel is a table
in the same order, with a note on each marked place and each wrap.

## Windows and marked times over a waveform

A timing check (setup and hold) lays windows over a recorded run. The windows
are not simulated: they come from stored numbers, so the drawing carries the
lesson's own caption line saying so.

```
python3 scripts/knowledge_draw.py wave --vcd run.vcd --signals clk,d,q --clock clk \
    --window 18:20:setup --window 20:21:hold --mark "21:latest d" --mark "20:earliest d" \
    --note "The check, drawn from the stored numbers; not simulated behaviour" --id cft --label "..."
```

- `--window START:END:LABEL` (repeatable, at most 4): shades START to END
  over the signal rows (`rect.kd-win`), with a bracket over that span
  (`path.kd-dim`) and the label (`text.kd-ann`) in its own row above the
  signals.
- `--mark TIME:LABEL` (repeatable, at most 4): an arrow (`path.kd-mark`)
  from its own row down to the time axis at TIME, with its label.
- `--note TEXT` (1 to 120 characters): required with either, refused without
  them. It is drawn as visible text under the time axis (`text.kd-note`,
  wrapped to the drawing's width).

Times are whole numbers in the VCD's own units (the `#` times, as for `--from`
and `--to`); START must be before END, and every time must lie inside the
drawn time range, ends included, or the command says which option is outside
and exits 2. A label is 1 to 24 characters. The label, not a colour, says
which window is which; the kit shades a window with the text colour at low
opacity (`wave.css`), so it reads in light and dark themes.

The text alternative carries the overlay in words: the SVG's `aria-label`
(and, with `--format html`, the table's caption) is the `--label` followed by
the note, then "Shaded windows: setup from 18 ns to 20 ns; hold from 20 ns to
21 ns." and "Marked times: latest d at 21 ns; earliest d at 20 ns." Rows,
steps and the cursor's points do not change, so the wave kit works as before.
In a `[[picture]]` the options go in `argv` like any other (one list item per
word: `"--window", "18:20:setup"`). Without them every drawing keeps the same
bytes as before the options.

## State machines

A state diagram needs no simulator either. Write the machine as a small TOML
file and list it as a `[[picture]]` (`_example/detector.toml` is a Moore
machine that finds 1, 0, 1):

```toml
kind = "moore"                  # or "mealy"
inputs = ["x"]                  # at most 6
outputs = ["y"]
reset = "A"
sequence = ["1", "0", "1"]      # the input bits of each clock, in input order
states = [{ name = "A", out = "0" }, ...]          # Moore: out on each state
transitions = [{ from = "A", to = "B", on = "1" }, ...]
# Mealy: no out on states; each transition has out. "on" is a pattern of
# 0, 1 and - (any), or a list of them; one transition per pair of states.
```

```
python3 scripts/knowledge_draw.py fsm --spec detector.toml --id det --label "..."
python3 scripts/knowledge_draw.py fsm --spec detector.toml --id det --label "..." --format html
```

The data is checked for every state and every input value: exactly one
transition must match, or the command fails. The SVG puts up to 8 states on a
circle with straight arrows (curved when two states point at each other); the
table has one row per clock of the sequence, with the state during the clock,
the input, the output (a Moore output from the state, a Mealy output from the
transition) and the state after the clock edge. The kit's `data-kit="fsm"`
player (`site/README.md`, "Knowledge kit") steps through those rows; a page
using it links `fsm.css` after `kit.css` and `fsm.js` after `core.js`.

## Circuits of gates

`circuit` draws a small circuit from a TOML netlist, and with `--format html`
writes its table of rows:

```
python3 scripts/knowledge_draw.py circuit --netlist mux2.toml --id mux2 --label "A 2-to-1 multiplexer ..."
python3 scripts/knowledge_draw.py circuit --netlist mux2.toml --id mux2 --label "Every row" --format html
```

```toml
inputs = ["s", "i0", "i1"]       # 1 to 6 input nets, top bit first in the table
outputs = ["y"]                  # 1 to 6 nets driven by gates, drawn at the right edge
expect = { y = "00110101" }      # optional: an output's column, row 0 first; any difference fails

[[gate]]                         # 1 to 12 gates
id = "ns"                        # the gate's name is the name of the net it drives
type = "not"                     # and, or, xor, nand, nor, xnor (2 to 4 inputs) or not (1)
in = ["s"]                       # its input nets, top pin first
col = 0                          # optional: its column, counted from 0 at the left
```

Net names are plain names (letters, digits, `_`), not Python words such as
`or` or `in`. Every net must be driven (an input or a gate) and go somewhere (a
gate input or an output). A gate without `col` sits one column right of the
gates driving it, so give `col` to line gates up (both AND gates of a
multiplexer in one column) and to every gate of a loop. Within a column, gates
stack top to bottom in the order they are listed: reorder them to untangle
wires. When no layout keeps two nets' wires apart, the command says so and
draws nothing.

A circuit without a loop is evaluated for every input row. A circuit with a
loop (an S-R latch) is refused unless it lists its states:

```toml
[[state]]                        # the first state: every input 0
in = { s = 0, r = 0 }
out = { q = 0, qn = 1 }

[[state]]
in = { s = 1, r = 0 }
out = { q = 1, qn = 0 }
```

The first state's outputs are the starting values. From there the command
flips one input at a time, from every state it reaches, and steps the circuit
(every gate at once) until nothing changes; a circuit still changing after
twice its number of gates, plus two, steps fails. The states reached
must be exactly the states listed: a press that reaches one not listed, or a
listed one never reached, fails. So the table holds every state a reader can
reach by pressing the inputs, and only those.

The picture shows the first row. Each net has one value slot,
`data-kit-net="name"` (beside the input's name, at a gate's output, or beside
the output's name), and its wire and branch dots carry `data-kit-wire="name"`,
with `is-on` while the net is 1. Each table row carries `data-in`, `data-out`,
`data-say` and `data-nets` (every net, inputs first, then gates in the order
listed: `data-nets="s=0 i0=1 i1=0 ns=1 a0=1 a1=0 y=1"`); a state also carries
`data-from`, the rows one press away from it. In a gates player
(`data-kit="gates"`) the buttons pick the stored row, which fills the slots
and lights the wires; with `data-from`, a press moves only to a row whose
`data-from` names the row shown. Examples: `_example/mux2.toml`,
`_example/full_adder.toml`, `_example/sr_latch.toml`.

## Schematics

`schematic` draws a small electrical circuit and solves it at build time, so
every voltage, current, power and charge on the page is worked out, never
typed (electricity-for-chips, ec-01 to ec-05):

```
python3 scripts/knowledge_draw.py schematic --schematic loop.toml --id ec01-loop --label "A loop ..."
python3 scripts/knowledge_draw.py schematic --schematic loop.toml --id ec01-loop --label "Its values" --format html
```

```toml
show = ["voltages", "currents"]  # optional, any of: voltages, currents, powers, charges
solve = true                     # optional; false draws and labels without solving

[[node]]                         # 1 to 12 nodes on a coarse grid; one is named gnd
name = "p"
x = 0                            # whole numbers 0 to 12; one unit is 120 drawing units
y = 0

[[part]]
kind = "source"                  # see the kinds below
a = "p"                          # a source's a end is its + terminal
b = "gnd"
value = 1.5
label = "V1"                     # letters, digits and _; every part but a wire needs one

[[state]]                        # optional: one stored state each, the file's values plus "set"
name = "Switch open"             # optional caption, drawn over the state
set = { S1 = { closed = false } }
```

The kinds, with their own keys:

- `source`: `value` in volts; V(a) - V(b) = value.
- `resistor`: `value` in ohms, above 0.
- `capacitor`: `value` in farads, or `kappa`, `area` (m²) and `gap` (m) instead,
  and the drawer computes C = kappa x 8.85 x 10^-12 x area / gap (K13); optional
  `stored`, its voltage V(a) - V(b). Q = CV.
- `switch`: `closed = true` or `false`.
- `ammeter` and `voltmeter`: no keys; each shows its reading, the current from
  a to b or V(a) - V(b).
- `wire`: optional `bend = "x"` (the default: along the row first) or `"y"`.

Numbers are exact: TOML floats are read as their decimal text into fractions,
so 1.68e-8 is 168/10^10, not the nearest binary float.

Layout: a part joins two nodes on one row or column and may not pass over
another node; a wire may bend once. Solving, state by state: closed switches,
ammeters and wires are 0 ohm and merge their nodes; open switches and
voltmeters are open; a capacitor is open, or a source at its `stored` voltage;
then modified nodal analysis in fractions. The command refuses, saying why: a
floating node (no path to gnd through a source, a resistor or a charged
capacitor; an empty capacitor behind an open switch is one, so give it a
`stored` voltage), a loop of sources and 0 ohm parts (a source shorted by a
wire is one), more than 12 nodes, a part off its row or column, and unknown
kinds or keys. A `[[state]]` changes values and switch positions only, never
`kind`, `a`, `b`, `label` or `bend`: a different circuit is its own
`[[picture]]`, and the stepper steps between drawings.

Values are SI to 3 significant figures (`750 mV`, `1.33 mA`, `8.85 pF`). The
SVG holds one `g.kd-sch-state` per state, id `<id>-s<n>`, stacked top to
bottom so every state shows with scripts off. Each part is a `g.kd-part` with
`data-part`, `data-kind`, `data-a` and `data-b` (a switch also `data-closed`),
its label and value beside it; `show` adds the node voltages (once per merged
node, never gnd), currents as conventional arrows (`I = 3 mA`), powers
(`P = 250 µW` for a resistor, `gives` or `takes` for a source) and charges
(`Q = 2 fC`). With `--format html` the same values are a table: one row per
labelled node and per part (not wires) and state, `tr[data-state][data-item]`,
the current written with its direction (`3 mA, a to q`).

Part kinds are a registry, `PART_KINDS` in `knowledge_draw.py`: kind to
`PartKind(draw, stamp, keys, text, reads, farads)`. The stamp says what a part
is to the solver in one state (open, 0 ohm, a resistance or a source); a kind
without one (a diode, say) is drawn only, in a file with `solve = false`.
Adding a kind adds one entry and changes nothing else
(`tests/test_knowledge_draw_schematic.py` adds one). Example:
`_example/loop.toml`, ec-01's loop, closed and open.

## Plots

`plot` draws curves computed from an equation at build time, never by hand, so
every point, mark and label on the page is worked out (electricity-for-chips,
ec-03 to ec-07):

```
python3 scripts/knowledge_draw.py plot --spec rc.toml --id ec04-rc --label "The voltage on ..."
python3 scripts/knowledge_draw.py plot --spec rc.toml --id ec04-rc --label "Its marks" --format html
```

```toml
samples = 241                    # optional, 2 to 2001 points from x min to x max

[x]                              # both axes: a quantity, a unit, min, max and tick
quantity = "time"
unit = "s"
min = 0
max = 5e-10
tick = 1e-10                     # must divide max - min; at most 20 ticks

[y]
quantity = "voltage"
unit = "V"
min = 0
max = 1
tick = 0.2

[[series]]                       # 1 to 6 curves
name = "v"                       # letters, digits and _; marks and states name it
label = "v(t)"                   # optional: drawn at the curve's right end (default: name)
model = "rc"                     # see the models below; the rest are the model's keys
hidden = false                   # optional: true computes it, for a sum, but does not draw it
vf = 1.0
r = 2000
c = 50e-15

[[mark]]                         # up to 12: a dot on a curve, its guides to the axes, a label
series = "v"
label = "τ"
x = 1e-10                        # an x to evaluate, or y = 0.9: a y to solve for

[[hline]]                        # up to 6 each: y = ... for [[hline]], x = ... for [[vline]]
y = 0.5
label = "halfway"

[[band]]                         # up to 6: x = [from, to] or y = [from, to]
x = [1.05e-11, 2.303e-10]
label = "10% to 90%"

[[read]]                         # up to 4: how a receiver reads the curve at given x, one row each
series = "v"
label = "bit"                    # 1 to 8 characters: it heads the row under the plot
x = [1e-10, 2e-10, 3e-10]        # 1 to 24 samples, rising, at least (max - min) / 40 apart
vil = 0.35                       # with vih: 0 at or below vil, 1 at or above vih, else not certain
vih = 0.65                       # or line = 0.5 alone: 1 at or above it, else 0

[[state]]                        # optional: one stored state each, the file's values plus "set"
name = "R = 4 kΩ"
set = { v = { r = 4000 } }
```

The models, with their keys:

- `rc`: a step at `t0` (default 0) from `v0` (default 0) towards `vf` through
  `r` ohms into `c` farads (both above 0); `quantity` is `voltage` (the
  default), `current`, `supply-energy`, `stored-energy` or `heat`:
  v = vf + (v0 - vf)e^(-(t - t0)/rc), i = (vf - v0)/r e^(-(t - t0)/rc),
  supply energy vf c (v - v0), stored energy c (v^2 - v0^2)/2, and heat, their
  difference. Before `t0` nothing moves: v = v0, no current, no energy. Its
  inverse is t = t0 + rc ln((v0 - vf)/(v - vf)), after finding the v at
  which the quantity has the value asked for (for an energy that two voltages
  share, the one met first on the way from v0).
- `line`: y = `intercept` (default 0) + `slope` x; its inverse is exact.
- `steps`: ideal levels: `at` (a rising list of x) and `level` (as many y);
  y is the level of the last step at or before x, and the first level before
  the first step. No inverse.
- `sines`: `offset` (default 0) plus one term per entry of the lists
  `amplitude`, `period` (each above 0) and `phase` (in degrees), all the same
  length: y = offset + the sum of amplitude sin(360 x / period + phase).
  `phase = [90]` is a cosine. No inverse.
- `sum`: `of = ["sent", "noise"]`, two other series, added point by point;
  where either jumps, the sum jumps too, upright. Either may be `hidden`, and
  a hidden series may leave the y axis (noise centred on 0 V). No inverse.

`rc` is computed in floating point (within 1e-9 of the closed form); `line`
and `steps` exactly in fractions; `sines` exactly where the sine is 0, ±1/2 or
±1 (whole twelfths of a turn, so a quarter period lands exactly on a peak) and
in floating point elsewhere; `sum` exactly when both parts are exact. Numbers are read as decimal text, as in a
schematic. A `[[mark]]` gives `x` (the curve's y there is computed) or `y` (the
model's inverse solves for x); a y on a model with no inverse, a y the curve
never reaches, and an x outside the x axis, given or solved, are refused. A
curve that leaves the y axis is refused too: pick the axis to fit it. A
`[[state]]` changes a series' own keys only, never its `name`, `label` or
`model`; the axes, lines, bands and marks stay, so a mark at a y moves with the
curve (ec-04's Try it: halfway at 34.7, 69.3 and 139 ps). A `hidden` series is
never drawn, marked or read, and no state may change whether it is hidden;
at least one series is drawn.

A `[[read]]` samples a drawn series at each `x` and reads the value as a
receiver would, comparing exactly: with `vil` and `vih` (vil below vih),
v <= VIL reads 0, v >= VIH reads 1 and anything between is "not certain"; with
one `line`, v >= line reads 1 and below it 0 (ec-06). It draws no lines of its
own: show VIL and VIH with `[[hline]]` or a `[[band]]`.

The SVG holds one `g.kd-pl-state` per state, id `<id>-s<n>`, stacked top to
bottom so every state shows with scripts off, each with its own axes, SI tick
labels (`100 ps`, `200 mV`) and, when states have names, its caption. A curve
is one `polyline.kd-pl-curve` of `samples` points, coordinates to 0.1 units,
plus two points at each jump (a step's edge, an `rc` current at `t0`) in
place of the sample there, so an edge is upright. A mark is a `g.kd-pl-mark`
(id `<id>-s<n>-m<k>`, with `data-series`, `data-label`, `data-at` and
`data-value`), its label the computed value: `τ: 632 mV` for an x, `0.9: 230 ps`
for a y. A line's label carries its value (`halfway, 500 mV`). Labels are placed
clear of the curves, guides, lines and other labels where they fit; the
spacing assumes monospace text of at most 12 px, as for wheels. Under the
picture is the caption "Drawn to explain; not a simulation run", also added
to the `aria-label` (and to the table's caption) after `--label`. With
`--format html` the marks are a table, one `tr[data-state][data-mark]` per
mark and state: the state, the series, the mark, x and y.

Each read is a `g.kd-pl-read` (id `<id>-s<n>-r<k>`, with `data-series`,
`data-label`, and `data-line` or `data-vil` and `data-vih`) holding one
`g.kd-pl-sample` per x (`data-at`, `data-value`, and `data-read`: `0`, `1` or
`not certain`): a guide from the x axis up to a dot on the curve, and the read
value in a row under the axis, headed by the read's label, `?` for not
certain. The x tick labels move down one row per read. When any read has VIL
and VIH, "?: not certain" sits at the right of the caption line. In the html
table, a plot with reads gains a `read` column (empty for marks) and one
`tr[data-state][data-read][data-sample]` per sample, named after the read and
its number (`read 1`); the third column is then headed "Mark or sample".

Models are a registry, `PLOT_MODELS` in `knowledge_draw.py`: name to
`PlotModel(evaluate, params, inverse, choices, check, jumps)`. `params` maps
each numeric key to its default (`None` when required, `list` for a list of
numbers), `choices` each word-valued key to its allowed words, and `uses` the
keys whose value is a list of other series' names (as `sum`'s `of`): the core
resolves them, refusing a name that is not a series or a chain that comes back
round, and hands the model each named series' `model` and `params`. Adding a
model adds one entry and changes nothing else (`tests/test_knowledge_draw_plot.py`
adds one; `tests/test_knowledge_draw_plot_signals.py` adds one over other
series). Examples: `_example/rc.toml`, ec-04's RC charge with marks at τ and
0.9 V; `_example/noise.toml`, ec-07's noisy 0, 1, 0, a `sum` of hidden `steps`
and `sines`, read against VIL and VIH with 0.2 V and then 0.3 V of noise.

## Classes the drawings use

The drawings carry no colours. The kit's stylesheets colour them with the
site's custom properties (in a player, lines and text in the text colour,
shapes unfilled; `kd-wave` in `site/knowledge/kit/v1/wave.css`, `kd-fsm` in
`fsm.css`).
Classes: `kd` on every drawing, then `kd-tt`, `kd-kmap`, `kd-gate`, `kd-circuit`,
`kd-bits`, `kd-wheel`, `kd-wave`, `kd-fsm`, `kd-schematic` or `kd-plot`; truth tables `kd-tt-row` (with `data-in`, `data-out`),
`kd-tt-bg`, `kd-head`, `kd-cell`, `kd-in`, `kd-out`, `kd-rule`; K-maps `kd-km-head`,
`kd-km-rows`, `kd-km-cols`, `kd-km-code` (a Gray code), `kd-km-cell` (with
`data-row`, `data-in`, `data-value`), `kd-km-box`, `kd-km-m` (the row, `m3`),
`kd-km-v` (the value), `kd-km-group` (with `data-group`, `data-cells`,
`data-term`), `kd-km-loop` (an outline: give it no fill), `kd-read` (the sum
line), and with `--format html` `kd-km-table` and `kd-km-groups`; gates `kd-gate-body`,
`kd-gate-back` (the extra curve of xor and xnor), `kd-bubble`, `kd-wire`,
`kd-name`, `kd-v`; circuits also `kd-g` (one gate, with `data-gate`), `kd-dot`
(a branch), `kd-net` (an inner net's name), `kd-state-table`; bit rows `kd-bitrow`, `kd-bit`, `kd-sign`, `kd-bit-box`,
`kd-bit-v`, `kd-idx`, `kd-w`, `kd-read`; number wheels `kd-wh-ring` (a
circle: give it no fill), `kd-wh-pos` (plus `kd-wh-on`, `kd-wh-from`,
`kd-wh-to`), `kd-wh-dot`, `kd-wh-b`, `kd-wh-u`, `kd-wh-s`, `kd-wh-key`,
`kd-wh-wrap` (plus `kd-wh-wrap-signed` or `kd-wh-wrap-unsigned`),
`kd-wh-cut`, `kd-wh-note`, `kd-wh-step`, `kd-wh-arc` (no fill), `kd-wh-head`;
waveforms `kd-cycle` (with
`data-cycle`, `data-t0`, `data-t1`, `data-x0`, `data-x1`, `data-time`,
`data-values`), `kd-slot`, `kd-sig`, `kd-clk`, `kd-sig-bit`, `kd-sig-bus`,
`kd-name`, `kd-line`, `kd-edge`, `kd-x`, `kd-z`, `kd-bus`, `kd-val`,
`kd-tick`, `kd-time`, `kd-cursor` (drawn at x = 0, hidden until the wave kit
moves it), and with an overlay `kd-win`, `kd-dim`, `kd-mark`, `kd-ann`, `kd-note`; state machines `kd-state` (with `data-state`), `kd-node`,
`kd-sname`, `kd-sout`, `kd-arc` (with `data-t`, `data-from`, `data-to`),
`kd-edge`, `kd-head`, `kd-cond`, `kd-init`, and table rows `tr[data-step]`
(with `data-clock`, `data-state`, `data-in`, `data-out`, `data-t`,
`data-next`); schematics `kd-sch-state`, `kd-part` (plus `kd-part-<kind>`),
`kd-wire`, `kd-sym` (a symbol's outline: give it no fill), `kd-sign`,
`kd-dot`, `kd-ground`, `kd-sch-m` (a meter's letter), `kd-sch-name`,
`kd-sch-read`, `kd-sch-v` (a node voltage), `kd-sch-i` (a current arrow:
`kd-sch-arrow` and `kd-head`), `kd-sch-caption`, and with `--format html`
`kd-sch-table`; plots `kd-pl-state`, `kd-pl-caption`, `kd-pl-title`,
`kd-pl-tick`, `kd-tick`, `kd-pl-axis`, `kd-pl-series` (with `data-series`,
`data-model`), `kd-pl-curve` (a polyline: give it no fill), `kd-pl-name`,
`kd-pl-band` (with `data-axis`, `data-from`, `data-to`), `kd-pl-area`,
`kd-pl-hline` and `kd-pl-vline` (with `data-y` or `data-x`), `kd-pl-rule`,
`kd-pl-mark`, `kd-pl-guide`, `kd-dot`, `kd-pl-ann`, `kd-pl-read` (with
`data-series`, `data-label`, and `data-line` or `data-vil` and `data-vih`),
`kd-pl-sample` (with `data-at`, `data-value`, `data-read`), `kd-pl-bit`,
`kd-note`, and with
`--format html` `kd-pl-table`; tables `kd-table`, with `tr[data-cycle]` rows.

A waveform becomes a cursor with the kit's `data-kit="wave"` (`site/README.md`,
"Knowledge kit"): put the drawn SVG and its `--format html` table inside one
element with that attribute, Previous and Next buttons and a readout, and link
`wave.css` after `kit.css` and `wave.js` after `core.js`.
