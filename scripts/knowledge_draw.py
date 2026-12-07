"""Knowledge drawings: truth tables, bit rows, number wheels and waveforms, drawn at build time (C10, C17).

    python3 scripts/knowledge_draw.py truth-table --in a,b --out "sum=a ^ b" --out "carry=a & b" \\
        --expect sum=0110 --id ha-tt --label "Truth table of a half adder"
    python3 scripts/knowledge_draw.py bits --value -56 --width 8 --signed --id b8 --label "..."
    python3 scripts/knowledge_draw.py wheel --width 4 --from 6 --add 3 --id wh4 --label "..."
    python3 scripts/knowledge_draw.py wave --vcd run.vcd --signals clk,d,q=Q --clock clk --id w1 --label "..."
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
  ``data-x0``, ``data-x1`` and ``data-values``, so a page script moves a cursor without computing.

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


def truth_table_html(inputs: Sequence[str], outputs: Sequence[str], rows: Sequence[tuple[str, str]],
                     ident: str, label: str) -> str:
    head = "".join(f'<th scope="col" class="kd-in">{_esc(n)}</th>' for n in inputs)
    head += "".join(f'<th scope="col" class="kd-out">{_esc(n)}</th>' for n in outputs)
    body = "".join(f'<tr data-row="{r}">' + "".join(f"<td>{b}</td>" for b in ins + outs) + "</tr>"
                   for r, (ins, outs) in enumerate(rows))
    return (f'<table class="kd-table kd-tt-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
            f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>\n")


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


def bits_readout(bits: str) -> dict[str, str]:
    return {"bits": bits, "unsigned": str(from_bits(bits, False)), "signed": str(from_bits(bits, True)),
            "hex": to_hex(bits)}


def bits_svg(value: int, width: int, signed: bool, ident: str, label: str) -> str:
    bits = to_bits(value, width)
    read = bits_readout(bits)
    box, gap, left = 52, 6, 8
    total = left * 2 + width * box + (width - 1) * gap
    parts = [_svg_open("bits", ident, label, total, 150)]
    parts.append(f'<g class="kd-bitrow" data-bits="{bits}" data-unsigned="{read["unsigned"]}" '
                 f'data-signed="{read["signed"]}" data-hex="{read["hex"]}">')
    for i, bit in enumerate(bits):
        k = width - 1 - i
        weight = -(2 ** k) if signed and k == width - 1 else 2 ** k
        x = left + i * (box + gap)
        cls = "kd-bit kd-sign" if signed and k == width - 1 else "kd-bit"
        parts.append(f'<g class="{cls}" id="{ident}-b{k}" data-bit="{k}" data-v="{bit}" data-w="{weight}">'
                     + _text(x + box / 2, 18, "kd-idx", f"bit {k}")
                     + f'<rect class="kd-bit-box" x="{x}" y="28" width="{box}" height="{box}" rx="6"/>'
                     + _text(x + box / 2, 63, "kd-bit-v", bit)
                     + _text(x + box / 2, 100, "kd-w", str(weight)) + "</g>")
    parts.append("</g>")
    line = f"unsigned {read['unsigned']}, signed {read['signed']}, hex {read['hex']}"
    parts.append(_text(left, 136, "kd-read", line, anchor="start"))
    parts.append("</svg>")
    return "".join(parts) + "\n"


def bits_html(value: int, width: int, signed: bool, ident: str, label: str) -> str:
    bits = to_bits(value, width)
    read = bits_readout(bits)
    weights = [-(2 ** k) if signed and k == width - 1 else 2 ** k for k in range(width - 1, -1, -1)]
    idx = "".join(f'<th scope="col">bit {width - 1 - i}</th>' for i in range(width))
    vals = "".join(f"<td>{b}</td>" for b in bits)
    wts = "".join(f"<td>{w}</td>" for w in weights)
    return (f'<table class="kd-table kd-bits-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
            f'<thead><tr><td></td>{idx}</tr></thead><tbody><tr><th scope="row">Value</th>{vals}</tr>'
            f'<tr><th scope="row">Weight</th>{wts}</tr></tbody></table>'
            f'<p class="kd-read">unsigned {read["unsigned"]}, signed {read["signed"]}, hex {read["hex"]}</p>\n')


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
                stop: int | None, radix: str):
    pairs = _parse_signal_args(signal_args)
    sigs = [vcd.find(name) for name, _ in pairs]
    labels = [label for _, label in pairs]
    clk = vcd.find(clock) if clock else None
    marks = wave_steps(vcd, sigs, clk, start, stop)
    values = [[format_value(s.value_at(t), radix) for s in sigs] for t in marks[:-1]]
    return sigs, labels, clk, marks, values


def wave_svg(vcd: Vcd, signal_args: Sequence[str], ident: str, label: str, clock: str | None = None,
             start: int | None = None, stop: int | None = None, radix: str = "hex") -> str:
    sigs, labels, clk, marks, values = _wave_model(vcd, signal_args, clock, start, stop, radix)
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
                     f'data-t1="{marks[k + 1]}" data-x0="{x0}" data-x1="{x1}" data-values="{_esc(readout)}">'
                     f'<rect class="kd-slot" x="{x0}" y="{top}" width="{slot}" height="{bottom - top}"/></g>')
    for n, (sig, name) in enumerate(zip(sigs, labels)):
        y0 = top + row * n
        hi, lo, mid = y0 + 8, y0 + row - 8, y0 + row / 2
        cls = "kd-sig kd-clk" if sig is clk else ("kd-sig kd-sig-bit" if sig.width == 1 else "kd-sig kd-sig-bus")
        parts.append(f'<g class="{cls}" data-signal="{_esc(name)}">')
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
    parts.append(f'<path class="kd-cursor" id="{ident}-cursor" d="M{left} {top}V{bottom}"/>')
    parts.append("</svg>")
    return "".join(parts) + "\n"


def wave_html(vcd: Vcd, signal_args: Sequence[str], ident: str, label: str, clock: str | None = None,
              start: int | None = None, stop: int | None = None, radix: str = "hex") -> str:
    _sigs, labels, _clk, marks, values = _wave_model(vcd, signal_args, clock, start, stop, radix)
    head = '<th scope="col">Step</th><th scope="col">Time</th>' + "".join(
        f'<th scope="col">{_esc(n)}</th>' for n in labels)
    body = "".join(f'<tr data-cycle="{k}"><th scope="row">{k}</th><td>{_esc(_time_text(marks[k], vcd.timescale))}'
                   "</td>" + "".join(f"<td>{_esc(v)}</td>" for v in row) + "</tr>"
                   for k, row in enumerate(values))
    return (f'<table class="kd-table kd-wave-table" id="{ident}-table"><caption>{_esc(label)}</caption>'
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
    bits = sub.add_parser("bits", help="a row of bits with weights, read unsigned, signed and hex")
    bits.add_argument("--value", type=_int, required=True, help="decimal, 0b or 0x; negative for two's complement")
    bits.add_argument("--width", type=int, required=True)
    bits.add_argument("--signed", action="store_true", help="label the top bit with its negative weight")
    common(bits)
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
    common(wave)
    folder = sub.add_parser("folder", help="regenerate every [[picture]] in FOLDER/run.toml")
    folder.add_argument("folder")
    folder.add_argument("--check", action="store_true", help="write nothing; exit 1 if a picture differs")
    return top


def render(args: argparse.Namespace, base: Path = Path(".")) -> str:
    if args.command == "truth-table":
        inputs = [s.strip() for s in args.inputs.split(",") if s.strip()]
        outputs = _pairs(args.out, "--out")
        rows = truth_rows(inputs, outputs, _pairs(args.expect, "--expect"))
        draw = truth_table_svg if args.format == "svg" else truth_table_html
        return draw(inputs, list(outputs), rows, args.id, args.label)
    if args.command == "bits":
        draw = bits_svg if args.format == "svg" else bits_html
        return draw(args.value, args.width, args.signed, args.id, args.label)
    if args.command == "wheel":
        highlight = [_int(v.strip()) for v in args.highlight.split(",") if v.strip()]
        wh = Wheel(args.width, highlight, args.start, args.add)
        return (wheel_svg if args.format == "svg" else wheel_html)(wh, args.id, args.label)
    vcd = parse_vcd((base / args.vcd).read_text(encoding="utf-8"))
    names = [s.strip() for s in args.signals.split(",") if s.strip()]
    draw = wave_svg if args.format == "svg" else wave_html
    return draw(vcd, names, args.id, args.label, args.clock, args.start, args.stop, args.radix)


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
        args = parser().parse_args(argv)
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
    args = parser().parse_args(argv)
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
