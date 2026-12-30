# B36 · Permissioned add-on preview

P4 · R10 · Requires B25. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for manifest, permissions, lifecycle. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B36/. Coordinate new shared interfaces through B09.

- [ ] B36-1 · Enable theme add-on → Only declared colors change
- [ ] B36-2 · Disable extension → Commands and access disappear

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
