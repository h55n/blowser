# Blowser · project charter v1

A desktop browser for people who keep many tabs on modest machines. Open the browser, get to work, and invite an agent only when needed.

**State P0 · specification only.** No browser, builds, CI results, active rules or releases yet. This folder is the proposed repository root. Keep hidden files. No private data belongs here.

## Start in order

1. Give Shrek [KICKOFF.md](KICKOFF.md). Every worker reads [AGENTS.md](AGENTS.md). Shrek owns integration, review and progress.
2. Read [PRD.md](PRD.md), [DESIGN.md](DESIGN.md) and [ARCHITECTURE.md](ARCHITECTURE.md). The first demo is a native window with two interactive local pages, keyboard navigation and a memory reading.
3. Use [work.csv](ops/work.csv) for issue creation. [Execution](ops/EXECUTION.md) defines gates and ownership. [States](docs/STATES.md) and [contracts](docs/CONTRACTS.md) define behavior.
4. [Tests](qa/TESTING.md), [cases](qa/cases.csv), [devices](qa/devices.csv) and [release](ops/RELEASE.md) define proof. [Security](SECURITY.md) and [reuse](docs/UPSTREAM.md) apply from day one.

Planning records describe intent. GitHub issues become the live task ledger after import. Only verified builds count as support. If records disagree, stop affected work and have Shrek reconcile them in a decision record.

## Edition 2 · repository scaffold
Read STRUCTURE.md for the work map and tests/cases for paired acceptance briefs. Read ops/STATE.md and ops/INTEGRITY.md before any assignment. Use tools/test_scope.py to test the local review helper. Browser implementation is intentionally pending. The separate References folder in the delivery ZIP is for local review only. Keep it outside this Git repository.
