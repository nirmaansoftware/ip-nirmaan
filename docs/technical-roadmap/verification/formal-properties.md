# Formal proof obligations

For each assertion record scope, reset semantics, assumptions, engine, depth and result. Add an antecedent cover and one deliberate violation. Distinguish exhaustive proof from bounded search.

- **ROB**. Every retired entry is live, complete and oldest in its lane order. Cover full wrap with two commits. Inject an old generation tag.
- **Rename**. No allocated destination appears on the free list. Preserve x0. Cover reclaim coinciding with redirect.
- **Fabric**. Accepted bytes equal delivered plus outstanding plus documented aborts. Check channel payload stability while stalled. Cover repeated IDs across initiators.
- **Directory**. Exclusive ownership rules out another valid reader. Check data freshness after transfer. Cover a conflicting write during eviction.
- **Progress**. State fairness assumptions separately. Remove one acknowledgement and verify that the liveness check detects the missing event instead of assuming it away.
