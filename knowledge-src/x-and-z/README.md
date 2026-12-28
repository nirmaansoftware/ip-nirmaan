# X and Z in simulation: sources and runs

Not deployed. What the pictures and code on /knowledge/x-and-z/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/x-and-z --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (Icarus Verilog and Verilator from the OSS CAD Suite CI pins).

- `counter.sv`: the course's 4-bit counter, 0 to 9 and back to 0, with a synchronous reset `rst` and an
  enable `en`; the correct version, without tb-03's planted wrap bug. Not shown on the page (described in
  words).
- `counter_tb.sv`: the bench, shown on the page byte for byte. Parameter `RESET` = 0 (default) never pulses
  `rst`: the "no-reset" run, which writes `no_reset.vcd`. `RESET` = 1 (`iverilog -P counter_tb.RESET=1`)
  holds `rst` at 1 until 10 ns: the "with-reset" run (Try it), which writes `with_reset.vcd`. A reference
  model `expected` starting at 0; two compares kept as signals, `ne = (count != expected)` and
  `cne = (count !== expected)`; two checkers at every falling edge from 10 to 100 ns; a last line with the
  checks and both error counts, PASS only when both counts are 0.
- `x_table_tb.sv`: shown on the page byte for byte, labelled "Wrong on purpose: lint reports UNDRIVEN".
  A multiplexer `y = s ? 4'b0110 : 4'b0100` with s set to 0, 1, then x; a wire with one driver, one with
  two drivers that disagree, one with none, and a gate reading the undriven wire. Writes `x_table.vcd`;
  prints the values and PASS. Its Verilator lint is the run's last step, with `-Wno-fatal`.
- `checks_tb.sv`: not on the page. Runs the values the page states without showing a run (`x & 1`,
  `x | 0`, a value with x and z kept in a variable of 0s and 1s) and the Check yourself answers (Q1 to Q3).
- `no-reset.svg`, `no-reset.html`: the central picture and its table, one cursor point per rising edge from
  5 to 95 ns, `ne` and `cne` marked as the predict answer.
- `x-table.svg`, `x-table.html`: the x-table run, change by change, `y` in binary (stops 1 and 3).
- `with-reset.html`: the with-reset run at each rising edge, as the drawer's table (Try it).
- `run-record.json`: written by `knowledge_record.py`.

The page also shows the last line of the no-reset run, the four value lines of the x-table run and the
last line of the with-reset run, each copied unchanged from the record.

## Recomputing every number on the page

The script below shares no code with the drawer or the recorder. It models the four values with a few
rules written from the sources (AND, OR, the conditional operator, `!=`, `!==`, a wire's drivers, a
variable that keeps only 0 and 1), replays the counter and both checkers edge by edge, reads the three VCDs
with its own parser, and checks the page's code blocks, printed lines and quiz answers against the record.
From the repository root:

```
sed -n '/^```python$/,/^```$/p' knowledge-src/x-and-z/README.md | sed '1d;$d' | python3 -
```

It prints each fact it confirms and exits 0, or stops at the first that fails.

```python
# Independent recomputation for /knowledge/x-and-z/. No import from the repository.
import html, json, re, sys
from pathlib import Path

D = Path("knowledge-src/x-and-z")
PAGE = Path("site/knowledge/x-and-z/index.html").read_text()
REC = json.loads((D / "run-record.json").read_text())
LOG = {s["command"]: s["output"] for s in REC["steps"]}


def ok(cond, what):
    if not cond:
        sys.exit(f"FAILS: {what}")
    print("holds:", what)


def known(b):
    return b in "01"


def and_(a, b):
    return "0" if "0" in (a, b) else "1" if a == b == "1" else "x"


def or_(a, b):
    return "1" if "1" in (a, b) else "0" if a == b == "0" else "x"


def ne(a, b):  # logical inequality of equal-width bit strings
    if any(known(p) and known(q) and p != q for p, q in zip(a, b)):
        return "1"
    return "x" if any(not known(c) for c in a + b) else "0"


def cne(a, b):  # case inequality: x and z compared as values
    return "1" if a != b else "0"


def mux(s, a, b):
    if s == "1":
        return a
    if s == "0":
        return b
    return "".join(p if p == q and known(p) else "x" for p, q in zip(a, b))


def wire(*drivers):
    vals = set(drivers)
    return "z" if not vals else drivers[0] if len(vals) == 1 else "x"


def two_state(v):
    return "".join(c if known(c) else "0" for c in v)


def taken(cond):  # an if takes its branch only on 1
    return cond == "1"


# Stops 1 to 4, the worked example and Q1 to Q3, Q5.
ok(and_("x", "0") == "0" and or_("x", "1") == "1", "x & 0 = 0 and x | 1 = 1")
ok(and_("x", "1") == "x" and or_("x", "0") == "x", "x & 1 = x and x | 0 = x")
ok(mux("x", "0110", "0100") == "01x0", "s = x: s ? 0110 : 0100 gives 01x0 (only bit 1 differs)")
ok(mux("x", "0110", "0110") == "0110", "Q2: s ? 0110 : 0110 gives 0110")
ok(mux("x", "1010", "1001") == "10xx", "Q3: s ? 1010 : 1001 gives 10xx")
ok(mux("0", "0110", "0100") == "0100" and mux("1", "0110", "0100") == "0110", "s = 0 picks 0100, s = 1 picks 0110")
ok(wire("1") == "1" and wire("1", "0") == "x" and wire() == "z", "one driver 1, two disagreeing x, none z (Q5)")
ok(and_(wire(), "1") == "x", "a gate reading a z input gives x")
ok(ne("0x11", "0111") == "x" and cne("0x11", "0111") == "1", "0x11 != 0111 is x, !== is 1")
ok(ne("1x01", "0000") == "1", "1x01 != 0000 is 1 (a known bit differs)")
ok(ne("10x1", "1001") == "x" and cne("10x1", "1001") == "1", "Q1: 10x1 != 1001 is x, !== is 1")
ok(ne("xxxx", "0001") == "x" and cne("xxxx", "0001") == "1" and not taken("x"), "xxxx against 0001: x and 1; if (x) skips")
ok(two_state("1xz1") == "1001", "1xz1 kept in 0s and 1s reads 1001")


# The counter and both checkers, edge by edge (clock 0 at 0 ns, toggling every 5 ns, run ends at 105 ns).
def counter_run(reset):
    count, expected = (None, 0)  # None: x
    rows, checks, ne_err, cne_err = [], 0, 0, 0
    for t in range(5, 105, 5):
        if t % 10 == 5:  # rising edge: rst is RESET before 10 ns, 0 after; en is 1
            rst = reset and t < 10
            count = 0 if rst else None if count is None else (0 if count == 9 else count + 1)
            expected = 0 if rst else (0 if expected == 9 else expected + 1)
            c = "xxxx" if count is None else format(count, "04b")
            e = format(expected, "04b")
            rows.append((t, c, e, ne(c, e), cne(c, e)))
        else:  # falling edge: the checks read the values the last rising edge left
            _, c, e, n, k = rows[-1]
            checks += 1
            ne_err += taken(n)
            cne_err += taken(k)
    return rows, checks, ne_err, cne_err


rows, checks, ne_err, cne_err = counter_run(False)
ok([r[0] for r in rows] == list(range(5, 100, 10)), "ten cursor points, rising edges 5 to 95 ns")
ok(all(r[1] == "xxxx" and r[3] == "x" and r[4] == "1" for r in rows), "no reset: count x, ne x, cne 1 at every point")
ok([int(r[2], 2) for r in rows] == [1, 2, 3, 4, 5, 6, 7, 8, 9, 0], "expected 1 to 9, then 0 at 95 ns")
ok((checks, ne_err, cne_err) == (10, 0, 10), "checks at 10 to 100 ns: 10 checks, != errors 0, !== errors 10")
wrows, wchecks, wne, wcne = counter_run(True)
ok([int(r[1], 2) for r in wrows][:3] == [0, 1, 2] and all(r[1] == r[2] for r in wrows), "with reset: count 0, 1, 2 ..., equal to expected")
ok((wchecks, wne, wcne) == (10, 0, 0), "with reset: 10 checks, both error counts 0")
seq = [0]
for _ in range(10):
    seq.append(0 if seq[-1] == 9 else seq[-1] + 1)
ok(seq[6] == 6 and 0 not in seq[1:7] and seq.index(0, 1) == 10, "Q6: 6 enabled edges from 0 reach 6; the wrap is the tenth edge")


# The VCDs, read with a parser of our own.
def vcd(path):
    ids, now, val, changes = {}, 0, {}, []
    scope = []
    for line in path.read_text().split("\n"):
        tok = line.split()
        if not tok:
            continue
        if tok[0] == "$scope":
            scope.append(tok[2])
        elif tok[0] == "$upscope":
            scope.pop()
        elif tok[0] == "$var":
            ids.setdefault(tok[3], []).append(".".join(scope + [tok[4]]))
        elif tok[0].startswith("#"):
            now = int(tok[0][1:])
        elif tok[0][0] in "bB":
            for n in ids.get(tok[1], []):
                changes.append((now, n, tok[0][1:]))
        elif tok[0][0] in "01xXzZ" and len(tok) == 1 and not tok[0].startswith("$"):
            for n in ids.get(tok[0][1:], []):
                changes.append((now, n, tok[0][0].lower()))
    def at(name, t, width):
        v = "x" * width
        for when, n, bits in changes:
            if n == name and when <= t:
                v = bits.rjust(width, bits[0] if bits[0] in "xz" else "0")
        return v
    return at


at = vcd(D / "no_reset.vcd")
ok(all(at("counter_tb.count", t, 4) == c and at("counter_tb.expected", t, 4) == e and at("counter_tb.ne", t, 1) == n
       and at("counter_tb.cne", t, 1) == k for t, c, e, n, k in rows), "no_reset.vcd equals the model at all ten points")
at = vcd(D / "with_reset.vcd")
ok(all(at("counter_tb.count", t, 4) == c and at("counter_tb.expected", t, 4) == e and at("counter_tb.ne", t, 1) == n
       and at("counter_tb.cne", t, 1) == k for t, c, e, n, k in wrows), "with_reset.vcd equals the model at all ten points")
at = vcd(D / "x_table.vcd")
want = {0: ("0", "0100"), 10: ("1", "0110"), 20: ("x", "01x0")}
ok(all(at("x_table_tb.s", t, 1) == s and at("x_table_tb.y", t, 4) == y == mux(s, "0110", "0100")
       for t, (s, y) in want.items()), "x_table.vcd: y is 0100, 0110, 01x0 at 0, 10, 20 ns, as the model's mux")
ok(all((at("x_table_tb.w_one", t, 1), at("x_table_tb.w_two", t, 1), at("x_table_tb.w_none", t, 1), at("x_table_tb.g", t, 1))
       == ("1", "x", "z", "x") for t in want), "x_table.vcd: w_one 1, w_two x, w_none z, g x throughout")

# The record and the page.
nr, wr = LOG["vvp -n no_reset.vvp"], LOG["vvp -n with_reset.vvp"]
xt, ch = LOG["vvp -n x_table.vvp"], LOG["vvp -n checks.vvp"]
ok("checks=10, != errors 0, !== errors 10: FAIL" in nr, "the no-reset run printed checks=10, != errors 0, !== errors 10: FAIL")
ok("checks=10, != errors 0, !== errors 0: PASS" in wr, "the with-reset run printed checks=10, != errors 0, !== errors 0: PASS")
lines = ["y=01x0 w_one=1 w_two=x w_none=z g=x", "x & 0 = 0, x | 1 = 1", "0x11 != 0111 is x, 0x11 !== 0111 is 1",
         "1x01 != 0000 is 1"]
ok(xt[1:5] == lines and "PASS" in xt, "the x-table run printed the four lines on the page, then PASS")
ok(ch[:3] == ["x & 1 = x, x | 0 = x", "1xz1 kept in 0 and 1: 1001", "Q1: != x, !== 1; Q2: 0110; Q3: 10xx"]
   and "PASS" in ch, "the checks run printed x & 1, x | 0, 1001 and the Q1 to Q3 answers, then PASS")
lint = LOG["verilator --lint-only -Wall -Wno-fatal -j 1 --timing x_table_tb.sv"]
ok([l.split(":")[0] for l in lint if l.startswith("%Warning")] == ["%Warning-UNDRIVEN"], "x_table_tb.sv lint: UNDRIVEN only")
ok(all(s["exit_code"] == 0 for s in REC["steps"]) and len(REC["steps"]) == 12, "all 12 steps exit 0")
text = html.unescape(re.sub(r"<[^>]+>", "", PAGE))
for name in ("counter_tb.sv", "x_table_tb.sv"):
    ok((D / name).read_text().rstrip("\n") in html.unescape(PAGE), f"{name} is on the page byte for byte")
pre = "\n".join(lines)
ok(pre in text and "checks=10, != errors 0, !== errors 10: FAIL" in text, "the printed lines on the page match the record")
print("all hold")
```
