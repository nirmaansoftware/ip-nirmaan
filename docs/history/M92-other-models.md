# Milestone 92 - Other companies' models in a seat

Until now only Claude could fill a seat on a plan the owner has. This adds four
runtimes: `codex` (GPT, on the ChatGPT plan), `antigravity` (Gemini, on the
Google login), and `openrouter` and `groq` (free open models). Design:
`docs/OTHER_MODELS.md`. Tests: `tests/test_nirmaan_other_models.py`.

**A seat reaches nothing.** Codex and Antigravity are agents, so their tools are
switched off by name. On 2026-12-30 each was asked to read a planted file
outside its folder. Codex with its features off could not. Antigravity with the
one rule `deny: ["*"]` did read it; with each action named it was refused, for
the file, for a shell command and for a web address.

**`AGENTS.md`** gives every coding agent the same rules by pointing at
`CLAUDE.md`, and says how a change is reviewed without holding it back.
