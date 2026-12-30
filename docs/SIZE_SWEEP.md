# Every size of a block (Milestone 93)

Lint, simulation, synthesis and proof read a block at its default parameters.
The first base cell showed the gap: a reset synchronizer passed every gate at 2
stages while nothing had built it at 3 to 8, or shown that 1 is refused, and the
reviewer rightly sent it back.

The RTL seat now lists the sizes in a `parameter_sizes` file (JSON):

```
{"accept": [{"STAGES": 2}, {"STAGES": 3}, {"STAGES": 8}],
 "refuse": [{"STAGES": 1}, {"STAGES": 0}, {"STAGES": -1}]}
```

`sizes.check` then runs, before review, in every RTL stage that has the other
gates:

* each accepted size through Verilator lint and Yosys synthesis, with no latches;
* each refused size through Yosys elaboration, which must stop with an error. A
  size that builds fails the run.

Before anything runs, the file is refused when it names no accepted size, a value
that is not an integer, more than 32 sizes, one size on both lists, or, under
`refuse`, a parameter no accepted size sets (a misspelling would read as a
refusal).

## Limits

- The gate runs when the seat submits the file. A parameterized block without
  one is for the reviewer to send back, as with a missing proof.
- It checks that a size builds, not that it behaves. The testbench and the proof
  still have to cover the sizes that matter.
- A refusal is any elaboration error. That an accepted size builds from the same
  files is what rules out a syntax error.

Code: `src/nirmaan/integrations/size_sweep.py`. Tests: `tests/test_size_sweep.py`.
