"""The fallback runtime, the model scoreboard and the usage page (M92). No test calls a model."""

from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from nirmaan.runtime import ReviewResult, ResultStatus, WorkResult, get_runtime, other_models
from nirmaan.runtime.fallback import ORDER, REST, FallbackRuntime
from nirmaan.runtime.model import NO_CALL, Completion

ROOT = Path(__file__).resolve().parents[1]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Seat:
    def __init__(self, name: str, *calls: bool, status=ResultStatus.SUBMITTED, takes: bool = True) -> None:
        self.runtime_id, self.calls, self.status, self.takes, self.asked = name, calls, status, takes, 0

    def accepts(self, packet) -> bool:
        return self.takes

    def _calls(self):
        self.asked += 1
        return tuple({"model": self.runtime_id, "succeeded": ok} for ok in self.calls)

    def execute(self, packet, tools) -> WorkResult:
        return WorkResult(self.status, 0.1, model_calls=self._calls(), notes=f"{self.runtime_id} note")

    def review(self, packet) -> ReviewResult:
        return ReviewResult(None, model_calls=self._calls())


def _models(result) -> list[str]:
    return [c["model"] for c in result.model_calls]


def test_the_next_model_is_asked_only_when_one_gives_no_answer():
    limited, second, third = Seat("a", False), Seat("b", True), Seat("c", True)
    result = FallbackRuntime([limited, second, third]).execute(None, None)
    assert _models(result) == ["a", "b"] and third.asked == 0  # the failed call is kept in the record
    assert result.status is ResultStatus.SUBMITTED and "a gave no answer" in result.notes


@pytest.mark.parametrize("status", [ResultStatus.DECLINED, ResultStatus.NEEDS_ESCALATION])
def test_an_answer_that_is_no_good_is_still_an_answer(status):
    second = Seat("b", True)
    assert FallbackRuntime([Seat("a", True, status=status), second]).execute(None, None).status is status
    assert second.asked == 0


def test_a_model_that_gave_no_answer_rests_and_then_is_asked_again():
    now = [0.0]
    limited, second = Seat("a", False), Seat("b", True)
    runtime = FallbackRuntime([limited, second], clock=lambda: now[0])
    runtime.execute(None, None)
    runtime.review(None)
    assert (limited.asked, second.asked) == (1, 2)
    now[0] = REST + 1
    runtime.review(None)
    assert limited.asked == 2


def test_with_every_model_down_the_result_is_a_failure_that_names_them():
    a, b = Seat("a", False, status=ResultStatus.DECLINED), Seat("b", False, status=ResultStatus.DECLINED)
    runtime = FallbackRuntime([a, b])
    result = runtime.execute(None, None)
    assert result.status is ResultStatus.DECLINED and "a gave" in result.notes and "b gave" in result.notes
    runtime.execute(None, None)
    assert (a.asked, b.asked) == (2, 2)  # all resting: all are asked again rather than none


def test_a_model_never_called_is_passed_over_but_not_rested():
    small, second = Seat("a", status=ResultStatus.DECLINED), Seat("b", True)
    runtime = FallbackRuntime([small, second])
    runtime.execute(None, None)
    runtime.execute(None, None)
    assert small.asked == 2 and second.asked == 2


def test_a_lone_model_that_takes_the_packet_is_asked_again_while_it_rests():
    only, never = Seat("a", False), Seat("b", takes=False)
    runtime = FallbackRuntime([only, never])
    runtime.execute(None, None)
    runtime.execute(None, None)
    assert only.asked == 2 and never.asked == 0


def test_tasks_of_a_batch_have_their_own_runtimes_and_share_the_rests():
    limited, second = Seat("a", False), Seat("b", True)
    runtime = FallbackRuntime([limited, second])
    one, two = copy.copy(runtime), copy.copy(runtime)  # what runtime.writer.private does for each task
    assert one._runtimes[0] is not two._runtimes[0]
    one.execute(None, None)
    assert _models(two.execute(None, None)) == ["b"]


def test_an_evaluation_refuses_a_seat_that_mixes_models(tmp_path):
    from nirmaan.evals import EvalError, record_run

    with pytest.raises(EvalError, match="name the model"):
        record_run(None, [], "fallback", trials=1, repo=ROOT, out=tmp_path, purpose="calibration")
    assert not list(tmp_path.iterdir())


def test_the_order_is_the_persons_to_set(monkeypatch):
    monkeypatch.delenv("NIRMAAN_FALLBACK", raising=False)
    assert [r.runtime_id for r in get_runtime("fallback")._runtimes] == list(ORDER)
    monkeypatch.setenv("NIRMAAN_FALLBACK", "groq, codex")
    assert [r.runtime_id for r in get_runtime("fallback")._runtimes] == ["groq", "codex"]
    monkeypatch.setenv("NIRMAAN_FALLBACK", "fallback")
    with pytest.raises(ValueError, match="itself"):
        get_runtime("fallback")


def test_the_usage_log_holds_counts_and_no_text(monkeypatch, tmp_path):
    log = tmp_path / "new" / "usage.jsonl"
    monkeypatch.setenv("NIRMAAN_USAGE_LOG", str(log))
    other_models.log_usage(Completion("SECRET", "m", provider="groq", input_tokens=3, output_tokens=2))
    other_models.log_usage(Completion("", error=NO_CALL + "no key"))  # nothing was called: nothing is counted
    [line] = log.read_text().splitlines()
    assert "SECRET" not in line and json.loads(line)["output"] == 2
    monkeypatch.setenv("NIRMAAN_USAGE_LOG", str(tmp_path))  # a folder: it cannot be written, and nothing breaks
    assert other_models.log_usage(Completion("x", "m")).text == "x"


def test_usage_counts_each_reply_once(tmp_path):
    usage = _script("model_usage")
    now = datetime.now(timezone.utc)
    since, at, old = now - timedelta(days=1), now.isoformat(), (now - timedelta(days=3)).isoformat()

    def reply(key: str, output: int, when: str = at) -> dict:
        return {"type": "assistant", "timestamp": when, "message": {"id": key, "model": "claude-x", "usage": {
            "input_tokens": 1, "cache_creation_input_tokens": 4, "cache_read_input_tokens": 9, "output_tokens": output}}}

    (tmp_path / "s.jsonl").write_text("\n".join(map(json.dumps, [
        reply("m1", 2), reply("m1", 7), reply("m2", 1), reply("m0", 50, old)])) + "\nnot json \"usage\"\n")
    assert usage.table(list(usage.claude(since, tmp_path)), False) == [
        ("claude-x", "Claude Code", "2", "10", "18", "8")]

    record = {"type": "token_usage_record", "timestamp": at, "payload": {"response_id": "r", "model": "gpt-x", "usage": {
        "input_tokens": 10, "cached_input_tokens": 6, "output_tokens": 3}}}
    (tmp_path / "c.jsonl").write_text(f"{json.dumps(record)}\n{json.dumps(record)}\n")
    uses = list(usage.codex(since, tmp_path))
    assert usage.table(uses, False) == [("gpt-x", "Codex", "1", "4", "6", "3")]
    assert "gpt-x" in usage.page(1, uses, ["<b>"]) and "<b>" not in usage.page(1, uses, ["<b>"])


def test_the_scoreboard_counts_a_trial_with_no_answer_apart(tmp_path):
    board = _script("model_scoreboard")
    for n, (passed, text) in enumerate([(True, "x"), (False, "x"), (False, "")]):
        (tmp_path / f"trial-0{n}.json").write_text(json.dumps({"model": "m", "answers": [{"text": text}], "result": {
            "case": "rtl/x", "passed": passed, "duration_s": 60, "output_tokens": 5}}))
    assert "| rtl/x | m | 1 of 2 | 1 | 1.0 | 5 |" in board.show(tmp_path)
    assert len(board.rtl_cases()) == 8
    with pytest.raises(SystemExit):
        board.main(["run", "--out", str(tmp_path), "--runtimes", "codex,fallback"])


def test_the_scoreboard_says_when_a_command_wrote_no_trial(monkeypatch, tmp_path, capsys):
    board = _script("model_scoreboard")
    broken = subprocess.CompletedProcess([], 1, "", "Unknown runtime 'nope'")
    monkeypatch.setattr(board.subprocess, "run", lambda *a, **k: broken)
    assert board.main(["run", "--out", str(tmp_path), "--runtimes", "nope", "rtl/x"]) == 1
    assert "Unknown runtime 'nope'" in capsys.readouterr().out


def test_an_error_names_no_account():
    said = 'answered HTTP 429: in organization `org_01abcdefgh2345`, "user_id":"user_3Nabcdefgh"'
    assert other_models.ACCOUNT.sub("<account>", said).count("<account>") == 2
    assert "_01" not in other_models.ACCOUNT.sub("<account>", said)
