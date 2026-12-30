# B03 · Native surface feasibility

P0 · R1 · Requires B01. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for window, event-loop, surface. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B03/. Coordinate new shared interfaces through B09.

- [ ] B03-1 · Resize native window → Damage updates without clipping
- [ ] B03-2 · Move between scales → Pointer matches rendered target

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
