# The verification plan: sources and runs

Not deployed. What the pictures and code on /knowledge/verification-plan/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/verification-plan --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (Icarus Verilog and Verilator from the pinned OSS CAD Suite; `run.toml`
lists every step). It has no `[[picture]]`: the plan table on the page is HTML written for the lesson, and
its statuses are read from the result lines of the two runs below. Its files:

- `counter.sv`: the course's 4-bit counter meant to go 0 to 9 and back to 0, with the planted bug (it
  wraps at 10). Not on the page; the page describes it in words.
- `counter_fixed.sv`: the same counter wrapping at 9, as module `counter_fixed` (Verilator's `-Wall`
  wants each file named after its module). Not on the page.
- `plan_tb.sv`: the bench that runs the plan's four directed tests (t_reset, t_hold, t_count20,
  t_reset_mid) one after another, each starting with a reset cycle, and prints one result line per test.
  Its parameter `FIXED` picks the design: 0 (the default) the wrap-bug counter, 1 (`iverilog -P
  plan_tb.FIXED=1`) the fixed one. On the page in stop 4, byte for byte (HTML escaped).
- `run-record.json`: written by `scripts/knowledge_record.py`, never by hand. Step 5 (`vvp -n bug.vvp`)
  is the wrap-bug run, whose output is on the page in the worked example byte for byte; step 7
  (`vvp -n fixed.vvp`) is the fixed run.

Check with `python3 scripts/knowledge_record.py --verify knowledge-src/verification-plan` (needs the
pinned suite) and `python3 scripts/knowledge_draw.py folder knowledge-src/verification-plan --check`.
