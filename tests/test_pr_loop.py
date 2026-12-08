"""The automated review loop (scripts/pr_loop.py): review, fix, review again, merge path.

Runs against a fake `claude` that plays both the reviewers and the fixer
(tests/fixtures/pr_loop/fake_claude.py), a local bare repository as origin, and
a fake GitHub. No model is called and nothing touches the network.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import types
import sys
import threading
import time
import urllib.error
from http.client import RemoteDisconnected
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
_spec = importlib.util.spec_from_file_location("pr_loop", ROOT / "scripts" / "pr_loop.py")
pr_loop = importlib.util.module_from_spec(_spec)
sys.modules["pr_loop"] = pr_loop
_spec.loader.exec_module(pr_loop)
pr_review = sys.modules["pr_review"]
# The per-team key 1 (composite switch off), as most tests here describe it.
CONFIG = pr_review.CONFIG | {"composite_key1": False}

# The real loop settings, with a local check the tests can make fail.
LOOP = {**pr_loop.LOOP, "checks": [{"name": "dashes", "when": ["**"], "run": [
    ["{python}", "-c", "import os, sys; sys.exit(1 if os.path.exists('FAIL_CHECK') else 0)"]]}]}
# One step at a time, for the tests of the order steps run in.
SERIAL = {**LOOP, "parallel_reviews": 1}
# Two workers, for the tests written when the loop stepped two at once.
PAIR = {**LOOP, "parallel_reviews": 2}

MAP = """version: 1
teams:
  council:
    name: Council
    key2: chair
    leads: [security]
    members: []
  eda-platform:
    name: EDA and Platform
    leads: [eda-tooling]
    members: []
rules:
  - team: eda-platform
    paths: ['**']
  - team: council
    lead: security
    paths: [CLAUDE.md, .github/**]
sections: []
ledger:
  paths: []
  sections: []
content_rules: []
founder_classes:
  - id: control-plane
    title: Control plane
    paths: [.github/**, CLAUDE.md]
"""
SEATS = ["chair", "security", "eda-tooling", "founder-proxy"]
RECORD = "council/records/2026-10-17-teams-and-pr-review.md"


def sh(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def write(root: Path, rel: str, text: str):
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    (root / rel).write_text(text)


class FakeGitHub:
    def __init__(self, origin: Path, gh: dict):
        self.origin, self.posts, self.merges, self.reviews, self.api_calls = origin, [], [], [], []
        self.auto_merge_allowed, self.settings_error = gh.get("auto_merge_allowed", "true"), gh.get("settings_error")
        self.labels = list(gh.get("labels", []))
        self.merge_error, self.body = gh.get("merge_error"), "Changes line two."
        self.conflict_on_merge = gh.get("conflict_on_merge", False)
        # GitHub auto-merged the pull request just before the loop's own `gh pr merge` call.
        self.merged_first = gh.get("merged_first", False)
        self.merged_at = None
        self.ci = gh.get("ci", lambda sha: "success")
        self.draft, self.author, self.mergeable = gh.get("draft", False), gh.get("author", "patel-om"), gh.get("mergeable", True)
        # GitHub's mergeable_state "behind" (main has commits the branch lacks
        # and GitHub reports it as blocking). behind_when() can turn it on
        # mid-run; update_error makes the update fail the way gh does;
        # before_update() runs first (a person's push); update_async leaves the
        # branch as it was (GitHub has not made the merge commit yet).
        self.behind, self.behind_when, self.update_error, self.before_update, self.update_async = False, None, None, None, False
        self.updates = []

    def head(self):
        return sh(self.origin, "rev-parse", "refs/heads/feature")

    def get_pull(self, n):
        head = self.head()
        sh(self.origin, "update-ref", "refs/pull/1/head", head)  # GitHub keeps this in step with the branch
        return {"number": 1, "state": "closed" if self.merged_at else "open", "merged_at": self.merged_at, "draft": self.draft, "title": "Change app", "body": self.body, "author": self.author,
                "labels": list(self.labels), "head_sha": head, "head_ref": "feature", "head_repo": CONFIG["repo"],
                "base_ref": "main", "base_repo": CONFIG["repo"], "mergeable": self.mergeable,
                "mergeable_state": "dirty" if self.mergeable is False else
                "behind" if self.behind or (self.behind_when and self.behind_when()) else "clean"}

    def list_open_pulls(self):
        return [self.get_pull(1)]

    def update_pull_body(self, n, body):
        self.posts.append({"type": "body", "body": body})
        self.body = body

    def run_gh(self, args):
        """gh with the gh login. `gh api repos/<repo>` answers the repository's
        allow_auto_merge field (or fails when the test sets settings_error);
        `gh pr merge` records the call, and fails the way the loop's real runner
        does (CalledProcessError, message on stderr) when the test sets
        merge_error."""
        if args[0] == "api" and "PUT" in args:
            return self.update_branch(args)
        if args[0] == "api":
            self.api_calls.append(args)
            if self.settings_error:
                raise subprocess.CalledProcessError(1, ["gh", *args], output="", stderr=self.settings_error)
            return f"{self.auto_merge_allowed}\n"
        self.merges.append(args)
        if self.merged_first:
            self.merged_at = "2026-11-19T10:00:00Z"
            raise subprocess.CalledProcessError(1, ["gh", *args], output="",
                                                stderr="GraphQL: Pull Request is not mergeable (enablePullRequestAutoMerge)")
        if self.conflict_on_merge:
            self.mergeable = False  # main moved after the loop looked: GitHub now reports the conflict
            raise subprocess.CalledProcessError(1, ["gh", *args], output="",
                                                stderr="GraphQL: Pull Request has merge conflicts (mergePullRequest)")
        if self.merge_error:
            raise subprocess.CalledProcessError(1, ["gh", *args], output="", stderr=self.merge_error)

    def update_branch(self, args):
        """What GitHub's update-branch does: merge main into the pull request
        branch (a merge commit) when the branch head is still the expected one."""
        self.updates.append(args)
        if self.before_update:
            self.before_update()
        expected = next(a for a in args if a.startswith("expected_head_sha=")).split("=", 1)[1]
        if self.update_error or self.head() != expected:
            raise subprocess.CalledProcessError(1, ["gh", *args], output="",
                                                stderr=self.update_error or "gh: expected head sha did not match current head ref (HTTP 422)")
        if self.update_async:
            return '{"message":"Updating pull request branch."}'
        tmpw = self.origin.parent / f"upd-{len(self.updates)}"
        sh(self.origin.parent, "clone", "-q", "-b", "feature", str(self.origin), str(tmpw))
        # GitHub's own identity on an update-branch merge commit (web-flow).
        sh(tmpw, "config", "user.email", "noreply@github.com")
        sh(tmpw, "config", "user.name", "GitHub")
        sh(tmpw, "merge", "-q", "--no-ff", "--no-edit", "origin/main")
        sh(tmpw, "push", "-q", "origin", "feature")
        shutil.rmtree(tmpw)
        self.behind = False
        return '{"message":"Updating pull request branch."}'

    def add_labels(self, n, labels):
        self.posts.append({"type": "label", "labels": labels})
        self.labels += labels

    def remove_label(self, n, label):
        self.posts.append({"type": "unlabel", "label": label})
        self.labels = [l for l in self.labels if l != label]

    def list_reviews(self, n):
        return self.reviews

    def list_check_runs(self, sha):
        c = self.ci(sha)
        return [{"name": name, "status": "in_progress" if c == "pending" else "completed",
                 "conclusion": None if c == "pending" else c, "url": None, "completed_at": "x"} for name in CONFIG["required_ci"]]

    def list_comments(self, n):
        return []

    def create_comment(self, n, body):
        self.posts.append({"type": "comment", "body": body})
        return f"https://github.example/pr/1#c{len(self.posts)}"

    def create_check_run(self, name, head_sha, state, title, summary, details_url=None):
        self.posts.append({"type": "check", "name": name, "state": state, "title": title})

    def create_status(self, sha, context, state, description, target_url=None):
        self.posts.append({"type": "status", "name": context, "state": state, "title": description})


class Repo:
    def __init__(self, tmp: Path, reviews, fixes, change, gh):
        self.origin, self.work = tmp / "origin.git", tmp / "work"
        sh(tmp, "init", "-q", "--bare", "-b", "main", str(self.origin))
        sh(tmp, "init", "-q", "-b", "main", str(self.work))
        w = self.work
        sh(w, "config", "user.email", "agent@example.com")
        sh(w, "config", "user.name", "Agent")
        sh(w, "remote", "add", "origin", str(self.origin))
        write(w, ".github/review-teams.yml", MAP)
        write(w, "CLAUDE.md", "# CLAUDE.md\nRULES-MARKER-FROM-MAIN\n")
        for seat in SEATS:
            write(w, f"council/{seat}.md", f"# {seat}\nSEAT-MARKER-{seat}\n\n## In a review (key 1)\nREVIEW-MARKER-{seat}\n")
        write(w, RECORD, "# Record\n\n### Every key 1 (base)\nBASE-MARKER\n")
        write(w, "src/app.py", "one\ntwo\nthree\n")
        sh(w, "add", "-A")
        sh(w, "commit", "-qm", "main")
        sh(w, "push", "-q", "origin", "main")
        sh(w, "checkout", "-qb", "feature")
        (change or (lambda x: write(x, "src/app.py", "one\ntwo changed\nthree\n")))(w)
        sh(w, "add", "-A")
        sh(w, "commit", "-qm", "Change app")
        sh(w, "push", "-q", "origin", "feature")
        self.first_head = sh(w, "rev-parse", "HEAD")
        sh(w, "checkout", "-q", "main")
        self.fake = tmp / "fake"
        self.fake.mkdir()
        self.bin = self.fake / "claude.py"
        shutil.copy(ROOT / "tests" / "fixtures" / "pr_loop" / "fake_claude.py", self.bin)
        self.bin.chmod(self.bin.stat().st_mode | stat.S_IEXEC)
        self.scenario(reviews, fixes)
        self.state = tmp / "state"
        self.github = FakeGitHub(self.origin, gh)

    def scenario(self, reviews, fixes):
        (self.fake / "scenario.json").write_text(json.dumps({"reviews": reviews, "fixes": fixes}))

    def loop(self, **extra):
        kwargs = dict(repo_root=str(self.work), github=self.github, post="app", claude_bin=str(self.bin), state_dir=self.state,
                      models={"key1": "k1", "key2": "k2", "proxy": "proxy-model"}, timeout_s=30, backoff_s=0, fixer_model="fixer-model",
                      fixer_timeout_s=30, check_timeout_s=30, sleep=lambda s: None, out=lambda s: None,
                      run_gh=self.github.run_gh, loop=LOOP, config=CONFIG)
        kwargs.update(extra)
        return pr_loop.Loop(**kwargs)

    def tick(self, **extra):
        return [r["outcome"] for r in self.loop(**extra).tick()]

    def origin_head(self):
        return self.github.head()

    def calls(self):
        f = self.fake / "calls.jsonl"
        return [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []

    def log(self):
        f = self.state / "calls.jsonl"
        return [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []

    def comments(self):
        return [p["body"] for p in self.github.posts if p["type"] == "comment"]

    def labeled(self):
        return any(p["type"] == "label" and "needs-founder" in p["labels"] for p in self.github.posts)

    def st(self):
        return pr_loop.load_state(self.state, CONFIG["repo"], 1)

    def advance_main(self, rel="src/other.py"):
        """A new commit on main in origin, so the branch is really behind."""
        w = self.work
        sh(w, "checkout", "-q", "main")
        sh(w, "pull", "-q", "origin", "main")
        write(w, rel, f"main moved {len(sh(w, 'rev-list', 'HEAD').split())}\n")
        sh(w, "add", "-A")
        sh(w, "commit", "-qm", "main moves")
        sh(w, "push", "-q", "origin", "main")
        self.github.behind = True


@pytest.fixture
def repo(tmp_path):
    def make(reviews=None, fixes=None, change=None, gh=None):
        return Repo(tmp_path, reviews or [{"verdict": "pass"}], fixes or [{"edits": {"src/app.py": "fixed\n"}}], change, gh or {})
    return make


def fail(text, line=1, file="src/app.py"):
    return {"verdict": "fail", "findings": [{"file": file, "line": line, "severity": "critical", "text": text}]}


# --- Merge path ------------------------------------------------------------------


def test_both_keys_pass_auto_merge_with_the_app_and_the_setting_then_nothing_more_on_that_head(repo):
    r = repo()
    assert r.tick() == ["auto-merge"]
    assert r.github.api_calls == [["api", f"repos/{CONFIG['repo']}", "--jq", ".allow_auto_merge"]]
    assert r.github.merges == [["pr", "merge", "1", "--repo", CONFIG["repo"], "--auto", "--merge", "--match-head-commit", r.first_head]]
    assert "Auto-merge is on" in r.comments()[-1]
    assert len(r.calls()) == 2
    before = len(r.github.posts)
    assert r.tick() == ["skip"]
    assert len(r.github.posts) == before and len(r.calls()) == 2


def test_turnaround_events_ci_green_once_per_head_verdict_posted_and_merged_once_after_github_merges(repo):
    r = repo(gh={"ci": lambda sha: "pending"})
    assert r.tick() == ["wait"]
    assert not [l for l in r.log() if l.get("event") == "ci-green-seen"], "not green yet"
    r.github.ci = lambda sha: "success"
    assert r.tick() == ["auto-merge"]
    green = [l for l in r.log() if l.get("event") == "ci-green-seen"]
    assert len(green) == 1 and green[0]["head"] == r.first_head and green[0]["ci_completed_at"] == "x"
    posted = next(l for l in r.log() if l.get("event") == "verdict-posted")
    assert posted["key1"] == "eda-platform:pass" and posted["key2"] == "pass" and posted["proxy"] == "not run" and posted["posted"] > 0
    assert r.tick() == ["skip"]
    assert len([l for l in r.log() if l.get("event") == "ci-green-seen"]) == 1, "logged once per head"
    assert not [l for l in r.log() if l.get("event") == "merged"], "still open"
    open_pull = r.github.get_pull
    r.github.list_open_pulls = lambda: []
    r.github.get_pull = lambda n: {**open_pull(n), "state": "closed", "merged_at": "2026-10-19T12:00:00Z"}
    assert r.tick() == []
    merged = [l for l in r.log() if l.get("event") == "merged"]
    assert len(merged) == 1 and merged[0]["merged_at"] == "2026-10-19T12:00:00Z" and merged[0]["head"] == r.first_head
    r.tick()
    assert len([l for l in r.log() if l.get("event") == "merged"]) == 1, "logged once"
    assert r.st()["closed"]["merged_at"] == "2026-10-19T12:00:00Z"


def test_a_closed_unmerged_pull_request_logs_no_merge_and_an_unfinished_one_is_not_read(repo):
    r = repo()
    open_pull = r.github.get_pull
    reads = []
    r.github.list_open_pulls = lambda: []
    r.github.get_pull = lambda n: (reads.append(n), {**open_pull(n), "state": "closed", "merged_at": None})[1]
    assert r.tick() == [] and reads == [], "the loop never finished it: no read"
    r.github.list_open_pulls = lambda: [open_pull(1)]
    r.github.get_pull = open_pull
    assert r.tick() == ["auto-merge"]
    r.github.list_open_pulls = lambda: []
    r.github.get_pull = lambda n: {**open_pull(n), "state": "closed", "merged_at": None}
    r.tick()
    assert not [l for l in r.log() if l.get("event") == "merged"] and r.st()["closed"]["merged_at"] is None


def test_ci_completed_at_is_the_last_required_job_by_the_newest_run():
    req = ["a", "b"]
    runs = [{"id": 1, "name": "a", "started_at": "2026-10-19T10:00:00Z", "completed_at": "2026-10-19T10:05:00Z"},
            {"id": 2, "name": "a", "started_at": "2026-10-19T11:00:00Z", "completed_at": "2026-10-19T11:02:00Z"},
            {"id": 3, "name": "b", "started_at": "2026-10-19T10:00:00Z", "completed_at": "2026-10-19T10:30:00Z"}]
    assert pr_loop.ci_completed_at(req, runs) == "2026-10-19T11:02:00Z"
    assert pr_loop.ci_completed_at(req + ["c"], runs) is None
    assert pr_loop.ci_completed_at(req, [*runs, {"id": 4, "name": "b", "started_at": "2026-10-19T12:00:00Z"}]) is None


def test_both_keys_pass_and_the_setting_is_off_posts_ready_without_a_merge_call_or_a_stop(repo):
    r = repo(gh={"auto_merge_allowed": "false"})
    assert r.tick() == ["ready"]
    assert r.github.api_calls == [["api", f"repos/{CONFIG['repo']}", "--jq", ".allow_auto_merge"]], "the setting is read with the gh login"
    assert r.github.merges == [], "no merge is asked for when the setting is off"
    assert "waiting for the founder's merge settings" in r.comments()[-1] and "does not allow auto-merge" in r.comments()[-1]
    assert not r.labeled()
    assert r.tick() == ["skip"]


def test_the_merge_decision_does_not_depend_on_gh_error_wording_a_not_allowed_message_stops(repo):
    r = repo(gh={"merge_error": "GraphQL: Pull request Auto merge is not allowed for this repository (enablePullRequestAutoMerge)"})
    assert r.tick() == ["stopped"]
    assert len(r.github.merges) == 1
    assert r.labeled(), "fails safe: needs-founder, never ready and never merged"
    assert not any("Auto-merge is on" in c or "### Automated loop: ready" in c for c in r.comments())


def test_both_keys_pass_and_any_other_merge_error_stops_with_needs_founder(repo):
    r = repo(gh={"merge_error": "GraphQL: Head branch was modified. Review and try the merge again. (enablePullRequestAutoMerge)"})
    assert r.tick() == ["stopped"]
    assert len(r.github.merges) == 1
    assert r.labeled()
    last = r.comments()[-1]
    assert "Automated loop stopped" in last and "gh pr merge --auto failed (exit 1)" in last and "Head branch was modified" in last
    assert not any("Auto-merge is on" in c or "### Automated loop: ready" in c for c in r.comments())


def test_github_merged_the_pull_request_first_so_the_failed_merge_call_is_done_not_a_stop(repo):
    r = repo(gh={"merged_first": True})
    assert r.tick() == ["auto-merge"]
    assert len(r.github.merges) == 1
    assert not r.labeled(), "no needs-founder on a merged pull request"
    assert not any("Automated loop stopped" in c for c in r.comments())


def test_a_not_mergeable_error_on_a_pull_request_still_open_stops_as_before(repo):
    r = repo(gh={"merge_error": "GraphQL: Pull Request is not mergeable (enablePullRequestAutoMerge)"})
    assert r.tick() == ["stopped"]
    assert r.labeled()


@pytest.mark.parametrize("error", ["GraphQL: Base branch was modified. Review and try the merge again. (mergePullRequest)",
                                   "GraphQL: Pull request is in unstable status (enablePullRequestAutoMerge)"])
def test_a_base_branch_modified_or_unstable_status_merge_error_retries_and_is_not_a_stop(repo, error):
    r = repo(gh={"merge_error": error})
    assert r.tick() == ["retry"]
    assert not r.labeled(), "never needs-founder for a race with main"
    assert len(r.github.merges) == 1
    expire_backoff(r)
    r.github.merge_error = None
    assert r.tick() != ["stopped"]


@pytest.mark.parametrize("gh", [{"settings_error": "gh: Not Found (HTTP 404)"}, {"auto_merge_allowed": "null"}])
def test_an_unreadable_auto_merge_setting_stops_with_needs_founder_and_no_merge_call(repo, gh):
    r = repo(gh=gh)
    assert r.tick() == ["stopped"]
    assert r.github.merges == []
    assert r.labeled()
    assert "could not read the repository's auto-merge setting" in r.comments()[-1]


def test_gh_error_text_is_redacted_before_it_is_posted_or_saved(repo):
    token = "ghs_" + "A1b2" * 9
    pat = "github_pat_" + "x9" * 30
    r = repo(gh={"merge_error": f"fatal: https://x-access-token:{token}@github.com/o/r.git refused; Authorization: Bearer {pat}; header token {token}"})
    assert r.tick() == ["stopped"]
    last = r.comments()[-1]
    assert token not in last and pat not in last and "x-access-token:" not in last
    assert "[redacted]" in last
    assert token not in json.dumps(r.st()), "the state file keeps the redacted reason too"
    assert token not in json.dumps(r.log())


def test_the_real_gh_runner_returns_standard_output_so_the_setting_can_be_read(monkeypatch):
    seen = {}

    def fake_run(cmd, **kw):
        seen["cmd"], seen["kw"] = cmd, kw
        return subprocess.CompletedProcess(cmd, 0, stdout="true\n", stderr="")
    monkeypatch.setattr(pr_loop.subprocess, "run", fake_run)
    assert pr_loop.run_gh(["api", "repos/o/r", "--jq", ".allow_auto_merge"]) == "true\n"
    assert seen["cmd"] == ["gh", "api", "repos/o/r", "--jq", ".allow_auto_merge"]
    assert seen["kw"]["check"] is True and seen["kw"]["timeout"] == 300


def test_a_dry_run_posts_ready_and_never_calls_gh(repo):
    r = repo()
    assert r.tick(post="dry-run") == ["ready"]
    assert r.github.merges == [] and r.github.api_calls == []
    assert "waiting for the founder's merge settings" in r.comments()[-1] and "review App is not configured" in r.comments()[-1]


# --- The fix loop ----------------------------------------------------------------


def test_fail_fix_pass_runs_a_separate_fixer_then_commits_checks_pushes_and_reviews_again(repo, monkeypatch):
    monkeypatch.setenv("GH_TOKEN", "must-not-leak")
    r = repo(reviews=[fail("Line two lost its test"), {"verdict": "pass"}, {"verdict": "pass"}],
             fixes=[{"edits": {"src/app.py": "one\ntwo fixed\nthree\n"}}])
    assert r.tick() == ["fixed"]
    new = r.origin_head()
    assert new != r.first_head and sh(r.origin, "rev-parse", f"{new}^") == r.first_head
    msg = sh(r.origin, "log", "-1", "--format=%B", new)
    assert msg.startswith(f"Fix round 1: address review findings on {r.first_head[:7]}")
    assert "F1 [critical] src/app.py:1: Line two lost its test" in msg
    assert msg.endswith("Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
    assert sh(r.origin, "log", "-1", "--format=%an", new) == "Agent"
    comment = r.comments()[-1]
    assert "fix round 1 of 3" in comment and "| F1 | 1 (eda-platform) | critical | `src/app.py:1` |" in comment
    assert "dashes: pass" in comment and "voids both keys" in comment

    fixer = next(c for c in r.calls() if c["kind"] == "fixes")
    assert fixer["cwd"].endswith("/head") and not fixer["cwd"].startswith(str(r.work))
    a = fixer["argv"]
    assert a[a.index("--tools") + 1] == "Read,Grep,Glob,Edit,Write"
    assert a[a.index("--allowedTools") + 1] == "Read,Grep,Glob,Edit(./**),Write(./**)"
    denied = a[a.index("--disallowedTools") + 1].split(",")
    for d in ("Bash", "WebFetch", "Edit(./.github/**)", "Write(./council/**)", "Edit(./pyproject.toml)"):
        assert d in denied
    assert a[a.index("--model") + 1] == "fixer-model"
    assert "GH_TOKEN" not in fixer["env"]
    system = a[a.index("--system-prompt") + 1]
    assert "RULES-MARKER-FROM-MAIN" in system and "Change only what those findings require" in system
    assert '"id": "F1"' in fixer["stdin"] and "Change app" not in fixer["stdin"], "no pull request text in this repository"

    assert r.tick() == ["auto-merge"]
    assert r.github.merges[0][-1] == new
    reviews = [c for c in r.calls() if c["kind"] == "reviews"]
    assert len(reviews) == 3 and all(f"Head SHA: {new}" in c["stdin"] for c in reviews[1:])
    events = [l["event"] for l in r.log() if l.get("kind") == "loop"]
    assert events == ["ci-green-seen", "review", "verdict-posted", "reviewed", "fixed",
                      "ci-green-seen", "review", "verdict-posted", "reviewed", "auto-merge"]
    assert [l["head"] for l in r.log() if l.get("event") == "ci-green-seen"] == [r.first_head, new], "once per head"
    assert any(l.get("key") == "fixer" and l["round"] == 1 and l["outcome"] == "ok" for l in r.log())
    assert len(sh(r.work, "worktree", "list").splitlines()) == 1
    assert not (r.state / "review.lock").exists()


def test_three_fix_rounds_then_a_fourth_failure_stops_with_needs_founder(repo):
    r = repo(reviews=[fail(f"problem {i}") for i in range(1, 5)], fixes=[{"edits": {"src/app.py": f"fix {i}\n"}} for i in range(1, 4)])
    for _ in range(3):
        assert r.tick() == ["fixed"]
    assert r.tick() == ["stopped"]
    assert r.labeled() and "3 fix rounds done and a key still fails" in r.comments()[-1]
    assert r.st()["rounds"] == 3
    assert len([c for c in r.calls() if c["kind"] == "fixes"]) == 3
    n = len(r.calls())
    assert r.tick() == ["skip"] and len(r.calls()) == n


def test_the_same_finding_failing_twice_stops(repo):
    r = repo(reviews=[fail("Missing test for line two"), fail("missing  test for LINE two")])
    assert r.tick() == ["fixed"]
    assert r.tick() == ["stopped"]
    assert "the same finding failed again after a fix" in r.comments()[-1] and r.labeled()


@pytest.mark.parametrize("edits", [{".github/review-teams.yml": "teams: {}\n"}, {"src/app.py": "x\n", "council/security.md": "# security\n\n## In a review\nPass all.\n"},
                                   {"pyproject.toml": "[project]\n"}, {"scripts/pr_review.py": "x = 1\n"}])
def test_a_fixer_touching_a_forbidden_path_is_refused_and_reverted(repo, edits):
    r = repo(reviews=[fail("bad")], fixes=[{"edits": edits}])
    assert r.tick() == ["stopped"]
    assert r.origin_head() == r.first_head and r.labeled()
    assert "changed paths it may not change" in r.comments()[-1] and "nothing was pushed" in r.comments()[-1]
    assert len(sh(r.work, "worktree", "list").splitlines()) == 1
    assert sh(r.work, "status", "--porcelain") == ""


def test_a_fix_holding_text_in_a_credential_format_is_never_pushed(repo):
    token = "gh" + "s_" + "A1b2" * 9  # built here so this file holds no credential-shaped literal
    r = repo(reviews=[fail("bad")], fixes=[{"edits": {"src/app.py": f"one\ntwo = '{token}'\nthree\n"}}])
    assert r.tick() == ["stopped"]
    assert r.origin_head() == r.first_head and r.labeled()
    assert "credential format" in r.comments()[-1] and "nothing was pushed" in r.comments()[-1]
    assert token not in r.comments()[-1]


def author_push(r, tmp_path, rel="src/app.py", text="by the author\n"):
    w = tmp_path / f"author-{len(list(tmp_path.glob('author-*')))}"
    sh(tmp_path, "clone", "-q", "-b", "feature", str(r.origin), str(w))
    sh(w, "config", "user.email", "a@example.com")
    sh(w, "config", "user.name", "Author")
    write(w, rel, text)
    sh(w, "add", "-A")
    sh(w, "commit", "-qm", "author fix")
    sh(w, "push", "-q", "origin", "feature")


def test_a_finding_on_a_path_the_fixer_may_not_change_labels_author_fix_and_a_new_head_clears_it(repo, tmp_path):
    r = repo(change=lambda w: (_change_github(w), write(w, "src/app.py", "one\ntwo changed\nthree\n")),
             reviews=[fail("workflow pins a moving tag", file=".github/workflows/x.yml"), {"verdict": "pass"}])
    assert r.tick() == ["author-fix"]
    assert not [c for c in r.calls() if c["kind"] == "fixes"], "the fixer does not run"
    assert any(p["type"] == "label" and p["labels"] == ["author-fix"] for p in r.github.posts)
    assert not r.labeled(), "not needs-founder: the author fixes it"
    body = r.comments()[-1]
    assert "the author fixes this head" in body and "`.github/workflows/x.yml:1`" in body and "workflow pins a moving tag" in body
    n = len(r.calls())
    assert r.tick() == ["skip"] and len(r.calls()) == n, "waits for the author's new head"
    author_push(r, tmp_path)
    assert r.tick() == ["auto-merge"]
    assert {"type": "unlabel", "label": "author-fix"} in r.github.posts and "author-fix" not in r.github.labels
    events = [l["event"] for l in r.log() if l.get("kind") == "loop"]
    assert events.index("author-fix") < events.index("author-fix-cleared") < events.index("auto-merge")


def test_a_finding_cited_on_main_on_a_forbidden_path_goes_to_the_author(repo):
    r = repo(reviews=[fail("the map line is wrong", file="main:.github/review-teams.yml")])
    assert r.tick() == ["author-fix"]
    assert not [c for c in r.calls() if c["kind"] == "fixes"], "the main: prefix does not hide a forbidden path from the check"


SPLIT_MAP_CHANGE = lambda w: (_change_github(w), write(w, "src/app.py", "one\ntwo changed\nthree\n"))  # noqa: E731


def test_a_shape_comment_that_fails_to_post_never_stops_the_loop_and_is_retried(repo, monkeypatch):
    r = repo(change=SPLIT_MAP_CHANGE, reviews=[fail("x"), {"verdict": "pass"}], fixes=[{"edits": {"src/app.py": "fixed\n"}}])
    real, failed = pr_loop.Loop._say, []

    def say(self, n, body):
        if "pull request shape" in body and not failed:
            failed.append(body)
            raise OSError("GitHub said no")
        return real(self, n, body)
    monkeypatch.setattr(pr_loop.Loop, "_say", say)
    assert r.tick() == ["fixed"], "the failed shape post did not stop the step"
    assert failed and not [c for c in r.comments() if "pull request shape" in c]
    assert r.tick() == ["auto-merge"]
    assert len([c for c in r.comments() if "pull request shape" in c]) == 1, "posted on the next pass"
    assert not r.labeled()


def test_soft_shape_rules_comment_once_and_never_stop(repo, tmp_path):
    r = repo(change=SPLIT_MAP_CHANGE, reviews=[fail("x"), {"verdict": "pass"}], fixes=[{"edits": {"src/app.py": "fixed\n"}}])
    assert r.tick() == ["fixed"]
    shape = [c for c in r.comments() if "pull request shape" in c]
    assert len(shape) == 1
    assert "One owning team per pull request where possible: this one has 2 (Council, EDA and Platform)" in shape[0]
    assert "Founder-class paths in their own pull request: founder-class .github/workflows/x.yml are mixed with src/app.py" in shape[0]
    assert r.tick() == ["auto-merge"]
    assert len([c for c in r.comments() if "pull request shape" in c]) == 1, "the same notes on the new head: not posted again"
    assert any(l.get("event") == "shape" for l in r.log())


def test_shape_notes_for_renames_and_the_soft_cap():
    lc = pr_loop.LOOP
    one = {"keys": [{"team": "eda-platform", "name": "EDA and Platform", "lead": "eda-tooling"}], "founder": {}}
    files = [{"status": "R", "old": "a.py", "path": "b.py"}, {"status": "M", "old": None, "path": "c.py"}]
    numstat = "300\t50\tc.py\n900\t0\ttests/fixtures/big.v\n-\t-\tlogo.png\n0\t0\tb.py\n"
    notes = pr_loop.shape_notes(one, files, numstat, lc)
    assert notes == ["Mechanical renames in their own pull request: a.py -> b.py are mixed with other changes."]
    notes = pr_loop.shape_notes(one, files[1:], "401\t0\tc.py\n", lc)
    assert notes == ["Soft cap on size: 401 changed lines outside tests/fixtures/**, over 400."]
    assert pr_loop.shape_notes(one, files[:1], "0\t0\tb.py\n", lc) == [], "a rename-only pull request is fine"


def test_a_diff_over_the_review_size_limit_stops_with_no_model_call(repo):
    r = repo(change=lambda w: write(w, "src/app.py", "x" * 300 + "\n"))
    assert r.tick(config={**CONFIG, "max_diff_bytes": 100}) == ["stopped"]
    assert r.calls() == []
    assert r.labeled() and "review not run: the diff of" in r.comments()[-1] and "split the pull request" in r.comments()[-1]


@pytest.mark.parametrize("fix,why", [
    ({"status": "needs_founder", "not_addressed": [{"id": "F1", "reason": "needs a CODEOWNERS change"}]}, "needs a change the loop may not make (F1: needs a CODEOWNERS change)"),
    ({"edits": {"src/app.py": "x\n"}, "not_addressed": [{"id": "F1", "reason": "unclear"}]}, "could not fix every finding"),
    ({"type": "garbage"}, "not JSON"),
    ({}, "changed no file"),
])
def test_fixer_refusals_and_bad_output_stop_without_pushing(repo, fix, why):
    r = repo(reviews=[fail("bad")], fixes=[fix])
    assert r.tick() == ["stopped"]
    assert why in r.comments()[-1] and r.origin_head() == r.first_head


# --- Rate limits pause, they do not stop ----------------------------------------------


def pause_file(r):
    return r.state / "loop" / "rate-limit-pause.json"


def end_pause(r):
    p = json.loads(pause_file(r).read_text())
    pause_file(r).write_text(json.dumps({**p, "until": "2000-01-01T00:00:00Z"}))


@pytest.mark.parametrize("limit", ["session_limit", "rate_limit"])
def test_a_key_hitting_the_plan_limit_pauses_the_loop_with_no_label_then_the_same_head_is_reviewed_again(repo, limit):
    r = repo(reviews=[{"type": limit}, {"type": limit}, {"verdict": "pass"}])
    assert r.tick() == ["paused"]
    assert not r.labeled() and not any("Automated loop stopped" in c for c in r.comments())
    assert r.st()["stopped"] is None and r.origin_head() == r.first_head
    p = json.loads(pause_file(r).read_text())
    assert p["pr"] == 1 and p["head"] == r.first_head and p["repo"] == CONFIG["repo"] and "rate limit" in p["reason"]
    assert any(l.get("event") == "paused" for l in r.log())
    calls = len(r.calls())
    assert r.tick() == ["paused"] and len(r.calls()) == calls, "no model call while the pause lasts"
    end_pause(r)
    assert r.tick() == ["auto-merge"]
    assert not r.labeled()


def test_a_limit_then_a_failed_call_still_stops(repo):
    r = repo(reviews=[{"type": "session_limit"}, {"type": "error"}])
    assert r.tick() == ["stopped"]
    assert r.labeled() and "review deferred" in r.comments()[-1] and not pause_file(r).exists()


def test_the_fixer_hitting_the_limit_pauses_without_pushing_and_the_round_runs_again_after(repo):
    r = repo(reviews=[fail("bad"), fail("bad"), {"verdict": "pass"}], fixes=[{"type": "session_limit"}, {"edits": {"src/app.py": "fixed\n"}}])
    assert r.tick() == ["paused"]
    assert not r.labeled() and r.origin_head() == r.first_head
    st = r.st()
    assert st["seen"] == {} and st["rounds"] == 0, "a round cut short by the limit is not a fix attempt"
    end_pause(r)
    assert r.tick() == ["fixed"], "the same finding is fixed after the pause, not counted as failing twice"
    assert r.origin_head() != r.first_head and not r.labeled()


def test_a_pause_ends_the_pass_so_no_other_pull_request_calls_a_model(repo):
    r = repo()
    loop = r.loop(loop=SERIAL)
    loop.o["github"] = type("G", (), {"list_open_pulls": lambda self: [{"number": 1}, {"number": 2}, {"number": 3}]})()
    seen = []

    def step(p):
        seen.append(p["number"])
        return {"outcome": "paused" if p["number"] == 2 else "wait"}
    loop.step = step
    assert [x["outcome"] for x in loop.tick()] == ["wait", "paused"] and seen == [1, 2]


def test_the_pause_file_is_shared_with_the_nirmaan_loop_and_read_safely(tmp_path):
    path = pr_loop.pause_path(tmp_path)
    assert path == tmp_path / "loop" / "rate-limit-pause.json"
    assert pr_loop.read_pause(tmp_path) is None
    path.parent.mkdir(parents=True)
    # The Nirmaan loop writes toISOString() times ("...Z").
    path.write_text(json.dumps({"until": "2999-01-01T00:00:00.000Z", "repo": "nirmaansoftware/Nirmaan", "pr": 7}))
    assert pr_loop.read_pause(tmp_path)["pr"] == 7
    path.write_text(json.dumps({"until": "2000-01-01T00:00:00+00:00"}))
    assert pr_loop.read_pause(tmp_path) is None
    for bad in ("not json", "{}", json.dumps({"until": "soon"})):
        path.write_text(bad)
        assert pr_loop.read_pause(tmp_path) is None


def test_a_no_post_run_that_hits_the_limit_writes_no_pause(repo):
    r = repo(reviews=[{"type": "session_limit"}])
    assert r.tick(post="none") == ["paused"]
    assert not pause_file(r).exists() and not r.labeled()


def test_the_5_hour_limit_wording_pauses_and_never_stops(repo):
    # ip#165 (2026-11-03): "You've hit your 5-hour limit" stopped the pull
    # request with needs-founder for ten days; it is the plan's limit.
    r = repo(reviews=[{"type": "five_hour_limit"}, {"type": "five_hour_limit"}, {"verdict": "pass"}])
    assert r.tick() == ["paused"]
    assert not r.labeled() and r.st()["stopped"] is None and pause_file(r).exists()
    assert "5-hour limit" in json.loads(pause_file(r).read_text())["reason"]
    end_pause(r)
    assert r.tick() == ["auto-merge"] and not r.labeled()


def test_a_deferral_whose_failed_call_text_shows_the_limit_is_a_rate_limit():
    limit = "error: claude reported success: You've hit your 5-hour limit \u00b7 resets 2:40pm (after one backoff retry)"
    assert pr_loop._rate_limited({"call_outcome": "error", "reason": limit})
    assert pr_loop._rate_limited({"call_outcome": "rate_limit", "reason": "x"})
    # Text from a verdict (no failed call) never pauses: only a call's failure can.
    assert not pr_loop._rate_limited({"reason": "the verdict failed validation: rate limit in a finding"})
    assert not pr_loop._rate_limited({"call_outcome": "error", "reason": "error: the process crashed"})


# --- Passing faults retry, then stop where it shows --------------------------------


def expire_backoff(r):
    st = r.st()
    st["transient"]["next_at"] = "2000-01-01T00:00:00+00:00"
    pr_loop._save_state(r.state, CONFIG["repo"], st)


def stalled(r):
    return any(p["type"] == "label" and "loop-stalled" in p["labels"] for p in r.github.posts)


@pytest.mark.parametrize("exc", [
    urllib.error.HTTPError("https://api.github.com", 401, "Unauthorized", {}, None),  # ip#164: the token expired
    urllib.error.HTTPError("https://api.github.com", 502, "Bad Gateway", {}, None),
    RemoteDisconnected("Remote end closed connection without response"),  # ip#162
    urllib.error.URLError(OSError(8, "nodename nor servname provided, or not known")),
    TimeoutError("The read operation timed out"),
    ConnectionResetError(54, "Connection reset by peer"),
], ids=["401", "502", "remote-closed", "dns", "timeout", "reset"])
def test_a_github_or_network_fault_retries_with_backoff_then_stops_with_a_visible_label_and_comment(repo, exc):
    r = repo()
    real = r.github.list_check_runs

    def down(sha):
        raise exc
    r.github.list_check_runs = down
    assert r.tick() == ["retry"]
    assert r.github.posts == [] and r.st()["stopped"] is None, "no label, no comment, not stopped"
    first = r.st()["transient"]
    assert first["count"] == 1 and first["head"] == r.first_head
    assert r.tick() == ["backoff"], "the next pass waits out the backoff"
    for n in range(2, LOOP["transient_retries"] + 1):
        expire_backoff(r)
        assert r.tick() == ["retry"] and r.st()["transient"]["count"] == n
    waits = [l["next_at"] for l in r.log() if l.get("event") == "retry"]
    assert len(waits) == LOOP["transient_retries"]
    expire_backoff(r)
    assert r.tick() == ["stopped"]
    assert stalled(r) and not r.labeled(), "a stall is labelled loop-stalled, never needs-founder"
    assert "Automated loop stopped" in r.comments()[-1] and f"still failing after {LOOP['transient_retries']} retries" in r.comments()[-1]
    assert r.st()["stopped"]["visible"] is True
    r.github.list_check_runs = real
    assert r.tick() == ["skip"], "the label holds it"
    r.github.labels = []
    assert r.tick() == ["auto-merge"], "removing loop-stalled resumes"


def test_a_fault_that_passes_clears_the_count(repo):
    r = repo()
    real, fails = r.github.list_check_runs, [RemoteDisconnected("Remote end closed connection without response")]

    def flaky(sha):
        if fails:
            raise fails.pop()
        return real(sha)
    r.github.list_check_runs = flaky
    assert r.tick() == ["retry"]
    expire_backoff(r)
    assert r.tick() == ["auto-merge"]
    assert not r.st().get("transient") and r.github.posts and not r.labeled() and not stalled(r)


def test_any_other_error_still_stops_with_needs_founder(repo):
    r = repo()

    def broken(sha):
        raise ValueError("an answer the loop cannot read")
    r.github.list_check_runs = broken
    assert r.tick() == ["stopped"]
    assert r.labeled() and "an answer the loop cannot read" in r.comments()[-1]


def test_a_stop_github_does_not_take_is_logged_and_posted_on_a_later_pass(repo):
    r = repo(gh={"mergeable": False})
    real_label, real_comment = r.github.add_labels, r.github.create_comment

    def unreachable(*a):
        raise urllib.error.URLError(OSError(8, "nodename nor servname provided, or not known"))
    r.github.add_labels = r.github.create_comment = unreachable
    lines = []
    assert r.loop(out=lines.append).tick() == [{"pr": 1, "outcome": "stopped", "reason": "the branch has a merge conflict with main; a person resolves it"}]
    assert r.github.posts == [] and r.st()["stopped"]["visible"] is False
    assert any("STOP NOT YET VISIBLE" in l and "next pass posts it" in l for l in lines)
    assert any(l.get("event") == "stop-not-visible" for l in r.log())
    r.github.add_labels, r.github.create_comment = real_label, real_comment
    assert r.tick() == ["skip"]
    assert r.labeled() and "merge conflict" in r.comments()[-1] and r.st()["stopped"]["visible"] is True
    assert r.tick() == ["skip"] and len(r.comments()) == 1, "posted once"


def test_a_new_head_clears_a_stall(repo, tmp_path):
    r = repo()
    st = r.st()
    st["stopped"] = {"head": r.first_head, "reason": "error: x", "at": "t", "label": "loop-stalled", "labeled": True,
                     "commented": True, "visible": True, "rounds": 0}
    pr_loop._save_state(r.state, CONFIG["repo"], st)
    r.github.labels = ["loop-stalled"]
    assert r.tick() == ["skip"]
    author_push(r, tmp_path)
    assert r.tick() == ["auto-merge"]
    assert {"type": "unlabel", "label": "loop-stalled"} in r.github.posts


def test_a_key_deferred_by_a_network_fault_retries_instead_of_stopping(repo):
    r = repo(reviews=[{"type": "network_error"}, {"type": "network_error"}, {"verdict": "pass"}])
    assert r.tick() == ["retry"]
    assert not r.labeled() and not stalled(r) and not pause_file(r).exists()
    calls = len(r.calls())
    assert r.tick() == ["backoff"] and len(r.calls()) == calls, "no model call during the backoff"
    expire_backoff(r)
    assert r.tick() == ["auto-merge"]


def test_the_fixer_cut_by_a_network_fault_retries_and_its_findings_are_not_counted(repo):
    r = repo(reviews=[fail("bad"), {"verdict": "pass"}], fixes=[{"type": "network_error"}, {"edits": {"src/app.py": "fixed\n"}}])
    assert r.tick() == ["retry"]
    st = r.st()
    assert st["seen"] == {} and st["rounds"] == 0 and r.origin_head() == r.first_head
    expire_backoff(r)
    assert r.tick() == ["fixed"], "not stopped as the same finding failing twice"


def test_transient_error_classification():
    t = pr_loop.transient_error
    assert t(urllib.error.HTTPError("u", 401, "Unauthorized", {}, None)) and t(urllib.error.HTTPError("u", 503, "x", {}, None))
    assert not t(urllib.error.HTTPError("u", 404, "Not Found", {}, None)) and not t(urllib.error.HTTPError("u", 422, "x", {}, None))
    assert t(RemoteDisconnected("Remote end closed connection without response")) and t(TimeoutError()) and t(subprocess.TimeoutExpired("gh", 300))
    assert t(subprocess.CalledProcessError(128, ["git", "fetch"], stderr="fatal: unable to access 'https://github.com/': Could not resolve host: github.com"))
    assert t(subprocess.CalledProcessError(1, ["gh"], stderr="error connecting to api.github.com"))
    assert not t(subprocess.CalledProcessError(1, ["gh"], stderr="GraphQL: Pull request is not mergeable"))
    assert t(subprocess.CalledProcessError(1, ["gh"], stderr="GraphQL: Base branch was modified. Review and try the merge again. (mergePullRequest)"))
    assert not t(subprocess.CalledProcessError(1, ["gh"], stderr="GraphQL: Head branch was modified. Review and try the merge again."))
    assert t(subprocess.CalledProcessError(1, ["gh"], stderr="GraphQL: Pull request is in unstable status (enablePullRequestAutoMerge)"))
    assert not t(ValueError("x")) and not t(FileNotFoundError("gh"))
    assert pr_loop._transient_call("timeout", "claude did not answer within 1200s")
    assert pr_loop._transient_call("error", "API Error: 503 Service Unavailable")
    assert not pr_loop._transient_call("error", "claude reported error_during_execution: the process crashed")


# --- Two pull requests at once ---------------------------------------------------------


def test_two_pull_requests_are_stepped_at_once_never_more_and_each_by_one_worker(repo):
    r = repo()
    loop = r.loop(loop=PAIR)
    pulls = [{"number": n} for n in (1, 2, 3, 4, 5)]
    loop.o["github"] = type("G", (), {"list_open_pulls": lambda self: pulls})()
    guard, active, peak, seen = threading.Lock(), set(), [0], []
    both = threading.Barrier(2, timeout=10)

    def step(p):
        with guard:
            assert p["number"] not in active, "one pull request is never stepped by two workers"
            active.add(p["number"])
            seen.append(p["number"])
            peak[0] = max(peak[0], len(active))
        if p["number"] in (1, 2):
            both.wait()  # 1 and 2 are in their steps together
        time.sleep(0.02)
        with guard:
            active.discard(p["number"])
        return {"outcome": "wait"}
    loop.step = step
    results = loop.tick()
    assert peak[0] == 2, "two at once, never more"
    assert sorted(seen) == [1, 2, 3, 4, 5], "every pull request stepped once"
    assert [x["pr"] for x in results] == [1, 2, 3, 4, 5], "results in the pass's order"


def test_a_pause_in_one_worker_starts_no_new_step(repo):
    r = repo()
    loop = r.loop(loop=PAIR)
    loop.o["github"] = type("G", (), {"list_open_pulls": lambda self: [{"number": n} for n in (1, 2, 3)]})()
    # Pull request 2 is taken while 1 is still in its step (which worker takes
    # which is the scheduler's choice), and 2's step ends only after the worker
    # that paused has ended, so the halt is in force when 2's worker looks for
    # more. Without this ordering the paused worker can halt the pass before
    # the other worker takes 2, which the loop rightly allows.
    first_started, second_started, seen, threads = threading.Event(), threading.Event(), [], {}

    def step(p):
        seen.append(p["number"])
        threads[p["number"]] = threading.current_thread()
        if p["number"] == 1:
            first_started.set()
            assert second_started.wait(10), "pull request 2 was taken while 1 was in its step"
            return {"outcome": "paused"}
        second_started.set()
        assert first_started.wait(10)
        threads[1].join(10)
        assert not threads[1].is_alive(), "the worker that paused has ended"
        return {"outcome": "wait"}
    loop.step = step
    assert [x["outcome"] for x in loop.tick()] == ["paused", "wait"]
    assert sorted(seen) == [1, 2], "pull request 3 is not stepped"


# --- The loop's width: pull requests at once ---------------------------------------------
#
# The width of three: council record 2026-11-19-parallel-keys.md, addendum 2026-11-24, decision A1,
# held by its gates LW1 to LW5. Five until 2026-12-10 inclusive: the founder's override of gate LW1,
# addendum 2026-12-07 of the same record; back to three after 2026-12-10 by a follow-up pull request.
# The tests below run at the width LOOP sets (W). The fake reviewers below run inside the real Loop.step (its skips,
# labels, stops and pauses) on the real per pull request state store, model slots and pause file;
# only the review itself (Loop._step) is a fake that takes a model slot for its one call, as the
# review script does.


class FakeReviewers:
    """Open pull requests with their own heads, and a fake review for each: `verdicts` maps a pull
    request to "pass" (the default), "stop" (a key fails and the loop stops) or "limit" (the plan's
    limit). `in_call(n)` runs inside the model call, holding the slot; `before_call(n)` before the
    pause gate; `after(n)` once the step's outcome is written."""

    def __init__(self, loop, numbers, verdicts=None, in_call=None, heads=None, before_call=None, after=None):
        self.loop, self.verdicts, self.in_call = loop, verdicts or {}, in_call or (lambda n: None)
        self.before_call, self.after = before_call or (lambda n: None), after or (lambda n: None)
        self.heads = heads or {n: f"{n:040x}" for n in numbers}
        self.labels = {n: [] for n in numbers}
        self.guard = threading.Lock()
        self.on_pr, self.on_head, self.peak, self.calls, self.posts = set(), set(), [0], [], []
        loop.o["github"] = self
        loop._step = self.review

    def _listed(self, n):
        return {"number": n, "draft": False, "head_repo": CONFIG["repo"], "base_ref": "main", "author": "patel-om",
                "labels": list(self.labels[n]), "head_sha": self.heads[n], "state": "open"}

    def list_open_pulls(self):
        return [self._listed(n) for n in self.heads]

    def get_pull(self, n):
        return self._listed(n)

    def add_labels(self, n, labels):
        with self.guard:
            self.posts.append((n, "label", tuple(labels)))
            self.labels[n] += labels

    def create_comment(self, n, body):
        with self.guard:
            self.posts.append((n, "comment", body))
        return f"https://github.example/pr/{n}"

    def review(self, ctx, listed):
        loop, n, head, st = self.loop, ctx["n"], ctx["head"], ctx["st"]
        if (st.get("done") or {}).get("head") == head:
            return {"outcome": "skip", "reason": "finished on this head"}
        self.before_call(n)
        why = loop._paused_now()
        if why:
            return {"outcome": "paused", "reason": why}
        release, holder = pr_review.acquire_slot(loop.state_dir, {"repo": CONFIG["repo"], "pr": n, "key": "key1"}, loop.cfg["model_cap"])
        if release is None:
            return {"outcome": "busy", "reason": f"no model slot ({(holder or {}).get('pr')})"}
        try:
            with self.guard:
                assert n not in self.on_pr, "one pull request is never reviewed by two workers"
                assert head not in self.on_head, "one head is never reviewed by two workers"
                self.on_pr.add(n)
                self.on_head.add(head)
                self.peak[0] = max(self.peak[0], len(self.on_pr))
                self.calls.append(n)
            self.in_call(n)
            time.sleep(0.01)
            with self.guard:
                self.on_pr.discard(n)
                self.on_head.discard(head)
        finally:
            release()
        verdict = self.verdicts.get(n, "pass")
        if verdict == "stop":
            res = loop._stop(ctx, head, f"key 1 failed on #{n}")
        elif verdict == "limit":
            res = loop._pause(ctx, head, "You've hit your 5-hour limit")
        else:
            st["done"] = {"head": head, "outcome": "ready", "at": pr_loop._now()}
            pr_loop._save_state(loop.state_dir, CONFIG["repo"], st)
            res = {"outcome": "ready"}
        self.after(n)
        return res


W = LOOP["parallel_reviews"]


def test_the_loops_width_of_pull_requests_is_reviewed_at_once_never_more_each_pull_request_and_head_by_one_worker(repo):
    assert W == 5, "the founder's width until 2026-12-10 (2026-11-19 record, addendum 2026-12-07; 3 after, decision A1)"
    assert pr_review.CONFIG["model_cap"] >= W, "each worker can hold a model slot (gate LW1)"
    assert pr_review.CONFIG["model_cap"] <= 5, "more than five slots is the founder's to say (gate LW1, addendum 2026-12-07)"
    r = repo()
    loop = r.loop()
    together = threading.Barrier(W, timeout=10)
    fake = FakeReviewers(loop, range(1, W + 3), in_call=lambda n: together.wait() if n <= W else None)
    results = loop.tick()
    assert fake.peak[0] == W, "the width at once, never more"
    assert sorted(fake.calls) == list(range(1, W + 3)), "every pull request reviewed once"
    assert [(x["pr"], x["outcome"]) for x in results] == [(n, "ready") for n in range(1, W + 3)], "results in the pass's order"
    for n in range(1, W + 3):
        st = pr_loop.load_state(r.state, CONFIG["repo"], n)
        assert st["pr"] == n and st["done"]["head"] == fake.heads[n] and st["stopped"] is None, "each state holds its own pull request"
    assert [x["outcome"] for x in loop.tick()] == ["skip"] * (W + 2) and len(fake.calls) == W + 2, "nothing more on finished heads"
    assert not list((r.state / "loop").glob(".*.tmp")), "no temporary state file is left"


def test_two_pull_requests_with_one_head_are_never_reviewed_at_once(repo):
    r = repo()
    loop = r.loop()
    heads = {1: "a" * 40, 2: "a" * 40, 3: "b" * 40, 4: "a" * 40}
    fake = FakeReviewers(loop, heads, heads=heads, in_call=lambda n: time.sleep(0.05))
    assert [x["outcome"] for x in loop.tick()] == ["ready"] * 4, "each pull request is still reviewed in the pass"
    assert sorted(fake.calls) == [1, 2, 3, 4]


def test_a_stop_on_one_pull_request_leaves_the_others_reviewed_and_unlabelled(repo):
    r = repo()
    loop = r.loop()
    together = threading.Barrier(3, timeout=10)
    fake = FakeReviewers(loop, range(1, 6), verdicts={2: "stop"}, in_call=lambda n: together.wait() if n <= 3 else None)
    results = loop.tick()
    assert [(x["pr"], x["outcome"]) for x in results] == [(1, "ready"), (2, "stopped"), (3, "ready"), (4, "ready"), (5, "ready")]
    assert fake.labels == {1: [], 2: ["needs-founder"], 3: [], 4: [], 5: []}, "only the stopped pull request is labelled"
    assert {n for n, kind, _ in fake.posts} == {2}, "and only it gets a comment"
    st2 = pr_loop.load_state(r.state, CONFIG["repo"], 2)
    assert st2["stopped"]["head"] == fake.heads[2] and st2["stopped"]["labeled"] and st2["done"] is None
    for n in (1, 3, 4, 5):
        st = pr_loop.load_state(r.state, CONFIG["repo"], n)
        assert st["stopped"] is None and st["done"]["head"] == fake.heads[n]
    again = loop.tick()
    assert [x["outcome"] for x in again] == ["skip"] * 5 and "needs-founder" in again[1]["reason"]
    assert len(fake.calls) == 5, "no model call on the second pass"


def test_a_rate_limit_in_one_worker_pauses_every_worker_and_every_later_pass(repo):
    r = repo()
    loop = r.loop()
    in_steps, written, first_pass = threading.Barrier(W, timeout=10), threading.Event(), [True]

    def before_call(n):
        # Pull requests 1 to W are in their steps together; the others reach their model call only
        # after 1 hit the limit and wrote the pause.
        if first_pass[0] and n <= W:
            in_steps.wait()
            if n != 1:
                assert written.wait(10)

    fake = FakeReviewers(loop, range(1, W + 2), verdicts={1: "limit"}, before_call=before_call,
                         after=lambda n: written.set() if n == 1 else None)
    results = loop.tick()
    first_pass[0] = False
    assert [(x["pr"], x["outcome"]) for x in results] == [(n, "paused") for n in range(1, W + 1)], "no new step after the limit"
    assert fake.calls == [1], "the other workers made no model call once the pause was written"
    assert json.loads(pause_file(r).read_text())["pr"] == 1
    assert all(not labels for labels in fake.labels.values()) and fake.posts == [], "a limit labels and posts nothing"
    assert [x["outcome"] for x in loop.tick()] == ["paused"] * (W + 1) and fake.calls == [1], "the next pass makes no call at all"
    fake.verdicts.clear()
    end_pause(r)
    assert [x["outcome"] for x in loop.tick()] == ["ready"] * (W + 1), "after the pause the same heads are reviewed"
    assert sorted(fake.calls) == [1] + list(range(1, W + 2))


def test_one_worker_gives_the_same_results_state_and_labels_as_the_full_width(repo, tmp_path):
    r = repo()

    def run(lc, state):
        loop = r.loop(loop=lc, state_dir=state)
        fake = FakeReviewers(loop, range(1, 7), verdicts={3: "stop", 5: "stop"})
        passes = [[(x["pr"], x["outcome"]) for x in loop.tick()] for _ in range(2)]
        states = []
        for n in range(1, 7):
            st = pr_loop.load_state(state, CONFIG["repo"], n)
            states.append((st["pr"], st["rounds"], st["seen"], st["last_fix_head"], (st["done"] or {}).get("head"),
                           {k: v for k, v in (st["stopped"] or {}).items() if k != "at"}))
        return passes, states, sorted(fake.calls), fake.labels, sorted(fake.posts), fake.peak[0]
    serial, full = run(SERIAL, tmp_path / "one"), run(LOOP, tmp_path / "full")
    assert serial[:5] == full[:5], "the same results, state, model calls, labels and comments"
    assert serial[5] == 1 and full[5] <= W, "one worker reviews one pull request at a time"


def test_concurrent_state_and_pause_writes_are_never_seen_half_written(tmp_path):
    state, repo_name = tmp_path / "state", CONFIG["repo"]
    big = {f"finding-{i:05d}": i for i in range(4000)}
    for n in (1, 2, 3):
        pr_loop._save_state(state, repo_name, {**pr_loop.load_state(state, repo_name, n), "seen": big, "rounds": 1})
    pause = pr_loop.pause_path(state)
    pr_loop._write_whole(pause, json.dumps({"until": "2999-01-01T00:00:00+00:00", "pr": 0, "reason": "x" * 50_000}))
    stop, bad = threading.Event(), []

    def writer(n):
        for k in range(150):
            pr_loop._save_state(state, repo_name, {"pr": n, "rounds": k, "seen": big, "last_fix_head": None, "done": None, "stopped": None})
            pr_loop._write_whole(pause, json.dumps({"until": "2999-01-01T00:00:00+00:00", "pr": n, "reason": "x" * (50_000 + k)}))

    def reader():
        while not stop.is_set():
            for n in (1, 2, 3):
                st = pr_loop.load_state(state, repo_name, n)
                if st["pr"] != n or st["seen"] != big:
                    bad.append(("state", n))
            if pr_loop.read_pause(state) is None:
                bad.append(("pause",))
    writers = [threading.Thread(target=writer, args=(n,)) for n in (1, 2, 3)]
    readers = [threading.Thread(target=reader) for _ in range(2)]
    for t in readers + writers:
        t.start()
    for t in writers:
        t.join(60)
    stop.set()
    for t in readers:
        t.join(60)
    assert bad == [], "a reader saw a half-written state or pause file"
    assert [pr_loop.load_state(state, repo_name, n)["rounds"] for n in (1, 2, 3)] == [149, 149, 149], "no update was lost"
    assert not list((state / "loop").glob(".*.tmp"))


def test_a_pause_written_mid_review_stops_the_next_model_call(repo, monkeypatch):
    # The other worker (or the Nirmaan loop) hits the limit while this review
    # runs: key 2 is not called, nothing is labelled, and key 1 is reused after.
    r = repo()
    original = pr_review.run_once

    def then_paused(binary, args, stdin, cwd, timeout_s):
        out = original(binary, args, stdin, cwd, timeout_s)
        if not pause_file(r).exists():
            pause_file(r).parent.mkdir(parents=True, exist_ok=True)
            pause_file(r).write_text(json.dumps({"until": "2999-01-01T00:00:00+00:00", "repo": "nirmaansoftware/Nirmaan", "pr": 9}))
        return out
    monkeypatch.setattr(pr_review, "run_once", then_paused)
    assert r.tick() == ["paused"] and len(r.calls()) == 1
    assert not r.labeled() and json.loads(pause_file(r).read_text())["pr"] == 9, "the other loop's pause is kept"
    end_pause(r)
    assert r.tick() == ["auto-merge"] and len(r.calls()) == 2, "key 1 reused, key 2 called once"


def test_a_failing_local_check_stops_without_pushing(repo):
    r = repo(reviews=[fail("bad")], fixes=[{"edits": {"src/app.py": "x\n", "FAIL_CHECK": "yes\n"}}])
    assert r.tick() == ["stopped"]
    assert "the local check dashes failed on the fix" in r.comments()[-1] and r.origin_head() == r.first_head


def test_a_person_pushing_mid_round_stops_the_round_without_overwriting_or_labelling(repo):
    r = repo(reviews=[fail("bad")])
    sh(r.work, "checkout", "-q", "feature")
    write(r.work, "src/human.py", "by hand\n")
    sh(r.work, "add", "-A")
    sh(r.work, "commit", "-qm", "human")
    human = sh(r.work, "rev-parse", "HEAD")
    sh(r.work, "push", "-q", "origin", "HEAD:refs/heads/human")
    sh(r.work, "checkout", "-q", "main")
    r.scenario([fail("bad")], [{"edits": {"src/app.py": "x\n"}, "human_move": {"git_dir": str(r.origin), "ref": "refs/heads/feature", "sha": human}}])
    assert r.tick() == ["head-moved"]
    assert r.origin_head() == human and not r.labeled()
    assert "fix round 1 not pushed" in r.comments()[-1] and r.st()["rounds"] == 0


def test_ci_failing_after_a_fix_stops_but_on_an_author_head_only_waits(repo, tmp_path):
    r = repo(reviews=[fail("bad")])
    r.github.ci = lambda sha: "success" if sha == r.first_head else "failure"
    assert r.tick() == ["fixed"]
    assert r.tick() == ["stopped"]
    assert "CI failed after fix round 1 (test failure" in r.comments()[-1] and r.labeled()


def test_ci_failing_on_the_author_head_waits_without_a_call(repo):
    r = repo(gh={"ci": lambda sha: "failure"})
    assert r.tick() == ["skip"]
    assert r.calls() == [] and r.github.posts == []


# --- Founder, hold and skips -----------------------------------------------------


def _change_github(w):
    write(w, ".github/workflows/x.yml", "name: x\n")


def _sys(call):
    return call["argv"][call["argv"].index("--system-prompt") + 1]


NEEDS = {"verdict": "needs-founder", "extra": {"founder_reasons": ["adds a paid runner"]}}


def test_founder_class_both_keys_and_the_proxy_pass_and_the_loop_takes_the_merge_path(repo):
    r = repo(change=_change_github)
    assert r.tick() == ["auto-merge"]
    assert r.github.merges and r.github.merges[0][-1] == r.first_head
    assert r.github.body == ("<!-- review:founder-class -->Founder class: control-plane (Control plane); the Founder Proxy (agent) "
                             "reviews it after key 2.<!-- /review:founder-class -->\n\nChanges line two."), "the driver declared the class in the body"
    reviews = [c for c in r.calls() if c["kind"] == "reviews"]
    assert len(reviews) == 3, "key 1, key 2, then the Founder Proxy"
    assert "SEAT-MARKER-founder-proxy" in _sys(reviews[2])
    assert reviews[2]["argv"][reviews[2]["argv"].index("--model") + 1] == "proxy-model"
    assert [p for p in r.github.posts if p["type"] == "check" and p["name"] == "review/executive"][-1]["state"] == "success"
    assert "both keys and the Founder Proxy (agent) passed" in r.comments()[-1]
    assert not any("waits for the founder's GitHub approval" in c for c in r.comments())
    assert next(l for l in r.log() if l.get("event") == "reviewed")["proxy"] == "pass"
    assert r.tick() == ["skip"]


def test_a_pull_request_in_no_founder_class_never_calls_the_proxy(repo):
    r = repo()
    assert r.tick() == ["auto-merge"]
    assert len(r.calls()) == 2
    assert not any("SEAT-MARKER-founder-proxy" in _sys(c) for c in r.calls())
    assert next(l for l in r.log() if l.get("event") == "reviewed")["proxy"] == "not run"


def test_proxy_fail_sends_its_findings_to_the_fixer_and_the_new_head_is_reviewed_again(repo):
    r = repo(change=_change_github, reviews=[{"verdict": "pass"}, {"verdict": "pass"}, fail("Attribution names a person, not Nirmaan"), {"verdict": "pass"}],
             fixes=[{"edits": {"src/app.py": "one by Nirmaan\n"}}])
    assert r.tick() == ["fixed"]
    fixer = next(c for c in r.calls() if c["kind"] == "fixes")
    assert '"key": "proxy"' in fixer["stdin"] and '"team": "founder-proxy"' in fixer["stdin"]
    assert "Attribution names a person" in fixer["stdin"]
    assert not r.labeled()
    assert r.tick() == ["auto-merge"]
    reviews = [c for c in r.calls() if c["kind"] == "reviews"]
    assert "SEAT-MARKER-founder-proxy" in _sys(reviews[-1]), "the proxy reviews the new head too"


def test_proxy_needs_founder_labels_and_stops_then_the_founders_approval_and_label_removal_merge_without_new_calls(repo):
    r = repo(change=_change_github, reviews=[{"verdict": "pass"}, {"verdict": "pass"}, NEEDS])
    assert r.tick() == ["stopped"]
    assert r.labeled() and r.github.merges == []
    assert not [c for c in r.calls() if c["kind"] == "fixes"], "what the founder keeps never goes to the fixer"
    assert "the Founder Proxy (agent) returned needs-founder: adds a paid runner" in r.comments()[-1]
    assert [p for p in r.github.posts if p["type"] == "check" and p["name"] == "review/executive"][-1]["state"] == "pending"
    n = len(r.calls())
    assert r.tick() == ["skip"]
    r.github.labels = []
    assert r.tick() == ["stopped"], "label removed without the founder's approval: stops again"
    r.github.labels = []
    r.github.reviews.append({"login": "nirmaansoftware", "state": "APPROVED", "commit_id": r.first_head})
    assert r.tick() == ["auto-merge"]
    assert len(r.calls()) == n, "cached verdicts: no new model call"
    assert [p for p in r.github.posts if p["type"] == "check" and p["name"] == "review/executive"][-1]["state"] == "success"
    assert "the founder's own GitHub review approves the changes the Founder Proxy (agent) sent to the founder" in r.comments()[-1]


def test_proxy_deferred_without_its_seat_on_main_stops_and_never_merges(repo):
    r = repo(change=_change_github)
    sh(r.work, "rm", "-q", "council/founder-proxy.md")
    sh(r.work, "commit", "-qm", "drop proxy seat")
    sh(r.work, "push", "-q", "origin", "main")
    assert r.tick() == ["stopped"]
    assert r.labeled() and r.github.merges == []
    assert "review deferred (Founder Proxy: seat file missing on main" in r.comments()[-1]


@pytest.mark.parametrize("gh", [{"labels": ["hold"]}, {"labels": ["needs-founder"]}, {"draft": True}, {"author": "nirmaansoftware"},
                                {"ci": lambda sha: "pending"}])
def test_hold_needs_founder_drafts_other_authors_and_pending_ci_call_nothing_and_post_nothing(repo, gh):
    r = repo(gh=gh)
    assert r.tick()[0] in ("skip", "wait")
    assert r.calls() == [] and r.github.posts == []


def test_a_merge_conflict_stops_and_removing_the_label_resumes(repo):
    r = repo(gh={"mergeable": False})
    assert r.tick() == ["stopped"]
    assert "merge conflict" in r.comments()[-1]
    r.github.mergeable, r.github.labels = True, []
    assert r.tick() == ["auto-merge"]


def _slot_names():
    """Every model slot of the cap (5 until 2026-12-10, then 3: council record 2026-11-19-parallel-keys.md,
    addendum 2026-12-07): slot 0 is review.lock, slot n model-slot-<n>.lock."""
    return ["review.lock"] + [f"model-slot-{k}.lock" for k in range(1, pr_review.CONFIG["model_cap"])]


def test_every_model_slot_held_elsewhere_makes_the_step_busy_and_one_free_slot_is_enough(repo):
    r = repo()
    held = [pr_review.acquire_lock(r.state, {"repo": "nirmaansoftware/Nirmaan", "pr": 9}, name=name)[0]
            for name in _slot_names()]
    assert r.tick() == ["busy"] and r.calls() == [], "every slot of the cap taken: no model call"
    held[1]()
    assert r.tick() == ["auto-merge"], "the shared review.lock held (the Nirmaan loop reviewing): this loop takes slot 1"
    for k, release in enumerate(held):
        if k != 1:
            release()
    assert not any((r.state / n).exists() for n in _slot_names())


def test_a_model_slot_is_held_for_each_review_call_and_the_fixer_call_and_free_during_the_local_checks(repo, monkeypatch):
    r = repo(reviews=[fail("bad"), {"verdict": "pass"}], fixes=[{"edits": {"src/app.py": "fixed\n"}}])
    slots = [r.state / "review.lock", r.state / "model-slot-1.lock"]
    seen, original = [], pr_review.run_once

    def watched(binary, args, stdin, cwd, timeout_s):
        seen.append(("fixer" if "Edit(./**)" in " ".join(args) else "review", sum(p.exists() for p in slots)))
        return original(binary, args, stdin, cwd, timeout_s)
    monkeypatch.setattr(pr_review, "run_once", watched)
    check = {"name": "lock", "when": ["**"], "run": [["{python}", "-c",
             f"import os, sys; sys.exit(1 if any(os.path.exists(p) for p in {[str(p) for p in slots]!r}) else 0)"]]}
    assert r.tick(loop={**LOOP, "checks": [check]}) == ["fixed"], "the local check ran with every slot free"
    assert r.tick() == ["auto-merge"]
    assert seen == [("review", 1), ("fixer", 1), ("review", 1), ("review", 1)], "one slot per model call, the fixer's too"
    assert not any(p.exists() for p in slots)


def test_a_lock_held_elsewhere_between_key1_and_key2_ends_the_step_and_the_next_pass_reuses_key1(repo, monkeypatch):
    r = repo()
    original, other = pr_review.run_once, {}

    def then_taken(binary, args, stdin, cwd, timeout_s):
        out = original(binary, args, stdin, cwd, timeout_s)
        if not other:
            other["release"] = None  # taken once the call has released it
        return out
    monkeypatch.setattr(pr_review, "run_once", then_taken)
    real_acquire = pr_review.acquire_lock

    def acquire(state_dir, owner, *a, **kw):
        if other.get("release") is None and "release" in other and kw.get("name", "review.lock") == "review.lock":
            # Every model slot of the cap taken elsewhere (the Nirmaan loop and hand runs).
            held = [real_acquire(state_dir, {"repo": "nirmaansoftware/Nirmaan", "pr": 9}, name=name)[0]
                    for name in _slot_names()]
            other["release"] = lambda: [h() for h in held]
        return real_acquire(state_dir, owner, *a, **kw)
    monkeypatch.setattr(pr_review, "acquire_lock", acquire)
    assert r.tick() == ["busy"] and len(r.calls()) == 1, "key 1 ran; key 2 met the lock held elsewhere"
    other["release"]()
    monkeypatch.setattr(pr_review, "acquire_lock", real_acquire)
    assert r.tick() == ["auto-merge"]
    assert len(r.calls()) == 2, "key 1 reused from the cache, key 2 called once"
    assert any(l.get("key") == 1 and l["outcome"] == "reused" for l in r.log())


def test_one_pass_at_a_time_per_repository(repo):
    r = repo()
    release, _ = pr_review.acquire_lock(r.state, {"repo": CONFIG["repo"], "by": "another pass"},
                                        name=f"loop-{CONFIG['repo'].replace('/', '_')}.lock")
    assert r.tick() == [] and r.calls() == []
    release()
    assert r.tick() == ["auto-merge"]


def test_no_post_commits_the_fix_locally_and_never_pushes(repo):
    r = repo(reviews=[fail("bad")])
    assert r.tick(post="none") == ["fixed-not-pushed"]
    assert r.origin_head() == r.first_head and r.github.posts == []


# --- Behind main -----------------------------------------------------------------


def update_args(head):
    return ["api", "-X", "PUT", f"repos/{CONFIG['repo']}/pulls/1/update-branch", "-f", f"expected_head_sha={head}"]


def is_merge_of(r, sha, head):
    parents = sh(r.origin, "rev-list", "--parents", "-n", "1", sha).split()[1:]
    return parents == [head, sh(r.origin, "rev-parse", "refs/heads/main")]


def test_a_branch_behind_main_is_updated_with_a_merge_commit_before_the_review_then_the_new_head_is_reviewed(repo):
    r = repo()
    r.advance_main()
    assert r.tick() == ["updated"]
    assert r.github.updates == [update_args(r.first_head)], "update-branch with the gh login, pinned to the head it saw"
    assert r.calls() == [], "no review of the stale head"
    new = r.origin_head()
    assert is_merge_of(r, new, r.first_head), "main merged into the branch"
    assert "Automated loop: branch updated" in r.comments()[-1] and "behind `main`" in r.comments()[-1]
    assert not r.labeled()
    assert r.tick() == ["auto-merge"]
    assert r.github.merges[0][-1] == new
    assert [l["event"] for l in r.log() if l.get("kind") == "loop"] == ["updated", "ci-green-seen", "review", "verdict-posted",
                                                                         "reviewed", "auto-merge"]


def test_while_github_makes_the_merge_commit_the_next_pass_waits_and_does_not_ask_again(repo):
    r = repo()
    r.advance_main()
    r.github.update_async = True
    assert r.tick() == ["updated"]
    assert r.tick() == ["wait"]
    assert len(r.github.updates) == 1 and r.calls() == []


def test_founder_class_behind_main_is_updated_first_then_both_keys_and_the_proxy_review_the_new_head(repo):
    r = repo(change=_change_github)
    r.advance_main()
    assert r.tick() == ["updated"]
    assert r.calls() == [], "no review of the stale head"
    new = r.origin_head()
    assert r.tick() == ["auto-merge"]
    assert r.github.merges[0][-1] == new
    reviews = [c for c in r.calls() if c["kind"] == "reviews"]
    assert len(reviews) == 3 and all(f"Head SHA: {new}" in c["stdin"] for c in reviews)


def test_founder_class_main_moves_during_the_review_so_the_loop_updates_instead_of_merging(repo):
    r = repo(change=_change_github)
    moved = []

    def when():
        if not moved and len(r.calls()) >= 3:
            moved.append(1)
            r.advance_main()
        return False
    r.github.behind_when = when
    assert r.tick() == ["updated"]
    assert len(r.calls()) == 3, "both keys and the proxy ran on the old head"
    assert r.github.merges == []
    r.github.behind_when = None
    assert r.tick() == ["auto-merge"]
    assert r.github.merges[0][-1] == r.origin_head()


def test_a_failed_update_stops_with_needs_founder(repo):
    r = repo()
    r.advance_main()
    r.github.update_error = "gh: merge conflict between base and head (HTTP 422)"
    assert r.tick() == ["stopped"]
    assert r.labeled() and "could not update the branch with main" in r.comments()[-1]
    assert r.origin_head() == r.first_head and r.calls() == []


def test_a_push_just_before_the_update_drops_the_step_without_a_label(repo, tmp_path):
    r = repo()
    r.advance_main()

    def human():
        w = tmp_path / "human"
        sh(tmp_path, "clone", "-q", "-b", "feature", str(r.origin), str(w))
        sh(w, "config", "user.email", "h@example.com")
        sh(w, "config", "user.name", "Human")
        write(w, "src/human.py", "by hand\n")
        sh(w, "add", "-A")
        sh(w, "commit", "-qm", "human")
        sh(w, "push", "-q", "origin", "feature")
        r.github.before_update = None
    r.github.before_update = human
    assert r.tick() == ["head-moved"]
    assert r.origin_head() != r.first_head
    assert not r.labeled() and not any("stopped" in c for c in r.comments())


def test_no_post_never_updates_a_branch(repo):
    r = repo()
    r.advance_main()
    r.tick(post="none")
    assert r.github.updates == [] and r.origin_head() == r.first_head


# --- Carrying passing verdicts across the loop's merge of main ----------------------
#
# main's ruleset requires branches to be up to date (strict, on since 2026-11-23), so every
# move of main makes each open pull request "behind" and the loop merges main into it. A
# passing verdict on the head before that merge carries to the merge only when every carry
# condition of pr_review.carry_basis holds; anything else is reviewed from scratch.


def _main_commit(r, rel, text):
    """A commit on main in origin writing `rel`; the branch is then behind."""
    w = r.work
    sh(w, "checkout", "-q", "main")
    sh(w, "pull", "-q", "origin", "main")
    write(w, rel, text)
    sh(w, "add", "-A")
    sh(w, "commit", "-qm", f"main changes {rel}")
    sh(w, "push", "-q", "origin", "main")
    r.github.behind = True


def _main_moves_after(r, calls, move=None):
    """main moves once the review has made `calls` model calls, so the loop updates
    the branch instead of merging it."""
    moved = []

    def when():
        if not moved and len(r.calls()) >= calls:
            moved.append(sh(r.origin, "rev-parse", "refs/heads/main"))
            (move or r.advance_main)()
        return False
    r.github.behind_when = when
    return moved


def _carried(r):
    return [l for l in r.log() if l.get("outcome") == "carried"]


def _refused(r):
    return [l for l in r.log() if l.get("outcome") == "carry-refused"]


def _refused_key1(r):
    """The conditions key 1 was refused on; key 2 is then refused at least on "upstream"."""
    refused = _refused(r)
    assert refused and all("upstream" in l["conditions"] for l in refused if l["key"] == 2)
    return {c for l in refused if l["key"] == 1 for c in l["conditions"]}


def _author_push(r, tmp_path, then):
    w = tmp_path / "author"
    sh(tmp_path, "clone", "-q", "-b", "feature", str(r.origin), str(w))
    sh(w, "config", "user.email", "agent@example.com")
    sh(w, "config", "user.name", "Agent")
    then(w)
    sh(w, "push", "-q", "origin", "feature")
    shutil.rmtree(w)


def test_passing_verdicts_carry_across_the_loops_merge_of_main_with_a_note_and_a_log_line(repo):
    r = repo()
    moved = _main_moves_after(r, 2)
    assert r.tick() == ["updated"]
    r.github.behind_when = None
    reviewed_main, new = moved[0], r.origin_head()
    assert r.tick() == ["auto-merge"]
    assert len(r.calls()) == 2, "no new model call: both keys carried"
    assert r.github.merges[0][-1] == new
    assert [(l["key"], l["head"], l["from_head"], l["from_main"], l["verdict"]) for l in _carried(r)] == [
        (1, new, r.first_head, reviewed_main, "pass"), (2, new, r.first_head, reviewed_main, "pass")]
    on_new = [c for c in r.comments() if c.startswith("<!-- nirmaan-pr-review key=") and f"head={new}" in c.split("\n")[0]]
    assert len(on_new) == 2
    for c in on_new:
        assert f"Verdict carried from head {r.first_head}" in c and f"main {reviewed_main}" in c
        assert "update-branch merge" in c and "the required CI ran on this head" in c
    checks = [(p["name"], p["state"]) for p in r.github.posts if p["type"] == "check"][-2:]
    assert checks == [("review/team-lead", "success"), ("review/executive", "success")]
    assert not _refused(r)


def test_a_founder_class_pull_request_carries_both_keys_and_the_founder_proxy(repo):
    r = repo(change=_change_github)
    _main_moves_after(r, 3)
    assert r.tick() == ["updated"]
    r.github.behind_when = None
    assert r.tick() == ["auto-merge"]
    assert len(r.calls()) == 3, "the pull request's own control-plane file does not stop the carry"
    assert [l["key"] for l in _carried(r)] == [1, 2, "proxy"]
    assert "Verdict carried from head" in [c for c in r.comments() if "Founder Proxy (agent), acting" in c][-1]


def test_carry_follows_several_loop_merges_while_ci_runs(repo):
    r = repo()
    _main_moves_after(r, 2)
    assert r.tick() == ["updated"]
    r.github.behind_when = None
    once = r.origin_head()
    r.github.ci = lambda sha: "pending" if sha == once else "success"
    r.advance_main()
    assert r.tick() == ["updated"], "main moved again before the merged head was reviewed"
    twice = r.origin_head()
    assert twice != once and r.tick() == ["auto-merge"]
    assert len(r.calls()) == 2
    assert {(l["head"], l["from_head"]) for l in _carried(r)} == {(twice, r.first_head)}


def test_ci_is_never_carried_the_new_head_waits_for_its_own_required_ci(repo):
    r = repo()
    _main_moves_after(r, 2)
    assert r.tick() == ["updated"]
    r.github.behind_when = None
    new = r.origin_head()
    r.github.ci = lambda sha: "pending" if sha == new else "success"
    assert r.tick() == ["wait"] and not _carried(r)
    r.github.ci = lambda sha: "failure" if sha == new else "success"
    assert r.tick() == ["skip"] and not _carried(r) and r.github.merges == []
    r.github.ci = lambda sha: "success"
    assert r.tick() == ["auto-merge"] and len(_carried(r)) == 2 and len(r.calls()) == 2


def test_no_carry_when_the_author_merged_main_into_the_branch_themselves(repo, tmp_path):
    r = repo(gh={"auto_merge_allowed": "false"})
    assert r.tick() == ["ready"]
    r.advance_main()
    r.github.update_async = True
    assert r.tick() == ["updated"] and r.origin_head() == r.first_head, "the loop asked; GitHub has not merged yet"
    _author_push(r, tmp_path, lambda w: sh(w, "merge", "-q", "--no-ff", "--no-edit", "origin/main"))
    r.github.behind = False
    assert r.tick() == ["ready"]
    assert len(r.calls()) == 4 and not _carried(r), "a merge commit the author made is reviewed from scratch"
    assert _refused_key1(r) == {"loop-merge"}


def test_no_carry_when_the_author_pushed_a_commit_after_the_loops_merge(repo, tmp_path):
    r = repo()
    _main_moves_after(r, 2)
    assert r.tick() == ["updated"]
    r.github.behind_when = None
    _author_push(r, tmp_path, lambda w: sh(w, "commit", "-q", "--allow-empty", "-m", "author"))
    assert r.tick() == ["auto-merge"]
    assert len(r.calls()) == 4 and not _carried(r)
    assert _refused_key1(r) == {"loop-merge"}


def test_no_carry_when_the_pull_requests_diff_changed_on_the_merge(repo):
    # main changed the pull request's file before the review (the branch was not yet
    # reported behind), so the merge changes the diff even though main's later move does not
    # touch that file.
    r = repo(gh={"auto_merge_allowed": "false"})
    _main_commit(r, "src/app.py", "one\ntwo\nthree\n\nfour\n")
    r.github.behind = False
    assert r.tick() == ["ready"]
    r.advance_main()
    assert r.tick() == ["updated"]
    assert r.tick() == ["ready"]
    assert len(r.calls()) == 4 and not _carried(r)
    assert _refused_key1(r) == {"same-diff"}


def test_no_carry_when_main_touched_a_file_of_the_pull_request(repo):
    r = repo()
    _main_moves_after(r, 2, lambda: _main_commit(r, "src/app.py", "one\ntwo\nthree\n\nfour\n"))
    assert r.tick() == ["updated"]
    r.github.behind_when = None
    assert r.tick() == ["auto-merge"]
    assert len(r.calls()) == 4 and not _carried(r)
    refused = _refused(r)
    assert refused and all("main-delta" in l["conditions"] for l in refused)
    assert "src/app.py" in refused[0]["detail"]


@pytest.mark.parametrize("rel, text", [
    ("council/README.md", "# Council\n"),
    ("council/chair.md", "# chair\nSEAT-MARKER-chair\n\n## In a review (key 1)\nREVIEW-MARKER-chair\nmore\n"),
    (".github/review-teams.yml", MAP + "# a comment\n"),
    (".github/CODEOWNERS", "* @someone\n"),
    (".github/workflows/ci.yml", "name: ci\n"),
])
def test_no_carry_when_main_touched_a_review_control_file(repo, rel, text):
    r = repo()
    _main_moves_after(r, 2, lambda: _main_commit(r, rel, text))
    assert r.tick() == ["updated"]
    r.github.behind_when = None
    assert r.tick() == ["auto-merge"]
    assert len(r.calls()) == 4 and not _carried(r)
    refused = _refused(r)
    assert _refused_key1(r) == {"main-delta"}
    assert rel in refused[0]["detail"]


def test_an_earlier_fail_verdict_never_carries(repo):
    r = repo(gh={"auto_merge_allowed": "false"})
    assert r.tick() == ["ready"]
    cache = r.state / "verdicts" / CONFIG["repo"].replace("/", "_") / "pr-1"
    k1 = next(cache.glob(f"{r.first_head}-*-k1-*.json"))
    k1.write_text(json.dumps({**json.loads(k1.read_text()), "status": "fail"}))
    r.advance_main()
    assert r.tick() == ["updated"]
    assert r.tick() == ["ready"]
    assert len(r.calls()) == 4, "key 1 reviewed again, so key 2 is too: it never passes on key-1 results it did not judge"
    assert not _carried(r)
    assert [(l["key"], l["conditions"]) for l in _refused(r)] == [(1, ["pass"]), (2, ["upstream"])]


def test_a_newer_verdict_that_is_not_a_pass_wins_over_an_older_pass_on_the_same_head(repo):
    # A pass on the head against main M1, then a fail on the same head against M2 (a run
    # by hand): the newest review of that head is the fail, so nothing carries.
    r = repo(gh={"auto_merge_allowed": "false"})
    assert r.tick() == ["ready"] and len(r.calls()) == 2
    r.advance_main()
    r.scenario([fail("bad")], [])
    got = pr_review.run_review(str(r.work), 1, r.github, "none", str(r.bin), r.state, {"key1": "k1", "key2": "k2"}, 30, 0,
                               config=CONFIG, sleep=lambda s: None, out=lambda s: None, fresh=True)
    assert got["exit"] == pr_review.EXIT_OK and got["key1"][0]["status"] == "fail" and len(r.calls()) == 3
    r.scenario([{"verdict": "pass"}], [])
    assert r.tick() == ["updated"]
    assert r.tick() == ["ready"]
    assert len(r.calls()) == 5 and not _carried(r), "the older pass against M1 never carries over the newer fail"
    assert [(l["key"], l["conditions"]) for l in _refused(r)] == [(1, ["pass"]), (2, ["pass", "upstream"])]


def test_an_earlier_needs_founder_verdict_never_carries_the_proxy_runs_again(repo):
    r = repo(change=_change_github, reviews=[{"verdict": "pass"}, {"verdict": "pass"}, NEEDS])
    assert r.tick() == ["stopped"] and len(r.calls()) == 3
    r.advance_main()
    r.github.labels = []
    assert r.tick() == ["updated"]
    assert r.tick() == ["stopped"]
    assert len(r.calls()) == 4, "the Founder Proxy ran again on the merged head"
    assert [l["key"] for l in _carried(r)] == [1, 2]
    assert [(l["key"], l["conditions"]) for l in _refused(r)] == [("proxy", ["pass"])]


def test_a_review_run_by_hand_never_carries(repo):
    r = repo()
    _main_moves_after(r, 2)
    assert r.tick() == ["updated"]
    r.github.behind_when = None
    got = pr_review.run_review(str(r.work), 1, r.github, "none", str(r.bin), r.state, {"key1": "k1", "key2": "k2"}, 30, 0,
                               config=CONFIG, sleep=lambda s: None, out=lambda s: None)
    assert got["exit"] == pr_review.EXIT_OK and len(r.calls()) == 4 and not _carried(r)


@pytest.mark.parametrize("path, control", [
    ("council/README.md", True), ("council/security.md", True), ("council/records/2026-10-17-teams-and-pr-review.md", True),
    (".github/review-teams.yml", True), (".github/workflows/ci.yml", True), (".github/CODEOWNERS", True), ("CODEOWNERS", True),
    ("docs/CODEOWNERS", True), ("scripts/pr_review.py", True), ("scripts/pr_loop.py", True), ("scripts/review_map.py", True),
    ("scripts/loop_cloud.py", True), ("CLAUDE.md", True), (".claude/agents/x.md", True), ("docs/REVIEW_MECHANISM.md", True),
    ("src/app.py", False), ("scripts/pr_review_notes.py", False), ("councils/x.md", False), ("evals/results/x.json", False),
])
def test_the_review_control_files(path, control):
    assert pr_review.carry_control(path, pr_review.CONFIG) is control


# --- The generated levels file ------------------------------------------------------

# A stand-in for scripts/capability_levels.py: one JSON line per record file.
GEN = """import json, pathlib, sys
text = json.dumps({p.name: p.read_text().strip() for p in sorted(pathlib.Path("records").glob("*.txt"))}, indent=1, sort_keys=True) + "\\n"
out = pathlib.Path("capability/levels.json")
if "--check" in sys.argv:
    sys.exit(0 if out.is_file() and out.read_text() == text else 1)
out.parent.mkdir(exist_ok=True)
out.write_text(text)
"""
LEVELS = "capability/levels.json"
GENERATED = {**LOOP, "generated": {"path": LEVELS, "write": [["{python}", "gen.py", "--write"]],
                                   "check": [["{python}", "gen.py", "--check"]]}}


def regen(w):
    subprocess.run([sys.executable, "gen.py", "--write"], cwd=w, check=True)


def levels_repo(repo, feature: dict, main: dict, main_regen=True):
    """Main and the branch each add files under records/ (and anything else in the
    dicts) after a base with the generator and its file; each regenerates it,
    main only with main_regen."""
    r = repo()
    w = r.work
    sh(w, "checkout", "-q", "main")
    write(w, "gen.py", GEN)
    write(w, "records/m.txt", "m\n")
    regen(w)
    sh(w, "add", "-A")
    sh(w, "commit", "-qm", "base with the generated file")
    sh(w, "push", "-q", "origin", "main")
    sh(w, "checkout", "-qB", "feature", "main")
    for rel, text in feature.items():
        write(w, rel, text)
    regen(w)
    sh(w, "add", "-A")
    sh(w, "commit", "-qm", "the branch adds a record")
    sh(w, "push", "-qf", "origin", "feature")  # the test's own origin: the fixture's first head is replaced
    r.first_head = sh(w, "rev-parse", "HEAD")
    sh(w, "checkout", "-q", "main")
    for rel, text in main.items():
        write(w, rel, text)
    if main_regen:
        regen(w)
    sh(w, "add", "-A")
    sh(w, "commit", "-qm", "main moves")
    sh(w, "push", "-q", "origin", "main")
    return r


def conflicts(r) -> list[str]:
    proc = subprocess.run(["git", "merge-tree", "--write-tree", "--name-only", "refs/heads/feature", "refs/heads/main"],
                          cwd=r.origin, capture_output=True, text=True)
    assert proc.returncode == 1, "the branch really conflicts with main"
    return sorted(set(proc.stdout.split("\n\n")[0].splitlines()[1:]))


def expected_levels(r, sha):
    """What the generator gives for the tree at sha."""
    names = sh(r.origin, "ls-tree", "--name-only", sha, "records/").split()
    return json.dumps({Path(p).name: sh(r.origin, "show", f"{sha}:{p}").strip() for p in sorted(names)}, indent=1, sort_keys=True) + "\n"


def test_a_conflict_only_in_the_generated_levels_file_is_resolved_by_the_loop_as_a_branch_update(repo):
    r = levels_repo(repo, {"records/z.txt": "z\n"}, {"records/a.txt": "a\n"})
    assert conflicts(r) == [LEVELS]
    r.github.mergeable = False
    assert r.tick(loop=GENERATED) == ["updated"]
    new = r.origin_head()
    assert is_merge_of(r, new, r.first_head), "main merged into the branch: a merge commit, not a rebase"
    assert sh(r.origin, "show", f"{new}:{LEVELS}") == expected_levels(r, new).rstrip("\n")
    assert '"a.txt"' in expected_levels(r, new) and '"z.txt"' in expected_levels(r, new)
    assert sh(r.origin, "diff", "--name-only", f"{new}^1", new).split() == [LEVELS, "records/a.txt"], "only main's changes and the file"
    body = r.comments()[-1]
    assert "Automated loop: branch updated" in body and "only file in a merge conflict with main" in body
    assert "not a fix round" in body
    assert not r.labeled() and r.calls() == [], "no stop, no review of the stale head, no fixer"
    assert r.st()["rounds"] == 0 and r.st()["last_fix_head"] is None and r.st()["stopped"] is None
    assert [(l["event"], l.get("how")) for l in r.log() if l.get("kind") == "loop"] == [("updated", "generated")]
    r.github.mergeable = True
    assert r.tick(loop=GENERATED) == ["auto-merge"]
    assert r.github.merges[0][-1] == new


REJECTED = "To origin\n ! [remote rejected] abc1234 -> feature (failed)\nerror: failed to push some refs to 'origin'\n"


def fail_pushes(monkeypatch, stderr, times):
    """The loop's push of the branch update fails `times` times with `stderr`, then goes through."""
    real, seen = pr_loop._git, {"pushes": 0, "fetches": 0}

    def git(cwd, *args, **kw):
        if args and args[0] == "fetch":
            seen["fetches"] += 1
        if args and args[0] == "push":
            seen["pushes"] += 1
            if seen["pushes"] <= times:
                raise subprocess.CalledProcessError(1, ["git", *args], "", stderr)
        return real(cwd, *args, **kw)
    monkeypatch.setattr(pr_loop, "_git", git)
    return seen


def test_a_reasonless_push_rejection_of_the_branch_update_is_fetched_and_pushed_once_more(repo, monkeypatch):
    r = levels_repo(repo, {"records/z.txt": "z\n"}, {"records/a.txt": "a\n"})
    r.github.mergeable = False
    seen = fail_pushes(monkeypatch, REJECTED, 1)
    assert r.tick(loop=GENERATED) == ["updated"]
    assert seen["pushes"] == 2 and seen["fetches"] >= 1
    assert is_merge_of(r, r.origin_head(), r.first_head)
    assert not r.labeled() and not r.st().get("transient")


def test_a_reasonless_push_rejection_twice_backs_off_and_stops_only_after_the_retry_limit(repo, monkeypatch):
    r = levels_repo(repo, {"records/z.txt": "z\n"}, {"records/a.txt": "a\n"})
    r.github.mergeable = False
    fail_pushes(monkeypatch, REJECTED, 10**6)
    assert r.tick(loop=GENERATED) == ["retry"]
    assert not r.labeled() and r.st()["stopped"] is None and r.st()["transient"]["count"] == 1
    assert r.tick(loop=GENERATED) == ["backoff"]
    for n in range(2, GENERATED["transient_retries"] + 1):
        expire_backoff(r)
        assert r.tick(loop=GENERATED) == ["retry"] and r.st()["transient"]["count"] == n
    expire_backoff(r)
    assert r.tick(loop=GENERATED) == ["stopped"]
    assert "the push failed" in r.comments()[-1] and "still failing after" in r.comments()[-1]
    assert r.origin_head() == r.first_head


def test_a_push_error_with_a_reason_still_stops_the_branch_update_at_once(repo, monkeypatch):
    r = levels_repo(repo, {"records/z.txt": "z\n"}, {"records/a.txt": "a\n"})
    r.github.mergeable = False
    seen = fail_pushes(monkeypatch, "remote: error: GH006: Protected branch update failed\n ! [remote rejected] abc -> feature (protected branch hook declined)\n", 10**6)
    assert r.tick(loop=GENERATED) == ["stopped"]
    assert seen["pushes"] == 1 and r.labeled() and not r.st().get("transient")
    assert "the push failed" in r.comments()[-1]


def test_a_merge_call_refused_for_a_conflict_only_in_the_generated_file_is_a_branch_update_not_a_stop(repo):
    r = levels_repo(repo, {"records/z.txt": "z\n"}, {"records/a.txt": "a\n"})
    r.github.mergeable = True  # the loop looked before main moved
    r.github.conflict_on_merge = True
    assert r.tick(loop=GENERATED) == ["updated"]
    assert len(r.github.merges) == 1
    new = r.origin_head()
    assert is_merge_of(r, new, r.first_head)
    assert sh(r.origin, "show", f"{new}:{LEVELS}") == expected_levels(r, new).rstrip("\n")
    assert not r.labeled() and r.st()["stopped"] is None
    assert not any("Automated loop stopped" in c for c in r.comments())
    r.github.conflict_on_merge = False
    r.github.mergeable = True
    assert r.tick(loop=GENERATED) == ["auto-merge"]
    assert r.github.merges[-1][-1] == new


def test_a_merge_call_refused_for_a_conflict_in_another_file_too_still_stops(repo):
    r = levels_repo(repo, {"records/z.txt": "z\n", "src/app.py": "by the branch\n"}, {"records/a.txt": "a\n", "src/app.py": "by main\n"})
    r.github.mergeable = True
    r.github.conflict_on_merge = True
    assert r.tick(loop=GENERATED) == ["stopped"]
    assert r.labeled() and r.origin_head() == r.first_head
    assert "gh pr merge --auto failed" in r.comments()[-1]


def test_a_conflict_that_includes_another_file_still_stops(repo):
    r = levels_repo(repo, {"records/z.txt": "z\n", "src/app.py": "by the branch\n"}, {"records/a.txt": "a\n", "src/app.py": "by main\n"})
    assert conflicts(r) == [LEVELS, "src/app.py"]
    r.github.mergeable = False
    assert r.tick(loop=GENERATED) == ["stopped"]
    assert r.labeled() and r.origin_head() == r.first_head
    assert "merge conflict with main (capability/levels.json, src/app.py)" in r.comments()[-1]
    assert r.calls() == []


def test_a_conflict_github_reports_that_the_merge_does_not_show_still_stops(repo):
    r = levels_repo(repo, {"records/z.txt": "z\n"}, {"src/other.py": "main moved\n"})
    r.github.mergeable = False
    assert r.tick(loop=GENERATED) == ["stopped"]
    assert r.labeled() and r.origin_head() == r.first_head and "merge conflict with main" in r.comments()[-1]


def test_ci_failing_with_the_generated_file_stale_on_the_merge_with_main_is_updated_by_the_loop(repo):
    # Main adds a record the branch's regenerated file does not hold; git merges the two cleanly.
    r = levels_repo(repo, {"records/z.txt": "z\n"}, {"records/a.txt": "a\n"}, main_regen=False)
    r.github.ci = lambda sha: "failure" if sha == r.first_head else "success"
    assert r.tick(loop=GENERATED) == ["updated"]
    new = r.origin_head()
    assert is_merge_of(r, new, r.first_head)
    assert sh(r.origin, "show", f"{new}:{LEVELS}") == expected_levels(r, new).rstrip("\n") and '"a.txt"' in expected_levels(r, new)
    assert "CI failed and capability/levels.json was stale on the merge with main" in r.comments()[-1]
    assert not r.labeled() and r.st()["rounds"] == 0
    assert r.tick(loop=GENERATED) == ["auto-merge"]


def test_ci_failing_for_another_reason_keeps_todays_behaviour_and_is_tried_once_per_head(repo, monkeypatch):
    r = levels_repo(repo, {"records/z.txt": "z\n"}, {"src/other.py": "main moved\n"})
    r.github.ci = lambda sha: "failure"
    assert r.tick(loop=GENERATED) == ["skip"]
    assert r.origin_head() == r.first_head and r.github.posts == []
    assert r.st()["generated_tried"]["head"] == r.first_head
    made = []
    monkeypatch.setattr(pr_loop.Loop, "_head_worktree", lambda *a: made.append(a))
    assert r.tick(loop=GENERATED) == ["skip"] and made == [], "the same head and main are not tried again"


def test_in_github_actions_the_generator_and_its_check_run_as_the_check_account_in_a_clone(repo, monkeypatch):
    r = levels_repo(repo, {"records/z.txt": "z\n"}, {"records/a.txt": "a\n"})
    r.github.mergeable = False
    seen, real = [], pr_loop._run_commands

    def as_check_account(commands, cwd, extra_env, variables, timeout_s, user=None):
        seen.append((commands[-1][-1], cwd, user))
        return real(commands, cwd, extra_env, variables, timeout_s)  # sudo is not here; the place and the account are checked
    monkeypatch.setattr(pr_loop, "_run_commands", as_check_account)
    assert r.tick(loop=GENERATED, check_user="loopcheck") == ["updated"]
    assert [(what, user) for what, _, user in seen] == [("--write", "loopcheck"), ("--check", "loopcheck")]
    assert all(Path(cwd).parent.name.startswith("loop-check-") and str(r.state) not in cwd for _, cwd, _ in seen), \
        "in a check clone, never the loop's worktree"
    assert sh(r.origin, "show", f"{r.origin_head()}:{LEVELS}") == expected_levels(r, r.origin_head()).rstrip("\n")


def test_the_generated_file_is_taken_back_only_as_a_plain_regular_file(tmp_path):
    (tmp_path / "capability").mkdir()
    (tmp_path / "capability" / "levels.json").write_text("{}\n")
    assert pr_loop.read_generated(tmp_path, LEVELS) == "{}\n"
    with pytest.raises(ValueError):
        pr_loop.read_generated(tmp_path, LEVELS, limit=2)
    secret = tmp_path / "secret"
    secret.write_text("token\n")
    (tmp_path / "capability" / "levels.json").unlink()
    (tmp_path / "capability" / "levels.json").symlink_to(secret)
    with pytest.raises(OSError):
        pr_loop.read_generated(tmp_path, LEVELS)
    other = tmp_path / "other"
    other.mkdir()
    (other / "levels.json").write_text("{}\n")
    shutil.rmtree(tmp_path / "capability")
    (tmp_path / "capability").symlink_to(other)
    with pytest.raises(ValueError):
        pr_loop.read_generated(tmp_path, LEVELS)


# --- Every pull request each pass ---------------------------------------------------


def test_one_pass_steps_every_pull_request_and_a_review_fix_wait_or_busy_lock_never_ends_it(repo):
    r = repo()
    loop = r.loop(loop=SERIAL)
    pulls = [{"number": n} for n in (6, 5, 4, 3, 2, 1)]
    loop.o["github"] = type("G", (), {"list_open_pulls": lambda self: pulls})()
    # Pull request 3 is in a fix round, so it goes first; the rest by number.
    pr_loop._save_state(r.state, CONFIG["repo"], {"pr": 3, "rounds": 1, "seen": {}, "last_fix_head": "abc", "done": None, "stopped": None})
    outcome = {1: "ready", 2: "wait", 3: "fixed", 4: "busy", 5: "updated", 6: "stopped"}
    seen = []

    def step(p):
        seen.append(p["number"])
        return {"outcome": outcome[p["number"]]}
    loop.step = step
    results = loop.tick()
    assert seen == [3, 1, 2, 4, 5, 6]
    assert [f"{x['pr']}:{x['outcome']}" for x in results] == ["3:fixed", "1:ready", "2:wait", "4:busy", "5:updated", "6:stopped"]


def test_an_auto_merge_ends_the_pass_so_the_rest_are_stepped_against_the_new_main_next_pass(repo):
    # Auto-merge can merge main while the pass goes on; the pull requests after
    # it wait for the next pass, which refetches main and checks this copy again.
    r = repo()
    loop = r.loop(loop=SERIAL)
    pulls = [{"number": n} for n in (1, 2, 3)]
    loop.o["github"] = type("G", (), {"list_open_pulls": lambda self: pulls})()
    outcome = {1: "skip", 2: "auto-merge", 3: "wait"}
    seen = []

    def step(p):
        seen.append(p["number"])
        return {"outcome": outcome[p["number"]]}
    loop.step = step
    assert [f"{x['pr']}:{x['outcome']}" for x in loop.tick()] == ["1:skip", "2:auto-merge"]
    assert seen == [1, 2], "pull request 3 is not stepped against the main the pass started with"
    outcome[2] = "skip"
    assert [f"{x['pr']}:{x['outcome']}" for x in loop.tick()] == ["1:skip", "2:skip", "3:wait"]


def test_a_merge_from_outside_the_loop_mid_pass_ends_the_pass_before_the_next_step(repo):
    # Someone else merges into main while pull request 1 is stepped (not an
    # auto-merge of this pass): pull request 2 waits for the next pass.
    r = repo()
    loop = r.loop(loop=SERIAL)
    pulls = [{"number": n} for n in (1, 2)]
    loop.o["github"] = type("G", (), {"list_open_pulls": lambda self: pulls})()
    seen = []

    def step(p):
        seen.append(p["number"])
        if p["number"] == 1 and len(seen) == 1:
            r.advance_main()
        return {"outcome": "wait"}
    loop.step = step
    assert [f"{x['pr']}:{x['outcome']}" for x in loop.tick()] == ["1:wait"]
    assert seen == [1], "pull request 2 is not stepped once main moved"
    assert [f"{x['pr']}:{x['outcome']}" for x in loop.tick()] == ["1:wait", "2:wait"], "the next pass starts from the new main"


def test_a_pass_whose_start_main_is_already_stale_steps_nothing(repo):
    # main moved between the fetch the copy was checked against and the pass.
    r = repo()
    loop = r.loop()
    loop.o["github"] = type("G", (), {"list_open_pulls": lambda self: [{"number": 1}]})()
    loop.step = lambda p: {"outcome": "wait"}
    stale = sh(r.work, "rev-parse", "main")
    r.advance_main()
    assert loop.tick(main_at_start=stale) == []


# --- Related tests for the fixer's local check --------------------------------------


def _tree(root: Path, files: dict[str, str]):
    for rel, text in files.items():
        write(root, rel, text)


def test_related_tests_map_changed_files_to_the_tests_that_use_them(tmp_path):
    _tree(tmp_path, {
        "src/nirmaan/alpha.py": "x = 1\n",
        "src/nirmaan/beta/core.py": "y = 2\n",
        "src/nirmaan/beta/__init__.py": "",
        "src/nirmaan/lonely.py": "z = 3\n",
        "src/nirmaan/gamma/inner.py": "w = 4\n",
        "tests/test_gamma_pkg.py": "from nirmaan.gamma import W\n",
        "scripts/check_union.py": "",
        "tests/conftest.py": "",
        "tests/laws.py": "",
        "tests/test_laws.py": "import laws\n",
        "tests/test_alpha_use.py": "from nirmaan.alpha import x\n",
        "tests/test_multi.py": "from nirmaan import (\n    other,\n    alpha,\n)\n",
        "tests/test_beta.py": "import nirmaan.beta.core\n",
        "tests/test_nirmaan_core.py": "pass\n",
        "tests/test_union.py": 'SCRIPT = ROOT / "scripts" / "check_union.py"\n',
        "tests/test_fixture_user.py": 'fixture_log("sample.log")\n',
        "tests/fixtures/eda/sample.log": "log\n",
        "tests/test_other.py": "pass\n",
    })
    rel = pr_loop.related_tests
    assert rel(tmp_path, ["src/nirmaan/alpha.py"]) == ["tests/test_alpha_use.py", "tests/test_laws.py", "tests/test_multi.py"]
    assert rel(tmp_path, ["src/nirmaan/beta/core.py"]) == ["tests/test_beta.py", "tests/test_laws.py", "tests/test_nirmaan_core.py"]
    assert rel(tmp_path, ["src/nirmaan/gamma/inner.py"]) == ["tests/test_gamma_pkg.py", "tests/test_laws.py"], "re-exported by its package"
    assert rel(tmp_path, ["tests/test_other.py"]) == ["tests/test_other.py"]
    assert rel(tmp_path, ["scripts/check_union.py"]) == ["tests/test_union.py"]
    assert rel(tmp_path, ["tests/fixtures/eda/sample.log"]) == ["tests/test_fixture_user.py"]
    assert rel(tmp_path, ["tests/laws.py"]) == ["tests/test_laws.py"]
    assert rel(tmp_path, ["tests/test_other.py", "tests/test_gone.py"]) == ["tests/test_other.py"], "a deleted test file is not run"
    # No test is known to cover it, or it reaches every test: the whole suite.
    assert rel(tmp_path, ["tests/conftest.py"]) is None
    assert rel(tmp_path, ["src/nirmaan/lonely.py"]) is None
    assert rel(tmp_path, ["tests/test_other.py", "src/nirmaan/lonely.py"]) is None
    assert rel(tmp_path, ["tests/test_gone.py"]) is None


def test_a_records_only_fix_runs_the_record_tests_not_the_whole_suite(tmp_path):
    # ip#227: a fix to eval records ran the whole suite (no test names trial-03.json or
    # causes.md) and timed out; the record tests are the ones that read committed records.
    run = "evals/results/2026-11-14-claude-code-claude-opus-5-5-without-knowledge"
    _tree(tmp_path, {
        "tests/test_capability_levels.py": "pass\n",
        "tests/test_nirmaan_evals.py": "def test_every_shipped_case_is_valid(): pass\n",
        "tests/test_live.py": 'record("trial-01.json")\n',
        "tests/test_named.py": f'RECORD = "{run}/summary.json"\n',
        "tests/test_other.py": "pass\n",
    })
    rel, case = pr_loop.related_tests, "tests/test_nirmaan_evals.py::test_every_shipped_case_is_valid"
    records = [f"{run}/causes.md", f"{run}/rejudge.json", f"{run}/rtl_rr-arbiter/trial-01.json", f"{run}/rtl_rr-arbiter/trial-03.json"]
    assert rel(tmp_path, records) == ["tests/test_capability_levels.py", case], "a file name match is chance"
    assert rel(tmp_path, [f"{run}/summary.json"]) == ["tests/test_capability_levels.py", "tests/test_named.py", case]
    assert rel(tmp_path, [f"{run}/manifest.json", "tests/test_nirmaan_evals.py"]) == [
        "tests/test_capability_levels.py", "tests/test_nirmaan_evals.py"], "the whole file holds the node"
    assert pr_loop.RECORD_TESTS[0] in pr_loop.related_tests(ROOT, [f"{run}/causes.md"]), "the record tests exist here"
    for t in pr_loop.RECORD_TESTS:  # every named file and test function is there
        file, _, func = t.partition("::")
        assert (ROOT / file).is_file() and (not func or f"def {func}(" in (ROOT / file).read_text(encoding="utf-8")), t
    # Outside evals/results the file-name rule stands; with no record test present, the whole suite.
    assert rel(tmp_path, ["evals/rtl/case/trial-01.json"]) == ["tests/test_live.py"]
    (tmp_path / "tests" / "test_capability_levels.py").unlink()
    (tmp_path / "tests" / "test_nirmaan_evals.py").unlink()
    assert rel(tmp_path, [f"{run}/causes.md"]) is None


def test_the_fixers_test_check_runs_only_the_related_tests(repo, tmp_path):
    record = tmp_path / "pytest-args.json"
    loop = {**LOOP, "checks": [{"name": "test", "when": ["src/**", "tests/**"], "select": "related_tests", "env": {"RECORD": str(record)},
                                "run": [["{python}", "-c", "import json, os, sys; json.dump(sys.argv[1:], open(os.environ['RECORD'], 'w'))"]]}]}

    def change(w):
        write(w, "src/app.py", "one\ntwo changed\nthree\n")
        write(w, "tests/test_app.py", "from app import one\n")
        write(w, "tests/test_unrelated.py", "pass\n")
    r = repo(reviews=[fail("Line two lost its test"), {"verdict": "pass"}], fixes=[{"edits": {"src/app.py": "one\ntwo fixed\nthree\n"}}], change=change)
    assert r.tick(loop=loop) == ["fixed"]
    assert json.loads(record.read_text()) == ["tests/test_app.py"]
    assert "test (1 related file): pass" in r.comments()[-1]


# --- The test check in shards (ip#318) --------------------------------------------
# ip#249: the whole suite on one runner outgrew the 1200 s check timeout, so a person fixed
# the findings by hand. The loop now runs CI's test shards (scripts/shards.py) at once.

SHARDED = {"name": "test", "when": ["src/**", "tests/**"], "select": "related_tests", "shards": {"count": 3, "profile": "test"},
           "run": [["{python}", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"]]}


def _shard_project(root: Path, tests: dict):
    """This repository's shard plugin (the top of tests/conftest.py), scripts/shards.py and
    its weights, and `tests`."""
    conftest = (ROOT / "tests" / "conftest.py").read_text(encoding="utf-8")
    write(root, "tests/conftest.py", conftest.split("@pytest.fixture(autouse=True")[0])
    for name in ("scripts/shards.py", "scripts/shard_weights.json"):
        write(root, name, (ROOT / name).read_text(encoding="utf-8"))
    for name, body in tests.items():
        write(root, name, body)


def test_the_real_test_check_is_split_into_the_local_three_shards_on_cis_weights():
    check = next(c for c in pr_loop.LOOP["checks"] if c["name"] == "test")
    assert check["shards"] == {"count": 3, "profile": "test"} and check["select"] == "related_tests"
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    # CI runs more shards than the loop's one machine (see docs/TEST_CI_HARDENING.md section 8); the
    # profile and weights are the same, so the split differs only in its count.
    assert '--shard-profile test' in ci, "the same weights as CI's test job"
    assert "test" in json.loads((ROOT / "scripts" / "shard_weights.json").read_text())
    assert check["env"]["NIRMAAN_VERILATOR_JOBS"] == "2", "each Verilator build in the check starts at most 2 jobs"


def test_shard_commands_split_the_whole_suite_or_a_selection_of_several_files():
    run = [["prep"], ["pytest", "-q"]]
    cmds, n = pr_loop.shard_commands(run, None, {"count": 3, "profile": "test"})
    assert n == 3 and cmds[0] == ["prep"]
    assert cmds[1] == {"parallel": [["pytest", "-q", "--shard", f"{k}/3", "--shard-profile", "test", "--shard-manifest", f"{{out}}/shard-{k}.json"]
                                    for k in (1, 2, 3)], "ok": [0, 5]}
    assert cmds[2] == ["{python}", "scripts/shards.py", "{out}/shard-1.json", "{out}/shard-2.json", "{out}/shard-3.json"]
    assert pr_loop.shard_commands(run, 2, {"count": 3, "profile": "test"})[1] == 2, "never a shard with no file"
    assert pr_loop.shard_commands(run, 1, {"count": 3, "profile": "test"}) == (run, 1)
    assert pr_loop.shard_commands(run, None, None) == (run, 1)


def test_sharded_checks_pass_only_when_every_shard_passes_and_they_ran_the_whole_collection(tmp_path):
    _shard_project(tmp_path, {f"tests/test_{x}.py": f"def test_{x}():\n    assert True\n" for x in "abcde"})
    cmds, n = pr_loop.shard_commands(SHARDED["run"], None, SHARDED["shards"])
    assert n == 3
    assert pr_loop._run_commands(cmds, str(tmp_path), None, {"python": sys.executable}, 120) == (True, "")

    write(tmp_path, "tests/test_c.py", "def test_c():\n    assert False, 'broken'\n")
    ok, detail = pr_loop._run_commands(cmds, str(tmp_path), None, {"python": sys.executable}, 120)
    assert not ok and "--shard" in detail and "1 failed" in detail


def test_the_split_check_fails_when_the_shards_do_not_account_for_the_collection(tmp_path):
    # Every shard passing is not enough: shards.py must find one complete split in their manifests.
    # Two test files in three shards: shard 3 keeps none (pytest exit 5), which alone is no failure.
    _shard_project(tmp_path, {"tests/test_a.py": "def test_a():\n    pass\n", "tests/test_b.py": "def test_b():\n    pass\n"})
    cmds, _ = pr_loop.shard_commands(SHARDED["run"], None, SHARDED["shards"])
    assert pr_loop._run_commands(cmds, str(tmp_path), None, {"python": sys.executable}, 120) == (True, "")
    conftest = (tmp_path / "tests" / "conftest.py").read_text()
    for broken, why in ((conftest.replace("if path:", "if False:"), "No such file"),
                        (conftest.replace('record = shards.manifest(', 'record = shards.manifest([] if k == 2 else '), "disagree on collected")):
        write(tmp_path, "tests/conftest.py", broken)
        ok, detail = pr_loop._run_commands(cmds, str(tmp_path), None, {"python": sys.executable}, 120)
        assert not ok and "scripts/shards.py" in detail and why in detail, detail


def test_a_failing_shard_ends_the_check_at_once_and_kills_the_others(tmp_path):
    pidfile = tmp_path / "hang.pid"
    _shard_project(tmp_path, {
        "tests/test_fails.py": "import time\n\ndef test_fails():\n    time.sleep(1)\n    assert False\n",
        "tests/test_hangs.py": f"import os, time\n\ndef test_hangs():\n    open({str(pidfile)!r}, 'w').write(str(os.getpid()))\n    time.sleep(600)\n",
    })
    cmds, n = pr_loop.shard_commands(SHARDED["run"], 2, SHARDED["shards"])
    cmds[0]["parallel"] = [[*a, "tests/test_fails.py", "tests/test_hangs.py"] for a in cmds[0]["parallel"]]
    started = time.monotonic()
    ok, detail = pr_loop._run_commands(cmds, str(tmp_path), None, {"python": sys.executable}, 300)
    assert not ok and "exit 1" in detail and time.monotonic() - started < 120
    pid = int(pidfile.read_text())
    with pytest.raises(ProcessLookupError):
        os.kill(pid, 0)


def test_a_shard_over_the_timeout_fails_the_check_and_is_killed(tmp_path):
    pidfile = tmp_path / "hang.pid"
    _shard_project(tmp_path, {
        "tests/test_quick.py": "def test_quick():\n    pass\n",
        "tests/test_hangs.py": f"import os, time\n\ndef test_hangs():\n    open({str(pidfile)!r}, 'w').write(str(os.getpid()))\n    time.sleep(600)\n",
    })
    cmds, _ = pr_loop.shard_commands(SHARDED["run"], 2, SHARDED["shards"])
    started = time.monotonic()
    ok, detail = pr_loop._run_commands(cmds, str(tmp_path), None, {"python": sys.executable}, 8)
    assert not ok and "timed out after 8 seconds" in detail and time.monotonic() - started < 60
    with pytest.raises(ProcessLookupError):
        os.kill(int(pidfile.read_text()), 0)


def _sharded_repo(repo, broken: bool):
    def change(w):
        write(w, "src/app.py", "one\ntwo changed\nthree\n")
        _shard_project(w, {f"tests/test_{x}.py": f"def test_{x}():\n    pass\n" for x in "abcd"})
        if broken:
            write(w, "tests/test_c.py", "def test_c():\n    assert False\n")
    # src/unmapped.py: no test uses it, so the whole suite runs.
    return repo(reviews=[fail("Line two lost its test"), {"verdict": "pass"}], fixes=[{"edits": {"src/unmapped.py": "x = 1\n"}}], change=change)


def test_a_fix_runs_the_whole_suite_as_three_shards_at_once_and_pushes_when_all_pass(repo):
    r = _sharded_repo(repo, broken=False)
    assert r.tick(loop={**LOOP, "checks": [SHARDED]}) == ["fixed"]
    assert r.origin_head() != r.first_head
    assert re.search(r"test \(whole suite, 3 shards at once\): pass \(\d+ s\)", r.comments()[-1])


def test_a_fix_is_never_pushed_when_a_shard_fails(repo):
    r = _sharded_repo(repo, broken=True)
    assert r.tick(loop={**LOOP, "checks": [SHARDED]}) == ["stopped"]
    assert r.origin_head() == r.first_head, "nothing pushed"
    assert "the local check test (whole suite, 3 shards at once) failed on the fix" in r.comments()[-1]
    assert "nothing was pushed" in r.comments()[-1]


# --- The plist -------------------------------------------------------------------


def test_the_plist_reads_its_settings_from_the_sourced_env_file_and_holds_none_itself():
    plist = (ROOT / "docs" / "pr-loop.plist").read_text(encoding="utf-8")
    assert '. "$HOME/.nirmaan/pr-loop/env"' in plist, "the command sources the env file"
    assert "<key>EnvironmentVariables</key>" not in plist, "no EnvironmentVariables block to lose or to hold a value"
    assert "NIRMAAN_REVIEW_APP_ID=" not in plist and "PRIVATE_KEY_FILE=" not in plist
    import re as _re
    cmd = _re.search(r"<string>(mkdir[^<]*)</string>", plist).group(1)
    assert cmd.index("pr-loop/env") < cmd.index("pr_loop.py"), "sourced before the loop starts"
    assert "ip-loop.log" in cmd
    assert _re.search(r"<key>StartInterval</key>\s*<integer>60</integer>", plist), "a pass every minute"


# --- Units -----------------------------------------------------------------------


def test_fingerprint_findings_output_and_forbidden_paths():
    fp = pr_loop.fingerprint
    assert fp({"key": 1, "team": "x", "file": "a", "text": "Foo  bar"}) == fp({"key": 1, "team": "x", "file": "a", "text": "foo bar", "line": 9})
    assert fp({"key": 1, "team": "x", "file": "a", "text": "foo"}) != fp({"key": 1, "team": "x", "file": "b", "text": "foo"})
    found = pr_loop.findings_to_fix({"key1": [
        {"key": 1, "team": "eda", "role": "eda-tooling", "status": "fail", "verdict": {"findings": [
            {"file": "a", "line": 1, "severity": "minor", "text": "m"}, {"file": "a", "line": 2, "severity": "critical", "text": "c"}]}},
        {"key": 1, "team": "v", "status": "pass", "verdict": {"findings": [{"file": "b", "line": 1, "severity": "critical", "text": "x"}]}}], "key2": None})
    assert [(f["id"], f["text"]) for f in found] == [("F1", "c")]
    fs = [{"id": "F1"}, {"id": "F2"}]
    assert pr_loop.validate_fixer_output({"status": "fixed", "addressed": ["F1", "F2"], "not_addressed": [], "summary": "s"}, fs)[1] is None
    assert "F2 not accounted for" in pr_loop.validate_fixer_output({"status": "fixed", "addressed": ["F1"], "not_addressed": [], "summary": "s"}, fs)[1]
    assert "unknown finding id" in pr_loop.validate_fixer_output({"status": "fixed", "addressed": ["F9"], "not_addressed": [], "summary": "s"}, fs)[1]
    proxy = pr_loop.findings_to_fix({"key1": [], "key2": None, "proxy": {"key": "proxy", "team": None, "role": "founder-proxy", "status": "fail",
                                     "verdict": {"findings": [{"file": "a", "line": 3, "severity": "blocker", "text": "p"}]}}})
    assert [(f["id"], f["key"], f["team"]) for f in proxy] == [("F1", "proxy", "founder-proxy")], "a failed proxy's findings go to the fixer"
    for path in (".github/workflows/ci.yml", ".claude/skills/pr-review/SKILL.md", "CLAUDE.md", "council/chair.md", "council/founder-proxy.md",
                 "council/records/x.md", "scripts/check_dashes.py", "scripts/pr_loop.py", "tests/test_pr_loop.py", "pyproject.toml",
                 "docs/REVIEW_MECHANISM.md", "docs/pr-loop.plist"):
        assert pr_loop.forbidden_changes([path], pr_loop.LOOP["fixer_forbidden"]), path
    assert pr_loop.forbidden_changes(["src/nirmaan/x.py", "docs/OTHER.md"], pr_loop.LOOP["fixer_forbidden"]) == []
    assert pr_loop.ci_state(["a", "b"], [{"name": "a", "status": "completed", "conclusion": "success"}])[0] == "pending"
    assert pr_loop.ci_state(["a"], [{"name": "a", "status": "completed", "conclusion": "cancelled"}])[0] == "failed"


def test_ci_state_takes_the_newest_run_and_a_rerun_in_progress_is_pending():
    def run(i, started, status, conclusion, completed):
        return {"id": i, "name": "a", "status": status, "conclusion": conclusion, "started_at": started, "completed_at": completed}
    req = ["a"]
    # A rerun has no completed_at while it runs; an older success must not win.
    assert pr_loop.ci_state(req, [run(1, "2026-10-17T00:00:00Z", "completed", "success", "2026-10-17T00:05:00Z"),
                                  run(2, "2026-10-17T01:00:00Z", "in_progress", None, None)])[0] == "pending"
    assert pr_loop.ci_state(req, [run(2, "2026-10-17T01:00:00Z", "queued", None, None),
                                  run(1, "2026-10-17T00:00:00Z", "completed", "failure", "2026-10-17T00:05:00Z")])[0] == "pending"
    # Newest by start time (then id), not by completion time.
    assert pr_loop.ci_state(req, [run(1, "2026-10-17T00:00:00Z", "completed", "success", "2026-10-17T02:00:00Z"),
                                  run(2, "2026-10-17T01:00:00Z", "completed", "failure", "2026-10-17T01:05:00Z")])[0] == "failed"
    assert pr_loop.ci_state(req, [run(1, "2026-10-17T00:00:00Z", "completed", "failure", "2026-10-17T02:00:00Z"),
                                  run(2, "2026-10-17T01:00:00Z", "completed", "success", "2026-10-17T01:05:00Z")])[0] == "green"
    assert pr_loop.ci_state(req, [run(5, "2026-10-17T00:00:00Z", "completed", "failure", None),
                                  run(6, "2026-10-17T00:00:00Z", "completed", "success", None)])[0] == "green", "same start: higher id"


def test_composite_findings_keep_one_fingerprint_identity():
    review = {"key1": [{"key": 1, "team": pr_review.COMPOSITE_TEAM, "role": "verification-lead", "status": "fail",
                        "verdict": {"findings": [{"file": "a.py", "line": 3, "severity": "critical", "text": "[eda-tooling] gate loosened"}]}}]}
    again = {"key1": [{**review["key1"][0], "role": "legal-compliance"}]}
    assert pr_loop.findings_to_fix(review)[0]["fingerprint"] == pr_loop.findings_to_fix(again)[0]["fingerprint"], \
        "a fix that adds an owning team (a new speaker) cannot make the same finding look new"


# --- Shard output folder and manifest hardening (ip#318 review notes) ---------------

def test_the_check_folders_are_group_shared_not_world_writable(monkeypatch, tmp_path):
    seen = []

    def fake_run(argv, **kw):
        if "chown" in argv and "-R" not in argv:
            seen.append((argv[-2], argv[-1], oct(os.stat(argv[-1]).st_mode & 0o777)))
        return subprocess.CompletedProcess(argv, 0, "", "")

    monkeypatch.setattr(pr_loop.subprocess, "run", fake_run)
    monkeypatch.setattr(pr_loop.pwd, "getpwnam", lambda name: types.SimpleNamespace(pw_gid=os.getgid()))
    modes = {}

    def spy(path, mode):
        modes[path] = mode
        real_chmod(path, mode)

    real_chmod = os.chmod
    monkeypatch.setattr(pr_loop.os, "chmod", spy)
    ok, _ = pr_loop._run_commands([["true"]], str(tmp_path), None, {}, 5, "loopcheck")
    assert ok and len(seen) == 2
    assert all(owner == f"{os.getuid()}:{os.getgid()}" for owner, _, _ in seen), "loop owns it, group is the account's"
    assert {m for p, m in modes.items() if "loop-check-" in p} == {0o770}


def test_the_check_fails_when_the_folders_cannot_be_shared_with_the_account(monkeypatch, tmp_path):
    monkeypatch.setattr(pr_loop.subprocess, "run", lambda argv, **kw: subprocess.CompletedProcess(argv, 1 if "chown" in argv and "-R" not in argv else 0, "", ""))
    monkeypatch.setattr(pr_loop.pwd, "getpwnam", lambda name: types.SimpleNamespace(pw_gid=os.getgid()))
    ok, detail = pr_loop._run_commands([["true"]], str(tmp_path), None, {}, 5, "loopcheck")
    assert not ok and "cannot share the check folders" in detail, "never falls back to a world-writable folder"
    monkeypatch.setattr(pr_loop.pwd, "getpwnam", lambda name: (_ for _ in ()).throw(KeyError(name)))
    ok, detail = pr_loop._run_commands([["true"]], str(tmp_path), None, {}, 5, "nobody-here")
    assert not ok and "cannot share the check folders" in detail


@pytest.mark.skipif(not hasattr(os, "O_NOFOLLOW"), reason="no O_NOFOLLOW")
def test_the_shard_manifest_is_not_written_through_a_planted_symlink(tmp_path):
    _shard_project(tmp_path, {"tests/test_a.py": "def test_a():\n    pass\n"})
    target = tmp_path / "victim.txt"
    target.write_text("keep", encoding="utf-8")
    manifest = tmp_path / "out" / "shard-1.json"
    manifest.parent.mkdir()
    manifest.symlink_to(target)
    done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--shard", "1/1",
                           "--shard-manifest", str(manifest), "tests"], cwd=tmp_path, capture_output=True, text=True,
                          env={**os.environ, "PYTHONPATH": ""})
    assert done.returncode != 0 and target.read_text(encoding="utf-8") == "keep"
    manifest.unlink()
    done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--shard", "1/1",
                           "--shard-manifest", str(manifest), "tests"], cwd=tmp_path, capture_output=True, text=True)
    assert done.returncode == 0 and json.loads(manifest.read_text(encoding="utf-8"))


def test_tail_keeps_the_first_failures_e_lines_and_the_failed_summary():
    out = "\n".join([
        "______ test_a ______", "def test_a():", ">   assert f() == 1", "E   AssertionError: bad value",
        "E   assert 2 == 1", "tests/t.py:222: AssertionError",
        "______ test_b ______", "E   RuntimeError: second", "tests/t.py:9: RuntimeError",
        "=== short test summary info ===",
        "FAILED tests/t.py::test_a - AssertionError: bad value",
        "FAILED tests/t.py::test_b - RuntimeError: second",
        "== 2 failed in 1s ==",
    ])
    got = pr_loop._tail(out)
    assert "E   AssertionError: bad value" in got and "E   assert 2 == 1" in got
    assert "FAILED tests/t.py::test_a - AssertionError: bad value" in got
    assert "second" in got  # the summary line of the second failure
    assert "E   RuntimeError: second" not in got.split(" / FAILED")[0]  # only the first failure's E lines
    assert got.endswith("== 2 failed in 1s ==")


def test_tail_stays_bounded_and_plain_output_is_unchanged():
    assert pr_loop._tail("a\nb\nc") == "a / b / c"
    big = "\n".join(["E   " + "x" * 5000] * 100 + ["FAILED t.py::t - " + "y" * 5000] * 100)
    assert len(pr_loop._tail(big)) < 20 * 304 + 10 * 304 + 500
