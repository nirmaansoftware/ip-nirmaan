"""Seats filled by other companies' models: GPT, Gemini, and free open models (M92, docs/OTHER_MODELS.md).

Four runtimes beside ``claude-code``, each handing the same work prompt to another model:

* ``codex``: GPT through ``codex exec``, on the person's own ChatGPT plan;
* ``antigravity``: Gemini through ``agy -p``, on the person's own Google login;
* ``openrouter`` and ``groq``: open models over their free chat APIs, with a key.

Everything around the model is the platform's: grounding, the tools that must pass before review, the held-out
judges, and the call record. A seat answers in text and can reach nothing. ``codex`` and ``agy`` are agents, so each
runs in an empty temporary directory with its tools switched off (``CODEX_OFF``, ``AGY_DENY``): a seat that could
read this machine could read the held-out checks. ``agy`` ignores a deny rule of ``*`` alone, so every action is
named.

Tokens are recorded as reported, and the cost as unknown: none of these calls has a per-call price.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from nirmaan.runtime.base import register_runtime
from nirmaan.runtime.model import NO_CALL, Completion, ModelRuntime
from nirmaan.runtime.prompt import WorkPrompt

#: Seconds one answer may take, as for the claude-code runtime.
TIMEOUT = 1800
#: Codex features switched off: every tool a seat could act or read with (checked on codex-cli 0.179.0).
CODEX_OFF = ("shell_tool", "unified_exec", "code_mode_host", "apps", "plugins", "browser_use", "in_app_browser",
             "image_generation", "view_image", "hooks")
#: Antigravity actions refused by name (checked on agy 1.6.6, where ``*`` alone let a file read through).
AGY_DENY = ("read_file(*)", "write_file(*)", "command(*)", "read_url(*)", "execute_url(*)", "mcp(*)")
#: The most bytes of prompt sent to ``agy`` in one message. ``agy`` 1.6.6 cuts a message after about 191,600 bytes
#: and goes on without an error, so a longer prompt goes in several messages of one conversation.
AGY_MESSAGE = 150_000
#: Credentials a command-line model never sees: it answers on the person's plan login, not on a metered key.
CLEARED = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "OPENAI_API_KEY", "CODEX_API_KEY", "GEMINI_API_KEY",
           "GOOGLE_API_KEY", "OPENROUTER_API_KEY", "GROQ_API_KEY")


def connection() -> str:
    """This file's digest. It goes in the trial's harness fingerprint, as every way of calling a model does; kept
    out of ``harness.CODE``, since a change here is no change for a ``claude-code`` trial."""
    return "connection sha256:" + hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]


def _int(value: Any) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _last_line(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[-1][:300] if lines else "no output"


def log_usage(done: Completion) -> Completion:
    """Add one line to the person's own usage log (``scripts/model_usage.py`` reads it), and pass ``done`` on.

    These calls leave no session behind, so nothing else on the machine counts them. Only the time, the model and
    the token counts are written, never a prompt or an answer. A log that cannot be written changes nothing.
    """
    if (done.error or "").startswith(NO_CALL):
        return done
    path = Path(os.environ.get("NIRMAAN_USAGE_LOG") or Path.home() / ".nirmaan" / "model-usage.jsonl")
    line = json.dumps({"at": datetime.now(timezone.utc).isoformat(), "provider": done.provider, "model": done.model,
                       "input": done.input_tokens, "cached": done.cache_read_tokens, "output": done.output_tokens,
                       "ok": done.error is None})
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as log:
            log.write(line + "\n")
    except OSError:
        pass
    return done


class _Cli:
    """A model answered by a command-line program: one process per call, in an empty directory."""

    name = ""
    variable = ""  # names the executable
    program = ""
    default_model = ""

    def __init__(self, executable: str | None = None, model: str | None = None, timeout: int = TIMEOUT) -> None:
        self._executable = executable
        self.model = model or os.environ.get(f"{self.variable}_MODEL") or self.default_model
        self.timeout = timeout
        self._version: str | None = None

    def find(self) -> str | None:
        return self._executable or os.environ.get(self.variable) or shutil.which(self.program)

    def cli_version(self) -> str:
        """``<program> <version>``, asked once: it enters the harness fingerprint, as Claude Code's does."""
        executable = self.find()
        if executable and self._version is None:
            try:
                proc = subprocess.run([executable, "--version"], capture_output=True, text=True, timeout=60)
                self._version = f"{self.program} {_last_line(proc.stdout)}"
            except (OSError, subprocess.TimeoutExpired):
                self._version = f"{self.program} unknown"
        return f"{self._version or self.program + ' not found'}; {connection()}"

    def command(self, executable: str, text: str) -> tuple[list[str], str | None]:
        raise NotImplementedError

    def read(self, stdout: str, sent: str = "") -> Completion:
        raise NotImplementedError

    def complete(self, prompt: WorkPrompt) -> Completion:
        return log_usage(self._complete(prompt))

    def _complete(self, prompt: WorkPrompt) -> Completion:
        executable = self.find()
        if not executable:
            return Completion("", error=f"{NO_CALL}no {self.program} executable (set {self.variable} or put "
                                        f"{self.program} on PATH)")
        argv, stdin = self.command(executable, prompt.render())
        env = {k: v for k, v in os.environ.items() if k not in CLEARED}
        with tempfile.TemporaryDirectory(prefix=f"nirmaan-{self.name}-") as cwd:
            try:
                proc = subprocess.run(argv, input=stdin or "", capture_output=True, text=True, cwd=cwd, env=env,
                                      timeout=self.timeout)
            except subprocess.TimeoutExpired:
                return self.failed(f"{self.program} did not answer within {self.timeout}s")
            except OSError as exc:
                return Completion("", error=f"{NO_CALL}{self.program} could not start: {exc}")
        answer = self.read(proc.stdout, stdin or "")
        if answer.error or (answer.text and proc.returncode == 0):
            return answer
        return self.failed(f"{self.program} exited {proc.returncode} without an answer: "
                           f"{_last_line(proc.stderr or proc.stdout)}")

    def failed(self, why: str, **usage: int | None) -> Completion:
        return Completion("", self.model, error=why, provider=self.name, priced=False, **usage)


class CodexLLM(_Cli):
    """GPT through ``codex exec --json``; the prompt goes on stdin."""

    name, program, variable, default_model = "codex", "codex", "NIRMAAN_CODEX", "gpt-6.3-astra"

    def command(self, executable: str, text: str) -> tuple[list[str], str | None]:
        off = [arg for feature in CODEX_OFF for arg in ("--disable", feature)]
        return [executable, "exec", "--json", "--ephemeral", "--ignore-user-config", "--ignore-rules",
                "--skip-git-repo-check", "--sandbox", "read-only", "--model", self.model,
                "-c", 'model_reasoning_effort="high"', *off, "-"], text

    def read(self, stdout: str, sent: str = "") -> Completion:
        text, error, usage, finished = "", None, {}, False
        for line in stdout.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict):
                continue
            item = event.get("item") or {}
            if event.get("type") == "item.completed" and item.get("type") == "agent_message":
                text = str(item.get("text") or "")  # the last message is the answer
            elif event.get("type") == "turn.completed":
                usage, finished = event.get("usage") or {}, True
            elif event.get("type") in ("turn.failed", "error"):
                error = str((event.get("error") or {}).get("message") or event.get("message") or "a failed turn")[:300]
        cached, total = _int(usage.get("cached_input_tokens")), _int(usage.get("input_tokens"))
        counts = dict(input_tokens=total - (cached or 0) if total is not None else None,
                      output_tokens=_int(usage.get("output_tokens")), cache_read_tokens=cached)
        if error:
            return self.failed(f"codex reported: {error}", **counts)
        if not finished:  # what it had said so far is not an answer
            return self.failed("codex stopped before its turn was complete", **counts)
        return Completion(text, self.model, provider=self.name, priced=False, **counts)


def in_parts(text: str, size: int) -> list[str]:
    """``text`` cut at line ends into parts of at most ``size`` bytes, or inside a line that is longer than that."""
    parts, part, used = [], [], 0
    for line in text.splitlines(keepends=True):
        while line:
            piece = line.encode()[:size].decode(errors="ignore")
            line, n = line[len(piece):], len(piece.encode())
            if part and used + n > size:
                parts.append("".join(part))
                part, used = [], 0
            part.append(piece)
            used += n
    return [*parts, "".join(part)] if part or not parts else parts


class AntigravityLLM(_Cli):
    """Gemini through ``agy -p``. The prompt is an argument, as ``agy`` reads no plain prompt from stdin; one over
    ``AGY_MESSAGE`` goes on stdin as several messages of one conversation, and the last answer counts."""

    name, program, variable, default_model = "antigravity", "agy", "NIRMAAN_AGY", "gemini-helium-high"
    context_chars = 800_000

    def find(self) -> str | None:
        installed = Path.home() / ".gemini" / "bin" / "agy"
        return super().find() or (str(installed) if installed.exists() else None)

    def command(self, executable: str, text: str) -> tuple[list[str], str | None]:
        rules = json.dumps({"permissions": {"allow": [], "ask": [], "deny": list(AGY_DENY)}})
        parts = in_parts(text, AGY_MESSAGE)
        if len(parts) == 1:
            return [executable, "--model", self.model, "--output-format", "json", "--sandbox",
                    "--disable-slash-commands", "--settings", rules, f"-p={text}"], None
        last = len(parts)
        messages = [f"Part {i} of {last} of one prompt. Do not act on it yet: reply only OK.\n\n{part}" if i < last else
                    f"Part {i} of {last}, the last. Now answer the whole prompt, all {last} parts together.\n\n{part}"
                    for i, part in enumerate(parts, 1)]
        return [executable, "--model", self.model, "--input-format", "stream-json", "--output-format", "stream-json",
                "--sandbox", "--disable-slash-commands", "--settings", rules, "-p="], "".join(
                    json.dumps({"event": "user", "message": {"role": "user", "content": m}}) + "\n" for m in messages)

    def read(self, stdout: str, sent: str = "") -> Completion:
        if sent:  # one message a line, each answered with one result
            results = [json.loads(line)["result"] for line in stdout.splitlines()
                       if line.startswith('{"event":"result"') and line.endswith("}")]
            broken = next((r for r in results if r.get("status") != "SUCCESS"), None)
            if broken is None and len(results) != sent.count("\n"):
                return self.failed(f"agy answered {len(results)} of the {sent.count(chr(10))} parts of the prompt")
            stdout = json.dumps(broken or results[-1])
        start = stdout.find("{")
        try:
            data = json.loads(stdout[start:]) if start >= 0 else {}
        except ValueError:
            data = {}
        usage = data.get("usage") or {}
        counts = dict(input_tokens=_int(usage.get("input_tokens")), output_tokens=_int(usage.get("output_tokens")),
                      cache_read_tokens=_int(usage.get("cache_read_tokens")))
        if data and data.get("status") != "SUCCESS":
            return self.failed(f"agy reported {data.get('status')}: "
                               f"{str(data.get('error') or data.get('response') or '')[:300]}", **counts)
        return Completion(str(data.get("response") or ""), self.model, provider=self.name, priced=False, **counts)


def read_key(name: str) -> str | None:
    """An API key: the variable ``name``, else its line in the file ``NIRMAAN_KEYS_FILE`` names."""
    if os.environ.get(name):
        return os.environ[name]
    path = os.environ.get("NIRMAAN_KEYS_FILE")
    if not path:
        return None
    try:
        lines = Path(path).expanduser().read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    for line in lines:
        key, _, value = line.partition("=")
        if key.strip() == name:
            return value.strip().strip("\"'") or None
    return None


#: The account a provider names in an error (OpenRouter's user, Groq's organization); records may be public.
ACCOUNT = re.compile(r"\b(?:user|org)_\w{8,}")


class ChatApiLLM:
    """An open model behind an OpenAI-style chat API. The key goes in the header and into no message."""

    def __init__(self, name: str, url: str, key_name: str, model: str, timeout: int = TIMEOUT,
                 context_chars: int | None = None) -> None:
        self.context_chars = context_chars
        self.name, self._url, self._key_name, self.timeout = name, url, key_name, timeout
        self.model = os.environ.get(f"NIRMAAN_{name.upper()}_MODEL") or model

    def cli_version(self) -> str:
        """No program is called: the connection alone (see :func:`connection`)."""
        return connection()

    def complete(self, prompt: WorkPrompt) -> Completion:
        return log_usage(self._complete(prompt))

    def _complete(self, prompt: WorkPrompt) -> Completion:
        from nirmaan.integrations.veritriage import render_parts

        key = read_key(self._key_name)
        if not key:
            return Completion("", error=f"{NO_CALL}no {self._key_name} (set it, or NIRMAAN_KEYS_FILE)")
        system, user = render_parts(prompt)
        body = json.dumps({"model": self.model, "messages": [{"role": "system", "content": system},
                                                             {"role": "user", "content": user}]}).encode()
        request = urllib.request.Request(self._url, body, {
            "Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "nirmaan"})
        common: dict[str, Any] = dict(provider=self.name, priced=False)

        def failed(why: object) -> Completion:
            """A recorded failure; the key and account IDs a provider names are taken out before it is cut short."""
            said = ACCOUNT.sub("<account>", str(why).replace(key, "<key>"))
            return Completion("", self.model, error=f"{self.name} {said[:400]}", **common)

        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as reply:
                data = json.loads(reply.read())
        except urllib.error.HTTPError as exc:
            try:
                detail = exc.read().decode("utf-8", "replace")
            except (OSError, http.client.HTTPException):
                detail = "no readable reason"
            return failed(f"answered HTTP {exc.code}: {detail}")
        except (OSError, ValueError, http.client.HTTPException) as exc:
            return failed(f"gave no answer: {exc!r}")
        data = data if isinstance(data, dict) else {}
        usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
        common |= dict(input_tokens=_int(usage.get("prompt_tokens")),
                       output_tokens=_int(usage.get("completion_tokens")))
        try:
            choice = data["choices"][0]
            text, reason = choice["message"]["content"], choice.get("finish_reason")
        except (KeyError, IndexError, TypeError, AttributeError):
            return failed(f"gave no complete answer: {data.get('error') or 'an unexpected reply'}")
        if not isinstance(text, str) or not text or reason == "length":
            return failed(f"gave no complete answer: {reason or 'it was empty'}")
        return Completion(text, str(data.get("model") or self.model), **common)


def openrouter() -> ChatApiLLM:
    return ChatApiLLM("openrouter", "https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_API_KEY",
                      "z-ai/glm-5.3:free")


def groq() -> ChatApiLLM:
    return ChatApiLLM("groq", "https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY",
                      "openai/gpt-oss-120b", context_chars=20_000)  # the free plan takes 8,000 tokens a minute


register_runtime("codex")(lambda: ModelRuntime(CodexLLM(), runtime_id="codex"))
register_runtime("antigravity")(lambda: ModelRuntime(AntigravityLLM(), runtime_id="antigravity"))
register_runtime("openrouter")(lambda: ModelRuntime(openrouter(), runtime_id="openrouter"))
register_runtime("groq")(lambda: ModelRuntime(groq(), runtime_id="groq"))
