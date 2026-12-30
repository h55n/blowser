# B11 · IME and accessibility bridge

P1 · R1 · Requires B09. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for composition, keyboard, accessibility. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B11/. Coordinate new shared interfaces through B09.

- [ ] B11-1 · Compose Hindi and edit selection → Characters committed once
- [ ] B11-2 · Cancel composition → Original text preserved

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
