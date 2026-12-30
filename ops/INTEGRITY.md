# Change integrity · mandatory Shrek procedure

Separate delivery state from confidence in a change. A hold takes priority over every task stage, even verified. A signal concerns the change, never the author's intent. An unexplained failure is sufficient to pause. No tool can guarantee detection of deliberate sabotage.

## Before assignment

Keep the authoritative lease, policy revision, expected check list and review log in owner-controlled records outside worker writes. Seed JSON and CSV files here are templates and snapshots. Only Shrek reconciles them with live GitHub evidence. Use distinct identities, scoped write access and isolated checkouts. Worker branches never receive release or approval privileges. Block changes to review controls in ordinary feature PRs. Reconcile open leases and unresolved incidents at startup and before each merge.

## On every push and before merge

1. Compare trusted base and current candidate SHA, worker identity, allowed paths, expiry and required contract versions to the external lease. Check all changes, including nested modules, generated output, binary blobs, tests and dependency updates. Expired, conflicting or missing assignment stops review.
2. From an isolated, trusted Git clone with normal Git configuration, run the owner-approved copy of the tool outside the candidate checkout. Use Python 3 and full commit IDs. The base must be an ancestor. Do not execute worker-supplied review scripts.

    python -I /trusted/Blowser/tools/review_scope.py B10 BASE_SHA HEAD_SHA

   Record JSON as a check artifact. Exit 1 or any command error blocks. Exit 0 means manual review required. The script checks static task roots, test edits, selected suppression words, deletions, unusual modes, controlled files and opaque changes. It does not check identities, semantics, live leases, approvals or expiry. Inspect false positives individually. Do not disable a signal to clear a build.
3. Independently rebuild in a clean, disposable runner with no publishing permissions. Compare test inventory, required names, fixtures, snapshots, skipped count, warnings and measured budgets against trusted main. Run original tests as well as added tests. Verify at least one negative case per changed boundary. Verify bug tests fail on the affected base and pass on the fix when applicable.
4. Inspect removed checks, unexplained new permissions, background services, data destinations, resource growth, hidden feature flags, hard-coded test outputs, broad error swallowing, license changes and unrelated refactors. Trace user input to observed result. Compare source, build artifacts and reported evidence. Do not accept fabricated screenshots, empty tests or claims without run URLs.
5. Shrek records actual diff, evidence, unresolved risks and decision on exact revision. Recheck after merge on main. Reopen if behavior differs. Approval is never inferred from the agent's prose.

## Hold lifecycle

Clear → flagged → contained → correcting → independent retest → cleared or escalated. Log each transition in a separate event. For a flag pause the PR and dependent releases, preserve commits and logs, notify Shrek and record impact. For evidence mismatch, attempted policy changes or possible data exposure also notify owner privately and suspend the affected lane. Seek owner action for permission changes. Never automatically delete, revert, publish, accuse or modify evidence.

Shrek may clear a documented false positive with a reason and reproducible evidence. Real findings need a worker correction, fresh SHA, repeated clean checks and Shrek sign-off. For credible integrity incidents require owner acknowledgement before resuming. If already shipped follow RELEASE.md. Keep private evidence out of the public repository.

## B01 activation proof

Test same-account refusal, forged status names, absent checks, outdated SHA, unauthorized paths, removed assertions, changed baselines, unavailable reviewer, conflicting leases and an ordinary clean PR. Only the last may reach Shrek review without a hold. An independently provisioned GitHub control must prevent unauthorized merges. Until verified the package is advisory and no unattended merges are allowed.
