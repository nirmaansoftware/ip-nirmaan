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

`_example/` is a worked example: a half adder with a self-checking testbench.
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

Truth tables and bit rows need no simulator:

```
python3 scripts/knowledge_draw.py truth-table --in a,b --out "sum=a ^ b" --out "carry=a & b" \
    --expect sum=0110 --expect carry=0001 --id ha-tt --label "Truth table of a half adder"
python3 scripts/knowledge_draw.py bits --value -56 --width 8 --signed --id b8 --label "Eight bits holding -56"
python3 scripts/knowledge_draw.py gate --type nand --in a,b --out y --expect y=1110 --id nand --label "A NAND gate"
python3 scripts/knowledge_draw.py gate --type nand --in a,b --out y --expect y=1110 --id nand \
    --label "NAND truth table" --format html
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

## Classes the drawings use

The drawings carry no colours. The kit's stylesheets colour them with the
site's custom properties (in a player, lines and text in the text colour,
shapes unfilled).
Classes: `kd` on every drawing, then `kd-tt`, `kd-gate`, `kd-circuit`, `kd-bits` or
`kd-wave`; truth tables `kd-tt-row` (with `data-in`, `data-out`), `kd-tt-bg`,
`kd-head`, `kd-cell`, `kd-in`, `kd-out`, `kd-rule`; gates `kd-gate-body`,
`kd-gate-back` (the extra curve of xor and xnor), `kd-bubble`, `kd-wire`,
`kd-name`, `kd-v`; circuits also `kd-g` (one gate, with `data-gate`), `kd-dot`
(a branch), `kd-net` (an inner net's name), `kd-state-table`; bit rows `kd-bitrow`, `kd-bit`, `kd-sign`, `kd-bit-box`,
`kd-bit-v`, `kd-idx`, `kd-w`, `kd-read`; waveforms `kd-cycle` (with
`data-cycle`, `data-t0`, `data-t1`, `data-x0`, `data-x1`, `data-values`),
`kd-slot`, `kd-sig`, `kd-clk`, `kd-sig-bit`, `kd-sig-bus`, `kd-name`,
`kd-line`, `kd-edge`, `kd-x`, `kd-z`, `kd-bus`, `kd-val`, `kd-tick`,
`kd-time`, `kd-cursor`; tables `kd-table`.
