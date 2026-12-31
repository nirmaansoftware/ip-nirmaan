# Other companies' models in a seat (M92)

A seat can be filled by a model from another company. The work prompt, the
grounding, the tools that must pass before review and the held-out judges are
the same for all of them, so tools decide what passes and a weaker model can
only waste an attempt.

| Runtime | Model by default | Paid by | Set the model with |
|---|---|---|---|
| `claude-code` | Claude Opus 5.6 | the Claude plan | `NIRMAAN_CLAUDE_CODE_MODEL` |
| `codex` | `gpt-6.3-astra` | the ChatGPT plan | `NIRMAAN_CODEX_MODEL` |
| `antigravity` | `gemini-helium-high` | the Google login's free quota | `NIRMAAN_AGY_MODEL` |
| `openrouter` | `z-ai/glm-5.3:free` | free, limited per day | `NIRMAAN_OPENROUTER_MODEL` |
| `groq` | `openai/gpt-oss-120b` | free, limited per minute | `NIRMAAN_GROQ_MODEL` |

```
nirmaan run PROJECT TASK --runtime codex
nirmaan eval run rtl/sync-fifo --runtime antigravity --trials 1 --purpose calibration --out /tmp/results
```

`codex` and `agy` must be signed in. `openrouter` and `groq` read
`OPENROUTER_API_KEY` and `GROQ_API_KEY`, from the environment or from the file
`NIRMAAN_KEYS_FILE` names (`KEY=value` lines; only the key asked for is read).

## A seat reaches nothing

Codex and Antigravity are agents: left alone they can open files, and the
held-out checks are files. Each call runs in an empty temporary directory, with
API keys removed from its environment and its tools off:

- **Codex:** a read-only sandbox, no user config, and every feature in
  `CODEX_OFF` disabled.
- **Antigravity:** its sandbox, and a deny rule for every action in `AGY_DENY`.
  The rule `*` alone does not work: `agy` 1.6.6 read a file through it.

Repeat the planted-file check after a major update of either program: ask it to
read a file outside its folder, and expect a refusal.

## When a model gives no answer

`--runtime fallback` asks the runtimes in `NIRMAAN_FALLBACK` in order (by
default `claude-code,codex,antigravity`) and moves on only when a call ends with
no answer, such as a usage limit. That runtime then rests for 15 minutes. A wrong
answer is still an answer: it stands, and the tools judge it. Every call is
recorded, so the project shows which model did the work.

The free chat services are left out of the default order, because they may train
on prompts. Add them by name for work that may be public.

## Which model for which seat

```
python scripts/model_scoreboard.py run --out ~/model-scores --runtimes codex,antigravity
python scripts/model_scoreboard.py show ~/model-scores
```

The same cases, judged by the same tools, one row per model. A trial with no
answer is counted apart. One trial says little: compare models on several. Keep
the folder outside the repository. `fallback` cannot be scored, since any of its
models may answer.

## How many tokens were used

`python3 scripts/model_usage.py --html ~/.nirmaan/usage.html` counts tokens by
model and by day on this machine and shows what Codex and Antigravity say is
left. It reads Claude Code's and Codex's session files, and
`~/.nirmaan/model-usage.jsonl`, where the runtimes above add the time, the model
and the token counts of each call (never its text). Chats in the ChatGPT, Claude
and Antigravity apps keep no counts on the machine, and `claude-code` seats are
counted only in their run records.

## Limits

- Groq's free plan takes 8,000 tokens a minute, so its seat declines a prompt
  over 20,000 characters and is not for RTL.
- Free services may train on prompts. Send them nothing confidential.
- The settings of these runtimes are in `runtime/other_models.py`, not in the
  harness fingerprint. Only the program's version enters it. Use
  `--purpose calibration`, whose trials never count toward a level.
