# B20 · Freeze and hibernate

P2 · R7 · Requires B13 B17. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for pressure, freeze, restore. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B20/. Coordinate new shared interfaces through B09.

- [ ] B20-1 · Apply low budget to idle tabs → Memory released and scroll restored
- [ ] B20-2 · Protect editing and audio tabs → Warn if no eligible tab

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
