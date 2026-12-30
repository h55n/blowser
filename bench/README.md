# B05 · Process metrics harness

P0 · R7 · Requires B01. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for runner, sampling, comparison. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B05/. Coordinate new shared interfaces through B09.

- [ ] B05-1 · Spawn measured child → Child included in memory totals
- [ ] B05-2 · Repeat idle sample → Raw trace identifies variance

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
