"""Seats filled by Codex, Antigravity, OpenRouter and Groq (M92). No test calls a model or the network."""

from __future__ import annotations

import http.client
import io
import json
import stat
import urllib.error
from pathlib import Path
from types import SimpleNamespace

import pytest

from nirmaan.runtime import available_runtimes, get_runtime, other_models
from nirmaan.runtime.model import NO_CALL
from nirmaan.runtime.other_models import AGY_DENY, AGY_MESSAGE, CODEX_OFF, AntigravityLLM, CodexLLM, groq, in_parts, openrouter, read_key
from nirmaan.runtime.prompt import WorkPrompt

CODEX_OK = "\n".join([
    "a warning that is not JSON",
    '{"type":"item.completed","item":{"type":"agent_message","text":"thinking"}}',
    '{"type":"item.completed","item":{"type":"agent_message","text":"the answer"}}',
    '{"type":"turn.completed","usage":{"input_tokens":100,"cached_input_tokens":60,"output_tokens":7}}'])
AGY_OK = "warning: something\n" + json.dumps({
    "status": "SUCCESS", "response": "the answer", "usage": {"input_tokens": 40, "output_tokens": 7,
                                                             "cache_read_tokens": 60}})


@pytest.fixture()
def prompt(nirmaan_org, fixed_clock) -> WorkPrompt:
    from nirmaan_helpers import drive, tid

    from nirmaan.demos import demo
    from nirmaan.orchestrator import Orchestrator
    from nirmaan.runtime import assemble, render_work_prompt

    engine = Orchestrator(nirmaan_org, clock=fixed_clock).plan(demo("4").requirement)
    drive(engine, until=tid(engine, "triage"))
    return render_work_prompt(assemble(engine, tid(engine, "triage")), "work")


def _program(tmp_path: Path, stdout: str, code: int = 0) -> tuple[str, Path]:
    record, script = tmp_path / "call.json", tmp_path / "program"
    script.write_text(f"""#!/usr/bin/env python3
import json, os, sys
json.dump({{"argv": sys.argv[1:], "stdin": sys.stdin.read(), "cwd": os.getcwd(), "files": os.listdir("."),
           "env": sorted(os.environ)}}, open({str(record)!r}, "w"))
sys.stdout.write({stdout!r})
sys.exit({code})
""")
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    return str(script), record


def test_the_four_runtimes_are_registered():
    assert {"codex", "antigravity", "openrouter", "groq"} <= set(available_runtimes())
    assert get_runtime("codex").runtime_id == "codex"


def test_codex_gets_the_whole_prompt_with_every_tool_off(prompt, tmp_path, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "must-not-leak")
    program, record = _program(tmp_path, CODEX_OK)
    done = CodexLLM(executable=program).complete(prompt)
    call = json.loads(record.read_text())
    assert (done.text, done.error, done.provider, done.priced) == ("the answer", None, "codex", False)
    assert (done.input_tokens, done.cache_read_tokens, done.output_tokens) == (40, 60, 7)
    assert call["stdin"] == prompt.render() and call["argv"][-1] == "-"
    off = [call["argv"][i + 1] for i, arg in enumerate(call["argv"]) if arg == "--disable"]
    assert off == list(CODEX_OFF) and "--ignore-user-config" in call["argv"]
    assert call["argv"][call["argv"].index("--sandbox") + 1] == "read-only"
    assert call["files"] == [] and not Path(call["cwd"]).exists() and "OPENAI_API_KEY" not in call["env"]


def test_antigravity_denies_every_action_by_name(prompt, tmp_path):
    program, record = _program(tmp_path, AGY_OK)
    done = AntigravityLLM(executable=program).complete(prompt)
    argv = json.loads(record.read_text())["argv"]
    assert (done.text, done.input_tokens, done.output_tokens, done.cache_read_tokens) == ("the answer", 40, 7, 60)
    rules = json.loads(argv[argv.index("--settings") + 1])["permissions"]
    assert rules == {"allow": [], "ask": [], "deny": list(AGY_DENY)} and "*" not in rules["deny"]
    assert "--dangerously-skip-permissions" not in argv and argv[-1] == f"-p={prompt.render()}"


def _result(text: str, status: str = "SUCCESS") -> str:
    return json.dumps({"event": "result", "result": {"status": status, "response": text, "error": "quota exhausted",
                                                     "usage": {"input_tokens": 40, "output_tokens": 7}}},
                      separators=(",", ":")) + "\n"


def test_a_long_prompt_reaches_antigravity_whole_in_parts(tmp_path):
    text = "".join(f"line {i} \u20b9\n" for i in range(25_000)) + "x" * (AGY_MESSAGE + 5)
    long = SimpleNamespace(render=lambda: text)
    count = len(in_parts(text, AGY_MESSAGE))
    program, record = _program(tmp_path, '{"event":"init"}\n' + _result("OK") * (count - 1) + _result("the answer"))
    done = AntigravityLLM(executable=program).complete(long)
    call = json.loads(record.read_text())
    sent = [json.loads(line)["message"]["content"] for line in call["stdin"].splitlines()]
    assert (done.text, done.error, done.input_tokens) == ("the answer", None, 40)
    assert "".join(m.split("\n\n", 1)[1] for m in sent) == text and len(sent) == count > 2
    assert all(len(m.encode()) < 191_000 for m in sent) and call["argv"][-1] == "-p="
    assert json.loads(call["argv"][call["argv"].index("--settings") + 1])["permissions"]["deny"] == list(AGY_DENY)


@pytest.mark.parametrize("stdout, says", [
    (_result("OK"), "answered 1 of the 2 parts"),
    ("", "answered 0 of the 2 parts"),
    (_result("OK") + _result("", "ERROR"), "quota exhausted"),
])
def test_a_long_prompt_that_did_not_arrive_whole_is_a_failure(tmp_path, stdout, says):
    long = SimpleNamespace(render=lambda: "y" * (AGY_MESSAGE + 1))
    done = AntigravityLLM(executable=_program(tmp_path, stdout)[0]).complete(long)
    assert done.text == "" and says in done.error


@pytest.mark.parametrize("llm, stdout, says", [
    (CodexLLM, '{"type":"turn.failed","error":{"message":"usage limit reached"}}', "usage limit reached"),
    (AntigravityLLM, '{"status":"ERROR","error":"quota exhausted"}', "quota exhausted"),
    (CodexLLM, "", "before its turn was complete"),
    (CodexLLM, '{"type":"item.completed","item":{"type":"agent_message","text":"so far"}}', "before its turn"),
    (CodexLLM, CODEX_OK, "exited 1"),
    (AntigravityLLM, AGY_OK, "exited 1"),
    (AntigravityLLM, "not json", "without an answer"),
])
def test_a_call_with_no_answer_is_a_recorded_failure(prompt, tmp_path, llm, stdout, says):
    done = llm(executable=_program(tmp_path, stdout, 1)[0]).complete(prompt)
    assert done.text == "" and says in done.error and not done.error.startswith(NO_CALL) and done.model


def test_with_no_program_or_key_nothing_is_called(prompt, monkeypatch, tmp_path):
    for name in ("NIRMAAN_CODEX", "NIRMAAN_AGY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "NIRMAAN_KEYS_FILE"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(other_models.urllib.request, "urlopen", lambda *a, **k: pytest.fail("called"))
    for llm in (CodexLLM(), AntigravityLLM(), openrouter(), groq()):
        assert llm.complete(prompt).error.startswith(NO_CALL)


def test_a_key_file_gives_only_the_key_asked_for(monkeypatch, tmp_path):
    keys = tmp_path / "keys"
    keys.write_text('# comment\nOTHER=secret\nGROQ_API_KEY="abc"\n')
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.setenv("NIRMAAN_KEYS_FILE", str(keys))
    assert read_key("GROQ_API_KEY") == "abc" and read_key("MISSING") is None


def _reply(monkeypatch, data):
    seen = {}

    def urlopen(request, timeout):
        seen["request"] = request
        if isinstance(data, Exception):
            raise data
        return io.BytesIO(json.dumps(data).encode())

    monkeypatch.setattr(other_models.urllib.request, "urlopen", urlopen)
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-test")
    return seen


def test_a_chat_api_answer_is_recorded_with_its_tokens(prompt, monkeypatch):
    seen = _reply(monkeypatch, {"model": "z-ai/glm", "choices": [{"message": {"content": "hi"},
                                                                  "finish_reason": "stop"}],
                                "usage": {"prompt_tokens": 5, "completion_tokens": 2}})
    done = openrouter().complete(prompt)
    assert (done.text, done.model, done.input_tokens, done.output_tokens) == ("hi", "z-ai/glm", 5, 2)
    assert b"sk-test" not in seen["request"].data


@pytest.mark.parametrize("data, says", [
    (urllib.error.HTTPError("u", 429, "slow down", {}, io.BytesIO(b"limit for sk-test")), "HTTP 429"),
    ({"choices": [{"message": {"content": "half"}, "finish_reason": "length"}]}, "length"),
    ({"choices": []}, "no complete answer"),
    ({"choices": [None]}, "no complete answer"),
    (None, "no complete answer"),
    ({"error": {"message": "invalid key sk-test"}}, "invalid key <key>"),
    (http.client.IncompleteRead(b""), "IncompleteRead"),
])
def test_a_refused_or_cut_chat_answer_is_a_failure_without_the_key(prompt, monkeypatch, data, says):
    _reply(monkeypatch, data)
    done = openrouter().complete(prompt)
    assert done.text == "" and says in done.error and "sk-test" not in done.error


@pytest.mark.parametrize("name", ["codex", "antigravity", "openrouter", "groq"])
def test_a_changed_connection_is_a_changed_harness(name, monkeypatch):
    from nirmaan.evals.runner import runtime_cli
    from nirmaan.runtime.harness import harness_sha256

    seat = get_runtime(name)
    before = harness_sha256(cli=runtime_cli(seat))
    monkeypatch.setattr(other_models, "connection", lambda: "connection sha256:edited")
    assert harness_sha256(cli=runtime_cli(seat)) != before
