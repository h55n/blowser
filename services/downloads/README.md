# B21 · File handling

P2 · R4 · Requires B16. Read root AGENTS.md, ARCHITECTURE.md and docs/CONTRACTS.md.

Plan units for queue, destination, resume. Only edit this directory during its exclusive lease. A nested lane needs its own lease once the parent lease ends. Keep test code in tests/cases/B21/. Coordinate new shared interfaces through B09.

- [ ] B21-1 · Pause and resume fixture → Bytes match expected file
- [ ] B21-2 · Run out of space → Explain recovery without overwriting

Exit requires linked fixtures, build identity, review of failure states, Shrek acceptance and post-merge verification. No implementation or passing result is implied.
