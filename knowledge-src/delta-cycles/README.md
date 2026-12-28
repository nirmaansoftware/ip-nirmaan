# What a simulator does: time, events and delta cycles: sources and runs

Not deployed. What the pictures and code on /knowledge/delta-cycles/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/delta-cycles --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (Icarus Verilog and Verilator from the pinned OSS CAD Suite; `run.toml` lists
every step). Its files:

- `delta_ff.v`: the design, one flip-flop (`q <= d` at each rising edge of clk, a synchronous reset to 0)
  and a gate, `assign y = q ^ d`. Its block prints q with `$display` and with `$strobe`. On the page in the
  central picture's section, byte for byte (HTML escaped).
- `delta_tb.v`: the bench. Two rising edges, at 5 ns (reset) and 10 ns; two watchers print each change of q
  and y. Its parameter `D` (default 1) is d's value; `iverilog -Pdelta_tb.D=0` gives the Try it run. The
  `verilator lint_off SYNCASYNCNET` waiver around the watchers follows `_example/delta_tb.v`, whose comment
  says CI's Verilator 5.020 raises that warning there. On the page byte for byte.
- `one_step.log`, `no_change.log`: kept outputs of the two runs (`vvp -l` writes what the bench printed),
  hashed in `run-record.json`. `one_step.log` is on the page in the worked example byte for byte.
- `one_step_steps.toml`, `no_change_steps.toml`: the events of the 10 ns time step of each run, in the order
  drawn, for `knowledge_draw.py event-queue`, which checks every log line and every NAME=VALUE against the log.
- `one-step-event-queue.svg` and `.html`: the central picture and its table. `no-change-event-queue.html`:
  the Try it table. All three pasted into the page byte for byte.
- `run-record.json`: written by `scripts/knowledge_record.py`, never by hand.

Check with `python3 scripts/knowledge_record.py --suite ~/oss-cad-suite --verify knowledge-src/delta-cycles`
and `python3 scripts/knowledge_draw.py folder knowledge-src/delta-cycles --check`.

## Independent recomputation

The script below recomputes, without the drawer and without the simulator, every number and every printed
line the page shows. It models the scheduling the page teaches for this one design (an active region run
first in, first out, then the NBA updates, then the end of the step; a change wakes what waits on it, a
write of the same value wakes nothing) and compares its predicted lines with the two recorded logs. It also
checks that the page's code blocks, log block and Try it commands are the files and steps of this folder.
Run it from the repository root; it exits 0 and prints what holds:

```
sed -n '/^```python$/,/^```$/p' knowledge-src/delta-cycles/README.md | sed '1d;$d' > /tmp/tb01_check.py
python3 /tmp/tb01_check.py knowledge-src/delta-cycles site/knowledge/delta-cycles/index.html
```

```python
# Recompute /knowledge/delta-cycles/ (tb-01) from the scheduling rules, not from the drawer or a simulator.
import html, re, sys, tomllib
from pathlib import Path

folder, page = Path(sys.argv[1]), Path(sys.argv[2]).read_text()
X = "x"


def xor(a, b):
    return X if X in (a, b) else str(int(a) ^ int(b))


def run(D):
    """One small scheduler: returns the printed lines and, per time, the passes of the active region."""
    v = {"clk": "0", "rst": "1", "d": D, "q": X, "y": X}
    wait = {"clk": ["ff"], "q": ["wq", "assign"], "d": ["assign"], "y": ["wy"]}
    bench = {5: [("clk", "1")], 7: [("clk", "0"), ("rst", "0")], 10: [("clk", "1")]}
    out, passes = [], {}
    for t in (5, 7, 10):
        active, nba, strobes, npass = [], [], [], 0

        def change(name, val):
            old = v[name]
            v[name] = val
            if val != old:  # only a change wakes; posedge for the block
                for p in wait.get(name, []):
                    if p == "ff" and not (old == "0" and val == "1"):
                        continue
                    if p not in active:
                        active.append(p)

        for name, val in bench[t]:
            change(name, val)
        while active or nba:
            npass += 1
            while active:
                p = active.pop(0)
                if p == "ff":
                    if v["rst"] == "1":
                        nba.append(("q", "0"))
                    else:
                        nba.append(("q", v["d"]))
                        out.append(f"{t} ns $display in the block: q={v['q']}")
                        strobes.append(t)
                elif p == "assign":
                    change("y", xor(v["q"], v["d"]))
                elif p == "wq":
                    out.append(f"{t} ns q changed: q={v['q']}")
                elif p == "wy":
                    out.append(f"{t} ns y changed: y={v['y']}")
            pending, nba = nba, []
            for name, val in pending:
                change(name, val)
        for s in strobes:
            out.append(f"{s} ns $strobe: q={v['q']} y={v['y']}")
        passes[t] = npass
    out.append("delta_tb.v:19: $finish called at 11 (1ns)")  # the bench's #1 after the 10 ns edge
    return out, passes


ok = True


def hold(what, cond):
    global ok
    ok &= bool(cond)
    print(("holds: " if cond else "FAILS: ") + what)


one, p1 = run("1")
zero, p0 = run("0")
hold("d=1 log equals the model's lines", (folder / "one_step.log").read_text().splitlines() == one)
hold("d=0 log equals the model's lines", (folder / "no_change.log").read_text().splitlines() == zero)
at10 = [l for l in one if l.startswith("10 ns")]
hold("d=1: four lines at 10 ns, two passes (delta cycles)", len(at10) == 4 and p1[10] == 2)
hold("d=0: two lines at 10 ns, one pass", len([l for l in zero if l.startswith("10 ns")]) == 2 and p0[10] == 1)
hold("seven lines in the d=1 log", len(one) == 7)
hold("$display prints the old q=0, $strobe the new q=1 y=0",
     at10[0].endswith("q=0") and at10[-1].endswith("q=1 y=0"))
hold("y at 5 ns: 0 ^ 1 = 1; y at 10 ns: 1 ^ 1 = 0", xor("0", "1") == "1" and xor("1", "1") == "0")
hold("event times 5, 7, 10, 11 ns; nothing due at 8 or 9 ns", [5, 7, 10, 11] == [5, 5 + 2, 5 + 2 + 3, 5 + 2 + 3 + 1])
hold("Check yourself Q4: 10 + 5 = 15 ns", 10 + 5 == 15)
steps = tomllib.loads((folder / "one_step_steps.toml").read_text())["event"]
hold("six events drawn, so seven stepper items (time stamp + events)",
     len(steps) == 6 and len(re.findall(r"<li>", page.split("data-kit-steps>")[1].split("</ol>")[0])) == 7)
hold("two passes drawn", max(e["pass"] for e in steps) == 2)
pres = [html.unescape(b) for b in re.findall(r'<pre class="kcode"[^>]*>(.*?)</pre>', page, re.S)]
hold("delta_ff.v on the page byte for byte", (folder / "delta_ff.v").read_text().rstrip("\n") in pres)
hold("delta_tb.v on the page byte for byte", (folder / "delta_tb.v").read_text().rstrip("\n") in pres)
hold("one_step.log on the page byte for byte", (folder / "one_step.log").read_text().rstrip("\n") in pres)
argv = tomllib.loads((folder / "run.toml").read_text())["steps"]
hold("Try it commands are run.toml steps 5 and 6", " ".join(argv[4]) + "\n" + " ".join(argv[5]) in pres)
sys.exit(0 if ok else 1)
```
