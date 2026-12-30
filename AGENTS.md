# AGENTS.md

`CLAUDE.md` is the rulebook for every coding agent here, whichever company's
model you are. Read it before you change anything. The rules people miss most:

- No em dashes or en dashes anywhere, commit messages included.
- Never claim a tool ran, or that work is verified, without the record.
- `src/veritriage/` never imports `src/nirmaan/`.
- One git worktree per writing agent, one branch per pull request.
- Merge with `gh pr merge --auto --merge` once the quick checks are green, then
  look at the full run on `main` and revert if it fails.

## Reviewing a change

Review before the pull request is opened, once, in about five minutes. Report
only bugs you can show: an input and the wrong result it gives, or a failing
test. Leave out style and opinions. A review that is late or out of quota does
not hold the change back. Changes to docs or `site/` alone need no review.

    codex review -c model='"gpt-6.3-astra"' --base origin/main

A change GPT wrote is reviewed by Claude, and the other way round.

## What never goes to a free model

Held-out tests, customer material, and anything confidential. Free services may
train on what they are sent.
