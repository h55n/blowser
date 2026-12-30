# Parallel delivery and review

## Protect main first

Shrek is a role. GitHub authenticates accounts and Apps. A prompt, label, comment or model name cannot enforce separation. Owner retains administrative control. Workers must have no admin, release, signing or reviewer credentials.

Preferred setup: owner installs a dedicated Shrek GitHub App with minimal repository permissions. A trusted service outside worker-controlled code posts a required check named shrek/review for the exact candidate commit only after Shrek's recorded decision. Restrict the check source to that App. Bind review to repository ID, PR, base and head SHA and tested merge result. Never execute candidate scripts inside the reviewer service. Record decision, reason, reviewer, model if known, evidence URLs and time. Only the Shrek integration identity merges. Restrict updates to that identity where supported without bypassing required checks.

Require PRs, resolved conversations, up-to-date branch or tested merge queue, independent required CI checks and no force pushes or deletion of main. No general bypass. Protect release tags, rules, workflows and the review service. If using native reviewer accounts require a distinct eligible Shrek identity with write access, CODEOWNERS for all paths, required owner review and stale approval dismissal. Verify authors cannot self-approve. Never put a fictional @Shrek in CODEOWNERS. Treat this as an alternative only after proving sole review.

Test with a harmless PR: worker cannot push main, green CI alone cannot merge, non-Shrek approval cannot merge, Shrek approval on failed CI cannot merge, added commit invalidates approval, updated base must be retested, approved current revision merges only via integrator. Record results and rule settings. If identities are shared or controls unavailable, give workers isolated local patches only. Hold merging until owner provisions controls. Do not claim enforcement.
Reference https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets

## Schedule

- Shrek alone maintains live issue assignments and the integration queue. Use work.csv as immutable seed. Create issue labels for phase, area, risk, blocked, ready, leased, review and verified. Keep STATUS.md as a periodic summary through a worker-authored PR.
- Each lease names issue, worker, base SHA, branch, exclusive write globs, contract version, test fixtures, UTC expiry and checkpoint. Branch pattern work/B01-short-title. Reject overlapping parent and child paths, case collisions, generated assets and shared dependencies. Treat global configuration and lockfiles as one exclusive integration lane. Add issue-specific tests under tests/cases/ID by default.
- Checkpoint every 45 minutes or before stopping. At expiry freeze reassignment until Shrek records unpushed changes, branch and last test. Never silently steal work. Resolve collisions through a third integration branch preserving both histories.
- Begin with three implementation lanes and one review queue. Expand only if CI and reviews keep up. Limit one active issue per worker and two PRs awaiting review. Prioritize defects, contracts and longest dependency chain. Parallelize non-overlapping ready items. Start later design and fixture work early, retain phase gates for integration.
- Child agents inherit a strict subset of the parent lease. Use small models for fixture variants, isolated widgets and documentation. Assign capable models to engine, IPC and migrations. Only Shrek makes final architectural decisions and acceptance calls. No rubber stamps or auto-merge on timeout.
- Prefer one observable change per PR. For changes over 400 handwritten lines explain why splitting would hurt. Separate vendored diffs, schema changes and formatting. Submit drafts early. Rebase only by safe non-destructive methods or merge main into the branch. Never force push. Merge compatible PRs in order after testing combined result.

## Shrek review sequence

1. Reconcile scope, actual diff and dependencies. Verify licenses and no hidden generated changes.
2. Check lifetime, error paths, cancellation, concurrency, resource caps, origin and profile boundaries.
3. Exercise user path and failure on the candidate. Inspect keyboard flow, focus, scaling and before/after images.
4. Compare performance against same hardware. Read raw logs and identify missing tests. Require independent reproduction for high risk.
5. Record blocking findings with file, observed effect, expected behavior and verification. Return to author. Re-review latest changes and integration result.
6. After merge rerun smoke on main. Mark verified only with linked results. Regression blocks dependent work. Prepare a corrective PR and obtain user permission before destructive changes.

Phase closes only when all its rows and prior phases are verified, evidence exists, and release gates apply. A blocked row is never completed by deferral. Owner-approved scope changes require a versioned decision, revised tests and public support notes.
