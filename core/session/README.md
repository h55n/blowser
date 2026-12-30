# B17 · Crash and private recovery

P2 · R4 · Requires B16. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for checkpoint, recovery, private. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B17/. Coordinate new shared interfaces through B09.

- [ ] B17-1 · Simulate renderer exit → Other tabs remain usable
- [ ] B17-2 · Close private window then restart → No private history or saved tabs

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
