# State encoding: binary, one-hot, Gray: sources and runs

Not deployed. What the pictures and code on /knowledge/state-encoding/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/state-encoding --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (`run.toml` lists the steps; `run-record.json` is the record).

- `crossing_binary.sv`, `crossing_gray.sv`, `crossing_onehot.sv`: the crossing controller of Coding a state
  machine (fsm-01) three times, differing only in the module name and the enum line (binary 00, 01, 10, 11;
  Gray 00, 01, 11, 10; one-hot 0001, 0010, 0100, 1000). `crossing_onehot.sv` is on the page.
- `encodings_tb.sv`: the self-checking bench that runs the three side by side with fsm-01's stimulus and
  checks go and walk at every falling edge; it writes `encodings.vcd`, drawn as `encodings-wave.svg` and
  `encodings-wave.html` (the central picture).
- `fsm_binary.txt`: the log of Yosys's fsm pass on the binary copy (kept output; the page shows six lines).
- `crossing_keep.sv`: the one-hot copy with its state register marked `(* fsm_encoding = "none" *)`.
- `onehot_net.v`, `keep_net.v`: the netlists Yosys writes from `crossing_onehot.sv` and `crossing_keep.sv`
  (kept outputs), and `net_tb.sv`, the bench that writes the illegal codes 0000 and 0101 into both (Go
  deeper in stop 6).
