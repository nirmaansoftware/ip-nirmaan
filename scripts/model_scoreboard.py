#!/usr/bin/env python3
"""Which model is good at which seat: run the same evaluation cases on several models and compare (M92).

    python scripts/model_scoreboard.py run --out DIR --runtimes codex,antigravity [--trials 1] [CASE ...]
    python scripts/model_scoreboard.py show DIR

``run`` drives ``nirmaan eval run`` once per case, the runtimes side by side and each one's cases in turn. A runtime
stops at its first trial with no model answer (a usage limit). Every record is a calibration, so none counts toward a
level. With no case named, the eight RTL cases run. ``show`` counts a trial with no answer apart: it says nothing
about the model.
"""

from __future__ import annotations

import argparse
import json
import statistics
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
#: ``nirmaan eval run`` exits with this when a trial got no model answer (``nirmaan.cli.STOPPED_EXIT``).
STOPPED = 3


def rtl_cases() -> list[str]:
    return sorted(json.loads(p.read_text(encoding="utf-8"))["id"] for p in (ROOT / "evals" / "rtl").glob("*.json"))


def run_one(runtime: str, cases: list[str], trials: int, out: Path) -> tuple[bool, str]:
    """Whether every case ran (a failed trial is a result; a command that wrote no trial is an error), and a line."""
    for case in cases:
        before = len(list(out.rglob("trial-*.json")))
        done = subprocess.run([sys.executable, "-m", "nirmaan.cli", "eval", "run", case, "--runtime", runtime,
                               "--trials", str(trials), "--purpose", "calibration", "--out", str(out)], cwd=ROOT,
                              capture_output=True, text=True)
        if done.returncode == STOPPED:
            return True, f"{runtime} stopped at {case}: no answer from the model"
        if len(list(out.rglob("trial-*.json"))) - before < trials:
            return False, f"{runtime} broke at {case}: {(done.stderr or done.stdout).strip()[-600:]}"
        print(f"{runtime}: {case} {'passed' if done.returncode == 0 else 'failed'}", flush=True)
    return True, f"{runtime} finished"


def read(out: Path) -> dict[tuple[str, str], list[dict]]:
    """(model, case) -> its trials, from every record under ``out``."""
    found: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for path in sorted(out.rglob("trial-*.json")):
        trial = json.loads(path.read_text(encoding="utf-8"))
        result, answers = trial["result"], trial["answers"]
        found[(trial["model"], result["case"])].append({
            "passed": result["passed"], "answered": bool(answers) and bool(answers[-1]["text"]),
            "minutes": result["duration_s"] / 60, "output": result.get("output_tokens") or 0})
    return found


def show(out: Path) -> str:
    rows = ["| Case | Model | Passed | No answer | Minutes | Output tokens |", "|---|---|---|---|---|---|"]
    for (model, case), trials in sorted(read(out).items(), key=lambda kv: (kv[0][1], kv[0][0])):
        real = [t for t in trials if t["answered"]]
        middle = lambda key: statistics.median(t[key] for t in real) if real else 0  # noqa: E731
        rows.append(f"| {case} | {model} | {sum(t['passed'] for t in real)} of {len(real)} | {len(trials) - len(real)} "
                    f"| {middle('minutes'):.1f} | {middle('output'):,.0f} |")
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare models on the same evaluation cases.")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("cases", nargs="*")
    run.add_argument("--out", type=Path, required=True, help="keep it outside the repository")
    run.add_argument("--runtimes", required=True, help="comma separated runtime IDs")
    run.add_argument("--trials", type=int, default=1)
    sub.add_parser("show").add_argument("out", type=Path)
    args = parser.parse_args(argv)
    ran = True
    if args.command == "run":
        names = list(dict.fromkeys(n.strip() for n in args.runtimes.split(",") if n.strip()))
        if "fallback" in names:
            parser.error("fallback answers with whichever model is free, so it cannot be scored: name each model")
        cases, out = args.cases or rtl_cases(), args.out.resolve()
        with ThreadPoolExecutor(len(names)) as pool:
            for ok, line in pool.map(lambda name: run_one(name, cases, args.trials, out / name), names):
                ran = ran and ok
                print(line)
        args.out = out
    print(show(args.out))
    return 0 if ran else 1


if __name__ == "__main__":
    raise SystemExit(main())
