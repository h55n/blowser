# B29 · Cross-platform accessibility

P3 · R1 · Requires B11 B19 B22. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for focus, screen-reader, scaling. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B29/. Coordinate new shared interfaces through B09.

- [ ] B29-1 · Use screen reader through all controls → Names roles and order correct
- [ ] B29-2 · Use reduced motion at narrow width → No hidden actions or trapped focus

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
