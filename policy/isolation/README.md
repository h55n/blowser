# B24 · Process and frame isolation

P3 · R5 · Requires B07 B23. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for renderer, frame, broker. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B24/. Coordinate new shared interfaces through B09.

- [ ] B24-1 · Open cross-site frames → Separate permitted contexts
- [ ] B24-2 · Terminate one renderer → Other sites stay responsive

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
