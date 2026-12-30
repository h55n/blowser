# B26 · Layout and JavaScript conformance

P3 · R6 · Requires B06 B09. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for dom, css, script. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B26/. Coordinate new shared interfaces through B09.

- [ ] B26-1 · Run pinned layout and JS suites → Results categorized and reproducible
- [ ] B26-2 · Render RTL nested grid → No clipped focus or reversed text

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
