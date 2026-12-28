"""Knowledge drawings: truth tables, K-maps, gates, bit rows, number wheels, waveforms, state
machines, wafer maps, curves from a model, schematics, plots and event queues, drawn at build time (council/records/2026-12-07-knowledge-courses.md, C10, C17).

    python3 scripts/knowledge_draw.py truth-table --in a,b --out "sum=a ^ b" --out "carry=a & b" \\
        --expect sum=0110 --id ha-tt --label "Truth table of a half adder"
    python3 scripts/knowledge_draw.py kmap --in A,B,C --out "F=~A & ~C | B & C" --expect F=10110001 \\
        --group 0,2 --group 3,7 --id km --label "..."
    python3 scripts/knowledge_draw.py gate --type nand --in a,b --out y --id g1 --label "..."
    python3 scripts/knowledge_draw.py circuit --netlist mux.toml --id mux --label "..."
    python3 scripts/knowledge_draw.py bits --value -56 --width 8 --signed --id b8 --label "..."
    python3 scripts/knowledge_draw.py bit-states --width 4 --readings unsigned,hex --id b4 --label "..."
    python3 scripts/knowledge_draw.py wheel --width 4 --from 6 --add 3 --id wh4 --label "..."
    python3 scripts/knowledge_draw.py wave --vcd run.vcd --signals clk,d,q=Q --clock clk --id w1 --label "..."
    python3 scripts/knowledge_draw.py fsm --spec machine.toml --id m1 --label "..."
    python3 scripts/knowledge_draw.py wafer --spec wafer.toml --id wf --label "..."
    python3 scripts/knowledge_draw.py curve --model poisson-yield --x A=0:4 --param D=0.2 --mark 1,2 --id y --label "..."
    python3 scripts/knowledge_draw.py event-queue --steps steps.toml --log run.log --id eq --label "..."
    python3 scripts/knowledge_draw.py schematic --schematic loop.toml --id c1 --label "..."
    python3 scripts/knowledge_draw.py plot --spec rc.toml --id p1 --label "..."
    python3 scripts/knowledge_draw.py folder knowledge-src/<slug> [--check]

Every command writes SVG (``--format svg``, the default) or the same data as a plain HTML table
(``--format html``), the text equivalent for readers without the picture. Output goes to stdout or
to ``-o FILE``. ``folder`` regenerates every ``[[picture]]`` listed in ``<folder>/run.toml``;
with ``--check`` it writes nothing and exits 1 when a committed picture differs.

Rules the output keeps, so lessons and the kit can rely on them:
- no colours anywhere: shapes carry ``kd-*`` classes and the site's CSS custom properties colour them;
- ``role="img"``, the ``aria-label`` passed in, sizing by ``viewBox`` only, ids built from ``--id``;
- the same input gives the same bytes (no dates, no paths, no randomness);
- every state a reader can reach is in the markup: a waveform has one ``g.kd-cycle`` per step with
  ``data-x0``, ``data-x1``, ``data-time`` and ``data-values``, so a page script moves a cursor
  without computing (``site/knowledge/kit/v1/wave.js``);
  a truth table's HTML rows carry ``data-in``, ``data-out`` and ``data-say``, and a gate symbol's
  value slots carry ``data-kit-in`` and ``data-kit-out``, so the gates player only looks rows up;
  a bit row's value slots carry ``data-kit-v`` and its reading ``data-kit-read``, and ``bit-states``
  stores every pattern, so the kit's bit register only looks rows up. A state machine's table has
  one ``tr[data-step]`` per clock with the state, input, output, taken transition and next state,
  all worked out here; a page script only shows the next stored row.
  A circuit's rows also carry ``data-nets`` (and, with a loop, ``data-from``) and its picture has a
  ``data-kit-net`` slot and a ``data-kit-wire`` wire for every net. Its part types (gates, ``mux2``,
  ``dff``, ``block``) are the ``SYMBOLS`` table; a flip-flop's or a block's values come from the
  netlist's ``[[row]]`` entries, never worked out here.
- ``--answer`` marks the part of a drawing that answers a predict question with ``data-kit-answer``
  (``data-kit-answer="ID"`` with ``--answer-for ID``), the kit's predict mode (``NKit.hold`` in
  ``site/knowledge/kit/v1/core.js``): ``wave --answer NAME`` marks a signal's row and its table
  column, ``bits``/``bit-states --answer read`` mark the reading only, ``kmap --answer K`` marks
  group K and the sum line, ``schematic --answer PART`` (with ``--phone`` in the svg) a part's solved
  readings (``all``: every solved value). Without it nothing changes.
- ``--steps`` (``truth-table`` and ``kmap``, SVG only) numbers the parts for the kit's stepper with
  ``data-kit-at``: truth table row k and the K-map cell of row k at step k, then K-map group g at
  step 2 ** inputs + g. Without it nothing changes.
- a schematic is solved here, exactly, by modified nodal analysis in fractions: every voltage,
  current, power and charge it labels, for every stored state (one ``g.kd-sch-state`` each, id
  ``<id>-s<n>``), is worked out before the page is built. Part kinds are a registry (``PART_KINDS``).
  ``schematic --phone`` gives every label a line of its own, sizes the text from the drawing's width and
  refuses a layout where a label would touch another or a symbol. Without it nothing changes.
- a plot's curves are computed from their equations here, never drawn by hand: a fixed number of
  samples (241 by default), every mark's x or y worked out (a y through the model's inverse), one
  ``g.kd-pl-state`` per stored state, and the caption "Drawn to explain; not a simulation run" in
  the picture and its text alternative. Models are a registry (``PLOT_MODELS``).
- ``wave --window START:END:LABEL`` and ``--mark TIME:LABEL`` (repeatable, VCD time units) lay shaded
  windows and arrows over a recorded run from stored numbers, not simulated; ``--note`` is the visible
  caption line saying so, required with them. The windows, marks and caption are also in the text
  alternative in words. Without them nothing changes.
- ``wafer`` counts whole dies in exact fractions and bins them; bins are told apart by hatching drawn
  as lines, never by colour; seeded defects come from Python's ``random.Random(seed)``, and the seed
  and count are drawn on the picture. ``curve`` evaluates a model from ``CURVE_MODELS`` (a registry:
  a new model is one entry) and stores every marked value. In both, each ``[[state]]`` or
  ``--state`` is one group with ``data-kit-at`` for the kit's stepper.

- ``event-queue`` reads every value it shows (the time stamp, the printed lines) from a recorded
  run's log and refuses a steps file that disagrees with it; each event is a stored state
  (``g.kd-eq-state`` with ``data-kit-at``) for the kit's stepper. Its regions are ``EQ_REGIONS``.

Standard library only. Nothing here imports the product packages.
"""
from __future__ import annotations

import argparse
import ast
import html
import keyword
import math
import random
import re
import sys
import textwrap
from fractions import Fraction
from pathlib import Path
from typing import Callable, Mapping, Sequence

MAX_INPUTS = 6
MAX_BITS = 32
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
LABEL = re.compile(r"[^\s=;\"<>&]+\Z")


def _esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def _num(value: float) -> str:
    """A coordinate as short, stable text: integers bare, others to one decimal place."""
    rounded = round(value * 10) / 10
    return str(int(rounded)) if rounded == int(rounded) else f"{rounded:.1f}"


def _svg_open(kind: str, ident: str, label: str, width: float, height: float) -> str:
    if not NAME.match(ident.replace("-", "_")):
        raise ValueError(f"id must be letters, digits, '-' or '_': {ident!r}")
    if not label.strip():
        raise ValueError("an aria-label is required")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" class="kd kd-{kind}" id="{ident}" '
            f'viewBox="0 0 {_num(width)} {_num(height)}" role="img" aria-label="{_esc(label)}">')


def answer_attr(answer_for: str | None) -> str:
    """The predict mark: bare for an answer inside the player, ``="ID"`` for one outside it."""
    return f' data-kit-answer="{_esc(answer_for or "")}"'


def _text(x: float, y: float, cls: str, body: str, anchor: str = "middle") -> str:
    return f'<text class="{cls}" x="{_num(x)}" y="{_num(y)}" text-anchor="{anchor}">{_esc(body)}</text>'


# --- truth tables -----------------------------------------------------------------------------------

_BIN = {ast.BitAnd: lambda p, q: p & q, ast.BitOr: lambda p, q: p | q, ast.BitXor: lambda p, q: p ^ q}


def _evaluate(node: ast.AST, env: Mapping[str, int]) -> int:
    """A Boolean expression over 0 and 1: & | ^ ~ and, or, not, parentheses. No calls, no eval."""
    if isinstance(node, ast.Expression):
        return _evaluate(node.body, env)
    if isinstance(node, ast.Name):
        if node.id not in env:
            raise ValueError(f"unknown input {node.id!r}")
        return env[node.id]
    if isinstance(node, ast.Constant) and node.value in (0, 1) and not isinstance(node.value, float):
        return int(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.Invert, ast.Not)):
        return 1 - _evaluate(node.operand, env)
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
        return _BIN[type(node.op)](_evaluate(node.left, env), _evaluate(node.right, env))
    if isinstance(node, ast.BoolOp):
        values = [_evaluate(v, env) for v in node.values]
        return int(all(values)) if isinstance(node.op, ast.And) else int(any(values))
    raise ValueError(f"not allowed in a Boolean expression: {ast.dump(node)[:60]}")


def boolean_function(expression: str) -> Callable[..., int]:
    """Turn ``"a & ~b"`` into a function of keyword inputs, checked once for syntax."""
    tree = ast.parse(expression.strip(), mode="eval")
    return lambda **env: _evaluate(tree, env)


def truth_rows(inputs: Sequence[str], outputs: Mapping[str, str | Callable[..., int]],
               expect: Mapping[str, str | Callable[..., int]] | None = None) -> list[tuple[str, str]]:
    """Every input row, first input as the most significant bit, with each output evaluated.

    ``outputs`` maps a name to an expression or a Python function taking the inputs as keyword
    arguments. ``expect`` maps an output to its column as a bit string (row 0 first) or to an
    independent function; any row that disagrees raises ValueError. The check is exhaustive.
    """
    inputs = list(inputs)
    if not 1 <= len(inputs) <= MAX_INPUTS or len(set(inputs)) != len(inputs):
        raise ValueError(f"give 1 to {MAX_INPUTS} distinct inputs")
    for name in [*inputs, *outputs]:
        if not NAME.match(name):
            raise ValueError(f"not a plain name: {name!r}")
    funcs = {k: boolean_function(v) if isinstance(v, str) else v for k, v in outputs.items()}
    rows: list[tuple[str, str]] = []
    for index in range(2 ** len(inputs)):
        bits = format(index, f"0{len(inputs)}b")
        env = {name: int(bit) for name, bit in zip(inputs, bits)}
        out = ""
        for name, func in funcs.items():
            value = func(**env)
            if value not in (0, 1, True, False):
                raise ValueError(f"{name} gave {value!r} for {bits}; outputs must be 0 or 1")
            out += str(int(value))
        rows.append((bits, out))
    for name, reference in (expect or {}).items():
        if name not in funcs:
            raise ValueError(f"--expect names an unknown output {name!r}")
        col = list(funcs).index(name)
        got = "".join(out[col] for _, out in rows)
        if isinstance(reference, str):
            want = reference
            if len(want) != len(rows) or set(want) - {"0", "1"}:
                raise ValueError(f"expected column for {name} needs {len(rows)} bits of 0 and 1")
        else:
            want = "".join(str(int(reference(**{n: int(b) for n, b in zip(inputs, bits)}))) for bits, _ in rows)
        bad = [rows[i][0] for i in range(len(rows)) if got[i] != want[i]]
        if bad:
            raise ValueError(f"{name} disagrees with its expected column on input rows {', '.join(bad)}")
    return rows


def step_attr(k: int, steps: bool) -> str:
    """``--steps``: the stepper's mark for a part of the picture shown at step ``k``."""
    return f' data-kit-at="{k}"' if steps else ""


def with_words(label: str, words: str) -> str:
    """The label, then a sentence the drawer adds for the text alternative (a fault, marked rows)."""
    return f"{label.rstrip('.')}. {words}"


def marked_label(label: str, rows: Sequence[tuple[str, str]], marked: Sequence[int]) -> str:
    """``--mark`` in words: the marked rows by their input bits, after the label."""
    if not marked:
        return label
    return with_words(label, f"Marked rows: {', '.join(rows[r][0] for r in sorted(marked))}.")


def truth_table_svg(inputs: Sequence[str], outputs: Sequence[str], rows: Sequence[tuple[str, str]],
                    ident: str, label: str, steps: bool = False, marked: Sequence[int] = ()) -> str:
    """With ``marked``, those rows get ``kd-marked`` and the word "marked" in a column of its own."""
    col, head, row_h, cue = 56, 40, 36, 72
    names = [*inputs, *outputs]
    width, height = col * len(names) + 8 + (cue if marked else 0), head + row_h * len(rows) + 8
    split = 4 + col * len(inputs)
    parts = [_svg_open("tt", ident, marked_label(label, rows, marked), width, height)]
    parts.append('<g class="kd-tt-head">')
    for i, name in enumerate(names):
        cls = "kd-head kd-in" if i < len(inputs) else "kd-head kd-out"
        parts.append(_text(4 + col * i + col / 2, 26, cls, name))
    parts.append("</g>")
    for r, (ins, outs) in enumerate(rows):
        top = head + row_h * r
        mark = " kd-marked" if r in marked else ""
        parts.append(f'<g class="kd-tt-row{mark}" id="{ident}-r{r}" data-row="{r}" data-in="{ins}" data-out="{outs}"'
                     f'{step_attr(r, steps)}>'
                     f'<rect class="kd-tt-bg" x="4" y="{top}" width="{width - 8}" height="{row_h}"/>')
        for i, bit in enumerate(ins + outs):
            cls = "kd-cell kd-in" if i < len(ins) else "kd-cell kd-out"
            parts.append(_text(4 + col * i + col / 2, top + 24, cls, bit))
        if mark:
            parts.append(_text(4 + col * len(names) + cue / 2, top + 24, "kd-cell kd-mark-cue", "marked"))
        parts.append("</g>")
    parts.append(f'<path class="kd-rule" d="M4 {head}H{width - 4}M{split} 8V{height - 4}"/>')
    parts.append("</svg>")
    return "".join(parts) + "\n"


def row_words(inputs: Sequence[str], outputs: Sequence[str], ins: str, outs: str) -> str:
    """One row as words for a screen reader: ``a = 1, b = 0, so y = 0``."""
    def said(names: Sequence[str], bits: str) -> str:
        return ", ".join(f"{n} = {b}" for n, b in zip(names, bits))
    return f"{said(inputs, ins)}, so {said(outputs, outs)}"


def truth_table_html(inputs: Sequence[str], outputs: Sequence[str], rows: Sequence[tuple[str, str]],
                     ident: str, label: str, marked: Sequence[int] = ()) -> str:
    """The table; each row carries ``data-in``, ``data-out`` and ``data-say`` for the kit's gates player.
    With ``marked``, those rows get ``kd-marked`` and a last column says "yes" or "no"."""
    head = "".join(f'<th scope="col" class="kd-in">{_esc(n)}</th>' for n in inputs)
    head += "".join(f'<th scope="col" class="kd-out">{_esc(n)}</th>' for n in outputs)
    head += '<th scope="col">marked</th>' if marked else ""

    def mark(r: int) -> tuple[str, str]:
        if not marked:
            return "", ""
        return (' class="kd-marked"', "<td>yes</td>") if r in marked else ("", "<td>no</td>")

    body = "".join(f'<tr{mark(r)[0]} data-row="{r}" data-in="{ins}" data-out="{outs}" '
                   f'data-say="{_esc(row_words(inputs, outputs, ins, outs))}">'
                   + "".join(f"<td>{b}</td>" for b in ins + outs) + mark(r)[1] + "</tr>"
                   for r, (ins, outs) in enumerate(rows))
    label = marked_label(label, rows, marked)
    return (f'<table class="kd-table kd-tt-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>\n")


# --- K-maps -----------------------------------------------------------------------------------------

def gray(bits: int) -> list[str]:
    """Gray order: each code differs from the next in one bit, and the last from the first."""
    return [format(i ^ (i >> 1), f"0{bits}b") for i in range(2 ** bits)]


def _ring_run(places: set[int], n: int) -> list[tuple[int, int, bool, bool]]:
    """A run of neighbouring places on a ring of ``n`` as pieces (first, last, open before, open
    after). A run that wraps past the end is two pieces, each open where it leaves the map."""
    if len(places) == n:
        return [(0, n - 1, False, False)]
    starts = [p for p in places if (p - 1) % n not in places]
    if len(starts) != 1:
        raise ValueError("not a run")
    first, last = starts[0], starts[0] + len(places) - 1
    if last < n:
        return [(first, last, False, False)]
    return [(first, n - 1, False, True), (0, last - n, True, False)]


class KMap:
    """The K-map of one output, its cells the rows ``truth_rows`` gave for that output.

    The first half of the inputs (rounded down) name the map's rows, the rest its columns, both in
    Gray order, so neighbouring cells differ in one input and the edges wrap. Each group is checked
    by ``group``: 1, 2, 4, 8 or 16 cells forming a rectangle on the map (edges wrapping), every
    cell a 1. A group is named by its product term (``A'C'``).
    """

    def __init__(self, inputs: Sequence[str], output: str, rows: Sequence[tuple[str, str]],
                 groups: Sequence[Sequence[int]] = ()):
        self.inputs, self.output = list(inputs), output
        n = len(self.inputs)
        if not 2 <= n <= 4:
            raise ValueError("a K-map takes 2, 3 or 4 inputs")
        if len(rows) != 2 ** n or any(len(outs) != 1 for _, outs in rows):
            raise ValueError("a K-map draws one output, from every row of its truth table")
        self.rows = list(rows)
        self.row_vars, self.col_vars = self.inputs[:n // 2], self.inputs[n // 2:]
        self.row_codes, self.col_codes = gray(len(self.row_vars)), gray(len(self.col_vars))
        self.grid = [[int(r + c, 2) for c in self.col_codes] for r in self.row_codes]
        self.place = {m: (i, j) for i, line in enumerate(self.grid) for j, m in enumerate(line)}
        self.groups = [self.group(cells, k) for k, cells in enumerate(groups)]

    def value(self, m: int) -> str:
        return self.rows[m][1]

    def names(self, names: Sequence[str]) -> str:
        """Inputs as one heading: ``BC``, or ``b,c`` when a name is longer than one letter."""
        return ("" if all(len(name) == 1 for name in self.inputs) else ",").join(names)

    def group(self, cells: Sequence[int], k: int = 0) -> tuple[list[int], str, list[tuple]]:
        """One group, checked: its cells sorted, its product term, and the pieces it is drawn as."""
        cells, size = list(cells), len(cells)
        what = f"group {k} ({', '.join(map(str, cells))})"
        if not cells or len(set(cells)) != size or any(not 0 <= m < len(self.rows) for m in cells):
            raise ValueError(f"{what}: give distinct truth table rows from 0 to {len(self.rows) - 1}")
        if size & (size - 1):
            raise ValueError(f"{what} has {size} cells; a group holds 1, 2, 4, 8 or 16")
        rows = {self.place[m][0] for m in cells}
        cols = {self.place[m][1] for m in cells}
        try:
            if len(rows) * len(cols) != size:
                raise ValueError("not a rectangle")
            pieces = [(r, c) for r in _ring_run(rows, len(self.row_codes))
                      for c in _ring_run(cols, len(self.col_codes))]
        except ValueError:
            raise ValueError(f"{what} is not a rectangle on the map, even with the edges wrapping") from None
        zeros = [m for m in cells if self.value(m) != "1"]
        if zeros:
            raise ValueError(f"{what} covers {'row' if len(zeros) == 1 else 'rows'} {', '.join(map(str, zeros))}, "
                             f"where {self.output} is 0")
        literals = []
        for v, name in enumerate(self.inputs):
            seen = {self.rows[m][0][v] for m in cells}
            if len(seen) == 1:
                literals.append(name + ("" if seen == {"1"} else "'"))
        joiner = "" if all(len(name) == 1 for name in self.inputs) else " "
        return sorted(cells), joiner.join(literals) or "1", pieces

    def reading(self) -> str:
        return f"{self.output} = " + " + ".join(term for _, term, _ in self.groups)


def _loop_path(x0: float, y0: float, x1: float, y1: float, open_sides: set[str], r: float = 10) -> str:
    """A rounded outline; a side in ``open_sides`` is left undrawn, where a group leaves the map."""
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    closed = [side not in open_sides for side in ("top", "right", "bottom", "left")]
    rounded = [closed[i] and closed[i - 1] for i in range(4)]  # corner i joins side i - 1 to side i

    def toward(a: tuple[float, float], b: tuple[float, float], d: float) -> str:
        length = abs(b[0] - a[0]) + abs(b[1] - a[1])
        return f"{_num(a[0] + (b[0] - a[0]) * d / length)} {_num(a[1] + (b[1] - a[1]) * d / length)}"

    parts = []
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        if rounded[i]:
            parts.append(f"M{toward(a, corners[i - 1], r)}A{r} {r} 0 0 1 {toward(a, b, r)}")
        if closed[i]:
            parts.append(f"M{toward(a, b, r if rounded[i] else 0)}L{toward(b, a, r if rounded[(i + 1) % 4] else 0)}")
    return "".join(parts)


def kmap_svg(km: KMap, ident: str, label: str, answers: Sequence[int] = (), answer_for: str | None = None,
             steps: bool = False) -> str:
    """The map with every cell's value and truth table row (``m3``), the groups as loops (a group
    that wraps is open pieces at the edges it crosses) and, with groups, the sum of their terms.

    ``answers`` marks those groups and the sum line for predict mode; ``steps`` numbers the parts
    for the stepper: the cell of row k at step k, then group g at step 2 ** inputs + g.
    """
    cell, left, top, pad = 80, 72, 64, 8
    right, bottom = left + len(km.col_codes) * cell, top + len(km.row_codes) * cell
    reading = km.reading() if km.groups else ""
    width = max(right + pad, 2 * pad + _CH * len(reading))
    height = bottom + pad + (36 if reading else 0)
    parts = [_svg_open("kmap", ident, label, width, height)]
    parts.append(f'<g class="kd-km-head"><path class="kd-rule" d="M{pad} {pad}L{left} {top}"/>'
                 + _text(left - 4, pad + 16, "kd-head kd-km-cols", km.names(km.col_vars), anchor="end")
                 + _text(pad + 2, top - 6, "kd-head kd-km-rows", km.names(km.row_vars), anchor="start"))
    for j, code in enumerate(km.col_codes):
        parts.append(_text(left + j * cell + cell / 2, top - 12, "kd-km-code", code))
    for i, code in enumerate(km.row_codes):
        parts.append(_text(left - 10, top + i * cell + cell / 2 + 6, "kd-km-code", code, anchor="end"))
    parts.append("</g>")
    for i, line in enumerate(km.grid):
        for j, m in enumerate(line):
            x, y = left + j * cell, top + i * cell
            ins, v = km.rows[m]
            parts.append(f'<g class="kd-km-cell" id="{ident}-m{m}" data-row="{m}" data-in="{ins}" data-value="{v}"'
                         f'{step_attr(m, steps)}>'
                         f'<rect class="kd-km-box" x="{x}" y="{y}" width="{cell}" height="{cell}"/>'
                         + _text(x + cell / 2, y + 30, "kd-km-m", f"m{m}") + _text(x + cell / 2, y + 58, "kd-km-v", v)
                         + "</g>")
    for k, (cells, term, pieces) in enumerate(km.groups):
        inset = 5 + 3 * (k % 4)
        d = ""
        for (r0, r1, open_top, open_bottom), (c0, c1, open_left, open_right) in pieces:
            sides = {s for s, o in (("top", open_top), ("bottom", open_bottom), ("left", open_left),
                                    ("right", open_right)) if o}
            x0 = left - 3 if open_left else left + c0 * cell + inset
            x1 = right + 3 if open_right else left + (c1 + 1) * cell - inset
            y0 = top - 3 if open_top else top + r0 * cell + inset
            y1 = bottom + 3 if open_bottom else top + (r1 + 1) * cell - inset
            d += _loop_path(x0, y0, x1, y1, sides)
        mark = answer_attr(answer_for) if k in answers else ""
        parts.append(f'<g class="kd-km-group" id="{ident}-g{k}" data-group="{k}" data-term="{_esc(term)}" '
                     f'data-cells="{" ".join(map(str, cells))}"{step_attr(len(km.rows) + k, steps)}{mark}>'
                     f'<path class="kd-km-loop" d="{d}"/></g>')
    if reading:
        mark = answer_attr(answer_for) if answers else ""
        parts.append(f'<text class="kd-read" x="{pad}" y="{bottom + 30}" text-anchor="start"{mark}>'
                     f"{_esc(reading)}</text>")
    parts.append("</svg>")
    return "".join(parts) + "\n"


def kmap_html(km: KMap, ident: str, label: str, answers: Sequence[int] = (), answer_for: str | None = None) -> str:
    """The map as a table, each cell ``m3: 1`` (its truth table row and value), then the groups as a
    list of terms and the sum line; ``answers`` marks those groups' items and the sum line."""
    rows_by, cols_by = km.names(km.row_vars), km.names(km.col_vars)
    head = "<td></td>" + "".join(f'<th scope="col">{_esc(cols_by)} = {c}</th>' for c in km.col_codes)
    body = "".join(f'<tr><th scope="row">{_esc(rows_by)} = {km.row_codes[i]}</th>'
                   + "".join(f'<td data-row="{m}" data-in="{km.rows[m][0]}" data-value="{km.value(m)}">'
                             f"m{m}: {km.value(m)}</td>" for m in line) + "</tr>"
                   for i, line in enumerate(km.grid))
    out = (f'<table class="kd-table kd-km-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
           f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
    if km.groups:
        items = "".join(f'<li data-group="{k}" data-cells="{" ".join(map(str, cells))}"'
                        f'{answer_attr(answer_for) if k in answers else ""}>'
                        f'{_esc(term)}: {", ".join(f"m{m}" for m in cells)}</li>'
                        for k, (cells, term, _) in enumerate(km.groups))
        out += (f'<ul class="kd-km-groups" id="{ident}-groups">{items}</ul>'
                f'<p class="kd-read"{answer_attr(answer_for) if answers else ""}>{_esc(km.reading())}</p>')
    return out + "\n"


# --- gate symbols -----------------------------------------------------------------------------------

GATE_BASE = {"and": "and", "nand": "and", "or": "or", "nor": "or", "xor": "xor", "xnor": "xor", "not": "not"}
GATE_OP = {"and": "&", "or": "|", "xor": "^"}
INVERTING = {"nand", "nor", "xnor", "not"}
MAX_GATE_INPUTS = 4


def gate_expression(kind: str, inputs: Sequence[str]) -> str:
    """The Boolean expression a gate symbol stands for, which truth_rows evaluates."""
    if kind not in GATE_BASE:
        raise ValueError(f"gate type must be one of {', '.join(GATE_BASE)}")
    if kind == "not":
        if len(inputs) != 1:
            raise ValueError("a not gate has one input")
        return f"~{inputs[0]}"
    if not 2 <= len(inputs) <= MAX_GATE_INPUTS:
        raise ValueError(f"a {kind} gate has 2 to {MAX_GATE_INPUTS} inputs")
    joined = f" {GATE_OP[GATE_BASE[kind]]} ".join(inputs)
    return f"~({joined})" if kind in INVERTING else joined


def _gate_shape(kind: str, n: int, back: float, top: float, span: float, flat: float, curve: float,
                gap: float, not_len: float, r: float
                ) -> tuple[list[str], list[tuple[float, float]], tuple[float, float]]:
    """One gate symbol with its back edge at x = ``back`` and its top at y = ``top``.

    Returns the SVG parts, the (x, y) point where each input wire ends, and the point the output
    wire starts from. ``flat`` is the straight part of an AND body, ``curve`` how far the back of
    an OR bulges (twice the control offset), ``gap`` the XOR's second curve, ``r`` the bubble.
    """
    base = GATE_BASE[kind]
    bottom, mid = top + span, top + span / 2
    if base == "not":
        tip = back + not_len
        body = f"M{_num(back)} {_num(top)}L{_num(tip)} {_num(mid)}L{_num(back)} {_num(bottom)}Z"
    elif base == "and":
        tip = back + flat + span / 2
        body = (f"M{_num(back)} {_num(top)}H{_num(back + flat)}A{_num(span / 2)} {_num(span / 2)} 0 0 1 "
                f"{_num(back + flat)} {_num(bottom)}H{_num(back)}Z")
    else:
        x0 = back + (gap if base == "xor" else 0)
        tip = back + flat + span / 2
        c = x0 + (tip - x0) * 0.6
        body = (f"M{_num(x0)} {_num(top)}Q{_num(x0 + curve)} {_num(mid)} {_num(x0)} {_num(bottom)}"
                f"Q{_num(c)} {_num(bottom)} {_num(tip)} {_num(mid)}Q{_num(c)} {_num(top)} {_num(x0)} {_num(top)}Z")
    parts = [f'<path class="kd-gate-body" d="{body}"/>']
    if base == "xor":
        parts.append(f'<path class="kd-gate-back" d="M{_num(back)} {_num(top)}Q{_num(back + curve)} {_num(mid)} '
                     f'{_num(back)} {_num(bottom)}"/>')
    end = tip
    if kind in INVERTING:
        parts.append(f'<circle class="kd-bubble" cx="{_num(tip + r)}" cy="{_num(mid)}" r="{_num(r)}"/>')
        end = tip + 2 * r
    pins = []
    for i in range(n):
        y = mid if n == 1 else top + span * (i + 1) / (n + 1)
        t = (y - top) / span
        pins.append((back + 2 * curve * t * (1 - t) if base in ("or", "xor") else back, y))
    return parts, pins, (end, mid)


def gate_svg(kind: str, inputs: Sequence[str], output: str, ident: str, label: str) -> str:
    """A gate symbol with its wires, names and value slots, showing row 0 (every input 0).

    The value slots carry ``data-kit-in="i"`` (input i) and ``data-kit-out="0"``; the kit's gates
    player copies the current row of the truth table into them.
    """
    ins, outs = truth_rows(inputs, {output: gate_expression(kind, inputs)})[0]
    n = len(inputs)
    height = max(120, 40 * n + 40)
    top, bottom = 20, height - 20
    mid = height / 2
    left = 14 + 10 * max(len(name) for name in inputs)
    back = left + 52
    shape, pins, (end, _) = _gate_shape(kind, n, back, top, bottom - top, 40, 20, 10, 60, 6)
    width = end + 58 + 10 * len(output)
    parts = [_svg_open("gate", ident, label, width, height), *shape]
    wires = []
    for i, (name, (reach, y)) in enumerate(zip(inputs, pins)):
        wires.append(f"M{left} {_num(y)}H{_num(reach)}")
        parts.append(_text(left - 6, y + 5, "kd-name", name, anchor="end"))
        parts.append(f'<text class="kd-v" x="{_num((left + back) / 2)}" y="{_num(y - 8)}" text-anchor="middle" '
                     f'data-kit-in="{i}">{ins[i]}</text>')
    wires.append(f"M{_num(end)} {_num(mid)}H{_num(end + 48)}")
    parts.append(f'<path class="kd-wire" d="{"".join(wires)}"/>')
    parts.append(_text(end + 54, mid + 5, "kd-name", output, anchor="start"))
    parts.append(f'<text class="kd-v" x="{_num(end + 24)}" y="{_num(mid - 8)}" text-anchor="middle" '
                 f'data-kit-out="0">{outs}</text>')
    parts.append("</svg>")
    return "".join(parts) + "\n"


# --- circuits of gates ------------------------------------------------------------------------------

MAX_GATES = 12
MAX_ROW_INPUTS = 10  # a circuit with [[row]] entries stores only the rows listed, not 2 ** inputs
MAX_ROWS = 2 ** MAX_INPUTS
MAX_PART_LABEL = 24
_TOP_KEYS = {"inputs", "outputs", "gate", "state", "row", "expect"}
_GATE_KEYS, _STATE_KEYS, _ROW_KEYS = {"id", "type", "in", "col"}, {"in", "out"}, {"in", "given"}


class Gate:
    """One part of a circuit: its id, kind, input nets (top pin first) and column hint; the nets it
    drives (a gate drives the net named by its id; a block, the nets of its ``out``), and for a
    block its pin names (inputs, outputs) and label. ``func`` is None when every row gives the
    values the part drives."""
    def __init__(self, ident: str, kind: str, ins: list[str], col: int | None, outs: list[str] | None = None,
                 pins: tuple[list[str], list[str]] | None = None, label: str | None = None):
        self.id, self.kind, self.ins, self.col = ident, kind, ins, col
        self.outs = outs or [ident]
        self.pins, self.label = pins, label
        self.func = SYMBOLS[kind].func(self) if SYMBOLS[kind].func else None


class Symbol:
    """One kind of part a circuit may hold. ``SYMBOLS`` maps the [[gate]] type to it, so a new kind
    is one new entry and no change to the code that reads, evaluates or lays out a circuit.

    ``read(entry)`` checks a [[gate]] entry's own keys and returns the Gate. ``pitches(gate)`` is its
    height in pin pitches. ``draw(gate, back, top, span)`` returns its SVG parts, the point where
    each input wire ends, the point each driven net leaves from, and its right edge. ``func(gate)``
    returns its one output as a function of the nets, or ``func`` is None: each [[row]] gives the
    values it drives (a flip-flop's stored bit, a block's outputs). ``keys`` are the [[gate]] keys
    it takes beyond id, type, in and col.
    """
    def __init__(self, read: Callable[[dict], Gate], pitches: Callable[[Gate], int],
                 draw: Callable[[Gate, float, float, float],
                                tuple[list[str], list[tuple[float, float]], list[tuple[float, float]], float]],
                 func: Callable[[Gate], Callable[..., int]] | None = None, keys: frozenset[str] = frozenset()):
        self.read, self.pitches, self.draw, self.func, self.keys = read, pitches, draw, func, keys


class Row:
    """One stored state: input bits, output bits, every net's value, and (in a circuit with a loop)
    the rows from which flipping one input leads here."""
    def __init__(self, ins: str, outs: str, nets: dict[str, int], came_from: list[int] | None):
        self.ins, self.outs, self.nets, self.came_from = ins, outs, nets, came_from


class Circuit:
    def __init__(self, inputs: list[str], outputs: list[str], gates: list[Gate], cols: dict[str, int],
                 rows: list[Row], looped: bool, listed: bool = False):
        self.inputs, self.outputs, self.gates, self.cols, self.rows, self.looped, self.listed = (
            inputs, outputs, gates, cols, rows, looped, listed)


def _names(value: object, what: str, most: int) -> list[str]:
    if not isinstance(value, list) or not 1 <= len(value) <= most or not all(isinstance(v, str) for v in value):
        raise ValueError(f"{what} must list 1 to {most} names")
    if len(set(value)) != len(value):
        raise ValueError(f"{what} names a net twice")
    return value


def _loop(gates: list[Gate]) -> list[str]:
    """The parts of one loop through outputs worked out from inputs, or [] when there is none. A part
    whose values each row gives (a flip-flop) breaks a loop."""
    state: dict[str, int] = {}
    path: list[str] = []

    def visit(p: Gate) -> list[str]:
        state[p.id] = 1
        path.append(p.id)
        for g in gates:
            if p.func is not None and any(n in g.ins for n in p.outs):
                if state.get(g.id) == 1:
                    return path[path.index(g.id):]
                if g.id not in state and (found := visit(g)):
                    return found
        state[p.id] = 2
        path.pop()
        return []

    for g in gates:
        if g.id not in state and (found := visit(g)):
            return found
    return []


def _columns(gates: list[Gate]) -> dict[str, int]:
    """Each part's column: its ``col`` if given, else one right of the parts driving it."""
    by_id = {g.id: g for g in gates}
    driver = {n: g.id for g in gates for n in g.outs}
    cols: dict[str, int] = {}
    busy: set[str] = set()

    def place(gid: str) -> int:
        g = by_id[gid]
        if gid not in cols:
            if g.col is not None:
                cols[gid] = g.col
            else:
                if gid in busy:
                    raise ValueError(f"gate {gid} is in a loop: give the gates of a loop a col")
                busy.add(gid)
                cols[gid] = 1 + max((place(driver[n]) for n in g.ins if n in driver), default=-1)
        return cols[gid]

    for gid in by_id:
        place(gid)
    empty = sorted(set(range(max(cols.values()) + 1)) - set(cols.values()))
    if empty:
        raise ValueError(f"column {empty[0]} has no gates")
    return cols


def _settle(gates: list[Gate], values: dict[str, int]) -> dict[str, int]:
    """Every gate at once, again and again, until nothing changes; a bounded number of times."""
    for _ in range(2 * len(gates) + 2):
        new = {**values, **{g.id: g.func(**values) for g in gates}}
        if new == values:
            return values
        values = new
    raise ValueError("the circuit does not settle: " + ", ".join(f"{k} = {v}" for k, v in values.items()))


def _state(entry: object, inputs: list[str], outputs: list[str]) -> tuple[str, str]:
    if not isinstance(entry, dict) or set(entry) != _STATE_KEYS:
        raise ValueError("each [[state]] has exactly in = {...} and out = {...}")
    bits = []
    for key, names in (("in", inputs), ("out", outputs)):
        table = entry[key]
        if not isinstance(table, dict) or set(table) != set(names) or any(v not in (0, 1) or isinstance(v, bool)
                                                                          for v in table.values()):
            raise ValueError(f"a state's {key} gives 0 or 1 for each of {', '.join(names)}")
        bits.append("".join(str(table[n]) for n in names))
    return bits[0], bits[1]


def _state_rows(inputs: list[str], outputs: list[str], gates: list[Gate], states: object) -> list[Row]:
    """Check the listed states of a circuit with a loop: the first holds with every input 0, and the
    states reached by flipping one input at a time, from the first on, are exactly the listed ones."""
    if not isinstance(states, list) or not 1 <= len(states) <= 2 ** MAX_INPUTS:
        raise ValueError("a circuit with a loop lists its states as [[state]] entries")
    listed = [_state(s, inputs, outputs) for s in states]
    if len(set(listed)) != len(listed):
        raise ValueError("a state is listed twice")
    index = {key: i for i, key in enumerate(listed)}
    ins0, outs0 = listed[0]
    if set(ins0) != {"0"}:
        raise ValueError("the first state has every input 0")

    def bits(names: list[str], values: dict[str, int]) -> str:
        return "".join(str(values[n]) for n in names)

    start = {n: 0 for n in inputs} | {g.id: 0 for g in gates} | dict(zip(outputs, map(int, outs0)))
    start = _settle(gates, start)
    if bits(outputs, start) != outs0:
        raise ValueError("the first state does not hold: " + row_words(inputs, outputs, ins0, bits(outputs, start)))
    seen, came = {0: start}, {i: [] for i in range(len(listed))}
    queue = [0]
    while queue:
        i = queue.pop(0)
        for name in inputs:
            values = _settle(gates, {**seen[i], name: 1 - seen[i][name]})
            key = (bits(inputs, values), bits(outputs, values))
            if key not in index:
                raise ValueError(f"flipping {name} from state {i} reaches a state not listed: "
                                 + row_words(inputs, outputs, *key))
            j = index[key]
            if j in seen and seen[j] != values:
                raise ValueError(f"state {j} is reached with different values inside the circuit")
            if i not in came[j]:
                came[j].append(i)
            if j not in seen:
                seen[j] = values
                queue.append(j)
    lost = [i for i in range(len(listed)) if i not in seen]
    if lost:
        raise ValueError(f"state {lost[0]} is listed but cannot be reached from the first")
    nets = [*inputs, *(g.id for g in gates)]
    return [Row(ins, outs, {n: seen[i][n] for n in nets}, sorted(came[i])) for i, (ins, outs) in enumerate(listed)]


def _evaluator(inputs: list[str], gates: list[Gate], nets: list[str],
               forced: Mapping[str, int] | None = None) -> Callable[[Mapping[str, int]], dict[str, int]]:
    """Every net from the inputs (and the values each row gives), the worked-out parts in an order
    where each part's inputs are known first. A ``forced`` net keeps its value whatever drives it
    (a stuck-at fault)."""
    forced = forced or {}
    known = set(inputs) | {n for g in gates if g.func is None for n in g.outs}
    order: list[Gate] = []
    todo = [g for g in gates if g.func is not None]
    while len(order) < len(todo):
        order += [g for g in todo if g not in order and all(n in known or n in {h.id for h in order} for n in g.ins)]

    def evaluate(env: Mapping[str, int]) -> dict[str, int]:
        values = {**env, **forced}
        for g in order:
            values[g.id] = forced[g.id] if g.id in forced else g.func(**values)
        return {n: values[n] for n in nets}

    return evaluate


def _listed_rows(inputs: list[str], outputs: list[str], gates: list[Gate], nets: list[str], rows: object,
                 expect: object) -> list[Row]:
    """The [[row]] entries of a circuit with a flip-flop or a block: each gives every input and every
    net such a part drives; the rest of the circuit is worked out from them, row by row."""
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_ROWS:
        raise ValueError(f"a circuit with a dff or a block lists 1 to {MAX_ROWS} [[row]] entries")
    given = {n: g for g in gates if g.func is None for n in g.outs}
    evaluate = _evaluator(inputs, gates, nets)
    out: list[Row] = []
    for k, entry in enumerate(rows):
        if not isinstance(entry, dict) or set(entry) != _ROW_KEYS:
            raise ValueError("each [[row]] has exactly in = {...} and given = {...}")
        env: dict[str, int] = {}
        for key, names in (("in", inputs), ("given", list(given))):
            table = entry[key]
            if not isinstance(table, dict):
                raise ValueError(f"row {k}: {key} maps names to 0 or 1")
            for n in names:
                if n not in table:
                    raise ValueError(f"row {k} does not give input {n!r}" if key == "in" else
                                     f"row {k} does not give {n!r}, driven by {given[n].kind} {given[n].id!r}")
            for n, v in table.items():
                if n not in names:
                    raise ValueError(f"row {k} gives {n!r}, which is not "
                                     + ("an input" if key == "in" else "driven by a dff or a block"))
                if v not in (0, 1) or isinstance(v, bool):
                    raise ValueError(f"row {k} gives 0 or 1 for each net, not {v!r} for {n}")
                env[n] = v
        values = evaluate(env)
        out.append(Row("".join(str(values[n]) for n in inputs), "".join(str(values[n]) for n in outputs), values, None))
    if not isinstance(expect, dict) or not all(isinstance(v, str) for v in expect.values()):
        raise ValueError("expect maps an output to its column of bits, row 0 first")
    for name, want in expect.items():
        if name not in outputs:
            raise ValueError(f"expect names an unknown output {name!r}")
        if len(want) != len(out) or set(want) - {"0", "1"}:
            raise ValueError(f"expected column for {name} needs {len(out)} bits of 0 and 1")
        bad = [str(k) for k, r in enumerate(out) if str(r.nets[name]) != want[k]]
        if bad:
            raise ValueError(f"{name} disagrees with its expected column on rows {', '.join(bad)}")
    return out


def _plain(name: object, what: str = "net") -> None:
    if not isinstance(name, str) or not NAME.match(name) or keyword.iskeyword(name):
        raise ValueError(f"not a plain {what} name: {name!r}")


def parse_circuit(data: Mapping) -> Circuit:
    """A netlist read from TOML, checked, with every row a reader can reach evaluated and stored."""
    if set(data) - _TOP_KEYS:
        raise ValueError(f"unknown netlist key {sorted(set(data) - _TOP_KEYS)[0]!r}")
    inputs = _names(data.get("inputs"), "inputs", MAX_ROW_INPUTS if "row" in data else MAX_INPUTS)
    outputs = _names(data.get("outputs"), "outputs", MAX_INPUTS)
    raw = data.get("gate")
    if not isinstance(raw, list) or not 1 <= len(raw) <= MAX_GATES:
        raise ValueError(f"a circuit has 1 to {MAX_GATES} [[gate]] entries")
    gates: list[Gate] = []
    nets = list(inputs)
    for name in [*inputs, *outputs]:
        _plain(name)
    for entry in raw:
        if not isinstance(entry, dict) or not {"id", "type", "in"} <= set(entry):
            raise ValueError("each [[gate]] has id, type and in, and may have col")
        symbol = SYMBOLS.get(entry["type"]) if isinstance(entry["type"], str) else None
        if symbol is None:
            raise ValueError(f"unknown gate type {entry['type']!r}: use one of {', '.join(SYMBOLS)}")
        if set(entry) - _GATE_KEYS - symbol.keys:
            also = f"; a {entry['type']} also takes {', '.join(sorted(symbol.keys))}" if symbol.keys else ""
            raise ValueError(f"each [[gate]] has id, type and in, and may have col{also}")
        col = entry.get("col")
        if col is not None and (not isinstance(col, int) or isinstance(col, bool) or not 0 <= col < MAX_GATES):
            raise ValueError(f"col of gate {entry['id']!r} must be a whole number from 0 to {MAX_GATES - 1}")
        g = symbol.read(entry)
        for name in [g.id, *g.ins, *g.outs]:
            _plain(name)
        if g.id in {h.id for h in gates}:
            raise ValueError(f"two parts have the id {g.id!r}")
        nets += g.outs
        gates.append(g)
    if len(set(nets)) != len(nets):
        raise ValueError("every input and gate id must be a different name (a block's output nets too)")
    for g in gates:
        for n in g.ins:
            if n not in nets:
                raise ValueError(f"net {n!r} into gate {g.id!r} is driven by nothing")
    for o in outputs:
        if o not in nets[len(inputs):]:
            raise ValueError(f"output {o!r} is not driven by a gate")
    used = {n for g in gates for n in g.ins} | set(outputs)
    for n in nets:
        if n not in used:
            raise ValueError(f"net {n!r} goes nowhere")
    loop = _loop(gates)
    held = any(g.func is None for g in gates)
    if held and loop:
        raise ValueError(f"combinational loop through {', '.join(loop)}: a loop in a circuit with a dff or a "
                         "block passes through a dff")
    if loop and "state" not in data:
        raise ValueError(f"combinational loop through {', '.join(loop)}: "
                         "a circuit with a loop lists its [[state]] entries")
    if not loop and "state" in data:
        raise ValueError("[[state]] entries are only for a circuit with a loop")
    if loop and "expect" in data:
        raise ValueError("expect is for a circuit without a loop; its [[state]] entries already say what to expect")
    if held and "row" not in data:
        raise ValueError("a circuit with a dff or a block lists its [[row]] entries: the value of each input and "
                         "of each net a dff or a block drives")
    if not held and "row" in data:
        raise ValueError("[[row]] entries are for a circuit with a dff or a block")
    cols = _columns(gates)
    if loop:
        return Circuit(inputs, outputs, gates, cols, _state_rows(inputs, outputs, gates, data["state"]), True)
    if held:
        rows = _listed_rows(inputs, outputs, gates, nets, data["row"], data.get("expect", {}))
        return Circuit(inputs, outputs, gates, cols, rows, False, True)
    evaluate = _evaluator(inputs, gates, nets)
    expect = data.get("expect", {})
    if not isinstance(expect, dict) or not all(isinstance(v, str) for v in expect.values()):
        raise ValueError("expect maps an output to its column of bits, row 0 first")
    table = truth_rows(inputs, {o: (lambda o: lambda **env: evaluate(env)[o])(o) for o in outputs}, expect)
    rows = [Row(ins, outs, evaluate({n: int(b) for n, b in zip(inputs, ins)}), None) for ins, outs in table]
    return Circuit(inputs, outputs, gates, cols, rows, False)


def circuit_from_toml(text: str) -> Circuit:
    import tomllib

    return parse_circuit(tomllib.loads(text))


def stuck_rows(c: Circuit, net: str, value: int) -> list[Row]:
    """Every row of the circuit with one net stuck at ``value``: the same evaluator, that net forced
    (the whole net, every branch of it), for the same input rows."""
    if c.looped or c.listed:
        raise ValueError("--stuck needs a circuit without a loop, a dff or a block, so that every row is "
                         "worked out from its inputs")
    nets = list(c.rows[0].nets)
    if net not in nets:
        raise ValueError(f"--stuck {net}: not a net of this circuit; its nets are {', '.join(nets)}")
    evaluate = _evaluator(c.inputs, c.gates, nets, {net: value})
    out = []
    for row in c.rows:
        values = evaluate({n: int(b) for n, b in zip(c.inputs, row.ins)})
        out.append(Row(row.ins, "".join(str(values[o]) for o in c.outputs), values, None))
    return out


def stuck_words(stuck: tuple[str, int]) -> str:
    return f"{stuck[0]} stuck at {stuck[1]}"


# Layout, in SVG units: pin pitch, gap between stacked gates, wire track pitch, room before a column,
# lane pitch and distance from the gates, width of a character, room kept around gates and wires.
_PITCH, _GAP, _TRACK, _TAIL, _LANE, _LANE_GAP, _CH, _MARGIN, _NEAR = 24, 24, 12, 14, 14, 20, 9, 8, 8
_SHAPE = (20, 10, 6, 40, 5)  # flat part of an AND, bulge of an OR, XOR gap, NOT length, bubble radius
_MUX, _FF = (40, 12), 40  # width and corner cut of a multiplexer; width of a flip-flop


def _read_gate(entry: dict) -> Gate:
    ins = _names(entry["in"], f"the inputs of gate {entry['id']!r}", MAX_GATE_INPUTS)
    gate_expression(entry["type"], ins)  # checks the number of inputs
    return Gate(entry["id"], entry["type"], ins, entry.get("col"))


def _gate_symbol(kind: str) -> Symbol:
    def draw(g: Gate, back: float, top: float, span: float):
        parts, pins, out = _gate_shape(kind, len(g.ins), back, top, span, *_SHAPE)
        return parts, pins, [out], out[0]

    return Symbol(_read_gate, lambda g: max(2, len(g.ins) + 1), draw,
                  lambda g: boolean_function(gate_expression(kind, g.ins)))


def _read_fixed(kind: str, count: int, words: str) -> Callable[[dict], Gate]:
    def read(entry: dict) -> Gate:
        ins = _names(entry["in"], f"the inputs of {kind} {entry['id']!r}", count)
        if len(ins) != count:
            raise ValueError(f"a {kind} has {words}")
        return Gate(entry["id"], kind, ins, entry.get("col"))
    return read


def _box(x0: float, y0: float, x1: float, y1: float) -> str:
    return f'<path class="kd-gate-body" d="M{_num(x0)} {_num(y0)}H{_num(x1)}V{_num(y1)}H{_num(x0)}Z"/>'


def _mux2_draw(g: Gate, back: float, top: float, span: float):
    """A 2-to-1 multiplexer: a trapezoid, the input chosen when the select is 0 at the top, the one
    chosen at 1 below it, then the select, each marked inside (0, 1, sel); the output at the middle."""
    w, cut = _MUX
    right, bottom = back + w, top + span
    body = (f'<path class="kd-gate-body" d="M{_num(back)} {_num(top)}L{_num(right)} {_num(top + cut)}'
            f'V{_num(bottom - cut)}L{_num(back)} {_num(bottom)}Z"/>')
    pins = [(back, top + _PITCH * (i + 1)) for i in range(3)]
    marks = [_text(back + 5, y + 5, "kd-pin", word, "start") for (_, y), word in zip(pins, ("0", "1", "sel"))]
    return [body, *marks], pins, [(right, top + span / 2)], right


def _dff_draw(g: Gate, back: float, top: float, span: float):
    """A D flip-flop: a box, D at the top pin and the clock below it marked with a triangle; Q leaves
    the right edge level with D."""
    right = back + _FF
    d, clk = top + _PITCH, top + 2 * _PITCH
    parts = [_box(back, top, right, top + span),
             f'<path class="kd-clock" d="M{_num(back)} {_num(clk - 7)}L{_num(back + 9)} {_num(clk)}'
             f'L{_num(back)} {_num(clk + 7)}"/>',
             _text(back + 5, d + 5, "kd-pin", "D", "start"), _text(right - 5, d + 5, "kd-pin", "Q", "end")]
    return parts, [(back, d), (back, clk)], [(right, d)], right


def _read_block(entry: dict) -> Gate:
    gid = entry["id"]
    tables = []
    for key in ("in", "out"):
        table = entry.get(key)
        if (not isinstance(table, dict) or not 1 <= len(table) <= MAX_INPUTS
                or not all(isinstance(v, str) for v in table.values())):
            raise ValueError(f"block {gid!r}: {key} maps each pin name to a net, 1 to {MAX_INPUTS} pins")
        tables.append(table)
    seen: set[str] = set()
    for pin in [*tables[0], *tables[1]]:
        _plain(pin, "pin")
        if pin in seen:
            raise ValueError(f"block {gid!r} names pin {pin!r} twice")
        seen.add(pin)
    label = entry.get("label", gid)
    if (not isinstance(label, str) or not 1 <= len(label) <= MAX_PART_LABEL or label != label.strip()
            or not label.isprintable()):
        raise ValueError(f"block {gid!r}: a label of 1 to {MAX_PART_LABEL} characters, no outer spaces")
    ins = _names(list(tables[0].values()), f"the inputs of block {gid!r}", MAX_INPUTS)
    outs = _names(list(tables[1].values()), f"the outputs of block {gid!r}", MAX_INPUTS)
    return Gate(gid, "block", ins, entry.get("col"), outs, (list(tables[0]), list(tables[1])), label)


def _block_draw(g: Gate, back: float, top: float, span: float):
    """A labelled box: the label on its top line, then the input pins down the left edge and the
    output pins down the right, each named inside, both sides centred under the label."""
    ins, outs = g.pins
    k = max(len(ins), len(outs))
    w = max(_CH * len(g.label) + 16, _CH * (max(map(len, ins)) + max(map(len, outs))) + 24, 48)
    right = back + w

    def ys(n: int) -> list[float]:
        return [top + _PITCH * (i + 2) + _PITCH * (k - n) / 2 for i in range(n)]

    pins = [(back, y) for y in ys(len(ins))]
    outs_at = [(right, y) for y in ys(len(outs))]
    parts = [_box(back, top, right, top + span), _text(back + w / 2, top + 18, "kd-part-name", g.label)]
    parts += [_text(back + 5, y + 5, "kd-pin", name, "start") for name, (_, y) in zip(ins, pins)]
    parts += [_text(right - 5, y + 5, "kd-pin", name, "end") for name, (_, y) in zip(outs, outs_at)]
    return parts, pins, outs_at, right


SYMBOLS: dict[str, Symbol] = {kind: _gate_symbol(kind) for kind in GATE_BASE} | {
    "mux2": Symbol(_read_fixed("mux2", 3, "three inputs: the net chosen when the select is 0, the net chosen "
                               "when it is 1, then the select"),
                   lambda g: 4, _mux2_draw, lambda g: (lambda i0, i1, s: lambda **v: v[i1] if v[s] else v[i0])(*g.ins)),
    "dff": Symbol(_read_fixed("dff", 2, "two inputs: d, then clk"), lambda g: 3, _dff_draw),
    "block": Symbol(_read_block, lambda g: max(len(g.pins[0]), len(g.pins[1])) + 2, _block_draw,
                    keys=frozenset({"out", "label"})),
}


class Layout:
    """Where everything goes. ``wires`` maps a net to its horizontal (y, x1, x2) and vertical
    (x, y1, y2) segments, merged; ``dots`` to the points where it branches."""
    def __init__(self) -> None:
        self.width = self.height = 0.0
        self.shapes: list[str] = []
        self.boxes: dict[str, tuple[float, float, float, float]] = {}
        self.pins: dict[tuple[str, int], tuple[float, float]] = {}
        self.outs: dict[str, tuple[float, float]] = {}
        self.wires: dict[str, tuple[list[tuple[float, float, float]], list[tuple[float, float, float]]]] = {}
        self.dots: dict[str, list[tuple[float, float]]] = {}
        self.texts: list[tuple[str, float, float, str, str]] = []
        self.slots: dict[str, tuple[float, float, str]] = {}


def _merge(segments: list[tuple[float, float, float]]) -> list[tuple[float, float, float]]:
    """Collinear pieces of one net that touch or overlap become one segment."""
    out: list[tuple[float, float, float]] = []
    for at, a, b in sorted((at, min(a, b), max(a, b)) for at, a, b in segments if a != b):
        if out and out[-1][0] == at and a <= out[-1][2]:
            out[-1] = (at, out[-1][1], max(b, out[-1][2]))
        else:
            out.append((at, a, b))
    return out


def _branch_points(hs: list[tuple[float, float, float]],
                   vs: list[tuple[float, float, float]]) -> list[tuple[float, float]]:
    """Points where three or more wire ends meet (a wire passing through counts twice)."""
    points = {(x1, y) for y, x1, _ in hs} | {(x2, y) for y, _, x2 in hs}
    points |= {(x, y1) for x, y1, _ in vs} | {(x, y2) for x, _, y2 in vs}
    points |= {(x, y) for y, x1, x2 in hs for x, y1, y2 in vs if x1 <= x <= x2 and y1 <= y <= y2}

    def degree(px: float, py: float) -> int:
        d = 0
        for at, a, b, x, y in [(y, x1, x2, px, py) for y, x1, x2 in hs] + [(x, y1, y2, py, px) for x, y1, y2 in vs]:
            if at == y and a <= x <= b:
                d += 1 if x in (a, b) else 2
        return d

    return sorted(p for p in points if degree(*p) >= 3)


def circuit_layout(c: Circuit) -> Layout:
    """Gates in columns, left to right; wires as horizontal and vertical lines.

    A net leaves its source (an input at the left edge, or a gate's output) and reaches each pin
    through a vertical track in the channel before the pin's column. When the pin is further right,
    the net crosses the columns between on a free horizontal line; when no line is free, or the pin
    is not to the right (a loop), it runs in a lane above or below every gate.
    """
    ncol = max(c.cols.values()) + 1
    columns = [[g for g in c.gates if c.cols[g.id] == k] for k in range(ncol)]
    # Every span is a multiple of the pitch, so pins and outputs sit on a grid of half a pitch: two
    # heights are either equal or far enough apart to tell two wires apart.
    span = {g.id: _PITCH * SYMBOLS[g.kind].pitches(g) for g in c.gates}
    # Each part drawn once at the origin: where its pins and outputs sit, and its width.
    probe = {g.id: SYMBOLS[g.kind].draw(g, 0, 0, span[g.id]) for g in c.gates}
    stacks = [sum(span[g.id] for g in col) + _GAP * (len(col) - 1) for col in columns]
    area = max(stacks)
    top: dict[str, float] = {}
    for k, col in enumerate(columns):
        y = (area - stacks[k]) / 2
        for g in col:
            top[g.id] = y
            y += span[g.id] + _GAP

    def pin_y(g: Gate, i: int) -> float:
        return top[g.id] + probe[g.id][1][i][1]

    order = [*c.inputs, *(n for g in c.gates for n in g.outs)]
    sinks: dict[str, list[tuple[int, float, tuple]]] = {n: [] for n in order}
    for g in c.gates:
        for i, n in enumerate(g.ins):
            sinks[n].append((c.cols[g.id], pin_y(g, i), ("pin", g.id, i)))
    for o in c.outputs:
        sinks[o].append((ncol, -1.0, ("right",)))
    src_col = {n: -1 for n in c.inputs} | {n: c.cols[g.id] for g in c.gates for n in g.outs}
    src_y = {n: top[g.id] + y for g in c.gates for n, (_, y) in zip(g.outs, probe[g.id][2])}
    for n in c.inputs:
        first = next((y for col, y, _ in sinks[n] if col == 0), None)
        if first is not None:
            src_y[n] = first
    stubs: dict[int, list[tuple[float, str]]] = {k: [] for k in range(ncol + 1)}
    taps: dict[int, list[tuple[float, str]]] = {k: [] for k in range(ncol + 1)}
    for g in c.gates:
        stubs[c.cols[g.id] + 1] += [(src_y[n], n) for n in g.outs]
        taps[c.cols[g.id]] += [(pin_y(g, i), n) for i, n in enumerate(g.ins)]
    stubs[0] += [(src_y[n], n) for n in c.inputs if n in src_y]
    feeds: list[tuple[float, int, int, str]] = []

    def free(y: float, a: int, b: int, net: str) -> bool:
        """Can ``net`` run level at y from channel a to channel b without touching anything?"""
        for k in range(max(a, 0), min(b, ncol)):
            if any(top[g.id] - _MARGIN < y < top[g.id] + span[g.id] + _MARGIN for g in columns[k]):
                return False
        for ch in range(a, b + 1):
            if any(n != net and sy - 20 < y < sy + _NEAR for sy, n in stubs[ch]):
                return False
            if any(n != net and abs(ty - y) < _NEAR for ty, n in taps[ch]):
                return False
        return not any(n != net and fa <= b and a <= fb and abs(fy - y) < _NEAR for fy, fa, fb, n in feeds)

    lanes = {"top": 0, "bottom": 0}

    def lane(ys: list[float]) -> float:
        band = "top" if sum(ys) / len(ys) < area / 2 else "bottom"
        i = lanes[band]
        lanes[band] += 1
        return -(_LANE_GAP + i * _LANE) if band == "top" else area + _LANE_GAP + i * _LANE

    tracks: dict[int, dict[str, set[float]]] = {k: {} for k in range(ncol + 1)}
    entry: dict[tuple[int, str], float] = {}
    pieces: list[tuple[str, float, tuple, tuple]] = []
    lefts: dict[int, list[tuple[float, str]]] = {k: [] for k in range(ncol + 1)}
    rights: dict[int, list[tuple[float, str]]] = {k: [] for k in range(ncol + 1)}
    out_y: dict[str, float] = {}

    def track(ch: int, net: str, ys: set[float], enter: float) -> None:
        tracks[ch].setdefault(net, set()).update(ys)
        entry.setdefault((ch, net), enter)

    def tap(net: str, ch: int, y: float, target: tuple) -> None:
        pieces.append((net, y, ("track", ch), target))
        rights[ch].append((y, net))

    for net in order:
        cs, todo = src_col[net], list(sinks[net])
        if net not in src_y:
            col, y, target = todo[0]
            if free(y, 0, col, net):
                src_y[net] = y
                feeds.append((y, 0, col, net))
                pieces.append((net, y, ("src",), target))
                todo = todo[1:]
            else:
                src_y[net] = ly = lane([y for _, y, _ in todo])
                for col, y, target in todo:
                    track(col, net, {ly, y}, ly)
                    pieces.append((net, ly, ("src",), ("track", col)))
                    tap(net, col, y, target)
                continue
        sy = src_y[net]
        here: set[float] = set()
        band = []
        for col, y, target in todo:
            if target[0] == "right":
                if col == cs + 1 or free(sy, cs + 1, col, net):
                    if col != cs + 1:
                        feeds.append((sy, cs + 1, col, net))
                    pieces.append((net, sy, ("src",), target))
                    out_y[net] = sy
                else:
                    band.append((col, y, target))
            elif col == cs + 1 and y == sy:
                pieces.append((net, sy, ("src",), target))
            elif col == cs + 1:
                here |= {sy, y}
                tap(net, cs + 1, y, target)
            elif col > cs + 1 and free(y, cs + 1, col, net):
                feeds.append((y, cs + 1, col, net))
                if y != sy:
                    here |= {sy, y}
                pieces.append((net, y, ("track", cs + 1) if y != sy else ("src",), target))
            elif col > cs + 1 and free(sy, cs + 1, col, net):
                feeds.append((sy, cs + 1, col, net))
                pieces.append((net, sy, ("src",), ("track", col)))
                track(col, net, {sy, y}, sy)
                tap(net, col, y, target)
            else:
                band.append((col, y, target))
        if band:
            ly = lane([sy, *(y for _, y, t in band if t[0] != "right")])
            here |= {sy, ly}
            for col, y, target in band:
                if target[0] == "right":
                    pieces.append((net, ly, ("track", cs + 1), target))
                    out_y[net] = ly
                else:
                    pieces.append((net, ly, ("track", cs + 1), ("track", col)))
                    track(col, net, {ly, y}, ly)
                    tap(net, col, y, target)
        if here:
            track(cs + 1, net, here, sy)
            pieces.append((net, sy, ("src",), ("track", cs + 1)))
            lefts[cs + 1].append((sy, net))

    # Order the tracks of each channel: a wire ending at its track from the left must not run into
    # another net's wire leaving its track to the right at the same height.
    rank = {n: i for i, n in enumerate(order)}
    placed: dict[int, list[str]] = {}
    for ch, nets in tracks.items():
        waiting = sorted(nets, key=lambda n: (entry[(ch, n)], rank[n]))
        after = {n: {a for yl, a in lefts[ch] for yr, b in rights[ch]
                     if b == n and a != n and a in nets and abs(yl - yr) < _NEAR} for n in nets}
        placed[ch] = []
        while waiting:
            nxt = next((n for n in waiting if after[n] <= set(placed[ch])), None)
            if nxt is None:
                raise ValueError("this circuit cannot be drawn without wires running into each other: "
                                 "change the order of the gates or give col hints")
            placed[ch].append(nxt)
            waiting.remove(nxt)

    lay = Layout()
    dy = 26 + (_LANE_GAP + (lanes["top"] - 1) * _LANE if lanes["top"] else 0)
    x_in = 8 + _CH * max(len(n) for n in c.inputs) + 6
    track_x: dict[tuple[int, str], float] = {}
    left, backs = x_in, []
    for ch in range(ncol + 1):
        lead = 22 if ch == 0 else max([16] + [_CH * len(n) + 21 for g in columns[ch - 1] for n in g.outs
                                              if n not in c.outputs])
        start = left + lead
        for i, n in enumerate(placed[ch]):
            track_x[(ch, n)] = start + i * _TRACK
        right = start + max(len(placed[ch]) - 1, 0) * _TRACK + (_TAIL if ch < ncol else 24)
        if ch < ncol:
            backs.append(right)
            left = right + max(probe[g.id][3] for g in columns[ch])
    x_right = right
    for k, col in enumerate(columns):
        for g in col:
            shape, pins, outs, edge = SYMBOLS[g.kind].draw(g, backs[k], top[g.id] + dy, span[g.id])
            lay.shapes.append(f'<g class="kd-g" data-gate="{g.id}">{"".join(shape)}</g>')
            lay.boxes[g.id] = (backs[k], top[g.id] + dy, edge, top[g.id] + span[g.id] + dy)
            lay.outs.update(zip(g.outs, outs))
            for i, p in enumerate(pins):
                lay.pins[(g.id, i)] = p

    def x_of(net: str, spec: tuple) -> float:
        if spec[0] == "src":
            return x_in if net in c.inputs else lay.outs[net][0]
        if spec[0] == "track":
            return track_x[(spec[1], net)]
        if spec[0] == "pin":
            return lay.pins[(spec[1], spec[2])][0]
        return x_right

    for net in order:
        hs = [(y + dy, x_of(net, a), x_of(net, b)) for n, y, a, b in pieces if n == net]
        vs = [(track_x[(ch, net)], min(ys) + dy, max(ys) + dy)
              for ch in tracks for n, ys in tracks[ch].items() if n == net]
        hs, vs = _merge(hs), _merge(vs)
        lay.wires[net] = (hs, vs)
        lay.dots[net] = _branch_points(hs, vs)
    for n in c.inputs:
        y = src_y[n] + dy
        lay.texts.append(("kd-name", x_in - 6, y + 5, "end", n))
        lay.slots[n] = (x_in + 10, y - 6, "middle")
    for net in order[len(c.inputs):]:
        x, y = lay.outs[net]
        if net in c.outputs:
            y = out_y[net] + dy
            lay.texts.append(("kd-name", x_right + 6, y + 5, "start", net))
            lay.slots[net] = (x_right - 12, y - 6, "middle")
        else:
            lay.texts.append(("kd-net", x + 4, y - 6, "start", net))
            lay.slots[net] = (x + 8 + _CH * len(net), y - 6, "start")
    lay.width = x_right + 6 + _CH * max(len(o) for o in c.outputs) + 8
    bottom = area + (_LANE_GAP + (lanes["bottom"] - 1) * _LANE if lanes["bottom"] else 0)
    lay.height = bottom + dy + 14
    return lay


def _cross(x: float, y: float) -> str:
    return (f'<path class="kd-fault-x" d="M{_num(x - 5)} {_num(y - 5)}L{_num(x + 5)} {_num(y + 5)}'
            f'M{_num(x - 5)} {_num(y + 5)}L{_num(x + 5)} {_num(y - 5)}"/>')


def fault_marker(lay: Layout, stuck: tuple[str, int]) -> str:
    """A cross on the stuck net's wire, and under the circuit the same cross as a key beside the fault
    in words. The cross sits in the middle of the net's longest level wire; on a net that branches,
    on its stem, just after the point it leaves its source, since the fault holds every branch."""
    net = stuck[0]
    hs = lay.wires[net][0]
    if lay.dots[net]:
        sx, sy = lay.outs[net] if net in lay.outs else min((a, y) for y, a, _ in hs)
        end = next(b for y, a, b in hs if y == sy and a <= sx < b)
        x = sx + min(22, (end - sx) / 2)
    else:
        sy, a, b = max(hs, key=lambda h: h[2] - h[1])
        x = (a + b) / 2
    words_y = lay.height + 12
    return (f'<g class="kd-fault" data-fault="{net}" data-stuck="{stuck[1]}">{_cross(x, sy)}{_cross(13, words_y - 5)}'
            f'{_text(24, words_y, "kd-fault-note", stuck_words(stuck), "start")}</g>')


def circuit_svg(c: Circuit, ident: str, label: str, stuck: tuple[str, int] | None = None) -> str:
    """The circuit showing its first row. Every net's value slot carries ``data-kit-net``, and its
    wire and branch dots ``data-kit-wire`` (with ``is-on`` while it carries 1), for the gates player.
    With ``stuck`` (net, value), the circuit drawn is the faulty one: its first row, and a marker on
    the net with the fault in words under the circuit."""
    lay = circuit_layout(c)
    first = c.rows[0].nets if stuck is None else stuck_rows(c, *stuck)[0].nets
    width, height = lay.width, lay.height
    if stuck is not None:
        label = with_words(label, f"Fault: {stuck_words(stuck)}.")
        width, height = max(width, 32 + _CH * len(stuck_words(stuck))), height + 20
    parts = [_svg_open("circuit", ident, label, width, height), *lay.shapes]
    for net, (hs, vs) in lay.wires.items():
        on = " is-on" if first[net] else ""
        d = "".join(f"M{_num(a)} {_num(y)}H{_num(b)}" for y, a, b in hs)
        d += "".join(f"M{_num(x)} {_num(a)}V{_num(b)}" for x, a, b in vs)
        parts.append(f'<path class="kd-wire{on}" data-kit-wire="{net}" d="{d}"/>')
        parts += [f'<circle class="kd-dot{on}" data-kit-wire="{net}" cx="{_num(x)}" cy="{_num(y)}" r="3"/>'
                  for x, y in lay.dots[net]]
    if stuck is not None:
        parts.append(fault_marker(lay, stuck))
    parts += [_text(x, y, cls, body, anchor) for cls, x, y, anchor, body in lay.texts]
    for net, (x, y, anchor) in lay.slots.items():
        parts.append(f'<text class="kd-v" x="{_num(x)}" y="{_num(y)}" text-anchor="{anchor}" '
                     f'data-kit-net="{net}">{first[net]}</text>')
    parts.append("</svg>")
    return "".join(parts) + "\n"


def _stuck_html(c: Circuit, ident: str, label: str, stuck: tuple[str, int]) -> str:
    """The truth table of a circuit with a stuck net: the good outputs, the faulty outputs and whether
    the row detects the fault (an output differs). Such a row gets ``kd-detect``; ``data-nets`` are
    the faulty circuit's, as drawn."""
    head = "".join(f'<th scope="col" class="kd-in">{_esc(n)}</th>' for n in c.inputs)
    head += "".join(f'<th scope="col" class="kd-out">{_esc(n)} good</th>' for n in c.outputs)
    head += "".join(f'<th scope="col" class="kd-out kd-fault">{_esc(n)} faulty</th>' for n in c.outputs)
    head += '<th scope="col">detects</th>'
    fault = stuck_words(stuck)
    body = []
    for r, (row, bad) in enumerate(zip(c.rows, stuck_rows(c, *stuck))):
        differ = row.outs != bad.outs
        said = (f"{row_words(c.inputs, c.outputs, row.ins, row.outs)}; with {fault}, "
                + ", ".join(f"{o} = {b}" for o, b in zip(c.outputs, bad.outs))
                + (": the outputs differ, so this row detects the fault" if differ
                   else ": the outputs match, so this row does not detect it"))
        nets = " ".join(f"{n}={v}" for n, v in bad.nets.items())
        cls = ' class="kd-detect"' if differ else ""
        body.append(f'<tr{cls} data-row="{r}" data-in="{row.ins}" '
                    f'data-out="{row.outs}" data-faulty="{bad.outs}" data-nets="{nets}" data-say="{_esc(said)}">'
                    + "".join(f"<td>{b}</td>" for b in row.ins + row.outs + bad.outs)
                    + f"<td>{'yes' if differ else 'no'}</td></tr>")
    return (f'<table class="kd-table kd-tt-table" id="{ident}-table"><caption>{_esc(with_words(label, f"Fault: {fault}."))}'
            f"</caption><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>\n")


def circuit_html(c: Circuit, ident: str, label: str, stuck: tuple[str, int] | None = None) -> str:
    """The truth table (or, with a loop, the table of states), each row with the player's hooks and
    ``data-nets``, every net's value; a state's ``data-from`` names the rows one press away."""
    if stuck is not None:
        return _stuck_html(c, ident, label, stuck)
    head = "".join(f'<th scope="col" class="kd-in">{_esc(n)}</th>' for n in c.inputs)
    head += "".join(f'<th scope="col" class="kd-out">{_esc(n)}</th>' for n in c.outputs)
    body = []
    for r, row in enumerate(c.rows):
        came = "" if row.came_from is None else f' data-from="{" ".join(map(str, row.came_from))}"'
        nets = " ".join(f"{n}={v}" for n, v in row.nets.items())
        body.append(f'<tr data-row="{r}" data-in="{row.ins}" data-out="{row.outs}"{came} data-nets="{nets}" '
                    f'data-say="{_esc(row_words(c.inputs, c.outputs, row.ins, row.outs))}">'
                    + "".join(f"<td>{b}</td>" for b in row.ins + row.outs) + "</tr>")
    kind = "kd-state-table" if c.looped else "kd-row-table" if c.listed else "kd-tt-table"
    return (f'<table class="kd-table {kind}" id="{ident}-table"><caption>{_esc(label)}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>\n")


# --- bit rows ---------------------------------------------------------------------------------------

def to_bits(value: int, width: int) -> str:
    """The bit pattern of ``value`` in ``width`` bits; negative values in two's complement."""
    if not 1 <= width <= MAX_BITS:
        raise ValueError(f"width must be 1 to {MAX_BITS}")
    if not -(2 ** (width - 1)) <= value <= 2 ** width - 1:
        raise ValueError(f"{value} does not fit in {width} bits, signed or unsigned")
    return format(value % (2 ** width), f"0{width}b")


def from_bits(bits: str, signed: bool) -> int:
    """Read a bit string as unsigned, or as signed two's complement (top bit weighs -2**(n-1))."""
    if not bits or set(bits) - {"0", "1"}:
        raise ValueError(f"not a bit string: {bits!r}")
    value = int(bits, 2)
    return value - 2 ** len(bits) if signed and bits[0] == "1" else value


def to_hex(bits: str) -> str:
    return "0x" + format(int(bits, 2), f"0{(len(bits) + 3) // 4}X")


READINGS = ("unsigned", "signed", "hex")  # every reading, in the order a drawing shows them


def bits_readout(bits: str) -> dict[str, str]:
    return {"bits": bits, "unsigned": str(from_bits(bits, False)), "signed": str(from_bits(bits, True)),
            "hex": to_hex(bits)}


def readings_arg(text: str) -> tuple[str, ...]:
    """``--readings``: a comma list drawn from READINGS, shown in READINGS order. A lesson taught
    before two's complement asks for ``unsigned,hex``."""
    names = [n.strip() for n in text.split(",") if n.strip()]
    bad = [n for n in names if n not in READINGS]
    if not names or bad or len(set(names)) != len(names):
        raise argparse.ArgumentTypeError(f"readings are a comma list of {', '.join(READINGS)}, "
                                         f"each at most once; got {text!r}")
    return tuple(n for n in READINGS if n in names)


def reading_line(read: Mapping[str, str], readings: Sequence[str] = READINGS) -> str:
    """The words a bit row reads aloud, the same words the kit's register builds from a stored row."""
    return ", ".join(f"{name} {read[name]}" for name in readings)


def bits_svg(value: int, width: int, signed: bool, ident: str, label: str,
             readings: Sequence[str] = READINGS, answer: str = "") -> str:
    bits = to_bits(value, width)
    read = bits_readout(bits)
    box, gap, left = 52, 6, 8
    total = left * 2 + width * box + (width - 1) * gap
    parts = [_svg_open("bits", ident, label, total, 150)]
    data = "".join(f' data-{name}="{read[name]}"' for name in readings)
    parts.append(f'<g class="kd-bitrow" data-bits="{bits}"{data}>')
    for i, bit in enumerate(bits):
        k = width - 1 - i
        weight = -(2 ** k) if signed and k == width - 1 else 2 ** k
        x = left + i * (box + gap)
        cls = "kd-bit kd-sign" if signed and k == width - 1 else "kd-bit"
        parts.append(f'<g class="{cls}" id="{ident}-b{k}" data-bit="{k}" data-v="{bit}" data-w="{weight}">'
                     + _text(x + box / 2, 18, "kd-idx", f"bit {k}")
                     + f'<rect class="kd-bit-box" x="{x}" y="28" width="{box}" height="{box}" rx="6"/>'
                     + f'<text class="kd-bit-v" x="{_num(x + box / 2)}" y="63" text-anchor="middle" '
                     f'data-kit-v="{i}">{bit}</text>'
                     + _text(x + box / 2, 100, "kd-w", str(weight)) + "</g>")
    parts.append("</g>")
    parts.append(f'<text class="kd-read" x="{left}" y="136" text-anchor="start" data-kit-read=""{answer}>'
                 f"{_esc(reading_line(read, readings))}</text>")
    parts.append("</svg>")
    return "".join(parts) + "\n"


def bits_html(value: int, width: int, signed: bool, ident: str, label: str,
              readings: Sequence[str] = READINGS, answer: str = "") -> str:
    bits = to_bits(value, width)
    read = bits_readout(bits)
    weights = [-(2 ** k) if signed and k == width - 1 else 2 ** k for k in range(width - 1, -1, -1)]
    idx = "".join(f'<th scope="col">bit {width - 1 - i}</th>' for i in range(width))
    vals = "".join(f"<td>{b}</td>" for b in bits)
    wts = "".join(f"<td>{w}</td>" for w in weights)
    return (f'<table class="kd-table kd-bits-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
            f'<thead><tr><td></td>{idx}</tr></thead><tbody><tr><th scope="row">Value</th>{vals}</tr>'
            f'<tr><th scope="row">Weight</th>{wts}</tr></tbody></table>'
            f'<p class="kd-read"{answer}>{_esc(reading_line(read, readings))}</p>\n')


MAX_STATE_BITS = 8


def bit_states_html(width: int, ident: str, label: str, readings: Sequence[str] = READINGS,
                    answer: str = "") -> str:
    """Every pattern of ``width`` bits, in counting order, read unsigned, signed and hex (or only
    ``readings``): the stored states of the kit's bit register (``data-kit="bits"``). A row header
    holds the pattern; the column headers are the words the register reads aloud. 4 bits take about
    1 KB, 8 bits about 19 KB, or about 16 KB read unsigned and hex only. ``answer`` (a predict mark)
    goes on the reading columns' heads and cells, never on the pattern.
    """
    if not 1 <= width <= MAX_STATE_BITS:
        raise ValueError(f"a table of every state takes a width of 1 to {MAX_STATE_BITS} bits")
    head = '<th scope="col">bits</th>' + "".join(f'<th scope="col"{answer}>{name}</th>' for name in readings)
    body = []
    for pattern in range(2 ** width):
        read = bits_readout(format(pattern, f"0{width}b"))
        cells = "".join(f"<td{answer}>{read[name]}</td>" for name in readings)
        body.append(f'<tr><th scope="row">{read["bits"]}</th>{cells}</tr>')
    return (f'<table class="kd-table kd-states-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
            f'<thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>\n')
# --- number wheels ----------------------------------------------------------------------------------

# Radii of the signed, unsigned and bits rings, and whether labels run along the spokes (32 places
# leave no room for level labels). The spacing assumes monospace text no larger than 12 px
# (0.6 em a character); the stylesheet must keep wheel text at or below that size.
WHEEL_RINGS = {3: (50, 76, 104, False), 4: (60, 88, 120, False), 5: (80, 110, 150, True)}
CHAR_W = 7.2


class Wheel:
    """The 2**width bit patterns of a number wheel, 0 at the top and counting up clockwise, each
    read unsigned and as two's complement. ``start`` and ``add`` make one step: adding ``add`` moves
    that many places (clockwise when positive), and the step records carry out and overflow."""

    def __init__(self, width: int, highlight: Sequence[int] = (), start: int | None = None,
                 add: int | None = None):
        if width not in WHEEL_RINGS:
            raise ValueError(f"a wheel is {min(WHEEL_RINGS)} to {max(WHEEL_RINGS)} bits wide")
        if (start is None) != (add is None):
            raise ValueError("a step needs both --from and --add")
        self.width, self.size = width, 2 ** width
        self.places = [bits_readout(format(p, f"0{width}b")) for p in range(self.size)]
        self.on = {int(to_bits(v, width), 2) for v in highlight}
        self.step = None
        if start is not None:
            a, b = to_bits(start, width), to_bits(add, width)
            ua, ub = int(a, 2), int(b, 2)
            total = (ua + ub) % self.size
            sa, sb, sr = from_bits(a, True), from_bits(b, True), from_bits(self.places[total]["bits"], True)
            self.step = {"from": ua, "add": add, "to": total, "a": a, "b": b,
                         "carry": int(ua + ub >= self.size), "overflow": int(sa + sb != sr),
                         "unsigned": (ua, ub, total), "signed": (sa, sb, sr)}

    def notes(self) -> list[str]:
        top = self.size // 2 - 1
        return [f"unsigned wrap: {self.size - 1} to 0", f"signed wrap: {top} to {-top - 1}"]

    def readout(self) -> list[str]:
        if self.step is None:
            return []
        s = self.step
        (ua, ub, ur), (sa, sb, sr) = s["unsigned"], s["signed"]
        return [f"{s['a']} + {s['b']} = {self.places[s['to']]['bits']}",
                f"unsigned {ua} + {ub} gives {ur}: " + ("carry out, wrapped" if s["carry"] else "no carry out"),
                f"signed {sa} + {sb} gives {sr}: " + ("overflow, wrapped" if s["overflow"] else "no overflow")]


def wheel_svg(wh: Wheel, ident: str, label: str) -> str:
    r_signed, r_unsigned, r_bits, radial = WHEEL_RINGS[wh.width]
    ring = r_bits + wh.width * CHAR_W / 2 + 6
    arc = ring + 10
    lines = wh.readout()
    width = max(2 * (arc + 6), 16 + CHAR_W * max((len(t) for t in [*lines, *wh.notes()]), default=0))
    cx, cy = width / 2, 30 + arc
    step = 2 * math.pi / wh.size

    def at(r: float, p: float) -> tuple[float, float]:
        return cx + r * math.sin(p * step), cy - r * math.cos(p * step)

    parts = [_svg_open("wheel", ident, label, width, cy + arc + 34 + 20 * len(lines))]
    parts.append(f'<circle class="kd-wh-ring" cx="{_num(cx)}" cy="{_num(cy)}" r="{_num(ring)}"/>')
    for p, read in enumerate(wh.places):
        cls = "kd-wh-pos" + (" kd-wh-on" if p in wh.on else "")
        if wh.step and p == wh.step["from"]:
            cls += " kd-wh-from"
        if wh.step and p == wh.step["to"]:
            cls += " kd-wh-to"
        dx, dy = at(ring, p)
        parts.append(f'<g class="{cls}" id="{ident}-p{p}" data-bits="{read["bits"]}" '
                     f'data-unsigned="{read["unsigned"]}" data-signed="{read["signed"]}">'
                     f'<circle class="kd-wh-dot" cx="{_num(dx)}" cy="{_num(dy)}" r="{5 if p in wh.on else 3}"/>')
        for r, key in ((r_bits, "bits"), (r_unsigned, "unsigned"), (r_signed, "signed")):
            x, y = at(r, p)
            text = _text(x, y + 4, f"kd-wh-{key[0]}", read[key])
            if radial:  # along the spoke, turned so that it never reads upside down
                turn = 360 * p / wh.size
                turn = turn - 90 if turn <= 180 else turn - 270
                text = text.replace("<text ", f'<text transform="rotate({_num(turn)} {_num(x)} {_num(y)})" ', 1)
            parts.append(text)
        parts.append("</g>")
    for k, (p, note, ty) in enumerate(((wh.size - 0.5, wh.notes()[0], 20),
                                       (wh.size / 2 - 0.5, wh.notes()[1], cy + arc + 26))):
        (x0, y0), (x1, y1) = at(r_signed - 16, p), at(ring + 8, p)
        kind = ("kd-wh-wrap-unsigned", "kd-wh-wrap-signed")[k]
        parts.append(f'<g class="kd-wh-wrap {kind}"><path class="kd-wh-cut" '
                     f'd="M{_num(x0)} {_num(y0)}L{_num(x1)} {_num(y1)}"/>{_text(cx, ty, "kd-wh-note", note)}</g>')
    for k, key in enumerate(("bits", "unsigned", "signed")):
        parts.append(_text(cx, cy - 10 + 16 * k, f"kd-wh-{key[0]} kd-wh-key", key))
    if wh.step:
        s = wh.step
        parts.append(f'<g class="kd-wh-step" data-from="{s["a"]}" data-add="{s["b"]}" '
                     f'data-to="{wh.places[s["to"]]["bits"]}" data-carry="{s["carry"]}" '
                     f'data-overflow="{s["overflow"]}">')
        moves = s["add"]
        if moves:
            end = s["from"] + moves
            (x0, y0), (x1, y1) = at(arc, s["from"]), at(arc, end)
            sweep, large = int(moves > 0), int(abs(moves) * 2 > wh.size)
            parts.append(f'<path class="kd-wh-arc" d="M{_num(x0)} {_num(y0)}A{_num(arc)} {_num(arc)} 0 '
                         f'{large} {sweep} {_num(x1)} {_num(y1)}"/>')
            turn, way = end * step, 1 if moves > 0 else -1
            tx, ty = way * math.cos(turn), way * math.sin(turn)  # the direction of travel at the end
            nx, ny = math.sin(turn), -math.cos(turn)
            bx, by = x1 - 9 * tx, y1 - 9 * ty
            parts.append(f'<polygon class="kd-wh-head" points="{_num(x1)},{_num(y1)} '
                         f'{_num(bx + 4 * nx)},{_num(by + 4 * ny)} {_num(bx - 4 * nx)},{_num(by - 4 * ny)}"/>')
        for k, line in enumerate(lines):
            parts.append(_text(cx, cy + arc + 50 + 20 * k, "kd-read", line))
        parts.append("</g>")
    parts.append("</svg>")
    return "".join(parts) + "\n"


def wheel_html(wh: Wheel, ident: str, label: str) -> str:
    top = wh.size // 2 - 1
    rows = []
    for p, read in enumerate(wh.places):
        notes = ["marked"] if p in wh.on else []
        if wh.step and p == wh.step["from"]:
            notes.append("step starts here")
        if wh.step and p == wh.step["to"]:
            notes.append("step ends here")
        if p == top:
            notes.append(f"signed wrap: next is {-top - 1}")
        if p == wh.size - 1:
            notes.append("unsigned wrap: next is 0")
        cls = ' class="kd-wh-on"' if p in wh.on else ""
        rows.append(f'<tr{cls} data-bits="{read["bits"]}"><th scope="row">{read["bits"]}</th>'
                    f'<td>{read["unsigned"]}</td><td>{read["signed"]}</td><td>{"; ".join(notes)}</td></tr>')
    out = (f'<table class="kd-table kd-wh-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
           '<thead><tr><th scope="col">Bits</th><th scope="col">Unsigned</th><th scope="col">Signed</th>'
           f'<th scope="col">Note</th></tr></thead><tbody>{"".join(rows)}</tbody></table>')
    out += "".join(f'<p class="kd-read">{_esc(line)}</p>' for line in wh.readout())
    return out + "\n"


# --- VCD --------------------------------------------------------------------------------------------

class Signal:
    def __init__(self, name: str, width: int):
        self.name, self.width = name, width
        self.changes: list[tuple[int, str]] = []

    def value_at(self, time: int) -> str:
        """The value after every change at or before ``time``; all x before the first change."""
        value = "x" * self.width
        for when, new in self.changes:
            if when > time:
                break
            value = new
        return value


class Vcd:
    def __init__(self) -> None:
        self.timescale = "1ns"
        self.end = 0
        self.signals: dict[str, Signal] = {}

    def find(self, name: str) -> Signal:
        """A signal by full dotted name, or by a name that ends one full name uniquely."""
        if name in self.signals:
            return self.signals[name]
        hits = [s for full, s in self.signals.items() if full.endswith("." + name)]
        if len(hits) != 1:
            raise ValueError(f"signal {name!r} {'is ambiguous' if hits else 'is not in the VCD'}")
        return hits[0]


def _extend(bits: str, width: int) -> str:
    """VCD left-extension: 0 and 1 pad with 0, x pads with x, z pads with z."""
    bits = bits.lower()
    if len(bits) >= width:
        return bits[-width:]
    pad = bits[0] if bits[0] in "xz" else "0"
    return pad * (width - len(bits)) + bits


def parse_vcd(text: str) -> Vcd:
    """Read the parts of a VCD file the drawings need: scopes, variables, value changes, end time."""
    vcd = Vcd()
    by_code: dict[str, list[Signal]] = {}
    scope: list[str] = []
    tokens = text.split()
    i, now = 0, 0
    while i < len(tokens):
        tok = tokens[i]
        if tok in ("$date", "$version", "$comment", "$timescale"):
            j = tokens.index("$end", i)
            if tok == "$timescale":
                vcd.timescale = "".join(tokens[i + 1:j])
            i = j + 1
            continue
        if tok == "$scope":
            scope.append(tokens[i + 2])
            i = tokens.index("$end", i) + 1
            continue
        if tok == "$upscope":
            scope.pop()
            i = tokens.index("$end", i) + 1
            continue
        if tok == "$var":
            j = tokens.index("$end", i)
            _kind, size, code, ref = tokens[i + 1:i + 5]
            full = ".".join([*scope, ref])
            sig = vcd.signals.setdefault(full, Signal(full, int(size)))
            by_code.setdefault(code, []).append(sig)
            i = j + 1
            continue
        if tok in ("$enddefinitions", "$dumpvars", "$dumpall", "$dumpon", "$dumpoff", "$end"):
            i += 1
            continue
        if tok.startswith("#"):
            now = int(tok[1:])
            vcd.end = max(vcd.end, now)
        elif tok[0] in "bBrR":
            code = tokens[i + 1]
            i += 1
            if tok[0] in "bB":
                for sig in by_code.get(code, []):
                    sig.changes.append((now, _extend(tok[1:], sig.width)))
        elif tok[0] in "01xXzZ":
            for sig in by_code.get(tok[1:], []):
                sig.changes.append((now, _extend(tok[0], sig.width)))
        else:
            raise ValueError(f"unreadable VCD token {tok!r}")
        i += 1
    return vcd


def format_value(bits: str, radix: str) -> str:
    """A value for a label: one bit as itself; a bus in hex, dec or bin, with x and z kept visible."""
    if len(bits) == 1:
        return bits
    if set(bits) <= {"x"} or set(bits) <= {"z"}:
        return bits[0]
    if radix == "bin":
        return bits
    if radix == "dec":
        return "x" if set(bits) - {"0", "1"} else str(int(bits, 2))
    padded = bits.rjust((len(bits) + 3) // 4 * 4, "0")
    out = ""
    for k in range(0, len(padded), 4):
        nibble = padded[k:k + 4]
        if set(nibble) <= {"0", "1"}:
            out += format(int(nibble, 2), "X")
        else:
            out += "z" if set(nibble) == {"z"} else "x"
    return out


def _time_text(t: int, timescale: str) -> str:
    match = re.fullmatch(r"(\d+)\s*([munpf]?s)", timescale)
    if not match:
        return str(t)
    return f"{t * int(match.group(1))} {match.group(2)}"


def wave_steps(vcd: Vcd, signals: Sequence[Signal], clock: Signal | None,
               start: int | None, stop: int | None) -> list[int]:
    """Step boundaries: the start, then every rising clock edge (or, without a clock, every change of
    a drawn signal) after it, then the end. When the last boundary is not before the end, one more
    step as long as the one before it is added, so a change at the very end is still drawn."""
    first = 0 if start is None else start
    last = vcd.end if stop is None else stop
    if clock is not None:
        events = {t for t, v in clock.changes if v == "1" and clock.value_at(t - 1) != "1"}
    else:
        events = {t for s in signals for t, _ in s.changes}
    marks = sorted({first, *(t for t in events if first < t <= last)})
    if last <= marks[-1]:
        last = marks[-1] + (marks[-1] - marks[-2] if len(marks) > 1 else 1)
    return [*marks, last]


def _segments(sig: Signal, t0: int, t1: int) -> list[tuple[int, int, str]]:
    cuts = [t0, *sorted({t for t, _ in sig.changes if t0 < t < t1}), t1]
    segs: list[tuple[int, int, str]] = []
    for a, b in zip(cuts, cuts[1:]):
        value = sig.value_at(a)
        if segs and segs[-1][2] == value:
            segs[-1] = (segs[-1][0], b, value)
        else:
            segs.append((a, b, value))
    return segs


def _parse_signal_args(items: Sequence[str]) -> list[tuple[str, str]]:
    pairs = []
    for item in items:
        name, _, label = item.partition("=")
        label = label or name.rsplit(".", 1)[-1]
        if not LABEL.match(label):
            raise ValueError(f"a signal label has no spaces, '=', ';' or quotes: {label!r}")
        pairs.append((name, label))
    return pairs


def _wave_model(vcd: Vcd, signal_args: Sequence[str], clock: str | None, start: int | None,
                stop: int | None, radix: str, answers: Sequence[str] = ()):
    pairs = _parse_signal_args(signal_args)
    unknown = [a for a in answers if a not in {label for _, label in pairs}]
    if unknown:
        raise ValueError(f"--answer names a drawn signal; not drawn: {', '.join(unknown)}")
    sigs = [vcd.find(name) for name, _ in pairs]
    labels = [label for _, label in pairs]
    clk = vcd.find(clock) if clock else None
    marks = wave_steps(vcd, sigs, clk, start, stop)
    values = [[format_value(s.value_at(t), radix) for s in sigs] for t in marks[:-1]]
    return sigs, labels, clk, marks, values


MAX_OVERLAY, OVERLAY_LABEL, NOTE_CHARS, CHAR_PX = 4, 24, 120, 8  # CHAR_PX: one 13px mono character


def overlay_words(windows: Sequence[tuple[int, int, str]], marked: Sequence[tuple[int, str]], note: str | None,
                  timescale: str) -> str:
    """The overlay in words, for the text alternative: the caption, then each window and mark."""
    if not windows and not marked:
        return ""
    if not note:
        raise ValueError("windows and marks need a note, the caption line that says they are not simulated")
    parts = [note.rstrip(".") + "."]
    if windows:
        parts.append("Shaded windows: " + "; ".join(
            f"{n} from {_time_text(a, timescale)} to {_time_text(b, timescale)}" for a, b, n in windows) + ".")
    if marked:
        parts.append("Marked times: " + "; ".join(f"{n} at {_time_text(t, timescale)}" for t, n in marked) + ".")
    return " ".join(parts)


def _check_overlay(marks: Sequence[int], windows: Sequence[tuple[int, int, str]],
                   marked: Sequence[tuple[int, str]]) -> None:
    lo, hi = marks[0], marks[-1]
    for given, inside in [*((f"--window {a}:{b}:{n}", lo <= a < b <= hi) for a, b, n in windows),
                          *((f"--mark {t}:{n}", lo <= t <= hi) for t, n in marked)]:
        if not inside:
            raise ValueError(f"{given} is outside the drawn time, {lo} to {hi} (VCD units)")


def wave_svg(vcd: Vcd, signal_args: Sequence[str], ident: str, label: str, clock: str | None = None,
             start: int | None = None, stop: int | None = None, radix: str = "hex",
             answers: Sequence[str] = (), answer_for: str | None = None,
             windows: Sequence[tuple[int, int, str]] = (), marked: Sequence[tuple[int, str]] = (),
             note: str | None = None) -> str:
    sigs, labels, clk, marks, values = _wave_model(vcd, signal_args, clock, start, stop, radix, answers)
    _check_overlay(marks, windows, marked)
    words = overlay_words(windows, marked, note, vcd.timescale)
    left, slot, row, pad = 96, 64, 44, 8
    steps = len(marks) - 1
    width = left + steps * slot + 28
    overlay = [*windows, *marked]
    top = pad + (18 * len(overlay) + 6 if overlay else 0)  # one row above the signals per window or mark
    lines = textwrap.wrap(note, (width - 8) // CHAR_PX) if overlay and note else []
    height = top + row * len(sigs) + 36 + 18 * len(lines)
    if words:
        label = f"{label} {words}"

    def x_at(t: float) -> float:
        for k in range(steps):
            if marks[k] <= t <= marks[k + 1]:
                return left + k * slot + (t - marks[k]) * slot / (marks[k + 1] - marks[k])
        return left + steps * slot

    parts = [_svg_open("wave", ident, label, width, height)]
    bottom = top + row * len(sigs)
    for k in range(steps):
        x0, x1 = left + k * slot, left + (k + 1) * slot
        readout = ";".join(f"{n}={v}" for n, v in zip(labels, values[k]))
        parts.append(f'<g class="kd-cycle" id="{ident}-c{k}" data-cycle="{k}" data-t0="{marks[k]}" '
                     f'data-t1="{marks[k + 1]}" data-x0="{x0}" data-x1="{x1}" '
                     f'data-time="{_esc(_time_text(marks[k], vcd.timescale))}" data-values="{_esc(readout)}">'
                     f'<rect class="kd-slot" x="{x0}" y="{top}" width="{slot}" height="{bottom - top}"/></g>')
    for a, b, _ in windows:  # over the step slots, behind the signals
        parts.append(f'<rect class="kd-win" x="{_num(x_at(a))}" y="{top}" width="{_num(x_at(b) - x_at(a))}" '
                     f'height="{bottom - top}"/>')
    for n, (sig, name) in enumerate(zip(sigs, labels)):
        y0 = top + row * n
        hi, lo, mid = y0 + 8, y0 + row - 8, y0 + row / 2
        cls = "kd-sig kd-clk" if sig is clk else ("kd-sig kd-sig-bit" if sig.width == 1 else "kd-sig kd-sig-bus")
        mark = answer_attr(answer_for) if name in answers else ""
        parts.append(f'<g class="{cls}" data-signal="{_esc(name)}"{mark}>')
        parts.append(_text(left - 12, mid + 5, "kd-name", name, anchor="end"))
        segs = _segments(sig, marks[0], marks[-1])
        if sig.width == 1:
            level = {"1": (hi, hi), "0": (lo, lo), "z": (mid, mid), "x": (hi, lo)}
            prev = None
            for a, b, v in segs:
                xa, xb = x_at(a), x_at(b)
                if v == "x":
                    parts.append(f'<rect class="kd-x" x="{_num(xa)}" y="{_num(hi)}" width="{_num(xb - xa)}" '
                                 f'height="{_num(lo - hi)}"/>')
                else:
                    cls_line = "kd-line kd-z" if v == "z" else "kd-line"
                    parts.append(f'<path class="{cls_line}" d="M{_num(xa)} {_num(level[v][0])}H{_num(xb)}"/>')
                if prev is not None:
                    ys = [*level[prev], *level[v]]
                    parts.append(f'<path class="kd-line kd-edge" d="M{_num(xa)} {_num(min(ys))}V{_num(max(ys))}"/>')
                prev = v
        else:
            for a, b, v in segs:
                xa, xb = x_at(a), x_at(b)
                s = min(4, (xb - xa) / 2)
                kind = " kd-x" if set(v) == {"x"} else (" kd-z" if set(v) == {"z"} else "")
                pts = [(xa, mid), (xa + s, hi), (xb - s, hi), (xb, mid), (xb - s, lo), (xa + s, lo)]
                parts.append(f'<polygon class="kd-bus{kind}" points="'
                             + " ".join(f"{_num(px)},{_num(py)}" for px, py in pts) + '"/>')
                text = format_value(v, radix)
                if xb - xa >= 9 * len(text) + 10:
                    parts.append(_text((xa + xb) / 2, mid + 5, "kd-val", text))
        parts.append("</g>")
    ticks = "".join(f"M{_num(x_at(t))} {bottom}v6" for t in marks)
    parts.append(f'<path class="kd-tick" d="{ticks}"/>')
    for t in marks:
        parts.append(_text(x_at(t), bottom + 24, "kd-time", _time_text(t, vcd.timescale)))
    arrows: list[float] = []  # marks drawn so far: their lines cross every row below their own
    for k, item in enumerate(overlay):
        ym, base, name = pad + 18 * k + 9, pad + 18 * k + 13, item[-1]
        if len(item) == 3:  # a window: a bracket over its span
            xa, xb = x_at(item[0]), x_at(item[1])
            parts.append(f'<path class="kd-dim" d="M{_num(xa)} {ym - 4}V{ym + 4}M{_num(xa)} {ym}H{_num(xb)}'
                         f'M{_num(xb)} {ym - 4}V{ym + 4}"/>')
        else:  # a mark: an arrow down to the time axis
            xa = xb = x_at(item[0])
            parts.append(f'<path class="kd-mark" d="M{_num(xa)} {ym}V{bottom}M{_num(xa - 4)} {bottom - 6}'
                         f'L{_num(xa)} {bottom}L{_num(xa + 4)} {bottom - 6}"/>')
        end = xb + 6 + CHAR_PX * len(name)
        if end <= width - 4 and not any(xb + 2 <= x <= end + 2 for x in arrows):
            parts.append(_text(xb + 6, base, "kd-ann", name, anchor="start"))
        else:
            parts.append(_text(xa - 6, base, "kd-ann", name, anchor="end"))
        if len(item) == 2:
            arrows.append(xa)
    for i, line in enumerate(lines):
        parts.append(_text(4, bottom + 24 + 18 * (i + 1), "kd-note", line, anchor="start"))
    # Drawn at x = 0: the wave kit moves it to a point's data-x0 (hidden until then).
    parts.append(f'<path class="kd-cursor" id="{ident}-cursor" d="M0 {top}V{bottom}"/>')
    parts.append("</svg>")
    return "".join(parts) + "\n"


def wave_html(vcd: Vcd, signal_args: Sequence[str], ident: str, label: str, clock: str | None = None,
              start: int | None = None, stop: int | None = None, radix: str = "hex",
              answers: Sequence[str] = (), answer_for: str | None = None,
              windows: Sequence[tuple[int, int, str]] = (), marked: Sequence[tuple[int, str]] = (),
              note: str | None = None) -> str:
    _sigs, labels, _clk, marks, values = _wave_model(vcd, signal_args, clock, start, stop, radix, answers)
    _check_overlay(marks, windows, marked)
    words = overlay_words(windows, marked, note, vcd.timescale)
    if words:
        label = f"{label} {words}"
    marks_at = [answer_attr(answer_for) if n in answers else "" for n in labels]
    head = '<th scope="col">Step</th><th scope="col">Time</th>' + "".join(
        f'<th scope="col"{m}>{_esc(n)}</th>' for n, m in zip(labels, marks_at))
    body = "".join(f'<tr data-cycle="{k}"><th scope="row">{k}</th><td>{_esc(_time_text(marks[k], vcd.timescale))}'
                   "</td>" + "".join(f"<td{m}>{_esc(v)}</td>" for v, m in zip(row, marks_at)) + "</tr>"
                   for k, row in enumerate(values))
    return (f'<table class="kd-table kd-wave-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>\n")


# --- state machines ---------------------------------------------------------------------------------

MAX_STATES = 8
PATTERN = re.compile(r"[01-]+\Z")


class Fsm:
    """A checked state machine: every state has exactly one way out for every input value."""

    def __init__(self, kind: str, inputs: list[str], outputs: list[str], reset: str, sequence: list[str],
                 states: list[tuple[str, str]], transitions: list[tuple[str, str, list[str], str]]):
        self.kind, self.inputs, self.outputs, self.reset = kind, inputs, outputs, reset
        self.sequence, self.states, self.transitions = sequence, states, transitions
        self.moore_out = dict(states)

    def take(self, state: str, bits: str) -> int:
        """The index of the one transition out of ``state`` whose pattern matches ``bits``."""
        hits = [j for j, (src, _, pats, _) in enumerate(self.transitions)
                if src == state and any(all(p in ("-", b) for p, b in zip(pat, bits)) for pat in pats)]
        if len(hits) != 1:
            raise ValueError(f"state {state} on input {bits} has {len(hits)} transitions; it needs exactly one")
        return hits[0]


def _bitstr(value: object, width: int, what: str) -> str:
    text = str(value)
    if len(text) != width or set(text) - {"0", "1"}:
        raise ValueError(f"{what} needs {width} bits of 0 and 1, got {text!r}")
    return text


def load_fsm(spec: Mapping) -> Fsm:
    """Check a machine given as data (see knowledge-src/README.md) and return it.

    The check is exhaustive: every state, for every input value, has exactly one transition.
    """
    kind = spec.get("kind")
    if kind not in ("moore", "mealy"):
        raise ValueError("kind is 'moore' or 'mealy'")
    inputs, outputs = list(spec.get("inputs", [])), list(spec.get("outputs", []))
    if not 1 <= len(inputs) <= MAX_INPUTS or not outputs:
        raise ValueError(f"give 1 to {MAX_INPUTS} inputs and at least one output")
    names = [s.get("name", "") for s in spec.get("states", [])]
    for name in [*inputs, *outputs, *names]:
        if not NAME.match(name):
            raise ValueError(f"not a plain name: {name!r}")
    if not 1 <= len(names) <= MAX_STATES or len(set(names)) != len(names):
        raise ValueError(f"give 1 to {MAX_STATES} distinct states")
    if len(set(inputs + outputs)) != len(inputs) + len(outputs):
        raise ValueError("input and output names must differ")
    moore = kind == "moore"
    states = []
    for s in spec["states"]:
        if moore != ("out" in s):
            raise ValueError(f"state {s['name']}: a Moore state has out, a Mealy state has none")
        states.append((s["name"], _bitstr(s["out"], len(outputs), f"state {s['name']} out") if moore else ""))
    transitions, seen = [], set()
    for t in spec.get("transitions", []):
        src, dst = t.get("from"), t.get("to")
        if src not in names or dst not in names:
            raise ValueError(f"transition {src}->{dst} names an unknown state")
        if (src, dst) in seen:
            raise ValueError(f"one transition per pair: put every pattern of {src}->{dst} in its 'on' list")
        seen.add((src, dst))
        pats = [t["on"]] if isinstance(t.get("on"), str) else list(t.get("on", []))
        if not pats or any(len(p) != len(inputs) or not PATTERN.match(p) for p in pats):
            raise ValueError(f"transition {src}->{dst}: each 'on' pattern has {len(inputs)} of 0, 1 or -")
        if moore != ("out" not in t):
            raise ValueError(f"transition {src}->{dst}: a Mealy transition has out, a Moore one has none")
        out = "" if moore else _bitstr(t["out"], len(outputs), f"transition {src}->{dst} out")
        transitions.append((src, dst, pats, out))
    reset = spec.get("reset")
    if reset not in names:
        raise ValueError("reset names one of the states")
    sequence = [_bitstr(v, len(inputs), "each sequence entry") for v in spec.get("sequence", [])]
    if not sequence:
        raise ValueError("give an input sequence, one entry per clock")
    fsm = Fsm(kind, inputs, outputs, reset, sequence, states, transitions)
    for name in names:
        for index in range(2 ** len(inputs)):
            fsm.take(name, format(index, f"0{len(inputs)}b"))
    return fsm


def _assign(names: Sequence[str], bits: str) -> str:
    return ", ".join(f"{n}={b}" for n, b in zip(names, bits))


def fsm_steps(fsm: Fsm) -> list[dict[str, object]]:
    """One record per clock of the sequence: the state during the clock, its input and output, the
    transition taken at the clock edge and the state after it. A Moore output comes from the state, a
    Mealy output from the transition (the state and the input together)."""
    state, steps = fsm.reset, []
    for clock, bits in enumerate(fsm.sequence, start=1):
        j = fsm.take(state, bits)
        src, dst, _, mealy = fsm.transitions[j]
        out = fsm.moore_out[state] if fsm.kind == "moore" else mealy
        steps.append({"clock": clock, "state": state, "in": bits, "t": j, "out": out, "next": dst})
        state = dst
    return steps


def _unit(dx: float, dy: float) -> tuple[float, float]:
    length = (dx * dx + dy * dy) ** 0.5 or 1.0
    return dx / length, dy / length


def _head(tip: tuple[float, float], ux: float, uy: float) -> str:
    """An arrowhead with its tip at ``tip`` pointing along (ux, uy)."""
    bx, by = tip[0] - ux * 10, tip[1] - uy * 10
    pts = [tip, (bx - uy * 5, by + ux * 5), (bx + uy * 5, by - ux * 5)]
    return '<polygon class="kd-head" points="' + " ".join(f"{_num(x)},{_num(y)}" for x, y in pts) + '"/>'


def fsm_svg(fsm: Fsm, ident: str, label: str) -> str:
    r, margin = 28, 92
    n = len(fsm.states)
    radius = 0 if n == 1 else max(90.0, (r + 40) / math.sin(math.pi / n))
    size = math.ceil(2 * (radius + margin))
    cx = cy = size / 2
    angle = {name: math.pi + 2 * math.pi * i / n for i, (name, _) in enumerate(fsm.states)}
    pos = {name: (cx + radius * math.cos(a), cy + radius * math.sin(a)) for name, a in angle.items()}
    pairs = {(src, dst) for src, dst, _, _ in fsm.transitions}
    parts = [_svg_open("fsm", ident, label, size, size)]
    for j, (src, dst, pats, out) in enumerate(fsm.transitions):
        text = ",".join(pats) + (f"/{out}" if fsm.kind == "mealy" else "")
        (px, py), (qx, qy) = pos[src], pos[dst]
        if src == dst:
            ux, uy = _unit(px - cx, py - cy) if n > 1 else (0.0, -1.0)
            a = math.atan2(uy, ux)
            s = (px + r * math.cos(a - 0.5), py + r * math.sin(a - 0.5))
            e = (px + r * math.cos(a + 0.5), py + r * math.sin(a + 0.5))
            c1 = (px + 2.9 * r * math.cos(a - 0.6), py + 2.9 * r * math.sin(a - 0.6))
            c2 = (px + 2.9 * r * math.cos(a + 0.6), py + 2.9 * r * math.sin(a + 0.6))
            d = (f"M{_num(s[0])} {_num(s[1])}C{_num(c1[0])} {_num(c1[1])} {_num(c2[0])} {_num(c2[1])} "
                 f"{_num(e[0])} {_num(e[1])}")
            hx, hy = _unit(e[0] - c2[0], e[1] - c2[1])
            lx, ly = px + ux * (2.4 * r + 12), py + uy * (2.4 * r + 12) + 5
        else:
            dx, dy = _unit(qx - px, qy - py)
            nx, ny = dy, -dx  # to the left of travel
            bend = 26 if (dst, src) in pairs else 0
            mx, my = (px + qx) / 2 + nx * bend * 2, (py + qy) / 2 + ny * bend * 2
            sx, sy = _unit(mx - px, my - py)
            ex, ey = _unit(mx - qx, my - qy)
            s, e = (px + sx * r, py + sy * r), (qx + ex * r, qy + ey * r)
            # The condition sits on its own arrow (the text's halo masks the line): at the middle of a
            # curve, a third of the way along a straight arrow, so arrows crossing at the centre
            # keep their labels apart.
            if bend:
                d = f"M{_num(s[0])} {_num(s[1])}Q{_num(mx)} {_num(my)} {_num(e[0])} {_num(e[1])}"
                lx, ly = (s[0] + e[0]) / 4 + mx / 2, (s[1] + e[1]) / 4 + my / 2 + 5
            else:
                d = f"M{_num(s[0])} {_num(s[1])}L{_num(e[0])} {_num(e[1])}"
                lx, ly = s[0] + (e[0] - s[0]) * 0.3, s[1] + (e[1] - s[1]) * 0.3 + 5
            hx, hy = -ex, -ey
        parts.append(f'<g class="kd-arc" id="{ident}-t{j}" data-t="{j}" data-from="{src}" data-to="{dst}">'
                     f'<path class="kd-edge" d="{d}"/>{_head(e, hx, hy)}{_text(lx, ly, "kd-cond", text)}</g>')
    rx, ry = pos[fsm.reset]
    ra = angle[fsm.reset] - 1.2 if n > 1 else math.pi
    tip = (rx + r * math.cos(ra), ry + r * math.sin(ra))
    tail = (rx + (r + 30) * math.cos(ra), ry + (r + 30) * math.sin(ra))
    parts.append(f'<g class="kd-init"><path class="kd-edge" d="M{_num(tail[0])} {_num(tail[1])}'
                 f'L{_num(tip[0])} {_num(tip[1])}"/>{_head(tip, -math.cos(ra), -math.sin(ra))}</g>')
    for name, out in fsm.states:
        x, y = pos[name]
        body = (_text(x, y - 2, "kd-sname", name) + _text(x, y + 16, "kd-sout", out) if out
                else _text(x, y + 5, "kd-sname", name))
        parts.append(f'<g class="kd-state" id="{ident}-s-{name}" data-state="{name}">'
                     f'<circle class="kd-node" cx="{_num(x)}" cy="{_num(y)}" r="{r}"/>{body}</g>')
    parts.append("</svg>")
    return "".join(parts) + "\n"


def fsm_html(fsm: Fsm, ident: str, label: str) -> str:
    head = '<th scope="col">Clock</th><th scope="col">State</th>' + "".join(
        f'<th scope="col">{n}</th>' for n in [*fsm.inputs, *fsm.outputs]) + '<th scope="col">Next state</th>'
    body = ""
    for k, s in enumerate(fsm_steps(fsm)):
        cells = "".join(f"<td>{b}</td>" for b in str(s["in"]) + str(s["out"]))
        body += (f'<tr data-step="{k}" data-clock="{s["clock"]}" data-state="{s["state"]}" data-t="{s["t"]}" '
                 f'data-in="{_assign(fsm.inputs, str(s["in"]))}" data-out="{_assign(fsm.outputs, str(s["out"]))}" '
                 f'data-next="{s["next"]}"><th scope="row">{s["clock"]}</th><td>{s["state"]}</td>{cells}'
                 f'<td>{s["next"]}</td></tr>')
    return (f'<table class="kd-table kd-fsm-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>\n")


# --- wafer maps -------------------------------------------------------------------------------------

WAFER_PX, PANEL, MAX_BINS, MAX_WAFER_STATES = 100, 240, 6, 4  # wafer radius and panel width, in drawing units
HATCHES = ("", "/", "\\", "x", "-", "|")  # by bin: the first bin (the passing one) is left plain
_WAFER_KEYS = {"radius", "die", "offset", "defects", "seed", "count", "bin", "assign", "probed", "mark", "state"}
_CUT_KEYS = {"die", "offset", "probed", "mark", "at"}
BIN_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_-]*\Z")


def _exact(value: object, what: str) -> Fraction:
    """A number from the spec as an exact fraction (a TOML float by its decimal text)."""
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{what} is a number, got {value!r}")
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError):
        raise ValueError(f"{what} is a number, got {value!r}") from None


def _dec(value: Fraction) -> str:
    """Exact text for a fraction: a decimal when it ends within 12 places, otherwise p/q."""
    for k in range(13):
        scaled = value * 10 ** k
        if scaled.denominator == 1:
            digits = str(abs(scaled.numerator)).rjust(k + 1, "0")
            body = f"{digits[:-k]}.{digits[-k:]}" if k else digits
            return ("-" if value < 0 else "") + body
    return f"{value.numerator}/{value.denominator}"


def _pct(count: int, total: int) -> str:
    """count / total as a percentage to one decimal place, halves rounded up, exactly."""
    tenths = math.floor(Fraction(1000 * count, total) + Fraction(1, 2))
    return f"{tenths // 10}%" if tenths % 10 == 0 else f"{tenths // 10}.{tenths % 10}%"


def whole_dies(r: Fraction, w: Fraction, h: Fraction, ox: Fraction, oy: Fraction) -> list[tuple[int, int]]:
    """Every whole die (all four corners inside the circle of radius r or on it, exactly) as grid
    indices (i, j): die (i, j) has its lower-left corner at (ox + i w, oy + j h). Listed in probe
    order: rows from the top, the first left to right, then turning at each end."""
    r2 = r * r
    i_lo, i_hi = math.floor((-r - ox) / w), math.ceil((r - ox) / w)
    j_lo, j_hi = math.floor((-r - oy) / h), math.ceil((r - oy) / h)
    rows = []
    for j in range(j_hi, j_lo - 1, -1):
        y0 = oy + j * h
        row = [(i, j) for i in range(i_lo, i_hi + 1)
               if all(x * x + y * y <= r2 for x in (ox + i * w, ox + (i + 1) * w) for y in (y0, y0 + h))]
        if row:
            rows.append(row)
    return [die for k, row in enumerate(rows) for die in (row if k % 2 == 0 else row[::-1])]


def _pair(value: object, what: str, positive: bool) -> tuple[Fraction, Fraction]:
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{what} is a pair of numbers, [x, y]")
    a, b = _exact(value[0], what), _exact(value[1], what)
    if positive and (a <= 0 or b <= 0):
        raise ValueError(f"{what}: width and height must be above 0")
    return a, b


def _die_key(text: object, what: str) -> tuple[int, int]:
    match = re.fullmatch(r"(-?\d+),(-?\d+)", str(text))
    if not match:
        raise ValueError(f"{what}: a die is named \"i,j\" (its grid column and row), got {text!r}")
    return int(match.group(1)), int(match.group(2))


class Cut:
    """One way of cutting the wafer into dies, and how far the prober has got: one panel."""

    def __init__(self, wafer: "Wafer", entry: Mapping, top: Mapping, index: int):
        given = {**{k: top[k] for k in ("die", "offset", "probed", "mark") if k in top}, **entry}
        self.w, self.h = _pair(given.get("die"), "die", True)
        self.ox, self.oy = _pair(given.get("offset", [0, 0]), "offset", False)
        self.at = entry.get("at", index)
        if isinstance(self.at, bool) or not isinstance(self.at, int) or self.at < 0:
            raise ValueError(f"state {index}: at is a stepper step, a whole number from 0")
        self.dies = whole_dies(wafer.radius, self.w, self.h, self.ox, self.oy)
        if not self.dies:
            raise ValueError(f"no whole die of {_dec(self.w)} x {_dec(self.h)} fits a wafer of radius "
                             f"{_dec(wafer.radius)}")
        whole = set(self.dies)
        hit = {(math.floor((x - self.ox) / self.w), math.floor((y - self.oy) / self.h)) for x, y in wafer.defects}
        self.defective = hit & whole
        names = [name for name, _, _ in wafer.bins]
        self.bin: dict[tuple[int, int], str] = {}
        for die in self.dies:
            name = wafer.assign.get(die, "fail" if die in self.defective else "pass")
            if name not in names:
                raise ValueError(f"die {die[0]},{die[1]} has no bin: {name!r} is not listed; assign it one "
                                 f"or list a bin named {name}")
            self.bin[die] = name
        for key in wafer.assign:
            if key not in whole:
                raise ValueError(f"assign {key[0]},{key[1]}: not a whole die")
        self.probed = given.get("probed", len(self.dies))
        if isinstance(self.probed, bool) or not isinstance(self.probed, int) or not 0 <= self.probed <= len(self.dies):
            raise ValueError(f"probed is a whole number of dies, 0 to {len(self.dies)}")
        self.marked = [_die_key(m, "mark") for m in given.get("mark", [])]
        for die in self.marked:
            if die not in whole:
                raise ValueError(f"mark {die[0]},{die[1]}: not a whole die")
        seen = [self.bin[d] for d in self.dies[:self.probed]]
        self.counts = {name: seen.count(name) for name in names}
        self.hard: dict[str, int] = {}
        for name, _, hard in wafer.bins:
            if hard:
                self.hard[hard] = self.hard.get(hard, 0) + self.counts[name]

    def title(self) -> str:
        return f"{len(self.dies)} dies of {_dec(self.w)} x {_dec(self.h)}"


class Wafer:
    """A checked wafer map: radius, defects, bins, and one or more cuts (one per stepper state)."""

    def __init__(self, spec: Mapping):
        unknown = sorted(set(spec) - _WAFER_KEYS)
        if unknown:
            raise ValueError(f"unknown key {', '.join(unknown)}; a wafer spec takes {', '.join(sorted(_WAFER_KEYS))}")
        if "radius" not in spec:
            raise ValueError("give the wafer's radius")
        self.radius = _exact(spec["radius"], "radius")
        if self.radius <= 0:
            raise ValueError("radius must be above 0")
        self.seeded: tuple[int, int] | None = None
        if "seed" in spec or "count" in spec:
            if "defects" in spec:
                raise ValueError("give either defects or seed and count, not both")
            seed, count = spec.get("seed"), spec.get("count")
            if any(isinstance(v, bool) or not isinstance(v, int) for v in (seed, count)) or not 0 < count <= 500:
                raise ValueError("give seed and count together: whole numbers, count 1 to 500")
            self.seeded = (seed, count)
            self.defects = self._scatter(seed, count)
        else:
            self.defects = [_pair(p, "a defect", False) for p in spec.get("defects", [])]
        for x, y in self.defects:
            if x * x + y * y > self.radius ** 2:
                raise ValueError(f"defect ({_dec(x)}, {_dec(y)}) is outside the wafer")
        self.bins: list[tuple[str, str, str]] = []
        for b in spec.get("bin", [{"name": "pass"}, {"name": "fail"}]):
            name, label, hard = b.get("name", ""), str(b.get("label", b.get("name", ""))), str(b.get("hard", ""))
            if not BIN_NAME.match(str(name)) or not 1 <= len(label) <= OVERLAY_LABEL:
                raise ValueError(f"a bin has a name (a letter, then letters, digits, - or _) and a label of 1 to "
                                 f"{OVERLAY_LABEL} characters: {b!r}")
            self.bins.append((name, label, hard))
        names = [n for n, _, _ in self.bins]
        if not 1 <= len(names) <= MAX_BINS or len(set(names)) != len(names):
            raise ValueError(f"give 1 to {MAX_BINS} bins with different names")
        if len({bool(h) for _, _, h in self.bins}) > 1:
            raise ValueError("give every bin a hard bin, or none")
        self.assign = {_die_key(k, "assign"): v for k, v in spec.get("assign", {}).items()}
        for key, name in self.assign.items():
            if name not in names:
                raise ValueError(f"assign {key[0]},{key[1]}: {name!r} is not a bin")
        states = spec.get("state", [])
        if len(states) > MAX_WAFER_STATES:
            raise ValueError(f"at most {MAX_WAFER_STATES} states")
        for entry in states:
            bad = sorted(set(entry) - _CUT_KEYS)
            if bad:
                raise ValueError(f"unknown key {', '.join(bad)} in a state; it takes {', '.join(sorted(_CUT_KEYS))}")
            if self.assign and ("die" in entry or "offset" in entry):
                raise ValueError("assign names dies of the top-level cut, so a state cannot change die or offset")
        self.stepped = bool(states)
        self.cuts = [Cut(self, entry, spec, k) for k, entry in enumerate(states or [{}])]

    def _scatter(self, seed: int, count: int) -> list[tuple[Fraction, Fraction]]:
        """count points uniform over the wafer from Python's random.Random(seed): each coordinate
        (2 random() - 1) r to two decimal places, a point outside the circle drawn again."""
        rng, out = random.Random(seed), []
        while len(out) < count:
            x, y = (Fraction(f"{(2 * rng.random() - 1) * float(self.radius):.2f}") for _ in range(2))
            if x * x + y * y <= self.radius ** 2:
                out.append((x, y))
        return out

    def note(self) -> str:
        if not self.seeded:
            return ""
        return f"{self.seeded[1]} defects placed by Python's random.Random({self.seeded[0]})"

    def legend(self) -> list[tuple[str, str]]:
        keys = [(f"b{k}", label + (f" (hard bin {hard})" if hard else "")) for k, (_, label, hard) in enumerate(self.bins)]
        if self.defects:
            keys.append(("defect", "defect"))
        if any(c.probed < len(c.dies) for c in self.cuts):
            keys.append(("todo", "not probed yet"))
        if any(c.marked for c in self.cuts):
            keys.append(("mark", "marked"))
        return keys


def load_wafer(spec: Mapping) -> Wafer:
    """Check a wafer given as data (see knowledge-src/README.md, "Wafer maps") and return it."""
    return Wafer(spec)


def _hatch(x: float, y: float, w: float, h: float, kind: str, gap: float = 6.0) -> str:
    """Hatching lines clipped to a box, on a grid shared by every box, so neighbours line up."""
    segs = []

    def run(lo: float, hi: float, line: Callable[[float], tuple[float, float, float, float] | None]) -> None:
        for k in range(math.floor(lo / gap) + 1, math.ceil(hi / gap)):
            seg = line(k * gap)
            if seg:
                segs.append(f"M{_num(seg[0])} {_num(seg[1])}L{_num(seg[2])} {_num(seg[3])}")

    def rising(c: float):  # x + y = c
        xa, xb = max(x, c - y - h), min(x + w, c - y)
        return (xa, c - xa, xb, c - xb) if xb - xa > 0.5 else None

    def falling(c: float):  # x - y = c
        xa, xb = max(x, c + y), min(x + w, c + y + h)
        return (xa, xa - c, xb, xb - c) if xb - xa > 0.5 else None

    if kind in "/x":
        run(x + y, x + w + y + h, rising)
    if kind in "\\x":
        run(x - y - h, x + w - y, falling)
    if kind == "-":
        run(y, y + h, lambda c: (x, c, x + w, c))
    if kind == "|":
        run(x, x + w, lambda c: (c, y, c, y + h))
    return "".join(segs)


def _panel(wafer: Wafer, cut: Cut, k: int, ident: str, x0: float, y0: float) -> list[str]:
    s = WAFER_PX / float(wafer.radius)
    cx, cy = x0 + PANEL / 2, y0 + 16 + WAFER_PX
    pid = f"{ident}-s{k}" if wafer.stepped else ident
    names = [n for n, _, _ in wafer.bins]
    parts = [f'<circle class="kd-wf-edge" cx="{_num(cx)}" cy="{_num(cy)}" r="{WAFER_PX}"/>']
    hatch: dict[int, str] = {}
    probed = set(cut.dies[:cut.probed])
    for die in cut.dies:
        i, j = die
        x, y = cx + float(cut.ox + i * cut.w) * s, cy - float(cut.oy + (j + 1) * cut.h) * s
        w, h = float(cut.w) * s, float(cut.h) * s
        b = names.index(cut.bin[die])
        cls = f"kd-wf-die kd-wf-b{b}"
        if die not in probed:  # waiting for the prober: a smaller box, no bin shown
            cls, x, y, w, h = "kd-wf-die kd-wf-todo", x + w / 4, y + h / 4, w / 2, h / 2
        elif HATCHES[b]:
            hatch[b] = hatch.get(b, "") + _hatch(x, y, w, h, HATCHES[b])
        parts.append(f'<rect class="{cls}" id="{pid}-d{i}_{j}" data-die="{i},{j}" data-bin="{_esc(cut.bin[die])}" '
                     f'x="{_num(x)}" y="{_num(y)}" width="{_num(w)}" height="{_num(h)}"/>')
    for b in sorted(hatch):
        parts.append(f'<path class="kd-wf-hatch kd-wf-b{b}" d="{hatch[b]}"/>')
    for i, j in cut.marked:
        x, y = cx + float(cut.ox + i * cut.w) * s + 3, cy - float(cut.oy + (j + 1) * cut.h) * s + 3
        parts.append(f'<rect class="kd-wf-mark" data-die="{i},{j}" x="{_num(x)}" y="{_num(y)}" '
                     f'width="{_num(float(cut.w) * s - 6)}" height="{_num(float(cut.h) * s - 6)}"/>')
    for x, y in wafer.defects:
        parts.append(f'<circle class="kd-wf-defect" cx="{_num(cx + float(x) * s)}" cy="{_num(cy - float(y) * s)}" '
                     f'r="2" data-x="{_dec(x)}" data-y="{_dec(y)}"/>')
    for n, line in enumerate(_panel_lines(wafer, cut)):
        parts.append(_text(cx, cy + WAFER_PX + 24 + 18 * n, "kd-wf-cap", line))
    if not wafer.stepped:
        return parts
    good = cut.counts[names[0]]
    return [f'<g class="kd-wf-state" id="{pid}" data-state="{k}" data-kit-at="{cut.at}" data-dies="{len(cut.dies)}" '
            f'data-good="{good}" data-die="{_dec(cut.w)}x{_dec(cut.h)}">', *parts, "</g>"]


def _panel_lines(wafer: Wafer, cut: Cut) -> list[str]:
    lines = [cut.title()]
    if cut.probed < len(cut.dies):
        lines.append(f"probed {cut.probed} of {len(cut.dies)}")
    if cut.probed:
        lines += [f"{label}: {cut.counts[name]} of {cut.probed}, {_pct(cut.counts[name], cut.probed)}"
                  for name, label, _ in wafer.bins]
    return lines


def wafer_svg(wafer: Wafer, ident: str, label: str) -> str:
    cols = 1 if len(wafer.cuts) == 1 else 2
    rows = math.ceil(len(wafer.cuts) / cols)
    lines = max(len(_panel_lines(wafer, c)) for c in wafer.cuts)
    panel_h = 16 + 2 * WAFER_PX + 12 + 18 * lines
    legend, note = wafer.legend(), wafer.note()
    width = max(PANEL * cols, 52 + CHAR_PX * max(len(t) for _, t in legend), 16 + CHAR_PX * len(note))
    top = rows * panel_h + 8
    height = top + 22 * len(legend) + (22 if note else 0) + 4
    parts = [_svg_open("wafer", ident, f"{label} {note}." if note else label, width, height)]
    left = (width - PANEL * cols) / 2
    for k, cut in enumerate(wafer.cuts):
        parts += _panel(wafer, cut, k, ident, left + PANEL * (k % cols), panel_h * (k // cols))
    for n, (key, text) in enumerate(legend):
        x, y = 20, top + 22 * n
        if key.startswith("b"):
            b = int(key[1:])
            parts.append(f'<rect class="kd-wf-swatch kd-wf-{key}" x="{x}" y="{y}" width="14" height="14"/>')
            if HATCHES[b]:
                parts.append(f'<path class="kd-wf-hatch kd-wf-{key}" d="{_hatch(x, y, 14, 14, HATCHES[b])}"/>')
        elif key == "defect":
            parts.append(f'<circle class="kd-wf-swatch kd-wf-defect" cx="{x + 7}" cy="{y + 7}" r="2"/>')
        elif key == "todo":
            parts.append(f'<rect class="kd-wf-swatch kd-wf-todo" x="{x + 3.5}" y="{y + 3.5}" width="7" height="7"/>')
        else:
            parts.append(f'<rect class="kd-wf-swatch" x="{x}" y="{y}" width="14" height="14"/>'
                         f'<rect class="kd-wf-swatch kd-wf-mark" x="{x + 3}" y="{y + 3}" width="8" height="8"/>')
        parts.append(_text(x + 24, y + 12, "kd-wf-key", text, anchor="start"))
    if note:
        parts.append(_text(8, top + 22 * len(legend) + 12, "kd-note", note, anchor="start"))
    parts.append("</svg>")
    return "".join(parts) + "\n"


def wafer_html(wafer: Wafer, ident: str, label: str) -> str:
    note = wafer.note()
    hard = any(h for _, _, h in wafer.bins)
    head = ('<th scope="col">Cut</th><th scope="col">Bin</th>' + ('<th scope="col">Hard bin</th>' if hard else "")
            + '<th scope="col">Dies</th><th scope="col">Share</th>')
    body, hard_body = "", ""
    for k, cut in enumerate(wafer.cuts):
        name_cut = cut.title() + (f", probed {cut.probed}" if cut.probed < len(cut.dies) else "")
        for name, text, h in wafer.bins:
            c = cut.counts[name]
            share = _pct(c, cut.probed) if cut.probed else "none probed"
            body += (f'<tr data-state="{k}" data-bin="{_esc(name)}" data-count="{c}" data-total="{cut.probed}">'
                     f'<th scope="row">{_esc(name_cut)}</th><td>{_esc(text)}</td>'
                     + (f"<td>{_esc(h)}</td>" if hard else "") + f"<td>{c}</td><td>{share}</td></tr>")
        for h, c in cut.hard.items():
            share = _pct(c, cut.probed) if cut.probed else "none probed"
            hard_body += (f'<tr data-state="{k}" data-hard="{_esc(h)}" data-count="{c}" data-total="{cut.probed}">'
                          f'<th scope="row">{_esc(name_cut)}</th><td>{_esc(h)}</td><td>{c}</td><td>{share}</td></tr>')
    caption = f"{label} {note}." if note else label
    out = (f'<table class="kd-table kd-wf-table" id="{ident}-table"><caption>{_esc(caption)}</caption>'
           f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
    if hard:
        out += (f'<table class="kd-table kd-wf-hard" id="{ident}-hard"><caption>Hard bins</caption><thead><tr>'
                '<th scope="col">Cut</th><th scope="col">Hard bin</th><th scope="col">Dies</th>'
                f'<th scope="col">Share</th></tr></thead><tbody>{hard_body}</tbody></table>')
    return out + "\n"


# --- curves from a model ----------------------------------------------------------------------------

DRAWN_TO_EXPLAIN = "Drawn to explain; teaching model, not measured data"


class CurveModel:
    """A curve model: its variables (the x axis is one of them, the rest are parameters), the function
    of them all (called with keyword arguments), the y axis name and the formula drawn above the
    plot. ``whole`` variables take whole numbers only (drawn as points); ``caption`` is drawn always."""

    def __init__(self, variables: tuple[str, ...], evaluate: Callable[..., float], y: str, formula: str,
                 whole: tuple[str, ...] = (), caption: str = ""):
        self.variables, self.evaluate, self.y, self.formula = tuple(variables), evaluate, y, formula
        self.whole, self.caption = tuple(whole), caption


# The registry: a new model is one entry here (or one setitem from outside), never a change below.
CURVE_MODELS: dict[str, CurveModel] = {
    "poisson-yield": CurveModel(("A", "D"), lambda A, D: math.exp(-A * D), "Y", "Y = e^(-AD)"),
    "negbin-yield": CurveModel(("A", "D", "alpha"), lambda A, D, alpha: (1 + A * D / alpha) ** -alpha, "Y",
                               "Y = (1 + AD/alpha)^(-alpha)"),
    "defect-level": CurveModel(("Y", "T"), lambda Y, T: 1 - Y ** (1 - T), "DL", "DL = 1 - Y^(1-T)"),
    "stack-yield": CurveModel(("y", "n"), lambda y, n: y ** n, "stack yield", "stack yield = y^n", whole=("n",)),
    "bathtub": CurveModel(("t", "early", "base", "wear", "tau", "life"),
                          lambda t, early, base, wear, tau, life: (early * math.exp(-t / tau) + base
                                                                   + wear * math.exp((t - life) / tau)),
                          "failure rate", "rate = early e^(-t/tau) + base + wear e^((t-life)/tau)",
                          caption=DRAWN_TO_EXPLAIN),
}
MAX_CURVE_STATES, MAX_SAMPLES = 6, 400


def _fmt(value: float) -> str:
    text = f"{value:.4g}"
    return "0" if text == "-0" else text


def _store(value: float) -> str:
    """A stored value: 12 significant digits, so a last-bit difference between platforms never shows."""
    text = f"{value:.12g}"
    return "0" if text == "-0" else text


def _float(text: str, what: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise ValueError(f"{what}: not a number: {text!r}") from None
    if not math.isfinite(value):
        raise ValueError(f"{what}: not a finite number: {text!r}")
    return value


def _nice(span: float) -> float:
    exp = math.floor(math.log10(span))
    for f in (1, 2, 2.5, 5, 10):
        if f * 10 ** exp >= span * (1 - 1e-9):
            return f * 10 ** exp
    return 10 ** (exp + 1)


class Curve:
    """A checked curve: the model, the x range, the fixed parameters, the marked x values and the
    states. A state sets parameters (and draws its own curve), a shaded span, or the stepper step."""

    def __init__(self, model: str, x: str, params: Sequence[str], samples: int | None, marks: str,
                 states: Sequence[str], x_label: str | None = None, y_label: str | None = None):
        if model not in CURVE_MODELS:
            raise ValueError(f"--model {model}: not a model; models: {', '.join(sorted(CURVE_MODELS))}")
        self.name, self.model = model, CURVE_MODELS[model]
        m = self.model
        match = re.fullmatch(r"([^=]+)=([^:]+):(.+)", x)
        if not match:
            raise ValueError(f"--x is NAME=START:END, got {x!r}")
        self.x = match.group(1).strip()
        if self.x not in m.variables:
            raise ValueError(f"--x {self.x}: not a variable of {model}; its variables: {', '.join(m.variables)}")
        self.x0, self.x1 = _float(match.group(2), "--x START"), _float(match.group(3), "--x END")
        if self.x0 >= self.x1:
            raise ValueError("--x: START must be before END")
        self.discrete = self.x in m.whole
        if self.discrete and not (self.x0.is_integer() and self.x1.is_integer()):
            raise ValueError(f"--x {self.x} takes whole numbers")
        self.params = self._values(_pairs(params, "--param").items(), "--param")
        missing = [v for v in m.variables if v != self.x and v not in self.params]
        if missing:
            raise ValueError(f"--param: give {', '.join(missing)} (the variables of {model} other than {self.x})")
        if self.discrete and samples is not None:
            raise ValueError(f"--samples: {self.x} takes whole numbers, so every one is drawn; leave --samples out")
        self.samples = 60 if samples is None else samples
        if not 2 <= self.samples <= MAX_SAMPLES:
            raise ValueError(f"--samples is 2 to {MAX_SAMPLES}")
        self.marks = [_float(v.strip(), "--mark") for v in marks.split(",") if v.strip()]
        for v in self.marks:
            if not self.x0 <= v <= self.x1:
                raise ValueError(f"--mark {_fmt(v)} is outside the x range, {_fmt(self.x0)} to {_fmt(self.x1)}")
            if self.discrete and not v.is_integer():
                raise ValueError(f"--mark {_fmt(v)}: {self.x} takes whole numbers")
        if len(states) > MAX_CURVE_STATES:
            raise ValueError(f"at most {MAX_CURVE_STATES} states")
        self.states = [self._state(text, k) for k, text in enumerate(states)]
        self.own = any(s["set"] for s in self.states)  # states draw their own curves, and no base curve
        self.x_title = x_label or self.x
        self.y_title = y_label or m.y
        for vals in [self.params, *(s["set"] for s in self.states)]:
            self.points({**self.params, **vals})  # every curve is evaluated before anything is drawn

    def _values(self, items, what: str) -> dict[str, float]:
        out = {}
        for name, text in items:
            if name not in self.model.variables or name == self.x:
                raise ValueError(f"{what} {name}: not a parameter of {self.name}; its parameters: "
                                 f"{', '.join(v for v in self.model.variables if v != self.x)}")
            out[name] = _float(text, f"{what} {name}")
            if name in self.model.whole and not out[name].is_integer():
                raise ValueError(f"{what} {name} takes whole numbers")
        return out

    def _state(self, text: str, k: int) -> dict:
        items = _pairs([p for p in text.split(",") if p.strip()], "--state")
        at, shade = items.pop("at", str(k)), items.pop("shade", None)
        if not re.fullmatch(r"\d+", at, re.ASCII):
            raise ValueError(f"--state at={at}: a stepper step, a whole number from 0")
        if shade is not None:
            match = re.fullmatch(r"([^:]+):([^:]+):(.+)", shade)
            a, b = (_float(match.group(i), "--state shade") for i in (1, 2)) if match else (0.0, 0.0)
            if not match or not self.x0 <= a < b <= self.x1:
                raise ValueError(f"--state shade={shade}: give START:END:LABEL, START before END, inside the x range")
            try:
                shade = (a, b, _overlay_label(match.group(3)))
            except argparse.ArgumentTypeError as exc:
                raise ValueError(f"--state shade: {exc}") from None
        return {"at": int(at), "set": self._values(items.items(), "--state"), "shade": shade}

    def xs(self) -> list[float]:
        if self.discrete:
            return [float(n) for n in range(int(self.x0), int(self.x1) + 1)]
        return [self.x0 + (self.x1 - self.x0) * k / self.samples for k in range(self.samples + 1)]

    def at(self, vals: Mapping[str, float], x: float) -> float:
        try:
            y = self.model.evaluate(**{**vals, self.x: x})
        except (ArithmeticError, ValueError):
            y = None
        if not isinstance(y, (int, float)) or not math.isfinite(y):
            raise ValueError(f"{self.name} has no real value at {self.x} = {_fmt(x)}")
        return float(y)

    def points(self, vals: Mapping[str, float]) -> list[tuple[float, float]]:
        return [(x, self.at(vals, x)) for x in self.xs()]

    def curves(self) -> list[tuple[int | None, dict[str, float]]]:
        """(state, values) for every curve drawn: one per state when states set parameters."""
        if self.own:
            return [(k, {**self.params, **s["set"]}) for k, s in enumerate(self.states)]
        return [(None, dict(self.params))]

    def words(self, k: int) -> str:
        return "; ".join(f"{n} = {_fmt(v)}" for n, v in self.states[k]["set"].items())

    def text(self, label: str) -> str:
        """The text alternative: the label, then the caption and the shaded spans in words."""
        parts = [label]
        if self.model.caption:
            parts.append(self.model.caption.rstrip(".") + ".")
        shades = [f"{s['shade'][2]} from {_fmt(s['shade'][0])} to {_fmt(s['shade'][1])} (state {k + 1})"
                  for k, s in enumerate(self.states) if s["shade"]]
        if shades:
            parts.append("Shaded: " + "; ".join(shades) + ".")
        return " ".join(parts)

    def fixed(self) -> str:
        changed = {n for s in self.states for n in s["set"]}
        return "; ".join(f"{n} = {_fmt(v)}" for n, v in self.params.items() if n not in changed)


def curve_svg(cv: Curve, ident: str, label: str) -> str:
    left, pw, ph, right = 64, 320, 200, 96
    head = [cv.model.formula + (f"; {cv.fixed()}" if cv.fixed() else "")]
    if cv.fixed() and 16 + CHAR_PX * len(head[0]) > left + pw + right:
        head = [cv.model.formula, cv.fixed()]  # the formula, then the fixed values on their own line
    shaded = [k for k, s in enumerate(cv.states) if s["shade"]]
    top = 18 * len(head) + 26 + 18 * len(shaded)  # header lines, the y title, a row per shaded span
    width = max(left + pw + right, 16 + CHAR_PX * max(len(h) for h in head), 16 + CHAR_PX * len(cv.model.caption))
    height = top + ph + 52 + (24 if cv.model.caption else 0)
    drawn = [(k, vals, cv.points(vals)) for k, vals in cv.curves()]
    ys = [y for _, _, pts in drawn for _, y in pts]
    lo, hi = min(0.0, min(ys)), max(ys)
    ystep = _nice((hi - lo) / 5) if hi > lo else 1.0
    ylo, yhi = math.floor(lo / ystep + 1e-9) * ystep, max(math.ceil(hi / ystep - 1e-9), 1) * ystep
    xstep = _nice((cv.x1 - cv.x0) / 5)
    if cv.discrete:
        xstep = max(1.0, round(xstep))

    pad = 0.5 if cv.discrete else 0.0  # points at whole x keep half a step off the axes

    def px(x: float) -> float:
        return left + (x - cv.x0 + pad) * pw / (cv.x1 - cv.x0 + 2 * pad)

    def py(y: float) -> float:
        return top + ph - (y - ylo) * ph / (yhi - ylo)

    parts = [_svg_open("curve", ident, cv.text(label), width, height)]
    parts += [_text(8, 18 * (n + 1), "kd-cv-formula", line, anchor="start") for n, line in enumerate(head)]
    parts.append(_text(8, 18 * len(head) + 18, "kd-cv-title", cv.y_title, anchor="start"))
    parts.append(f'<path class="kd-cv-axis" d="M{left} {top}V{top + ph}H{left + pw}"/>')
    ends = []  # the state keys sit at the end of x where the curves lie furthest apart
    for x in (cv.x1, cv.x0):
        at = sorted(py(cv.at(vals, x)) for k, vals in cv.curves() if k is not None)
        ends.append(min((b - a for a, b in zip(at, at[1:])), default=ph))
    key_end = cv.x1 if ends[0] >= min(14, ends[1]) else cv.x0
    xticks = [k * xstep for k in range(math.ceil(cv.x0 / xstep - 1e-9), math.floor(cv.x1 / xstep + 1e-9) + 1)]
    yticks = [ylo + k * ystep for k in range(round((yhi - ylo) / ystep) + 1)]
    parts.append('<path class="kd-tick" d="' + "".join(f"M{_num(px(x))} {top + ph}v6" for x in xticks)
                 + "".join(f"M{left} {_num(py(y))}h-6" for y in yticks) + '"/>')
    parts += [_text(px(x), top + ph + 22, "kd-cv-tick", _fmt(x)) for x in xticks]
    parts += [_text(left - 10, py(y) + 4, "kd-cv-tick", _fmt(y), anchor="end") for y in yticks]
    parts.append(_text(left + pw / 2, top + ph + 44, "kd-cv-title", cv.x_title))
    taken: list[tuple[float, float, float, float]] = []  # value labels placed so far

    def free(x: float, y: float, text: str) -> bool:
        box = (x, y - 12, x + CHAR_PX * len(text), y + 2)
        if any(box[0] < b[2] and b[0] < box[2] and box[1] < b[3] and b[1] < box[3] for b in taken):
            return False
        taken.append(box)
        return True

    def one(vals: Mapping[str, float], pts: list[tuple[float, float]], key: str) -> list[str]:
        out = []
        if not cv.discrete:
            out.append('<polyline class="kd-cv-line" points="'
                       + " ".join(f"{_num(px(x))},{_num(py(y))}" for x, y in pts) + '"/>')
        shown = pts if cv.discrete else [(x, cv.at(vals, x)) for x in cv.marks]
        for x, y in shown:
            cls = "kd-cv-pt kd-cv-mark" if x in cv.marks else "kd-cv-pt"
            out.append(f'<circle class="{cls}" cx="{_num(px(x))}" cy="{_num(py(y))}" r="3" '
                       f'data-x="{_store(x)}" data-y="{_store(y)}"/>')
            if x in cv.marks and free(px(x) + 6, py(y) - 6, _fmt(y)):
                out.append(_text(px(x) + 6, py(y) - 6, "kd-cv-val", _fmt(y), anchor="start"))
        if key:
            x = key_end
            y = cv.at(vals, x)
            ky = py(y) + (4 if x == cv.x1 else 18)
            while not free(px(x) + 8, ky, key) and ky < top + ph + 40:
                ky += 14
            out.append(_text(px(x) + 8, ky, "kd-cv-key", key, anchor="start"))
        return out

    groups: dict[int, list[str]] = {k: [] for k in range(len(cv.states))}
    for row, k in enumerate(shaded):  # hatching over the span, a bracket and its label in a row above
        a, b, name = cv.states[k]["shade"]
        xa, xb, ym = px(a), px(b), top - 18 * (len(shaded) - row) + 4
        groups[k].append(f'<path class="kd-cv-shade" d="{_hatch(xa, top, xb - xa, ph, "/", 10)}"/>')
        groups[k].append(f'<path class="kd-dim" d="M{_num(xa)} {ym - 4}V{ym + 4}M{_num(xa)} {ym}H{_num(xb)}'
                         f'M{_num(xb)} {ym - 4}V{ym + 4}"/>')
        groups[k].append(_text(xb + 6, ym + 4, "kd-cv-ann", name, anchor="start"))
    for k, vals, pts in drawn:
        if k is None:
            parts += one(vals, pts, "")
        else:
            groups[k] += one(vals, pts, cv.words(k))
    for k, s in enumerate(cv.states):
        params = f' data-params="{_esc(",".join(f"{n}={_fmt(v)}" for n, v in s["set"].items()))}"' if s["set"] else ""
        parts.append(f'<g class="kd-cv-state" id="{ident}-s{k}" data-state="{k}" data-kit-at="{s["at"]}"{params}>'
                     + "".join(groups[k]) + "</g>")
    if cv.model.caption:
        parts.append(_text(8, height - 10, "kd-note", cv.model.caption, anchor="start"))
    parts.append("</svg>")
    return "".join(parts) + "\n"


def curve_html(cv: Curve, ident: str, label: str) -> str:
    head = ('<th scope="col">State</th>' if cv.own else "") + (
        f'<th scope="col">{_esc(cv.x_title)}</th><th scope="col">{_esc(cv.y_title)}</th>')
    body = ""
    for k, vals in cv.curves():
        xs = cv.marks or cv.xs()
        for x in xs:
            y = cv.at(vals, x)
            state = f' data-state="{k}"' if k is not None else ""
            cells = f"<td>{_fmt(x)}</td><td>{_fmt(y)}</td>"
            row = (f'<th scope="row">{_esc(cv.words(k))}</th>{cells}' if k is not None
                   else f'<th scope="row">{_fmt(x)}</th><td>{_fmt(y)}</td>')
            body += f'<tr data-x="{_store(x)}" data-y="{_store(y)}"{state}>{row}</tr>'
    return (f'<table class="kd-table kd-cv-table" id="{ident}-table"><caption>{_esc(cv.text(label))}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>\n")


# --- schematics: a small circuit, solved at build time -----------------------------------------------

EPS0 = Fraction("8.85e-12")  # F/m, to 3 significant figures, the course's teaching value (K13)
MAX_NODES = 12
MAX_SCH_STATES = 8
SHOW = ("voltages", "currents", "powers", "charges")
LAYOUT_KEYS = {"kind", "a", "b", "label", "bend"}  # what no [[state]] may change: the topology
SCH_GRID, SCH_LEFT, SCH_RIGHT, SCH_TOP, SCH_BOTTOM, SCH_CAPTION = 120, 60, 130, 50, 96, 26
PREFIXES = {-18: "a", -15: "f", -12: "p", -9: "n", -6: "µ", -3: "m", 0: "", 3: "k", 6: "M", 9: "G", 12: "T"}


def si(value: Fraction | int, unit: str) -> str:
    """``value`` to 3 significant figures (half away from zero) with an SI prefix: 1.33 mA, 750 mV."""
    x = abs(Fraction(value))
    if not x:
        return f"0 {unit}"
    e = math.floor(math.log10(x.numerator) - math.log10(x.denominator))
    while Fraction(10) ** e > x:
        e -= 1
    while Fraction(10) ** (e + 1) <= x:
        e += 1
    q = math.floor(x / Fraction(10) ** (e - 2) + Fraction(1, 2))
    if q == 1000:
        q, e = 100, e + 1
    p = max(min(PREFIXES), min(max(PREFIXES), 3 * (e // 3)))
    shift = e - 2 - p  # the shown number is q x 10 ** shift
    if shift >= 0:
        text = str(q * 10 ** shift)
    else:
        whole, frac = divmod(q, 10 ** -shift)
        text = f"{whole}.{frac:0{-shift}d}".rstrip("0").rstrip(".")
    return f"{'-' if value < 0 else ''}{text} {PREFIXES[p]}{unit}"


def number(part: Mapping, key: str) -> Fraction:
    """A part's number, exact: TOML floats arrive as their decimal text, read into a Fraction."""
    value = part.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, Fraction, str)):
        raise ValueError(f"{part['label']}: give {key} as a number")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError):
        raise ValueError(f"{part['label']}: {key} is not a number: {value!r}") from None


def positive(part: Mapping, key: str) -> Fraction:
    value = number(part, key)
    if value <= 0:
        raise ValueError(f"{part['label']}: {key} must be above 0")
    return value


def capacitance(part: Mapping) -> Fraction:
    """``value`` in farads, or C = kappa x 8.85e-12 x area / gap (area in m², gap in m)."""
    plates = [k for k in ("kappa", "area", "gap") if k in part]
    if ("value" in part) == bool(plates) or plates and len(plates) != 3:
        raise ValueError(f"{part['label']}: give value, or kappa, area and gap")
    if "value" in part:
        return positive(part, "value")
    return positive(part, "kappa") * EPS0 * positive(part, "area") / positive(part, "gap")


def closed(part: Mapping) -> bool:
    if not isinstance(part.get("closed"), bool):
        raise ValueError(f"{part['label']}: give closed = true or false")
    return part["closed"]


class Seg:
    """Where a part is drawn: from node a to node b, ``u`` along it from its middle (towards b) and ``v``
    across it (down for a part on a row, right for one on a column). A wire may bend once."""

    def __init__(self, a: tuple[float, float], b: tuple[float, float], bend: str = "x"):
        self.a, self.b = a, b
        self.corner = (b[0], a[1]) if bend == "x" else (a[0], b[1])
        self.mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        self.length = abs(b[0] - a[0]) + abs(b[1] - a[1])
        self.across = a[0] == b[0]  # a part on a column
        self.d = _unit(b[0] - a[0], b[1] - a[1])
        self.n = (1.0, 0.0) if self.across else (0.0, 1.0)

    def pt(self, u: float, v: float) -> tuple[float, float]:
        return (self.mid[0] + u * self.d[0] + v * self.n[0], self.mid[1] + u * self.d[1] + v * self.n[1])

    def path(self, *uv: tuple[float, float], cls: str = "kd-sym") -> str:
        pts = [self.pt(u, v) for u, v in uv]
        return f'<path class="{cls}" d="M' + "L".join(f"{_num(x)} {_num(y)}" for x, y in pts) + '"/>'

    def leads(self, half: float) -> str:
        """The two wires from the nodes to a symbol ``2 * half`` long."""
        return (self.path((-self.length / 2, 0), (-half, 0), cls="kd-wire")
                + self.path((half, 0), (self.length / 2, 0), cls="kd-wire"))

    def circle(self, r: float, u: float = 0, cls: str = "kd-sym") -> str:
        x, y = self.pt(u, 0)
        return f'<circle class="{cls}" cx="{_num(x)}" cy="{_num(y)}" r="{_num(r)}"/>'


def _draw_wire(s: Seg, p: Mapping) -> str:
    pts = [s.a, s.corner, s.b] if s.corner not in (s.a, s.b) else [s.a, s.b]
    return '<path class="kd-wire" d="M' + "L".join(f"{_num(x)} {_num(y)}" for x, y in pts) + '"/>'


def _draw_resistor(s: Seg, p: Mapping) -> str:
    zig = [(-20.0, 0.0)] + [(-20 + 40 * (2 * k + 1) / 12, 7.0 if k % 2 else -7.0) for k in range(6)] + [(20.0, 0.0)]
    return s.leads(20) + s.path(*zig)


def _draw_capacitor(s: Seg, p: Mapping) -> str:
    return s.leads(5) + s.path((-5, -14), (-5, 14)) + s.path((5, -14), (5, 14))


def _draw_source(s: Seg, p: Mapping) -> str:
    (px, py), (mx, my) = s.pt(-8, 0), s.pt(8, 0)  # + towards a, - towards b, upright whatever the axis
    signs = (f'<path class="kd-sign" d="M{_num(px - 4)} {_num(py)}L{_num(px + 4)} {_num(py)}'
             f'M{_num(px)} {_num(py - 4)}L{_num(px)} {_num(py + 4)}M{_num(mx - 4)} {_num(my)}L{_num(mx + 4)} {_num(my)}"/>')
    return s.leads(16) + s.circle(16) + signs


def _draw_switch(s: Seg, p: Mapping) -> str:
    blade = s.path((-16, 0), (16, 0)) if p["closed"] else s.path((-16, 0), (12, -14))
    return s.leads(16) + blade + s.circle(2.5, -16, "kd-dot") + s.circle(2.5, 16, "kd-dot")


def _meter(letter: str) -> Callable[[Seg, Mapping], str]:
    def draw(s: Seg, p: Mapping) -> str:
        return s.leads(14) + s.circle(14) + _text(s.mid[0], s.mid[1] + 4.5, "kd-sch-m", letter)
    return draw


class PartKind:
    """One kind of schematic part: its symbol drawer and, when it can be solved, its stamp.

    ``draw(seg, part)`` returns the symbol and its leads. ``stamp(part)`` says what the part is to the
    solver in one state: ``("open",)``, ``("short",)`` (0 ohm: its nodes merge), ``("resistance", R)`` or
    ``("source", V)`` (V(a) - V(b) = V). A kind without a stamp is drawn only, in a file with
    ``solve = false``. ``keys`` are the part's own TOML keys; ``text(part)`` its value line; ``reads`` what
    a meter shows ("current" or "voltage"); ``farads(part)`` its capacitance, for Q = CV.
    """

    def __init__(self, draw: Callable[[Seg, Mapping], str], stamp: Callable[[Mapping], tuple] | None = None,
                 keys: Sequence[str] = (), text: Callable[[Mapping], str] | None = None, reads: str = "",
                 farads: Callable[[Mapping], Fraction] | None = None):
        self.draw, self.stamp, self.keys, self.text = draw, stamp, frozenset(keys), text
        self.reads, self.farads = reads, farads


def _capacitor_stamp(p: Mapping) -> tuple:
    capacitance(p)
    return ("source", number(p, "stored")) if "stored" in p else ("open",)


PART_KINDS: dict[str, PartKind] = {
    "source": PartKind(_draw_source, lambda p: ("source", number(p, "value")), {"value"},
                       lambda p: si(number(p, "value"), "V")),
    "resistor": PartKind(_draw_resistor, lambda p: ("resistance", positive(p, "value")), {"value"},
                         lambda p: si(positive(p, "value"), "Ω")),
    "capacitor": PartKind(_draw_capacitor, _capacitor_stamp, {"value", "kappa", "area", "gap", "stored"},
                          lambda p: si(capacitance(p), "F"), farads=capacitance),
    "switch": PartKind(_draw_switch, lambda p: ("short",) if closed(p) else ("open",), {"closed"},
                       lambda p: "closed" if closed(p) else "open"),
    "ammeter": PartKind(_meter("A"), lambda p: ("short",), reads="current"),
    "voltmeter": PartKind(_meter("V"), lambda p: ("open",), reads="voltage"),
    "wire": PartKind(_draw_wire, lambda p: ("short",), {"bend"}),
}


class Schematic:
    """A checked circuit: nodes on a grid, parts between them, the stored states and what to label."""

    def __init__(self, nodes: list[tuple[str, int, int]], parts: list[dict], states: list[tuple[str, dict]],
                 show: tuple[str, ...], solve: bool):
        self.nodes, self.parts, self.states, self.show, self.solve = nodes, parts, states, show, solve

    def state_parts(self, n: int) -> list[dict]:
        """The parts in state ``n``: each part with that state's values over its own."""
        sets = self.states[n][1]
        return [{**p, **sets.get(p.get("label"), {})} for p in self.parts]


class Solution:
    """One state solved: each node's voltage, each part's current from a to b through it, each element,
    and each capacitor's charge (by part index)."""

    def __init__(self, volts: dict[str, Fraction], amps: list[Fraction], elements: list[tuple],
                 coulombs: dict[int, Fraction]):
        self.volts, self.amps, self.elements, self.coulombs = volts, amps, elements, coulombs


def _schematic_part(item: object, k: int, names: dict[str, tuple[int, int]]) -> dict:
    if not isinstance(item, dict):
        raise ValueError(f"part {k} is not a table")
    kind = PART_KINDS.get(item["kind"]) if isinstance(item.get("kind"), str) else None
    if kind is None:
        raise ValueError(f"part {k}: unknown kind {item.get('kind')!r}; known: {', '.join(sorted(PART_KINDS))}")
    label = item.get("label", "")
    if not isinstance(label, str) or item["kind"] != "wire" and not label or label and not NAME.match(label):
        raise ValueError(f"part {k}: give a label of letters, digits and _ (R1)")
    who = label or f"wire {k}"
    unknown = set(item) - {"kind", "a", "b", "label"} - kind.keys
    if unknown:
        raise ValueError(f"{who}: unknown key {', '.join(sorted(unknown))}")
    a, b = item.get("a"), item.get("b")
    if a not in names or b not in names or a == b:
        raise ValueError(f"{who}: a and b name two different nodes")
    if item.get("bend", "x") not in ("x", "y"):
        raise ValueError(f"{who}: bend is 'x' (along the row first) or 'y'")
    (ax, ay), (bx, by) = names[a], names[b]
    if item["kind"] != "wire":
        if ax != bx and ay != by:
            raise ValueError(f"{who} joins {a} and {b}, which are not on one row or column")
        for name, (x, y) in names.items():
            if name not in (a, b) and (x == ax == bx and min(ay, by) < y < max(ay, by)
                                       or y == ay == by and min(ax, bx) < x < max(ax, bx)):
                raise ValueError(f"{who} passes over node {name}")
    return {**item, "label": label}


def load_schematic(spec: Mapping) -> Schematic:
    """Check a schematic given as data (knowledge-src/README.md, "Schematics") and return it."""
    unknown = set(spec) - {"node", "part", "state", "show", "solve"}
    if unknown:
        raise ValueError(f"unknown key {', '.join(sorted(unknown))}")
    nodes, names, places = [], {}, {}
    for item in spec.get("node", []):
        if not isinstance(item, dict):
            raise ValueError(f"a node is a table of name, x and y; got {item!r}")
        name, x, y = item.get("name"), item.get("x"), item.get("y")
        if not isinstance(name, str) or not NAME.match(name) or set(item) - {"name", "x", "y"}:
            raise ValueError(f"a node is name, x and y; got {item!r}")
        if not all(isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 12 for v in (x, y)):
            raise ValueError(f"node {name}: x and y are whole numbers 0 to 12")
        if name in names:
            raise ValueError(f"two nodes named {name}")
        if (x, y) in places:
            raise ValueError(f"nodes {places[(x, y)]} and {name} share the place {x}, {y}")
        names[name], places[(x, y)] = (x, y), name
        nodes.append((name, x, y))
    if len(nodes) > MAX_NODES:
        raise ValueError(f"at most {MAX_NODES} nodes; this has {len(nodes)}")
    if "gnd" not in names:
        raise ValueError("give a node named gnd: the ground, the shared zero of every voltage")
    parts = [_schematic_part(item, k, names) for k, item in enumerate(spec.get("part", []))]
    labels = [p["label"] for p in parts if p["label"]]
    if len(set(labels)) != len(labels):
        raise ValueError("two parts share a label")
    by_label = {p["label"]: p for p in parts if p["label"]}
    states = []
    for n, entry in enumerate(spec.get("state", [{}]) or [{}]):
        sets = entry.get("set", {}) if isinstance(entry, dict) else None
        if (not isinstance(sets, dict) or set(entry) - {"name", "set"} or not isinstance(entry.get("name", ""), str)
                or not all(isinstance(v, dict) for v in sets.values())):
            raise ValueError(f"state {n} is name (its caption) and set (part labels to tables of values)")
        for label, values in sets.items():
            if label not in by_label:
                raise ValueError(f"state {n} sets {label}, which is not a part")
            fixed = set(values) & LAYOUT_KEYS
            if fixed:
                raise ValueError(f"state {n}: {label}'s {', '.join(sorted(fixed))} cannot change; "
                                 "a different circuit is its own picture")
            unknown = set(values) - PART_KINDS[by_label[label]["kind"]].keys
            if unknown:
                raise ValueError(f"state {n}: {label}: unknown key {', '.join(sorted(unknown))}")
        states.append((entry.get("name", ""), sets))
    if len(states) > MAX_SCH_STATES:
        raise ValueError(f"at most {MAX_SCH_STATES} states")
    show = spec.get("show", [])
    if not isinstance(show, list) or set(show) - set(SHOW) or len(set(show)) != len(show):
        raise ValueError(f"show lists some of {', '.join(SHOW)}")
    solve = spec.get("solve", True)
    if not isinstance(solve, bool):
        raise ValueError("solve is true or false")
    if show and not solve:
        raise ValueError("show needs solve = true: nothing is solved to label")
    sch = Schematic(nodes, parts, states, tuple(s for s in SHOW if s in show), solve)
    for n in range(len(states)):  # every value of every state is read once here, so errors come early
        for p in sch.state_parts(n):
            kind = PART_KINDS[p["kind"]]
            if kind.text:
                kind.text(p)
            if solve and kind.stamp is None:
                raise ValueError(f"{p['label'] or p['kind']}: a {p['kind']} is drawn only: give solve = false")
    return sch


def schematic_from_toml(text: str) -> Schematic:
    import tomllib

    return load_schematic(tomllib.loads(text, parse_float=Fraction))


def _find(parent: dict[str, str], x: str) -> str:
    while parent[x] != x:
        x = parent[x]
    return x


def _solve_linear(rows: list[list[Fraction]]) -> list[Fraction]:
    """Gauss-Jordan elimination in fractions on an augmented matrix; exact, the first pivot found."""
    n = len(rows)
    for c in range(n):
        pivot = next((r for r in range(c, n) if rows[r][c]), None)
        if pivot is None:
            raise ValueError("the circuit has no single solution")
        rows[c], rows[pivot] = rows[pivot], rows[c]
        for r in range(n):
            if r != c and rows[r][c]:
                f = rows[r][c] / rows[c][c]
                rows[r] = [x - f * y for x, y in zip(rows[r], rows[c])]
    return [rows[r][n] / rows[r][r] for r in range(n)]


def solve_state(sch: Schematic, n: int) -> Solution:
    """Modified nodal analysis of state ``n``: 0 ohm parts merge their nodes first; open parts carry
    nothing; resistors stamp a conductance and sources (a charged capacitor too) a voltage."""
    parts = sch.state_parts(n)
    elements = [PART_KINDS[p["kind"]].stamp(p) for p in parts]  # type: ignore[misc]
    order = [name for name, _, _ in sch.nodes]
    parent = {name: name for name in order}
    loop = {name: name for name in order}  # shorts and sources: a cycle among them is a loop of sources
    for want in ("short", "source"):
        for p, el in zip(parts, elements):
            if el[0] == want:
                ra, rb = _find(loop, p["a"]), _find(loop, p["b"])
                if ra == rb:
                    raise ValueError(f"state {n}: {p['label'] or 'a wire'} closes a loop of sources and 0 ohm "
                                     "parts (closed switch, ammeter, wire); its current would have no single value")
                loop[max(ra, rb, key=order.index)] = min(ra, rb, key=order.index)
                if want == "short":
                    ga, gb = _find(parent, p["a"]), _find(parent, p["b"])
                    parent[max(ga, gb, key=order.index)] = min(ga, gb, key=order.index)
    group = {name: _find(parent, name) for name in order}
    ground = group["gnd"]
    reach = {g: g for g in set(group.values())}
    for p, el in zip(parts, elements):
        if el[0] in ("resistance", "source"):
            ra, rb = _find(reach, group[p["a"]]), _find(reach, group[p["b"]])
            reach[max(ra, rb, key=order.index)] = min(ra, rb, key=order.index)
    for name in order:
        if _find(reach, group[name]) != _find(reach, ground):
            raise ValueError(f"state {n}: node {name} is floating: no path to gnd through a source, a resistor "
                             "or a capacitor with a stored voltage")
    unknowns = [g for g in order if group[g] == g and g != ground]
    sources = [k for k, el in enumerate(elements) if el[0] == "source"]
    index = {g: i for i, g in enumerate(unknowns)}
    size = len(unknowns) + len(sources)
    rows = [[Fraction(0)] * (size + 1) for _ in range(size)]
    for p, el in zip(parts, elements):
        if el[0] == "resistance":
            ga, gb, g = group[p["a"]], group[p["b"]], 1 / el[1]
            for x, y in ((ga, gb), (gb, ga)):
                if x in index:
                    rows[index[x]][index[x]] += g
                    if y in index:
                        rows[index[x]][index[y]] -= g
    for j, k in enumerate(sources):
        row = len(unknowns) + j
        for end, sign in ((parts[k]["a"], 1), (parts[k]["b"], -1)):
            if group[end] in index:
                rows[index[group[end]]][row] += sign  # the source's current leaves a, enters b
                rows[row][index[group[end]]] += sign
        rows[row][size] = elements[k][1]
    answer = _solve_linear(rows) if size else []
    volts = {name: answer[index[group[name]]] if group[name] in index else Fraction(0) for name in order}
    amps = [Fraction(0)] * len(parts)
    for k, (p, el) in enumerate(zip(parts, elements)):
        if el[0] == "resistance":
            amps[k] = (volts[p["a"]] - volts[p["b"]]) / el[1]
    for j, k in enumerate(sources):
        amps[k] = answer[len(unknowns) + j]
    # The 0 ohm parts form trees inside each merged node: peel them from the leaves, by KCL.
    leaving = {name: Fraction(0) for name in order}
    for p, i, el in zip(parts, amps, elements):
        if el[0] != "short":
            leaving[p["a"]] += i
            leaving[p["b"]] -= i
    shorts = [k for k, el in enumerate(elements) if el[0] == "short"]
    while shorts:
        name, k = next((m, ks[0]) for m in order for ks in [[k for k in shorts if m in (parts[k]["a"], parts[k]["b"])]]
                       if len(ks) == 1)
        out = -leaving[name]
        other = parts[k]["b"] if parts[k]["a"] == name else parts[k]["a"]
        amps[k] = out if parts[k]["a"] == name else -out
        leaving[name] += out
        leaving[other] -= out
        shorts.remove(k)
    coulombs = {k: PART_KINDS[p["kind"]].farads(p) * (volts[p["a"]] - volts[p["b"]])  # type: ignore[misc]
                for k, p in enumerate(parts) if PART_KINDS[p["kind"]].farads}
    return Solution(volts, amps, elements, coulombs)


def solve_schematic(sch: Schematic) -> list[Solution]:
    """Every state solved, or none when the file says ``solve = false``."""
    return [solve_state(sch, n) for n in range(len(sch.states))] if sch.solve else []


def _current_text(p: Mapping, i: Fraction) -> str:
    if not i:
        return "0 A"
    return f"{si(abs(i), 'A')}, {p['a']} to {p['b']}" if i > 0 else f"{si(abs(i), 'A')}, {p['b']} to {p['a']}"


def _part_lines(p: Mapping, sol: Solution | None, k: int, show: Sequence[str]) -> dict[str, str]:
    """What is written beside one part: its value (a meter: its reading), current, power and charge."""
    kind, out = PART_KINDS[p["kind"]], {}
    value = kind.text(p) if kind.text else ""
    if sol is not None and kind.reads == "current":
        value = si(sol.amps[k], "A")
    elif sol is not None and kind.reads == "voltage":
        value = si(sol.volts[p["a"]] - sol.volts[p["b"]], "V")
    out["value"] = value
    if sol is None:
        return out
    el, i, v = sol.elements[k], sol.amps[k], sol.volts[p["a"]] - sol.volts[p["b"]]
    if "currents" in show and el[0] in ("resistance", "source"):
        out["current"] = _current_text(p, i)
    if "powers" in show and el[0] in ("resistance", "source"):
        given = -v * i  # what a source (or a charged capacitor) gives the rest of the circuit
        out["power"] = (si(v * i, "W") if el[0] == "resistance"
                        else f"gives {si(given, 'W')}" if given >= 0 else f"takes {si(-given, 'W')}")
    if "charges" in show and k in sol.coulombs:
        out["charge"] = si(sol.coulombs[k], "C")
    return out


def _labelled_nodes(sch: Schematic, n: int, sol: Solution) -> list[str]:
    parent = {name: name for name, _, _ in sch.nodes}
    order = list(parent)
    for p, el in zip(sch.state_parts(n), sol.elements):
        if el[0] == "short":
            ga, gb = _find(parent, p["a"]), _find(parent, p["b"])
            parent[max(ga, gb, key=order.index)] = min(ga, gb, key=order.index)
    ground = _find(parent, "gnd")
    return [name for name in order if _find(parent, name) == name and name != ground]


def schematic_svg(sch: Schematic, ident: str, label: str, phone: bool = False, answers: Sequence[str] = (),
                  answer_for: str | None = None) -> str:
    """The circuit, one panel per state. ``phone`` lays the labels out for a phone (``_phone_svg``);
    ``answers`` (phone only) marks those parts' readings, or every solved value with ``all``."""
    if phone:
        return _phone_svg(sch, ident, label, answers, answer_for)
    solutions = solve_schematic(sch)
    xs, ys = [x for _, x, _ in sch.nodes], [y for _, _, y in sch.nodes]
    caption = SCH_CAPTION if any(name for name, _ in sch.states) else 0
    panel = SCH_TOP + caption + (max(ys) - min(ys)) * SCH_GRID + SCH_BOTTOM
    width = SCH_LEFT + (max(xs) - min(xs)) * SCH_GRID + SCH_RIGHT
    parts_out = [_svg_open("schematic", ident, label, width, panel * len(sch.states))]
    for n, (name, _) in enumerate(sch.states):
        top = n * panel + SCH_TOP + caption
        at = {node: (SCH_LEFT + (x - min(xs)) * SCH_GRID, top + (y - min(ys)) * SCH_GRID) for node, x, y in sch.nodes}
        sol = solutions[n] if solutions else None
        body = [f'<g class="kd-sch-state" id="{ident}-s{n}" data-state="{n}">']
        if name:
            body.append(_text(SCH_LEFT - 40, n * panel + 22, "kd-sch-caption", name, "start"))
        ends: dict[str, int] = {}
        for k, p in enumerate(sch.state_parts(n)):
            ends[p["a"]] = ends.get(p["a"], 0) + 1
            ends[p["b"]] = ends.get(p["b"], 0) + 1
            seg = Seg(at[p["a"]], at[p["b"]], p.get("bend", "x"))
            extra = f' data-closed="{"true" if p["closed"] else "false"}"' if p["kind"] == "switch" else ""
            body.append(f'<g class="kd-part kd-part-{p["kind"]}" id="{ident}-s{n}-p{k}" data-part="{p["label"]}" '
                        f'data-kind="{p["kind"]}" data-a="{p["a"]}" data-b="{p["b"]}"{extra}>')
            body.append(PART_KINDS[p["kind"]].draw(seg, p))
            if p["kind"] != "wire":
                lines = _part_lines(p, sol, k, sch.show)
                first = f'{p["label"]} {lines["value"]}'.strip()
                rest = []
                if "current" in lines:
                    i = sol.amps[k]  # type: ignore[union-attr]
                    rest.append(f"I = {lines['current'].split(',')[0]}")
                    if i:
                        sign = 1 if i > 0 else -1
                        side = -24 if seg.across else 24  # clear of every symbol, on the side away from the text
                        tail, tip = seg.pt(-12 * sign, side), seg.pt(12 * sign, side)
                        body.append(f'<g class="kd-sch-i"><path class="kd-sch-arrow" d="M{_num(tail[0])} {_num(tail[1])}'
                                    f'L{_num(tip[0])} {_num(tip[1])}"/>'
                                    f'{_head(tip, seg.d[0] * sign, seg.d[1] * sign)}</g>')
                if "power" in lines:
                    rest.append(lines["power"] if lines["power"][0].isalpha() else f"P = {lines['power']}")
                if "charge" in lines:
                    rest.append(f"Q = {lines['charge']}")
                if seg.across:
                    x, y = seg.mid[0] + 20, seg.mid[1] - 4
                    body.append(_text(x, y, "kd-sch-name", first, "start"))
                    body.extend(_text(x, y + 14 * (j + 1), "kd-sch-read", t, "start") for j, t in enumerate(rest))
                else:
                    body.append(_text(seg.mid[0], seg.mid[1] - 20, "kd-sch-name", first))
                    body.extend(_text(seg.mid[0], seg.mid[1] + 44 + 14 * j, "kd-sch-read", t) for j, t in enumerate(rest))
            body.append("</g>")
        for node, count in ends.items():
            if count >= 3:
                body.append(f'<circle class="kd-dot" cx="{_num(at[node][0])}" cy="{_num(at[node][1])}" r="3"/>')
        gx, gy = at["gnd"]
        body.append(f'<path class="kd-ground" d="M{_num(gx)} {_num(gy)}L{_num(gx)} {_num(gy + 12)}'
                    f'M{_num(gx - 12)} {_num(gy + 12)}L{_num(gx + 12)} {_num(gy + 12)}'
                    f'M{_num(gx - 8)} {_num(gy + 17)}L{_num(gx + 8)} {_num(gy + 17)}'
                    f'M{_num(gx - 4)} {_num(gy + 22)}L{_num(gx + 4)} {_num(gy + 22)}"/>')
        if sol is not None and "voltages" in sch.show:
            for node in _labelled_nodes(sch, n, sol):
                body.append(_text(at[node][0] + 6, at[node][1] - 8, "kd-sch-v", si(sol.volts[node], "V"), "start"))
        body.append("</g>")
        parts_out.extend(body)
    parts_out.append("</svg>")
    return "".join(parts_out) + "\n"


# The phone layout (``schematic --phone``): every label line on its own, at a pitch that keeps their boxes
# apart, the text sized from the drawing's width so that at SCH_PHONE_PX, the width explainer.css gives a
# lesson picture on a 390 px wide phone, it is at least SCH_PHONE_TEXT px; no label touches another label,
# a symbol, a wire, a current arrow or the ground, and a node's voltage takes the first clear spot of six.
SCH_PHONE_PX, SCH_PHONE_TEXT, SCH_PHONE_MIN, SCH_PAD, SCH_PITCH = 315, 12, 17, 10, 1.45


def _label_width(text: str, size: float) -> float:
    """A label's width, never under what Chromium draws in the site's sans serif (Hanken Grotesk,
    measured per character): m and w 0.96 em, capitals and other symbols 0.78, narrow letters, the
    space and stops 0.35, every other character 0.6."""
    return size * sum(0.96 if c in "mwMW" else 0.35 if c in " .,:;'ijlftI" else
                      0.78 if c.isupper() or not c.isascii() else 0.6 for c in text)


def _text_box(x: float, y: float, anchor: str, text: str, size: float) -> tuple[float, float, float, float]:
    """The box Chromium gives a text: 1 em above its baseline, 0.3 em below it."""
    w = _label_width(text, size)
    x0 = x - w / 2 if anchor == "middle" else x - w if anchor == "end" else x
    return (x0, y - size, x0 + w, y + 0.3 * size)


def _touch(a: tuple[float, ...], b: tuple[float, ...], gap: float = 2.0) -> bool:
    return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


def _around(*pts: tuple[float, float], pad: float = 1.5) -> tuple[float, float, float, float]:
    return (min(p[0] for p in pts) - pad, min(p[1] for p in pts) - pad,
            max(p[0] for p in pts) + pad, max(p[1] for p in pts) + pad)


def _phone_state(sch: Schematic, ident: str, n: int, sol: Solution | None, size: int,
                 at: Mapping[str, tuple[float, float]], answers: Sequence[str], mark: str) -> tuple[list[str], list[tuple[float, ...]]]:
    """State ``n`` in the phone layout with the nodes at ``at``: its markup and the box of everything it
    draws. A part's name and value (a meter: its reading) sit over a part on a row, its current, power
    and charge under it; on a column every line is to its right. Refuses a layout where labels touch."""
    pitch, ink, words, body = SCH_PITCH * size, [], [], []

    def text(x: float, y: float, cls: str, line: str, anchor: str, who: str, held: str = "") -> str:
        words.append((_text_box(x, y, anchor, line, size), f"{who}'s {line!r}"))
        return (f'<text class="{cls}" x="{_num(x)}" y="{_num(y)}" text-anchor="{anchor}" font-size="{size}"'
                f'{held}>{_esc(line)}</text>')

    ends: dict[str, int] = {}
    for k, p in enumerate(sch.state_parts(n)):
        ends[p["a"]] = ends.get(p["a"], 0) + 1
        ends[p["b"]] = ends.get(p["b"], 0) + 1
        seg, kind = Seg(at[p["a"]], at[p["b"]], p.get("bend", "x")), PART_KINDS[p["kind"]]
        pts = [seg.a, seg.corner, seg.b] if p["kind"] == "wire" and seg.corner not in (seg.a, seg.b) else [seg.a, seg.b]
        ink.extend(_around(u, v) for u, v in zip(pts, pts[1:]))
        held = mark if p["label"] and ("all" in answers or p["label"] in answers) else ""
        extra = f' data-closed="{"true" if p["closed"] else "false"}"' if p["kind"] == "switch" else ""
        body.append(f'<g class="kd-part kd-part-{p["kind"]}" id="{ident}-s{n}-p{k}" data-part="{p["label"]}" '
                    f'data-kind="{p["kind"]}" data-a="{p["a"]}" data-b="{p["b"]}"{extra}>')
        body.append(kind.draw(seg, p))
        if p["kind"] != "wire":
            ink.append(_around(*(seg.pt(u, v) for u in (-20, 20) for v in (-16, 16)), pad=0))
            lines = _part_lines(p, sol, k, sch.show)
            top = [("kd-sch-name", p["label"])]
            if lines["value"]:
                top.append(("kd-sch-read" if sol is not None and kind.reads else "kd-sch-val", lines["value"]))
            reads = []
            if "current" in lines:
                i = sol.amps[k]  # type: ignore[union-attr]
                reads.append(f"I = {lines['current'].split(',')[0]}")
                if i:
                    sign, side = (1 if i > 0 else -1), (-24 if seg.across else 24)
                    tail, tip = seg.pt(-12 * sign, side), seg.pt(12 * sign, side)
                    ink.append(_around(seg.pt(-12, side - 5), seg.pt(12, side + 5), pad=0))
                    body.append(f'<g class="kd-sch-i"{held}><path class="kd-sch-arrow" d="M{_num(tail[0])} '
                                f'{_num(tail[1])}L{_num(tip[0])} {_num(tip[1])}"/>'
                                f'{_head(tip, seg.d[0] * sign, seg.d[1] * sign)}</g>')
            if "power" in lines:
                reads.append(lines["power"] if lines["power"][0].isalpha() else f"P = {lines['power']}")
            if "charge" in lines:
                reads.append(f"Q = {lines['charge']}")
            mine = [(cls, t, held if cls == "kd-sch-read" else "") for cls, t in top]
            mine += [("kd-sch-read", t, held) for t in reads]
            if seg.across:
                first = seg.mid[1] - ((len(mine) - 1) * pitch + 1.3 * size) / 2 + size
                body.extend(text(seg.mid[0] + 22, first + j * pitch, cls, t, "start", p["label"], h)
                            for j, (cls, t, h) in enumerate(mine))
            else:
                last = seg.mid[1] - 20 - 0.3 * size
                body.extend(text(seg.mid[0], last - (len(top) - 1 - j) * pitch, cls, t, "middle", p["label"], h)
                            for j, (cls, t, h) in enumerate(mine[:len(top)]))
                body.extend(text(seg.mid[0], seg.mid[1] + 32 + size + j * pitch, cls, t, "middle", p["label"], h)
                            for j, (cls, t, h) in enumerate(mine[len(top):]))
        body.append("</g>")
    for node, count in ends.items():
        if count >= 3:
            body.append(f'<circle class="kd-dot" cx="{_num(at[node][0])}" cy="{_num(at[node][1])}" r="3"/>')
    gx, gy = at["gnd"]
    ink.append((gx - 12, gy, gx + 12, gy + 22))
    body.append(f'<path class="kd-ground" d="M{_num(gx)} {_num(gy)}L{_num(gx)} {_num(gy + 12)}'
                f'M{_num(gx - 12)} {_num(gy + 12)}L{_num(gx + 12)} {_num(gy + 12)}'
                f'M{_num(gx - 8)} {_num(gy + 17)}L{_num(gx + 8)} {_num(gy + 17)}'
                f'M{_num(gx - 4)} {_num(gy + 22)}L{_num(gx + 4)} {_num(gy + 22)}"/>')
    room = "spread the nodes (a longer part) or show fewer values"
    for j, (box, who) in enumerate(words):
        hit = next((w for b, w in words[:j] if _touch(box, b)), None) or next(
            ("a symbol, a wire or an arrow" for b in ink if _touch(box, b)), None)
        if hit:
            raise ValueError(f"state {n}: in the phone layout {who} touches {hit}; {room}")
    if sol is not None and "voltages" in sch.show:
        for node in _labelled_nodes(sch, n, sol):
            (x, y), volts = at[node], si(sol.volts[node], "V")
            over, under = y - 4 - 0.3 * size, y + 4 + size
            for sx, sy, anchor in ((x + 6, over, "start"), (x + 6, under, "start"), (x - 6, over, "end"),
                                   (x - 6, under, "end"), (x, over, "middle"), (x, under, "middle")):
                box = _text_box(sx, sy, anchor, volts, size)
                if not any(_touch(box, b) for b in ink + [b for b, _ in words]):
                    break
            else:
                raise ValueError(f"state {n}: in the phone layout node {node}'s voltage has no clear spot; {room}")
            body.append(text(sx, sy, "kd-sch-v", volts, anchor, f"node {node}", mark if "all" in answers else ""))
    return body, ink + [b for b, _ in words]


def _phone_svg(sch: Schematic, ident: str, label: str, answers: Sequence[str], answer_for: str | None) -> str:
    """The phone layout: the text size grows with the drawing until size x SCH_PHONE_PX / width is at
    least SCH_PHONE_TEXT (17 units at least); every state is drawn in the same frame, one under another."""
    sols = solve_schematic(sch) or [None] * len(sch.states)
    mark = answer_attr(answer_for)
    xs, ys = [x for _, x, _ in sch.nodes], [y for _, _, y in sch.nodes]
    local = {node: ((x - min(xs)) * SCH_GRID, (y - min(ys)) * SCH_GRID) for node, x, y in sch.nodes}
    size = SCH_PHONE_MIN
    for _ in range(40):  # the width grows slower than the size, so this settles in a few rounds
        boxes = [b for n in range(len(sch.states)) for b in _phone_state(sch, ident, n, sols[n], size, local, answers, "")[1]]
        x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
        x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
        want = max(SCH_PHONE_MIN, math.ceil(SCH_PHONE_TEXT * (x1 - x0 + 2 * SCH_PAD) / SCH_PHONE_PX))
        if want <= size:
            break
        size = want
    else:
        raise ValueError("the phone layout finds no text size: a label is too long for the drawing")
    names = [name for name, _ in sch.states]
    width = max([x1 - x0] + [_label_width(s, size) for s in names]) + 2 * SCH_PAD  # a long caption widens it
    caption = SCH_PITCH * size if any(names) else 0
    panel = caption + (y1 - y0) + 2 * SCH_PAD
    out = [_svg_open("schematic", ident, label, width, panel * len(sch.states))]
    for n, name in enumerate(names):
        dx, dy = SCH_PAD - x0, n * panel + SCH_PAD + caption - y0
        at = {node: (x + dx, y + dy) for node, (x, y) in local.items()}
        out.append(f'<g class="kd-sch-state" id="{ident}-s{n}" data-state="{n}">')
        if name:
            out.append(f'<text class="kd-sch-caption" x="{SCH_PAD}" y="{_num(n * panel + SCH_PAD + size)}" '
                       f'text-anchor="start" font-size="{size}">{_esc(name)}</text>')
        out.extend(_phone_state(sch, ident, n, sols[n], size, at, answers, mark)[0])
        out.append("</g>")
    out.append("</svg>")
    return "".join(out) + "\n"


def schematic_answers(sch: Schematic, answers: Sequence[str]) -> None:
    """Refuse an ``--answer`` that names no part with a solved reading (``all``: every solved value)."""
    if not answers:
        return
    if not sch.solve:
        raise ValueError("--answer holds back solved values; this file says solve = false")
    sols = solve_schematic(sch)
    reading = sorted({p["label"] for n, sol in enumerate(sols) for k, p in enumerate(sch.state_parts(n))
                      if p["label"] and (PART_KINDS[p["kind"]].reads or len(_part_lines(p, sol, k, sch.show)) > 1)})
    bad = [a for a in answers if a != "all" and a not in reading]
    if bad:
        raise ValueError(f"--answer {', '.join(bad)}: not a part with a solved reading; "
                         f"these have one: {', '.join(reading) or 'none'}")
    if not reading and "voltages" not in sch.show:
        raise ValueError("--answer all: nothing solved is drawn")


def schematic_html(sch: Schematic, ident: str, label: str, answers: Sequence[str] = (),
                   answer_for: str | None = None) -> str:
    """The values as a table; ``answers`` marks those parts' solved cells (``all``: node voltages too)."""
    solutions, mark = solve_schematic(sch), answer_attr(answer_for)
    cols = [c for c, s in (("current", "currents"), ("power", "powers"), ("charge", "charges")) if s in sch.show]
    head = ('<th scope="col">State</th><th scope="col">Part or node</th><th scope="col">Value</th>'
            + "".join(f'<th scope="col">{c.capitalize()}</th>' for c in cols))
    body = ""
    for n, (name, _) in enumerate(sch.states):
        sol = solutions[n] if solutions else None
        state = _esc(name or str(n))
        if sol is not None and "voltages" in sch.show:
            for node in _labelled_nodes(sch, n, sol):
                body += (f'<tr data-state="{n}" data-item="node {node}"><td>{state}</td><th scope="row">node {node}</th>'
                         f'<td{mark if "all" in answers else ""}>{si(sol.volts[node], "V")}</td>'
                         + "<td></td>" * len(cols) + "</tr>")
        for k, p in enumerate(sch.state_parts(n)):
            if p["kind"] == "wire":
                continue
            lines = _part_lines(p, sol, k, sch.show)
            held = mark if "all" in answers or p["label"] in answers else ""
            read = held if sol is not None and PART_KINDS[p["kind"]].reads else ""
            body += (f'<tr data-state="{n}" data-item="{p["label"]}"><td>{state}</td>'
                     f'<th scope="row">{p["label"]}, {p["kind"]}</th><td{read}>{_esc(lines["value"])}</td>'
                     + "".join(f"<td{held if c in lines else ''}>{_esc(lines.get(c, ''))}</td>" for c in cols)
                     + "</tr>")
    return (f'<table class="kd-table kd-sch-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>\n")


# --- plots: curves computed from an equation, never hand-drawn ---------------------------------------

PLOT_NOTE = "Drawn to explain; not a simulation run"
PLOT_SAMPLES, MAX_SAMPLES, MAX_SERIES, MAX_MARKS, MAX_RULES, MAX_PLOT_STATES, MAX_TICKS = 241, 2001, 6, 12, 6, 8, 20
PL_LEFT, PL_W, PL_H, PL_TOP, PL_BOTTOM, PL_CAPTION, PL_NOTE = 76, 400, 220, 30, 50, 24, 24
MAX_READS, MAX_READ_SAMPLES, READ_LABEL, PL_READ, READ_GAP = 4, 24, 8, 22, 40  # READ_GAP: at least x span / 40 apart
READ_SHOWN = {"0": "0", "1": "1", "not certain": "?"}  # what a read sample shows in its row
READ_KEY = "?: not certain"
PLOT_KEYS = {"x", "y", "samples", "series", "band", "hline", "vline", "mark", "read", "state"}
FIXED_SERIES_KEYS = {"name", "label", "model", "hidden"}  # what no [[state]] may change
RC_QUANTITIES = ("voltage", "current", "supply-energy", "stored-energy", "heat")


class PlotModel:
    """One kind of curve, evaluated in Python, never random.

    ``evaluate(p, x)`` is y at x for a series' parameters ``p``. ``inverse(p, y)``, optional, is the
    first x at which the curve reaches y; it raises ValueError when it never does. A ``[[mark]]`` at a
    y needs one. ``params`` maps each numeric key to its default: None when it is required, ``list``
    for a required list of numbers. ``choices`` maps a word-valued key to its allowed words, the first
    the default. ``check(p)`` refuses bad values with ValueError; ``jumps(p)`` lists each
    ``(x, y before, y after)`` where the curve jumps, so the drawing is upright there. ``uses`` names
    the keys whose value is a list of other series' names: ``check`` sees the names, ``evaluate`` and
    ``jumps`` see each named series resolved, a dict with its ``model`` and ``params``.
    """

    def __init__(self, evaluate: Callable[[Mapping, Fraction], object], params: Mapping[str, object],
                 inverse: Callable[[Mapping, Fraction], Fraction] | None = None,
                 choices: Mapping[str, Sequence[str]] | None = None, check: Callable[[Mapping], None] | None = None,
                 jumps: Callable[[Mapping], list[tuple]] | None = None, uses: Sequence[str] = ()):
        self.evaluate, self.params, self.inverse = evaluate, dict(params), inverse
        self.choices, self.check, self.jumps, self.uses = dict(choices or {}), check, jumps, tuple(uses)


def _rc_volts(p: Mapping, t: Fraction) -> float:
    """v = vf + (v0 - vf) e^(-(t - t0)/rc) from t0; v0 before it."""
    if t <= p["t0"]:
        return float(p["v0"])
    return float(p["vf"]) + float(p["v0"] - p["vf"]) * math.exp(-float(t - p["t0"]) / float(p["r"] * p["c"]))


def _rc(p: Mapping, t: Fraction) -> float:
    """The rc quantities from t0, the step: current i = (vf - v0)/r e^(-(t - t0)/rc), supply energy
    vf c (v - v0), stored energy c (v^2 - v0^2)/2, and heat, their difference."""
    v0, vf, c = float(p["v0"]), float(p["vf"]), float(p["c"])
    if p["quantity"] == "current":
        if t < p["t0"]:
            return 0.0
        return (vf - v0) / float(p["r"]) * math.exp(-float(t - p["t0"]) / float(p["r"] * p["c"]))
    v = _rc_volts(p, t)
    return {"voltage": v, "supply-energy": vf * c * (v - v0), "stored-energy": c * (v * v - v0 * v0) / 2,
            "heat": c * (v - v0) * (vf - (v + v0) / 2)}[p["quantity"]]


def _rc_inverse(p: Mapping, y: Fraction) -> Fraction:
    """t = t0 + rc ln((v0 - vf)/(v - vf)), after finding the voltage v at which the quantity is y."""
    q, target = p["quantity"], float(y)
    v0, vf, c, tau = float(p["v0"]), float(p["vf"]), float(p["c"]), float(p["r"] * p["c"])
    d = vf - v0
    if q == "current":
        i0 = d / float(p["r"])
        if not i0 or not 0 < target / i0 <= 1:
            raise ValueError("never reaches")
        return p["t0"] + Fraction(tau * math.log(i0 / target))
    if q == "voltage":
        v = target
    elif q == "supply-energy":
        if not vf:
            raise ValueError("never reaches")
        v = v0 + target / (vf * c)
    else:
        if q == "stored-energy":
            square = v0 * v0 + 2 * target / c
            roots = [] if square < 0 else [math.sqrt(square), -math.sqrt(square)]
        else:  # heat = c u (d - u/2), u = v - v0
            disc = d * d - 2 * target / c
            roots = [] if disc < 0 else [v0 + d - math.sqrt(disc), v0 + d + math.sqrt(disc)]
        roots = [r for r in roots if min(v0, vf) <= r <= max(v0, vf)]
        if not roots:
            raise ValueError("never reaches")
        v = min(roots, key=lambda r: abs(r - v0))  # the first one passed on the way from v0
    if v == v0:
        return p["t0"]
    if not d or not 0 < (v - v0) / d < 1:
        raise ValueError("never reaches")
    return p["t0"] + Fraction(tau * math.log(d / (vf - v)))


def _rc_check(p: Mapping) -> None:
    for key in ("r", "c"):
        if p[key] <= 0:
            raise ValueError(f"{key} must be above 0")


def _rc_jumps(p: Mapping) -> list[tuple]:
    i0 = float(p["vf"] - p["v0"]) / float(p["r"])
    return [(p["t0"], 0.0, i0)] if p["quantity"] == "current" and i0 else []


def _line_inverse(p: Mapping, y: Fraction) -> Fraction:
    if not p["slope"]:
        raise ValueError("never reaches")
    return (y - p["intercept"]) / p["slope"]


def _steps(p: Mapping, x: Fraction) -> Fraction:
    """The level of the last step at or before x; before the first step, its level."""
    return next((lv for at, lv in zip(reversed(p["at"]), reversed(p["level"])) if at <= x), p["level"][0])


def _steps_check(p: Mapping) -> None:
    if len(p["at"]) != len(p["level"]):
        raise ValueError("at and level are lists of the same length")
    if any(a >= b for a, b in zip(p["at"], p["at"][1:])):
        raise ValueError("at must rise")


# sin at whole twelfths of a turn where it is rational: exact there, so a read on a boundary is exact.
SINE_EXACT = {Fraction(k, 12): v for k, v in ((0, 0), (1, Fraction(1, 2)), (3, 1), (5, Fraction(1, 2)), (6, 0),
                                                (7, Fraction(-1, 2)), (9, -1), (11, Fraction(-1, 2)))}


def _sine(turns: Fraction) -> object:
    t = turns % 1
    return SINE_EXACT[t] if t in SINE_EXACT else math.sin(2 * math.pi * float(t))


def _sines(p: Mapping, x: Fraction) -> object:
    """offset + the sum of amplitude sin(360 x / period + phase), phase in degrees."""
    return p["offset"] + sum((a * _sine(x / period + phase / 360)
                              for a, period, phase in zip(p["amplitude"], p["period"], p["phase"])), Fraction(0))


def _sines_check(p: Mapping) -> None:
    if not len(p["amplitude"]) == len(p["period"]) == len(p["phase"]):
        raise ValueError("amplitude, period and phase are lists of the same length, one entry per term")
    if any(period <= 0 for period in p["period"]):
        raise ValueError("every period must be above 0")


def _sides(s: Mapping, x: Fraction) -> tuple[object, object]:
    """A resolved series' value just before and just after x: the same unless it jumps there."""
    model = PLOT_MODELS[s["model"]]
    for at, before, after in (model.jumps(s["params"]) if model.jumps else []):
        if at == x:
            return before, after
    v = model.evaluate(s["params"], x)
    return v, v


def _sum_check(p: Mapping) -> None:
    if len(p["of"]) != 2:
        raise ValueError("of names two series")


def _sum_jumps(p: Mapping) -> list[tuple]:
    """Where either series jumps, the sum jumps by their total change there."""
    out = []
    for x in sorted({j[0] for s in p["of"] if PLOT_MODELS[s["model"]].jumps
                     for j in PLOT_MODELS[s["model"]].jumps(s["params"])}):
        sides = [_sides(s, x) for s in p["of"]]
        before, after = sum((b for b, _ in sides), Fraction(0)), sum((a for _, a in sides), Fraction(0))
        if before != after:
            out.append((x, before, after))
    return out


PLOT_MODELS: dict[str, PlotModel] = {
    "rc": PlotModel(_rc, {"v0": Fraction(0), "vf": None, "r": None, "c": None, "t0": Fraction(0)}, _rc_inverse,
                    {"quantity": RC_QUANTITIES}, _rc_check, _rc_jumps),
    "line": PlotModel(lambda p, x: p["intercept"] + p["slope"] * x, {"slope": None, "intercept": Fraction(0)},
                      _line_inverse),
    "steps": PlotModel(_steps, {"at": list, "level": list}, check=_steps_check,
                       jumps=lambda p: [(a, p["level"][k - 1], p["level"][k]) for k, a in enumerate(p["at"])
                                        if k and p["level"][k - 1] != p["level"][k]]),
    "sines": PlotModel(_sines, {"offset": Fraction(0), "amplitude": list, "period": list, "phase": list},
                       check=_sines_check),
    "sum": PlotModel(lambda p, x: sum((PLOT_MODELS[s["model"]].evaluate(s["params"], x) for s in p["of"]), Fraction(0)),
                     {}, check=_sum_check, jumps=_sum_jumps, uses=("of",)),
}


def _plot_exact(value: object, what: str) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise ValueError(f"{what} must be a number; got {value!r}")
    return Fraction(value)


def series_params(model: str, given: Mapping, who: str) -> dict:
    """A series' parameters, checked, with the model's defaults filled in."""
    m = PLOT_MODELS[model]
    unknown = set(given) - set(m.params) - set(m.choices) - set(m.uses)
    if unknown:
        raise ValueError(f"{who}: unknown key {', '.join(sorted(unknown))}")
    p: dict = {}
    for key in m.uses:
        names = given.get(key)
        if key not in given:
            raise ValueError(f"{who}: {model} needs {key}")
        if not isinstance(names, list) or not names or not all(isinstance(v, str) for v in names):
            raise ValueError(f"{who}: {key} is a list of series names")
        p[key] = list(names)
    for key, default in m.params.items():
        if key not in given:
            if default is None or default is list:
                raise ValueError(f"{who}: {model} needs {key}")
            p[key] = default
        elif default is list:
            if not isinstance(given[key], list) or not given[key]:
                raise ValueError(f"{who}: {key} is a list of numbers")
            p[key] = [_plot_exact(v, f"{who}: {key}") for v in given[key]]
        else:
            p[key] = _plot_exact(given[key], f"{who}: {key}")
    for key, allowed in m.choices.items():
        p[key] = given.get(key, allowed[0])
        if p[key] not in allowed:
            raise ValueError(f"{who}: {key} is one of {', '.join(allowed)}")
    if m.check:
        try:
            m.check(p)
        except ValueError as exc:
            raise ValueError(f"{who}: {exc}") from None
    return p


class Plot:
    """A checked plot: two axes, series of a model each, bands, lines, marks and stored states."""

    def __init__(self, x: dict, y: dict, series: list[dict], bands: list[dict], hlines: list[dict],
                 vlines: list[dict], marks: list[dict], states: list[tuple[str, dict]], samples: int,
                 reads: list[dict] | None = None):
        self.x, self.y, self.series, self.bands, self.hlines = x, y, series, bands, hlines
        self.vlines, self.marks, self.states, self.samples = vlines, marks, states, samples
        self.reads = reads or []


def _plot_axis(spec: Mapping, name: str) -> dict:
    what = f"the {name} axis"
    table = spec.get(name)
    if not isinstance(table, dict):
        raise ValueError(f"give {what}: [{name}] with quantity, unit, min, max and tick")
    if set(table) != {"quantity", "unit", "min", "max", "tick"}:
        raise ValueError(f"{what} is quantity, unit, min, max and tick")
    if not all(isinstance(table[k], str) and table[k].strip() for k in ("quantity", "unit")):
        raise ValueError(f"{what}: quantity and unit are words, such as time and s")
    lo, hi, tick = (_plot_exact(table[k], f"{what}: {k}") for k in ("min", "max", "tick"))
    if hi <= lo:
        raise ValueError(f"{what}: max must be above min")
    if tick <= 0 or ((hi - lo) / tick).denominator != 1:
        raise ValueError(f"{what}: tick must divide max - min")
    if (hi - lo) / tick > MAX_TICKS:
        raise ValueError(f"{what}: at most {MAX_TICKS} ticks")
    return {"quantity": table["quantity"], "unit": table["unit"], "min": lo, "max": hi, "tick": tick}


def _plot_label(item: Mapping, what: str) -> str:
    label = item.get("label")
    if not isinstance(label, str) or not 1 <= len(label) <= OVERLAY_LABEL or label != label.strip():
        raise ValueError(f"{what}: give a label of 1 to {OVERLAY_LABEL} characters")
    return label


def _plot_items(spec: Mapping, key: str, keys: set[str], most: int) -> list[dict]:
    items = spec.get(key, [])
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        raise ValueError(f"[[{key}]] entries are tables")
    if len(items) > most:
        raise ValueError(f"at most {most} [[{key}]] entries")
    for k, item in enumerate(items):
        unknown = set(item) - keys
        if unknown:
            raise ValueError(f"{key} {k}: unknown key {', '.join(sorted(unknown))}")
    return items


def _inside(plot_axis: dict, value: Fraction) -> bool:
    return plot_axis["min"] <= value <= plot_axis["max"]


def load_plot(spec: Mapping) -> Plot:
    """Check a plot given as data (knowledge-src/README.md, "Plots") and return it."""
    unknown = set(spec) - PLOT_KEYS
    if unknown:
        raise ValueError(f"unknown key {', '.join(sorted(unknown))}")
    x, y = _plot_axis(spec, "x"), _plot_axis(spec, "y")
    samples = spec.get("samples", PLOT_SAMPLES)
    if isinstance(samples, bool) or not isinstance(samples, int) or not 2 <= samples <= MAX_SAMPLES:
        raise ValueError(f"samples is a whole number from 2 to {MAX_SAMPLES}")
    series = []
    for k, item in enumerate(spec.get("series", [])):
        name = item.get("name") if isinstance(item, dict) else None
        if not isinstance(name, str) or not NAME.match(name):
            raise ValueError(f"series {k}: give a name of letters, digits and _")
        if name in (s["name"] for s in series):
            raise ValueError(f"two series named {name}")
        model = item.get("model")
        if model not in PLOT_MODELS:
            raise ValueError(f"{name}: unknown model {model!r}; known: {', '.join(sorted(PLOT_MODELS))}")
        label = _plot_label(item, name) if "label" in item else name
        hidden = item.get("hidden", False)
        if not isinstance(hidden, bool):
            raise ValueError(f"{name}: hidden is true or false")
        series.append({"name": name, "label": label, "model": model, "hidden": hidden,
                       "given": {k2: v for k2, v in item.items() if k2 not in FIXED_SERIES_KEYS}})
    if not 1 <= len(series) <= MAX_SERIES:
        raise ValueError(f"give 1 to {MAX_SERIES} [[series]]")
    if all(s["hidden"] for s in series):
        raise ValueError("every series is hidden: draw at least one")
    by_name = {s["name"]: s for s in series}
    hlines = _plot_items(spec, "hline", {"y", "label"}, MAX_RULES)
    vlines = _plot_items(spec, "vline", {"x", "label"}, MAX_RULES)
    for items, axis, key in ((hlines, y, "y"), (vlines, x, "x")):
        for item in items:
            label = _plot_label(item, f"{'h' if key == 'y' else 'v'}line")
            item[key] = _plot_exact(item.get(key), f"{label}: {key}")
            if not _inside(axis, item[key]):
                raise ValueError(f"{label}: {key} = {si(item[key], axis['unit'])} is outside the {key} axis")
    bands = _plot_items(spec, "band", {"x", "y", "label"}, MAX_RULES)
    for item in bands:
        label = _plot_label(item, "band")
        key = "x" if "x" in item else "y"
        span = item.get(key)
        axis = x if key == "x" else y
        if (("x" in item) == ("y" in item) or not isinstance(span, list) or len(span) != 2
                or _plot_exact(span[0], label) >= _plot_exact(span[1], label)):
            raise ValueError(f"{label}: give {key} as [from, to], from below to")
        item[key] = [Fraction(span[0]), Fraction(span[1])]
        if not all(_inside(axis, v) for v in item[key]):
            raise ValueError(f"{label}: {key} runs outside the {key} axis")
    marks = _plot_items(spec, "mark", {"series", "x", "y", "label"}, MAX_MARKS)
    for item in marks:
        label = _plot_label(item, "mark")
        if ("x" in item) == ("y" in item):
            raise ValueError(f"{label}: give x or y, not both")
        if item.get("series") not in by_name:
            raise ValueError(f"{label}: no series named {item.get('series')}")
        if by_name[item["series"]]["hidden"]:
            raise ValueError(f"{label}: {item['series']} is hidden; mark or read a drawn series")
        key = "x" if "x" in item else "y"
        item[key] = _plot_exact(item[key], f"{label}: {key}")
        axis = x if key == "x" else y
        if not _inside(axis, item[key]):
            raise ValueError(f"{label}: {key} = {si(item[key], axis['unit'])} is outside the {key} axis")
        model = by_name[item["series"]]["model"]
        if key == "y" and PLOT_MODELS[model].inverse is None:
            raise ValueError(f"{label}: {model} has no inverse, so it cannot solve for a y; give x")
    reads = _plot_reads(spec, x, by_name)
    states = []
    for n, entry in enumerate(spec.get("state", [{}]) or [{}]):
        sets = entry.get("set", {}) if isinstance(entry, dict) else None
        if (not isinstance(sets, dict) or set(entry) - {"name", "set"} or not isinstance(entry.get("name", ""), str)
                or not all(isinstance(v, dict) for v in sets.values())):
            raise ValueError(f"state {n} is name (its caption) and set (series names to tables of values)")
        for name, values in sets.items():
            if name not in by_name:
                raise ValueError(f"state {n} sets {name}, which is not a series")
            fixed = set(values) & FIXED_SERIES_KEYS
            if fixed:
                raise ValueError(f"state {n}: {name}'s {', '.join(sorted(fixed))} cannot change; "
                                 "a different curve is its own series")
        states.append((entry.get("name", ""), sets))
    if len(states) > MAX_PLOT_STATES:
        raise ValueError(f"at most {MAX_PLOT_STATES} states")
    plot = Plot(x, y, series, bands, hlines, vlines, marks, states, samples, reads)
    for n in range(len(states)):  # every state is worked out once here, so errors come early
        for s in plot_series(plot, n):
            if not s["hidden"]:
                plot_curve(plot, s)
        plot_marks(plot, n)
    return plot


def _plot_reads(spec: Mapping, x: dict, by_name: Mapping[str, dict]) -> list[dict]:
    """The [[read]] entries, checked: a drawn series, line or vil and vih, and rising x samples far
    enough apart that their values, one row under the plot, never overlap."""
    reads = _plot_items(spec, "read", {"series", "label", "x", "line", "vil", "vih"}, MAX_READS)
    for item in reads:
        label = _plot_label(item, "read")
        if len(label) > READ_LABEL:
            raise ValueError(f"{label}: a read's label is at most {READ_LABEL} characters (it heads a row)")
        if item.get("series") not in by_name:
            raise ValueError(f"{label}: no series named {item.get('series')}")
        if by_name[item["series"]]["hidden"]:
            raise ValueError(f"{label}: {item['series']} is hidden; mark or read a drawn series")
        levels = set(item) & {"line", "vil", "vih"}
        if levels not in ({"line"}, {"vil", "vih"}):
            raise ValueError(f"{label}: give line, or vil and vih")
        for key in sorted(levels):
            item[key] = _plot_exact(item[key], f"{label}: {key}")
        if "vil" in item and item["vil"] >= item["vih"]:
            raise ValueError(f"{label}: vil must be below vih")
        xs = item.get("x")
        if not isinstance(xs, list) or not 1 <= len(xs) <= MAX_READ_SAMPLES:
            raise ValueError(f"{label}: x is a list of 1 to {MAX_READ_SAMPLES} numbers")
        item["x"] = [_plot_exact(v, f"{label}: x") for v in xs]
        for v in item["x"]:
            if not _inside(x, v):
                raise ValueError(f"{label}: x = {si(v, x['unit'])} is outside the x axis")
        gap = (x["max"] - x["min"]) / READ_GAP
        for a, b in zip(item["x"], item["x"][1:]):
            if b <= a:
                raise ValueError(f"{label}: x must rise")
            if b - a < gap:
                raise ValueError(f"{label}: samples at least {si(gap, x['unit'])} apart, so their values do not overlap")
    return reads


def plot_from_toml(text: str) -> Plot:
    import tomllib

    return load_plot(tomllib.loads(text, parse_float=Fraction))


def plot_series(plot: Plot, n: int) -> list[dict]:
    """The series in state ``n``: name, label, model and checked parameters, that state's values over
    the file's."""
    sets = plot.states[n][1]
    out = {s["name"]: {"name": s["name"], "label": s["label"], "model": s["model"], "hidden": s["hidden"],
                       "params": series_params(s["model"], {**s["given"], **sets.get(s["name"], {})}, s["name"])}
           for s in plot.series}
    done: set[str] = set()

    def resolve(name: str, chain: tuple[str, ...]) -> dict:
        """Replace the names under a model's ``uses`` keys by the series they name, resolved too."""
        s = out[name]
        if name not in done:
            for key in PLOT_MODELS[s["model"]].uses:
                named = []
                for other in s["params"][key]:
                    if other not in out:
                        raise ValueError(f"{name}: no series named {other}")
                    if other in chain:
                        raise ValueError(f"{name}: {key} goes round in a circle through {other}")
                    named.append(resolve(other, chain + (other,)))
                s["params"][key] = named
            done.add(name)
        return s

    return [resolve(name, (name,)) for name in out]


def plot_curve(plot: Plot, s: Mapping) -> list[tuple[Fraction, object]]:
    """``plot.samples`` evenly spaced points from x min to x max, plus two points at each jump (the
    sample there gives way to them), checked to stay on the y axis."""
    model, p = PLOT_MODELS[s["model"]], s["params"]
    lo, hi = plot.x["min"], plot.x["max"]
    jumps = [j for j in (model.jumps(p) if model.jumps else []) if lo < j[0] <= hi]
    at_jump = {j[0] for j in jumps}
    pts = [(x, 0, model.evaluate(p, x)) for x in (lo + (hi - lo) * k / (plot.samples - 1) for k in range(plot.samples))
           if x not in at_jump]
    pts += [(x, 0, before) for x, before, _ in jumps] + [(x, 1, after) for x, _, after in jumps]
    out = [(x, v) for x, _, v in sorted(pts, key=lambda e: (e[0], e[1]))]
    bottom, top = plot.y["min"], plot.y["max"]
    slack = float(top - bottom) * 1e-9
    for x, v in out:
        if not float(bottom) - slack <= float(v) <= float(top) + slack:
            raise ValueError(f"{s['name']} leaves the y axis ({si(bottom, plot.y['unit'])} to "
                             f"{si(top, plot.y['unit'])}) near x = {si(x, plot.x['unit'])}")
    return out


def plot_marks(plot: Plot, n: int) -> list[tuple[dict, object, object]]:
    """Each mark in state ``n`` with its x and y: an x given is evaluated, a y given is solved for."""
    by_name = {s["name"]: s for s in plot_series(plot, n)}
    out = []
    for m in plot.marks:
        s = by_name[m["series"]]
        model = PLOT_MODELS[s["model"]]
        if "x" in m:
            out.append((m, m["x"], model.evaluate(s["params"], m["x"])))
            continue
        try:
            x = model.inverse(s["params"], m["y"])  # type: ignore[misc]
        except ValueError:
            raise ValueError(f"{m['label']}: {s['model']} never reaches {si(m['y'], plot.y['unit'])}"
                             + (f" in state {n}" if n else "")) from None
        if not _inside(plot.x, Fraction(x)):
            raise ValueError(f"{m['label']}: solves to x = {si(Fraction(x), plot.x['unit'])}, outside the x axis"
                             + (f" in state {n}" if n else ""))
        out.append((m, x, m["y"]))
    return out


def read_level(value: object, item: Mapping) -> str:
    """How a receiver reads ``value``: with one line, 1 at or above it, else 0; with VIL and VIH,
    0 at or below VIL, 1 at or above VIH, and between them "not certain". Compared exactly."""
    v = Fraction(value)  # type: ignore[arg-type]
    if "line" in item:
        return "1" if v >= item["line"] else "0"
    return "0" if v <= item["vil"] else "1" if v >= item["vih"] else "not certain"


def plot_reads(plot: Plot, n: int) -> list[tuple[dict, list[tuple[Fraction, object, str]]]]:
    """Each [[read]] in state ``n`` with its samples: x, the curve's value there and how it is read."""
    by_name = {s["name"]: s for s in plot_series(plot, n)}
    out = []
    for item in plot.reads:
        s = by_name[item["series"]]
        values = [(x, PLOT_MODELS[s["model"]].evaluate(s["params"], x)) for x in item["x"]]
        out.append((item, [(x, v, read_level(v, item)) for x, v in values]))
    return out


def _plot_words(label: str) -> str:
    return f"{label.rstrip('.')}. {PLOT_NOTE}."


class _Room:
    """Where labels may go in one panel: inside ``bounds``, clear of what is already ``taken``."""

    def __init__(self, bounds: tuple[float, float, float, float]):
        self.bounds, self.taken = bounds, []

    def block(self, x0: float, y0: float, x1: float, y1: float) -> None:
        self.taken.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))

    def trace(self, pts: Sequence[tuple[float, float]]) -> None:
        """Block a drawn line, every 3 units along it."""
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            steps = max(1, math.ceil(math.hypot(xb - xa, yb - ya) / 3))
            for j in range(steps + 1):
                x, y = xa + (xb - xa) * j / steps, ya + (yb - ya) * j / steps
                self.block(x - 1, y - 1, x + 1, y + 1)

    def place(self, text: str, candidates: Sequence[tuple[float, float, str]]) -> tuple[float, float, str]:
        """The first candidate (x, baseline y, anchor), slid sideways into the bounds when it sticks out,
        whose box is clear; when none is, the one crossing the fewest things."""
        w = CHAR_W * len(text)
        x0, y0, x1, y1 = self.bounds
        best: tuple[int, tuple[float, float, str], tuple[float, float, float, float]] | None = None
        for x, y, anchor in candidates:
            start = x - w if anchor == "end" else x
            x += max(0.0, x0 - start) - max(0.0, start + w - x1)
            box = (x - w if anchor == "end" else x, y - 10, x if anchor == "end" else x + w, y + 3)
            if box[1] < y0 or box[3] > y1:
                continue
            hits = sum(box[0] < t[2] and t[0] < box[2] and box[1] < t[3] and t[1] < box[3] for t in self.taken)
            if best is None or hits < best[0]:
                best = (hits, (x, y, anchor), box)
            if not hits:
                break
        if best is None:
            x, y, anchor = candidates[0]
            best = (0, candidates[0], (x - w if anchor == "end" else x, y - 10, x if anchor == "end" else x + w, y + 3))
        self.taken.append(best[2])
        return best[1]


def plot_svg(plot: Plot, ident: str, label: str) -> str:
    xu, yu = plot.x["unit"], plot.y["unit"]
    longest = max(len(s["label"]) for s in plot.series if not s["hidden"])
    right = max(30.0, 14 + CHAR_W * longest)
    width = PL_LEFT + PL_W + right
    caption = PL_CAPTION if any(name for name, _ in plot.states) else 0
    rows = PL_READ * len(plot.reads)  # one row of read values per [[read]], between the axis and its ticks
    panel = caption + PL_TOP + PL_H + PL_BOTTOM + rows
    height = panel * len(plot.states) + PL_NOTE
    left, end = PL_LEFT, PL_LEFT + PL_W
    xlo, xspan = float(plot.x["min"]), float(plot.x["max"] - plot.x["min"])
    ylo, yspan = float(plot.y["min"]), float(plot.y["max"] - plot.y["min"])

    def px(x: object) -> float:
        return left + (float(x) - xlo) / xspan * PL_W  # type: ignore[arg-type]

    out = [_svg_open("plot", ident, _plot_words(label), width, height)]
    for n, (name, _) in enumerate(plot.states):
        top = n * panel + caption + PL_TOP
        bottom = top + PL_H

        def py(y: object) -> float:
            return bottom - (float(y) - ylo) / yspan * PL_H  # type: ignore[arg-type]

        room = _Room((left + 2, top - 22, width - 2, bottom - 2))
        body = [f'<g class="kd-pl-state" id="{ident}-s{n}" data-state="{n}">']
        if name:
            body.append(_text(4, n * panel + 16, "kd-pl-caption", name, "start"))
        body.append(_text(4, top - 12, "kd-pl-title", plot.y["quantity"], "start"))
        body.append(_text(left + PL_W / 2, bottom + 40 + rows, "kd-pl-title", plot.x["quantity"]))
        ticks = []
        for axis, along in ((plot.x, True), (plot.y, False)):
            for k in range(int((axis["max"] - axis["min"]) / axis["tick"]) + 1):
                v = axis["min"] + k * axis["tick"]
                if along:
                    ticks.append(f"M{_num(px(v))} {_num(bottom)}v5")
                    body.append(_text(px(v), bottom + 18 + rows, "kd-pl-tick", si(v, axis["unit"])))
                else:
                    ticks.append(f"M{_num(left)} {_num(py(v))}h-5")
                    body.append(_text(left - 8, py(v) + 4, "kd-pl-tick", si(v, axis["unit"]), "end"))
        body.append(f'<path class="kd-tick" d="{"".join(ticks)}"/>')
        body.append(f'<path class="kd-pl-axis" d="M{_num(left)} {_num(top)}V{_num(bottom)}H{_num(end)}"/>')
        series = [s for s in plot_series(plot, n) if not s["hidden"]]
        curves = [[(px(x), py(v)) for x, v in plot_curve(plot, s)] for s in series]
        for pts in curves:
            room.trace(pts)
        marks = plot_marks(plot, n)
        for _, mx, my in marks:
            room.trace([(px(mx), bottom), (px(mx), py(my)), (left, py(my))])
        got = plot_reads(plot, n)
        for _, samples in got:
            for sx, sv, _ in samples:
                room.trace([(px(sx), bottom), (px(sx), py(sv))])
                room.block(px(sx) - 4, py(sv) - 4, px(sx) + 4, py(sv) + 4)
        for item in plot.hlines:
            room.trace([(left, py(item["y"])), (end, py(item["y"]))])
        for item in plot.vlines:
            room.trace([(px(item["x"]), top), (px(item["x"]), bottom)])
        for item in plot.bands:
            xa, xb = (px(item["x"][0]), px(item["x"][1])) if "x" in item else (left, end)
            ya, yb = (py(item["y"][1]), py(item["y"][0])) if "y" in item else (top, bottom)
            room.trace([(xa, ya), (xb, ya), (xb, yb), (xa, yb), (xa, ya)])
        # Series names at the right end of their curves, pushed apart so none overlap.
        ends = sorted(range(len(series)), key=lambda j: curves[j][-1][1])
        name_y: dict[int, float] = {}
        for j in ends:
            name_y[j] = max(curves[j][-1][1] + 4, max(name_y.values(), default=-1e9) + 14)
        for j, y in name_y.items():
            room.block(end + 6, y - 10, end + 6 + CHAR_W * len(series[j]["label"]), y + 3)
        for item in plot.bands:
            if "x" in item:
                xa, xb, ya, yb = px(item["x"][0]), px(item["x"][1]), top, bottom
                spot = [(xa + 5, top + 14, "start"), (xa + 5, bottom - 6, "start"), (xb - 5, top + 14, "end")]
                lo_hi = f'data-axis="x" data-from="{si(item["x"][0], xu)}" data-to="{si(item["x"][1], xu)}"'
            else:
                xa, xb, ya, yb = left, end, py(item["y"][1]), py(item["y"][0])
                spot = [(left + 6, ya + 14, "start"), (end - 4, ya + 14, "end"), (left + 6, yb - 6, "start")]
                lo_hi = f'data-axis="y" data-from="{si(item["y"][0], yu)}" data-to="{si(item["y"][1], yu)}"'
            tx, ty, anchor = room.place(item["label"], spot)
            body.append(f'<g class="kd-pl-band" {lo_hi}><rect class="kd-pl-area" x="{_num(xa)}" y="{_num(ya)}" '
                        f'width="{_num(xb - xa)}" height="{_num(yb - ya)}"/>'
                        f'{_text(tx, ty, "kd-pl-ann", item["label"], anchor)}</g>')
        for item in plot.hlines:
            y, words = py(item["y"]), f'{item["label"]}, {si(item["y"], yu)}'
            tx, ty, anchor = room.place(words, [(end - 4, y - 5, "end"), (end - 4, y + 15, "end"),
                                                (left + 6, y - 5, "start"), (left + 6, y + 15, "start")])
            body.append(f'<g class="kd-pl-hline" data-y="{si(item["y"], yu)}"><path class="kd-pl-rule" '
                        f'd="M{_num(left)} {_num(y)}H{_num(end)}"/>{_text(tx, ty, "kd-pl-ann", words, anchor)}</g>')
        for item in plot.vlines:
            x, words = px(item["x"]), f'{item["label"]}, {si(item["x"], xu)}'
            tx, ty, anchor = room.place(words, [(x + 5, top + 14, "start"), (x - 5, top + 14, "end"),
                                                (x + 5, bottom - 6, "start"), (x - 5, bottom - 6, "end")])
            body.append(f'<g class="kd-pl-vline" data-x="{si(item["x"], xu)}"><path class="kd-pl-rule" '
                        f'd="M{_num(x)} {_num(top)}V{_num(bottom)}"/>{_text(tx, ty, "kd-pl-ann", words, anchor)}</g>')
        for j, (s, pts) in enumerate(zip(series, curves)):
            body.append(f'<g class="kd-pl-series" data-series="{s["name"]}" data-model="{s["model"]}">'
                        '<polyline class="kd-pl-curve" points="'
                        + " ".join(f"{_num(x)},{_num(y)}" for x, y in pts) + '"/>'
                        + _text(end + 6, name_y[j], "kd-pl-name", s["label"], "start") + "</g>")
        by_name = {s["name"]: s for s in series}
        for k, (m, mx, my) in enumerate(marks):
            x, y = px(mx), py(my)
            s = by_name[m["series"]]
            ahead = PLOT_MODELS[s["model"]].evaluate(s["params"], Fraction(mx) + plot.x["tick"] / 100)
            rising = py(ahead) < y - 0.01
            words = f'{m["label"]}: {si(my, yu)}' if "x" in m else f'{m["label"]}: {si(Fraction(mx), xu)}'
            below, above = [(x + 8, y + 16, "start"), (x - 8, y - 8, "end")], [(x + 8, y - 8, "start"), (x - 8, y + 16, "end")]
            more = [(x + 8, y + 30, "start"), (x - 8, y - 22, "end"), (x + 8, y - 22, "start"), (x - 8, y + 30, "end")]
            tx, ty, anchor = room.place(words, (below + above if rising else above + below) + more)
            body.append(f'<g class="kd-pl-mark" id="{ident}-s{n}-m{k}" data-series="{m["series"]}" '
                        f'data-label="{_esc(m["label"])}" data-at="{si(Fraction(mx), xu)}" data-value="{si(my, yu)}">'
                        f'<path class="kd-pl-guide" d="M{_num(x)} {_num(bottom)}V{_num(y)}H{_num(left)}"/>'
                        f'<circle class="kd-dot" cx="{_num(x)}" cy="{_num(y)}" r="3.5"/>'
                        f'{_text(tx, ty, "kd-pl-ann", words, anchor)}</g>')
        for k, (item, samples) in enumerate(got):
            row = bottom + PL_READ * (k + 1)
            levels = (f'data-line="{si(item["line"], yu)}"' if "line" in item
                      else f'data-vil="{si(item["vil"], yu)}" data-vih="{si(item["vih"], yu)}"')
            body.append(f'<g class="kd-pl-read" id="{ident}-s{n}-r{k}" data-series="{item["series"]}" '
                        f'data-label="{_esc(item["label"])}" {levels}>'
                        + _text(left - 8, row, "kd-pl-title", item["label"], "end"))
            for sx, sv, word in samples:
                x, y = px(sx), py(sv)
                body.append(f'<g class="kd-pl-sample" data-at="{si(sx, xu)}" data-value="{si(Fraction(sv), yu)}" '  # type: ignore[arg-type]
                            f'data-read="{word}"><path class="kd-pl-guide" d="M{_num(x)} {_num(bottom)}V{_num(y)}"/>'
                            f'<circle class="kd-dot" cx="{_num(x)}" cy="{_num(y)}" r="3.5"/>'
                            f'{_text(x, row, "kd-pl-bit", READ_SHOWN[word])}</g>')
            body.append("</g>")
        body.append("</g>")
        out.extend(body)
    out.append(_text(4, height - 8, "kd-note", PLOT_NOTE, "start"))
    if any("vil" in item for item in plot.reads):
        out.append(_text(width - 4, height - 8, "kd-note", READ_KEY, "end"))
    out.append("</svg>")
    return "".join(out) + "\n"


def plot_html(plot: Plot, ident: str, label: str) -> str:
    xu, yu = plot.x["unit"], plot.y["unit"]
    head = (f'<th scope="col">State</th><th scope="col">Series</th>'
            f'<th scope="col">{"Mark or sample" if plot.reads else "Mark"}</th>'
            f'<th scope="col">{_esc(plot.x["quantity"])}</th><th scope="col">{_esc(plot.y["quantity"])}</th>'
            + ('<th scope="col">read</th>' if plot.reads else ""))
    body = ""
    for n, (name, _) in enumerate(plot.states):
        labels = {s["name"]: s["label"] for s in plot.series}
        for k, (m, x, y) in enumerate(plot_marks(plot, n)):
            body += (f'<tr data-state="{n}" data-mark="{k}"><td>{_esc(name or str(n))}</td>'
                     f'<td>{_esc(labels[m["series"]])}</td><th scope="row">{_esc(m["label"])}</th>'
                     f'<td>{si(Fraction(x), xu)}</td><td>{si(Fraction(y), yu)}</td>'
                     + ("<td></td>" if plot.reads else "") + "</tr>")
        for k, (item, samples) in enumerate(plot_reads(plot, n)):
            for j, (x, v, word) in enumerate(samples):
                body += (f'<tr data-state="{n}" data-read="{k}" data-sample="{j}"><td>{_esc(name or str(n))}</td>'
                         f'<td>{_esc(labels[item["series"]])}</td><th scope="row">{_esc(item["label"])} {j + 1}</th>'
                         f'<td>{si(x, xu)}</td><td>{si(Fraction(v), yu)}</td><td>{word}</td></tr>')  # type: ignore[arg-type]
    return (f'<table class="kd-table kd-pl-table" id="{ident}-table"><caption>{_esc(_plot_words(label))}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>\n")


# --- the event queue of one time step ---------------------------------------------------------------

class Region:
    """One region of a time step, a box of the event-queue drawing. ``EQ_REGIONS`` maps the steps
    file's ``region`` to it, so a new region (the inactive region of ``#0``) is one new entry and no
    change to the code that checks or draws a step. ``rank`` orders the regions within one pass;
    ``last`` marks the region that ends the step: exactly one event, the last one."""
    def __init__(self, title: str, rank: int, last: bool = False):
        self.title, self.rank, self.last = title, rank, last


EQ_REGIONS = {"active": Region("Active region", 0), "nba": Region("NBA region", 1),
              "end": Region("End of step", 2, last=True)}
MAX_EVENTS = 12
MAX_EVENT_TEXT = 60
_EVENT_KEYS = {"region", "pass", "text", "log"}
_STAMP = re.compile(r"(\d+) ?(fs|ps|ns|us|ms|s)\b")
_VALUE = re.compile(r"(?<![A-Za-z0-9_])([A-Za-z_][A-Za-z0-9_]*)=([A-Za-z0-9_']+)")


class Event:
    """One checked event: its region, pass (delta cycle, from 1), words, and the log line it names
    with that line's index among the step's log lines (None when it names none)."""
    def __init__(self, region: str, pass_: int, text: str, log: str | None, line: int | None):
        self.region, self.pass_, self.text, self.log, self.line = region, pass_, text, log, line


class EventQueue:
    """One time step: its time and the log lines printed at it (both read from the log), and the
    events in the order shown."""
    def __init__(self, time: str, lines: list[str], events: list[Event]):
        self.time, self.lines, self.events = time, lines, events


def _stamp(line: str) -> str | None:
    match = _STAMP.match(line)
    return f"{match.group(1)} {match.group(2)}" if match else None


def _events(spec: Mapping) -> list[tuple[str, int, str, str | None]]:
    """The steps file's events, each with its own keys checked, then the order of regions and passes."""
    if set(spec) - {"event"}:
        raise ValueError(f"the steps file holds only [[event]] entries, not {sorted(set(spec) - {'event'})}")
    entries = spec.get("event", [])
    if not isinstance(entries, list) or not 1 <= len(entries) <= MAX_EVENTS:
        raise ValueError(f"give 1 to {MAX_EVENTS} events as [[event]] entries")
    events = []
    for k, e in enumerate(entries, start=1):
        if not isinstance(e, dict):
            raise ValueError(f"event {k}: an [[event]] table")
        if set(e) - _EVENT_KEYS:
            raise ValueError(f"event {k}: unknown key {sorted(set(e) - _EVENT_KEYS)[0]!r}; "
                             f"keys are {', '.join(sorted(_EVENT_KEYS))}")
        if e.get("region") not in EQ_REGIONS:
            raise ValueError(f"event {k}: region is one of {', '.join(EQ_REGIONS)}")
        p = e.get("pass")
        if not isinstance(p, int) or isinstance(p, bool) or p < 1:
            raise ValueError(f"event {k}: pass is a whole number from 1 (the delta cycle)")
        text, log = e.get("text"), e.get("log")
        if not isinstance(text, str) or not 1 <= len(text.strip()) <= MAX_EVENT_TEXT or not text.isprintable():
            raise ValueError(f"event {k}: text of 1 to {MAX_EVENT_TEXT} characters")
        if log is not None and (not isinstance(log, str) or not log.strip()):
            raise ValueError(f"event {k}: log is one line the bench printed")
        events.append((e["region"], p, text.strip(), log.rstrip() if log is not None else None))
    for k, (region, p, _, _) in enumerate(events, start=1):
        if k == 1:
            if p != 1:
                raise ValueError("event 1: the first event is pass 1")
            continue
        before, q = events[k - 2][0], events[k - 2][1]
        if EQ_REGIONS[before].last:
            raise ValueError(f"event {k}: {before} comes last, once")
        if p < q:
            raise ValueError(f"event {k}: pass never decreases (pass {p} after pass {q})")
        if p > q + 1:
            raise ValueError(f"event {k}: pass goes up by one at a time (pass {p} after pass {q})")
        if p == q and EQ_REGIONS[region].rank < EQ_REGIONS[before].rank:
            raise ValueError(f"event {k}: {region} comes before {before} within a pass")
    for name, region in EQ_REGIONS.items():
        if region.last and sum(e[0] == name for e in events) != 1:
            raise ValueError(f"{name} comes last, once: give exactly one {name} event, the last")
    return events


def load_event_queue(spec: Mapping, log_text: str) -> EventQueue:
    """Check a steps file (see knowledge-src/README.md) against a recorded run's log and return the step.

    The time is read from the log: every ``log`` line starts with the same time stamp, and the lines,
    in order, are a subsequence of the log's lines at that stamp. Each ``NAME=VALUE`` in an event's
    words must be the value the log prints next for NAME (from the event's own log line, or else
    from the line after the last one named before it); no other number may appear in the words.
    """
    events = _events(spec)
    stamps = [(k, _stamp(log), log) for k, (_, _, _, log) in enumerate(events, start=1) if log is not None]
    if not stamps:
        raise ValueError("at least one event needs a log line: the time step is read from the log")
    for k, stamp, log in stamps:
        if stamp is None:
            raise ValueError(f"event {k}: log line {log!r} starts with no time stamp (such as '10 ns')")
    time = stamps[0][1]
    lines = [line.rstrip() for line in log_text.splitlines() if _stamp(line) == time]
    checked, after = [], 0
    for k, (region, p, text, log) in enumerate(events, start=1):
        line = None
        if log is not None:
            if _stamp(log) != time:
                raise ValueError(f"event {k}: log line {log!r} is at {_stamp(log)}, but the steps are one "
                                 f"time step, {time}")
            if log in lines[after:]:
                line = lines.index(log, after)
                after = line + 1
            elif log in lines:
                raise ValueError(f"event {k}: log line {log!r} is out of the log's order")
            else:
                raise ValueError(f"event {k}: log line {log!r} is not in the log at {time}")
        rest = _VALUE.sub("", text)
        if re.search(r"\d", rest):
            raise ValueError(f"event {k}: {text!r} has a value outside NAME=VALUE; write values as NAME=VALUE "
                             "so they are checked against the log")
        start = after if line is None else line
        for name, value in _VALUE.findall(text):
            pattern = re.compile(rf"(?<![A-Za-z0-9_]){re.escape(name)}=([A-Za-z0-9_']+)")
            printed = next((m.group(1) for m in map(pattern.search, lines[start:]) if m), None)
            if printed is None:
                raise ValueError(f"event {k}: {name}={value}, but no log line at {time} from here on prints {name}")
            if printed != value:
                raise ValueError(f"event {k}: {name}={value}, but the log prints {name}={printed} next")
        checked.append(Event(region, p, text, log, line))
    return EventQueue(time, lines, checked)


EQ_W, EQ_PAD, EQ_GUT, EQ_CHAR = 480, 8, 64, 8  # width, margin, pass column, text advance (17 px body text)


def event_queue_svg(eq: EventQueue, ident: str, label: str) -> str:
    """Region boxes side by side, one row per event in order, the log lines under them. Every event
    is a stored state (``g.kd-eq-state``, ``data-kit-at`` k) for the kit's stepper; state 0, the
    time stamp, is the empty step."""
    order = sorted(EQ_REGIONS, key=lambda n: EQ_REGIONS[n].rank)
    cw = (EQ_W - EQ_PAD - EQ_GUT) / len(order)
    col = {name: EQ_GUT + i * cw for i, name in enumerate(order)}
    chars = max(8, int((cw - 28) / EQ_CHAR))
    top, y, chips, rows = 36, 74.0, [], []
    for k, e in enumerate(eq.events, start=1):
        words = textwrap.wrap(f"{k}. {e.text}", chars)
        height = 22 * len(words) + 10
        chips.append((col[e.region] + 6, y, cw - 12, height))
        rows.append(words)
        y += height + 22
    bottom = y - 12
    parts = []
    for name in order:
        x = col[name]
        parts.append(f'<rect class="kd-eq-box" data-region="{name}" x="{_num(x + 2)}" y="{top}" '
                     f'width="{_num(cw - 4)}" height="{_num(bottom - top)}"/>'
                     + _text(x + cw / 2, top + 22, "kd-eq-region", EQ_REGIONS[name].title))
    seen_pass = 0
    for e, (x, cy, _, _) in zip(eq.events, chips):
        if e.pass_ != seen_pass:
            seen_pass = e.pass_
            if e.pass_ > 1:
                parts.append(f'<path class="kd-eq-rule" d="M{EQ_PAD} {_num(cy - 11)}H{_num(EQ_W - EQ_PAD)}"/>')
            parts.append(_text(EQ_PAD, cy + 22, "kd-eq-pass", f"pass {e.pass_}", "start"))
    log_top = bottom + 34
    parts.append(_text(EQ_PAD, log_top, "kd-eq-logtitle", f"Log lines at {eq.time}", "start"))
    line_y, ly = [], log_top + 28
    for line in eq.lines:
        wrapped = textwrap.wrap(line, int((EQ_W - EQ_PAD - 38) / EQ_CHAR)) or [""]
        line_y.append(ly)
        for i, piece in enumerate(wrapped):
            parts.append(_text(EQ_PAD + 34, ly + 26 * i, "kd-eq-line", piece, "start"))
        ly += 26 * len(wrapped)
    height = ly - 8
    states = [f'<g class="kd-eq-state" id="{ident}-s0" data-state="0" data-region="" data-pass="0" '
              f'data-text="{_esc(f"{eq.time}: the time step starts; no event has run yet")}" data-kit-at="0">'
              + _text(EQ_PAD, 22, "kd-eq-time", f"One time step: {eq.time}", "start") + "</g>"]
    for k, (e, (x, cy, w, h), words) in enumerate(zip(eq.events, chips, rows), start=1):
        body = [f'<rect class="kd-eq-event" x="{_num(x)}" y="{_num(cy)}" width="{_num(w)}" height="{h}"/>']
        body += [_text(x + 8, cy + 22 + 22 * i, "kd-eq-text", piece, "start") for i, piece in enumerate(words)]
        if k > 1:
            px, py, pw, ph = chips[k - 2]
            mid = x + w / 2
            back = EQ_REGIONS[e.region].rank < EQ_REGIONS[eq.events[k - 2].region].rank
            if px == x:
                d = f"M{_num(mid)} {_num(py + ph)}V{_num(cy)}"
            else:
                d = f"M{_num(px + pw if px < x else px)} {_num(py + ph / 2)}H{_num(mid)}V{_num(cy)}"
            body.append(f'<path class="kd-eq-flow{" kd-eq-return" if back else ""}" d="{d}"/>'
                        + _head((mid, cy), 0.0, 1.0))
        if e.line is not None:
            my = line_y[e.line]
            body.append(f'<rect class="kd-eq-mark" x="{EQ_PAD}" y="{_num(my - 17)}" width="26" height="23"/>'
                        + _text(EQ_PAD + 13, my, "kd-eq-num", str(k)))
        states.append(f'<g class="kd-eq-state" id="{ident}-s{k}" data-state="{k}" data-region="{e.region}" '
                      f'data-pass="{e.pass_}" data-text="{_esc(e.text)}" data-kit-at="{k}">{"".join(body)}</g>')
    return _svg_open("event-queue", ident, label, EQ_W, height) + "".join(parts + states) + "</svg>\n"


def event_queue_html(eq: EventQueue, ident: str, label: str) -> str:
    head = "".join(f'<th scope="col">{h}</th>' for h in ("Step", "Time", "Pass", "Region", "Event", "Log line"))
    body = ""
    for k, e in enumerate(eq.events, start=1):
        body += (f'<tr data-state="{k}" data-region="{e.region}" data-pass="{e.pass_}" data-text="{_esc(e.text)}">'
                 f'<th scope="row">{k}</th><td>{_esc(eq.time)}</td><td>{e.pass_}</td>'
                 f'<td>{_esc(EQ_REGIONS[e.region].title)}</td><td>{_esc(e.text)}</td>'
                 f'<td>{_esc(e.log or "")}</td></tr>')
    return (f'<table class="kd-table kd-eq-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>\n")


# --- command line -----------------------------------------------------------------------------------

def _pairs(items: Sequence[str], what: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for item in items:
        name, sep, value = item.partition("=")
        if not sep:
            raise ValueError(f"{what} needs NAME=VALUE, got {item!r}")
        out[name.strip()] = value.strip()
    return out


def _rows_arg(text: str) -> list[int]:
    try:
        return [int(m) for m in text.split(",") if m.strip()]
    except ValueError:
        raise ValueError(f"--group lists truth table rows as whole numbers, comma separated: {text!r}") from None


def _marked_arg(text: str, count: int) -> list[int]:
    """``--mark ROWS``: distinct truth table rows, 0 to count - 1."""
    try:
        rows = [int(m) for m in text.split(",") if m.strip()]
    except ValueError:
        rows = []
    if not rows:
        raise ValueError(f"--mark lists truth table rows as whole numbers, comma separated: {text!r}")
    for r in rows:
        if not 0 <= r < count:
            raise ValueError(f"--mark {r}: not a row; give 0 to {count - 1}")
        if rows.count(r) > 1:
            raise ValueError(f"--mark names row {r} twice")
    return rows


def stuck_arg(text: str) -> tuple[str, int]:
    """``--stuck NET=0|1``: one net held at 0 or 1."""
    match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)=([01])", text)
    if not match:
        raise argparse.ArgumentTypeError(f"give NET=0 or NET=1: {text!r}")
    return match.group(1), int(match.group(2))


def _int(text: str) -> int:
    return int(text, 0)


def _ident(text: str) -> str:
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", text):
        raise argparse.ArgumentTypeError(f"an id starts with a letter, then letters, digits, - or _; got {text!r}")
    return text


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(prog="knowledge_draw.py", description=__doc__.split("\n\n")[0])
    sub = top.add_subparsers(dest="command", required=True)

    def common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--id", required=True, help="id of the drawing; child ids start with it")
        p.add_argument("--label", required=True, help="the aria-label: what the picture shows, in words")
        p.add_argument("--format", choices=("svg", "html"), default="svg")
        p.add_argument("-o", "--output", help="write here instead of stdout")

    tt = sub.add_parser("truth-table", help="a truth table, evaluated for every input row")
    tt.add_argument("--in", dest="inputs", required=True, help="inputs, comma separated, first is the top bit")
    tt.add_argument("--out", action="append", required=True, help="NAME=EXPRESSION, for example 'y=a & ~b'")
    tt.add_argument("--expect", action="append", default=[], help="NAME=BITS: the column you expect, row 0 first")
    tt.add_argument("--steps", action="store_true", help="svg only: row k is the stepper's part at step k")
    tt.add_argument("--mark", metavar="ROWS", help="mark these rows (numbered from 0, comma separated) with a "
                    "class and the word 'marked'")
    common(tt)
    gate = sub.add_parser("gate", help="a gate symbol (svg) or its truth table (html), for the kit's gates player")
    gate.add_argument("--type", dest="kind", required=True, choices=sorted(GATE_BASE))
    gate.add_argument("--in", dest="inputs", required=True, help="inputs, comma separated, first is the top bit")
    gate.add_argument("--out", dest="out_name", default="y", help="the output's name (default y)")
    gate.add_argument("--expect", action="append", default=[], help="NAME=BITS: the column you expect, row 0 first")
    common(gate)

    def answer_for(p: argparse.ArgumentParser) -> None:
        p.add_argument("--answer-for", type=_ident, metavar="ID",
                       help='mark data-kit-answer="ID" (an answer outside the predict player ID) instead of bare')

    read_help = "mark the reading line (bit-states: the reading columns) as the predict answer"
    readings_help = f"the readings shown, comma separated, from {','.join(READINGS)} (default all three)"

    km = sub.add_parser("kmap", help="the K-map of one output of a truth table, with its groups checked")
    km.add_argument("--in", dest="inputs", required=True, help="2 to 4 inputs; the first half name the rows")
    km.add_argument("--out", required=True, help="NAME=EXPRESSION, one output, as for truth-table")
    km.add_argument("--expect", action="append", default=[], help="NAME=BITS: the column you expect, row 0 first")
    km.add_argument("--group", action="append", default=[], metavar="ROWS",
                    help="one group: its truth table rows, comma separated (groups are numbered from 0)")
    km.add_argument("--answer", action="append", default=[], type=int, metavar="K",
                    help="mark group K and the sum line as the predict answer")
    answer_for(km)
    km.add_argument("--steps", action="store_true",
                    help="svg only: the cell of row k is the stepper's part at step k, group g at 2 ** inputs + g")
    common(km)

    circuit = sub.add_parser("circuit", help="a small circuit of gates (svg) or its table of rows (html)")
    circuit.add_argument("--netlist", required=True, help="a TOML netlist; see knowledge-src/README.md")
    circuit.add_argument("--stuck", type=stuck_arg, metavar="NET=0|1",
                         help="draw the circuit with this net stuck at 0 or 1, and (html) the good and faulty "
                         "outputs with the rows that detect it marked")
    common(circuit)

    bits = sub.add_parser("bits", help="a row of bits with weights, read unsigned, signed and hex")
    bits.add_argument("--value", type=_int, required=True, help="decimal, 0b or 0x; negative for two's complement")
    bits.add_argument("--width", type=int, required=True)
    bits.add_argument("--signed", action="store_true", help="label the top bit with its negative weight")
    bits.add_argument("--readings", type=readings_arg, default=READINGS, help=readings_help)
    bits.add_argument("--answer", choices=("read",), help=read_help)
    answer_for(bits)
    common(bits)
    states = sub.add_parser("bit-states", help="a table of every pattern of WIDTH bits (HTML only), for the kit")
    states.add_argument("--width", type=int, required=True, help=f"1 to {MAX_STATE_BITS}")
    states.add_argument("--readings", type=readings_arg, default=READINGS, help=readings_help)
    states.add_argument("--answer", choices=("read",), help=read_help)
    answer_for(states)
    states.add_argument("--id", required=True, help="id of the table is ID-table")
    states.add_argument("--label", required=True, help="the table's caption")
    states.add_argument("-o", "--output", help="write here instead of stdout")
    wheel = sub.add_parser("wheel", help="every pattern of WIDTH bits round a circle, unsigned and signed")
    wheel.add_argument("--width", type=int, required=True, help="3, 4 or 5 bits")
    wheel.add_argument("--highlight", default="", help="values to mark, comma separated (decimal, 0b or 0x)")
    wheel.add_argument("--from", dest="start", type=_int, help="where a step starts")
    wheel.add_argument("--add", type=_int, help="the step: add this, moving that many places")
    common(wheel)
    wave = sub.add_parser("wave", help="a waveform from a VCD file")
    wave.add_argument("--vcd", required=True)
    wave.add_argument("--signals", required=True, help="NAME or NAME=LABEL, comma separated, top row first")
    wave.add_argument("--clock", help="step at each rising edge of this signal instead of at every change")
    wave.add_argument("--from", dest="start", type=int, help="first time drawn (VCD units)")
    wave.add_argument("--to", dest="stop", type=int, help="last time drawn (VCD units)")
    wave.add_argument("--radix", choices=("hex", "dec", "bin"), default="hex")
    wave.add_argument("--answer", action="append", default=[], metavar="NAME",
                      help="mark this drawn signal (its label) as the predict answer: its row and table column")
    answer_for(wave)
    wave.add_argument("--window", action="append", default=[], type=window_arg, metavar="START:END:LABEL",
                      help="shade START to END (VCD units) with this label: an overlay from stored numbers")
    wave.add_argument("--mark", action="append", default=[], type=mark_arg, metavar="TIME:LABEL",
                      help="an arrow at TIME (VCD units) with this label")
    wave.add_argument("--note", help="the caption line drawn under the overlay (required with it), e.g. "
                      "that it is drawn from stored numbers, not simulated")
    common(wave)
    fsm = sub.add_parser("fsm", help="a state machine diagram and its run over an input sequence")
    fsm.add_argument("--spec", required=True, help="TOML file: kind, inputs, outputs, states, transitions, "
                     "reset, sequence (knowledge-src/README.md)")
    common(fsm)
    wafer = sub.add_parser("wafer", help="a wafer map: whole dies, defects and bins, counted exactly")
    wafer.add_argument("--spec", required=True, help="TOML file: radius, die, offset, defects or seed and count, "
                       "bin, assign, state (knowledge-src/README.md)")
    common(wafer)
    cv = sub.add_parser("curve", help="a curve computed from a model, with marked values and states")
    cv.add_argument("--model", required=True, choices=sorted(CURVE_MODELS))
    cv.add_argument("--x", required=True, metavar="NAME=START:END", help="the variable along the x axis and its range")
    cv.add_argument("--param", action="append", default=[], metavar="NAME=VALUE",
                    help="every other variable of the model (repeatable)")
    cv.add_argument("--samples", type=int, help=f"intervals along x (default 60, at most {MAX_SAMPLES}); "
                    "a whole-number x draws every whole value instead")
    cv.add_argument("--mark", default="", help="x values to mark and list, comma separated")
    cv.add_argument("--state", action="append", default=[], metavar="KEY=VALUE,...",
                    help="one stepper state (repeatable): parameters to change, shade=START:END:LABEL, at=STEP")
    cv.add_argument("--x-label", help="the x axis title (default the variable's name)")
    cv.add_argument("--y-label", help="the y axis title (default the model's)")
    common(cv)
    schematic = sub.add_parser("schematic", help="a small electrical circuit, solved at build time (svg), "
                               "or its values (html)")
    schematic.add_argument("--schematic", required=True, help="a TOML file: nodes, parts, states, show "
                           "(knowledge-src/README.md, \"Schematics\")")
    schematic.add_argument("--phone", action="store_true", help="svg only: every label on its own line, "
                           "none touching, the text at least 12 px on a 390 px phone")
    schematic.add_argument("--answer", action="append", default=[], metavar="PART[,PART]",
                           help="mark these parts' solved readings (all: every solved value) as the predict "
                           "answer; the svg needs --phone")
    answer_for(schematic)
    common(schematic)
    plot = sub.add_parser("plot", help="curves computed from an equation (svg), or its marks and reads (html)")
    plot.add_argument("--spec", required=True, help="a TOML file: axes, series, bands, lines, marks, reads, states "
                      "(knowledge-src/README.md, \"Plots\")")
    common(plot)
    queue = sub.add_parser("event-queue", help="the events of one time step, region by region, checked against "
                           "a recorded run's log")
    queue.add_argument("--steps", dest="steps_file", required=True, metavar="FILE",
                       help="TOML file: one [[event]] per event, in the order shown, with region, pass, text "
                       "and an optional log line (knowledge-src/README.md)")
    queue.add_argument("--log", required=True, help="the text the recorded run printed (a kept output)")
    common(queue)
    folder = sub.add_parser("folder", help="regenerate every [[picture]] in FOLDER/run.toml")
    folder.add_argument("folder")
    folder.add_argument("--check", action="store_true", help="write nothing; exit 1 if a picture differs")
    return top


def _overlay_label(label: str) -> str:
    if not 1 <= len(label) <= OVERLAY_LABEL or label != label.strip() or not label.isprintable():
        raise argparse.ArgumentTypeError(f"a label of 1 to {OVERLAY_LABEL} characters, no outer spaces: {label!r}")
    return label


def window_arg(text: str) -> tuple[int, int, str]:
    """``--window START:END:LABEL``: whole VCD time units, START before END."""
    match = re.fullmatch(r"(\d+):(\d+):(.*)", text, re.S)
    if not match:
        raise argparse.ArgumentTypeError(f"give START:END:LABEL, whole VCD time units: {text!r}")
    start, end = int(match.group(1)), int(match.group(2))
    if start >= end:
        raise argparse.ArgumentTypeError(f"START must be before END: {text!r}")
    return start, end, _overlay_label(match.group(3))


def mark_arg(text: str) -> tuple[int, str]:
    """``--mark TIME:LABEL``: a whole VCD time unit."""
    match = re.fullmatch(r"(\d+):(.*)", text, re.S)
    if not match:
        raise argparse.ArgumentTypeError(f"give TIME:LABEL, a whole VCD time unit: {text!r}")
    return int(match.group(1)), _overlay_label(match.group(2))


def parse(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """The command line, with the checks that need more than one option."""
    top = parser()
    args = top.parse_args(argv)
    if getattr(args, "answer_for", None) and not args.answer:
        top.error("--answer-for needs --answer")
    if getattr(args, "steps", False) and args.format != "svg":
        top.error("--steps marks the parts of the svg picture; a table outside it is not stepped")
    if args.command == "kmap":
        bad = [str(k) for k in args.answer if not 0 <= k < len(args.group)]
        if bad:
            top.error(f"--answer {', '.join(bad)}: not a group; give 0 to {len(args.group) - 1}"
                      if args.group else f"--answer {', '.join(bad)}: there are no groups")
    if args.command == "wave":
        overlay = args.window or args.mark
        if overlay and not args.note:
            top.error("--window and --mark need --note, the visible caption line saying they are not simulated")
        if args.note is not None and not overlay:
            top.error("--note needs --window or --mark")
        if args.note is not None and not 1 <= len(args.note.strip()) <= NOTE_CHARS:
            top.error(f"--note is 1 to {NOTE_CHARS} characters")
        for given, what in ((args.window, "windows"), (args.mark, "marks")):
            if len(given) > MAX_OVERLAY:
                top.error(f"at most {MAX_OVERLAY} {what}")
    if args.command == "schematic":
        if args.phone and args.format != "svg":
            top.error("--phone lays out the svg picture; the table needs no layout")
        if args.answer and args.format == "svg" and not args.phone:
            top.error("--answer needs --phone: only the phone layout gives each reading a line of its own")
        args.answer = [a.strip() for given in args.answer for a in given.split(",") if a.strip()]
    if args.command == "wave" and args.answer:
        names = [s.strip() for s in args.signals.split(",") if s.strip()]
        try:
            drawn = [label for _, label in _parse_signal_args(names)]
        except ValueError:
            return args  # render reports the bad label
        unknown = [a for a in args.answer if a not in drawn]
        if unknown:
            top.error(f"--answer {', '.join(unknown)}: not a drawn signal; drawn: {', '.join(drawn)}")
    return args


def render(args: argparse.Namespace, base: Path = Path(".")) -> str:
    if args.command == "truth-table":
        inputs = [s.strip() for s in args.inputs.split(",") if s.strip()]
        outputs = _pairs(args.out, "--out")
        rows = truth_rows(inputs, outputs, _pairs(args.expect, "--expect"))
        marked = _marked_arg(args.mark, len(rows)) if args.mark is not None else []
        if args.format == "svg":
            return truth_table_svg(inputs, list(outputs), rows, args.id, args.label, args.steps, marked)
        return truth_table_html(inputs, list(outputs), rows, args.id, args.label, marked)
    if args.command == "kmap":
        inputs = [s.strip() for s in args.inputs.split(",") if s.strip()]
        output = _pairs([args.out], "--out")
        km = KMap(inputs, next(iter(output)), truth_rows(inputs, output, _pairs(args.expect, "--expect")),
                  [_rows_arg(g) for g in args.group])
        if args.format == "svg":
            return kmap_svg(km, args.id, args.label, args.answer, args.answer_for, args.steps)
        return kmap_html(km, args.id, args.label, args.answer, args.answer_for)
    if args.command == "gate":
        inputs = [s.strip() for s in args.inputs.split(",") if s.strip()]
        rows = truth_rows(inputs, {args.out_name: gate_expression(args.kind, inputs)},
                          _pairs(args.expect, "--expect"))  # checked for the svg too
        if args.format == "svg":
            return gate_svg(args.kind, inputs, args.out_name, args.id, args.label)
        return truth_table_html(inputs, [args.out_name], rows, args.id, args.label)
    if args.command == "bit-states":
        return bit_states_html(args.width, args.id, args.label, args.readings,
                               answer_attr(args.answer_for) if args.answer else "")
    if args.command == "circuit":
        c = circuit_from_toml((base / args.netlist).read_text(encoding="utf-8"))
        return (circuit_svg if args.format == "svg" else circuit_html)(c, args.id, args.label, args.stuck)
    if args.command == "bits":
        draw = bits_svg if args.format == "svg" else bits_html
        return draw(args.value, args.width, args.signed, args.id, args.label, args.readings,
                    answer_attr(args.answer_for) if args.answer else "")
    if args.command == "wheel":
        highlight = [_int(v.strip()) for v in args.highlight.split(",") if v.strip()]
        wh = Wheel(args.width, highlight, args.start, args.add)
        return (wheel_svg if args.format == "svg" else wheel_html)(wh, args.id, args.label)
    if args.command == "fsm":
        import tomllib

        machine = load_fsm(tomllib.loads((base / args.spec).read_text(encoding="utf-8")))
        draw = fsm_svg if args.format == "svg" else fsm_html
        return draw(machine, args.id, args.label)
    if args.command == "wafer":
        import tomllib

        wafer = load_wafer(tomllib.loads((base / args.spec).read_text(encoding="utf-8")))
        return (wafer_svg if args.format == "svg" else wafer_html)(wafer, args.id, args.label)
    if args.command == "curve":
        cv = Curve(args.model, args.x, args.param, args.samples, args.mark, args.state, args.x_label, args.y_label)
        return (curve_svg if args.format == "svg" else curve_html)(cv, args.id, args.label)
    if args.command == "schematic":
        sch = schematic_from_toml((base / args.schematic).read_text(encoding="utf-8"))
        schematic_answers(sch, args.answer)
        if args.format == "svg":
            return schematic_svg(sch, args.id, args.label, args.phone, args.answer, args.answer_for)
        return schematic_html(sch, args.id, args.label, args.answer, args.answer_for)
    if args.command == "plot":
        plot = plot_from_toml((base / args.spec).read_text(encoding="utf-8"))
        return (plot_svg if args.format == "svg" else plot_html)(plot, args.id, args.label)
    if args.command == "event-queue":
        import tomllib

        eq = load_event_queue(tomllib.loads((base / args.steps_file).read_text(encoding="utf-8")),
                              (base / args.log).read_text(encoding="utf-8"))
        return (event_queue_svg if args.format == "svg" else event_queue_html)(eq, args.id, args.label)
    vcd = parse_vcd((base / args.vcd).read_text(encoding="utf-8"))
    names = [s.strip() for s in args.signals.split(",") if s.strip()]
    draw = wave_svg if args.format == "svg" else wave_html
    return draw(vcd, names, args.id, args.label, args.clock, args.start, args.stop, args.radix,
                args.answer, args.answer_for, args.window, args.mark, args.note)


def pictures(folder: Path) -> list[tuple[Path, list[str]]]:
    import tomllib

    recipe = tomllib.loads((folder / "run.toml").read_text(encoding="utf-8"))
    out = []
    for item in recipe.get("picture", []):
        target = (folder / item["out"]).resolve()
        if folder.resolve() not in target.parents:
            raise ValueError(f"picture {item['out']!r} must stay inside {folder}")
        out.append((target, [str(a) for a in item["argv"]]))
    return out


def run_folder(folder: Path, check: bool) -> int:
    differ = 0
    for target, argv in pictures(folder):
        args = parse(argv)
        if args.command == "folder" or args.output:
            raise ValueError("a [[picture]] argv names one drawing and no -o")
        text = render(args, base=folder)
        if check:
            if not target.is_file() or target.read_text(encoding="utf-8") != text:
                print(f"differs: {target.relative_to(folder.resolve())}")
                differ += 1
        else:
            target.write_text(text, encoding="utf-8")
    return 1 if differ else 0


def main(argv: Sequence[str] | None = None) -> int:
    args = parse(argv)
    try:
        if args.command == "folder":
            return run_folder(Path(args.folder), args.check)
        text = render(args)
    except (ValueError, OSError, SyntaxError) as exc:
        print(f"knowledge_draw: {exc}", file=sys.stderr)
        return 2
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
