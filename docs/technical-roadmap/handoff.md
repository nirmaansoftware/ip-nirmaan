# Implementation handoff

Copy into the actual task record. Replace bracketed values with observed facts. Leave unrun checks explicitly pending.

| Field | Record |
|---|---|
| Identity | [Task ID, milestone reservation, role, owner, branch, base SHA] |
| Scope | [Supported configuration, exact revisions, excluded behavior] |
| Readiness | [Accepted prerequisite records and input digests] |
| Change | [Paths, interface changes and design decision links] |
| Reproduction | [Working directory, environment, versions, commands and seed] |
| Negative control | [Expected failure, observed failure and minimized input] |
| Positive check | [Expected observation, actual observation, exit status and log] |
| Coverage | [Requirements, passed, failed, skipped, unsupported and open gaps] |
| Evidence | [Artifact IDs, digests and access scope] |
| Resume | [First unfinished check, next command and blocker if any] |
| Decision | [Pending, blocked or accepted with the actual decision record] |

## Resume rules

- Start from the recorded revision. Compare the current inputs, dependency records and tool versions. If any have changed, identify affected checks before reusing results.
- Keep failure reproduction separate from the passing fix. Include one minimal input that would detect regression.
- If a private artifact is unavailable, continue independent public fixture work. Never replace missing measurements with illustrative numbers.
- If an output contract changes, list consuming tasks from tasks.json and reopen the checks that relied on the old contract.
- Return one next action that can be run without relying on chat memory. Follow the repository approval process for release decisions.
