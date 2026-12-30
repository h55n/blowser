# Coordination records

ops/state.json is a starting snapshot. Each task has a delivery stage and a separate hold. GitHub issues plus trusted review records supersede snapshots at activation. Shrek refreshes the snapshot after each batch, including blocked work. Never use the worker branch's state to unlock itself.

| Enter | Required evidence |
|---|---|
| proposed | Scope, test IDs and requirement |
| ready | All dependencies verified and clear, no overlapping leases |
| leased | Issue, worker, base, branch, expiry and authorized paths |
| active | Worktree checkpoint and first check |
| draft | PR and candidate head |
| review | Evidence per case, static checks, diff and reproducible build |
| accepted | Shrek decision for current base and head, holds cleared |
| merged | Actual merge SHA, required checks and review receipt |
| verified | Main smoke, case results by device, linked proof, no holds |
| blocked | Reason, affected dependencies, preserved work and next action |
| deferred | Owner decision, impact and explicit scope revision |

Record transitions in events.csv. New commits clear prior review and return to active. Failed post-merge checks reopen blocked. A blocked task re-enters ready after reassessment. Never advance based only on elapsed time. Count verified and clear tasks divided by all 42. Track device coverage separately. Initial completion is 0 of 42. A phase completes only when all prior phase requirements and release gates pass. See INTEGRITY.md for holds.
