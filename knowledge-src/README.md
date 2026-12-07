# knowledge-src: simulation sources and run records for knowledge lessons

Not deployed. Each lesson that shows a circuit's behaviour keeps its small
example here, in `knowledge-src/<slug>/`, beside its page in
`site/knowledge/<slug>/` (council record 2026-12-07, C17 and C21). A lesson
pull request may add or change only its own folder here.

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
installed. Record with the versions CI uses, and copy the record's tools and
the output hash into the lesson's fact-check file.

## Drawing without a run

Truth tables, bit rows and number wheels need no simulator:

```
python3 scripts/knowledge_draw.py truth-table --in a,b --out "sum=a ^ b" --out "carry=a & b" \
    --expect sum=0110 --expect carry=0001 --id ha-tt --label "Truth table of a half adder"
python3 scripts/knowledge_draw.py bits --value -56 --width 8 --signed --id b8 --label "Eight bits holding -56"
```

The truth table is evaluated for every input row; `--expect` fails the command
when a column you wrote down disagrees. Add `--format html` to any command for
the same data as a table, the text equivalent of the picture.

### Number wheels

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

## Classes the drawings use

The drawings carry no colours. The kit stylesheet colours them with the site's
custom properties. Classes: `kd` on every drawing, then `kd-tt`, `kd-bits`,
`kd-wheel` or `kd-wave`; truth tables `kd-tt-row` (with `data-in`, `data-out`), `kd-tt-bg`,
`kd-head`, `kd-cell`, `kd-in`, `kd-out`, `kd-rule`; bit rows `kd-bitrow`,
`kd-bit`, `kd-sign`, `kd-bit-box`, `kd-bit-v`, `kd-idx`, `kd-w`, `kd-read`;
number wheels `kd-wh-ring` (a circle: give it no fill), `kd-wh-pos` (plus
`kd-wh-on`, `kd-wh-from`, `kd-wh-to`), `kd-wh-dot`, `kd-wh-b`, `kd-wh-u`,
`kd-wh-s`, `kd-wh-key`, `kd-wh-wrap` (plus `kd-wh-wrap-signed` or
`kd-wh-wrap-unsigned`), `kd-wh-cut`, `kd-wh-note`, `kd-wh-step`, `kd-wh-arc`
(no fill), `kd-wh-head`;
waveforms `kd-cycle` (with `data-cycle`, `data-t0`, `data-t1`, `data-x0`,
`data-x1`, `data-values`), `kd-slot`, `kd-sig`, `kd-clk`, `kd-sig-bit`,
`kd-sig-bus`, `kd-name`, `kd-line`, `kd-edge`, `kd-x`, `kd-z`, `kd-bus`,
`kd-val`, `kd-tick`, `kd-time`, `kd-cursor`; tables `kd-table`.
