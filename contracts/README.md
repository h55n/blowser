# B09 · Version IPC and commands

P1 · R2 · Requires B08. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for messages, versions, error-types. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B09/. Coordinate new shared interfaces through B09.

- [ ] B09-1 · Replay valid request → One terminal outcome
- [ ] B09-2 · Deliver obsolete generation → Ignored with bounded cleanup

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
