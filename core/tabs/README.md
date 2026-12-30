# B13 · Tab ownership

P1 · R3 · Requires B09. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for registry, ordering, lifecycle. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B13/. Coordinate new shared interfaces through B09.

- [ ] B13-1 · Pin reorder reopen tab → Order and pinned state consistent
- [ ] B13-2 · Close dirty form then cancel → Input retained

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
