# B39 · Updates and rollback

P5 · R9 · Requires B38. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for verification, staging, recovery. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B39/. Coordinate new shared interfaces through B09.

- [ ] B39-1 · Upgrade old test profile → Bookmarks and settings retained
- [ ] B39-2 · Reject invalid update → Known good version remains usable

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
