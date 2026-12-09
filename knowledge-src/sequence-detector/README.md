# Worked example: a sequence detector: sources and runs

Not deployed. What the pictures and code on /knowledge/sequence-detector/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/sequence-detector --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run, plus a state diagram and its table drawn from data:

- `det.sv`: the 1101 detector, on the page byte for byte (escaped for HTML). A Moore machine with five states
  in a 3-bit state register (S0, S1, S11, S110, S1101), an asynchronous active-low reset, a parameter
  `OVERLAP` that picks the arrow out of S1101 on a 1 (S11 when 1, S1 when 0), the decoded output `found`
  and the same output registered, `found_q`. No delays: a teaching model.
- `det_tb.sv`: the self-checking bench (not on the page). Two copies, `ov` (`OVERLAP` = 1) and `non`
  (`OVERLAP` = 0), on one clock rising at 10, 20, 30 ns and on, and one input x changed only at rising
  edges. Four stored runs, each a reset column, one column per input and a column with x back to 0:
  the picture's inputs from 0 ns, then Try it's three runs from 100, 220 and 330 ns. It checks both states,
  both `found` outputs and both `found_q` outputs 2 ns into every 10 ns column and prints PASS only when
  all hold.
- `seq.toml`: the overlapping detector as data for `knowledge_draw.py fsm`, which checks that every state has
  exactly one arrow for each input value. Its `sequence` is the picture's inputs, the recorded stimulus at
  the rising edges at 20 to 90 ns (clocks 1 to 8).
- `run.toml`: the Verilator lint of `det.sv` alone and with the bench, the Icarus Verilog compile and run,
  and the pictures.
- `run-record.json`: written by `scripts/knowledge_record.py` (tool versions, commands, exit codes, hashes,
  the run's printed lines).
- `det.vcd`: the kept output, with its `$date` emptied.
- `seq-diagram.svg`, `seq-table.html`: the picture's state machine player, the diagram and its clock table
  (the predict answer, wrapped on the page in `<div data-kit-answer>`).
- `run-wave.svg`, `run-wave.html`: the worked example's waveform and table, 0 to 90 ns, one column per clock
  cycle (`--clock`): the reset cycle, then clocks 1 to 8.
- `try1.html`, `try2.html`, `try3.html`: Try it's three runs as tables, each from its reset cycle to its last
  clock.

The page's tables and the run agree clock for clock: for every clock of `seq.toml`'s sequence, the drawer's
state, input, output and next state equal `ov`'s in the VCD (checked by script when the lesson was built; the
fact-check file records it).

Check: `python3 scripts/knowledge_record.py --verify knowledge-src/sequence-detector` and
`python3 scripts/knowledge_draw.py folder knowledge-src/sequence-detector --check`.
