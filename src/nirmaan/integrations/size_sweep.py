"""Every size of a parameterized block (M93): ``sizes.check``, real runs at each size, or an honest refusal.

The other RTL gates read a block at its default parameters. A sizes file (JSON) names the sizes the specification
supports and the ones it must refuse::

    {"accept": [{"STAGES": 2}, {"STAGES": 8}], "refuse": [{"STAGES": 1}, {"STAGES": -1}]}

Each accepted size is linted by Verilator and synthesized by Yosys, with no latches. Each refused size must stop
Yosys's elaboration with an error, which Yosys itself is told to expect: a size that builds fails the run. A refused
size may only name parameters an accepted size names, so a misspelled parameter is never read as a refusal.

This module adds a backend and nothing else (docs/SIZE_SWEEP.md): no core change.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from nirmaan.integrations.eda import Backend, Job, RunRecord, register_backend
from nirmaan.integrations.eda_parsers import Diagnostic, EdaResult, parse_yosys
from nirmaan.models import text_value

#: The most sizes one run checks: a block's corners, not every value of a wide range.
MAX_SIZES = 32
#: Where a run records what each of its steps checks, for the parser.
PLAN = "sizes.json"
_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

Size = dict[str, int]


def read_sizes(path: Path) -> tuple[list[Size], list[Size], str | None]:
    """The accepted and the refused sizes, or why the file cannot be run."""
    def bad(why: str) -> tuple[list[Size], list[Size], str]:
        return [], [], f"{path.name}: {why} (refused, nothing ran)"

    try:
        data: Any = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return bad(f"not JSON: {exc}")
    if not isinstance(data, dict) or set(data) - {"accept", "refuse"}:
        return bad('expected {"accept": [...], "refuse": [...]} and no other key')
    accept, refuse = data.get("accept", []), data.get("refuse", [])
    for size in (*accept, *refuse) if isinstance(accept, list) and isinstance(refuse, list) else (None,):
        if not isinstance(size, dict) or not size:
            return bad("each size is an object of parameter names and values")
        for name, value in size.items():
            if not _NAME.fullmatch(name) or type(value) is not int:
                return bad(f"{name}={value!r}: a parameter is a Verilog name with an integer value")
    if not accept:
        return bad("name at least one size the block accepts")
    if len(accept) + len(refuse) > MAX_SIZES:
        return bad(f"{len(accept) + len(refuse)} sizes, at most {MAX_SIZES}")
    known = {name for size in accept for name in size}
    unknown = sorted({name for size in refuse for name in size} - known)
    if unknown:
        return bad(f"refuse names {', '.join(unknown)}, which no accepted size sets, so a misspelling would pass")
    both = [size for size in refuse if size in accept]
    if both:
        return bad(f"{_label(both[0])} is both accepted and refused")
    return accept, refuse, None


def _label(size: Size) -> str:
    return " ".join(f"{name}={value}" for name, value in size.items())


def _sizes(job: Job) -> tuple[list[Size], list[Size], str | None]:
    return read_sizes(Path(text_value(job.params.get("sizes"))).resolve())


def _check(job: Job) -> str | None:
    return _sizes(job)[2]


def _steps(job: Job) -> list[list[str]]:
    accept, refuse, _ = _sizes(job)
    read = [f'read_verilog -sv "{src}"' for src in job.sources]
    steps, plan = [], []

    def yosys(number: int, size: Size, before: list[str], after: list[str]) -> list[str]:
        sets = " ".join(f"-set {name} {value}" for name, value in size.items())
        script = [*before, *read, f"chparam {sets} {job.top}", *after]
        (job.workdir / f"size{number}.ys").write_text("\n".join(script) + "\n", encoding="utf-8")
        return ["yosys", "-s", f"size{number}.ys"]

    for number, size in enumerate(accept):
        stat = f"stat{number}.json"
        steps.append(["verilator", "--lint-only", "-Wall", *(f"-G{n}={v}" for n, v in size.items()),
                      *job.top_args("--top-module"), *job.sources])
        plan.append({"size": _label(size), "check": "lint"})
        steps.append(yosys(number, size, [], [f"synth -top {job.top}", f"tee -q -o {stat} stat -json"]))
        plan.append({"size": _label(size), "check": "synthesis", "stat": stat})
    for number, size in enumerate(refuse, start=len(accept)):
        steps.append(yosys(number, size, ['logger -expect error ".*" 1'],
                           [f"hierarchy -check -top {job.top}", "logger -check-expected"]))
        plan.append({"size": _label(size), "check": "refusal"})
    (job.workdir / PLAN).write_text(json.dumps(plan) + "\n", encoding="utf-8")
    return steps


def _parse(run: RunRecord) -> EdaResult:
    """Pass means every step of the plan ran and exited 0, and no accepted size has a latch."""
    recorded = run.workdir / PLAN
    plan = json.loads(recorded.read_text(encoding="utf-8")) if recorded.is_file() else []
    problems: list[str] = []
    sizes: dict[str, dict[str, Any]] = {}
    for step, code in zip(plan, run.returncodes):
        size = step["size"]
        if code != 0:
            what = {"lint": "does not lint clean", "synthesis": "does not synthesize",
                    "refusal": "must be refused, but it elaborates"}[step["check"]]
            problems.append(f"{size} {what}")
        elif step["check"] == "synthesis":
            stat = run.workdir / step["stat"]
            found = parse_yosys("", 0, stat.read_text(encoding="utf-8") if stat.is_file() else None).metrics
            sizes[size] = {k: found.get(k) for k in ("cells", "flip_flops", "latches")}
            if found.get("latches") != 0:
                problems.append(f"{size} has {found.get('latches', 'an unknown number of')} latches")
    if not problems and (not plan or len(run.returncodes) != len(plan)):
        problems.append(f"{len(run.returncodes)} of {len(plan)} checks ran")
    refused = sum(s["check"] == "refusal" for s in plan)
    if problems:
        summary = f"size sweep failed: {'; '.join(problems)}"
    else:
        flops = ", ".join(f"{size}: {m['flip_flops']} flip-flops" for size, m in sizes.items())
        summary = (f"every size checked: {len(sizes)} lint clean and synthesize with no latches ({flops}), "
                   f"{refused} refused at elaboration")
    return EdaResult(not problems, summary, tuple(Diagnostic("error", p) for p in problems),
                     {"accepted": len(sizes), "refused": 0 if problems else refused, "sizes": sizes})


register_backend(Backend("yosys-sizes", "sizes.check", ("yosys", "verilator"), _steps, _parse,
                         ("sizes", "sources", "top"), files=("sizes",), check=_check))
