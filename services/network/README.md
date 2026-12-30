# B23 · Network and certificates

P3 · R5 · Requires B07 B09 B16. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for fetch, partition, certificates. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B23/. Coordinate new shared interfaces through B09.

- [ ] B23-1 · Load trusted local HTTPS → Expected origin and cache partition
- [ ] B23-2 · Invalid certificate → Fail closed without agent override

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
