"""The CI fast path: which path a CI run takes, and which tests the fast path runs.

A pull request whose changed files are all on the allowlist below (documentation, the static
site and the knowledge course sources) takes the fast path: the five required checks still
run and report, but the EDA install, the four real-EDA test shards and the physical-design
shards do not run. Every other run, and every push to main, takes the full path, exactly as
before. docs/TEST_CI_HARDENING.md, section 11, says why that is safe.

    python3 scripts/ci_paths.py classify --event pull_request --base BASE --head HEAD [--output FILE]
    python3 scripts/ci_paths.py tests

`classify` reads `git diff --name-status --no-renames -z BASE...HEAD` in the current folder,
prints every changed path with its verdict and the path taken, and appends `path=fast` or
`path=full` to FILE (the job's GITHUB_OUTPUT). Anything it cannot read means the full path.
`tests` prints the fast path's pytest arguments, one per line: its test files, then a
`--deselect` for each test the fast path cannot run.

The rules are data here; tests/test_ci_paths.py checks them against the test suite (which
tests read which of these paths) and tests the classifier.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from fnmatch import fnmatchcase
from pathlib import Path

FAST = "fast"
FULL = "full"

#: The fast-path allowlist: a pull request may take the fast path only when every path it
#: changes (both sides of a rename) matches one of these and none of DENY.
ALLOW: dict[str, str] = {
    "docs/**": "documentation",
    "site/**": "the static site",
    "knowledge-src/**": "the knowledge lessons' sources",
    "scripts/knowledge_*.py": "the knowledge site scripts",
    "scripts/knowledge_catalog/**": "the knowledge course catalog (read only by scripts/knowledge_nav.py)",
    "scripts/knowledge_templates/**": "the knowledge lesson templates (read only by scripts/knowledge_nav.py)",
    "tests/test_knowledge_*.py": "the knowledge site tests",
    "tests/kit_dom.py": "the knowledge kit tests' helper",
    "tests/test_landing_site.py": "the static site tests",
    "council/records/**": "council records",
}

#: Paths inside the allowlist that still take the full path, with the reason.
DENY: dict[str, str] = {
    "docs/evidence/**": "read by tests/test_live_eval_controls.py, which the fast path does not run",
    "knowledge-src/_example/**": "run on the real EDA tools by a test the fast path cannot run (FAST_DESELECT)",
    "scripts/knowledge_record.py": "run on the real EDA tools by a test the fast path cannot run (FAST_DESELECT)",
    "tests/test_knowledge_draw.py": "holds a test that needs the real EDA tools, which the fast path cannot run (FAST_DESELECT)",
}

#: The fast path's tests, each with what it reads that the allowlist could change. Globs are
#: expanded against the checkout, so a new knowledge test runs on the fast path the day it lands.
FAST_TESTS: dict[str, str] = {
    "tests/test_technical_roadmap.py": "the technical roadmap parent and child plans, fixtures and native routes",
    "tests/test_nirmaan_catalog.py": "the catalog reader against the technical roadmap's synthetic records and queries",
    "tests/test_nirmaan_soc.py": "the system resolver on the technical roadmap's two systems",
    "tests/test_nirmaan_inventory.py": "the catalog reader against the technical roadmap's component contract",
    "tests/test_knowledge_*.py": "the knowledge site, its sources, scripts, catalog and templates",
    "tests/test_landing_site.py": "the static site",
    "tests/test_site_transformation.py": "homepage, Knowledge, product pages and evidence fixtures",
    "tests/test_status_docs.py": "docs/ROADMAP.md, docs/history/, docs/WHOLE_FLOW.md, docs/whole_flow/, site/stats.json, "
                                 "site/index.html (through scripts/status.py and scripts/history.py) and "
                                 "tests/test_landing_site.py's source",
    "tests/test_release_mirrors.py": "site/stats.json, site/index.html and docs/ROADMAP.md",
    "tests/test_review_cleanups.py": "every tracked .md file",
    "tests/test_nirmaan_architecture.py": "docs/NIRMAAN*.md",
    "tests/test_nirmaan_model_routing.py": "docs/MODEL_SELECTION.md",
    "tests/test_practising_skills_have_cases.py": "docs/EVAL_SKILLS_MUST_FAIL.md",
    "tests/test_laws.py": "every test module (one copy of each shared helper)",
    "tests/test_eval_without_knowledge.py": "imports tests/test_knowledge_packet.py",
    "tests/test_gate_contracts.py": "imports tests/test_knowledge_gate_claims.py",
    "tests/test_ci_paths.py": "this file's rules, checked against the suite",
}

#: Tests in the fast-path files that need an EDA tool, which the fast path never installs: not
#: run there, and so not counted by test-union there. Each maps to (why, every path the test
#: reads from the allowlist); each of those paths is in DENY, so a change to any of them takes
#: the full path, where the test runs with its tools required.
FAST_DESELECT: dict[str, tuple[str, tuple[str, ...]]] = {
    "tests/test_knowledge_draw.py::test_example_runs_on_the_real_tools": (
        "needs iverilog, vvp and verilator",
        ("knowledge-src/_example/half_adder.v", "knowledge-src/_example/half_adder_tb.v",
         "knowledge-src/_example/run.toml", "scripts/knowledge_record.py", "tests/test_knowledge_draw.py"),
    ),
}


def matches(pattern: str, path: str) -> bool:
    """`dir/**` is everything under dir; otherwise `*` stays within one path part."""
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-2])
    parts, want = path.split("/"), pattern.split("/")
    return len(parts) == len(want) and all(fnmatchcase(p, w) for p, w in zip(parts, want))


def verdict(path: str) -> tuple[bool, str]:
    """(fast, why) for one changed path."""
    if not path or any(part in ("", ".", "..") for part in path.split("/")):
        return False, "not a plain repository path"
    for pattern, why in DENY.items():
        if matches(pattern, path):
            return False, f"denied: {why}"
    for pattern, why in ALLOW.items():
        if matches(pattern, path):
            return True, f"allowed: {why}"
    return False, "not on the fast-path allowlist"


def parse_name_status(raw: str) -> list[tuple[str, str]]:
    """(status, path) pairs from `git diff --name-status -z`. A rename or copy (only when
    renames are on) gives both of its paths, so both sides are judged."""
    fields = raw.split("\0")
    if fields and fields[-1] == "":
        fields.pop()
    changes, i = [], 0
    while i < len(fields):
        status = fields[i]
        count = 2 if status[:1] in ("R", "C") else 1
        paths = fields[i + 1:i + 1 + count]
        if not status or len(paths) != count:
            raise ValueError(f"malformed name-status output at field {i}")
        changes += [(status, p) for p in paths]
        i += 1 + count
    return changes


def classify(event: str, changes: list[tuple[str, str]]) -> dict:
    """The path a run takes. Only a pull request whose every changed path is allowed takes
    the fast path; any other event, an empty change list or one path off the list is full."""
    files = []
    for status, path in changes:
        fast, why = verdict(path)
        files.append({"status": status, "path": path, "fast": fast, "why": why})
    if event != "pull_request":
        reason = f"event {event or '(none)'}: only a pull request can take the fast path"
    elif not files:
        reason = "no changed file was found, so nothing shows the change is docs or site only"
    elif not all(f["fast"] for f in files):
        off = [f["path"] for f in files if not f["fast"]]
        reason = f"{len(off)} of {len(files)} changed paths are off the fast-path allowlist"
    else:
        return {"path": FAST, "reason": f"all {len(files)} changed paths are on the fast-path allowlist", "files": files}
    return {"path": FULL, "reason": reason, "files": files}


def changed(base: str, head: str, cwd: Path | None = None) -> list[tuple[str, str]]:
    """The pull request's own changes: base...head (from their merge base), renames off."""
    out = subprocess.run(["git", "diff", "--name-status", "--no-renames", "-z", f"{base}...{head}"],
                         cwd=cwd, check=True, capture_output=True, text=True, timeout=120).stdout
    return parse_name_status(out)


def fast_tests(root: Path) -> list[str]:
    """The fast path's test files, globs expanded against root, in a stable order."""
    files: list[str] = []
    for pattern in FAST_TESTS:
        found = sorted(p.relative_to(root).as_posix() for p in root.glob(pattern) if p.is_file())
        files += [f for f in found if f not in files]
    return files


def pytest_args(root: Path) -> list[str]:
    args = fast_tests(root)
    for test in FAST_DESELECT:
        args += ["--deselect", test]
    return args


def report(decision: dict) -> str:
    lines = [f"{f['status']}\t{f['path']}\t{'fast' if f['fast'] else 'full'}: {f['why']}" for f in decision["files"]]
    lines.append(f"{decision['path']} path: {decision['reason']}")
    if decision["path"] == FAST:
        lines.append("Skipped on this run: the EDA tool install, the four real-EDA test shards and the "
                     "physical-design shards. The fast-path tests run in `test (fast path)` (Python 3.12) and "
                     "`no-tools` (Python 3.11): " + ", ".join(FAST_TESTS) + ".")
    else:
        lines.append("Full path: every job runs as it always has.")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("classify", help="which path this run takes")
    c.add_argument("--event", required=True)
    c.add_argument("--base", default="")
    c.add_argument("--head", default="")
    c.add_argument("--output", help="append path=fast or path=full to this file (GITHUB_OUTPUT)")
    sub.add_parser("tests", help="the fast path's pytest arguments, one per line")
    args = parser.parse_args(argv)

    if args.command == "tests":
        print("\n".join(pytest_args(Path.cwd())))
        return 0

    changes: list[tuple[str, str]] = []
    decision = None
    if args.event == "pull_request":
        try:
            if not (args.base and args.head):
                raise ValueError("no base or head commit was given")
            changes = changed(args.base, args.head)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            decision = {"path": FULL, "reason": f"the changed files could not be read ({error})", "files": []}
    decision = decision or classify(args.event, changes)
    print(report(decision))
    if args.output:
        with open(args.output, "a", encoding="utf-8") as handle:
            handle.write(f"path={decision['path']}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
