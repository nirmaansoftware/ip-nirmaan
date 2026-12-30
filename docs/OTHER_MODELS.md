# Other companies' models in a seat (M92)

A seat can be filled by a model from another company. The work prompt, the
grounding, the tools that must pass before review and the held-out judges are
the same for all of them, so tools decide what passes and a weaker model can
only waste an attempt.

| Runtime | Model by default | Paid by | Set the model with |
|---|---|---|---|
| `claude-code` | Claude Opus 5.5 | the Claude plan | `NIRMAAN_CLAUDE_CODE_MODEL` |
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

## Limits

- Groq's free plan takes 8,000 tokens a minute, so its seat declines a prompt
  over 20,000 characters and is not for RTL.
- Free services may train on prompts. Send them nothing confidential.
- The settings of these runtimes are in `runtime/other_models.py`, not in the
  harness fingerprint. Only the program's version enters it. Use
  `--purpose calibration`, whose trials never count toward a level.
