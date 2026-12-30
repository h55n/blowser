# B27 · GPU and compositing

P3 · R6 · Requires B03 B09. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for compositor, damage, fallback. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B27/. Coordinate new shared interfaces through B09.

- [ ] B27-1 · Scroll large image grid → Damage and timing trace recorded
- [ ] B27-2 · Simulate device loss → Software fallback usable

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
