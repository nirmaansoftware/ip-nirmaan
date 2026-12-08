"""The CI fast path (scripts/ci_paths.py, docs/TEST_CI_HARDENING.md section 11).

Two halves. The classifier: only a pull request whose every changed path (both sides of a
rename) is on the allowlist takes the fast path; anything else, or anything unreadable, is the
full path. The rules against the suite: the fast path skips every test outside its list, so no
test outside the list may read a path the allowlist lets through. The guards below read the
test sources (string constants in code, not prose; imports; `needs` decorators) and fail when
a test starts reading such a path, so the rules cannot drift silently. They see literal paths
and imports, not paths a test builds at run time; section 11 lists what was checked by hand.
"""

from __future__ import annotations

import ast
import importlib.util
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("ci_paths", ROOT / "scripts" / "ci_paths.py")
ci_paths = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ci_paths)


def _path(changes, event="pull_request"):
    return ci_paths.classify(event, changes)["path"]


# --- The classifier --------------------------------------------------------------------------


def test_a_docs_only_pull_request_takes_the_fast_path():
    decision = ci_paths.classify("pull_request", [("M", "docs/ROADMAP.md"), ("A", "docs/history/fragments/M46-x/a.md")])
    assert decision["path"] == "fast" and all(f["fast"] for f in decision["files"])


def test_a_site_only_pull_request_takes_the_fast_path():
    assert _path([("M", "site/index.html"), ("A", "site/knowledge/new/index.html"), ("D", "site/old.css")]) == "fast"
    assert _path([("M", "knowledge-src/gates/and.v"), ("M", "scripts/knowledge_nav.py"),
                  ("M", "tests/test_knowledge_kit.py"), ("A", "tests/kit_dom.py"), ("M", "tests/test_landing_site.py"),
                  ("A", "council/records/2026-12-07-x.md"), ("M", "scripts/knowledge_catalog/tracks.toml")]) == "fast"


def test_one_path_off_the_list_takes_the_full_path():
    decision = ci_paths.classify("pull_request", [("M", "docs/ROADMAP.md"), ("M", "src/nirmaan/cli.py")])
    assert decision["path"] == "full" and "1 of 2" in decision["reason"]
    assert [f["path"] for f in decision["files"] if not f["fast"]] == ["src/nirmaan/cli.py"]


@pytest.mark.parametrize("path", [
    ".github/workflows/ci.yml", ".github/review-teams.yml", "pyproject.toml", "src/veritriage/x.py",
    "tests/test_ci.py", "tests/conftest.py", "tests/laws.py", "scripts/status.py", "scripts/ci_paths.py",
    "scripts/knowledge/x.py", "council/chair.md", "council/seat-map.yml",
    "CLAUDE.md", "context.md", "README.md", "knowledge/x.md", "evals/results/r/manifest.json",
    "capability/levels.json", "tests/test_knowledge_x/helper.py", "sitex/index.html", "docsx.md",
])
def test_anything_else_takes_the_full_path(path):
    assert _path([("M", "docs/a.md"), ("M", path)]) == "full", path


@pytest.mark.parametrize("path", sorted({
    "docs/REVIEW_MECHANISM.md", "docs/CODEOWNERS", "docs/pr-loop.plist", "docs/evidence/et5/run-1/x.json",
    "knowledge-src/_example/half_adder.v", "scripts/knowledge_record.py", "tests/test_knowledge_draw.py",
}))
def test_denied_paths_inside_the_allowlist_take_the_full_path(path):
    fast, why = ci_paths.verdict(path)
    assert not fast and why.startswith("denied:"), (path, why)


def test_every_review_control_doc_is_denied():
    # The review mechanism's control files under docs/ (pr_review CONFIG carry control, the
    # loop's fixer_forbidden list) never take the fast path.
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        review = importlib.util.spec_from_file_location("pr_review_for_ci_paths", ROOT / "scripts" / "pr_review.py")
        pr_review = importlib.util.module_from_spec(review)
        review.loader.exec_module(pr_review)
        loop = importlib.util.spec_from_file_location("pr_loop_for_ci_paths", ROOT / "scripts" / "pr_loop.py")
        pr_loop = importlib.util.module_from_spec(loop)
        loop.loader.exec_module(pr_loop)
    finally:
        sys.path.remove(str(ROOT / "scripts"))
    control = [p for p in pr_review.CONFIG["carry"]["control"] + pr_loop.LOOP["fixer_forbidden"] if p.startswith("docs/")]
    assert control
    for path in control:
        assert not ci_paths.verdict(path.replace("**", "x"))[0], path


def test_a_rename_out_of_the_allowlist_takes_the_full_path():
    # With renames on, git names both sides; with --no-renames (what the workflow reads) a
    # rename is a deletion and an addition. Either way both paths are judged.
    renamed = ci_paths.parse_name_status("R100\0docs/a.md\0src/a.md\0")
    assert renamed == [("R100", "docs/a.md"), ("R100", "src/a.md")] and _path(renamed) == "full"
    assert _path(ci_paths.parse_name_status("D\0docs/a.md\0A\0src/a.md\0")) == "full"
    assert _path(ci_paths.parse_name_status("R090\0src/a.md\0docs/a.md\0")) == "full", "a rename into the list too"
    assert _path(ci_paths.parse_name_status("R100\0docs/a.md\0site/a.md\0")) == "fast"


def test_only_a_pull_request_can_take_the_fast_path():
    for event in ("push", "workflow_dispatch", "merge_group", "schedule", ""):
        decision = ci_paths.classify(event, [("M", "docs/a.md")])
        assert decision["path"] == "full" and "only a pull request" in decision["reason"], event


def test_no_changes_or_odd_paths_take_the_full_path():
    assert ci_paths.classify("pull_request", [])["path"] == "full"
    for path in ("docs/../src/x.py", "docs//a.md", "./docs/a.md", "", "docs/./a.md"):
        assert _path([("M", path)]) == "full", path
    with pytest.raises(ValueError):
        ci_paths.parse_name_status("M\0")
    with pytest.raises(ValueError):
        ci_paths.parse_name_status("R100\0docs/a.md\0")


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def test_the_cli_reads_base_dot_dot_dot_head_and_writes_the_output(tmp_path, capsys, monkeypatch):
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    for name, value in (("user.name", "t"), ("user.email", "t@example.invalid"), ("commit.gpgsign", "false")):
        _git(repo, "config", name, value)
    (repo / "docs").mkdir()
    (repo / "docs" / "a.md").write_text("a\n")
    (repo / "README.md").write_text("r\n")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "base")
    base = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", "-b", "pr")
    (repo / "docs" / "a.md").write_text("a2\n")
    _git(repo, "commit", "-q", "-am", "docs")
    docs_head = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", "main")
    (repo / "README.md").write_text("main moved\n")
    _git(repo, "commit", "-q", "-am", "main moved")  # a change on main is not the pull request's
    main_head = _git(repo, "rev-parse", "HEAD")
    monkeypatch.chdir(repo)
    out = tmp_path / "out"
    assert ci_paths.main(["classify", "--event", "pull_request", "--base", main_head, "--head", docs_head,
                          "--output", str(out)]) == 0
    assert out.read_text() == "path=fast\n"
    text = capsys.readouterr().out
    assert "M\tdocs/a.md\tfast: allowed: documentation" in text and "fast path: all 1 changed paths" in text
    assert "Skipped on this run: the EDA tool install" in text
    # A rename out of the list, as git really reports it with renames off.
    _git(repo, "checkout", "-q", "pr")
    _git(repo, "mv", "docs/a.md", "a.md")
    _git(repo, "commit", "-q", "-m", "rename out")
    renamed_head = _git(repo, "rev-parse", "HEAD")
    assert ci_paths.changed(base, renamed_head) == [("A", "a.md"), ("D", "docs/a.md")]
    ci_paths.main(["classify", "--event", "pull_request", "--base", base, "--head", renamed_head, "--output", str(out)])
    assert out.read_text() == "path=fast\npath=full\n"
    # A commit that does not exist, or no base: the full path, never a crash.
    ci_paths.main(["classify", "--event", "pull_request", "--base", "0" * 40, "--head", docs_head, "--output", str(out)])
    ci_paths.main(["classify", "--event", "pull_request", "--base", "", "--head", docs_head, "--output", str(out)])
    ci_paths.main(["classify", "--event", "push", "--output", str(out)])
    assert out.read_text().splitlines()[2:] == ["path=full"] * 3
    assert "the changed files could not be read" in capsys.readouterr().out


def test_the_tests_command_lists_the_fast_path_tests_and_deselections(capsys, monkeypatch):
    monkeypatch.chdir(ROOT)
    assert ci_paths.main(["tests"]) == 0
    args = capsys.readouterr().out.split("\n")[:-1]
    files = [a for a in args if a.startswith("tests/") and "::" not in a]
    assert {"tests/test_landing_site.py", "tests/test_knowledge_kit.py", "tests/test_ci_paths.py"} <= set(files)
    assert all((ROOT / f).is_file() for f in files) and len(files) == len(set(files))
    for test in ci_paths.FAST_DESELECT:
        assert args[args.index(test) - 1] == "--deselect"


# --- The rules against the suite ---------------------------------------------------------------


def _fast_files() -> set[str]:
    return set(ci_paths.fast_tests(ROOT))


def _test_modules() -> list[Path]:
    return sorted((ROOT / "tests").glob("test_*.py"))


def test_every_fast_path_test_entry_names_files_that_exist():
    for pattern in ci_paths.FAST_TESTS:
        assert list(ROOT.glob(pattern)), f"{pattern} matches no file"


def test_every_allowed_test_file_runs_on_the_fast_path():
    # A test file the fast path lets a pull request change must itself run there.
    for path in _test_modules():
        rel = path.relative_to(ROOT).as_posix()
        if ci_paths.verdict(rel)[0]:
            assert rel in _fast_files(), rel


def test_every_importer_of_an_allowed_test_module_runs_on_the_fast_path():
    # tests/test_eval_without_knowledge.py imports tests/test_knowledge_packet.py, so a change
    # to the latter could break the former.
    allowed = {p.stem for p in (ROOT / "tests").glob("*.py") if ci_paths.verdict(p.relative_to(ROOT).as_posix())[0]}
    allowed.add("kit_dom")
    for path in _test_modules():
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                     [node.module or ""] if isinstance(node, ast.ImportFrom) else [])
            for name in names:
                if name.split(".")[0] in allowed:
                    assert path.relative_to(ROOT).as_posix() in _fast_files(), f"{path.name} imports {name}"


def _needs_tests(path: Path) -> list[str]:
    """Tests decorated with `needs(...)`, and a module-level `pytestmark` that uses it."""
    found = []
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in node.decorator_list:
                if isinstance(d, ast.Call) and getattr(d.func, "id", getattr(d.func, "attr", None)) == "needs":
                    found.append(node.name)
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "pytestmark" for t in node.targets):
            if "needs" in ast.unparse(node.value):
                found.append("<module pytestmark>")
        if isinstance(node, ast.ClassDef) and "needs" in ast.unparse(node):
            found.append(f"<class {node.name}>")
    return found


def test_every_fast_path_test_that_needs_an_eda_tool_is_deselected_and_its_reads_take_the_full_path():
    # The fast path installs no EDA tool, so such a test cannot run there. It is deselected
    # (not counted by test-union there), and every path it reads takes the full path.
    seen = set()
    for rel in sorted(_fast_files()):
        for name in _needs_tests(ROOT / rel):
            node = f"{rel}::{name}"
            assert node in ci_paths.FAST_DESELECT, f"{node} needs an EDA tool: deselect it and deny what it reads"
            seen.add(node)
    assert seen == set(ci_paths.FAST_DESELECT), "a deselected test no longer needs a tool, or is gone"
    for node, (why, reads) in ci_paths.FAST_DESELECT.items():
        rel, name = node.split("::")
        assert why and rel in reads
        for path in reads:
            assert (ROOT / path).is_file() and not ci_paths.verdict(path)[0], (node, path)
        # pytest's --deselect matches a prefix of the node id: no other test may share it.
        defined = [n.name for n in ast.parse((ROOT / rel).read_text(encoding="utf-8")).body
                   if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        assert [d for d in defined if d.startswith(name)] == [name], node


#: The top folders and files the allowlist lets through, as a test would name them in code.
AREAS = ("docs", "site", "knowledge-src", "council", "knowledge_draw", "knowledge_nav", "knowledge_record",
         "knowledge_catalog", "knowledge_templates", "kit_dom", "test_knowledge_", "test_landing_site")

#: Tests outside the fast path that name an allowlisted path in code but do not read it from
#: the tree (each checked by hand); a path they do read is denied, and the guard checks that.
NAMES_ONLY = {
    "tests/test_engineering.py": "categorize_path('docs/spec.md'): a string, no file is read",
    "tests/test_fast_lane.py": "docs/REVIEW_MECHANISM.md as a fixer path; it is denied anyway",
    "tests/test_live_eval_ci.py": "a docs/ folder in a temporary repository",
    "tests/test_live_eval_controls.py": "reads docs/evidence/et5 only, which is denied",
    "tests/test_nirmaan_physical.py": "'site' is a placement site in LEF and DEF, not the folder",
    "tests/test_pd_gf180_pilot.py": "'site' is a placement site, not the folder",
    "tests/test_pd_ihp_pilot.py": "'site' is a placement site, not the folder",
    "tests/test_pr_loop.py": "council/, docs/ and site/ paths in temporary repositories and path lists; "
                             "it reads docs/pr-loop.plist, which is denied",
    "tests/test_pr_review.py": "council/, docs/ and site/ paths in temporary repositories and path lists",
    "tests/test_regression_diff.py": "docs/notes.md in a temporary repository",
}

#: Paths a NAMES_ONLY test does read from the tree: each must take the full path.
READ_BY_NAMES_ONLY = ("docs/evidence/et5/run-45135605510/x", "docs/pr-loop.plist")


def _code_strings(path: Path) -> list[str]:
    """String constants in code, leaving out docstrings."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docs = {id(n.body[0].value) for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    return [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
            and id(n) not in docs]


def _names_an_area(value: str) -> bool:
    head = value.strip().split("/")[0]
    return head in AREAS or any(a in value for a in AREAS if a.startswith(("knowledge_", "kit_dom", "test_")))


def test_no_test_outside_the_fast_path_names_an_allowlisted_path_in_code():
    """A test that names docs/, site/, knowledge-src/, council/ or a knowledge script in code
    either runs on the fast path, or is listed in NAMES_ONLY as not reading the tree there."""
    offenders = []
    for path in _test_modules():
        rel = path.relative_to(ROOT).as_posix()
        if rel in _fast_files() or rel in NAMES_ONLY:
            continue
        hits = [v for v in _code_strings(path) if _names_an_area(v)]
        if hits:
            offenders.append(f"{rel}: {sorted(set(hits))[:5]}")
    assert not offenders, ("add the test to FAST_TESTS, deny the paths it reads in DENY, or (when it reads no file "
                           "there) add it to NAMES_ONLY", offenders)
    for rel in NAMES_ONLY:
        assert any(_names_an_area(v) for v in _code_strings(ROOT / rel)), f"{rel} no longer names one: drop it"
    for path in READ_BY_NAMES_ONLY:
        assert not ci_paths.verdict(path)[0], path


#: Scripts that read allowlisted paths, and the tests that load them run on the fast path.
SCRIPT_READERS = {
    "status.py": "docs/ROADMAP.md, site/stats.json, site/index.html",
    "history.py": "docs/history/",
    "knowledge_nav.py": "site/, docs/knowledge-factcheck/, knowledge-src/, the catalog and templates",
    "knowledge_draw.py": "knowledge-src/",
    "knowledge_record.py": "knowledge-src/",
}


def test_every_test_that_loads_a_script_reading_allowlisted_paths_runs_on_the_fast_path():
    for path in _test_modules():
        rel = path.relative_to(ROOT).as_posix()
        loaded = [s for s in SCRIPT_READERS if any(v == s or v.endswith("/" + s) for v in _code_strings(path))]
        if loaded and rel not in NAMES_ONLY:
            assert rel in _fast_files(), f"{rel} loads {loaded}"


def test_the_physical_design_tests_read_no_allowlisted_path():
    # The fast path skips the physical-design job; its three test files name no such path.
    for rel in ("tests/test_nirmaan_physical.py", "tests/test_nirmaan_sta_antecedents.py",
                "tests/test_nirmaan_factory_e2e.py"):
        hits = [v for v in _code_strings(ROOT / rel) if _names_an_area(v) and v.strip() != "site"]
        assert not hits, (rel, hits)
