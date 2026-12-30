# B07 · Isolation feasibility

P0 · R5 · Requires B06. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for trust-boundaries, capability-map. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B07/. Coordinate new shared interfaces through B09.

- [ ] B07-1 · Trace engine file and network access → Every route mapped to planned broker
- [ ] B07-2 · Inspect unsupported isolation path → Public mode remains disabled

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
