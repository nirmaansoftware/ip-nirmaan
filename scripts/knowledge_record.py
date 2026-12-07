"""Knowledge run records: run a lesson's example or lab for real and record what happened
(council/records/2026-12-07-knowledge-courses.md, C17).

    python3 scripts/knowledge_record.py knowledge-src/<slug>           # run, then write run-record.json
    python3 scripts/knowledge_record.py --verify knowledge-src/<slug>  # run again; exit 1 on any drift
    python3 scripts/knowledge_record.py --suite /opt/oss-cad-suite ...  # take the tools from this suite

The folder's ``run.toml`` names the input files, the output files to keep, and the steps, each an
argument list for one of the tools in TOOLS (no shell). Steps run in order in a fresh temporary copy
of the inputs, with one thread (OMP_NUM_THREADS=1, and ``-j 1`` required on Verilator), LC_ALL=C and
TZ=UTC, until one exits non-zero. The record holds the date, each tool's version line, the exact
commands, exit codes, the sha256 of every input and kept output, and each step's output with
timestamps, wall times and absolute paths stripped. A step longer than EXCERPT_LINES keeps its first
and last lines as a marked excerpt; ``log_sha256`` always hashes the full stripped log.

Tools come from the pinned OSS CAD Suite when one is found (``--suite``, then $OSS_CAD_SUITE, then
/opt/oss-cad-suite, ~/oss-cad-suite and $RUNNER_TEMP/oss-cad-suite), otherwise from PATH. A missing
tool stops the script with exit 3 and writes nothing: a record is never made without the run.

``--verify`` checks the inputs and kept outputs against the record first (no tools needed), then
re-runs and compares tool versions, commands, exit codes and outputs. It writes nothing.
Exit codes: 0 done, 1 drift, 2 bad folder or recipe, 3 tool not installed, 4 a step exited
non-zero (the record is still written, and it shows the failure).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path
from typing import Sequence

RECIPE = "run.toml"
RECORD = "run-record.json"
EXCERPT_LINES = 120
TIMEOUT_SECONDS = 600
TOOLS = {"iverilog": ["-V"], "vvp": ["-V"], "verilator": ["--version"], "yosys": ["-V"]}
ENV = {"LC_ALL": "C", "TZ": "UTC", "OMP_NUM_THREADS": "1"}

# What changes from run to run without the design changing. Applied in this order, line by line.
STRIP = [
    (re.compile(r"(Walltime ).*$"), r"\1<stripped>"),                       # Verilator
    (re.compile(r"CPU: user [\d.]+s system [\d.]+s"), "CPU: <stripped>"),   # Yosys
    (re.compile(r"MEM: [\d.]+ MB peak"), "MEM: <stripped>"),                # Yosys
    (re.compile(r"(Logfile hash: )[0-9a-f]+"), r"\1<stripped>"),            # Yosys
    (re.compile(r"^(Time spent: ).*$"), r"\1<stripped>"),                   # Yosys
    (re.compile(r"\b(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)\w*\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*"
                r"\s+\d{1,2}(?:\s+\d{1,2}:\d{2}:\d{2})?(?:\s+\d{4})?"), "<date>"),
    (re.compile(r"\b\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?)?"), "<date>"),
    (re.compile(r"\b\d{1,2}:\d{2}:\d{2}(?:\.\d+)?\b"), "<time>"),
    (re.compile(r"(?<![\w.~-])(?:/[^\s/:'\"()\[\]<>]+)+/"), "<path>/"),
]


class RecordError(Exception):
    def __init__(self, message: str, code: int):
        super().__init__(message)
        self.code = code


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def strip_line(line: str, workdirs: Sequence[str]) -> str:
    for work in workdirs:
        line = line.replace(work + "/", "").replace(work, ".")
    for pattern, repl in STRIP:
        line = pattern.sub(repl, line)
    return line.rstrip()


def strip_vcd(text: str) -> str:
    """A VCD with its $date block emptied: the only part of a dump that changes between runs."""
    return re.sub(r"\$date\b.*?\$end", "$date <stripped> $end", text, count=1, flags=re.S)


def load_recipe(folder: Path) -> dict:
    path = folder / RECIPE
    if not path.is_file():
        raise RecordError(f"{path} does not exist", 2)
    recipe = tomllib.loads(path.read_text(encoding="utf-8"))
    inputs, outputs, steps = recipe.get("inputs", []), recipe.get("outputs", []), recipe.get("steps", [])
    if not inputs or not steps:
        raise RecordError(f"{path} needs inputs and steps", 2)
    for name in [*inputs, *outputs]:
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise RecordError(f"{name!r}: files are named relative to the folder", 2)
    for name in inputs:
        if not (folder / name).is_file():
            raise RecordError(f"input {name} is missing", 2)
    for argv in steps:
        if not argv or argv[0] not in TOOLS:
            raise RecordError(f"step {argv!r}: the first word must be one of {', '.join(TOOLS)}", 2)
        if argv[0] == "verilator" and not any(a == "-j" and b == "1" for a, b in zip(argv, argv[1:])):
            raise RecordError(f"step {shlex.join(argv)}: Verilator steps pass -j 1 (one thread)", 2)
    return {"inputs": list(inputs), "outputs": list(outputs), "steps": [list(map(str, s)) for s in steps]}


def suite_bin(explicit: str | None) -> Path | None:
    candidates = [explicit] if explicit else [os.environ.get("OSS_CAD_SUITE"), "/opt/oss-cad-suite",
                                              str(Path.home() / "oss-cad-suite"),
                                              os.path.join(os.environ.get("RUNNER_TEMP", ""), "oss-cad-suite")]
    for root in candidates:
        if root and (Path(root) / "bin").is_dir():
            return Path(root) / "bin"
    if explicit:
        raise RecordError(f"no OSS CAD Suite at {explicit} (no bin folder)", 3)
    return None


def resolve_tools(names: Sequence[str], suite: Path | None) -> dict[str, tuple[str, str]]:
    """Each tool's executable and where it came from; exit 3 when one is not installed."""
    found = {}
    for name in names:
        if suite is not None and (suite / name).is_file():
            found[name] = (str(suite / name), "oss-cad-suite")
        elif shutil.which(name):
            found[name] = (shutil.which(name), "PATH")
        else:
            where = f"{suite} or PATH" if suite else "PATH"
            raise RecordError(f"{name} is not installed here (looked in {where}). No record was written; "
                              "install the tool or run this where it is installed.", 3)
    return found


def version_line(executable: str, name: str) -> str:
    done = subprocess.run([executable, *TOOLS[name]], capture_output=True, text=True, timeout=60,
                          env={**os.environ, **ENV})
    lines = [line.strip() for line in (done.stdout + done.stderr).splitlines() if line.strip()]
    return lines[0] if lines else "unknown"


def run(folder: Path, recipe: dict, tools: dict[str, tuple[str, str]]) -> dict:
    """Run the steps in a temporary copy of the inputs and return the record (without writing it)."""
    record: dict = {
        "format": 1,
        "date": datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
        "tools": {n: {"version": version_line(path, n), "from": origin} for n, (path, origin) in sorted(tools.items())},
        "environment": dict(ENV),
        "inputs": {n: sha256((folder / n).read_bytes()) for n in recipe["inputs"]},
        "steps": [],
        "outputs": {},
        "kept_outputs": {},
    }
    with tempfile.TemporaryDirectory(prefix="knowledge-run-") as tmp:
        work = Path(tmp)
        for name in recipe["inputs"]:
            (work / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(folder / name, work / name)
        workdirs = sorted({str(work), str(work.resolve())}, key=len, reverse=True)
        env = {**os.environ, **ENV}
        for argv in recipe["steps"]:
            done = subprocess.run([tools[argv[0]][0], *argv[1:]], cwd=work, env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, timeout=TIMEOUT_SECONDS)
            lines = [strip_line(line, workdirs) for line in done.stdout.decode("utf-8", "replace").splitlines()]
            step = {"command": shlex.join(argv), "exit_code": done.returncode,
                    "log_sha256": sha256("\n".join(lines).encode()), "log_lines": len(lines)}
            if len(lines) > EXCERPT_LINES:
                half = EXCERPT_LINES // 2
                step["excerpt"] = True
                lines = [*lines[:half], f"[excerpt: {len(lines) - 2 * half} lines omitted; log_sha256 covers all]",
                         *lines[-half:]]
            step["output"] = lines
            record["steps"].append(step)
            if done.returncode != 0:
                break
        for name in recipe["outputs"]:
            path = work / name
            if not path.is_file():
                record["outputs"][name] = None
                continue
            data = path.read_bytes()
            if name.endswith(".vcd"):
                data = strip_vcd(data.decode("utf-8", "replace")).encode()
            record["outputs"][name] = sha256(data)
            record["kept_outputs"][name] = data
    return record


def write(folder: Path, record: dict) -> None:
    for name, data in record.pop("kept_outputs").items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(data)
    (folder / RECORD).write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def check_files(folder: Path, recipe: dict, record: dict) -> list[str]:
    """Drift that needs no tools: the recipe's commands, input hashes and kept output hashes."""
    drift = []
    if [s["command"] for s in record["steps"]] != [shlex.join(a) for a in recipe["steps"]][:len(record["steps"])]:
        drift.append("the steps in run.toml are not the commands in the record")
    for name in sorted(set(recipe["inputs"]) | set(record["inputs"])):
        path = folder / name
        now = sha256(path.read_bytes()) if path.is_file() else None
        if now != record["inputs"].get(name):
            drift.append(f"input {name}: sha256 {now} is not the recorded {record['inputs'].get(name)}")
    for name, want in sorted(record["outputs"].items()):
        path = folder / name
        now = sha256(path.read_bytes()) if path.is_file() else None
        if now != want:
            drift.append(f"kept output {name}: sha256 {now} is not the recorded {want}")
    return drift


def compare(old: dict, new: dict) -> list[str]:
    drift = []
    for name, tool in sorted(new["tools"].items()):
        was = old["tools"].get(name, {}).get("version")
        if tool["version"] != was:
            drift.append(f"{name}: version {tool['version']!r} here, {was!r} in the record")
    if len(old["steps"]) != len(new["steps"]):
        drift.append(f"{len(new['steps'])} steps ran, the record has {len(old['steps'])}")
    for k, (a, b) in enumerate(zip(old["steps"], new["steps"]), start=1):
        for key in ("exit_code", "log_sha256"):
            if a[key] != b[key]:
                drift.append(f"step {k} ({b['command']}): {key} {b[key]} here, {a[key]} in the record")
    for name in sorted(set(old["outputs"]) | set(new["outputs"])):
        if old["outputs"].get(name) != new["outputs"].get(name):
            drift.append(f"output {name}: sha256 differs from the record")
    return drift


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="knowledge_record.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("folder", help="a folder holding run.toml, for example knowledge-src/<slug>")
    ap.add_argument("--verify", action="store_true", help="run again and exit 1 on drift; write nothing")
    ap.add_argument("--suite", help="root of the OSS CAD Suite to take the tools from")
    args = ap.parse_args(argv)
    folder = Path(args.folder)
    try:
        recipe = load_recipe(folder)
        if args.verify:
            if not (folder / RECORD).is_file():
                raise RecordError(f"{folder / RECORD} does not exist; nothing to verify", 2)
            old = json.loads((folder / RECORD).read_text(encoding="utf-8"))
            drift = check_files(folder, recipe, old)
            if not drift:
                tools = resolve_tools(sorted({s[0] for s in recipe["steps"]}), suite_bin(args.suite))
                new = run(folder, recipe, tools)
                new.pop("kept_outputs")
                drift = compare(old, new)
            for line in drift:
                print(f"drift: {line}")
            print(f"{folder}: {'DRIFT' if drift else 'matches its record'}")
            return 1 if drift else 0
        tools = resolve_tools(sorted({s[0] for s in recipe["steps"]}), suite_bin(args.suite))
        record = run(folder, recipe, tools)
        write(folder, record)
        for k, step in enumerate(record["steps"], start=1):
            print(f"step {k}: exit {step['exit_code']}: {step['command']}")
        print(f"wrote {folder / RECORD}")
        if any(step["exit_code"] != 0 for step in record["steps"]):
            print("knowledge_record: a step exited non-zero; the record shows the failure", file=sys.stderr)
            return 4
        return 0
    except RecordError as exc:
        print(f"knowledge_record: {exc}", file=sys.stderr)
        return exc.code
    except (OSError, ValueError, subprocess.TimeoutExpired, tomllib.TOMLDecodeError) as exc:
        print(f"knowledge_record: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
