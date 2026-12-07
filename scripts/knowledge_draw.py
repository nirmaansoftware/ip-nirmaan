"""Knowledge drawings: truth tables, gates, bit rows, waveforms and state machines, drawn at build
time (council/records/2026-12-07-knowledge-courses.md, C10, C17).

    python3 scripts/knowledge_draw.py truth-table --in a,b --out "sum=a ^ b" --out "carry=a & b" \\
        --expect sum=0110 --id ha-tt --label "Truth table of a half adder"
    python3 scripts/knowledge_draw.py gate --type nand --in a,b --out y --id g1 --label "..."
    python3 scripts/knowledge_draw.py bits --value -56 --width 8 --signed --id b8 --label "..."
    python3 scripts/knowledge_draw.py bit-states --width 4 --readings unsigned,hex --id b4 --label "..."
    python3 scripts/knowledge_draw.py wave --vcd run.vcd --signals clk,d,q=Q --clock clk --id w1 --label "..."
    python3 scripts/knowledge_draw.py fsm --spec machine.toml --id m1 --label "..."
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
- ``--answer`` marks the part of a drawing that answers a predict question with ``data-kit-answer``
  (``data-kit-answer="ID"`` with ``--answer-for ID``), the kit's predict mode (``NKit.hold`` in
  ``site/knowledge/kit/v1/core.js``): ``wave --answer NAME`` marks a signal's row and its table
  column, ``bits``/``bit-states --answer read`` mark the reading only. Without it nothing changes.

Standard library only. Nothing here imports the product packages.
"""
from __future__ import annotations

import argparse
import ast
import html
import math
import re
import sys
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


def truth_table_svg(inputs: Sequence[str], outputs: Sequence[str], rows: Sequence[tuple[str, str]],
                    ident: str, label: str) -> str:
    col, head, row_h = 56, 40, 36
    names = [*inputs, *outputs]
    width, height = col * len(names) + 8, head + row_h * len(rows) + 8
    split = 4 + col * len(inputs)
    parts = [_svg_open("tt", ident, label, width, height)]
    parts.append('<g class="kd-tt-head">')
    for i, name in enumerate(names):
        cls = "kd-head kd-in" if i < len(inputs) else "kd-head kd-out"
        parts.append(_text(4 + col * i + col / 2, 26, cls, name))
    parts.append("</g>")
    for r, (ins, outs) in enumerate(rows):
        top = head + row_h * r
        parts.append(f'<g class="kd-tt-row" id="{ident}-r{r}" data-row="{r}" data-in="{ins}" data-out="{outs}">'
                     f'<rect class="kd-tt-bg" x="4" y="{top}" width="{width - 8}" height="{row_h}"/>')
        for i, bit in enumerate(ins + outs):
            cls = "kd-cell kd-in" if i < len(ins) else "kd-cell kd-out"
            parts.append(_text(4 + col * i + col / 2, top + 24, cls, bit))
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
                     ident: str, label: str) -> str:
    """The table; each row carries ``data-in``, ``data-out`` and ``data-say`` for the kit's gates player."""
    head = "".join(f'<th scope="col" class="kd-in">{_esc(n)}</th>' for n in inputs)
    head += "".join(f'<th scope="col" class="kd-out">{_esc(n)}</th>' for n in outputs)
    body = "".join(f'<tr data-row="{r}" data-in="{ins}" data-out="{outs}" '
                   f'data-say="{_esc(row_words(inputs, outputs, ins, outs))}">'
                   + "".join(f"<td>{b}</td>" for b in ins + outs) + "</tr>"
                   for r, (ins, outs) in enumerate(rows))
    return (f'<table class="kd-table kd-tt-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>\n")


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


def gate_svg(kind: str, inputs: Sequence[str], output: str, ident: str, label: str) -> str:
    """A gate symbol with its wires, names and value slots, showing row 0 (every input 0).

    The value slots carry ``data-kit-in="i"`` (input i) and ``data-kit-out="0"``; the kit's gates
    player copies the current row of the truth table into them.
    """
    ins, outs = truth_rows(inputs, {output: gate_expression(kind, inputs)})[0]
    base = GATE_BASE[kind]
    n = len(inputs)
    height = max(120, 40 * n + 40)
    top, bottom = 20, height - 20
    span, mid = bottom - top, height / 2
    left = 14 + 10 * max(len(name) for name in inputs)
    back = left + 52
    if base == "not":
        tip = back + 60
        body = f"M{back} {top}L{tip} {_num(mid)}L{back} {bottom}Z"
    elif base == "and":
        tip = back + 40 + span / 2
        body = f"M{back} {top}H{back + 40}A{_num(span / 2)} {_num(span / 2)} 0 0 1 {back + 40} {bottom}H{back}Z"
    else:
        x0 = back + (10 if base == "xor" else 0)
        tip = back + 40 + span / 2
        c = x0 + (tip - x0) * 0.6
        body = (f"M{x0} {top}Q{x0 + 20} {_num(mid)} {x0} {bottom}Q{_num(c)} {bottom} {_num(tip)} {_num(mid)}"
                f"Q{_num(c)} {top} {x0} {top}Z")
    end = tip + 12 if kind in INVERTING else tip
    width = end + 58 + 10 * len(output)
    parts = [_svg_open("gate", ident, label, width, height)]
    parts.append(f'<path class="kd-gate-body" d="{body}"/>')
    if base == "xor":
        parts.append(f'<path class="kd-gate-back" d="M{back} {top}Q{back + 20} {_num(mid)} {back} {bottom}"/>')
    if kind in INVERTING:
        parts.append(f'<circle class="kd-bubble" cx="{_num(tip + 6)}" cy="{_num(mid)}" r="6"/>')
    wires = []
    for i, name in enumerate(inputs):
        y = mid if n == 1 else top + span * (i + 1) / (n + 1)
        t = (y - top) / span
        reach = back + 40 * t * (1 - t) if base in ("or", "xor") else back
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


def wave_svg(vcd: Vcd, signal_args: Sequence[str], ident: str, label: str, clock: str | None = None,
             start: int | None = None, stop: int | None = None, radix: str = "hex",
             answers: Sequence[str] = (), answer_for: str | None = None) -> str:
    sigs, labels, clk, marks, values = _wave_model(vcd, signal_args, clock, start, stop, radix, answers)
    left, slot, row, pad = 96, 64, 44, 8
    steps = len(marks) - 1
    width = left + steps * slot + 28
    top = pad
    height = top + row * len(sigs) + 36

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
    # Drawn at x = 0: the wave kit moves it to a point's data-x0 (hidden until then).
    parts.append(f'<path class="kd-cursor" id="{ident}-cursor" d="M0 {top}V{bottom}"/>')
    parts.append("</svg>")
    return "".join(parts) + "\n"


def wave_html(vcd: Vcd, signal_args: Sequence[str], ident: str, label: str, clock: str | None = None,
              start: int | None = None, stop: int | None = None, radix: str = "hex",
              answers: Sequence[str] = (), answer_for: str | None = None) -> str:
    _sigs, labels, _clk, marks, values = _wave_model(vcd, signal_args, clock, start, stop, radix, answers)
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


# --- command line -----------------------------------------------------------------------------------

def _pairs(items: Sequence[str], what: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for item in items:
        name, sep, value = item.partition("=")
        if not sep:
            raise ValueError(f"{what} needs NAME=VALUE, got {item!r}")
        out[name.strip()] = value.strip()
    return out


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
    common(wave)
    fsm = sub.add_parser("fsm", help="a state machine diagram and its run over an input sequence")
    fsm.add_argument("--spec", required=True, help="TOML file: kind, inputs, outputs, states, transitions, "
                     "reset, sequence (knowledge-src/README.md)")
    common(fsm)
    folder = sub.add_parser("folder", help="regenerate every [[picture]] in FOLDER/run.toml")
    folder.add_argument("folder")
    folder.add_argument("--check", action="store_true", help="write nothing; exit 1 if a picture differs")
    return top


def parse(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """The command line, with the checks that need more than one option."""
    top = parser()
    args = top.parse_args(argv)
    if getattr(args, "answer_for", None) and not args.answer:
        top.error("--answer-for needs --answer")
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
        draw = truth_table_svg if args.format == "svg" else truth_table_html
        return draw(inputs, list(outputs), rows, args.id, args.label)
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
    if args.command == "bits":
        draw = bits_svg if args.format == "svg" else bits_html
        return draw(args.value, args.width, args.signed, args.id, args.label, args.readings,
                    answer_attr(args.answer_for) if args.answer else "")
    if args.command == "fsm":
        import tomllib

        machine = load_fsm(tomllib.loads((base / args.spec).read_text(encoding="utf-8")))
        draw = fsm_svg if args.format == "svg" else fsm_html
        return draw(machine, args.id, args.label)
    vcd = parse_vcd((base / args.vcd).read_text(encoding="utf-8"))
    names = [s.strip() for s in args.signals.split(",") if s.strip()]
    draw = wave_svg if args.format == "svg" else wave_html
    return draw(vcd, names, args.id, args.label, args.clock, args.start, args.stop, args.radix,
                args.answer, args.answer_for)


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
